  // 三叠远岫共用纸色，轮廓和干笔细纹各自沿同一个周期采样。
  let pendingFarHillsSeason = null;
  function createFarHills(element, horizon) {
    const width = 2400, height = 260, turn = 2 * Math.PI;
    const horizonData = horizon ?? (typeof GEO !== 'undefined' ? GEO.horizon : null);
    const horizonBytes = horizonData?.q && horizonData?.bins === 360
      ? (typeof decodeBase64 === 'function' ? decodeBase64(horizonData.q) : Uint8Array.from(atob(horizonData.q), c => c.charCodeAt(0)))
      : null;
    const useHorizon = Boolean(horizonBytes && horizonBytes.length >= 1080);
    element.replaceChildren();
    const footAlpha = Uint8ClampedArray.from({length: height}, (_, y) =>
      255 * (1 - THREE.MathUtils.smoothstep(y, height * .58, height - 1)));
    function normalizeSeason(cfg) {
      return {
        washScale: Number.isFinite(cfg?.washScale) ? cfg.washScale : 1,
        ochre: Number.isFinite(cfg?.ochre) ? cfg.ochre : 0,
        ridgeBlank: Number.isFinite(cfg?.ridgeBlank) ? cfg.ridgeBlank : 0,
        cloudGain: Number.isFinite(cfg?.cloudGain) ? cfg.cloudGain : 1
      };
    }
    let disposed = false, previousAngle, angle = 0, opacity = 0, scale = 1, paintGen = 0;
    let currentSeason = normalizeSeason(pendingFarHillsSeason);
    function buildBand(layer, speed, ink) {
      const crest = new Float32Array(width);
      const dryBuf = new Float32Array(width);
      const cloudYBuf = new Float32Array(width);
      const cloudMaskBuf = new Float32Array(width);
      function noise(x, cells, salt) {
        const p = x * cells / width, cell = Math.floor(p), f = p - cell;
        function sample(i) {
          const n = Math.sin((i % cells) * 127.1 + salt * 311.7 + layer * 71.3) * 43758.5453;
          return (n - Math.floor(n)) * 2 - 1;
        }
        return THREE.MathUtils.lerp(sample(cell), sample(cell + 1), f * f * (3 - 2 * f));
      }
      const ringOffset = (2 - layer) * 360;
      // 单个方位的最高点可能只占一格。沿环形方位做对称低通，保留山脉走向，消除尖齿。
      const ridge = useHorizon && Float32Array.from({length:360}, (_,i) => {
        const read = d => horizonBytes[ringOffset+(i+360+d)%360];
        const radius = 8-layer;
        let sum = radius*read(0);
        for (let d=1; d<radius; d++) sum += (radius-d)*(read(d)+read(-d));
        return sum/(radius*radius*255);
      });
      for (let x = 0; x < width; x++) {
        if (useHorizon) {
          // 周期 Catmull-Rom 插值采样 360° 真实远山仰角包络（layer=0 最远环，layer=2 最近环）。
          const deg = ((x / width - 0.15) * 360 + 360) % 360;
          const i1 = Math.floor(deg) % 360, f = deg - Math.floor(deg);
          const p0 = ridge[(i1+359)%360], p1 = ridge[i1];
          const p2 = ridge[(i1+1)%360], p3 = ridge[(i1+2)%360];
          const f2 = f * f, f3 = f2 * f;
          const hNorm = THREE.MathUtils.clamp(
            0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f2 + (-p0 + 3 * p1 - 3 * p2 + p3) * f3),
            0, 1
          );
          const raw = 122 - hNorm * (50 + 6 * (2 - layer))
            + (3 + 3.2 * hNorm) * noise(x, 39, 3) + 1.35 * noise(x, 89, 4) + .75 * noise(x, 361, 5);
          crest[x] = THREE.MathUtils.clamp(raw, 36, 136);
        } else {
          // 长卷主次峰包络：三段错落的主山脉之间留出低平山口，破除等高锯齿感。
          const macro = .5 + .5 * noise(x, 3, 9 + layer * 2);
          const env = .34 + .96 * Math.pow(macro, 1.45);
          const asym = .4 * noise(x + 90, 5, 11 + layer);
          const raw = 88 - 16 * (env - .5) + env * ((23 + 9 * layer) * noise(x, 6, 1) + 15 * noise(x, 17, 2) + 7 * asym)
            + (5 + 2 * env) * noise(x, 39, 3) + 2.6 * noise(x, 89, 4) + 1.2 * noise(x, 361, 5);
          crest[x] = THREE.MathUtils.clamp(raw, 34, 138);
        }
        dryBuf[x] = .42 + .58 * (.5 + .5 * noise(x, 811, 6));
        cloudYBuf[x] = crest[x] + 24 + 19 * noise(x, 5, 13);
        cloudMaskBuf[x] = layer > 0 ? Math.max(0, noise(x, 4, 17) + .30) : Math.max(0, noise(x, 3, 21) * .55);
      }
      const node = document.createElement('div');
      node.className = 'far-hill'; node.dataset.layer = layer;
      element.append(node);
      return { layer, ink, node, crest, dryBuf, cloudYBuf, cloudMaskBuf, speed, url: null, top: 0, shift: 0, tile: width };
    }
    function paintBand(band, cfg, gen, sync = false) {
      const canvas = document.createElement('canvas');
      canvas.width = width; canvas.height = height;
      const ctx = canvas.getContext('2d'), pixels = ctx.createImageData(width, height);
      const { layer, ink, crest, dryBuf, cloudYBuf, cloudMaskBuf, node } = band;
      const { washScale, ochre, ridgeBlank, cloudGain } = cfg;
      // 远岫空气透视：最远一层微带花青冷雾，近一层渐暖入浅绛墨色
      const coolShift = (2 - layer) * 8;
      const rDrop = 211 - 46 * ochre + coolShift, gDrop = 209 - 18 * ochre + coolShift * .35, bDrop = 203 + 22 * ochre - coolShift * .7;
      for (let x = 0; x < width; x++) {
        const c = crest[x], edge = Math.floor(c), dry = dryBuf[x];
        const slope = crest[(x + 4) % width] - crest[(x - 4 + width) % width];
        const shadeGain = 1 + THREE.MathUtils.clamp(slope * .035, -.14, .24);
        const cloudY = cloudYBuf[x], cloudMask = cloudMaskBuf[x];
        for (let y = edge; y < height; y++) {
          const depth = THREE.MathUtils.clamp((y - c) / (height * .6 - c), 0, 1);
          // 顺山势斜向水墨晕染，避免垂直纯梯度感
          const diag = .5 + .5 * Math.sin(x * .065 - y * .135 + 2.8 * dry);
          const bodyTexture = .88 + .22 * diag * (1 - depth * .6);
          let wash = ink * washScale * shadeGain * bodyTexture * (1 - THREE.MathUtils.smoothstep(depth, 0, 1));
          // 山脊飞白重墨（向阳断笔、背阴连笔），山腰断续横云（云断）。
          if (y <= edge + 1) {
            const spineDry = THREE.MathUtils.clamp((dry - .15) * 1.25 + (slope > 0 ? .22 : -.08), .35, 1.35);
            wash = Math.min(.42 * washScale, wash * (1.28 + .32 * dry) * spineDry);
          }
          if (cloudMask > 0) {
            const bandMask = Math.exp(-(((y - cloudY) / 14) ** 2)) * Math.min(1, cloudMask);
            wash *= Math.max(0, 1 - .62 * cloudGain * bandMask);
          }
          if (ridgeBlank > 0 && depth < .22) {
            const snowCap = 1 - THREE.MathUtils.smoothstep(depth, 0, .22);
            wash *= Math.max(0, 1 - ridgeBlank * snowCap * (y <= edge ? .58 : .86));
          }
          wash = THREE.MathUtils.clamp(wash, 0, 1);
          const i = (y * width + x) * 4;
          pixels.data[i] = Math.max(0, Math.min(242, 242 - rDrop * wash));
          pixels.data[i + 1] = Math.max(0, Math.min(239, 239 - gDrop * wash));
          pixels.data[i + 2] = Math.max(0, Math.min(230, 230 - bDrop * wash));
          pixels.data[i + 3] = y === edge ? (1 - (c - edge)) * 255 * dry : footAlpha[y];
        }
      }
      ctx.putImageData(pixels, 0, 0);
      if (sync) {
        const prev = band.url;
        band.url = null;
        node.style.backgroundImage = 'url(' + canvas.toDataURL('image/png') + ')';
        if (prev) URL.revokeObjectURL(prev);
        return;
      }
      // 轮廓在首帧前可查询，PNG 编码交给浏览器；失败清理或新卷覆盖后迟到的回调不再创建 URL。
      canvas.toBlob(blob => {
        if (!blob || disposed || gen !== paintGen) return;
        const prev = band.url;
        band.url = URL.createObjectURL(blob);
        node.style.backgroundImage = 'url(' + band.url + ')';
        if (prev) URL.revokeObjectURL(prev);
      });
    }
    const bands = [buildBand(0, .35, .11), buildBand(1, .6, .17), buildBand(2, 1, .25)];
    paintGen++;
    for (const band of bands) paintBand(band, currentSeason, paintGen);
    const maxRise = Math.max(...bands.map((band, i) => 204 - 29 * i - Math.min(...band.crest)));
    return {
      update({ horizonY, azimuth, fit, streetView, height: screenHeight, sunDiameter = 0 }) {
        // 方位角跨过 ±π 时接续上一帧；每绕一周各层都恰好走完自己的瓦片。
        const delta = azimuth - (previousAngle ?? 0);
        angle += Math.atan2(Math.sin(delta), Math.cos(delta));
        previousAngle = azimuth;
        opacity = THREE.MathUtils.smoothstep(fit, .2, .6) * (1 - streetView);
        element.style.opacity = opacity;
        if (!opacity) return;
        // 留足整个日盘的高度，整条山带等比收低，旋转时山形不会跟着太阳起伏。
        const rise = Math.max(0, horizonY - .85 * sunDiameter * fit - 4);
        scale = Math.min(1, screenHeight / 800, horizonY / 210, rise / maxRise);
        for (const [i, band] of bands.entries()) {
          band.tile = width * band.speed;
          band.shift = angle / turn * band.tile;
          band.top = horizonY - (204 - 29 * i) * scale;
          band.node.style.height = height * scale + 'px';
          band.node.style.backgroundSize = band.tile + 'px 100%';
          band.node.style.backgroundPositionX = band.shift + 'px';
          band.node.style.transform = 'translateY(' + band.top + 'px)';
        }
      },
      setSeason(cfg) {
        if (disposed) return false;
        const next = normalizeSeason(cfg);
        if (next.washScale === currentSeason.washScale &&
            next.ochre === currentSeason.ochre &&
            next.ridgeBlank === currentSeason.ridgeBlank &&
            next.cloudGain === currentSeason.cloudGain) return false;
        currentSeason = next;
        pendingFarHillsSeason = next;
        const gen = ++paintGen;
        for (const band of bands) paintBand(band, currentSeason, gen);
        return true;
      },
      setSeasonSync(cfg) {
        if (disposed) return false;
        const next = normalizeSeason(cfg);
        const same = next.washScale === currentSeason.washScale &&
            next.ochre === currentSeason.ochre &&
            next.ridgeBlank === currentSeason.ridgeBlank &&
            next.cloudGain === currentSeason.cloudGain;
        currentSeason = next;
        pendingFarHillsSeason = next;
        const gen = ++paintGen;
        if (!same || bands.some(b => !b.node.style.backgroundImage || b.node.style.backgroundImage.includes('blob:'))) {
          for (const band of bands) paintBand(band, currentSeason, gen, true);
        }
        return true;
      },
      resetAngle() {
        previousAngle = undefined;
        angle = 0;
      },
      ridgeTopAt(x) {
        if (!opacity) return Infinity;
        return Math.min(...bands.map(band => {
          const u = (x - band.shift) / band.tile;
          const index = Math.floor((u - Math.floor(u)) * width) % width;
          return band.top + band.crest[index] * scale;
        }));
      },
      dispose() {
        disposed = true;
        for (const { url } of bands) if (url) URL.revokeObjectURL(url);
        element.replaceChildren();
      }
    };
  }
