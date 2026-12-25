  // 地图图录和三维展厅共用同一套全貌条目。行吟阁的模型键和地图键不同。
  function atlasView(key) { return key === 'lake' ? 'xingyin' : key; }
  const galleryKeys = Object.keys(LANDMARK_PLATES).filter(key => Object.hasOwn(SITE_NAMES, atlasView(key)));
  if (new URLSearchParams(location.search).has('gallery')) return initializeGallery();

  async function initializeGallery() {
    const byId = id => document.getElementById(id);
    const stage = byId('stage'), index = byId('gallery-index'), list = byId('gallery-list');
    const spin = byId('gallery-spin'), preference = matchMedia('(prefers-reduced-motion: reduce)');
    document.body.dataset.gallery = '';
    byId('loadMessage').textContent = '正在布置建筑展厅…';
    const models = await unpackArchitecture(PACKED_ARCHITECTURE);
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
      cobalt: 0x27447a,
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
        const metal = ['bronze', 'steel', 'bridgeSteel', 'plaqueGold', 'patina', 'qcGilt', 'tvSteel', 'tvGlass'].includes(key);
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
      for (const mesh of subject.children) {
        mesh.geometry.dispose();
        if (mesh.isInstancedMesh) mesh.dispose();
      }
      subject.clear();
    }
    function mount(key) {
      clearSubject();
      renderer.clippingPlanes = [];
      subject.position.setScalar(0);
      subject.scale.setScalar(1);
      // The map has a tight hairpin around Guishan. Use the metre-scale bridge in the gallery.
      for (const name of key === 'qc' ? ['qc', 'tiemen'] : [key === 'bridge' ? 'bridge_metric' : key]) addParts(name);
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
          if (name === 'tiemen') placeTiemen(mesh);
          else if (name === 'qc') mesh.scale.set(.85, .92, .60);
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
      tower: [-1.55, .45, .6], bridge: [2.8, 1.41, 1.84], yingwuzhou: [2.9, 1, 1.03],
      guiyuan: [.54, .78, 1], lake: [.48, .395, 1], wuda: [.81, .662, 1], museum: [.585, .648, 1], qintai: [.6, .74, 1]
    };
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
      const span = Math.max(2 * Math.max(...radii) / (portrait ? .92 : .71),
        (top + bottom) * w / h / (portrait ? .56 : h < 520 ? .70 : .75));
      const offset = (top - bottom) / 2;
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
    function reset() {
      bridgeViews.hidden = current !== 'bridge';
      selectBridgeShot('span');
      camera.position.fromArray(directions[current] || [.54, .53, 1.28]).setLength(4);
      controls.maxZoom = current === 'bridge' ? 54 : 6;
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
      if (!shot || current !== 'bridge') return;
      if (shot === 'span') {
        reset();
      } else {
        const {at, eye, width, height} = bridgeShots[shot];
        controls.target.copy(subject.localToWorld(new THREE.Vector3(...at)));
        camera.position.fromArray(eye).setLength(4).add(controls.target);
        camera.zoom = controls.maxZoom;
        controls.update();
        fit();
        const aspect = stage.clientWidth / stage.clientHeight;
        const widthInMetres = Math.max(width * (aspect < 1 ? .55 : 1), height * aspect);
        if (shot === 'pier' && aspect < 1) {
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
    const title = key => key === 'qc' ? '晴川阁 · 铁门关' : SITE_NAMES[atlasView(key)].title;
    function show(key) {
      if (!galleryKeys.includes(key)) key = 'tower';
      if (current !== key) mount(key);
      current = key;
      const name = title(key), i = galleryKeys.indexOf(key);
      document.title = name + ' · 建筑展厅 · 水墨江城';
      stage.setAttribute('aria-label', name + '三维模型');
      byId('gallery-title').textContent = name.replaceAll(' · ', '·');
      byId('gallery-title').style.setProperty('--letters', name.replaceAll(' ', '').length);
      byId('gallery-count').textContent = String(i + 1).padStart(2, '0');
      byId('gallery-total').textContent = galleryKeys.length;
      byId('gallery-prev').title = '上一座 · ' + title(galleryKeys[(i + galleryKeys.length - 1) % galleryKeys.length]);
      byId('gallery-next').title = '下一座 · ' + title(galleryKeys[(i + 1) % galleryKeys.length]);
      const map = new URL(location.href);
      map.searchParams.delete('gallery');
      map.hash = 'view=' + atlasView(key);
      byId('gallery-back').href = map.href;
      if (location.hash !== '#' + key) history.replaceState(null, '', '#' + key);
      for (const item of list.children) item.setAttribute('aria-current', String(item.dataset.key === key));
      reset();
      resumeAt = 0;
    }
    function step(direction) {
      show(galleryKeys[(galleryKeys.indexOf(current) + direction + galleryKeys.length) % galleryKeys.length]);
    }
    function fromHash() { show(location.hash.slice(1)); }
    function animate(now) {
      if (document.hidden || app.state === 'failed') return;
      // 窗口限帧时也按实耗时间旋转，仅截断长挂起后的跳变。
      const elapsed = THREE.MathUtils.clamp(now - previous, 0, 250);
      previous = now;
      if (!pointers.size && !index.open && spin.getAttribute('aria-pressed') === 'true' && now >= resumeAt) {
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
      if (Math.abs(polar - lastPolar) > .0001) {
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
    byId('gallery-grid').onclick = () => {
      if (!list.children.length) {
        for (const key of galleryKeys) {
          const button = document.createElement('button'), image = new Image();
          button.dataset.key = key;
          button.setAttribute('aria-current', String(key === current));
          image.src = 'data:image/jpeg;base64,' + LANDMARK_PLATES[key];
          image.alt = '';
          button.append(image, title(key));
          button.onclick = () => { index.close(); show(key); };
          list.appendChild(button);
        }
      }
      index.showModal();
      list.querySelector('[aria-current="true"]').focus();
    };
    byId('gallery-close').onclick = () => index.close();
    index.addEventListener('click', event => {
      if (event.target === index) index.close();
    });
    app.cleanups.push(() => {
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
    fromHash();
    resize();
    renderer.render(scene, camera);
    preference.addEventListener('change', motion);
    window.addEventListener('hashchange', fromHash);
    window.addEventListener('resize', resize);
    document.addEventListener('visibilitychange', visibility);
    app.ready();
    visibility();
  }
