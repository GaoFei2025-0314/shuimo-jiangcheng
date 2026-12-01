"""Generate the map's offline WOFF2 faces from pinned Google Fonts sources."""

from html.parser import HTMLParser
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unicodedata import category
from urllib.parse import quote

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


ROOT = Path(__file__).resolve().parents[2]
GOOGLE_FONTS = 'https://raw.githubusercontent.com/google/fonts/3be84ecb1cb6f259e6766badc72d86fcb28f5232/ofl'
FAMILIES = (
    ('ma-shan-zheng', 'mashanzheng', 'MaShanZheng-Regular.ttf', (None,)),
    ('noto-serif-sc', 'notoserifsc', 'NotoSerifSC[wght].ttf', (400, 600)),
)


class ShellText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.characters = set()
        self.raw_text = False

    def handle_starttag(self, tag, attrs):
        if tag in ('style', 'script'):
            self.raw_text = True
        for name, value in attrs:
            if value and name in ('aria-label', 'alt', 'title', 'placeholder'):
                self.characters.update(value)

    def handle_endtag(self, tag):
        if tag in ('style', 'script'):
            self.raw_text = False

    def handle_data(self, data):
        if not self.raw_text:
            self.characters.update(data)


def page_codepoints():
    shell = ShellText()
    shell.feed((ROOT / 'src/00-shell.html').read_text(encoding='utf-8'))
    shell.close()
    # Use the JS tokenizer already installed with Terser, including for generated data.
    strings = subprocess.run(['node', '-e', """
const { readdirSync, readFileSync } = require('node:fs');
const { tokenizer } = require('node:module').createRequire(require.resolve('terser'))('acorn');
const characters = new Set();
for (const file of readdirSync('src').filter(name => name.endsWith('.js'))) {
  const tokens = tokenizer(readFileSync('src/' + file, 'utf8'), { ecmaVersion: 'latest' });
  for (const { type, value } of tokens) {
    if (type.label === 'string' || type.label === 'template') {
      for (const char of value) characters.add(char);
    }
  }
}
process.stdout.write([...characters].join(''));
"""], cwd=ROOT, check=True, stdout=subprocess.PIPE, encoding='utf-8')
    return {ord(char) for char in shell.characters.union(strings.stdout)
            if char.isprintable() or category(char) == 'Zs'}


def download(directory, family, file):
    path = directory / f'{family}-{file}'
    subprocess.run([
        'curl', '--fail', '--silent', '--show-error', '--location', '--max-time', '45',
        f'{GOOGLE_FONTS}/{family}/{quote(file)}', '--output', path,
    ], check=True)
    return path


def main():
    codepoints = page_codepoints()
    assets = ROOT / 'assets/fonts'
    with TemporaryDirectory(prefix='jiangcheng-fonts-') as temp:
        directory = Path(temp)
        files = []
        for slug, family, filename, weights in FAMILIES:
            source = download(directory, family, filename)
            license_path = download(directory, family, 'OFL.txt')
            files.append((license_path, ROOT / f'docs/{slug}-ofl.txt'))
            with TTFont(source, recalcTimestamp=False) as font:
                options = subset.Options()
                options.layout_features = ['*']  # Keep vertical punctuation and localized forms.
                subsetter = subset.Subsetter(options=options)
                subsetter.populate(unicodes=codepoints)
                subsetter.subset(font)
                for weight in weights:
                    face = font
                    if weight is not None:
                        face = instantiateVariableFont(font, {'wght': weight}, updateFontNames=True)
                    face.flavor = 'woff2'
                    name = f'{slug}.woff2' if weight is None else f'{slug}-{weight}.woff2'
                    output = directory / name
                    face.save(output)
                    files.append((output, assets / name))
                    print(f'{name}：{len(face.getBestCmap())} 个字符，{output.stat().st_size} 字节')
        assets.mkdir(exist_ok=True)
        for source, destination in files:
            destination.write_bytes(source.read_bytes())


if __name__ == '__main__':
    main()
