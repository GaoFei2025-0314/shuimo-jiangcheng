  // 景点三端名称单一事实来源（规则 A：导览用简称，竖牌与标题用全称，共享核心关键字）。
  const SITE_NAMES = {
    home:       { nav: '全城',       mark: null,         title: '两江四岸' },
    core:       { nav: '两江',       mark: null,         title: '龟蛇锁大江' },
    tower:      { nav: '黄鹤楼',     mark: '黄鹤楼',     title: '黄鹤楼' },
    bridge:     { nav: '长江大桥',   mark: '长江大桥',   title: '武汉长江大桥' },
    qc:         { nav: '晴川阁',     mark: '晴川阁',     title: '晴川阁' },
    tv:         { nav: '电视塔',     mark: '龟山电视塔', title: '龟山电视塔' },
    customs:    { nav: '江汉关',     mark: '江汉关',     title: '江汉关' },
    wuda:       { nav: '武大',       mark: '武大樱园',   title: '武大 · 老斋舍' },
    xingyin:    { nav: null,         mark: '行吟阁',     title: '东湖 · 行吟阁' },
    lake:       { nav: '东湖',       mark: null,         title: '东湖' },
    chutian:    { nav: null,         mark: '楚天台',     title: '东湖 · 楚天台' },
    hongshan:   { nav: '洪山',       mark: '洪山宝塔',   title: '洪山宝塔 · 宝通禅寺' },
    watertower: { nav: '水塔',       mark: '汉口水塔',   title: '汉口水塔' },
    museum:     { nav: '省博',       mark: '省博物馆',   title: '湖北省博物馆' },
    honglou:    { nav: '红楼',       mark: '红楼',       title: '红楼' },
    yingwuzhou: { nav: '鹦鹉洲大桥', mark: '鹦鹉洲大桥', title: '鹦鹉洲长江大桥' },
    guiyuan:    { nav: '归元寺',     mark: '归元寺',     title: '归元禅寺' },
    qintai:     { nav: '古琴台',     mark: '古琴台',     title: '古琴台' }
  };

  for (const [key, { title, mark }] of Object.entries(ATLAS_SITES)) {
    if (exhibitKey(key) !== key) continue;
    SITE_NAMES[key] = { nav: null, mark, title };
    Object.assign(LANDMARK_PLATES, ATLAS_MODELS[key].plates);
  }

  // 屏幕排版独立于场景动画：只有镜头、焦点或界面变化时才重新投影。
  function createMapOverlays(camera, controls, onSelect, buttons) {
    const labelBox = document.getElementById('labels');
    // 汉水题记落在实测河心上：取 GEO.hanshui 中离该经度最近的一点，数据重生成后也跟着走
    const hanLabel = lon => GEO.hanshui.reduce((a, p) => Math.abs(p[0] - lon) < Math.abs(a[0] - lon) ? p : a).slice(0, 2);
    // 拉远到整幅地块后，把三镇题在各自腹地，东湖仍题在实测湖面。
    const overviewAnchors = {
      '汉口': V(-700, 1, -1500), '汉阳': V(-1320, 1, 900), '武昌': V(1280, 1, 1550),
      '东湖': V(lakeC.x, 1, lakeC.z)
    };
    // 市界的西北、东南均比测绘矩形窄，三镇题字收回各自岸内。
    const pedestalAnchors = {
      '汉口': V(-20, 1, -935), '汉阳': V(-660, 1, 208), '武昌': V(175, 1, 745),
      '东湖': overviewAnchors['东湖']
    };
    const LABELS = [
      ['汉口', 114.2820, 30.5990, 'town', 26],
      ['汉阳', 114.2610, 30.5430, 'town', 18],
      ['武昌', 114.3220, 30.5330, 'town', 20],
      ['长江', 114.2905, 30.5700, 'water', 4],
      ['汉水', ...hanLabel(114.2470), 'water', 4],
      ['东湖', 114.3880, 30.5605, 'water', 4],
      ['南岸嘴', 114.2838, 30.5628, 'hill', 8],
      ['蛇山', 114.3085, 30.5458, 'hill', 26],
      ['龟山', 114.2700, 30.5562, 'hill', 30],
      ['珞珈山', 114.3655, 30.5372, 'hill', 28],
      ['磨山', 114.4174, 30.5524, 'hill', 30]
    ].map(L => {
      const el = document.createElement('b'); el.className = L[3]; el.textContent = L[0];
      labelBox.appendChild(el);
      const p = geo(L[1], L[2]);
      const h = HILL[L[0]];                               // 山名题在该山最高处之上 7 个单位，随实测山高
      const y = L[3] === 'hill' ? (h ? LAND_Y + h.f.a.reduce((m, v) => Math.max(m, v), 0) : terrainTop(p.x, p.z)) + 7 : L[4];
      return { el, v: new THREE.Vector3(p.x, y, p.z), kind: L[3], overview: overviewAnchors[L[0]], pedestal: pedestalAnchors[L[0]] };
    });
    /* 地标竖牌 */
    const markBox = document.getElementById('marks');
    // 竖牌挂在模型包围盒顶上 5 个单位——山高改自实测后，写死的高度会插进楼里。
    // 一级地标全城可见；二级地标只在推近后浮现，免得全城视角挤成一片
    const FAR = { 1: [1500, 2100], 2: [650, 950], 3: [250, 460] };
    const MARKS = [
      ['tower', tower, 1], ['bridge', bridge, 1], ['qc', qc, 1], ['tv', tv, 1],
      ['customs', customs, 1], ['wuda', wuda, 1], ['chutian', chutian, 1], ['xingyin', xingyin, 2],
      ['hongshan', hongshan, 2], ['watertower', watertower, 2], ['museum', museum, 2],
      ['honglou', honglou, 2], ['yingwuzhou', yingwuzhou, 2], ['guiyuan', guiyuan, 2], ['qintai', qintai, 2],
      ...Array.from(cityAtlas.sites.values(), site => [site.key, site.base, 3])
        .filter(([key]) => exhibitKey(key) === key)
    ].map(([key, model, tier]) => {
      const label = SITE_NAMES[key].mark;
      const el = document.createElement('button');
      el.type = 'button'; el.className = 'mark'; el.setAttribute('aria-label', '移至' + label);
      el.innerHTML = '<span class="plate">' + [...label].map(c => '<i>' + c + '</i>').join('') + '</span>'
                   + '<span class="stem"></span><span class="dot"></span>';
      el.addEventListener('click', () => onSelect(key));
      markBox.appendChild(el);
      const top = (cityAtlas.sites.get(key)?.bounds || new THREE.Box3().setFromObject(model)).max.y;
      return { el, key, tier, v: new THREE.Vector3(model.position.x, top + 5, model.position.z) };
    });
    let entering = true;
    function setMarkVisibility(mark, visible, opacity) {
      const interactive = visible && !entering;
      if (!interactive && document.activeElement === mark.el) {
        const key = ['chutian','xingyin'].includes(mark.key) ? 'lake' : mark.key;
        const button = buttons.find(b => b.dataset.view === key) || document.getElementById('atlas-open');
        if (button) {
          button.focus({ preventScroll: true });
          button.scrollIntoView({ block: 'nearest', inline: 'nearest' });
        }
      }
      mark.el.disabled = !interactive;
      mark.el.tabIndex = interactive ? 0 : -1;
      mark.el.setAttribute('aria-hidden', String(!interactive));
      mark.el.style.visibility = visible ? 'visible' : 'hidden';
      mark.el.style.opacity = visible ? opacity.toFixed(3) : '0';
      mark.el.style.pointerEvents = interactive ? 'auto' : 'none';
    }
    const RANGE = { town: [340, 3200], water: [140, 2800], hill: [70, 1000] };
    const projV = new THREE.Vector3();
    const gap = 8;
    const collides = (a, b) => a.left < b.right + gap && a.right + gap > b.left && a.top < b.bottom + gap && a.bottom + gap > b.top;
    const within = (r, w, h) => r.left >= gap && r.right <= w - gap && r.top >= gap && r.bottom <= h - gap;
    function screenRect(item, centered, point = item.v) {
      projV.copy(point).project(camera);
      const x = Math.round((projV.x * .5 + .5) * viewportWidth * 10) / 10;
      const y = Math.round((-projV.y * .5 + .5) * viewportHeight * 10) / 10;
      return { x, y, left: x - item.width / 2, right: x + item.width / 2,
        top: y - item.height * (centered ? .5 : 1), bottom: y + (centered ? item.height / 2 : 0),
        inDepth: projV.z >= -1 && projV.z <= 1 };
    }
    const towerSilhouette = new THREE.Box3().setFromObject(tower);
    // 三镇大字不压在两座高耸地标上（曾有「汉口」正叠在电视塔球体上）。
    const townObstacles = [towerSilhouette, new THREE.Box3().setFromObject(tv)];
    const tvPodium = new THREE.Box3().setFromObject(tv);
    tvPodium.min.y = tv.position.y;
    tvPodium.max.y = tv.position.y + tv.scale.y * 21.90; // 环屏上沿（米）
    const projectedTower = new THREE.Box3(), projection = new THREE.Matrix4();
    const coreSubjects = new Set(['tower', 'tv', 'bridge', 'qc']);
    const lakeSubjects = new Set(['chutian', 'xingyin']);
    const lakeOrder = [...MARKS].sort((a,b) => Number(lakeSubjects.has(b.key)) - Number(lakeSubjects.has(a.key)));
    // 一桥视角只有一个牌位，先标远处的鹦鹉洲大桥，避免蛇山高度决定显示哪座地标。
    const bridgeOrder = [...MARKS].sort((a,b) => Number(b.key === 'yingwuzhou') - Number(a.key === 'yingwuzhou'));
    // At the river junction, keep the two crossing points legible from either bank.
    const riverKeys = ['tower', 'bridge', 'tv', 'yingwuzhou', 'qc', 'customs'];
    const riverOrder = [...riverKeys.map(key => MARKS.find(m => m.key === key)),
      ...MARKS.filter(m => !riverKeys.includes(m.key))];
    function projectedRect(bounds, w, h) {
      projection.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
      const { min, max } = projectedTower.copy(bounds).applyMatrix4(projection);
      if (min.z <= -1 || max.z >= 1) return null;
      return { left: (1+min.x)*w/2, right: (1+max.x)*w/2,
        top: (1-max.y)*h/2, bottom: (1-min.y)*h/2 };
    }
    function drawMarks(w, h, activeView, blocks, farScale, fogFar) {
      const placed = [];
      let towerRect = null;
      if (activeView === 'bridge' || (w < h && activeView === 'tv')) towerRect = projectedRect(tvPodium, w, h);
      if (w < h && activeView === 'core') towerRect = projectedRect(towerSilhouette, w, h);
      const focused = MARKS.find(m => m.el === document.activeElement);
      const riverView = activeView === 'core';
      const overview = activeView === 'home';
      const fogCull = !overview && !riverView && activeView !== 'lake' && Number.isFinite(fogFar);
      const priority = activeView === 'lake' ? lakeOrder : activeView === 'bridge' ? bridgeOrder
        : riverView ? riverOrder : MARKS;
      const limit = riverView ? 4 : overview ? 3 : activeView === 'lake' ? 3 : 1;
      const ordered = focused ? [focused, ...priority.filter(m => m !== focused)] : priority;
      ordered.forEach(m => {
        const lakeSubject = activeView === 'lake' && lakeSubjects.has(m.key);
        const r = screenRect(m, false), d = camera.position.distanceTo(m.v), far = FAR[lakeSubject ? 1 : m.tier];
        // 远端按层级淡出，再随紧凑取景拉远的全城距离等比放宽；单景特写时浓雾外的竖牌一并隐去。
        const fogFactor = fogCull && m !== focused ? 1 - THREE.MathUtils.smoothstep(d, fogFar * .72, fogFar * .90) : 1;
        const o = THREE.MathUtils.smoothstep(d, 90, 170) * (1 - THREE.MathUtils.smoothstep(d, far[0] * farScale, far[1] * farScale)) * fogFactor;
        const relevant = m === focused || ((!riverView || riverKeys.includes(m.key)) && (!overview || m.tier === 1)
          && !(activeView === 'honglou' && m.key === 'tower'));
        const visible = relevant && placed.length < limit && o > .35 && m.key !== activeView && r.inDepth && within(r, w, h)
          && !(towerRect && (activeView === 'core' ? m.tier > 1 && m !== focused : m.key === 'qc')
            && collides(r, towerRect))
          && ![...blocks, ...placed].some(block => collides(r, block));
        setMarkVisibility(m, visible, o);
        if (!visible) return;
        m.el.classList.toggle('quiet', activeView === 'lake' ? !lakeSubject : m.tier > 1 || (activeView === 'core' && !coreSubjects.has(m.key)));
        m.el.style.transform = `translate(-50%,-100%) translate(${r.x}px,${r.y}px)`;
        placed.push(r);
      });
      // Reserve the real tower base for the painting when laying out bridge-view inscriptions.
      if (activeView === 'bridge' && towerRect) placed.push(towerRect);
      return placed;
    }
    const labelPoint = new THREE.Vector3();
    function drawLabels(w, h, marks, blocks, activeView, fogFar) {
      const placed = [];
      // 全城视角下两座地标只有几个像素，不作避让，免得三镇名被挡掉。
      const landmarks = activeView === 'home' ? [] : townObstacles.map(box => projectedRect(box, w, h)).filter(Boolean);
      const broadView = activeView === 'home' || activeView === 'core' || activeView === 'lake';
      const fogCull = !broadView && Number.isFinite(fogFar);
      const pedestal = baseMode === 'pedestal';
      const overview = activeView === 'home' && (w < h || pedestal)
        ? THREE.MathUtils.smoothstep(camera.position.distanceTo(controls.target), 2800, 4200) : 0;
      LABELS.forEach(L => {
        labelPoint.copy(L.v);
        if (L.overview) labelPoint.lerp(pedestal ? L.pedestal : L.overview, overview);
        const r = screenRect(L, true, labelPoint), d = camera.position.distanceTo(labelPoint), range = RANGE[L.kind];
        const cityOpacity = THREE.MathUtils.smoothstep(d, range[0] * .55, range[0]) * (1 - THREE.MathUtils.smoothstep(d, range[1], range[1] * 1.35));
        const fogFactor = fogCull ? 1 - THREE.MathUtils.smoothstep(d, fogFar * .72, fogFar * .90) : 1;
        const o = (L.overview ? Math.max(overview, cityOpacity) : cityOpacity) * fogFactor;
        const visible = (L.kind !== 'town' || broadView) && (activeView !== 'home' || L.kind !== 'hill') && !(activeView === 'qc' && L.el.textContent === '汉水') && o > .01 && L.width > 0 && r.inDepth && within(r, w, h)
          && ![...marks, ...blocks, ...placed, ...(L.kind === 'town' ? landmarks : [])].some(block => collides(r, block));
        L.el.style.visibility = visible ? 'visible' : 'hidden';
        L.el.style.opacity = visible ? o.toFixed(3) : '0';
        if (visible) {
          L.el.style.transform = `translate(-50%,-50%) translate(${r.x}px,${r.y}px)`;
          placed.push(r);
        }
      });
      return placed;
    }

    /* 罗盘与比例尺 */
    const compass = document.getElementById('compass'), dial = document.querySelector('#rose .dial');
    const sBar = document.getElementById('scaleBar'), sTxt = document.getElementById('scaleText');
    const resetView = document.getElementById('reset-view');
    const NICE = [5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
    let lastScaleDist = 0, scaleTimer = null;
    app.cleanups.push(() => clearTimeout(scaleTimer));
    function drawTools(h) {
      const az = Math.atan2(camera.position.x - controls.target.x, camera.position.z - controls.target.z) * 180 / Math.PI;
      dial.setAttribute('transform', `rotate(${az.toFixed(1)} 26 26)`);
      resetView.style.setProperty('--north-angle', `${az.toFixed(1)}deg`);
      const atNorth = Math.abs(az) < .5;
      const compassLabel = atNorth ? '已朝正北' : '转向正北';
      compass.setAttribute('aria-disabled', String(atNorth));
      if (compass.title !== compassLabel) {
        compass.title = compassLabel;
        compass.setAttribute('aria-label', compassLabel);
      }
      const dist = camera.position.distanceTo(controls.target);
      if (lastScaleDist > 0 && Math.abs(dist - lastScaleDist) / lastScaleDist > .015) {
        document.body.toggleAttribute('data-scaling', true);
        clearTimeout(scaleTimer);
        scaleTimer = setTimeout(() => document.body.toggleAttribute('data-scaling', false), 2200);
      }
      lastScaleDist = dist;
      const mPerPx = 2 * dist * Math.tan(camera.fov * Math.PI / 360) / h * MPU;
      let m = NICE[0];
      for (const n of NICE) { m = n; if (n / mPerPx >= 54) break; }
      sBar.style.width = Math.round(m / mPerPx) + 'px';
      sTxt.textContent = m >= 1000 ? (m / 1000) + ' 公里' : m + ' 米';
    }

    let sizesDirty = true, dirty = true, viewportWidth = 0, viewportHeight = 0, lastView, lastFocus, lastFog = -1;
    const lastWorld = new THREE.Matrix4(), lastProjection = new THREE.Matrix4();
    // OrbitControls 的球坐标往返可能产生极小的浮点误差，不应触发重新排版。
    const sameMatrix = (a, b) => a.elements.every((v, i) => Math.abs(v - b.elements[i]) < 1e-10);
    function invalidate() { sizesDirty = true; dirty = true; }
    markBox.addEventListener('animationend', invalidate);
    markBox.addEventListener('animationcancel', invalidate);
    const observer = new ResizeObserver(invalidate);
    [...MARKS, ...LABELS].forEach(item => observer.observe(item.el));
    app.cleanups.push(() => observer.disconnect());
    return {
      marks: MARKS, labels: LABELS,                        // 只供 ?debug 核对，运行时不经此读写
      invalidate,
      draw(w, h, activeView, blocks, farScale, fogFar = Infinity) {
        const focus = document.activeElement;
        if (!dirty && lastView === activeView && lastFocus === focus && Math.abs(fogFar - lastFog) < .5 && sameMatrix(lastWorld, camera.matrixWorld) && sameMatrix(lastProjection, camera.projectionMatrix)) return;
        entering = markBox.getAnimations().some(a => a.playState === 'running');
        viewportWidth = w; viewportHeight = h;
        if (sizesDirty) {
          [...MARKS, ...LABELS].forEach(item => {
            // 尺寸读取集中在写入之前；visibility:hidden 的牌签仍可测量。
            const r = item.el.getBoundingClientRect();
            item.width = r.width; item.height = r.height;
          });
          sizesDirty = false;
        }
        if (activeView === 'home') {
          const geography = drawLabels(w, h, [], blocks, activeView, fogFar);
          drawMarks(w, h, activeView, [...blocks, ...geography], farScale, fogFar);
        } else {
          const marks = drawMarks(w, h, activeView, blocks, farScale, fogFar);
          drawLabels(w, h, marks, blocks, activeView, fogFar);
        }
        drawTools(h);
        lastView = activeView; lastFocus = focus; lastFog = fogFar;
        lastWorld.copy(camera.matrixWorld); lastProjection.copy(camera.projectionMatrix);
        dirty = false;
      }
    };
  }
