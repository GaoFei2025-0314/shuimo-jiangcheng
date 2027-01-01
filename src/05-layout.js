  /* 导览与观画共用画幅计算。 */
  function createMapLayout(invalidate, onLeavePainting, onExitBridgeDetail, onClearTip) {
    const media = window.matchMedia('(max-width: 640px), (max-height: 500px)');
    const poem = document.getElementById('poem'), text = document.getElementById('cardText');
    const poemButton = document.getElementById('poem-toggle'), detailsButton = document.getElementById('details-toggle');
    const elements = ['title', 'poem', 'sound', 'map-actions', 'dock'].map(id => document.getElementById(id));
    const paintingButton = document.getElementById('painting-toggle'), walkOpen = document.getElementById('walk-open');
    const actions = document.getElementById('map-actions'), moreButton = document.getElementById('more-toggle');
    const seasonWrap = document.getElementById('season-wrap'), seasonToggle = document.getElementById('season-toggle');
    const seasonMenu = document.getElementById('season-menu'), walkView = document.getElementById('walk-view');
    const paintingExtras = ['title', 'sound', 'poem-toggle', 'dock', 'marks', 'labels', 'tip']
      .map(id => document.getElementById(id));
    const sceneryOverlays = ['title', 'labels', 'marks'].map(id => document.getElementById(id));
    let panel = null, painting = false, bridgeDetail = false, menu = false, seasonOpen = false;
    // 入场动画只演一次：最后一件（「乐」）落定、3 秒兜底或用户先一步操作面板时，标记为已入场。
    const markEntered = () => document.body.toggleAttribute('data-entered', true);
    document.getElementById('sound').addEventListener('animationend', markEntered, { once: true });
    const enterTimer = setTimeout(markEntered, 3000);
    app.cleanups.push(() => clearTimeout(enterTimer));
    // 全端统一的「⋯」入口：桌面展开卷尾低频抽屉（快捷键与版权），手机展开完整操作竖条。
    const moreDrawer = document.getElementById('more-drawer');
    function syncSeasonMenu() {
      seasonMenu.hidden = !media.matches && !seasonOpen;
      seasonToggle.setAttribute('aria-expanded', String(!media.matches && seasonOpen));
    }
    function setSeasonOpen(open) {
      const allow = !media.matches && (!painting || !walkView.hidden);
      const next = Boolean(open && allow);
      if (seasonOpen === next) { syncSeasonMenu(); return; }
      seasonOpen = next;
      if (seasonOpen) setMenu(false);
      syncSeasonMenu();
      invalidate();
    }
    function setMenu(open) {
      const walkCompact = media.matches && (!walkView.hidden || paintingButton.textContent === '退出街巷');
      const next = Boolean(open && (!painting || walkCompact));
      if (menu === next) return;
      menu = next;
      if (menu) seasonOpen = false;
      actions.toggleAttribute('data-open', menu);
      moreButton.setAttribute('aria-expanded', String(menu));
      syncSeasonMenu();
      invalidate();
    }
    moreButton.addEventListener('click', () => setMenu(!menu));
    seasonToggle.addEventListener('click', event => {
      event.stopPropagation();
      markEntered();
      setSeasonOpen(!seasonOpen);
      if (seasonOpen) seasonMenu.querySelector('[aria-checked="true"]')?.focus({ preventScroll: true });
    });
    const actionMenu = document.getElementById('action-menu');
    actionMenu.addEventListener('click', event => {
      const btn = event.target.closest('button');
      if (!btn) return;
      if (!media.matches && seasonWrap.contains(btn)) return;
      setSeasonOpen(false);
      const focused = document.activeElement;
      setMenu(false);
      // 收起后菜单项已隐藏，焦点交还「⋯」；观画模式下按钮仍在原处，焦点不动。
      if ((actionMenu.contains(focused) && !focused.getClientRects().length) || (media.matches && seasonWrap.contains(btn))) {
        moreButton.focus({ preventScroll: true });
      }
    });
    function closeOutside(event) {
      if (seasonOpen && !seasonWrap.contains(event.target)) setSeasonOpen(false);
      if (menu && !actions.contains(event.target)) setMenu(false);
      if (media.matches && panel === 'poem' && !poem.contains(event.target) && !actions.contains(event.target)) {
        panel = null;
        updatePanels();
      }
    }
    seasonWrap.addEventListener('focusout', event => {
      if (seasonOpen && event.relatedTarget && !seasonWrap.contains(event.relatedTarget)) setSeasonOpen(false);
    });
    // 键盘 Tab 出菜单时一并收起；relatedTarget 为空（如 Safari 点击按钮不取焦点）时不动。
    actions.addEventListener('focusout', event => {
      if (menu && event.relatedTarget && !actions.contains(event.relatedTarget)) setMenu(false);
    });
    // WebKit 从 <summary> 按 Tab 离开时 relatedTarget 常为空，延迟一拍核对焦点。
    actions.addEventListener('keydown', event => {
      if (!menu || event.key !== 'Tab') return;
      const fromCredit = !event.shiftKey && event.target.closest('#credit summary') && !document.getElementById('credit').open;
      setTimeout(() => {
        if (menu && (fromCredit || !actions.contains(document.activeElement))) setMenu(false);
      }, 0);
    });
    document.addEventListener('pointerdown', closeOutside);
    app.cleanups.push(() => document.removeEventListener('pointerdown', closeOutside));
    const nav = document.getElementById('nav');
    function updateNavEdges() {
      nav.classList.toggle('more-left', nav.scrollLeft > 1);
      nav.classList.toggle('more-right', nav.scrollLeft + nav.clientWidth < nav.scrollWidth - 1);
    }
    nav.addEventListener('scroll', updateNavEdges, { passive: true });
    app.cleanups.push(() => nav.removeEventListener('scroll', updateNavEdges));
    function updatePanels() {
      document.body.toggleAttribute('data-bridge-detail', bridgeDetail && !painting);
      poem.hidden = painting || (media.matches ? panel !== 'poem' : bridgeDetail);
      sceneryOverlays.forEach(el => { el.hidden = painting || bridgeDetail; });
      text.hidden = media.matches && panel !== 'details';
      poemButton.setAttribute('aria-expanded', String(media.matches && panel === 'poem'));
      detailsButton.setAttribute('aria-expanded', String(media.matches && panel === 'details'));
      document.getElementById('hint').textContent = media.matches
        ? '单指旋转 · 双指缩放 · 轻触景点 · 滑动导览'
        : '拖拽旋转　滚轮缩放　点击景点';
      invalidate();
    }
    function toggle(name) {
      markEntered();
      panel = panel === name ? null : name;
      updatePanels();
    }
    function setPainting(enabled, focusButton = true, exitLabel = '退出观画') {
      markEntered();
      const wasWalk = painting && !enabled && !walkView.hidden;
      const enteringWalk = enabled && exitLabel !== '退出观画';
      if (painting && !enabled) onLeavePainting();
      painting = enabled;
      panel = null;
      setSeasonOpen(false);
      setMenu(false);
      paintingButton.textContent = enabled ? exitLabel : '观画';
      paintingButton.toggleAttribute('data-painting', enabled);
      if (onClearTip) onClearTip();
      else {
        document.getElementById('tip').style.opacity = '0';
        document.getElementById('stage').classList.remove('hot');
      }
      paintingExtras.forEach(el => { el.hidden = enabled; });
      moreButton.hidden = Boolean(enabled && !enteringWalk);
      syncSeasonMenu();
      if (!enabled) document.getElementById('walk-hint').hidden = true;
      // 手机端退出后按钮回到收起的菜单里，焦点交给「⋯」；桌面退出街巷交还「游街巷」。
      if (focusButton) {
        const target = !enabled ? (media.matches ? moreButton : wasWalk ? walkOpen : paintingButton) : paintingButton;
        target.focus({ preventScroll: true });
      }
      updatePanels();
      if (!enabled) {
        const activeBtn = nav.querySelector('[aria-pressed="true"]');
        const firstInGroup = activeBtn?.parentElement?.querySelector('button') === activeBtn;
        (firstInGroup ? activeBtn.parentElement : activeBtn)?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      }
    }
    paintingButton.addEventListener('click', () => setPainting(!painting));
    poemButton.addEventListener('click', () => toggle('poem'));
    detailsButton.addEventListener('click', () => toggle('details'));
    document.addEventListener('keydown', event => {
      if (event.key !== 'Escape' || document.getElementById('atlas').open) return;
      if (seasonOpen) { event.stopPropagation(); setSeasonOpen(false); seasonToggle.focus({ preventScroll: true }); return; }
      if (menu) { event.stopPropagation(); setMenu(false); moreButton.focus({ preventScroll: true }); return; }
      if (media.matches && panel) {
        const button = panel === 'poem' ? moreButton : detailsButton;
        panel = null; updatePanels(); button.focus({ preventScroll: true });
        return;
      }
      if (painting) { setPainting(false); return; }
      if (onExitBridgeDetail) onExitBridgeDetail();
    });
    media.addEventListener('change', () => {
      panel = null;
      seasonOpen = false;
      setMenu(false);
      syncSeasonMenu();
      if (!media.matches && [poemButton, detailsButton].includes(document.activeElement)) {
        document.querySelector('#nav [aria-pressed="true"]').focus({ preventScroll: true });
      }
      updatePanels();
    });
    const observer = new ResizeObserver(invalidate);
    elements.forEach(el => {
      observer.observe(el);
      el.addEventListener('animationend', invalidate);
      el.addEventListener('animationcancel', invalidate);
    });
    if (document.fonts) {
      document.fonts.ready.then(invalidate);
      document.fonts.addEventListener('loadingdone', invalidate);
    }
    app.cleanups.push(() => observer.disconnect());
    syncSeasonMenu();
    updatePanels();
    return {
      setPainting,
      markEntered,
      closeSeasonMenu: () => setSeasonOpen(false),
      setBridgeDetail(enabled) {
        if (bridgeDetail === enabled) return;
        markEntered();
        bridgeDetail = enabled;
        panel = null;
        updatePanels();
      },
      get compact() { return media.matches; },
      measure(width, height) {
        updateNavEdges();
        const blocks = elements.filter(el => !el.hidden)
          .map(el => {
            const r = el.getBoundingClientRect();
            let top = r.top, bottom = r.bottom;
            // inkRise 只改变 transform，ResizeObserver 不会逐帧通知；预留完整的 14px 入场范围。
            if (['title', 'poem', 'dock'].includes(el.id) && el.getAnimations().some(a => a.playState === 'running')) {
              top = Math.min(top, el.offsetTop);
              bottom = Math.max(bottom, el.offsetTop + el.offsetHeight + 14);
            }
            return { id: el.id, rect: { left: r.left, right: r.right, top, bottom, width: r.width } };
          }).filter(b => b.rect.width > 0);
        const extraBlocks = [];
        if (menu) {
          const targetEl = media.matches ? (!walkView.hidden ? seasonWrap : actionMenu) : moreDrawer;
          const mr = targetEl.getBoundingClientRect();
          if (mr.width > 0) extraBlocks.push({ left: mr.left, right: mr.right, top: mr.top, bottom: mr.bottom, width: mr.width });
        }
        if (seasonOpen && !media.matches) {
          const sr = seasonMenu.getBoundingClientRect();
          if (sr.width > 0) extraBlocks.push({ left: sr.left, right: sr.right, top: sr.top, bottom: sr.bottom, width: sr.width });
        }
        if (!text.hidden && getComputedStyle(text).position === 'absolute') {
          const tr = text.getBoundingClientRect();
          if (tr.width > 0) extraBlocks.push({ left: tr.left, right: tr.right, top: tr.top, bottom: tr.bottom, width: tr.width });
        }
        let top = 0, bottom = height;
        if (media.matches) {
          blocks.forEach(({ id, rect }) => {
            if (id === 'dock') bottom = Math.min(bottom, rect.top - 8);
            else if (id !== 'map-actions') top = Math.max(top, rect.bottom + 8);
          });
        } else {
          blocks.forEach(({ id, rect }) => {
            if (id === 'title') top = Math.max(top, rect.bottom + 24);
            if (id === 'dock') bottom = Math.min(bottom, rect.top - 24);
          });
        }
        return { blocks: [...blocks.map(b => b.rect), ...extraBlocks], rect: { left: 16, top, right: width - 16, bottom: Math.max(top + 40, bottom) } };
      }
    };
  }

  // 在原观察方向上将各建筑八角放进画幅，四边各留 10%。
  // 多建筑分别计算，避免把远处高塔的高度套到近处建筑上，徒增留白。
  function fittedView(base, bounds, rect, width, height, fov, fill = .8, keepAim = false, minDistance = 22) {
    const back = new THREE.Vector3().copy(base.pos).sub(base.target).normalize();
    const right = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), back).normalize();
    const up = new THREE.Vector3().crossVectors(back, right);
    const boxes = Array.isArray(bounds) ? bounds : [bounds];
    const union = new THREE.Box3(); boxes.forEach(box => union.union(box));
    const target = keepAim ? new THREE.Vector3().copy(base.target) : union.getCenter(new THREE.Vector3());
    const tanY = Math.tan(fov * Math.PI / 360);
    const tanX = tanY * width / height * (rect.right - rect.left) / width * fill;
    const tanSafeY = tanY * (rect.bottom - rect.top) / height * fill;
    // An authored composition may step back for small screens, without moving its focal point.
    let distance = minDistance;
    for (const box of boxes) for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) {
      const v = new THREE.Vector3(x, y, z).sub(target);
      distance = Math.max(distance, v.dot(back) + Math.max(Math.abs(v.dot(right)) / tanX, Math.abs(v.dot(up)) / tanSafeY));
    }
    const setback = Math.max(distance + 1, keepAim ? target.distanceTo(base.pos) : 0);
    return { pos: target.clone().addScaledVector(back, setback), target };
  }
