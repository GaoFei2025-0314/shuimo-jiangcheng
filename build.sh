#!/usr/bin/env bash
# 拼接源文件为单文件 HTML；压缩工具不可用时仍可输出未压缩版本。
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v node >/dev/null 2>&1; then
  echo "构建需要 Node.js 执行语法检查；dist/index.html 未更新" >&2
  exit 1
fi
LIBRARIES=(
  node_modules/three/build/three.min.js
  node_modules/three/examples/js/controls/OrbitControls.js
  node_modules/three/examples/js/utils/BufferGeometryUtils.js
  node_modules/gsap/dist/gsap.min.js
)
for library in "${LIBRARIES[@]}"; do
  if [ ! -s "$library" ] || [ ! -r "$library" ]; then
    echo "缺少内联依赖 ${library}，请先运行 npm ci；dist/index.html 未更新" >&2
    exit 1
  fi
done
mkdir -p dist

TMPDIR_BUILD="$(mktemp -d)"
trap 'rm -rf "$TMPDIR_BUILD"' EXIT
LIB_JS="$TMPDIR_BUILD/libraries.js"
JS="$TMPDIR_BUILD/bundle.js"
MINJS_OUT="$TMPDIR_BUILD/bundle.min.js"

{
  printf '/*\n'
  cat node_modules/three/LICENSE
  printf '\n*/\n'
  for library in "${LIBRARIES[@]}"; do
    cat "$library"
    printf '\n'
  done
} > "$LIB_JS"

{
  printf '(function () {\n'
  # Keep the baked geometry outside the scene initializer so WebKit can compile each builder independently.
  node <<'NODE'
const fs = require('node:fs');
const images = {
  laneMaterialImage: 'lane-materials',
  laneWindowImage: 'lane-windows',
  laneEarthImage: 'lane-earth',
  laneFoliageImage: 'lane-foliage',
  laneMossImage: 'lane-moss',
  riverSkyImage: 'river-sky'
};
for (const [name, file] of Object.entries(images)) {
  const data = fs.readFileSync('assets/' + file + '.webp').toString('base64');
  console.log('const ' + name + '=' + JSON.stringify('data:image/webp;base64,' + data) + ';');
}
NODE
  cat src/00-boot.js src/geodata.gen.js src/countryside.gen.js src/urban.gen.js src/architecture-codec.js src/architecture.gen.js src/architecture-plates.gen.js src/architecture-atlas.gen.js src/architecture-studies.gen.js src/vegetation.gen.js src/streets.gen.js
  printf '\nasync function initialize() {\n'
  cat src/architecture-sites.js src/05-overlays.js src/architecture-geometry.js src/gallery.js
  cat src/architecture-ink.js src/01-core.js src/02-landmarks.js src/03-terrain.js src/03-urban.js src/04-bridge-roads.js src/04-districts.js src/04-streets.js src/04-gude-grounds.js src/04-station-grounds.js src/04-campus-grounds.js src/04-chu-grounds.js src/04-transit-grounds.js src/04-hankou-grounds.js src/04-expo-grounds.js src/04-eastlake-grounds.js src/04-atlas.js src/04-scene.js src/04-landmark-grounds.js src/04-tower-park.js src/04-planting.js src/05-layout.js src/05-far-hills.js src/05-seasons.js src/05-runtime.js src/06-audio.js
  printf '\nframe();\n}\nstartMap(initialize);\n})();\n'
} > "$JS"

MINJS="$JS"
if ! node --check "$LIB_JS" || ! node --check "$JS"; then
  echo "语法检查未通过，已中止构建，dist/index.html 未更新" >&2
  exit 1
fi
MODE="语法检查通过，未压缩（terser 不可用）"
TERSER=""
if [ -x node_modules/.bin/terser ]; then
  TERSER="node_modules/.bin/terser"
elif command -v terser >/dev/null 2>&1; then
  TERSER="$(command -v terser)"
fi
if [ -n "$TERSER" ] && "$TERSER" "$JS" -c inline=false,reduce_funcs=false -m -o "$MINJS_OUT" >/dev/null 2>&1 \
   && node --check "$MINJS_OUT" >/dev/null 2>&1; then
  MINJS="$MINJS_OUT"
  MODE="语法检查通过，已用 terser 压缩"
fi

{
  node <<'NODE'
const { readFileSync } = require('node:fs');
const font = (family, weight, file) => {
  const data = readFileSync(`assets/fonts/${file}.woff2`).toString('base64');
  return `@font-face {
    font-family: "${family}";
    font-weight: ${weight};
    font-style: normal;
    font-display: swap;
    src: url("data:font/woff2;base64,${data}") format("woff2");
  }`;
};
const licenses = ['ma-shan-zheng', 'noto-serif-sc'].map(file =>
  `/*\n${readFileSync(`docs/${file}-ofl.txt`, 'utf8').trimEnd()}\n*/`);
const css = [
  ...licenses,
  font('Ma Shan Zheng', 400, 'ma-shan-zheng'),
  font('Noto Serif SC', 400, 'noto-serif-sc-400'),
  font('Noto Serif SC', 600, 'noto-serif-sc-600')
].join('\n');
const shell = readFileSync('src/00-shell.html', 'utf8'), marker = '/* @inline-fonts */';
if (!shell.includes(marker)) throw new Error('找不到内联字体的位置');
process.stdout.write(shell.replace(marker, () => css));
NODE
  printf '<script id="map-libraries">\n'
  cat "$LIB_JS"
  printf '</script>\n<script id="map-app">\n'
  cat "$MINJS"
  printf '\n</script>\n'
} > "$TMPDIR_BUILD/index.html"
cp "$TMPDIR_BUILD/index.html" dist/index.html
printf '构建完成：dist/index.html（%s）\n' "${MODE}"
