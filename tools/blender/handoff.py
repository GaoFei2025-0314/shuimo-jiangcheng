"""Bundle the baked studies for local review. Run after npm run build.

    python3 tools/blender/handoff.py

No Tripo credentials or photos are read. The layered Blender files retain
their hidden comparison collection. The standalone viewer and GLBs do not.
"""
import argparse
import base64
import hashlib
import json
import struct
import subprocess
import tempfile
import zipfile
import zlib
from pathlib import Path

if __package__:
    from .atlas import KEYS, ORIGINAL, read_archive
else:
    from atlas import KEYS, ORIGINAL, read_archive

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/architecture"
DOCS = ROOT / "docs"
LIB = ROOT / "node_modules/three/examples/js/loaders/GLTFLoader.js"
DOWNLOAD = """<a id="study-download" download hidden aria-label="下载精修 GLB" title="下载精修 GLB">
  <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5"/></svg>GLB</a>"""
STYLE = """
<style>
@media (max-width: 699px), (max-height: 520px) {
  #gallery #study-download { font-size: 0; gap: 0; }
  #gallery .gallery-browse { gap: 6px; }
  #gallery[data-close] #study-download { display: none; }
}
@media (max-width: 384px) {
  #gallery #study-open { font-size: 0; gap: 0; }
}
</style>"""


def embed_glb(key, data):
    """Allow only self-contained GLB 2 meshes so the file works offline."""
    if len(data) < 20:
        raise ValueError(f"Truncated {key}")
    magic, version, size, length, chunk = struct.unpack_from("<4sIII4s", data)
    if (magic, version, size, chunk) != (b"glTF", 2, len(data), b"JSON") or length > size - 20:
        raise ValueError(f"Invalid GLB header for {key}")
    manifest = json.loads(data[20:20 + length])
    if not manifest.get("meshes") or not manifest.get("nodes"):
        raise ValueError(f"Empty model {key}")
    for item in manifest.get("images", []) + manifest.get("buffers", []):
        if "uri" in item and not item["uri"].startswith("data:"):
            raise ValueError(f"External resource in {key}")
    payload = base64.b64encode(zlib.compress(data, 6)).decode("ascii")
    return f'<script type="application/octet-stream" id="glb-{key}">{payload}</script>'


def catalogue():
    code = (ROOT / "src/architecture-sites.js").read_text(encoding="utf-8")
    result = subprocess.run(
        ["node", "-"], input=code + "\nconsole.log(JSON.stringify([ATLAS_SITES, COMPANION_SITES]));",
        text=True, check=True, stdout=subprocess.PIPE,
    )
    sites, companions = json.loads(result.stdout)
    for key, (title, region) in ORIGINAL.items():
        if key in sites:
            raise ValueError(f"Duplicate gallery entry {key}")
        sites[key] = {"title": title, "region": region}
    if tuple(sites) != (*KEYS, *ORIGINAL):
        raise ValueError("Site list must match the Blender catalogue in atlas.py")
    for key, site in companions.items():
        if key in sites or sites.get(site["view"], {}).get("region") != site["region"]:
            raise ValueError(f"Invalid companion exhibit {key}")
        sites[key] = site
    return sites


def viewer(target, keys):
    page = (ROOT / "dist/index.html").read_text(encoding="utf-8")
    marker, button = '<script id="map-app">', '<button id="study-open"'
    if page.count(marker) != 1 or page.count(button) != 1 or "wuhanStudio" not in page:
        raise ValueError("Rebuild dist/index.html before bundling the portfolio")
    page = page.replace(button, DOWNLOAD + button).replace("<body ", STYLE + "\n<body ")
    front, back = page.split(marker)
    with target.open("w", encoding="utf-8") as output:
        output.write(front)
        for key in keys:
            output.write(embed_glb(key, (OUT / (key + "-refined.glb")).read_bytes()) + "\n")
        output.write('<script type="text/plain" id="wenkai-license">')
        output.write((DOCS / "wenkai-license.txt").read_text(encoding="utf-8"))
        output.write("</script>\n<script>\n")
        output.write(LIB.read_text(encoding="utf-8") + "\n")
        output.write(Path(__file__).with_name("study-gallery.js").read_text(encoding="utf-8"))
        output.write("\n</script>\n" + marker + back)


def plate_catalogue(sites):
    """Only list published views. The output directory also holds photos and proofs."""
    src = ROOT / "src"
    text = (src / "architecture-plates.gen.js").read_text(encoding="utf-8")
    keys = list(json.loads(text.split("const LANDMARK_PLATES = ", 1)[1].rstrip(";\n")))
    for entry in read_archive(src / "architecture-atlas.gen.js").values():
        keys.extend(entry["plates"])
    if len(set(keys)) != len(keys) or not set(sites).issubset(keys):
        raise ValueError("Duplicate view or missing main plate")
    groups = {key: [key] for key in sites}
    for key in keys:
        site, _, suffix = key.partition("-")
        if site not in sites or not key.replace("-", "_").isidentifier():
            raise ValueError(f"Unknown plate {key}")
        if suffix:
            groups[site].append(key)
    return groups


def plate_archive(target, sites):
    groups = plate_catalogue(sites)
    sums = []
    with zipfile.ZipFile(target, "w") as bundle:
        for number, (key, site) in enumerate(sites.items(), 1):
            folder = f"{number:02} {site['title']} - {key}"
            for view, name in enumerate(groups[key], 1):
                filename = f"{folder}/{view:02} {name}.png"
                data = (OUT / (name + ".png")).read_bytes()
                if not data.startswith(b"\x89PNG\r\n\x1a\n") or not data.endswith(b"IEND\xaeB`\x82"):
                    raise ValueError(f"Incomplete PNG for {name}")
                bundle.writestr(filename, data)
                sums.append(f"{hashlib.sha256(data).hexdigest()}  {filename}")
        bundle.writestr("SHA256SUMS", "\n".join(sums) + "\n")
    with zipfile.ZipFile(target) as bundle:
        if bundle.testzip() or len(bundle.namelist()) != len(sums) + 1:
            raise ValueError(f"Failed verifying {target}")
    print(f"{len(sums)} PNG views in {len(groups)} folders")


def archive(target, sites, suffix):
    extension = Path(suffix).suffix
    notes = [
        "# 水墨江城 · 武汉建筑与桥梁", "",
        f"前 {len(KEYS)} 件为新增地点，随后是原有 {len(ORIGINAL)} 景，"
        f"最后 {len(sites) - len(KEYS) - len(ORIGINAL)} 件是可分别查看的景区单体。",
        "建筑以米为单位。庭院和山地配景按画面适当压缩，桥梁以主桥为主。",
        "洪山院内的大殿随院落缩放，完整尺度另见宝通禅寺大雄宝殿。",
        "依据实景、公开图纸和 Tripo 多视图底模复原。尺寸含估算，适用于视觉展示。",
        "具体取舍见 docs/landmark-atlas.md。各文件的校验值见 SHA256SUMS。", "",
        "Blender 工程内的 Tripo 比对层默认为隐藏，可在大纲视图按需显示。"
        if extension == ".blend" else "GLB 为 Y 轴朝上的精修几何，只含建筑构件和材质。", "",
    ]
    sums = []
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        for number, (key, site) in enumerate(sites.items(), 1):
            stem = f"{number:02} {site['title']} - {key}"
            notes.append(f"- {stem}  （{site['region']}）")
            source = OUT / (key + suffix)
            with source.open("rb") as file:
                digest = hashlib.file_digest(file, "sha256").hexdigest()
            sums.append(f"{digest}  {stem}{extension}")
            bundle.write(source, stem + extension)
        bundle.writestr("SHA256SUMS", "\n".join(sums) + "\n")
        for name in ("landmark-atlas.md", "wenkai-license.txt"):
            bundle.write(DOCS / name, "docs/" + name)
        bundle.writestr("README.md", "\n".join(notes) + "\n")
    with zipfile.ZipFile(target) as bundle:
        bad = bundle.testzip()
        if bad or len(bundle.namelist()) != len(sites) + 4:
            raise ValueError(f"Archive verification failed for {target}, {bad}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plates", action="store_true", help="Include a separate ZIP of all Blender PNG views")
    args = parser.parse_args()
    sites = catalogue()
    with tempfile.TemporaryDirectory(dir=OUT) as temporary:
        folder = Path(temporary)
        if args.plates:
            plate_archive(folder / "wuhan-plates.zip", sites)
        viewer(folder / "wuhan-models.html", sites)
        archive(folder / "wuhan-glb.zip", sites, "-refined.glb")
        archive(folder / "wuhan-blender.zip", sites, "-study.blend")
        for path in folder.iterdir():
            print(f"{path.name}   {len(sites)} studies   {path.stat().st_size:,} bytes")
            path.replace(OUT / path.name)


if __name__ == "__main__":
    main()
