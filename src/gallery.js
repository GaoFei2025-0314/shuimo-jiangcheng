  // 附属建筑可以单独查看和下载，回到地图时与所属景区合在一张册页。
  function atlasView(key) { return COMPANION_SITES[key]?.view || (key === 'lake' ? 'xingyin' : key); }
  const galleryKeys = window.wuhanStudio?.order || [
    ...Object.keys(LANDMARK_PLATES).filter(key => !COMPANION_SITES[key] && Object.hasOwn(SITE_NAMES, atlasView(key))),
    ...Object.keys(COMPANION_SITES)
  ];
  const atlasKeys = galleryKeys.filter(key => !COMPANION_SITES[key]);
  // 校园建筑同时属于所在城区。展厅内可单独翻阅，不改变全册与下载文件编号。
  const campusKeys = Object.keys(LANDMARK_PLATES).filter(key =>
    (key === 'wuda' || ATLAS_SITES[key]?.campus) && atlasKeys.includes(key));
  // Keep the accessible full title and break campus labels only between school and building.
  function campusCaption(key, name) {
    const at = name.indexOf(' · ');
    if (at < 0 || !campusKeys.includes(key)) return name;
    const caption = document.createElement('span'), separator = document.createElement('span');
    const building = document.createElement('span');
    caption.className = 'campus-caption';
    separator.hidden = true;
    separator.textContent = ' · ';
    building.textContent = name.slice(at + 3);
    caption.append(name.slice(0, at), separator, building);
    return caption;
  }
  function gallerySelection(hash, campus) {
    const match = /^#(?:(campus|all)\/)?(\w*)$/.exec(hash || '#');
    const key = match?.[2];
    if (match?.[1]) campus = match[1] === 'campus';
    const known = galleryKeys.includes(key);
    if (campus && campusKeys.length && (!known || campusKeys.includes(key))) {
      return { key: known ? key : campusKeys[0], keys: campusKeys };
    }
    return { key: known ? key : studio && !hash ? galleryKeys[0] : 'tower', keys: galleryKeys };
  }
  function galleryLocation(href, key, campus) {
    const url = new URL(href);
    // Local files can only change the fragment without reloading the embedded GLBs.
    const changed = campus !== url.searchParams.has('campus');
    if (url.protocol === 'file:' && changed) {
      url.hash = (campus ? 'campus/' : 'all/') + key;
    } else {
      if (changed) {
        if (campus) url.searchParams.set('campus', '');
        else url.searchParams.delete('campus');
        url.search = url.search.replace(/(^\?|&)(gallery|campus)=(?=&|$)/g, '$1$2');
      }
      url.hash = key;
    }
    return url.href;
  }
  // 细部按顺序轮看：黄鹤楼顶层四面匾额依次翻过，最后一面之后回到全貌。
  const originalDetails = {
    guiyuan: [['guiyuan-library','看藏经阁'], ['guiyuan-court','看放生池与韦驮殿'], ['guiyuan-gate','看三券山门']],
    museum: [['museum-axis','看中轴大阶'], ['museum-hip','看叠檐和高窗']],
    wuda: [['wuda-arch','看券门与亭楼'], ['wuda-courts','看樱顶和天井']],
    qintai: [['qintai-hall','看高山流水厅'], ['qintai-gate','看月湖山门']],
    hongshan: [['hongshan-spire','看铜刹与石檐'], ['hongshan-door','看山门与石阶']],
    lake: [['lake-crown','看飞檐与竖匾'], ['lake-statue','看屈原像']],
    honglou: [['honglou-portico','看正门与山花'], ['honglou-courts','看后院与两翼']],
    tower: [['tower-plaque','看西面匾额'], ['tower-plaque-east','看东面匾额'],
      ['tower-plaque-south','看南面匾额'], ['tower-plaque-north','看北面匾额']],
    chutian: [['chutian-phoenix','看屋脊与铜凤'], ['chutian-plaque','看五层题匾与檐铃']],
    customs: [['customs-clock','看钟楼'], ['customs-door','看正门']],
    watertower: [['watertower-crown','看塔顶'], ['watertower-base','看石基']],
    tv: [['tv-head','看塔楼环窗'], ['tv-base','看塔座环屏']],
    bridge: [['bridge-detail','看桥头与桁架']],
    yingwuzhou: [['yingwuzhou-tower','看江中主塔']]
  };
  const westCourt = [
    { plate: 'park_stupa', label: '胜像宝塔', caption: '石栏内是三层折角塔座，覆钵上方的十三层相轮逐层收窄。' },
    { plate: 'park_stupa-lotus', label: '塔座与覆莲', caption: '从斜侧看三层折角，覆莲向上托住塔身。' },
    { plate: 'park_paifang', label: '三楚一楼', caption: '四根朱柱分出三间，西面额题「三楚一樓」。' },
    { plate: 'park_paifang-reverse', label: '牌坊背面', caption: '从主楼回望，牌坊东面题「江山入畫」。' },
    { plate: 'park_pavilion', label: '瞰川亭', caption: '南侧瞰川亭坐南朝北，八根朱柱围合出开敞的亭心。' },
    { plate: 'park_pavilion_north', label: '揽虹亭', caption: '北侧揽虹亭与瞰川亭隔池相对，重檐之间嵌着一圈透空窗格。' },
    { plate: 'park_cranes', label: '黄鹤归来', caption: '归鹤池里，一高一低两只铜鹤立在龟背上。' },
    { plate: 'park_cranes-back', label: '双鹤背面', caption: '转到背面，可以沿着垂下的尾羽看到盘在龟甲上的蛇身。' },
    { plate: 'park_cranes-base', label: '龟蛇底座', caption: '高鹤一足前屈，脚爪按住昂起的蛇头。' }
  ];
  const passPlates = [
    { plate: 'tiemen', label: '铁门关', caption: '铁门关横跨洗马长街，通高二十六米。关楼立在三座拱门上，中央关体向前突出。' },
    { plate: 'tiemen-arches', label: '三券城门', caption: '正中是宽阔的主券。两侧的小券向后退让，券顶与垛口之间各有两扇拱窗。' },
    { plate: 'tiemen-hall', label: '关楼重檐', caption: '关楼覆墨瓦，飞檐下露出朱柱和彩枋。左右两翼敞开，和中间的五开间连在一起。' }
  ];
  const ridgePlates = Object.entries(RIDGE_STUDIES).flatMap(([key, entry]) => {
    const label = entry.title.split(' · ').at(-1);
    const caption = entry.caption || '沿山脊由西向东，' + label + '的西额刻着「' + entry.west + '」。';
    const details = entry.details || [
      ['reverse', label + '东面', '从东面回望，' + label + '的题额是「' + entry.east + '」。'],
      ['carving', label + '鹤纹', '近看题额下方的镂花石枋和两边的石雕鹤纹。']
    ];
    return [{ plate: key, label, caption }, ...details.map(([suffix, label, caption]) =>
      ({ plate: key + '-' + suffix, label, caption }))];
  });
  const companionPlates = {
    tower: westCourt,
    baiyun: ridgePlates,
    qc: passPlates,
    chutian: [
      { plate: 'moshan_gate', label: '磨山双凤标', caption: '沿着山路来到台下，石座上的一对铜凤相向而立。' },
      { plate: 'moshan_gate-scroll', label: '铜凤卷羽', caption: '铜凤的长尾向上卷起，几枝羽翎围出镂空的弧线。' }
    ]
  };
  // A plate has one owner in the catalogue. A parent exhibit can also
  // show its courtyard views without duplicating the image data.
  function studyTitles(key) {
    const nearby = (companionPlates[key] || []).map(({plate, label}) => [plate, label]);
    return { ...plateTitles(key), ...Object.fromEntries(nearby) };
  }
  function plateTitles(key) {
    if (ATLAS_MODELS[key]) return ATLAS_MODELS[key].details;
    const sections = Object.fromEntries((originalDetails[key] || []).map(([id, action]) => [id, action.slice(1)]));
    if (COMPANION_SITES[key]) {
      for (const { plate, label } of companionPlates[atlasView(key)])
        if (plate.startsWith(key + '-')) sections[plate] = label;
    }
    if (key === 'bridge') return { ...sections, 'bridge-name': '石刻桥名', 'bridge-craft': '铸铁栏花' };
    if (key === 'yingwuzhou') return { 'yingwuzhou-detail': '横梁桥名', 'yingwuzhou-craft': '主缆与吊杆', ...sections };
    return sections;
  }
  const studio = window.wuhanStudio, galleryQuery = new URLSearchParams(location.search);
  if (galleryQuery.has('gallery') || (studio && !galleryQuery.has('map'))) return initializeGallery();

  async function initializeGallery() {
    const byId = id => document.getElementById(id);
    const stage = byId('stage'), index = byId('gallery-index'), list = byId('gallery-list');
    const entries = new Map();
    const spin = byId('gallery-spin'), preference = matchMedia('(prefers-reduced-motion: reduce)');
    document.body.dataset.gallery = '';
    byId('loadMessage').textContent = '正在布置建筑展厅…';
    let originalModels, requested, fullModel, ticket = 0;
    // Only load a stand-alone stream for the selected exhibit. The original
    // ensemble shares one stream, with a metric suspension bridge override.
    const studies = { ...ATLAS_MODELS, ...STUDIO_MODELS };
    async function readModel(key) {
      if (studio && byId('glb-' + key)) return { full: await studio(key, decodeBase64, instancedPart) };
      if (Object.hasOwn(studies, key)) return unpackArchitecture(studies[key]);
      originalModels ||= unpackArchitecture(PACKED_ARCHITECTURE);
      if (key === 'hongshan') {
        const [precinct, hall] = await Promise.all([originalModels, unpackArchitecture(ATLAS_MODELS.baotong)]);
        return { hongshan: precinct.hongshan, baotong: hall.baotong };
      }
      return originalModels;
    }
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = .94;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.autoUpdate = false;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    const canvas = renderer.domElement;
    stage.appendChild(canvas);
    stage.setAttribute('role', 'group');
    canvas.tabIndex = 0;
    canvas.setAttribute('aria-label', '方向键旋转，按加减键缩放，按 Home 复位');
    canvas.addEventListener('webglcontextlost', event => {
      event.preventDefault();
      app.fail('三维画面已中断，请重新加载。');
    });

    const scene = new THREE.Scene(), camera = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 10);
    const controls = new THREE.OrbitControls(camera, canvas);
    controls.minPolarAngle = .08;
    controls.maxPolarAngle = Math.PI / 2 - .035;
    controls.minZoom = .68;
    controls.rotateSpeed = .65;
    controls.screenSpacePanning = true;
    const keyLight = new THREE.DirectionalLight(0xffedcf, 1.35);
    keyLight.position.set(-3.2, 5, 3.6);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(2048, 2048);
    Object.assign(keyLight.shadow.camera, { left: -1.6, right: 1.6, top: 1.6, bottom: -1.6, near: 4, far: 10 });
    keyLight.shadow.camera.updateProjectionMatrix();
    keyLight.shadow.normalBias = .002;
    keyLight.shadow.bias = -.00015;
    const rim = new THREE.DirectionalLight(0xfff7e5, .65);
    rim.position.set(2, 2, -4);
    scene.add(new THREE.HemisphereLight(0xeaf3ff, 0xffe3c4, .84), keyLight, rim);

    const pigments = {
      jhGranite: 0xd6c5ac, jhTrim: 0xead9bd, jhWindow: 0x455363, jhDial: 0x326a6b, jhRed: 0xbd3026,
      wtBrick: 0xc47551, wtTrim: 0xa65738, wtGlass: 0x456076, wtStone: 0xa69e8d, wtSash: 0x777c75,
      brownAshlar: 0xa5846b, weatheredAshlar: 0x795f4c,
      blueTile: 0x3c5062,
      paleGranite: 0xc2bdb0,
      cobalt: 0x27447a, archBlue: 0x275c92,
      ochre: 0xdaa048,
      oldOchre: 0x975747,
      pineNeedles: 0x435e4c,
      firedBrick: 0xba6548,
      redPantile: 0xa85242,
      deepGlass: 0x273440,
      patina: 0x427877,
      chuTile: 0xb75d35, chuLacquer: 0x923529,
      towerTile: 0xc68234, towerRed: 0xac5140, lantern: 0xde412c,
      qcSlate: 0x686862, qcRed: 0xba432f, qcPaint: 0x297677,
      qcScreen: 0x463633, qcGilt: 0xefc570, qcWood: 0x905042,
      tvWhite: 0xe1e2dc, tvGlass: 0x4b616d, tvScreen: 0x202930,
      tvSteel: 0x657479, tvRed: 0xb84234,
      sakuraPink: 0xe18ca0, riverAzure: 0x77b9d2,
      stone: 0xc2b6a0, plaster: 0xedddbd, enamelWhite: 0xf1e9da, timber: 0x8a4c38, roofGold: 0xb78846,
      glaze: 0x57736c, ink: 0x363c37, bronze: 0xc19a56, shadow: 0x4b4840, vermilion: 0xa4513e,
      steel: 0x526e6c, deck: 0x88877e, bridgeSteel: 0x7a8180, granite: 0xa8a69e, plaqueInk: 0x141b22,
      plaqueGold: 0xe8c774, suspensionOrange: 0xc86542, cityWall: 0xc3b9a2, cityRoof: 0x687168,
      cityBrick: 0x8f8c80, cityShade: 0x81847b
    };
    // Match the full Blender model's staggered sandstone courses without adding relief meshes.
    const blocks = 12, courses = 24;
    function ashlarTexture() {
      const tile = document.createElement('canvas');
      tile.width = tile.height = 512;
      const ctx = tile.getContext('2d');
      ctx.fillStyle = '#9b9387';
      ctx.fillRect(0, 0, tile.width, tile.height);
      const w = tile.width / blocks, h = tile.height / courses;
      for (let row = 0; row < courses; row++) {
        const offset = row % 2 * .5;
        for (let col = 0; col <= blocks; col++) {
          // Both halves of the stone crossing the seam must have the same colour.
          const tone = 192 + (col % blocks * 41 + row * 23 + (col % blocks) * row * 11) % 64;
          ctx.fillStyle = 'rgb(' + tone + ',' + (tone - 4) + ',' + (tone - 8) + ')';
          ctx.fillRect((col - offset) * w + .5, row * h + .5, w - 1, h - 1);
        }
      }
      const texture = new THREE.CanvasTexture(tile);
      texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
      return texture;
    }
    function ashlarUV(geo) {
      const { position: p, normal: n } = geo.attributes;
      const uv = new THREE.BufferAttribute(new Float32Array(p.count * 2), 2);
      for (let i = 0; i < p.count; i++) {
        const end = Math.abs(n.getX(i)) > Math.abs(n.getZ(i));
        const top = Math.abs(n.getY(i)) > .7;
        const u = end && !top ? p.getZ(i) : p.getX(i);
        const v = top ? p.getZ(i) : p.getY(i) - .039;
        uv.setXY(i, u / (.894 * blocks), v / (.343 * courses));
      }
      geo.setAttribute('uv', uv);
    }
    // 和图录采用相同的 2.5 × 1.64 米砖面，远处由 mipmap 滤去灰缝。
    function brickTexture() {
      const tile = document.createElement('canvas');
      tile.width = tile.height = 512;
      const ctx = tile.getContext('2d');
      ctx.fillStyle = '#bcc8d5';
      ctx.fillRect(0, 0, 512, 512);
      for (let row = 0; row < 20; row++) {
        for (let col = 0; col <= 10; col++) {
          const tone = 218 + ((col % 10 * 17 + row * 23 + row * (col % 10)) % 38);
          ctx.fillStyle = 'rgb(' + [tone, tone, tone].join(',') + ')';
          ctx.fillRect((col - row % 2 * .5) * 51.2 + 1, row * 25.6 + 1, 49.2, 23.6);
        }
      }
      const map = new THREE.CanvasTexture(tile);
      map.wrapS = map.wrapT = THREE.RepeatWrapping;
      return map;
    }
    function brickUV(geo) {
      const { position: p, normal: n } = geo.attributes;
      const uv = new THREE.BufferAttribute(new Float32Array(p.count * 2), 2);
      for (let i = 0; i < p.count; i++) {
        const top = Math.abs(n.getY(i)) > .7;
        const u = top ? p.getX(i) : p.getX(i) * n.getZ(i) - p.getZ(i) * n.getX(i);
        uv.setXY(i, u / 2.5, (top ? p.getZ(i) : p.getY(i)) / 1.64);
      }
      geo.setAttribute('uv', uv);
    }
    const materials = {};
    function finish(key) {
      if (pigments[key] === undefined) throw new Error('Missing gallery pigment: ' + key);
      if (!materials[key]) {
        const metal = ['bronze', 'steel', 'bridgeSteel', 'archBlue', 'plaqueGold', 'patina', 'qcGilt', 'tvSteel', 'tvGlass'].includes(key);
        materials[key] = new THREE.MeshStandardMaterial({
          color: new THREE.Color(pigments[key]).convertSRGBToLinear(), vertexColors: true,
          map: key === 'brownAshlar' ? ashlarTexture() : key === 'wtBrick' ? brickTexture() : null,
          side: THREE.DoubleSide, metalness: key === 'tvSteel' ? .36 : metal ? .22 : .01,
          roughness: key === 'deepGlass' || key === 'tvGlass' ? .25 : metal ? .53
            : ['glaze', 'roofGold', 'towerTile', 'chuTile', 'jhDial', 'jhWindow', 'wtGlass', 'tvWhite'].includes(key) ? .46
            : ['towerRed', 'qcSlate', 'qcRed', 'chuLacquer'].includes(key) ? .62 : .84
        });
      }
      return materials[key];
    }
    // 建筑不随镜头转动。换展品时从下向上投影一次，按离地距离衰减，
    // 再用不同层的预滤波结果叠出接触暗部和向背光侧散开的软影。
    const shadowTarget = new THREE.WebGLRenderTarget(512, 512, {
      minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true
    });
    const projection = new THREE.ShaderMaterial({
      side: THREE.DoubleSide,
      vertexShader: `
        void main() {
          vec4 p = vec4(position, 1.);
          #ifdef USE_INSTANCING
            p = instanceMatrix * p;
          #endif
          vec4 v = modelViewMatrix * p;
          v.xy += vec2(.36, -.4) * max(0., -v.z - .01);
          gl_Position = projectionMatrix * v;
        }`,
      fragmentShader: `
        void main() {
          float h = gl_FragCoord.z * 2.5;
          gl_FragColor = vec4(vec3(.60 * exp(-h * 12.) + .40 * exp(-h * 1.65)), 1.);
        }`
    });
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.ShaderMaterial({
      transparent: true, depthWrite: false,
      uniforms: { mask: { value: shadowTarget.texture } },
      vertexShader: `
        varying vec2 coords;
        void main() {
          coords = vec2(uv.x, 1. - uv.y);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
        }`,
      fragmentShader: `
        uniform sampler2D mask;
        varying vec2 coords;
        void main() {
          float a = texture2D(mask, coords, 2.).r * .28
                  + texture2D(mask, coords, 4.).r * .26
                  + texture2D(mask, coords, 5.5).r * .28;
          gl_FragColor = vec4(.21, .16, .11, a);
        }`
    }));
    floor.rotation.x = -Math.PI / 2;
    scene.add(floor);
    function bakeShadow() {
      const below = new THREE.OrthographicCamera(-2, 2, 2, -2, .01, 2.51);
      below.position.y = floor.position.y - .01;
      below.rotation.x = Math.PI / 2;
      floor.visible = false;
      scene.overrideMaterial = projection;
      renderer.setRenderTarget(shadowTarget);
      try {
        renderer.render(scene, below);
      } finally {
        renderer.setRenderTarget(null);
        scene.overrideMaterial = null;
        floor.visible = true;
      }
      renderer.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, 1, 0), -floor.position.y)];
      renderer.shadowMap.needsUpdate = true;
    }

    const subject = new THREE.Group();
    scene.add(subject);
    const ground = -.06; // 与 Blender 的图录摄影棚一致，遮住埋入山体的桩基。
    const size = new THREE.Vector3(), center = new THREE.Vector3();
    // 把旋转轮廓分层记录，细塔尖、宽台基和不对称引桥不必共用一个外接圆柱。
    const radii = new Float32Array(64);
    function measureProfile() {
      const point = new THREE.Vector3();
      radii.fill(0);
      eachLandmarkCopy(subject, (mesh, transform) => {
        const position = mesh.geometry.getAttribute('position');
        for (let i = 0; i < position.count; i++) {
          point.fromBufferAttribute(position, i).applyMatrix4(transform).sub(center).multiplyScalar(subject.scale.x);
          const row = THREE.MathUtils.clamp(Math.floor((point.y / size.y + .5) * radii.length), 0, radii.length - 1);
          radii[row] = Math.max(radii[row], Math.hypot(point.x, point.z));
        }
      });
    }
    function clearSubject() {
      if (fullModel) {
        fullModel.dispose();
        fullModel = null;
      } else {
        for (const mesh of subject.children) {
          mesh.geometry.dispose();
          if (mesh.isInstancedMesh) mesh.dispose();
        }
      }
      subject.clear();
    }
    function mount(key, models) {
      clearSubject();
      // Keep fine white stay cables distinct from the warm paper at a full-span view.
      renderer.toneMappingExposure = ['second', 'erqi', 'baishazhou', 'tianxingzhou', 'yuehu'].includes(key) ? .68 : .94;
      renderer.clippingPlanes = [];
      subject.position.setScalar(0);
      subject.scale.setScalar(1);
      if (models.full) {
        fullModel = models.full;
        subject.add(...fullModel.meshes);
        fullModel.present(title(key));
      } else {
        // The map has a tight hairpin around Guishan. Use the metre-scale bridge in the gallery.
        const ensemble = { qc: ['qc', 'tiemen'], hongshan: ['hongshan', 'baotong'], bridge: ['bridge_metric'] };
        for (const name of ensemble[key] || [key]) addParts(name);
      }
      function addParts(name) {
        for (const part of models[name]) {
          if (part.level === 'far') continue;
          const geo = architectureGeometry(key, part), mat = finish(part.material);
          if (part.material === 'brownAshlar') ashlarUV(geo);
          if (part.material === 'wtBrick') brickUV(geo);
          const sky = geo.getAttribute('skyVisibility').array, color = new Uint8Array(sky.length * 3);
          for (let i = 0; i < sky.length; i++) {
            // Spreading the springer's shadow across a whole spandrel produces dark radial streaks.
            const wall = part.material === 'brownAshlar' && Math.abs(geo.attributes.normal.getZ(i)) > .95;
            const ambient = (sky[i] / 255) ** 1.5;
            const ao = wall ? Math.round(165 + 90 * ambient) : Math.round(48 + 207 * ambient);
            color[i * 3] = color[i * 3 + 1] = color[i * 3 + 2] = ao;
          }
          geo.setAttribute('color', new THREE.BufferAttribute(color, 3, true));
          const mesh = part.transforms ? instancedPart(geo, mat, part.transforms) : new THREE.Mesh(geo, mat);
          mesh.castShadow = mesh.receiveShadow = true;
          if (name === 'tiemen' && key === 'qc') placeTiemen(mesh);
          else if (name === 'qc') mesh.scale.set(.85, .92, .60);
          else if (name === 'baotong' && key === 'hongshan') {
            const court = ATLAS_MODELS.baotong.court;
            mesh.position.fromArray(court);
            mesh.scale.setScalar(court[3]);
          }
          subject.add(mesh);
        }
      }
      const box = new THREE.Box3().setFromObject(subject);
      box.min.y = ground;
      box.getSize(size);
      const scale = 2 / Math.max(size.x, size.y, size.z);
      subject.scale.setScalar(scale);
      subject.position.copy(box.getCenter(center)).multiplyScalar(-scale);
      size.multiplyScalar(scale);
      floor.position.y = -size.y / 2;
      measureProfile();
      bakeShadow();
    }

    // 固定转轴和取景尺度，转到斜角时也给檐角留出余量。
    const directions = {
      customs: [.5, .28, 1], watertower: [-.44, .17, 1],
      qc: [-.175, .345, 1], honglou: [.38, .35, 1],
      tiemen: [.42, .23, 1], moshan_gate: [.19, .23, 1],
      park_cranes: [-.48, .20, 1], park_stupa: [.37, .2, 1], park_paifang: [.25, .16, 1],
      park_pavilion: [.21, .22, 1], park_pavilion_north: [-.21, .22, 1],
      tower: [-1.55, .45, .6], bridge: [2.8, 1.41, 1.84],
      guiyuan: [.54, .78, 1], lake: [.48, .395, 1], wuda: [.81, .662, 1], museum: [.585, .648, 1], qintai: [.6, .74, 1]
    };
    for (const [key, { direction: [x, y, z] }] of Object.entries(studies)) {
      directions[key] = [x, z, -y];
    }
    // Show the courtyard and the street elevation across the long axis of the blocks.
    directions.bagong = [-.92, .50, 1];
    directions.hankouart = [.44, .37, 1];
    let current, dirty = true, resumeAt = 0, previous = 0, frameId = 0;
    const up = new THREE.Vector3(0, 1, 0);
    function fit() {
      const w = stage.clientWidth, h = stage.clientHeight;
      if (!w || !h) return;
      const angle = controls.getPolarAngle(), rise = Math.sin(angle) * size.y, depth = Math.cos(angle);
      let top = 0, bottom = 0;
      radii.forEach((radius, i) => {
        if (!radius) return;
        top = Math.max(top, rise * ((i + 1) / radii.length - .5) + depth * radius);
        bottom = Math.max(bottom, rise * (.5 - i / radii.length) + depth * radius);
      });
      const portrait = w < 700 && h > 520;
      let span = Math.max(2 * Math.max(...radii) / (portrait ? .92 : .71),
        (top + bottom) * w / h / (portrait ? .56 : h < 520 ? .70 : .75));
      let offset = (top - bottom) / 2;
      // A bridge viewed along its length barely fills the usual enclosing circle.
      // Follow its projected rectangle while orbiting and keep a lower limit at the end view.
      if (studies[current]?.shots || current === 'chumarket') {
        const a = controls.getAzimuthalAngle(), c = Math.abs(Math.cos(a)), s = Math.abs(Math.sin(a));
        const across = size.x * c + size.z * s, along = size.x * s + size.z * c;
        span = Math.max(.39 * size.z, across / (portrait ? .88 : .70),
          (rise + along * depth) * w / h / (portrait ? .45 : .64));
        offset = 0;
      }
      camera.left = -span / 2;
      camera.right = span / 2;
      camera.top = offset + span * h / w / 2;
      camera.bottom = offset - span * h / w / 2;
      camera.updateProjectionMatrix();
      dirty = true;
    }
    function resize() {
      const w = stage.clientWidth, h = stage.clientHeight;
      if (!w || !h) return;
      const ratio = Math.min(Math.max(1.5, devicePixelRatio), 2, Math.sqrt(4200000 / (w * h)));
      renderer.setSize(Math.round(w * ratio), Math.round(h * ratio), false);
      fit();
    }
    // 近看时允许右键或双指平移。缩回全貌时同时收回偏移，保持转轴在建筑内。
    const limit = new THREE.Vector3(), min = new THREE.Vector3();
    function constrainView() {
      const fraction = Math.max(0, 1 - 1 / camera.zoom);
      const close = fraction > .05;
      const gallery = byId('gallery');
      if (gallery.hasAttribute('data-close') !== close) gallery.toggleAttribute('data-close', close);
      limit.copy(size).multiplyScalar(.5 * fraction);
      camera.position.sub(controls.target);
      controls.target.clamp(min.copy(limit).negate(), limit);
      camera.position.add(controls.target);
    }
    const bridgeViews = byId('bridge-views');
    function selectBridgeShot(shot) {
      for (const button of bridgeViews.children) {
        button.setAttribute('aria-pressed', String(button.dataset.shot === shot));
      }
    }
    const bridgeLabels = {
      bridge: ['钢桁梁', '桥头堡'], yingwuzhou: ['中央主塔', '双吊杆'], second: ['主塔', '横梁'], erqi: ['中塔', '桥面'],
      yangsigang: ['塔冠', '双层桁梁'], qingchuanbridge: ['拱肋', '拱脚'], jianghanbridge: ['钢梁', '慢车道'],
      baishazhou: ['南塔', '横梁'], tianxingzhou: ['倒 Y 塔', '铁路层'],
      gutian: ['格构塔', '门架'], yuehu: ['原桥', '新桥'],
      zhiyinspan: ['主墩', '步道'], changfeng: ['题名', '拱座']
    };
    function reset() {
      const labels = bridgeLabels[current];
      bridgeViews.hidden = !labels;
      if (labels) {
        bridgeViews.setAttribute('aria-label', SITE_NAMES[current].mark + '取景');
        bridgeViews.children[1].textContent = labels[0];
        bridgeViews.children[2].textContent = labels[1];
        selectBridgeShot('span');
      }
      const narrow = stage.clientWidth < 700 && stage.clientHeight > 520;
      const direction = studies[current]?.shots && narrow ? [.47, .67, 1] : directions[current];
      camera.position.fromArray(direction || [.54, .53, 1.28]).setLength(4);
      controls.maxZoom = current === 'yingwuzhou' ? 120 : labels ? 54
        : ATLAS_SITES[current] || COMPANION_SITES[current] ? 16 : 6;
      camera.zoom = 1;
      controls.target.setScalar(0);
      constrainView();
      controls.update();
      fit();
    }
    function rest() {
      resumeAt = performance.now() + 3000;
    }
    function setSpin(enabled) {
      spin.setAttribute('aria-pressed', String(enabled));
      spin.title = enabled ? '暂停自动旋转' : '开启自动旋转';
      resumeAt = 0;
    }
    function zoom(factor) {
      camera.zoom = THREE.MathUtils.clamp(camera.zoom * factor, controls.minZoom, controls.maxZoom);
      constrainView();
      camera.updateProjectionMatrix();
      dirty = true;
      rest();
    }
    // Orthographic close-ups in the metre-scale model's Y-up coordinates.
    const bridgeShots = {
      pier: { at: [0, 23, 0], eye: [1, .094, .094], width: 165, height: 78 },
      gate: { at: [6, 24.5, -581], eye: [1, .23, -.55], width: 114, height: 81 }
    };
    bridgeViews.onclick = event => {
      const shot = event.target.dataset.shot;
      if (!shot || !bridgeLabels[current]) return;
      if (shot === 'span') {
        reset();
      } else {
        const {at, eye, width, height} = current === 'bridge' ? bridgeShots[shot]
          : studies[current].shots[shot === 'pier' ? 0 : 1];
        controls.target.copy(subject.localToWorld(new THREE.Vector3(...at)));
        // In an orthographic view the far portal's reversed letters would sit above the nearer sign.
        const sightline = current === 'changfeng' && shot === 'pier' ? [.086, .19, 1] : eye;
        camera.position.fromArray(sightline).setLength(4).add(controls.target);
        camera.zoom = controls.maxZoom;
        controls.update();
        fit();
        const aspect = stage.clientWidth / stage.clientHeight;
        // Keep complete pylons below the close-up toolbar, including the
        // taller three-tower crossings. The structural cuts remain tight.
        const margin = shot === 'pier' && current !== 'bridge' ? 1.23 : 1;
        const widthInMetres = Math.max(width * (aspect < 1 ? .55 : 1), height * aspect) * margin;
        if (current === 'bridge' && shot === 'pier' && aspect < 1) {
          // A portrait crop needs a supporting pier to give the truss scale.
          const dz = -64 * subject.scale.x;
          camera.position.z += dz;
          controls.target.z += dz;
        }
        camera.zoom = Math.min(controls.maxZoom, (camera.right-camera.left) / (widthInMetres * subject.scale.x));
        constrainView();
        camera.updateProjectionMatrix();
        selectBridgeShot(shot);
        dirty = true;
      }
      rest();
    };
    function orbitBy(yaw, pitch) {
      const pos = new THREE.Spherical().setFromVector3(camera.position.sub(controls.target));
      pos.theta += yaw;
      pos.phi += pitch;
      camera.position.setFromSpherical(pos).add(controls.target);
      controls.update();
      rest();
    }
    const title = key => COMPANION_SITES[key]?.title ||
      (key === 'qc' ? '晴川阁 · 铁门关' : SITE_NAMES[atlasView(key)].title);
    let sequence = galleryKeys;
    async function show(key, keys = sequence) {
      sequence = keys;
      const request = ++ticket;
      requested = key;
      if (current !== key) {
        stage.setAttribute('aria-busy', 'true');
        try {
          const models = await readModel(key);
          if (ticket !== request) {
            models.full?.dispose();
            return;
          }
          mount(key, models);
        } catch (error) {
          if (ticket !== request) return;
          console.error('Cannot open gallery model', key, error);
          app.fail('这座建筑未能载入，请重新加载。');
          return;
        }
      }
      stage.setAttribute('aria-busy', 'false');
      current = key;
      byId('study-open').hidden = !LANDMARK_PLATES[key];
      const name = title(key), i = keys.indexOf(key), campus = keys === campusKeys;
      byId('gallery-section').textContent = campus ? '高校建筑' : '建筑展厅';
      byId('gallery-stamp').textContent = campus ? '高校' : '江城';
      document.title = name + ' · 建筑展厅 · 水墨江城';
      stage.setAttribute('aria-label', name + '三维模型');
      byId('gallery-title').textContent = name.replaceAll(' · ', '·');
      byId('gallery-title').style.setProperty('--letters', name.replaceAll(' ', '').length);
      byId('gallery-count').textContent = String(i + 1).padStart(campus ? 2 : 3, '0');
      byId('gallery-total').textContent = keys.length;
      byId('gallery-prev').title = '上一座 · ' + title(keys[(i + keys.length - 1) % keys.length]);
      byId('gallery-next').title = '下一座 · ' + title(keys[(i + 1) % keys.length]);
      const map = new URL(location.href);
      map.searchParams.delete('gallery');
      map.searchParams.delete('campus');
      if (studio) map.searchParams.set('map', '');
      map.hash = 'view=' + (RIDGE_STUDIES[key] ? key : atlasView(key));
      byId('gallery-back').href = map.href;
      const href = galleryLocation(location.href, key, campus);
      if (location.href !== href) history.replaceState(null, '', href);
      for (const [id, item] of entries) item.setAttribute('aria-current', String(id === key));
      reset();
      resumeAt = 0;
    }
    function step(direction) {
      show(sequence[(sequence.indexOf(requested) + direction + sequence.length) % sequence.length]);
    }
    function fromHash() {
      if (study.open) study.close();
      if (index.open) index.close();
      const { key, keys } = gallerySelection(location.hash, new URLSearchParams(location.search).has('campus'));
      return show(key, keys);
    }
    function animate(now) {
      if (document.hidden || app.state === 'failed') return;
      // 窗口限帧时也按实耗时间旋转，仅截断长挂起后的跳变。
      const elapsed = THREE.MathUtils.clamp(now - previous, 0, 250);
      previous = now;
      if (!pointers.size && !index.open && !study.open && spin.getAttribute('aria-pressed') === 'true' && now >= resumeAt) {
        // 以时间计速，每 72 秒转一周，不随显示器刷新率变化。
        camera.position.sub(controls.target).applyAxisAngle(up, -elapsed * Math.PI / 36000).add(controls.target);
        controls.update();
        dirty = true;
      }
      if (dirty) {
        renderer.render(scene, camera);
        dirty = false;
      }
      frameId = requestAnimationFrame(animate);
    }
    function visibility() {
      cancelAnimationFrame(frameId);
      previous = performance.now();
      dirty = true;
      if (!document.hidden) frameId = requestAnimationFrame(animate);
    }
    function motion() { setSpin(!preference.matches); }
    // 拖动中滚轮也会触发 OrbitControls 的 end，所有指针松开才算空闲。
    const pointers = new Set();
    function release(event) {
      if (pointers.delete(event.pointerId)) rest();
    }
    function cancelGesture() {
      if (pointers.size) rest();
      pointers.clear();
    }
    canvas.addEventListener('pointerdown', event => {
      pointers.add(event.pointerId);
      canvas.dataset.pointerFocus = '';
    });
    canvas.addEventListener('blur', () => delete canvas.dataset.pointerFocus);
    document.addEventListener('pointerup', release);
    document.addEventListener('pointercancel', release);
    window.addEventListener('blur', cancelGesture);
    controls.addEventListener('end', rest);
    let lastPolar = controls.getPolarAngle();
    controls.addEventListener('change', () => {
      constrainView();
      const polar = controls.getPolarAngle();
      if (Math.abs(polar - lastPolar) > .0001 || studies[current]?.shots || current === 'chumarket') {
        fit();
        lastPolar = polar;
      }
      dirty = true;
    });
    canvas.addEventListener('keydown', event => {
      delete canvas.dataset.pointerFocus;
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      switch (event.key) {
        case 'ArrowLeft': orbitBy(.15, 0); break;
        case 'ArrowRight': orbitBy(-.15, 0); break;
        case 'ArrowUp': orbitBy(0, -.12); break;
        case 'ArrowDown': orbitBy(0, .12); break;
        case 'Home': reset(); rest(); break;
        case '+': case '=': zoom(1.2); break;
        case '-': zoom(1 / 1.2); break;
        default: return;
      }
      event.preventDefault();
    });
    spin.onclick = () => setSpin(spin.getAttribute('aria-pressed') !== 'true');
    byId('gallery-reset').onclick = () => { reset(); rest(); };
    byId('gallery-in').onclick = () => zoom(1.2);
    byId('gallery-out').onclick = () => zoom(1 / 1.2);
    byId('gallery-prev').onclick = () => step(-1);
    byId('gallery-next').onclick = () => step(1);
    const regions = {
      tower: '武昌', bridge: '桥梁', qc: '汉阳', tv: '汉阳', customs: '汉口', wuda: '武昌',
      lake: '东湖', chutian: '东湖', hongshan: '武昌', watertower: '汉口', museum: '武昌',
      honglou: '武昌', yingwuzhou: '桥梁', guiyuan: '汉阳', qintai: '汉阳'
    };
    const filters = byId('gallery-regions');
    let campusFilter = false;
    function selectRegion(region) {
      campusFilter = region === '高校';
      byId('gallery-index-title').textContent = campusFilter ? '高校建筑' : '全部建筑';
      for (const tab of filters.children) tab.setAttribute('aria-pressed', String(tab.textContent === region));
      // The high-resolution file orders its main list by package number.
      // Keep the same campus sequence in both editions, including tab order.
      const keys = campusFilter ? campusKeys : galleryKeys.filter(key =>
        region === '全部' || entries.get(key).dataset.region === region);
      list.replaceChildren(...keys.map(key => entries.get(key)));
      index.scrollTop = 0;
    }
    for (const label of ['全部', '高校', '汉口', '汉阳', '武昌', '东湖', '桥梁']) {
      const tab = document.createElement('button');
      tab.textContent = label;
      tab.onclick = () => selectRegion(label);
      filters.appendChild(tab);
    }
    byId('gallery-grid').onclick = () => {
      if (!entries.size) {
        for (const key of galleryKeys) {
          const button = document.createElement('button'), image = new Image();
          button.dataset.key = key;
          button.dataset.region = ATLAS_SITES[key]?.region || COMPANION_SITES[key]?.region || regions[key];
          button.setAttribute('aria-current', String(key === current));
          image.src = 'data:image/jpeg;base64,' + LANDMARK_PLATES[key];
          image.alt = '';
          image.loading = 'lazy';
          const name = title(key);
          if (campusKeys.includes(key)) button.setAttribute('aria-label', name);
          button.append(image, campusCaption(key, name));
          button.onclick = () => { index.close(); show(key, campusFilter ? campusKeys : galleryKeys); };
          entries.set(key, button);
        }
      }
      selectRegion(sequence === campusKeys ? '高校' : '全部');
      index.showModal();
      const selected = list.querySelector('[aria-current="true"]');
      selected.focus({ preventScroll: true });
      selected.scrollIntoView({ block: 'center' });
    };
    byId('gallery-close').onclick = () => index.close();
    const study = byId('gallery-study'), plate = byId('study-plate'), views = byId('study-views');
    function openPlate(id) {
      const label = studyTitles(current)[id] || '全貌';
      plate.src = 'data:image/jpeg;base64,' + LANDMARK_PLATES[id];
      plate.alt = title(current) + ' · ' + label;
      byId('study-title').textContent = plate.alt;
      for (const button of views.children) button.setAttribute('aria-pressed', String(button.dataset.view === id));
    }
    byId('study-open').onclick = () => {
      views.replaceChildren();
      for (const [id, label] of [[current, '全貌'], ...Object.entries(studyTitles(current))]) {
        const button = document.createElement('button');
        button.dataset.view = id;
        button.textContent = label.split(' · ').at(-1);
        button.onclick = () => openPlate(id);
        views.appendChild(button);
      }
      openPlate(current);
      study.showModal();
    };
    byId('study-close').onclick = () => study.close();
    study.addEventListener('close', () => plate.removeAttribute('src'));
    study.addEventListener('click', event => {
      if (event.target === study) study.close();
    });
    study.addEventListener('keydown', event => {
      if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
      event.preventDefault();
      const buttons = [...views.children], i = buttons.findIndex(b => b.getAttribute('aria-pressed') === 'true');
      const next = buttons[(i + buttons.length + (event.key === 'ArrowLeft' ? -1 : 1)) % buttons.length];
      next.click();
      next.focus();
    });
    index.addEventListener('click', event => {
      if (event.target === index) index.close();
    });
    app.cleanups.push(() => {
      ++ticket;
      study.close();
      cancelAnimationFrame(frameId);
      document.removeEventListener('pointerup', release);
      document.removeEventListener('pointercancel', release);
      window.removeEventListener('blur', cancelGesture);
      document.removeEventListener('visibilitychange', visibility);
      window.removeEventListener('resize', resize);
      window.removeEventListener('hashchange', fromHash);
      preference.removeEventListener('change', motion);
      controls.dispose();
      clearSubject();
      Object.values(materials).forEach(mat => { mat.map?.dispose(); mat.dispose(); });
      shadowTarget.dispose();
      projection.dispose();
      floor.material.dispose();
      floor.geometry.dispose();
      keyLight.shadow.map?.dispose();
      renderer.dispose();
    });
    motion();
    await fromHash();
    if (app.state === 'failed') return;
    resize();
    renderer.render(scene, camera);
    preference.addEventListener('change', motion);
    window.addEventListener('hashchange', fromHash);
    window.addEventListener('resize', resize);
    document.addEventListener('visibilitychange', visibility);
    app.ready();
    visibility();
  }
