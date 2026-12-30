// 画面经营的度量：在浏览器里解码截图，按 OKLab 统计明度三值占比、彩度与焦点的细节集中度。
// region 用 0–1 的相对坐标，exclude 挖掉题诗等界面墨色；focus 是画心圆（相对宽度的半径）。
function measureInPage({ dataUrl, region, exclude, focus }) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onerror = () => reject(new Error('screenshot did not decode'));
    image.onload = () => {
      const W = image.naturalWidth, H = image.naturalHeight;
      const canvas = document.createElement('canvas');
      canvas.width = W; canvas.height = H;
      const context = canvas.getContext('2d', { willReadFrequently: true });
      context.drawImage(image, 0, 0);
      const px = context.getImageData(0, 0, W, H).data;
      const linear = c => { c /= 255; return c <= .04045 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4); };
      const table = new Float32Array(256).map((_, i) => linear(i));
      const L = new Float32Array(W * H), inside = new Uint8Array(W * H);
      const box = r => [Math.round(r[0] * W), Math.round(r[1] * H), Math.round(r[2] * W), Math.round(r[3] * H)];
      const [x0, y0, x1, y1] = box(region);
      const holes = (exclude || []).map(box);
      let count = 0, dark = 0, black = 0, light = 0, offPalette = 0, coloured = 0;
      const chromas = [];
      for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
        if (holes.some(([a, b, c, d]) => x >= a && x < c && y >= b && y < d)) continue;
        const i = y * W + x, o = i * 4;
        const r = table[px[o]], g = table[px[o + 1]], b = table[px[o + 2]];
        const l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b);
        const m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b);
        const s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b);
        const lightness = .2104542553 * l + .7936177850 * m - .0040720468 * s;
        const A = 1.9779984951 * l - 2.4285922050 * m + .4505937099 * s;
        const B = .0259040371 * l + .7827717662 * m - .8086757660 * s;
        const chroma = Math.hypot(A, B);
        L[i] = lightness; inside[i] = 1; count++;
        if (lightness < .32) black++;
        if (lightness < .55) dark++;
        else if (lightness > .88) light++;
        chromas.push(chroma);
        if (chroma > .035) {
          coloured++;
          // 浅绛色谱：赭石（暖黄红，约 30–95°）与花青（冷青蓝，约 180–265°）；朱砂（0–40°）只计入印章所在的挖空区之外的超标。
          const hue = (Math.atan2(B, A) * 180 / Math.PI + 360) % 360;
          const ochre = hue >= 30 && hue <= 100, indigo = hue >= 170 && hue <= 270;
          if (!ochre && !indigo) offPalette++;
        }
      }
      chromas.sort((a, b) => a - b);
      // 细节：明度梯度的能量，分别在画心圆内与圆外取平均。
      let inEnergy = 0, inCount = 0, outEnergy = 0, outCount = 0;
      const fx = focus[0] * W, fy = focus[1] * H, fr = focus[2] * W;
      for (let y = y0 + 1; y < y1 - 1; y++) for (let x = x0 + 1; x < x1 - 1; x++) {
        const i = y * W + x;
        if (!inside[i] || !inside[i - 1] || !inside[i + 1] || !inside[i - W] || !inside[i + W]) continue;
        const e = Math.abs(L[i + 1] - L[i - 1]) + Math.abs(L[i + W] - L[i - W]);
        if (Math.hypot(x - fx, y - fy) < fr) { inEnergy += e; inCount++; } else { outEnergy += e; outCount++; }
      }
      const focusDetail = inEnergy / Math.max(1, inCount), restDetail = outEnergy / Math.max(1, outCount);
      resolve({
        black: black / count, dark: dark / count, light: light / count, mid: 1 - (dark + light) / count,
        chroma99: chromas[Math.floor(chromas.length * .99)] || 0,
        offPalette: offPalette / Math.max(1, coloured), coloured: coloured / count,
        focusDetail, restDetail, concentration: focusDetail / Math.max(1e-6, restDetail)
      });
    };
    image.src = dataUrl;
  });
}

// 桌面 1440×900 的地图区域：去掉底部导览，挖掉右侧题诗与左上题名。
const DESKTOP = {
  region: [0, .16, 1, .79],
  exclude: [[.80, .08, .99, .42], [0, 0, .27, .17]]
};

async function measure(page, png, frame) {
  const dataUrl = 'data:image/png;base64,' + png.toString('base64');
  return page.evaluate(measureInPage, { dataUrl, ...DESKTOP, ...frame });
}

module.exports = { measure, measureInPage, DESKTOP };
