
  /* ═════════ 四时卷色与地址状态 ═════════ */
  const SEASON_KEYS = Object.freeze(['plain', 'spring', 'rain', 'autumn', 'snow']);
  const freezeSeason = item => Object.freeze({ ...item, farHills: Object.freeze({ ...item.farHills }) });
  const SEASONS = Object.freeze({
    plain: freezeSeason({
      key: 'plain', short: '平居', mark: '平', name: '平居浅绛',
      snow: 0, snowLine: .64, rain: 0, flakes: 0, waterInk: 0,
      spring: 0, autumn: 0, fogGain: 1, sunOpacity: 1,
      farHills: { washScale: 1, ochre: 0, ridgeBlank: 0, cloudGain: 1 }
    }),
    spring: freezeSeason({
      key: 'spring', short: '春樱', mark: '樱', name: '春樱淡绛',
      snow: 0, snowLine: .64, rain: 0, flakes: 0, waterInk: 0,
      spring: 1, autumn: 0, fogGain: .98, sunOpacity: .94,
      farHills: { washScale: .92, ochre: .12, ridgeBlank: 0, cloudGain: 1.08 }
    }),
    rain: freezeSeason({
      key: 'rain', short: '烟雨', mark: '雨', name: '烟雨空濛',
      snow: 0, snowLine: .64, rain: .85, flakes: 0, waterInk: .14,
      spring: 0, autumn: 0, fogGain: 1.26, sunOpacity: 0,
      farHills: { washScale: .74, ochre: 0, ridgeBlank: 0, cloudGain: 1.45 }
    }),
    autumn: freezeSeason({
      key: 'autumn', short: '秋林', mark: '林', name: '秋林霜叶',
      snow: 0, snowLine: .64, rain: 0, flakes: 0, waterInk: 0,
      spring: 0, autumn: 1, fogGain: .94, sunOpacity: .95,
      farHills: { washScale: 1.04, ochre: .42, ridgeBlank: 0, cloudGain: .90 }
    }),
    snow: freezeSeason({
      key: 'snow', short: '暮雪', mark: '雪', name: '暮雪留白',
      snow: .88, snowLine: .62, rain: 0, flakes: .85, waterInk: .55,
      spring: 0, autumn: 0, fogGain: 1.12, sunOpacity: .32,
      farHills: { washScale: .88, ochre: 0, ridgeBlank: .85, cloudGain: 1.18 }
    })
  });

  function formatMapHash({ view, walk, season, base } = {}) {
    const params = new URLSearchParams();
    if (walk) params.set('walk', walk);
    else if (view && view !== 'core') params.set('view', view);
    const s = typeof season === 'string' ? season.trim().toLowerCase() : '';
    if (s && s !== 'plain' && Object.hasOwn(SEASONS, s)) params.set('season', s);
    const b = typeof base === 'string' ? base.trim().toLowerCase() : '';
    if (b === 'pedestal') params.set('base', 'pedestal');
    const serialized = params.toString();
    return serialized ? '#' + serialized : '';
  }

  function parseMapHash(hash, validViews, validWalks, aliases) {
    const raw = String(hash || '');
    const params = new URLSearchParams(raw.replace(/^#/, ''));
    const hasOwnKey = (table, candidate) =>
      Boolean(candidate && table && (table instanceof Set ? table.has(candidate) : Object.hasOwn(table, candidate)));
    const rawSeason = (params.get('season') || '').trim().toLowerCase();
    const season = rawSeason && Object.hasOwn(SEASONS, rawSeason) ? rawSeason : 'plain';
    const rawBase = (params.get('base') || '').trim().toLowerCase();
    const base = rawBase === 'pedestal' ? 'pedestal' : 'scroll';
    const rawWalk = params.get('walk');
    const walk = hasOwnKey(validWalks, rawWalk) ? rawWalk : null;
    const requested = params.get('view');
    const rawView = hasOwnKey(aliases, requested) ? aliases[requested] : requested;
    const view = !walk && hasOwnKey(validViews, rawView) ? rawView : null;
    const canonical = formatMapHash({ view: view || 'core', walk, season, base });
    const dirty = Boolean(raw && raw !== '#' && raw !== canonical);
    return { view, walk, season, base, canonical, dirty };
  }

  function createSeasonController({ onDirty, isReducedMotion, farHills: hillsOverride } = {}) {
    const UNIFORM_BINDINGS = [
      ['snow', 'uSnow'],
      ['snowLine', 'uSnowLine'],
      ['rain', 'uRain'],
      ['flakes', 'uFlakes'],
      ['waterInk', 'uWaterInk'],
      ['spring', 'uSpring'],
      ['autumn', 'uAutumn'],
      ['fogGain', 'uFogGain'],
      ['sunOpacity', 'uSunOpacity']
    ];
    let key = 'plain', tween = null, tweenProgress = 1;
    const live = {};
    for (const [field] of UNIFORM_BINDINGS) live[field] = SEASONS.plain[field];

    function syncUniforms(state) {
      if (typeof seasonU === 'undefined' || !seasonU) return;
      for (const [field, uName] of UNIFORM_BINDINGS) {
        if (seasonU[uName]) seasonU[uName].value = state[field];
      }
    }

    function syncFarHills(cfg) {
      let hills = hillsOverride;
      if (!hills) {
        try { hills = typeof farHills !== 'undefined' ? farHills : null; } catch (_) { hills = null; }
      }
      if (hills && typeof hills.setSeason === 'function') hills.setSeason(cfg);
      else if (typeof pendingFarHillsSeason !== 'undefined') pendingFarHillsSeason = cfg;
    }

    if (typeof app !== 'undefined' && Array.isArray(app?.cleanups)) {
      app.cleanups.push(() => {
        if (tween) { tween.kill(); tween = null; }
      });
    }

    return {
      get current() { return key; },
      get info() { return SEASONS[key]; },
      get live() { return { ...live }; },
      get transitioning() { return Boolean(tween); },
      get progress() { return tween ? tweenProgress : 1; },
      apply(nextKey, { immediate = false } = {}) {
        const normalized = typeof nextKey === 'string' ? nextKey.trim().toLowerCase() : '';
        const targetKey = normalized && Object.hasOwn(SEASONS, normalized) ? normalized : 'plain';
        if (targetKey === key && !tween) return false;
        if (tween) { tween.kill(); tween = null; }
        key = targetKey;
        const target = SEASONS[key];
        const reduced = typeof isReducedMotion === 'function' ? Boolean(isReducedMotion()) : false;
        if (immediate || reduced || typeof gsap === 'undefined') {
          for (const [field] of UNIFORM_BINDINGS) live[field] = target[field];
          tweenProgress = 1;
          syncUniforms(live);
          syncFarHills(target.farHills);
          onDirty?.();
          return true;
        }
        const from = { ...live };
        const driver = { t: 0 };
        tweenProgress = 0;
        syncFarHills(target.farHills);
        tween = gsap.to(driver, {
          t: 1,
          duration: .85,
          ease: 'sine.inOut',
          onUpdate() {
            const p = driver.t;
            tweenProgress = p;
            for (const [field] of UNIFORM_BINDINGS) {
              live[field] = from[field] + (target[field] - from[field]) * p;
            }
            syncUniforms(live);
            onDirty?.();
          },
          onComplete() {
            tween = null;
            tweenProgress = 1;
            for (const [field] of UNIFORM_BINDINGS) live[field] = target[field];
            syncUniforms(live);
            syncFarHills(target.farHills);
            onDirty?.();
          }
        });
        return true;
      },
      finishIfReduced() {
        if (!tween) return false;
        if (typeof isReducedMotion === 'function' && !isReducedMotion()) return false;
        tween.kill();
        tween = null;
        tweenProgress = 1;
        const target = SEASONS[key];
        for (const [field] of UNIFORM_BINDINGS) live[field] = target[field];
        syncUniforms(live);
        syncFarHills(target.farHills);
        onDirty?.();
        return true;
      }
    };
  }
