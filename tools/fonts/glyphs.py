"""Write the landmark inscriptions as simplified polygon outlines.

Downloads the pinned LXGW WenKai TC Medium release, flattens each TrueType contour and
thins the points with Douglas-Peucker, so a raised glyph stays near 600 triangles.
Writes tools/blender/glyphs.gen.py; Blender only reads that file.

    python3 -m venv .scratch/fonts/venv
    .scratch/fonts/venv/bin/python -m pip install fonttools==4.69.1
    .scratch/fonts/venv/bin/python tools/fonts/glyphs.py [path/to/LXGWWenKaiTC-Medium.ttf]
"""

from math import hypot
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont


ROOT = Path(__file__).resolve().parents[2]
RELEASE = 'https://github.com/lxgw/LxgwWenkaiTC/releases/download/v1.530/LXGWWenKaiTC-Medium.ttf'
TARGET = ROOT / 'tools/blender/glyphs.gen.py'
# Top-floor boards are seen in the atlas close-ups; the ground-floor boards stay small.
INSCRIPTIONS = {
    'top': ('黃鶴樓', '楚天極目', '南維高拱', '北斗平臨'),
    'ground': ('氣吞雲夢', '簾捲乾坤', '勢連衡嶽', '雲橫九派'),
    # Wuhan Yangtze River Bridge: the carved bridgehead tablet and its date column.
    'bridge': ('長江大橋',),
    'bridgeDate': ('一九五七年十月',),
    'yingwuzhou': ('鸚鵡洲長江大橋',),
    'chutian': ('楚天臺',),
    'qingchuan': ('晴川閣',),
    'customs': ('江漢關',),
    'honglou': ('鄂軍都督府',),
    'lake': ('行吟閣',),
    'xingyinCouplet': ('集芙蓉以為裳又樹蕙之百畝', '帥雲霓而來御將往觀乎四荒',),
    'parkGate': ('三楚一樓', '江山入畫',),
    'parkPavilions': ('瞰川', '攬虹',),
    'baotong': ('寶通禪寺', '大雄寶殿',),
    'qintai': ('古琴臺', '高山流水', '琴臺', '印心石屋', '高山流水詩千首', '明月清風酒一船',),
    'guiyuan': ('藏經閣', '歸元禪寺', '應如是觀', '歸元古剎', '羅漢堂',),
    'tiemen': ('鐵門關',),
    # Additional landmarks. Keep old outlines at their original tolerances.
    'dazhimen': ('京漢火車站',),
    'wuhanstation': ('武汉站',),
    'xinhaisouth': ('辛亥革命博物馆',),
    'yuji': ('禹稷行宮', '萬世蒙澤', '陳常', '錫範'),
    'yubei': ('禹碑亭', '龍畫旁分結構古', '螺書匾刻戈鋒銛'),
    'whugate': ('國立武漢大學',),
    'whuadmin': ('武汉大学',),
    'qiyimen': ('起義門',),
    'baiyun': ('白雲閣', '視通萬里'),
    'luomei': ('落梅軒',),
    'changchun': ('長春觀', '妙門', '玄境', '名山藏古觀', '盛世樂長春', '太清殿', '七眞殿', '地步天機', '會仙橋', '三皇殿', '元辰殿', '呂祖殿'),
    'chugate': ('楚城',),
    'chumarket': ('楚市', '今楚日月城'),
    'second': ('武汉长江二桥',),
    'gude': ('佛',),
    'hankouart': ('武汉美术馆', '金城銀行'),
    'qinart': ('武汉美术馆琴台馆',),
    'qinopera': ('售票厅',),
    'jianghanhotel': ('江汉饭店',),
    'yangsigang': ('杨泗港长江大桥',),
    'baotongHall': ('慈航普渡', '名甲海內'),
    'whmuseum': ('武漢博物館',),
    'wuchangstation': ('武昌', '售票处'),
    'whscience': ('武汉科学技术馆', '武汉港', '方毅题'),
    'shanghaichurch': ('天主堂',),
    'eastlakeeye': ('东湖之眼',),
    'hubeiart': ('湖北美术馆',),
    'baishazhou': ('武汉白沙洲大桥',),
    'gutian': ('古田桥',),
    'yuehu': ('月湖桥',),
    'whiec': ('武汉国际博览中心', '汉厅'),
    'whicc': ('武汉洲际酒店', '武汉国际会议中心'),
    'minsheng': ('中国民生银行', '武汉分行'),
    'changfeng': ('長豐橋',),
    'changtian': ('長天樓',),
    'zhonghua': ('中华路趸1',),
    'parkYuefei': ('岳飛', '還我河山',
                   '遙望中原荒煙外許多城郭想當年花遮柳護鳳樓龍閣萬歲山前珠翠繞蓬壺殿裏笙歌作到而今鐵騎滿郊畿風塵惡'
                   '兵安在膏鋒鍔民安在填溝壑歎江山如故千村寥落何日請纓提銳旅一鞭直渡清河洛卻歸來再續漢陽遊騎黃鶴'),
    'park_seasons': ('煙繞鶴樓', '綠滿高觀', '荷風送香', '竹露滴清',
                     '白花浪濺', '紅葉林籠', '玉樹參差', '銀洲浩蕩'),
    'wanlin': ('万林艺术博物馆',),
    'hblibrary': ('湖北省图书馆',),
    'hongshanhall': ('洪山礼堂',),
    'hankoupost': ('中国邮政',),
    'shoujiang': ('受降堂',),
    'zhiyinhao': ('知音號',),
    'yangtzeculture': ('長江文明館',),
    'cugmuseum': ('中国地质大学逸夫博物馆',),
    'whuscience': ('理學院',),
    'zuel': ('文波楼',),
    'hzau': ('华中农学院',),
    'whut': ('武汉理工大学图书馆',),
    'hifa': ('湖北美术学院美术馆',),
    'ccnu': ('文華公書林', '爱我中华'),
    'hust': ('华中科技大学人工智能与自动化学院', '华中科技大学计算机科学与技术学院'),
    'wpu': ('武汉轻工大学', '图书馆'),
    'wust': ('沁湖体育馆',),
    'hbtcm': ('湖北中医药大学',),
    'wtu': ('图书馆', '圖書館'),
    'wsi': ('体育馆', '排球馆'),
    'hue': ('图书馆',),
    'whxy': ('陈一丹伉俪图书馆',),
    'wdu': ('体育馆',),
    'hbue': ('湖北经济学院',),
}
TOLERANCE = {'top': 7.0, 'ground': 11.0, 'bridge': 7.0, 'bridgeDate': 12.0, 'yingwuzhou': 8.0, 'chutian': 8.0, 'qingchuan': 8.0, 'customs': 7.0, 'honglou': 8.0, 'lake': 9.0, 'xingyinCouplet': 7.0, 'parkGate': 7.0, 'parkPavilions': 7.0, 'baotong': 9.0, 'qintai': 8.0, 'guiyuan': 9.0, 'tiemen': 7.0}


class Flatten(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.contours, self.points = [], []

    def _moveTo(self, p):
        self.points = [p]

    def _lineTo(self, p):
        self.points.append(p)

    def _qCurveToOne(self, p1, p2):
        p0 = self.points[-1]
        steps = max(2, round((hypot(*(a - b for a, b in zip(p0, p1)))
                              + hypot(*(a - b for a, b in zip(p1, p2)))) / 40))
        for i in range(1, steps + 1):
            t = i / steps
            self.points.append(tuple((1-t)**2 * a + 2*(1-t)*t * b + t*t * c
                                     for a, b, c in zip(p0, p1, p2)))

    def _curveToOne(self, p1, p2, p3):
        p0 = self.points[-1]
        for i in range(1, 9):
            t = i / 8
            self.points.append(tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d
                                     for a, b, c, d in zip(p0, p1, p2, p3)))

    def _closePath(self):
        if len(self.points) > 1 and self.points[0] == self.points[-1]:
            self.points.pop()
        self.contours.append(self.points)
        self.points = []


def thin(points, tolerance):
    """Douglas-Peucker on a closed loop, anchored at its two most distant points."""
    def keep(first, last, out):
        a, b = points[first], points[last % len(points)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy) or 1
        worst, index = 0, None
        for i in range(first + 1, last):
            p = points[i]
            d = abs(dx * (a[1] - p[1]) - dy * (a[0] - p[0])) / length
            if d > worst:
                worst, index = d, i
        if index is not None and worst > tolerance:
            keep(first, index, out)
            keep(index, last, out)
        else:
            out.append(a)

    far = max(range(len(points)), key=lambda i: hypot(points[i][0] - points[0][0],
                                                       points[i][1] - points[0][1]))
    out = []
    keep(0, far, out)
    keep(far, len(points), out)
    return out


# LXGW WenKai TC Medium 1.530. A few simplified brush tips cross the
# neighbor's boundary. In 夢往觀鐵護續 this also happens before thinning.
# Keep the same number of points and separate only those tips. Three
# one-unit offsets in 還橫甲 avoid collinear cap triangles on export.
TIP_CORRECTIONS = {
    '黃': {(387, 502): (387, 506)},
    '鶴': {(513, 33): (508, 34)},
    '夢': {(425, 579): (425, 583), (562, 588): (562, 591), (536, 588): (536, 589)},
    '洲': {(815, 329): (812, 329)},
    '往': {(582, 524): (582, 520)},
    '觀': {(519, -6): (517, -4), (544, 14): (542, 17), (368, 597): (369, 606), (562, 694): (560, 694)},
    '藏': {(632, 46): (627, 50)},
    '鐵': {(279, 102): (282, 102), (376, 528): (374, 535), (594, 306): (594, 300)},
    '步': {(524, 150): (522, 153)},
    '機': {(674, 429): (676, 429)},
    '题': {(517, 44): (519, 52)},
    '還': {(489, 44): (490, 48), (501, 284): (501, 283)},
    '橫': {(628, 327): (628, 326)},
    '甲': {(454, 480): (454, 479)},
    '護': {(475, 198): (475, 202), (522, 144): (522, 136), (547, 140): (547, 137)},
    '珠': {(406, 401): (406, 406)},
    '騎': {(357, 147): (354, 147)},
    '續': {(471, 357): (471, 353), (504, 421): (504, 426), (583, 58): (583, 55),
          (604, 58): (604, 55), (865, 473): (858, 473), (851, 440): (858, 440),
          (859, 534): (863, 534)},
}

# In these counters, the ray from the first point touches a concave corner
# of the surrounding outline. Start the same loop one vertex later to keep
# Blender's 2D curve extruder from turning the counter walls inside out.
COUNTER_STARTS = {'攬': (700, 544), '寶': (507, 544), '煙': (839, 526)}


def adjust_contour(char, points):
    changes = TIP_CORRECTIONS.get(char, {})
    loop = [changes.get(p, p) for p in points]
    if loop and loop[0] == COUNTER_STARTS.get(char):
        loop = loop[1:] + loop[:1]
    return loop


def outlines(font, char, tolerance):
    glyphs = font.getGlyphSet()
    pen = Flatten(glyphs)
    glyphs[font.getBestCmap()[ord(char)]].draw(pen)
    loops = []
    for contour in pen.contours:
        loop = adjust_contour(char, [(round(x), round(y)) for x, y in thin(contour, tolerance)])
        # Rounding can repeat a point; drop slivers that would fill to nothing.
        loop = [p for i, p in enumerate(loop) if p != loop[i - 1]]
        if len(loop) >= 3:
            loops.append(' '.join(f'{x},{y}' for x, y in loop))
    return tuple(loops)


def main():
    with TemporaryDirectory(prefix='tower-glyphs-') as temp:
        path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(temp) / 'wenkai-tc.ttf'
        if not path.exists():
            subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location',
                            '--max-time', '180', RELEASE, '--output', path], check=True)
        font = TTFont(path)
        assert font['head'].unitsPerEm == 1000
        table = {}
        for tier, texts in INSCRIPTIONS.items():
            for char in dict.fromkeys(''.join(texts)):
                table.setdefault(char, outlines(font, char, TOLERANCE.get(tier, 8.0)))
    lines = [
        '"""Generated by tools/fonts/glyphs.py; do not edit."""',
        '# Outlines from LXGW WenKai TC Medium v1.530, (c) The LXGW WenKai Project Authors.',
        '# https://github.com/lxgw/LxgwWenkaiTC - SIL Open Font License 1.1, see docs/wenkai-license.txt.',
        '# Font units: 1000 per em, y up. Each glyph is a tuple of closed "x,y x,y ..." loops.',
        '',
        f'INSCRIPTIONS = {INSCRIPTIONS!r}',
        '',
        'GLYPHS = {',
    ]
    for char, loops in table.items():
        lines.append(f'    {char!r}: (')
        lines.extend(f'        {loop!r},' for loop in loops)
        lines.append('    ),')
    lines.append('}')
    TARGET.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    points = sum(loop.count(' ') + 1 for loops in table.values() for loop in loops)
    print(f'{len(table)} glyphs, {points} outline points -> {TARGET.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
