
  /* ═════════ 十二、镜头 ═════════ */
  const countrysideGround = buildCountryside(COUNTRYSIDE, countryMap.image.data);
  function orbit(at, ty, dist, azDeg, elDeg) {
    const a = azDeg * Math.PI / 180, e = elDeg * Math.PI / 180;
    return {
      pos: { x: at.x + dist * Math.cos(e) * Math.sin(a), y: ty + dist * Math.sin(e), z: at.z + dist * Math.cos(e) * Math.cos(a) },
      target: { x: at.x, y: ty, z: at.z }
    };
  }
  const wudaAt = AT.wuda;
  const VIEWS = {
    home:    orbit({ x: 200, z: -120 }, 10, 860, 8, 13),
    // 顺江下望：龟山、蛇山左右夹江，大桥横锁江心，黄鹤楼立在右岸山头。
    core:    orbit({ x: -66, z: -42 }, 60, 320, -15, 13.5),
    tower:   orbit(AT.tower, terrainTop(AT.tower.x, AT.tower.z) + 13, 100, -48, 13),
    bridge:  orbit(AT.bridge, 6.2, 174, -71, 11),
    qc:      orbit(qc.position, qc.position.y + 7, 112, 79, 7),
    tv:      orbit(AT.tv, 82, 350, 104, 7),
    customs: orbit(customs.position, 19, 114, 129, 10),
    wuda:    orbit(wudaAt, terrainTop(wudaAt.x, wudaAt.z) + 2.35, 112, 143, 28),
    xingyin:  orbit(xingyin.position, xingyin.position.y + 5, 68, 22, 17),
    lake:    orbit(lakeC, 3, 560, 14, 25),
    chutian: orbit(AT.chutian, terrainTop(AT.chutian.x, AT.chutian.z) + 14, 155, 22, 19),
    hongshan:   orbit(AT.hongshan, terrainTop(AT.hongshan.x, AT.hongshan.z) + 11, 125, 18, 18),
    watertower: orbit(watertower.position, 13, 95, -68, 10),
    museum:     orbit(AT.museum, 6, 150, 146, 20),
    honglou:    orbit(AT.honglou, terrainTop(AT.honglou.x, AT.honglou.z) + 6, 120, 19, 14),
    yingwuzhou: orbit(AT.yingwuzhou, 16, 320, -22, 6),
    guiyuan:    orbit(AT.guiyuan, 5, 135, 21, 29),
    qintai:     orbit(AT.qintai, 4, 110, 25, 23)
  };
  for (const { key, view } of cityAtlas.sites.values()) VIEWS[key] = view;
  const townText = '汉水自西北来，于南岸嘴汇入长江。江北为汉口，两江之间是汉阳，大江东南岸为武昌。';
  const pedestalText = townText + '沙盘外沿取武汉市界之形，放大三镇，江湖方位依实测。';
  const COPY_TEXT = {
    home:    townText + '江湖方位依实测，楼塔放大，密集处略调间距。',
    core:    '龟蛇隔江对峙：蛇山踞武昌，上有黄鹤楼；龟山在汉阳，顶立电视塔。大桥自蛇山头跨向龟山东麓。',
    tower:   '从蛇山西麓拾级而上，经过胜像宝塔、三楚一楼牌坊和归鹤池，抵达主楼。楼高五十一点四米，西面顶层悬「黃鶴樓」匾。',
    bridge:  '全长一千六百七十点四米。正桥八墩九孔，每孔跨度一百二十八米。上层通汽车，下层走双线铁路，两端各有一对七层桥头堡。',
    qc:      '在汉阳龟山东麓的禹功矶上，北望汉水入江口，东濒长江，与黄鹤楼夹江相望。一九八四年起复建，旁有铁门关。',
    tv:      '塔身二百二十一点二米，海拔三百一十一点四米，一九八五年建成，中国第一座自行设计施工的电视塔，人称「亚洲桅杆」。',
    customs: '一九二四年落成，主楼四层、钟楼五层，通高四十五点八五米，文艺复兴式样，钟面直径四米。正门上方，石刻「江汉关」三字自右向左排列。',
    wuda:    '一九三一年落成，依狮子山南坡而建，三座罗马券拱门连起四栋斋舍，门上是歇山亭楼，绿琉璃瓦掩在樱花里。',
    xingyin: '行吟阁立于听涛景区湖畔。三层方阁上覆翠瓦，阁前屈原像面湖而立，荷风桥连接岸边游径。',
    lake:    '中国最大的城中湖，水域约三十三平方公里，绿道一百零五公里。磨山三面环水，自南岸伸入湖中。',
    chutian: '从湖畔凤标拾级而上，三百四十五级石阶通往磨山楚天台。台高三十五点二六米，外五层内六层，楼顶立一只铜凤。',
    hongshan:   '宝通禅寺依洪山南坡层层而上，为武汉四大丛林之一。寺后洪山宝塔始建于元代，八面七级，砖石仿木。',
    watertower: '一九〇九年落成，八角形塔身，高四十一米余，曾是汉口最高的建筑，塔顶兼作消防瞭望。',
    museum:     '楚式高台建筑，一主两翼，深檐高脊。馆藏曾侯乙编钟、越王勾践剑，是楚文化的重镇。',
    honglou:    '一九一〇年建成，原为湖北谘议局。一九一一年武昌起义后，湖北军政府在此成立。今为辛亥革命博物院北区。',
    yingwuzhou: '三塔悬索桥，二〇一四年底通车。桥名出自崔颢「芳草萋萋鹦鹉洲」——诗里的鹦鹉洲早已没入江中。',
    guiyuan:    '始建于清顺治十五年（一六五八年），以五百罗汉堂闻名，武汉四大丛林之一。',
    qintai:     '相传春秋时俞伯牙在此鼓琴，钟子期听出「高山流水」，二人结为知音。台在龟山西麓，临月湖。'
  };
  for (const [key, site] of Object.entries(ATLAS_SITES)) COPY_TEXT[key] = site.text;
  const COPY = Object.fromEntries(Object.entries(COPY_TEXT).map(([k, text]) => [k, [SITE_NAMES[k].title, text]]));
  // The ridge has its own close views, without six overlapping map labels.
  for (const asset of towerRidge.assets) {
    const key = asset.userData.parkAsset;
    const centre = new THREE.Box3().setFromObject(asset).getCenter(new THREE.Vector3());
    const angle = THREE.MathUtils.radToDeg(asset.rotation.y);
    // Alternate sides of the path where the previous roof or the tower would
    // otherwise block the view. Bearings are offsets from each entrance.
    const azimuth = { park_bell: -34, park_spring: -28, park_winter: 40, park_yuefei: 31 };
    VIEWS[key] = orbit(centre, centre.y, 12, angle + (azimuth[key] ?? 34), RIDGE_STUDIES[key].west ? 14 : 17);
    COPY[key] = [asset.name, ridgePlates.find(p => p.plate === key).caption];
  }
  const captureMode = /[?&]capture=1\b/.test(location.search);
  if (captureMode) document.body.setAttribute('data-capture', '');
  const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)');
  let reduce = motionPreference.matches, sceneDirty = true;
  let gestureActive = false, inputPending = false;
  const noteInput = () => { inputPending = true; };
  camera.position.copy(VIEWS.core.pos);
  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.addEventListener('change', () => { sceneDirty = true; });
  controls.enableDamping = !reduce; controls.dampingFactor = .06;
  controls.rotateSpeed = .6; controls.zoomSpeed = .8;
  controls.minDistance = 22; controls.maxDistance = 2600;
  controls.maxPolarAngle = Math.PI * .47;
  controls.target.copy(VIEWS.core.target);
  controls.update();

  const cardTitle = document.getElementById('cardTitle'), cardText = document.getElementById('cardText'), card = document.getElementById('card');
  const buttons = Array.from(document.querySelectorAll('#nav button'));
  let activeView = 'core', cameraMode = 'preset', flight = null, flightStart=0;
  // Close-up camera targets use the local axes of the baked Blender meshes.
  const bridgeInscriptions = {
    // The tablet is set into the Wuchang parapet facing the footway.
    bridge: { model: bridge, at: V(5.67,12.652,-86.24), front: V(-1,.11,-.06), width: 1.37, distance: 2.37, plate: 'bridge-name' },
    yingwuzhou: { model: yingwuzhou, at: V(0,34.25,1.09), front: V(.12,.07,1), width: 17, distance: 23, plate: 'yingwuzhou-detail' }
  };
  const bridgeCraft = {
    bridge: {
      model: bridge, at: V(5.90,14.77,49.80435), front: V(-1,.19,.19), width: 2.9, distance: 3.35,
      plate: 'bridge-craft', label: '铸铁栏花',
      caption: '荷叶旁，一尾鲤鱼游过铸铁栏板。沿桥再走几步，还能找到花枝上的喜鹊和梅枝下的小鹿。'
    },
    yingwuzhou: {
      model: yingwuzhou, at: V(7.40,10.6,34), front: V(.66,.28,-.70), width: 11.8, distance: 11,
      // Leave the full drop from cable clamp to girder above the desktop navigation.
      landscape: { at: V(7.40,10.3,34), front: V(1,.22,.37), distance: 20 },
      plate: 'yingwuzhou-craft', label: '主缆与吊杆',
      caption: '沿着橙红色主缆找到索夹，顺成对的吊杆向下看，杆脚的锚套和耳板扣在桥面外侧的边梁上。'
    }
  };
  let bridgeCloseView = 'whole';
  let layoutDirty = true, safeRect = null, uiBlocks = [], layoutSignature = '', markFarScale = 1, overviewDistance = 1150;
  const walkSelect = document.getElementById('walk-view');
  const walkPrev = document.getElementById('walk-prev'), walkNext = document.getElementById('walk-next');
  const walkHint = document.getElementById('walk-hint'), bridgeWhole = document.getElementById('bridge-whole');
  const hintEl = document.getElementById('hint');
  try { if (localStorage.getItem('shuimo-hint-used') === '1') hintEl.toggleAttribute('data-used', true); } catch (_) {}
  buttons.forEach(b => { if (SITE_NAMES[b.dataset.view]?.nav) b.textContent = SITE_NAMES[b.dataset.view].nav; });
  const layout = createMapLayout(() => { layoutDirty = true; }, leaveWalk, () => {
    if (bridgeCloseView === 'whole') return false;
    flyTo(activeView, 'whole');
    buttons.find(b => b.dataset.view === activeView)?.focus({ preventScroll: true });
    return true;
  }, () => clearTip());
  scene.updateMatrixWorld(true);
  const surveyRadius = Math.hypot(Math.max(-X0, X1), Math.max(-ZTOP, ZBOT));
  const viewBounds = {};
  towerRidge.assets.forEach((model, i) => { viewBounds[model.userData.parkAsset] = towerRidge.assetBounds[i]; });
  for (const object of pickables) {
    const key = object.userData.focus;
    viewBounds[key] = cityAtlas.sites.get(key)?.bounds || new THREE.Box3().setFromObject(object);
  }
  viewBounds.home = pickables.filter(object => object.userData.focus !== 'lake')
    .map(object => viewBounds[object.userData.focus]);
  // 从沙湖一带沿 70° 方位、42° 俯角看：江城在上、东湖在下，竖幅从题头到导览都有画。
  // 先把街区和湖岸换算到这个机位的右、上、后三轴。
  const portraitHome = orbit({ x: 365, z: -120 }, LAND_Y, 1, 70, 42);
  const portraitTarget = V().copy(portraitHome.target), portraitEye = V().copy(portraitHome.pos);
  const portraitBack = portraitEye.clone().sub(portraitTarget).normalize();
  const mapToView = new THREE.Matrix4().lookAt(portraitEye, portraitTarget, camera.up).setPosition(portraitTarget).invert();
  const portraitSites = LAKE.map(([x, z]) => V(x, LAND_Y, z).applyMatrix4(mapToView));
  const houseVariants = new Set();
  for (const mesh of scene.children) {
    // 同款建筑的各材质批次共用落点。启动时读取完整分布，之后的视锥裁剪不会改变取景。
    const variant = mesh.userData.cityVariant;
    if (!variant || houseVariants.has(variant)) continue;
    houseVariants.add(variant);
    for (let i = 0; i < mesh.count; i++) {
      portraitSites.push(V().fromArray(mesh.instanceMatrix.array, i * 16 + 12).applyMatrix4(mesh.matrixWorld).applyMatrix4(mapToView));
    }
  }
  for (const box of viewBounds.home) {
    for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) {
      portraitSites.push(V(x, y, z).applyMatrix4(mapToView));
    }
  }
  const portraitAimY = .45;
  function portraitHomeView() {
    const width = safeRect.right - safeRect.left, height = safeRect.bottom - safeRect.top;
    const focal = H / (2 * Math.tan(THREE.MathUtils.degToRad(mapFov('home') / 2)));
    const halfWidth = width / 2 - 2, above = height * portraitAimY - 2, below = height * (1 - portraitAimY) - 2;
    let distance = 22;
    for (const { x, y, z } of portraitSites) {
      // 深度为 distance - z；每个点到题头、导览和两侧都再留两像素。
      const depth = focal * Math.max(Math.abs(x) / halfWidth, y / above, -y / below);
      distance = Math.max(distance, z + depth);
    }
    return { target: portraitTarget.clone(), pos: portraitTarget.clone().addScaledVector(portraitBack, distance) };
  }
  // 手动环绕仍可退到容纳整块测绘地形的距离。
  const surveyBounds = new THREE.Box3(V(X0, LAND_Y, ZTOP), V(X1, LAND_Y, ZBOT));
  // Follow the curve as well as the straight truss. A single box around both banks
  // would fit a large empty rectangle beside the Hanyang approach.
  const bridgeSlices = new Map(), bridgePoint = new THREE.Vector3();
  eachLandmarkCopy(bridge, (part, matrix) => {
    const vertices = part.geometry.attributes.position;
    for (let i = 0; i < vertices.count; i++) {
      bridgePoint.fromBufferAttribute(vertices,i).applyMatrix4(matrix);
      const slice = Math.floor(bridgePoint.z / 12);
      if (!bridgeSlices.has(slice)) bridgeSlices.set(slice,new THREE.Box3());
      bridgeSlices.get(slice).expandByPoint(bridgePoint.applyMatrix4(bridge.matrixWorld));
    }
  });
  const bridgeBounds = [...bridgeSlices.values()];
  viewBounds.chutian = [viewBounds.chutian, new THREE.Box3().setFromObject(moshanGate)];
  viewBounds.core = [viewBounds.tower, viewBounds.qc, viewBounds.tv, ...bridgeBounds];
  const isFramed = key => layout.compact || ((W < H || baseMode === 'pedestal') && key === 'home') || (key !== 'home' && key !== 'lake');
  // 两江和黄鹤楼共用镜头（从江面手动回到西园时同一机位仍指向同一座建筑）；其余建筑景点用窄视角接近界画平行透视。
  const WIDE_VIEWS = new Set(['home', 'core', 'tower']);
  function mapFov(key) {
    if (!walkSelect.hidden) return W / H < .9 ? 52 : 38;
    if (key === 'home' && baseMode === 'pedestal') return W < H ? 41 : 31;
    if (WIDE_VIEWS.has(key)) return W < H ? 60 : 50;
    if (RIDGE_STUDIES[key]) return W < H ? 63 : 54;
    if (key === 'lake' || (activeView === key && bridgeCloseView !== 'whole')) return W / H < .9 ? 52 : 38;
    return W / H < .9 ? 36 : 26;
  }
  // 沙盘前后纵深不对称，分别求投影左右、上下的极值，在安全区内对齐整条市界。
  function pedestalHomeView() {
    const back = V().copy(orbit({x:0,z:0}, 0, 1, W < H ? 0 : 28, W < H ? 67 : 36).pos);
    const right = V(0,1,0).cross(back).normalize(), up = back.clone().cross(right);
    const scale = Math.tan(mapFov('home') * Math.PI / 360) * .94 / H;
    const tx = (safeRect.right - safeRect.left) * scale, ty = (safeRect.bottom - safeRect.top) * scale;
    const {points, bottom, top} = pedestalGroup.userData.frame;
    const v = V();
    let l = -Infinity, r = -Infinity, b = -Infinity, t = -Infinity;
    for (const [x,z] of points) for (const y of [bottom, top]) {
      v.set(x,y,z);
      const u = v.dot(right), h = v.dot(up), d = v.dot(back);
      l = Math.max(l, d*tx-u); r = Math.max(r, d*tx+u);
      b = Math.max(b, d*ty-h); t = Math.max(t, d*ty+h);
    }
    const target = right.multiplyScalar((r-l)/2).addScaledVector(up, (t-b)/2);
    const pos = target.clone().addScaledVector(back, Math.max((r+l)/(2*tx), (t+b)/(2*ty)));
    // 旋转轴留在盘面，近看时不会钻进底座。
    target.addScaledVector(back, -target.y/back.y);
    return {pos, target};
  }
  function viewFor(key) {
    const close = activeView === key && (bridgeCloseView === 'name' ? bridgeInscriptions[key]
      : bridgeCloseView === 'craft' && bridgeCraft[key]);
    if (close) {
      const pose = (!layout.compact && W >= H && close.landscape) || close;
      const target = close.model.localToWorld(pose.at.clone());
      const front = pose.front.clone().applyQuaternion(close.model.quaternion).normalize();
      const halfFov = THREE.MathUtils.degToRad(mapFov(key) / 2);
      const distance = Math.max(pose.distance, close.width * H / (2 * W * Math.tan(halfFov)));
      return { target, pos: target.clone().addScaledVector(front, distance) };
    }
    if (key === 'home' && baseMode === 'pedestal') return pedestalHomeView();
    // 竖屏让大桥沿对角线连接左上电视塔与右下黄鹤楼，窄屏仍按各地标边界退让。
    const portraitCore = W < H && key === 'core';
    let base = VIEWS[key];
    if (portraitCore) base = orbit({ x: -86, z: -49 }, 85, 428, 29, 14);
    if (W < H && key === 'home') return portraitHomeView();
    if (key === 'home' && !layout.compact && safeRect.bottom < H) {
      // 武昌东南街区前排的屋脚对齐导览安全线。沿画面竖轴平移，保留江天地平线。
      const target = V().copy(base.target), pos = V().copy(base.pos).lerp(target, .04);
      const back = pos.clone().sub(target).normalize();
      const up = V(0, 1, 0).projectOnPlane(back).normalize();
      const toFrontRow = gv(114.3594, 30.5080, LAND_Y).sub(pos);
      const depth = -toFrontRow.dot(back);
      const halfHeight = depth * Math.tan(THREE.MathUtils.degToRad(mapFov(key) / 2));
      const safeY = (1 - 2 * safeRect.bottom / H) * halfHeight;
      const lift = toFrontRow.dot(up) - safeY;
      return { pos: pos.addScaledVector(up, lift), target: target.addScaledVector(up, lift) };
    }
    // Look east across the full lake: its long axis fills the vertical page.
    const portraitLake = W < H && key === 'lake';
    if (portraitLake) base = orbit(lakeC, 3, 560, 266, 59);
    if (W < H && key === 'tower') base = orbit(AT.tower, VIEWS.tower.target.y, 100, -66, 18);
    const portraitBridge = key === 'bridge' && W < H;
    const landscapeBridge = key === 'bridge' && !layout.compact && W >= H;
    if (landscapeBridge) base = orbit(AT.bridge, 6.2, 174, 140, 7);
    if (portraitBridge) base = orbit(AT.bridge, 6.2, 174, -100, 8);
    if (!isFramed(key)) return base;
    const atlasSite = cityAtlas.sites.get(key);
    const bounds = key === 'tower' ? [viewBounds.tower, ...towerPark.assetBounds] : key === 'bridge' ? bridgeBounds
      : atlasSite ? atlasSite.slices : viewBounds[key];
    let fill = atlasSite ? .96 : RIDGE_STUDIES[key] ? 1 : .8;
    if (key === 'shanghaichurch' && !layout.compact) fill = 1.12;
    if (portraitLake) fill = .96;
    if (key === 'chutian') fill = .98;
    if (key === 'xingyin') fill = layout.compact ? .98 : 1.28;
    if (key === 'honglou') fill = layout.compact ? .90 : .97;
    if (key === 'hongshan') fill = layout.compact ? .96 : 1.06;
    if (key === 'guiyuan') fill = layout.compact ? .94 : 1.04;
    if (key === 'qintai') fill = layout.compact ? .94 : 1.13;
    if (key === 'wuda') fill = layout.compact ? .96 : 1.19;
    if (key === 'qc') fill = layout.compact ? .97 : 1.13;
    if (key === 'museum' || key === 'tower' || key === 'customs' || key === 'watertower' || (key === 'bridge' && !layout.compact)) fill = .97;
    if (layout.compact && (key === 'home' || key === 'bridge')) fill = portraitBridge ? .99 : .92;
    // 顺江的锁江构图让两山和大桥撑满画面，鹦鹉洲大桥留在镜头后方。
    if (key === 'core' && !layout.compact && W >= H) fill = .96 + .14 * THREE.MathUtils.smoothstep(W / H, 1.6, 1.78);
    if (portraitCore) fill = .95;
    const view = fittedView(base, bounds, safeRect, W, H, mapFov(key), fill, portraitCore, RIDGE_STUDIES[key] ? 2 : 22);
    if (key === 'core' && !layout.compact && W >= H) {
      // 江面和大桥压在导览之上，天空留给远山和太阳。
      view.target.y += -12.0;
      view.pos.y += -12.0;
    }
    if (landscapeBridge) {
      // Frame the truss against the river, with Yellow Crane Tower at the left bank.
      const back = view.pos.clone().sub(view.target).normalize();
      const offset = V(0, 1, 0).cross(back).normalize().multiplyScalar(-58);
      offset.y = 13;
      view.pos.add(offset);
      view.target.add(offset);
      // On narrower desktops leave room for the approach on the right.
      const extra = 28 * (1 - THREE.MathUtils.smoothstep(W/H, 1.14, 1.55));
      view.pos.addScaledVector(back, extra);
    }
    if (key === 'qc') {
      // Along the river, keep the pavilion and gate framed below the Guishan podium.
      view.pos.y -= 3.0;
      view.target.y -= 3.0;
    }
    if (key === 'yingwuzhou' && !layout.compact && W >= H) {
      // Slightly wider step-back and upward tilt keep the Guishan TV Tower spire cleanly inside the scroll frame.
      const back = view.pos.clone().sub(view.target).normalize();
      view.pos.addScaledVector(back, 120);
      view.pos.y += 2;
      view.target.y += 44;
    }
    return view;
  }
  function stopFlight() {
    if (flight) { flight.kill(); flight = null; }
    gsap.killTweensOf([camera.position, controls.target, card]);
    card.style.opacity = '1'; card.style.transform = 'none';
  }
  const lens = { fov: camera.fov };
  function moveCamera(view, animate) {
    const fov = view.fov ?? mapFov(activeView);
    if (!animate || reduce) {
      lens.fov = camera.fov = fov;
      camera.updateProjectionMatrix();
      sceneDirty = true;
      camera.position.copy(view.pos); controls.target.copy(view.target); controls.update();
      return;
    }
    flightStart=performance.now();
    flight = gsap.timeline({ paused:true, onUpdate: () => controls.update(),
      onComplete: () => {
        camera.fov = fov;
        camera.updateProjectionMatrix();
        sceneDirty = true;
        flight.kill(); flight = null;
      } });
    flight.to(lens, { fov, duration: 2.6, ease: 'power3.inOut' }, 0)
      .to(camera.position, { ...view.pos, duration: 2.6, ease: 'power3.inOut' }, 0)
      .to(controls.target, { ...view.target, duration: 2.6, ease: 'power3.inOut' }, 0)
      .fromTo(card, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: .45 }, 0);
  }
  function scenicPose(site, ex, ez, horizDist, pitchDeg, lx, ly, lz) {
    const l = site.localToWorld(V(lx, ly, lz));
    const raw = site.localToWorld(V(ex, 0, ez));
    const dir = V(raw.x - l.x, 0, raw.z - l.z).setLength(horizDist);
    const exW = l.x + dir.x, ezW = l.z + dir.z;
    const groundY = plantingSurface(exW, ezW) ?? terrainTop(exW, ezW);
    const eyW = Math.max(groundY + 7.2, l.y + horizDist * Math.tan(THREE.MathUtils.degToRad(pitchDeg)));
    return [[exW, eyW, ezW], l.toArray()];
  }
  function scenicWorldPose(tx, ty, tz, dx, dz, pitchDeg) {
    const horiz = Math.hypot(dx, dz);
    const ex = tx + dx, ez = tz + dz;
    const groundY = plantingSurface(ex, ez) ?? terrainTop(ex, ez);
    const ey = Math.max(groundY + 7.2, ty + horiz * Math.tan(THREE.MathUtils.degToRad(pitchDeg)));
    return [[ex, ey, ez], [tx, ty, tz]];
  }
  const qintaiGroundY = plantingSurface(qintai.position.x, qintai.position.z) ?? terrainTop(qintai.position.x, qintai.position.z);
  const scenicWalkViews = {
    // 贴着花冠望向中券门，保留瓦檐上方的天光。
    'wuda-arch': ['武大 · 樱道望斋舍', ...scenicWorldPose(wudaAt.x + .15, wuda.position.y + 2.3, wudaAt.z, -17.5, -37.1, 5.4)],
    'lake-dyke': ['东湖 · 听涛水杉堤', ...scenicWorldPose(xingyin.position.x - 4, LAND_Y + 3.8, xingyin.position.z - 1, -17.5, 53, 15)],
    'moshan-steps': ['磨山 · 楚天台石阶', ...scenicPose(chutian, 3.7, 68, 63, 12.5, 0, 17.6, 0)],
    'qintai-lake': ['古琴台 · 月湖曲岸', ...scenicWorldPose(qintai.position.x - 2, qintaiGroundY + 3.0, qintai.position.z + 2, -36, -26, 15.0)],
    'baotong-steps': ['宝通寺 · 山门石阶', ...scenicPose(hongshan, -15, 78, 60, 15.5, 0, 10.5, 2)],
  };
  const scenicWalkKeys = new Set(Object.keys(scenicWalkViews));
  const SCENIC_SITE_WALKS = {
    wuda: 'wuda-arch', lake: 'lake-dyke', xingyin: 'lake-dyke',
    chutian: 'moshan-steps', qintai: 'qintai-lake', hongshan: 'baotong-steps'
  };
  const walkViews={
    'hy-in':['汉阳 · 茶棚入巷',[-211,3.1,34],[-222,2.52,31.3]],
    'hy-door':['汉阳 · 茶棚后院',[-226.45,2.95,28.45],[-224,1.05,24]],
    'hy-court':['汉阳 · 沿巷小院',[-238.1,3.62,39.15],[-230.4,2.40,44.5]],
    'hy-out':['汉阳 · 回望武汉长江大桥',[-205.3,3.1,35.1],[-81,2.5,-20]],
    'wc-in':['武昌 · 从江岸入里分',[-68.2,3,85],[-57.8,3.55,76.6]],
    'wc-door':['武昌 · 转角公寓',[-46.45,3.42,79.75],[-40.7,2.74,76.4]],
    'wc-court':['武昌 · 灰瓦人家',[-29,4.23,53],[-37,1.72,58.9]],
    'wc-out':['武昌 · 回望鹦鹉洲长江大桥',[-66,3.18,84.4],[-159,17.1,121]],
    'hy-above':['汉阳 · 茶棚与江岸',[-249,53,70],[-200,1,-1]],
    'wc-above':['武昌 · 里分与红桥',[-28,61,44],[-99,6,124]],
    ...scenicWalkViews,
  };
  // Portrait entry compositions keep the foreground action inside the narrower field of view.
  const portraitWalkViews={
    'hy-in':[[-207.3,3.4,34.6],[-218.1,1.80,32.47]],
    'wc-in':[[-64.3,3.4,87],[-56.05,2.08,80.37]],
    'wc-door':[[-47.9,3.5,79.6],[-41.65,2.1,75.1]],
    'wc-court':[[-29,4.23,53],[-36.8,1.85,55.8]],
  };
  const walkKeys = Object.keys(walkViews);
  for (const [name, filter] of [
    ['街巷近景', k => !scenicWalkKeys.has(k) && !k.endsWith('-above')],
    ['小城沙盘斜俯视', k => k.endsWith('-above')],
    ['名胜步道', k => scenicWalkKeys.has(k)],
  ]) {
    const group=document.createElement('optgroup');
    group.label=name;
    for (const [key,[label]] of Object.entries(walkViews)) {
      if (filter(key)) {
        const idx = walkKeys.indexOf(key) + 1;
        group.append(new Option(`${idx}/${walkKeys.length} · ${label}`, key));
      }
    }
    walkSelect.append(group);
  }
  let walkReturn, walkColdStart = false, walkHintTimer = null, walkHintFadeTimer = null;
  let baseMode = 'scroll';
  const baseToggle = document.getElementById('base-toggle');
  const seasonToggleEl = document.getElementById('season-toggle');
  const seasonMarkEl = document.getElementById('season-mark');
  const seasonMenuEl = document.getElementById('season-menu');
  const seasonLiveEl = document.getElementById('season-live');
  const seasonOptions = [...seasonMenuEl.querySelectorAll('.season-opt')];
  const seasonCtrl = createSeasonController({
    onDirty: () => { sceneDirty = true; },
    isReducedMotion: () => reduce
  });
  function syncSeasonUI(key, { announce = false } = {}) {
    const info = SEASONS[key] || SEASONS.plain;
    document.body.dataset.season = info.key;
    seasonMarkEl.textContent = info.mark;
    seasonToggleEl.setAttribute('aria-label', '四时：' + info.name);
    for (const opt of seasonOptions) {
      const checked = opt.dataset.season === info.key;
      opt.setAttribute('aria-checked', String(checked));
      opt.tabIndex = checked ? 0 : -1;
    }
    if (announce && !seasonMenuEl.contains(document.activeElement)) {
      seasonLiveEl.textContent = '画卷已换作' + info.name;
    }
  }
  function hideWalkHint() {
    clearTimeout(walkHintTimer); clearTimeout(walkHintFadeTimer);
    walkHintTimer = walkHintFadeTimer = null;
    if (walkHint.hidden) return;
    if (reduce) { walkHint.hidden = true; walkHint.removeAttribute('data-fading'); return; }
    walkHint.toggleAttribute('data-fading', true);
    walkHintFadeTimer = setTimeout(() => { walkHint.hidden = true; walkHint.removeAttribute('data-fading'); }, 420);
  }
  function showWalkHint() {
    let seen = false;
    try { seen = sessionStorage.getItem('shuimo-walk-hint') === '1'; sessionStorage.setItem('shuimo-walk-hint', '1'); } catch (_) {}
    if (seen) return;
    clearTimeout(walkHintTimer); clearTimeout(walkHintFadeTimer);
    walkHint.textContent = layout.compact
      ? '单指旋转 · 双指缩放 · 点 ‹ › 看下一处'
      : '拖拽旋转 · 滚轮缩放 · 点 ‹ › 看下一处';
    walkHint.removeAttribute('data-fading');
    walkHint.hidden = false;
    // 等街巷首帧真正绘出后再开始计时，避免冷启动着色器编译吃掉阅读时间。
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (!walkHint.hidden) walkHintTimer = setTimeout(hideWalkHint, 4800);
    }));
  }
  app.cleanups.push(() => { clearTimeout(walkHintTimer); clearTimeout(walkHintFadeTimer); });
  function focusWalkSelect(pointer) {
    if (pointer) walkSelect.setAttribute('data-pointer-focus', '');
    else walkSelect.removeAttribute('data-pointer-focus');
    walkSelect.focus({ preventScroll: true });
  }
  walkSelect.addEventListener('keydown', () => walkSelect.removeAttribute('data-pointer-focus'));
  walkSelect.addEventListener('blur', () => walkSelect.removeAttribute('data-pointer-focus'));
  function stepWalk(delta) {
    const idx = (walkKeys.indexOf(walkSelect.value) + delta + walkKeys.length) % walkKeys.length;
    hideWalkHint();
    visitWalk(walkKeys[idx]);
  }
  walkPrev.addEventListener('click', () => stepWalk(-1));
  walkNext.addEventListener('click', () => stepWalk(1));
  let skipWalkUrlSync = false;
  function applyBridgeClose(key, mode) {
    bridgeCloseView = bridgeInscriptions[key] && (mode === 'name' || mode === 'craft') ? mode : 'whole';
    bridgeWhole.hidden = bridgeCloseView === 'whole';
    layout.setBridgeDetail(bridgeCloseView === 'craft');
    controls.minDistance = RIDGE_STUDIES[key] ? 2 : bridgeCloseView === 'craft' ? 2
      : bridgeCloseView === 'name' ? (key === 'bridge' ? 1.2 : 6) : 22;
    cardTitle.replaceChildren(campusCaption(key, COPY[key][0]));
    cardText.textContent = bridgeCloseView === 'craft' ? bridgeCraft[key].caption
      : bridgeCloseView === 'name' && key === 'bridge'
      ? '武昌桥头栏杆上嵌着竖排石刻「長江大橋」，落款一九五七年十月。沿灰色桁梁望去，上层是公路，下层是双线铁路。'
      : key === 'home' && baseMode === 'pedestal' ? pedestalText : COPY[key][1];
    if (bridgeWhole.hidden && document.activeElement === bridgeWhole) {
      buttons.find(b => b.dataset.view === key)?.focus({ preventScroll: true });
    }
  }
  function syncUrlHash() {
    const hash = formatMapHash({
      view: activeView,
      walk: walkSelect.hidden ? null : walkSelect.value,
      season: seasonCtrl.current,
      base: baseMode
    });
    if (location.hash !== hash && !(hash === '' && location.hash === '')) {
      history.replaceState(null, '', location.pathname + location.search + hash);
    }
  }
  function applyBaseState(nextBase, { refit = true, announce = false, animate = false } = {}) {
    const target = nextBase === 'pedestal' ? 'pedestal' : 'scroll';
    const changed = target !== baseMode;
    baseMode = target;
    const isPed = baseMode === 'pedestal';
    pedestalU.uPedestal.value = isPed ? 1 : 0;
    pedestalGroup.visible = isPed;
    distantRidgeMeshes.forEach(m => { m.visible = !isPed; });
    document.body.dataset.base = baseMode;
    if (changed && activeView === 'home') cardText.textContent = isPed ? pedestalText : COPY.home[1];
    baseToggle?.setAttribute('aria-pressed', String(isPed));
    if (announce) seasonLiveEl.textContent = isPed ? '画卷已换作立体沙盘底座' : '画卷已换作宣纸长卷';
    layoutSignature = '';
    sceneDirty = true;
    if (changed && refit && app.state === 'ready' && walkSelect.hidden && activeView === 'home' && cameraMode === 'preset') {
      refreshLayout(false);
      moveCamera(viewFor('home'), animate);
    }
  }
  function toggleBase() {
    if (!walkSelect.hidden) return;
    applyBaseState(baseMode === 'pedestal' ? 'scroll' : 'pedestal', { refit: true, announce: true, animate: true });
    syncUrlHash();
  }
  baseToggle?.addEventListener('click', toggleBase);
  function applySeasonState(nextKey, { immediate = false, announce = false } = {}) {
    if (!seasonCtrl.apply(nextKey, { immediate })) return false;
    syncSeasonUI(seasonCtrl.current, { announce });
    if (atlas.open) showPlate(plateMode, plateMode === 'craft' ? craftIndex : detailIndex);
    return true;
  }
  function selectSeason(nextKey, { announce = true } = {}) {
    if (!applySeasonState(nextKey, { announce })) return false;
    syncUrlHash();
    return true;
  }
  for (const opt of seasonOptions) {
    opt.addEventListener('click', () => {
      const announce = layout.compact;
      selectSeason(opt.dataset.season, { announce });
    });
  }
  seasonMenuEl.addEventListener('keydown', event => {
    const map = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
    let nextIdx = -1;
    const curIdx = SEASON_KEYS.indexOf(seasonCtrl.current);
    if (Object.hasOwn(map, event.key)) {
      nextIdx = (curIdx + map[event.key] + SEASON_KEYS.length) % SEASON_KEYS.length;
    } else if (event.key === 'Home') nextIdx = 0;
    else if (event.key === 'End') nextIdx = SEASON_KEYS.length - 1;
    if (nextIdx < 0) return;
    event.preventDefault();
    const targetKey = SEASON_KEYS[nextIdx];
    selectSeason(targetKey, { announce: false });
    seasonOptions[nextIdx]?.focus({ preventScroll: true });
  });
  function leaveWalk() {
    if (walkSelect.hidden) return;
    hideWalkHint();
    walkSelect.hidden = walkPrev.hidden = walkNext.hidden = true;
    walkSelect.removeAttribute('data-pointer-focus');
    if (walkColdStart) {
      walkColdStart = false;
      selectView('core', 'whole');
      controls.maxPolarAngle = Math.PI * .47;
      controls.minDistance = 22;
      camera.fov = mapFov('core');
      camera.updateProjectionMatrix();
      layoutSignature = '';
    } else {
      cameraMode=walkReturn.mode;
      applyBridgeClose(activeView, walkReturn.bridgeCloseView);
      controls.maxPolarAngle=Math.PI*.47;
      controls.minDistance=walkReturn.minDistance;
      controls.maxDistance=walkReturn.maxDistance;
      camera.fov=mapFov(activeView);
      camera.updateProjectionMatrix();
      if (cameraMode==='manual') moveCamera(walkReturn,false);
      else layoutSignature=''; // Refit the preset after the dock has been restored.
    }
    walkReturn=null;
    sceneDirty=true;
    if (!skipWalkUrlSync) syncViewState();
  }
  function visitWalk(key) {
    if (!Object.hasOwn(walkViews,key)) return false;
    const enteringWalk = walkSelect.hidden;
    if (enteringWalk) walkReturn={
      mode:cameraMode, bridgeCloseView, fov:lens.fov, minDistance:controls.minDistance, maxDistance:controls.maxDistance,
      pos:camera.position.clone(), target:controls.target.clone()
    };
    clearTip();
    stopFlight();
    bridgeCloseView='whole'; cameraMode='manual';
    bridgeWhole.hidden = true;
    layout.setBridgeDetail(false);
    controls.maxPolarAngle=Math.PI*.55;
    controls.minDistance=22;
    controls.enableDamping=false;
    controls.update();
    layout.setPainting(true,false,'退出街巷');
    walkSelect.hidden = walkPrev.hidden = walkNext.hidden = false;
    walkSelect.value=key;
    farHills.update({ horizonY: 0, azimuth: controls.getAzimuthalAngle(), fit: 0, streetView: 1, width: W, height: H, sunDiameter });
    if (enteringWalk) showWalkHint();
    refreshLayout(false);
    const desktopPose=walkViews[key].slice(1);
    const [eye,look]=(camera.aspect<.75 && portraitWalkViews[key]) || desktopPose;
    const position=new THREE.Vector3(...eye);
    const isScenic = scenicWalkKeys.has(key);
    const target = isScenic
      ? new THREE.Vector3(...look)
      : new THREE.Vector3(...look).sub(position).setLength(24).add(position);
    moveCamera({ pos: position, target, fov: isScenic ? mapFov('core') : undefined }, false);
    controls.enableDamping=!reduce;
    sceneDirty=true;
    syncUrlHash();
    syncViewState();
    return true;
  }
  walkSelect.addEventListener('change',()=>{ hideWalkHint(); visitWalk(walkSelect.value); });
  function resolveHashView(parsed) {
    return parsed.view && Object.hasOwn(COPY, parsed.view) ? parsed.view : 'core';
  }
  function restoreWalkFromHash(){
    const parsed = parseMapHash(location.hash, VIEWS, walkViews);
    applySeasonState(parsed.season, { announce: false });
    applyBaseState(parsed.base, { refit: true, announce: false, animate: false });
    if (parsed.walk) {
      if (walkSelect.hidden || walkSelect.value !== parsed.walk) visitWalk(parsed.walk);
      else if (parsed.dirty) syncUrlHash();
      return true;
    }
    // 先解析目标视角（缺省为 core），与冷启动保持一致；若当前已在同一视角且不在街巷中，保留手动镜头。
    const targetView = resolveHashView(parsed);
    if (app.state === 'ready') {
      if (!walkSelect.hidden || targetView !== activeView) flyTo(targetView);
      else if (parsed.dirty) syncUrlHash();
      else syncViewState();
      return false;
    }
    if (!walkSelect.hidden) layout.setPainting(false);
    else if (parsed.dirty) syncUrlHash();
    return false;
  }
  window.addEventListener('hashchange',restoreWalkFromHash);
  app.cleanups.push(()=>window.removeEventListener('hashchange',restoreWalkFromHash));
  function flyTo(key, mode = 'whole') {
    if (app.state !== 'ready' || !Object.hasOwn(VIEWS, key)) return;
    if (!walkSelect.hidden) {
      skipWalkUrlSync = true;
      layout.setPainting(false);
      skipWalkUrlSync = false;
    }
    layout.markEntered();
    clearTip();
    stopFlight();
    // 消除上一次手势的惯性，防止它与新镜头竞争。
    controls.enableDamping = false; controls.update(); controls.enableDamping = !reduce;
    selectView(key, mode);
    document.body.toggleAttribute('data-poem-rest', true);
    refreshLayout(false);
    moveCamera(viewFor(key), true);
    const navKey = ['chutian','xingyin'].includes(key) ? 'lake' : key;
    const btn = buttons.find(b => b.dataset.view === navKey);
    const firstInGroup = btn && btn.parentElement?.querySelector('button') === btn;
    (firstInGroup ? btn.parentElement : btn)?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }
  // 切换景点的状态部分：导览高亮、说明卡和网址。首帧前从 #view= 恢复时也用它，不动镜头。
  function selectView(key, mode = 'whole') {
    activeView = key; cameraMode = 'preset';
    cityAtlas.focus(key);
    const navKey = ['chutian','xingyin'].includes(key) ? 'lake' : key;
    buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.view === navKey)));
    document.querySelectorAll('#nav .grp').forEach(g => g.toggleAttribute('data-active', !!g.querySelector('[aria-pressed="true"]')));
    applyBridgeClose(key, mode);
    syncViewState();
  }
  // 网址记下当前景点（默认的「两江」不带井号），可直接分享；街巷仍用 #walk=。
  // 已在全城预设视角时，「回全城」标为不可用并写明原因。
  const resetView = document.getElementById('reset-view');
  function sharedView() {
    const parsed = parseMapHash(location.hash, VIEWS, walkViews);
    return parsed.view && Object.hasOwn(COPY, parsed.view) ? parsed.view : null;
  }
  function syncViewState() {
    const atHome = activeView === 'home' && cameraMode === 'preset' && walkSelect.hidden;
    resetView.setAttribute('aria-disabled', String(atHome));
    if (atHome) resetView.title = '已在全城视角';
    else resetView.removeAttribute('title');
    if (!walkSelect.hidden) return;
    syncUrlHash();
  }
  buttons.forEach(b => b.addEventListener('click', () => flyTo(b.dataset.view)));
  // 点击区印把对应片区平稳滚入单行导览中央，方便浏览该区景点而不强行跳镜头。
  document.querySelectorAll('#nav .gl').forEach(stamp => stamp.addEventListener('click', () => {
    const grp = stamp.closest('.grp');
    document.querySelectorAll('#nav .grp').forEach(g => g.toggleAttribute('data-active', g === grp));
    grp?.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'nearest', inline: 'center' });
  }));
  // 零占位单键快捷键（仅收在「⋯」说明中，不影响不用快捷键的用户）。
  document.addEventListener('keydown', event => {
    if (app.state !== 'ready' || atlas.open || event.isComposing || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.target && /^(INPUT|SELECT|TEXTAREA)$/.test(event.target.tagName)) return;
    const k = event.key.toLowerCase();
    if (k === 'm') document.getElementById('sound').click();
    else if (k === 'n' && walkSelect.hidden) turnNorth();
    else if (k === 'b' && walkSelect.hidden) toggleBase();
    else if (k === 'p' && walkSelect.hidden) document.getElementById('painting-toggle').click();
    else if (k === 's') {
      const step = event.shiftKey ? -1 : 1;
      const idx = (SEASON_KEYS.indexOf(seasonCtrl.current) + step + SEASON_KEYS.length) % SEASON_KEYS.length;
      selectSeason(SEASON_KEYS[idx], { announce: true });
    }
  });
  resetView.addEventListener('click', () => { if (resetView.getAttribute('aria-disabled') !== 'true') flyTo('home'); });
  bridgeWhole.addEventListener('click', () => { if (bridgeCloseView !== 'whole') flyTo(activeView, 'whole'); });
  document.getElementById('walk-open').addEventListener('click', event => {
    visitWalk(SCENIC_SITE_WALKS[activeView] || 'hy-in');
    focusWalkSelect(event.detail > 0);
  });
  function turnNorth() {
    if (app.state !== 'ready') return;
    const savedPos = camera.position.clone(), savedTarget = controls.target.clone();
    const dx = savedPos.x - savedTarget.x, dz = savedPos.z - savedTarget.z;
    const startAz = Math.atan2(dx, dz), horiz = Math.hypot(dx, dz), y = savedPos.y;
    if (Math.abs(startAz) < .5 * Math.PI / 180 || horiz < 1e-3) return;
    clearTip();
    stopFlight();
    // 先排空 OrbitControls 残余阻尼增量，再还原当前快照，保证目标点、距离与俯仰角丝毫不变。
    controls.enableDamping = false;
    controls.update();
    camera.position.copy(savedPos);
    controls.target.copy(savedTarget);
    controls.update();
    controls.enableDamping = !reduce;
    cameraMode = 'manual';
    syncViewState();
    const cx = savedTarget.x, cz = savedTarget.z;
    if (reduce) {
      camera.position.set(cx, y, cz + horiz);
      controls.update();
      sceneDirty = true;
      return;
    }
    const state = { a: startAz };
    const duration = Math.min(1.4, Math.max(.45, Math.abs(startAz) / Math.PI * 1.3));
    flightStart = performance.now();
    flight = gsap.timeline({
      paused: true,
      onUpdate: () => {
        camera.position.set(cx + Math.sin(state.a) * horiz, y, cz + Math.cos(state.a) * horiz);
        controls.update();
        sceneDirty = true;
      },
      onComplete: () => {
        camera.position.set(cx, y, cz + horiz);
        controls.update();
        sceneDirty = true;
        flight.kill(); flight = null;
      }
    });
    flight.to(state, { a: 0, duration, ease: 'power2.inOut' }, 0);
    sceneDirty = true;
  }
  document.getElementById('compass').addEventListener('click', turnNorth);
  const atlas = document.getElementById('atlas'), atlasSite = document.getElementById('atlas-site');
  const atlasPlate = document.getElementById('atlas-plate'), detailButton = document.getElementById('atlas-detail');
  const atlasTrigger = document.getElementById('atlas-open');
  const details = { ...originalDetails };
  const campusGroup = document.createElement('optgroup');
  campusGroup.label = '高校建筑';
  for (const key of atlasKeys) {
    if (ATLAS_MODELS[key]) {
      details[key] = Object.entries(ATLAS_MODELS[key].details).map(([id, label]) => [id, '看' + label.split(' · ').at(-1)]);
    }
    if (!campusKeys.includes(key)) atlasSite.add(new Option(COPY[atlasView(key)][0], key));
  }
  for (const key of campusKeys) campusGroup.appendChild(new Option(COPY[atlasView(key)][0], key));
  atlasSite.appendChild(campusGroup);
  const nameButton = document.getElementById('atlas-name'), locateButton = document.getElementById('atlas-locate');
  const craftButton = document.getElementById('atlas-craft');
  function craftPlates(key) {
    if (companionPlates[key]) return companionPlates[key];
    return bridgeCraft[key] ? [bridgeCraft[key]] : [];
  }
  let plateMode = 'whole', detailIndex = 0, craftIndex = 0;
  // The studio renders arrive on a grey cyclorama. Print each one onto the map's paper the
  // first time it opens: the backdrop becomes paper, paint settles to a light wash, value
  // steps become ink lines, and the same fibre runs through it. The original shows meanwhile.
  const printedPlates = new Map(), printedUrls = new Map();
  const plateLinTbl = new Float32Array(256);
  for (let c = 0; c < 256; c++) plateLinTbl[c] = Math.pow(c / 255, 2.2);
  let atlasPrefetchA = 0, atlasPrefetchB = 0;
  function clearAtlasPrefetch() {
    if (atlasPrefetchA) { clearTimeout(atlasPrefetchA); atlasPrefetchA = 0; }
    if (atlasPrefetchB) { clearTimeout(atlasPrefetchB); atlasPrefetchB = 0; }
  }
  app.cleanups.push(clearAtlasPrefetch);
  atlas.addEventListener('close', clearAtlasPrefetch);
  function printPlate(key, sKey = seasonCtrl.current) {
    const cacheKey = key + ':' + sKey;
    if (!printedPlates.has(cacheKey)) printedPlates.set(cacheKey, (async () => {
      const source = new Image();
      source.src = 'data:image/jpeg;base64,' + LANDMARK_PLATES[key];
      await source.decode();
      const w = source.naturalWidth, h = source.naturalHeight;
      const canvas = document.createElement('canvas');
      canvas.width = w; canvas.height = h;
      const context = canvas.getContext('2d', { willReadFrequently: true });
      context.drawImage(source, 0, 0);
      const image = context.getImageData(0, 0, w, h), px = image.data;
      const paper = sharedInk.uPaper.value, ink = sharedInk.uInk.value;
      const pR = paper.r * 255, pG = paper.g * 255, pB = paper.b * 255;
      const kR = ink.r * 255, kG = ink.g * 255, kB = ink.b * 255;
      // Backdrop colour from the four corners.
      let bgR = 0, bgG = 0, bgB = 0;
      for (const [cx, cy] of [[4, 4], [w - 5, 4], [4, h - 5], [w - 5, h - 5]]) {
        const idx = (cy * w + cx) * 4;
        bgR += px[idx] * .25; bgG += px[idx + 1] * .25; bgB += px[idx + 2] * .25;
      }
      const lum = new Float32Array(w * h);
      for (let i = 0; i < w * h; i++) lum[i] = (.26 * px[i * 4] + .59 * px[i * 4 + 1] + .15 * px[i * 4 + 2]) / 255;
      const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
      const fibre = (x, y) => { const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453; return s - Math.floor(s); };
      // The white stone needs room above the sunlit faces for the paper highlights.
      const washGain = key.startsWith('park_stupa') ? .89 : 1.08;
      const OCHRE0 = sKey === 'spring' ? .20 : sKey === 'autumn' ? .52 : .785;
      const OCHRE1 = 1.658, INDIGO0 = 3.75, INDIGO1 = 4.363, TAU = Math.PI * 2;
      const capWarm = sKey === 'snow' ? .022 : sKey === 'rain' ? .038 : sKey === 'autumn' ? .072 : sKey === 'spring' ? .065 : .06;
      const capCool = sKey === 'snow' ? .012 : sKey === 'rain' ? .016 : sKey === 'spring' ? .025 : .021;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const i = y * w + x, o = i * 4;
        const r = px[o], g = px[o + 1], b = px[o + 2], l = lum[i], l255 = l * 255;
        const ground = 1 - smooth(10, 34, Math.hypot(r - bgR, g - bgG, b - bgB));
        // Light wash over the value of the drawing (zero per-pixel allocations).
        const wash = smooth(.04, .96, Math.min(1, l * washGain + .05));
        let rOut = kR + (pR - kR) * wash + (r - l255) * .5;
        let gOut = kG + (pG - kG) * wash + (g - l255) * .5;
        let bOut = kB + (pB - kB) * wash + (b - l255) * .5;
        // 图录册页与主图同守浅绛色谱：色相收拢至赭石与花青并压低彩度。
        if (Math.max(rOut, gOut, bOut) - Math.min(rOut, gOut, bOut) > 2) {
          const rl = plateLinTbl[Math.min(255, Math.max(0, rOut | 0))], gl = plateLinTbl[Math.min(255, Math.max(0, gOut | 0))], bl = plateLinTbl[Math.min(255, Math.max(0, bOut | 0))];
          const l_ = Math.cbrt(.4122214708 * rl + .5363325363 * gl + .0514459929 * bl);
          const m_ = Math.cbrt(.2119034982 * rl + .6806995451 * gl + .1073969566 * bl);
          const s_ = Math.cbrt(.0883024619 * rl + .2817188376 * gl + .6299787005 * bl);
          const L = .2104542553 * l_ + .7936177850 * m_ - .0040720468 * s_;
          const A = 1.9779984951 * l_ - 2.4285922050 * m_ + .4505937099 * s_;
          const B = .0259040371 * l_ + .7827717662 * m_ - .8086757660 * s_;
          let C = Math.hypot(A, B);
          if (C > 1e-4) {
            const hRad = (Math.atan2(B, A) + TAU) % TAU;
            let t = hRad;
            if (hRad > OCHRE1 && hRad < INDIGO0) t = hRad < 2.0 ? OCHRE1 : INDIGO0;
            else if (hRad > INDIGO1 || hRad < OCHRE0) {
              const toIndigo = hRad > INDIGO1 ? hRad - INDIGO1 : hRad + TAU - INDIGO1;
              const toOchre = hRad < OCHRE0 ? OCHRE0 - hRad : OCHRE0 + TAU - hRad;
              t = toIndigo < toOchre ? INDIGO1 : OCHRE0;
            }
            C = Math.min(C, t < 2.5 ? capWarm : capCool);
            const a2 = C * Math.cos(t), b2 = C * Math.sin(t);
            const l2 = L + .3963377774 * a2 + .2158037573 * b2;
            const m2 = L - .1055613458 * a2 - .0638541728 * b2;
            const s2 = L - .0894841775 * a2 - 1.2914855480 * b2;
            const lc = l2 * l2 * l2, mc = m2 * m2 * m2, sc = s2 * s2 * s2;
            rOut = Math.pow(Math.min(1, Math.max(0, 4.0767416621 * lc - 3.3077115913 * mc + .2309699292 * sc)), 1 / 2.2) * 255;
            gOut = Math.pow(Math.min(1, Math.max(0, -1.2684380046 * lc + 2.6097574011 * mc - .3413193965 * sc)), 1 / 2.2) * 255;
            bOut = Math.pow(Math.min(1, Math.max(0, -.0041960863 * lc - .7034186147 * mc + 1.7076147010 * sc)), 1 / 2.2) * 255;
          }
        }
        // Sobel on value: an ink line wherever the drawing turns.
        let edge = 0;
        if (x > 0 && y > 0 && x < w - 1 && y < h - 1) {
          const gx = lum[i - w + 1] + 2 * lum[i + 1] + lum[i + w + 1] - lum[i - w - 1] - 2 * lum[i - 1] - lum[i + w - 1];
          const gy = lum[i + w - 1] + 2 * lum[i + w] + lum[i + w + 1] - lum[i - w - 1] - 2 * lum[i - w] - lum[i - w + 1];
          edge = smooth(.16, .55, Math.hypot(gx, gy)) * (.65 + .35 * fibre(x >> 3, y >> 3)) * .82;
        }
        const grain = (fibre(x, y) - .5) * 7;
        rOut += (kR - rOut) * edge; gOut += (kG - gOut) * edge; bOut += (kB - bOut) * edge;
        px[o] = rOut + (pR - rOut) * ground + grain;
        px[o + 1] = gOut + (pG - gOut) * ground + grain;
        px[o + 2] = bOut + (pB - bOut) * ground + grain;
      }
      context.putImageData(image, 0, 0);
      const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/jpeg', .9));
      const url = URL.createObjectURL(blob);
      app.cleanups.push(() => URL.revokeObjectURL(url));
      printedUrls.set(cacheKey, url);
      return url;
    })().catch(() => null));
    return printedPlates.get(cacheKey);
  }
  function showPlate(mode = 'whole', index = 0) {
    const key = atlasSite.value, inscription = bridgeInscriptions[key];
    plateMode = mode;
    const detailView = mode === 'detail', nameView = mode === 'name';
    detailIndex = detailView && details[key] ? Math.min(index, details[key].length - 1) : 0;
    const detail = details[key] && details[key][detailIndex], nextDetail = details[key] && details[key][detailIndex + 1];
    const choices = craftPlates(key), craftView = mode === 'craft';
    craftIndex = craftView ? index : 0;
    const craft = choices[craftIndex], nextCraft = choices[craftView ? craftIndex + 1 : 0];
    const plateKey = craftView ? craft.plate : nameView ? inscription.plate : detailView ? detail[0] : key;
    const cacheKey = plateKey + ':' + seasonCtrl.current;
    craftButton.hidden = !craft;
    craftButton.textContent = nextCraft ? '看' + nextCraft.label : craftView ? '看全貌' : '';
    craftButton.setAttribute('aria-pressed', String(craftView));
    const caption = ATLAS_MODELS[key]?.details[plateKey];
    atlasPlate.alt = COPY[atlasView(key)][0] + ' · ' + (caption || (craftView ? craft.label : nameView ? '桥名题字' : detailView ? detail[1].slice(1) : '建筑全貌'));
    atlasPlate.src = printedUrls.get(cacheKey) || 'data:image/jpeg;base64,' + LANDMARK_PLATES[plateKey];
    atlasPlate.dataset.plate = cacheKey;
    printPlate(plateKey, seasonCtrl.current).then(url => {
      if (url && atlasPlate.dataset.plate === cacheKey) atlasPlate.src = url;
    });
    detailButton.hidden = !detail;
    detailButton.textContent = detailView ? (nextDetail ? nextDetail[1] : '看全貌') : detail ? detail[1] : '';
    detailButton.setAttribute('aria-pressed', String(detailView));
    document.getElementById('atlas-note').hidden = !(nameView && key === 'bridge');
    const siteText = COPY[atlasView(key)][1];
    document.getElementById('atlas-caption-text').textContent = caption || (craftView ? craft.caption : siteText.split('。')[0] + '。');
    nameButton.hidden = !inscription;
    nameButton.textContent = nameView ? '看全貌' : '看桥名';
    nameButton.setAttribute('aria-pressed', String(nameView));
    locateButton.textContent = craftView && bridgeCraft[key] ? '在地图中看构件' : nameView ? '在地图中看桥名' : '在地图中查看';
    // 册页页码：翻页时知道自己在第几幅、共几幅。
    document.getElementById('atlas-count').textContent = (atlasSite.selectedIndex + 1) + ' / ' + atlasSite.options.length;
    // 换幅时轻淡入，让翻页有可见的反馈。
    atlasPlate.classList.remove('turning');
    void atlasPlate.offsetWidth;
    atlasPlate.classList.add('turning');
    // 空闲时分步把相邻两幅印到纸上；关闭册页或连续翻页时立即取消未开始的预印，避免阻塞主线程。
    clearAtlasPrefetch();
    const n = atlasSite.options.length, at = atlasSite.selectedIndex;
    atlasPrefetchA = setTimeout(() => { atlasPrefetchA = 0; if (atlas.open) printPlate(atlasSite.options[(at + 1) % n].value); }, 180);
    atlasPrefetchB = setTimeout(() => { atlasPrefetchB = 0; if (atlas.open) printPlate(atlasSite.options[(at - 1 + n) % n].value); }, 420);
  }
  function openGallery(key) {
    const query = campusKeys.includes(key) ? '?gallery&campus#' : '?gallery#';
    location.assign(query + (galleryKeys.includes(key) ? key : 'tower'));
  }
  document.getElementById('gallery-open').addEventListener('click', () =>
    openGallery(activeView === 'xingyin' ? 'lake' : activeView));
  document.getElementById('atlas-gallery').addEventListener('click', () => {
    const key = atlasSite.value;
    const companion = plateMode === 'craft' && companionPlates[key]?.[craftIndex]?.plate.split('-')[0];
    openGallery(COMPANION_SITES[companion] ? companion : key);
  });
  atlasTrigger.addEventListener('click', event => {
    clearTip();
    layout.closeSeasonMenu();
    const companion = COMPANION_SITES[activeView];
    atlasSite.value = companion?.view || (activeView === 'xingyin' ? 'lake' : LANDMARK_PLATES[activeView] ? activeView : 'tower');
    if (companion) showPlate('craft', craftPlates(companion.view).findIndex(item => item.plate === activeView));
    else showPlate(bridgeCloseView);
    atlas.showModal();
    // 鼠标打开时把焦点放在册页本身，关闭按钮不亮焦点框；键盘打开仍落在「关闭」上。
    if (event.detail > 0) atlas.focus({ preventScroll: true });
  });
  atlasSite.addEventListener('change', () => showPlate());
  // 册页翻页：按下拉中的景点顺序前后翻，首尾相接；方向键同样可用。
  function turnPage(step) {
    const n = atlasSite.options.length, focused = document.activeElement;
    atlasSite.selectedIndex = (atlasSite.selectedIndex + step + n) % n;
    showPlate();
    // 新景点若没有当前聚焦的视图按钮（细部、构件、桥名），焦点留在册页内。
    if (atlas.contains(focused) && !focused.getClientRects().length) atlas.focus({ preventScroll: true });
  }
  document.getElementById('atlas-prev').addEventListener('click', () => turnPage(-1));
  document.getElementById('atlas-next').addEventListener('click', () => turnPage(1));
  // 在整本图录范围内跟踪触点，仅允许从画心发起的单指手势翻页；图注或边栏落入第二指时同样取消候选滑动。
  const activePointers = new Set();
  let swipe = null;
  const atlasStage = atlas.querySelector('.atlas-stage');
  atlas.addEventListener('pointerdown', event => {
    if (event.pointerType === 'mouse') return;
    activePointers.add(event.pointerId);
    if (activePointers.size > 1 || !atlasStage.contains(event.target) || event.target.closest('button')) {
      swipe = null;
      return;
    }
    swipe = { id: event.pointerId, x: event.clientX, y: event.clientY };
  });
  atlas.addEventListener('pointerup', event => {
    if (event.pointerType === 'mouse') return;
    activePointers.delete(event.pointerId);
    if (!swipe || swipe.id !== event.pointerId || activePointers.size > 0) {
      if (!activePointers.size) swipe = null;
      return;
    }
    const dx = event.clientX - swipe.x, dy = event.clientY - swipe.y;
    swipe = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.5) turnPage(dx < 0 ? 1 : -1);
  });
  atlas.addEventListener('pointercancel', event => { activePointers.delete(event.pointerId); swipe = null; });
  atlas.addEventListener('keydown', event => {
    if (event.target === atlasSite || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      turnPage(event.key === 'ArrowLeft' ? -1 : 1);
    }
  });
  detailButton.addEventListener('click', () => {
    if (plateMode !== 'detail') showPlate('detail', 0);
    else if (detailIndex + 1 < details[atlasSite.value].length) showPlate('detail', detailIndex + 1);
    else showPlate('whole');
  });
  craftButton.addEventListener('click', () => {
    const next = plateMode === 'craft' ? craftIndex + 1 : 0;
    if (next < craftPlates(atlasSite.value).length) showPlate('craft', next);
    else showPlate();
  });
  nameButton.addEventListener('click', () => showPlate(plateMode === 'name' ? 'whole' : 'name'));
  document.getElementById('atlas-close').addEventListener('click', () => atlas.close());
  locateButton.addEventListener('click', () => {
    const companion = plateMode === 'craft' && companionPlates[atlasSite.value]?.[craftIndex]?.plate.split('-')[0];
    atlas.close();
    if (RIDGE_STUDIES[companion]) flyTo(companion);
    else flyTo(atlasView(atlasSite.value), plateMode);
  });
  document.getElementById('atlas-walk').addEventListener('click', event => {
    atlas.close();
    visitWalk('hy-in');
    focusWalkSelect(event.detail > 0);
  });
  atlas.addEventListener('close', () => {
    activePointers.clear(); swipe = null;
    if (!atlas.open && walkSelect.hidden && app.state === 'ready') atlasTrigger.focus({ preventScroll: true });
  });
  atlas.addEventListener('click', event => { if (event.target === atlas) {
    const rect = atlas.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) atlas.close();
  } });
  app.cleanups.push(() => { if (atlas.open) atlas.close(); });
  let gestureStartCam = null;
  controls.addEventListener('start', () => {
    gestureActive = true; noteInput();
    gestureStartCam = camera.position.clone();
    clearTip();
    hideWalkHint();
    stopFlight(); cameraMode = 'manual';
    if (bridgeCloseView === 'name') applyBridgeClose(activeView, 'whole');
    syncViewState();
  });
  const endGesture = () => {
    if (gestureStartCam && camera.position.distanceToSquared(gestureStartCam) > 1 && !hintEl.hasAttribute('data-used')) {
      hintEl.toggleAttribute('data-used', true);
      try { localStorage.setItem('shuimo-hint-used', '1'); } catch (_) {}
    }
    gestureStartCam = null;
    gestureActive = false; noteInput();
  };
  controls.addEventListener('end', endGesture);
  renderer.domElement.addEventListener('pointercancel', endGesture);
  renderer.domElement.addEventListener('touchcancel', endGesture);
  motionPreference.addEventListener('change', event => {
    reduce = event.matches;
    sceneDirty = true;
    overlays.invalidate();
    seasonCtrl.finishIfReduced();
    const activeFlight = flight;
    controls.enableDamping = !reduce;
    if (reduce && activeFlight) {
      activeFlight.progress(1);
      stopFlight();
    } else {
      stopFlight();
    }
  });
  function enterScene() {
    const parsed = parseMapHash(location.hash, VIEWS, walkViews);
    applySeasonState(parsed.season, { immediate: true, announce: false });
    applyBaseState(parsed.base, { refit: false, announce: false });
    if (parsed.base === 'pedestal') refreshLayout(false);
    if (parsed.walk) {
      walkColdStart = true;
      visitWalk(parsed.walk);
      return;
    }
    const shared = resolveHashView(parsed);
    if (shared !== 'core') {
      selectView(shared);
      layoutSignature = ''; refreshLayout(false);
      if (layout.compact) {
        const btn = buttons.find(b => b.getAttribute('aria-pressed') === 'true');
        const firstInGroup = btn && btn.parentElement?.querySelector('button') === btn;
        (firstInGroup ? btn.parentElement : btn)?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      }
    }
    if (parsed.dirty) syncUrlHash();
    syncViewState();
    const view = viewFor(activeView);
    moveCamera(view, false);
    if (reduce) return;
    camera.position.sub(controls.target).multiplyScalar(1.35).add(controls.target);
    moveCamera(view, true);
  }

  const overlays = createMapOverlays(camera, controls, flyTo, buttons);

  /* ═════════ 十四、点选 ═════════ */
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), tip = document.getElementById('tip');
  const sitePickables = [...pickables, ...towerPark.assets, ...towerRidge.assets];
  function clearTip() {
    hoverEv = null;
    tip.style.opacity = 0;
    stage.classList.remove('hot');
  }
  function pick(ev) {
    const r = renderer.domElement.getBoundingClientRect();
    ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(sitePickables, true)[0];
    if (!hit) return null;
    let o = hit.object; while (o && !o.userData.focus && !o.userData.parkAsset) o = o.parent;
    return o || null;
  }
  let down = null;
  renderer.domElement.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY }; });
  renderer.domElement.addEventListener('pointerup', e => {
    if (!down) return;
    const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y); down = null;
    if (moved > 5) return;
    const o = pick(e);
    if (o) {
      clearTip();
      const key = o.userData.parkAsset;
      flyTo(key ? (RIDGE_STUDIES[key] ? key : 'tower') : o.userData.focus);
    }
  });
  const paintingToggle = document.getElementById('painting-toggle');
  const canHover = () => app.state === 'ready' && !flight && !atlas.open && walkSelect.hidden && !paintingToggle.hasAttribute('data-painting');
  // 悬停的 raycast 按帧节流：仅在静止常态浏览时响应鼠标，且四边留 8px 自动翻转，免得靠近屏边被切掉。
  let hoverEv = null, hoverQueued = false;
  function applyHover() {
    hoverQueued = false;
    const e = hoverEv;
    if (!e || !canHover()) { clearTip(); return; }
    const o = pick(e);
    stage.classList.toggle('hot', !!o);
    if (o) {
      tip.textContent = o.userData.name;
      const tw = tip.offsetWidth, th = tip.offsetHeight;
      let tx = e.clientX + 14, ty = e.clientY - 30;
      if (tx + tw > W - 8) tx = Math.max(8, e.clientX - tw - 12);
      if (ty < 8) ty = Math.min(H - th - 8, e.clientY + 18);
      tx = THREE.MathUtils.clamp(tx, 8, Math.max(8, W - tw - 8));
      ty = THREE.MathUtils.clamp(ty, 8, Math.max(8, H - th - 8));
      tip.style.left = tx + 'px'; tip.style.top = ty + 'px'; tip.style.opacity = 1;
    } else tip.style.opacity = 0;
  }
  renderer.domElement.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse' || e.buttons || !canHover()) { clearTip(); return; }
    hoverEv = e;
    if (!hoverQueued) { hoverQueued = true; requestAnimationFrame(applyHover); }
  });
  renderer.domElement.addEventListener('pointerleave', () => { clearTip(); noteInput(); });

  /* ═════════ 十五、循环 ═════════ */
  let W = 1, H = 1;
  const sun = document.getElementById('sun');
  const riverSky=document.getElementById('river-sky');
  riverSky.style.backgroundImage='url('+riverSkyImage+')';
  const farHills = createFarHills(document.getElementById('far-hills'));
  app.cleanups.push(() => farHills.dispose());
  let sunExtent = 1, sunDiameter = 1;
  const riverSun=new THREE.Vector3(-1,.20,.42).normalize(), skyPoint=new THREE.Vector3();
  function sunSlot(preferredX, scale, horizonY) {
    const size = sunDiameter * scale, radius = size / 2;
    const restingTop = (sunExtent - sunDiameter) * scale;
    const columns = [preferredX, radius, W - radius];
    for (const b of uiBlocks) columns.push(b.left - radius - 8, b.right + radius + 8);
    let best = null, distance = Infinity;
    for (const column of columns) {
      const x = THREE.MathUtils.clamp(column, radius, W - radius);
      // 每次横移都重新采样该处山脊，日盘下缘最多入山 15%。
      const ceiling = Math.min(horizonY - size, farHills.ridgeTopAt(x) - .85 * size) - 1;
      if (ceiling < 0) continue;
      const blocks = uiBlocks.filter(b => x + radius + 6 > b.left && x - radius - 6 < b.right);
      const tops = [Math.min(ceiling, restingTop), 0];
      for (const b of blocks) tops.push(b.top - size - 8, b.bottom + 8);
      for (const top of tops) {
        if (top < 0 || top > ceiling || blocks.some(b => top + size + 6 > b.top && top - 6 < b.bottom)) continue;
        const delta = (x - preferredX) ** 2 + (top - restingTop) ** 2;
        if (delta < distance) { best = { x, top }; distance = delta; }
        if (delta === 0) return best;
      }
    }
    return best;
  }
  function fitSunToSky(streetView) {
    // Project a horizontal sightline using the same off-centre lens as the map.
    const lens = camera.projectionMatrix.elements;
    const pitch = Math.PI / 2 - controls.getPolarAngle();
    const horizonY = H * .5 * (1 + lens[9] - lens[5] * Math.tan(pitch));
    const fit = THREE.MathUtils.clamp((horizonY - 8) / sunExtent, 0, 1);
    skyPoint.copy(camera.position).addScaledVector(riverSun,900).project(camera);
    const visible=skyPoint.z<1 && skyPoint.z>-1 ? 1.-THREE.MathUtils.smoothstep(Math.abs(skyPoint.x),.88,1.15) : 0;
    const position=THREE.MathUtils.clamp(50+50*skyPoint.x,-15,115);
    const left = THREE.MathUtils.lerp(64, position, streetView);
    // A distant cinnabar dab sits behind the street, clear of the silhouettes over the water.
    let disc = 1 - .46 * streetView;
    sun.style.setProperty('--sun-presence',(((1.-streetView*(1.-visible))*(1.-.54*streetView))*seasonU.uSunOpacity.value).toFixed(3));
    sun.style.setProperty('--sky-fit', fit.toFixed(4));
    // 完全淡出时让日盘收在自身中心，避免 4vh 的亚像素取整把零宽边界推到纸外。
    sun.style.transformOrigin = fit === 0 ? 'center' : '';
    // A continuous angle keeps the cloud banks in place through a complete camera orbit.
    const azimuth=controls.getAzimuthalAngle();
    farHills.update({ horizonY, azimuth, fit, streetView: (walkSelect.hidden && baseMode !== 'pedestal') ? streetView : 1, width: W, height: H, sunDiameter });
    const preferredX = W * left / 100 + sunDiameter / 2;
    let slot = fit > 0 && sunSlot(preferredX, fit * disc, horizonY);
    // 极窄的天际线若被控件占满，缩小朱砂点，保留山脊与纸边间的余地。
    while (fit > 0 && !slot && disc > .01) {
      disc *= .75;
      slot = sunSlot(preferredX, fit * disc, horizonY);
    }
    sun.style.left = ((slot ? slot.x : preferredX) - sunDiameter / 2) + 'px';
    sun.style.setProperty('--sun-disc', disc);
    const shift = slot ? slot.top - (sunExtent - sunDiameter) * fit * disc : 0;
    sun.style.setProperty('--sun-shift', shift + 'px');
    riverSky.style.setProperty('--sky-x',(50+43*Math.sin(azimuth)).toFixed(2)+'%');
    riverSky.style.setProperty('--sky-wash',(fit*(.15+.55*streetView)).toFixed(3));
  }
  function refreshLayout(refit = true) {
    const measured = layout.measure(W, H);
    safeRect = measured.rect; uiBlocks = captureMode ? [] : measured.blocks; layoutDirty = false;
    overlays.invalidate();
    sceneDirty = true; // 字体或控件可改变避让区域，即使安全区四边不动。
    const framed = !captureMode && isFramed(activeView);
    // 横幅不足时将沙盘略向左移，给东侧伸出的市界与题诗印章之间留白。
    if (framed && activeView === 'home' && baseMode === 'pedestal' && !layout.compact && W >= H) {
      const poem = document.getElementById('poem');
      if (!poem.hidden) {
        const right = poem.getBoundingClientRect().left - 16;
        const span = 1.7 * (safeRect.bottom - safeRect.top);
        safeRect.left = Math.max(safeRect.left, Math.min(W-right, right-span));
        safeRect.right = right;
      }
    }
    // 竖幅全城把三镇放在导览与题头之间，给横贯画幅的江面留出纵深。
    const portraitOverview = activeView === 'home' && W < H && baseMode !== 'pedestal';
    const signature = [framed, portraitOverview, W, H, ...Object.values(safeRect)].join(',');
    if (signature === layoutSignature) return;
    layoutSignature = signature;
    if (framed) {
      const cx = (safeRect.left + safeRect.right) / 2;
      const cy = THREE.MathUtils.lerp(safeRect.top, safeRect.bottom, portraitOverview ? portraitAimY : .5);
      camera.setViewOffset(W, H, W / 2 - cx, H / 2 - cy, W, H);
    } else camera.clearViewOffset();
    if (layout.compact || W < H) {
      const home = W < H && baseMode !== 'pedestal'
        ? fittedView(orbit({ x: 0, z: 0 }, 0, 1, 0, 18), surveyBounds, safeRect, W, H, mapFov('home'), .98)
        : viewFor('home');
      overviewDistance = Math.hypot(home.pos.x - home.target.x, home.pos.y - home.target.y, home.pos.z - home.target.z);
      controls.maxDistance = Math.max(2600, overviewDistance * 1.4);
      // 地标牌签仍以建成区的距离分级。
      const landmarkView = W < H
        ? fittedView(VIEWS.home, viewBounds.home, safeRect, W, H, mapFov('home'), .92)
        : home;
      const halfAngle = Math.PI / 360;
      const coverage = landmarkView.pos.distanceTo(landmarkView.target) * Math.tan(mapFov('home') * halfAngle) / Math.tan((W / H < .9 ? 52 : 38) * halfAngle);
      markFarScale = Math.max(1, coverage / 1500);
    } else {
      // 桌面最远只退到全城视角外一程，城市始终是画心，不露出测绘范围外的空纸。
      // An unframed preset (in a walk) is plain coordinates, so measure without vector methods.
      const { pos, target } = viewFor('home');
      overviewDistance = Math.hypot(pos.x - target.x, pos.y - target.y, pos.z - target.z);
      controls.maxDistance = overviewDistance * 1.5; markFarScale = 1;
    }
    if (cameraMode === 'manual') controls.maxDistance = Math.max(controls.maxDistance, camera.position.distanceTo(controls.target) + 1);
    if (refit && cameraMode === 'preset') { stopFlight(); moveCamera(viewFor(activeView), false); }
  }
  function resize() {
    if (app.state === 'failed') return;
    W = stage.clientWidth || window.innerWidth; H = stage.clientHeight || window.innerHeight;
    sunDiameter = sun.offsetHeight;
    sunExtent = sun.offsetTop + sunDiameter;
    renderer.setSize(W, H, false);
    camera.aspect = W / H; lens.fov = camera.fov = mapFov(activeView);
    camera.updateProjectionMatrix();
    layoutSignature = '';
    refreshLayout();
  }
  window.addEventListener('resize', resize); resize();

  const clock = new THREE.Clock();
  const lowViewLanes = cityGround.riverfrontPaths.filter(path =>
    path.name?.endsWith('滨水通街支巷') || path.name?.endsWith('后巷步道'));
  // The inland Wuchang threshold and its turning alley open onto an existing cross street.
  const backLaneEnds=lowViewLanes.filter(p=>p.name==='武昌后巷步道').flatMap(p=>[p.a,p.b]);
  for (const street of cityGround.streets) {
    if (street.scenicWalk || (!street.group && backLaneEnds.some(p=>distanceToPath(p.x,p.z,street)<street.width/2+.16))) lowViewLanes.push(street);
  }
  let sceneTime = 0;
  let frameId = null;
  app.cleanups.push(() => {
    stopFrame();
    controls.enabled = false;
    controls.dispose();
    stopFlight();
  });
  // r128 culls ordinary meshes, but sends every instance of a city-wide batch to the GPU.
  // Keep the authored transforms for native export and share one visible buffer across materials.
  const instanceGroups = new Map(), viewVolume = new THREE.Frustum();
  const clipMatrix = new THREE.Matrix4(), previousClip = new THREE.Matrix4();
  const projectedDetails = [];
  let streetContours;
  function registerProjectedDetail(node, bounds) {
    const { detailSize, detailDepth }=node.userData;
    if (!bounds) {
      node.geometry.computeBoundingSphere();
      bounds=node.geometry.boundingSphere;
    }
    const sphere=bounds.clone().applyMatrix4(node.matrixWorld);
    projectedDetails.push({node,sphere,detailSize,detailDepth});
  }
  for (const node of scene.children) {
    const { detailSize, detailDepth } = node.userData;
    if (detailSize || detailDepth) registerProjectedDetail(node);
    if (!node.isInstancedMesh) continue;
    const key = node.userData.vegetation?.variant || node.userData.cityVariant || node.userData.massingVariant;
    if (!key) continue;
    if (!instanceGroups.has(key)) instanceGroups.set(key, { meshes: [], bounds: new THREE.Box3() });
    const group = instanceGroups.get(key);
    group.meshes.push(node);
    node.geometry.computeBoundingBox();
    group.bounds.union(node.geometry.boundingBox);
  }
  function detailBatch(parts, attribute, label, capacity) {
    const meshes = parts.map(part => {
      const material = attribute==='farGeometry' ? part.userData.farMaterial ?? part.material : part.material;
      const mesh = new THREE.InstancedMesh(part.userData[attribute], material, capacity);
      mesh.name = label + part.name;
      mesh.matrixAutoUpdate = false;
      mesh.matrix.copy(part.matrix);
      scene.add(mesh);
      return mesh;
    });
    const buffer = meshes[0].instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    for (const mesh of meshes) mesh.instanceMatrix = buffer;
    return { meshes, buffer, count: 0 };
  }
  const distantTrees = new Map();
  for (const group of instanceGroups.values()) {
    const first = group.meshes[0], localSphere = group.bounds.getBoundingSphere(new THREE.Sphere());
    group.source = first.instanceMatrix.array.slice();
    group.buffer = first.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    group.spheres = [];
    const transform = new THREE.Matrix4();
    for (let i = 0; i < first.count; i++) {
      first.getMatrixAt(i, transform);
      group.spheres.push(localSphere.clone().applyMatrix4(transform.premultiply(first.matrixWorld)));
    }
    group.batches = [{ meshes: group.meshes, buffer: group.buffer, count: 0 }];
    if (first.userData.midGeometry) {
      group.batches.push(detailBatch(group.meshes, 'midGeometry', 'Mid-distance ', first.count));
      const { species } = first.userData.vegetation;
      if (!distantTrees.has(species)) distantTrees.set(species, []);
      distantTrees.get(species).push(group);
    }
    for (const part of group.meshes) {
      part.userData.authoredMatrices = group.source;
      part.instanceMatrix = group.buffer;
    }
  }
  // At this size, a species shares its distant wash and trunk. The street shadow
  // still uses the far geometry stored on each individual variant's authored mesh.
  for (const groups of distantTrees.values()) {
    const capacity = groups.reduce((total, group) => total + group.spheres.length, 0);
    const batch = detailBatch(groups[0].meshes, 'farGeometry', 'Distant ', capacity);
    for (const group of groups) group.batches.push(batch);
  }
  const landscapeBatches = new Set([...instanceGroups.values()].flatMap(group => group.batches));
  let hasCloseFoliage = false;
  let previousHeight = 0, previousTreePixels = 0;
  function updateLandscapeVisibility(eqFocus) {
    camera.updateMatrixWorld();
    clipMatrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    // Detail below one raster pixel cannot be seen in a temporary smaller drawing buffer.
    const rasterHeight=Math.min(H,renderer.domElement.height);
    const lens = camera.projectionMatrix.elements;
    const pixelsPerUnit = rasterHeight * lens[5];
    // 总览以 1152 × 720 为树木细分参考画幅，宽屏按横向视角折算。走近后恢复实际分辨率。
    const widePixels = Math.min(pixelsPerUnit, 1152*lens[0], 720*lens[5]);
    const treePixels = THREE.MathUtils.lerp(pixelsPerUnit, widePixels, THREE.MathUtils.smoothstep(eqFocus,175,300));
    if (previousClip.equals(clipMatrix) && previousHeight === rasterHeight && previousTreePixels === treePixels) return;
    previousClip.copy(clipMatrix);
    previousHeight = rasterHeight;
    previousTreePixels = treePixels;
    viewVolume.setFromProjectionMatrix(clipMatrix);
    const clip = clipMatrix.elements;
    // Drop leaf and branch subdivisions before switching to the distant silhouette.
    const fullTreeScale = treePixels / 68, midTreeScale = treePixels / 24;
    const viewDepth = p => clip[3]*p.x + clip[7]*p.y + clip[11]*p.z + clip[15];
    for (const { node, sphere, detailSize, detailDepth } of projectedDetails) {
      const depth = viewDepth(sphere.center) - sphere.radius;
      node.visible = depth <= (detailDepth ?? detailSize * pixelsPerUnit / 2);
    }
    for (const batch of landscapeBatches) batch.count = 0;
    hasCloseFoliage = false;
    for (const { batches, spheres, source } of instanceGroups.values()) {
      for (let i = 0; i < spheres.length; i++) {
        const sphere = spheres[i];
        if (!viewVolume.intersectsSphere(sphere)) continue;
        const depth = viewDepth(sphere.center);
        const lod = batches.length === 1 ? 0 : depth <= sphere.radius * fullTreeScale ? 0
          : depth <= sphere.radius * midTreeScale ? 1 : 2;
        if (batches.length>1 && lod<2 && depth-sphere.radius<leafLineRange.y) hasCloseFoliage=true;
        const batch = batches[lod];
        const offset = batch.count++ * 16;
        for (let k = 0; k < 16; k++) batch.buffer.array[offset + k] = source[i * 16 + k];
      }
    }
    for (const { meshes, buffer, count } of landscapeBatches) {
      buffer.updateRange.count = count * 16;
      if (count) buffer.needsUpdate = true;
      for (const part of meshes) { part.count = count; part.visible = count > 0; }
    }
  }

  function shaderCompiler(world, view) {
    const batch = new THREE.Scene(), lights = [];
    world.traverseVisible(object => { if (object.isLight) lights.push(object); });
    batch.traverseVisible = visit => lights.forEach(visit);
    return (object, material, target) => {
      batch.fog = world.fog;
      batch.environment = world.environment;
      // r128 compile() walks every material, including hidden meshes. Limit that walk
      // to one material on an object with the original geometry and instancing state.
      // The separate scene lets compile() prepare the cache without drawing or running render hooks.
      const sample = Object.assign(Object.create(object), { material });
      batch.traverse = visit => visit(sample);
      const previous = renderer.getRenderTarget();
      const face = renderer.getActiveCubeFace(), level = renderer.getActiveMipmapLevel();
      try {
        // r128 derives output encoding from the bound target, even during compile().
        if (target !== previous) renderer.setRenderTarget(target);
        renderer.compile(batch, view);
      } finally {
        if (target !== previous) renderer.setRenderTarget(previous, face, level);
      }
    };
  }
  function warmShaderVariant(material, defines, compile) {
    const original = material.defines;
    material.defines = defines;
    try { compile(); }
    finally {
      material.defines = original;
      // compile() also sets the current program. Force r128 to reselect the live variant.
      material.needsUpdate = true;
    }
  }

  // Print every view onto one sheet of paper. The street wash keeps its broken folds;
  // the aerial pass adds a contour line wherever the depth jumps, quiets saturated paint
  // to a mineral wash, and lets the same paper fibre show through models and terrain.
  function inkPrint() {
    const depthReady=renderer.capabilities.isWebGL2 || renderer.extensions.has('WEBGL_depth_texture');
    function makeTarget(multisample, masked) {
      const Target=multisample ? THREE.WebGLMultisampleRenderTarget : THREE.WebGLRenderTarget;
      const buffer=new Target(1,1,{minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,
        stencilBuffer:masked,encoding:THREE.LinearEncoding});
      if (multisample) buffer.samples=Math.min(4,renderer.capabilities.maxSamples);
      if (depthReady) {
        buffer.depthTexture=new THREE.DepthTexture(1,1);
        buffer.depthTexture.format=masked ? THREE.DepthStencilFormat : THREE.DepthFormat;
        buffer.depthTexture.type=masked ? THREE.UnsignedInt248Type : THREE.UnsignedIntType;
      }
      return buffer;
    }
    // Each raster size keeps its own attachments across motion transitions.
    const stillPrint={}, motionPrint={};
    let activePrint;
    const depthWriters=new Set();
    scene.traverse(({material})=>{
      for (const paint of Array.isArray(material) ? material : [material]) {
        if (paint?.depthWrite) depthWriters.add(paint);
      }
    });
    const drawingSize = new THREE.Vector2();
    const material = new THREE.ShaderMaterial({
      defines:depthReady ? {CONTOUR:1} : {},
      uniforms:{drawing:{value:null},depthMap:{value:null},tensorMap:{value:null},pixel:{value:new THREE.Vector2()},
        leafMask:{value:null},leafLineRange:{value:leafLineRange},uFocusInk:{value:.58},
        strength:{value:1},aerial:{value:1},palette:{value:1},kuwahara:{value:1},lineWidth:{value:1},weatherScale:{value:1},spread:{value:.001},fovRatio:{value:1},clip:{value:new THREE.Vector2(1,9000)},
        mist:{value:new THREE.Vector2(300,1800)},paper:sharedInk.uPaper,ink:sharedInk.uInk,
        uTime:weatherU.uTime,...seasonU,
        uProjectionInverse:{value:camera.projectionMatrixInverse},uCameraWorld:{value:camera.matrixWorld},
        ...cityFocus},
      vertexShader:`varying vec2 where;
        #ifdef CONTOUR
          uniform mat4 uProjectionInverse,uCameraWorld;
          varying vec3 worldRay;
        #endif
        void main(){
          where=uv;
          gl_Position=vec4(position.xy,0.,1.);
          #ifdef CONTOUR
            // A perspective ray at unit view depth interpolates linearly across the sheet.
            vec3 ray=(uProjectionInverse*gl_Position).xyz;
            worldRay=(uCameraWorld*vec4(ray/-ray.z,0.)).xyz;
          #endif
        }`,
      fragmentShader:PIGMENT_KM + `uniform sampler2D drawing,depthMap,tensorMap;uniform vec2 pixel,clip,mist;uniform float strength,aerial,lineWidth,spread,fovRatio;
        uniform vec3 paper,ink;varying vec2 where;
        float lightness(vec3 color){return dot(color,vec3(.26,.59,.15));}
        float paperValue(vec2 uv){
          vec4 sampleColor=texture2D(drawing,uv);
          return lightness(sampleColor.rgb)+lightness(paper)*(1.-sampleColor.a);
        }
        float grain(vec2 p){
          vec2 cell=floor(p),f=fract(p);f=f*f*(3.-2.*f);
          vec4 v=fract(sin(dot(cell,vec2(127.1,311.7))+vec4(0.,127.1,311.7,438.8))*43758.5453);
          return mix(mix(v.x,v.y,f.x),mix(v.z,v.w,f.x),f.y);
        }
        #ifdef LEAF_CONTOUR
          uniform sampler2D leafMask;
          uniform vec2 leafLineRange;
        #endif
        #ifdef CONTOUR
          uniform mat4 uCameraWorld;
          uniform vec3 uFocus;
          uniform vec2 uFocusRange;
          uniform float uFocusStrength, uMassing, uFocusInk;
          varying vec3 worldRay;
          ${NOISE}
          // Reciprocal depth is linear across any flat face, so its second difference only
          // answers at silhouettes and folds, never along a long receding street or river.
          float nearness(vec2 uv){
            float z=texture2D(depthMap,uv).r;
            if(z>=.99999) return 0.;
            return (clip.y-z*(clip.y-clip.x))/(clip.x*clip.y);
          }
          float focusWashAt(vec2 worldXZ){
            // Match ARCHITECTURE_WASH, including the world-space breakup of its transition.
            float radius=length(worldXZ-uFocus.xz);
            float t=clamp((radius-uFocusRange.x)/(uFocusRange.y-uFocusRange.x),0.,1.);
            if(t>0. && t<1.) t+=(vnoise(worldXZ*.047)-.5)*.88*t*(1.-t);
            return smoothstep(0.,1.,t)*uFocusStrength;
          }
          uniform float kuwahara;
          // Structure-Tensor Anisotropic Kuwahara：沿主特征切向拉伸椭圆扇区，方差加权平滑收笔。
          vec3 abstractAt(vec2 uv){
            vec4 tf=texture2D(tensorMap,uv);
            vec2 t=tf.xy*2.-1.;
            float tl=length(t);
            t=tl>.05 ? t/tl : vec2(1.,0.);
            vec2 n=vec2(-t.y,t.x);
            float aniso=tf.z;
            float major=(1.+1.15*aniso)*1.50;
            float minor=1.50/(1.+.85*aniso);
            vec3 acc=vec3(0.);
            float wSum=0.;
            for(int q=0;q<4;q++){
              vec2 dir=vec2(q==0||q==3 ? -1. : 1., q<2 ? -1. : 1.);
              vec3 sum=vec3(0.); float sum2=0.;
              for(int j=0;j<3;j++) for(int i=0;i<3;i++){
                vec2 off=(t*(dir.x*float(i)*major)+n*(dir.y*float(j)*minor))*pixel;
                vec4 s=texture2D(drawing,uv+off);
                vec3 c=s.rgb/max(s.a,.01);
                sum+=c; float v=dot(c,vec3(.26,.59,.15)); sum2+=v*v;
              }
              vec3 mean=sum/9.;
              float m=dot(mean,vec3(.26,.59,.15));
              float var=max(0.,sum2/9.-m*m);
              float w=1./(1.+1800.*var*var);
              acc+=mean*w;
              wSum+=w;
            }
            return acc/max(wSum,1e-4);
          }
        #endif
        // Pigment and dry-brush grain belong to the painted surface, not to the glass in front
        // of it: anchor the noise to the reconstructed world point so it travels with the
        // scene. Two octaves cross-fade by distance, so every grain keeps about the same size
        // on screen instead of shrinking to a shimmer on the far shore.
        vec3 surfaceAt; float surfaceDepth=0.;
        uniform float palette, uSpring, uAutumn, uRain, uFlakes, uTime, weatherScale;
        const float OCHRE0=.785,OCHRE1=1.658,INDIGO0=3.75,INDIGO1=4.363,TAU=6.2832;
        vec3 qianjiang(vec3 c){
          vec3 lin=pow(max(c,0.),vec3(2.2));
          vec3 lms=pow(mat3(.4122214708,.2119034982,.0883024619,.5363325363,.6806995451,.2817188376,
            .0514459929,.1073969566,.6299787005)*lin,vec3(1./3.));
          vec3 lab=mat3(.2104542553,1.9779984951,.0259040371,.7936177850,-2.4285922050,.7827717662,
            -.0040720468,.4505937099,-.8086757660)*lms;
          float C=length(lab.yz);
          if(C<1e-4) return c;
          float h=mod(atan(lab.z,lab.y)+TAU,TAU), t=h;
          if(uSpring<=.001 && uAutumn<=.001 && uRain<=.001 && uFlakes<=.001){
            // 草木与江水的绿归花青，只有偏黄的绿归赭石。
            if(h>OCHRE1 && h<INDIGO0) t=h<2.0 ? OCHRE1 : INDIGO0;
            else if(h>INDIGO1 || h<OCHRE0){
              float toIndigo=h>INDIGO1 ? h-INDIGO1 : h+TAU-INDIGO1;
              float toOchre=h<OCHRE0 ? OCHRE0-h : OCHRE0+TAU-h;
              t=toIndigo<toOchre ? INDIGO1 : OCHRE0;
            }
            // 赭石和花青交界先退入淡墨，避免一条生硬的色阶横截水面、林坡。
            C=min(C,t<2.5 ? .06 : .021)*smoothstep(.0,.36,abs(h-2.));
          } else {
            float warm0 = mix(OCHRE0, .18, clamp(uSpring, 0., 1.));
            warm0 = mix(warm0, .48, clamp(uAutumn, 0., 1.));
            float splitG = mix(2.0, 2.35, clamp(uAutumn, 0., 1.));
            if(h>OCHRE1 && h<INDIGO0) t=h<splitG ? OCHRE1 : INDIGO0;
            else if(h>INDIGO1 || h<warm0){
              float toIndigo=h>INDIGO1 ? h-INDIGO1 : h+TAU-INDIGO1;
              float toWarm=h<warm0 ? warm0-h : warm0+TAU-h;
              t=toIndigo<toWarm ? INDIGO1 : warm0;
            }
            float capW = .06 + .006*uSpring + .015*uAutumn;
            float capC = .021 + .005*uSpring;
            float fade = mix(1., .62, clamp(uRain, 0., 1.)) * mix(1., .36, clamp(uFlakes, 0., 1.));
            C=min(C,(t<2.5 ? capW : capC)*fade)*smoothstep(.0,.48,abs(h-splitG));
          }
          lab.yz=C*vec2(cos(t),sin(t));
          lms=mat3(1.,1.,1.,.3963377774,-.1055613458,-.0894841775,.2158037573,-.0638541728,-1.2914855480)*lab;
          lin=mat3(4.0767416621,-1.2684380046,-.0041960863,-3.3077115913,2.6097574011,-.7034186147,
            .2309699292,-.3413193965,1.7076147010)*(lms*lms*lms);
          return pow(clamp(lin,0.,1.),vec3(1./2.2));
        }
        float paperGrain(float period,vec2 seed){
          #ifdef CONTOUR
            if(surfaceDepth>0.){
              float s=log2(max(surfaceDepth*spread*period,1e-4));
              float lo=floor(s);
              vec3 a=surfaceAt/exp2(lo), b=a*.5;
              return mix(grain(a.xz+a.y*vec2(.73,-.61)+seed),grain(b.xz+b.y*vec2(.73,-.61)+seed+17.),s-lo);
            }
          #endif
          return grain(gl_FragCoord.xy/period+seed);
        }
        void main(){
          vec4 original=texture2D(drawing,where);
          if(original.a<.012){gl_FragColor=vec4(0.);return;}
          #ifdef CONTOUR
            float surfaceNear=nearness(where);
            if(surfaceNear>0.){
              surfaceDepth=1./surfaceNear;
              surfaceAt=uCameraWorld[3].xyz+worldRay*surfaceDepth;
            }
          #endif
          vec3 color=clamp(original.rgb/max(original.a,.01),0.,1.);
          #ifdef CONTOUR
            if(kuwahara>0. && surfaceDepth>0.){
              float farBlur=uFocusStrength<=.01 ? smoothstep(380.,900.,surfaceDepth*fovRatio)*.36 : 0.;
              float abstraction=max(uFocusStrength>0. ? focusWashAt(surfaceAt.xz) : 0., farBlur)*kuwahara;
              if(abstraction>.02) color=mix(color,abstractAt(where),abstraction);
            }
          #endif
          float l=lightness(color);
          vec2 x=vec2(pixel.x,0.), y=vec2(0.,pixel.y);
          float chroma=max(color.r,max(color.g,color.b))-min(color.r,min(color.g,color.b));
          // 地图视角的街巷墨量为零，跳过对颜色没有贡献的四次采样与纤维噪声。
          if(strength>0.){
            float grain1=paperGrain(5.3,vec2(0.)),grain2=paperGrain(25.,vec2(3.1,5.7));
            float reach=1.05+1.3*grain2;
            float edge=max(max(paperValue(where+x*reach),paperValue(where-x*reach)),
              max(paperValue(where+y*reach),paperValue(where-y*reach)))-l;
            float nib=smoothstep(.055,.26,edge)*(.22+.26*grain1);
            float lift=smoothstep(.26,.82,l);
            float tone=clamp(l*.95 + .15*lift-.12*(1.-lift),0.,1.);
            vec3 shade=kmMix(paper,ink,1.-tone);
            vec3 pigment=shade+(color-vec3(l))*(.74+.32*smoothstep(.08,.32,chroma));
            pigment+=vec3(.022,.025,.023)*(grain1-.5)*smoothstep(.06,.29,l)*(1.-smoothstep(.77,.96,l));
            pigment=kmMix(pigment,ink,nib*.55*(1.-smoothstep(.70,.92,l)));
            float amount=strength*(.86-.68*smoothstep(.59,.94,l));
            color=mix(color,pigment,amount);
            // Let paper show through broad midtones while keeping folds soft and broken.
            float wash=smoothstep(.08,.39,l)*(1.-smoothstep(.72,.94,l));
            color=mix(color,paper,wash*strength*(.10+.04*grain2));
            color=kmMix(color,ink,nib*strength*.42*(1.-smoothstep(.65,.94,l)));
          }

          if(aerial>.001){
            // Mineral wash + Two-stage Lavis edge darkening & granulation over world-anchored paper.
            l=lightness(color);
            float vivid=smoothstep(.10,.42,chroma);
            vec3 settled=vec3(l)+(color-vec3(l))*mix(.80,.52,vivid);
            settled=mix(settled,settled*paper/max(lightness(paper),.01),.20);
            settled=mix(settled,paper,.07*smoothstep(.45,.9,l));
            float fibre=paperGrain(2.,vec2(9.2,1.4))*.6+paperGrain(9.,vec2(4.4,8.8))*.4;
            float laidWeave=surfaceDepth>0.
              ? (paperGrain(1.9,vec2(0.,4.7))-.5)*.68
              : sin(gl_FragCoord.y*.92)*.32+(grain(gl_FragCoord.xy*vec2(.06,.34))-.5)*.36;
            float rimL=(paperValue(where+x*1.8)+paperValue(where-x*1.8)+paperValue(where+y*1.8)+paperValue(where-y*1.8))*.25;
            float washEdge=smoothstep(.014,.090,rimL-l)*(1.-smoothstep(.76,.96,l));
            float granulate=smoothstep(.35,.78,paperGrain(7.5,vec2(1.7,8.3)))*(1.-smoothstep(.58,.92,l));
            settled*=1.+.045*(fibre-.5)-.014*laidWeave-.042*granulate;
            settled=kmMix(settled,settled*.76,washEdge*.44);
            color=mix(color,settled,aerial);
          }
          if(palette>.001){
            // 浅绛：所有设色只落在赭石与花青两段色相上，并压低彩度；朱砂留给页面上的日与印。
            color=mix(color,qianjiang(color),palette);
          }
          #ifdef CONTOUR
            // 自由拉近到门前，墙和瓦已由材质分出明暗。减少二次积墨，最深的匾额与线脚照常收笔。
            // 漫游有独立的街巷设色，此时 uFocusStrength 为零。
            float density=1.-.74*uFocusStrength*(1.-smoothstep(23.,50.,surfaceDepth*fovRatio))
                         *smoothstep(.07,.28,lightness(color));
            if(surfaceDepth>0.){
              float deepMask=(1.-smoothstep(.24,.64,lightness(color)))*(1.-smoothstep(480.,950.,surfaceDepth*fovRatio));
              color=mix(color,pow(max(color,0.),vec3(1.94)),deepMask*.54*density);
            }
            if(uMassing>0. && surfaceDepth>0. && uFocusStrength>0.){
              // 三值稿：画心压深一层墨，画心之外退向纸色，让最深的墨只留在主景上。
              float away=focusWashAt(surfaceAt.xz);
              float deposit=(1.-away)*uFocusStrength*density;
              float shadeMask=deposit*(1.-smoothstep(.24,.64,lightness(color)));
              color=mix(color,pow(max(color,0.),vec3(1.88)),deposit*uMassing*uFocusInk);
              color=mix(color,pow(max(color,0.),vec3(1.94)),shadeMask*.52);
              color=mix(color,paper,away*uMassing*.24);
            }
          #endif
          #ifdef CONTOUR
            float here=nearness(where);
            float contourLimit=min(mist.y*.86,720./max(fovRatio,.35));
            if(here>1./contourLimit){
              float depth=1./here;
              float focusWash=0.;
              if(uFocusStrength>0.) focusWash=focusWashAt(uCameraWorld[3].xz+worldRay.xz*depth);
              // Past a few hundred units a house is only a few pixels wide; outlining it there
              // turns the far shore to grit, so the contour gives way to the wash.
              float fade=(1.-smoothstep(mist.x,mist.y*.86,depth))*(1.-smoothstep(300.,720.,depth*fovRatio));
              if(uFocusStrength<=.01) fade*=1.-.72*smoothstep(170.,360.,depth*fovRatio);
              float rhythm=paperGrain(28.,vec2(7.));
              float w=lineWidth*(.72+.86*rhythm)*mix(1.,.78,focusWash);
              // ETF 切向引导的 FDoG 轮廓：沿局部结构切向做 3-tap 连笔平滑，沿法向提取深度跃变，消掉锯齿碎点。
              vec4 tf=texture2D(tensorMap,where);
              vec2 t=tf.xy*2.-1.;
              float tl=length(t);
              t=tl>.05 ? t/tl : vec2(1.,0.);
              vec2 nDir=vec2(-t.y,t.x);
              float wobble=(paperGrain(24.,vec2(4.1,9.7))-.5)*.85;
              vec2 stepN=nDir*pixel*w+t*wobble*pixel*.35;
              vec2 stepT=t*pixel*(w*1.12);
              float c1=nearness(where+stepT), c2=nearness(where-stepT);
              float cMid=(here*2.+c1+c2)*.5;
              float nP=(nearness(where+stepN)+nearness(where+stepN+stepT)+nearness(where+stepN-stepT))/3.;
              float nM=(nearness(where-stepN)+nearness(where-stepN+stepT)+nearness(where-stepN-stepT))/3.;
              float jump=(cMid-nP-nM)/here;
              vec2 stepNW=stepN*1.45;
              float jumpWide=(here*2.-nearness(where+stepNW)-nearness(where-stepNW))/here;
              float press=smoothstep(.016,.095,max(jump,jumpWide*.82));
              // Lost-and-Found Edges：近景街巷与高光墙面收轻内折细线，外廓飞檐维持焦墨提按
              float innerFloor=mix(.0045,.011,strength);
              float contour=max(smoothstep(innerFloor,.024,jump),smoothstep(.026,.085,jumpWide)*.78*rhythm);
              if(contour>0.){
                #ifdef LEAF_CONTOUR
                  if(depth<leafLineRange.y && texture2D(leafMask,where).r>.5){
                    // Nearby strokes share a wash. Leave a little more ink at larger silhouette breaks.
                    float leafLine=.09+.17*smoothstep(.16,.42,jump);
                    contour*=mix(leafLine,1.,smoothstep(leafLineRange.x,leafLineRange.y,depth));
                  }
                #endif
                float dry=smoothstep(.16,.54,paperGrain(19.,vec2(2.3,6.1)));
                float bristle=mix(.36+.64*dry,.78+.22*dry,press);
                float lightBreak=mix(.38,1.,smoothstep(.18,.68,paperGrain(40.,vec2(5.2,1.8))));
                float lostEdge=mix(1.,mix(.35,1.,press),strength);
                contour*=fade*bristle*lostEdge*mix(1.,.13,focusWash)*mix(lightBreak,1.,smoothstep(.42,.85,press));
                float shade=1.-smoothstep(.32,.84,l);
                float load=mix(.68,.95,clamp(press*.65+shade*.45,0.,1.));
                color=kmMix(color,ink*mix(.90,.74,press),contour*load);
              }
            }
          #endif
          if(uRain>.001){
            vec2 rp=gl_FragCoord.xy*weatherScale+vec2(uTime*38.,uTime*185.);
            vec2 slant=vec2(rp.x+rp.y*.24,rp.y);
            vec2 cell=floor(slant/vec2(7.5,64.)), rf=fract(slant/vec2(7.5,64.));
            float rh=grain(cell*1.37+vec2(5.1,8.3));
            float streak=step(.86,rh)*(1.-smoothstep(0.,.20,abs(rf.x-.5)))*smoothstep(.04,.28,rf.y)*(1.-smoothstep(.68,.96,rf.y));
            color=mix(color,mix(ink,paper,.58),streak*uRain*.18*(1.-.45*smoothstep(.82,.96,lightness(color))));
          }
          if(uFlakes>.001){
            float darkBg=1.-smoothstep(.52,.84,lightness(color));
            if(darkBg>.01){
              vec2 sp=gl_FragCoord.xy*weatherScale+vec2(sin(uTime*.7)*18.,uTime*28.);
              vec2 sc=floor(sp/26.), sf=fract(sp/26.)-.5;
              float sh=grain(sc*2.13+vec2(11.7,3.9));
              vec2 jitter=(vec2(sh,fract(sh*17.3))-.5)*.52;
              float dotMask=step(.80,sh)*(1.-smoothstep(.04,.13,length(sf-jitter)));
              color=mix(color,paper*.985,dotMask*darkBg*uFlakes*.68);
            }
          }
          gl_FragColor=vec4(color*original.a,original.a);
        }`,
      depthTest:false,depthWrite:false,blending:THREE.NoBlending
    });
    const sheet=new THREE.PlaneGeometry(2,2), page=new THREE.Scene(), lens=new THREE.Camera();
    const print=new THREE.Mesh(sheet,material);print.frustumCulled=false;page.add(print);
    const tensorMaterial=new THREE.ShaderMaterial({
      defines:depthReady ? {CONTOUR:1} : {},
      uniforms:{drawing:{value:null},depthMap:{value:null},pixel:{value:new THREE.Vector2()},clip:{value:new THREE.Vector2(1,9000)}},
      vertexShader:'varying vec2 where;void main(){where=uv;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader:`uniform sampler2D drawing;uniform vec2 pixel;varying vec2 where;
        #ifdef CONTOUR
          uniform sampler2D depthMap;uniform vec2 clip;
          float nearness(vec2 uv){
            float z=texture2D(depthMap,uv).r;
            if(z>=.99999) return 0.;
            return (clip.y-z*(clip.y-clip.x))/(clip.x*clip.y);
          }
        #endif
        float lumAt(vec2 uv){
          vec4 s=texture2D(drawing,uv);
          vec3 c=mix(vec3(.949,.937,.902),s.rgb/max(s.a,.01),s.a);
          return dot(c,vec3(.26,.59,.15));
        }
        vec2 gradSignal(vec2 uv){
          float v=lumAt(uv);
          #ifdef CONTOUR
            return vec2(v,nearness(uv)*6.5);
          #else
            return vec2(v,0.);
          #endif
        }
        void main(){
          vec3 J=vec3(0.);
          for(int k=0;k<5;k++){
            vec2 o=k==0?vec2(0.):k==1?vec2(-1.,0.):k==2?vec2(1.,0.):k==3?vec2(0.,-1.):vec2(0.,1.);
            float w=k==0?.4:.15;
            vec2 c=where+o*pixel*1.8;
            vec2 gx=(gradSignal(c+vec2(pixel.x,0.))-gradSignal(c-vec2(pixel.x,0.)))*.5;
            vec2 gy=(gradSignal(c+vec2(0.,pixel.y))-gradSignal(c-vec2(0.,pixel.y)))*.5;
            J.x+=w*(gx.x*gx.x+.8*gx.y*gx.y);
            J.y+=w*(gx.x*gy.x+.8*gx.y*gy.y);
            J.z+=w*(gy.x*gy.x+.8*gy.y*gy.y);
          }
          float trace=J.x+J.z;
          float disc=sqrt(max(0.,(J.x-J.z)*(J.x-J.z)+4.*J.y*J.y));
          float l1=.5*(trace+disc), l2=.5*(trace-disc);
          vec2 gVec=vec2(J.y,l1-J.x);
          if(dot(gVec,gVec)<1e-8) gVec=vec2(l1-J.z,J.y);
          vec2 gDir=dot(gVec,gVec)>1e-8 ? normalize(gVec) : vec2(0.,1.);
          vec2 t=vec2(-gDir.y,gDir.x);
          float aniso=(l1-l2)/(l1+l2+1e-4);
          gl_FragColor=vec4(t*.5+.5,aniso,clamp(sqrt(l1)*1.4,0.,1.));
        }`,
      depthTest:false,depthWrite:false,blending:THREE.NoBlending
    });
    const tensorPage=new THREE.Scene(), tensorPrint=new THREE.Mesh(sheet,tensorMaterial);
    tensorPrint.frustumCulled=false;tensorPage.add(tensorPrint);
    function makeTensorTarget(width,height) {
      return new THREE.WebGLRenderTarget(width,height,{format:THREE.RGBAFormat,type:THREE.UnsignedByteType,
        minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false,stencilBuffer:false});
    }
    const maskMaterial=new THREE.ShaderMaterial({
      vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader:'void main(){gl_FragColor=vec4(1.);}',
      depthTest:false,depthWrite:false,blending:THREE.NoBlending,
      stencilWrite:true,stencilFunc:THREE.EqualStencilFunc,stencilRef:1
    });
    const maskPage=new THREE.Scene(), exposeStencil=new THREE.Mesh(sheet,maskMaterial);
    exposeStencil.frustumCulled=false;
    maskPage.add(exposeStencil);
    function makeMaskTarget(width,height,depthTexture) {
      const format=renderer.capabilities.isWebGL2 ? THREE.RedFormat : THREE.RGBAFormat;
      return new THREE.WebGLRenderTarget(width,height,{format,depthTexture,
        stencilBuffer:true,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});
    }
    function* warmShaders() {
      if (depthReady) {
        const compilePage = shaderCompiler(page, lens);
        yield () => {
          // The current page variant has already drawn. Warm the other contour mode too.
          const alternate = { ...material.defines };
          if (alternate.LEAF_CONTOUR) delete alternate.LEAF_CONTOUR;
          else alternate.LEAF_CONTOUR = 1;
          warmShaderVariant(material, alternate, () => compilePage(print, material, null));
        };
        const compileMask = shaderCompiler(maskPage, lens);
        yield () => {
          // A 1px target supplies the mask encoding before close foliage allocates one.
          const {maskTarget}=activePrint;
          const temporary = maskTarget ? null : makeMaskTarget(1,1);
          try { compileMask(exposeStencil, maskMaterial, maskTarget ?? temporary); }
          finally { temporary?.dispose(); }
        };
      }

      const compileWorld = shaderCompiler(scene, camera);
      const candidates = new Map(), shadowReceivers = new Set();
      scene.traverse(object => {
        if (receivesLaneShadow(object)) shadowReceivers.add(object.material);
        for (const paint of Array.isArray(object.material) ? object.material : [object.material]) {
          if (!paint?.visible) continue;
          // For one material in this pass, these are the object-dependent r128 key fields.
          const instance = object.isInstancedMesh === true;
          const instanceColor = instance && object.instanceColor !== null;
          const bones = object.isSkinnedMesh ? object.skeleton.bones.length : 0;
          const color = object.geometry?.attributes.color;
          const vertexAlphas = paint.vertexColors === true && color && color.itemSize === 4;
          const key = `${paint.id}/${instance}/${instanceColor}/${bones}/${vertexAlphas}`;
          if (!candidates.has(key)) candidates.set(key, [object, paint]);
        }
      });
      // r128 uses the target's encoding for program selection, so both linear print buffers share the cache.
      for (const [object, paint] of candidates.values()) {
        yield () => compileWorld(object, paint, activePrint.target);
      }

      // The lazy bakes use unlit, fog-free scenes and the same linear encoding as the print
      // target. Their real materials keep the programs alive until the geometry is baked.
      const bakeScene = new THREE.Scene();
      const sample = bridge.children.find(node => node.isMesh && !node.isInstancedMesh) ?? bridge.getObjectByProperty('isMesh', true);
      if (!waterU.uTrussInk.value) {
        const compileReflection = shaderCompiler(bakeScene, camera);
        yield () => compileReflection(sample, bridgeSilhouetteMaterial(), activePrint.target);
        const copies = bridge.getObjectByProperty('isInstancedMesh', true);
        if (copies) yield () => compileReflection(copies, bridgeSilhouetteMaterial(), activePrint.target);
      }
      if (streetContours) return;
      const shadows = laneShadowShaders();
      const compileShadow = shaderCompiler(bakeScene, shadows.lens);
      const instances = new THREE.InstancedMesh(sample.geometry, shadows.depth, 0);
      for (const [object, paint] of [[sample, shadows.depth], [instances, shadows.depth], [instances, shadows.foliageDepth]]) {
        yield () => { if (!streetContours) compileShadow(object, paint, activePrint.target); };
      }
      yield () => { if (!streetContours) compileWorld(sample, shadows.inkLine, activePrint.target); };
      for (const [object, paint] of candidates.values()) {
        if (streetContours) return;
        if (!shadowReceivers.has(paint)) continue;
        yield () => {
          if (streetContours) return;
          Object.assign(paint.uniforms, shadows.uniforms);
          warmShaderVariant(paint, { ...paint.defines, LANE_SHADOW:1 }, () => compileWorld(object, paint, activePrint.target));
        };
      }
    }
    function disposeMask(pass) {
      const {maskTarget}=pass;
      if (!maskTarget) return;
      // The print target owns the shared attachment.
      maskTarget.depthTexture=null;
      maskTarget.dispose();
      pass.maskTarget=undefined;
    }
    function disposeTensor(pass) {
      if (!pass.tensorTarget) return;
      pass.tensorTarget.dispose();
      pass.tensorTarget=undefined;
    }
    function disposeTarget(pass) {
      const {target}=pass;
      if (!target) return;
      disposeMask(pass);
      disposeTensor(pass);
      // r128 已登记的目标会级联 dispose，先摘下深度附件，确保只释放一次。
      const depth = target.depthTexture;
      target.depthTexture = null;
      depth?.dispose();
      target.dispose();
      pass.target=undefined;
    }
    // renderer.dispose 会清空纹理句柄，先归还印版及其附件。
    app.cleanups.unshift(() => {
      disposeTarget(stillPrint); disposeTarget(motionPrint);
      sheet.dispose(); material.dispose(); maskMaterial.dispose(); tensorMaterial.dispose();
    });
    function render(street,aerial,motionQuality) {
      const effectiveMotion = captureMode ? false : motionQuality;
      const pass=effectiveMotion ? motionPrint : stillPrint;
      const multisample=!effectiveMotion && renderer.capabilities.isWebGL2 && (captureMode || reduce || !slowRaster);
      const masked=depthReady && hasCloseFoliage;
      if (Boolean(activePrint?.target?.stencilBuffer)!==masked) {
        // Enable the mask only when it can preserve nearby brush contours.
        if (masked) material.defines.LEAF_CONTOUR=1;
        else delete material.defines.LEAF_CONTOUR;
        material.needsUpdate=true;
        // Replace the tag on every successful depth write. Only the foliage paint writes 1.
        for (const paint of depthWriters) {
          paint.stencilWrite=masked;
          paint.stencilZPass=THREE.ReplaceStencilOp;
        }
      }
      if (!pass.target || Boolean(pass.target.isWebGLMultisampleRenderTarget)!==multisample || pass.target.stencilBuffer!==masked) {
        disposeTarget(pass);
        pass.target=makeTarget(multisample,masked);
      }
      activePrint=pass;
      const {target}=pass;
      renderer.getDrawingBufferSize(drawingSize);
      // Keep the multisampled print within a GPU memory budget a phone can still afford.
      const ratio=captureMode ? 1 : Math.min(1,Math.sqrt(4200000/(drawingSize.x*drawingSize.y)));
      const width=Math.max(1,Math.round(drawingSize.x*ratio)), height=Math.max(1,Math.round(drawingSize.y*ratio));
      if (width!==target.width || height!==target.height) disposeMask(pass);
      target.setSize(width,height);
      const tensorW=Math.max(1,width>>1), tensorH=Math.max(1,height>>1);
      if (!pass.tensorTarget) pass.tensorTarget=makeTensorTarget(tensorW,tensorH);
      else if (pass.tensorTarget.width!==tensorW || pass.tensorTarget.height!==tensorH) pass.tensorTarget.setSize(tensorW,tensorH);
      if (masked && !pass.maskTarget) pass.maskTarget=makeMaskTarget(width,height,target.depthTexture);
      const {maskTarget,tensorTarget}=pass;
      const u=material.uniforms;
      u.drawing.value=target.texture;
      u.depthMap.value=target.depthTexture;
      u.tensorMap.value=tensorTarget.texture;
      u.leafMask.value=maskTarget?.texture ?? null;
      u.pixel.value.set(1/target.width,1/target.height);
      // World size of one print pixel per unit of view depth, for the surface-anchored grain.
      u.spread.value=2*Math.tan(THREE.MathUtils.degToRad(camera.fov)/2)/target.height;
      u.fovRatio.value=camU.uFovRatio.value;
      // 桌面横幅的两江主景加深一层淡墨，保留竖屏、街巷和离线取景的原墨量。
      const wideCore = activeView === 'core' && !layout.compact && W >= H && walkSelect.hidden && !captureMode;
      const wideTower = activeView === 'tower' && !layout.compact && W >= H && walkSelect.hidden && !captureMode;
      u.uFocusInk.value = wideCore ? .82 : wideTower ? .73 : .58;
      u.strength.value=street;
      u.aerial.value=aerial;
      u.kuwahara.value=effectiveMotion ? .55 : 1;
      // About 1.35 CSS pixels of line regardless of device pixel ratio or render scale.
      u.lineWidth.value=Math.max(1,1.35*target.width/Math.max(1,W));
      u.weatherScale.value=captureMode ? 720/Math.max(1,drawingSize.y) : 1;
      u.clip.value.set(camera.near,camera.far);
      u.mist.value.set(fogU.uNear.value,fogU.uFar.value);
      renderer.setRenderTarget(target);
      // The print uniforms reference the live camera matrices. Rendering the depth pass
      // updates matrixWorld before the print uses it to reconstruct the same view.
      try {
        renderer.render(scene,camera);
        if (maskTarget) {
          const autoClear=renderer.autoClear;
          renderer.setRenderTarget(maskTarget);
          renderer.clear(true,false,false);
          renderer.autoClear=false;
          try { renderer.render(maskPage,lens); }
          finally { renderer.autoClear=autoClear; }
        }
        const tu=tensorMaterial.uniforms;
        tu.drawing.value=target.texture;
        tu.depthMap.value=target.depthTexture;
        tu.pixel.value.set(1/target.width,1/target.height);
        tu.clip.value.set(camera.near,camera.far);
        renderer.setRenderTarget(tensorTarget);
        renderer.render(tensorPage,lens);
      } finally { renderer.setRenderTarget(null); }
      renderer.render(page,lens);
    }
    return { render, warmShaders, get multisample() { return (activePrint?.target?.samples ?? 0) > 0; }, get drawingSize() { return { width: activePrint?.target?.width ?? 0, height: activePrint?.target?.height ?? 0 }; } };
  }
  let inkPrinter;
  let renderScale=1, slowFrames=0, fastFrames=0;
  let stillSamples=0, slowRaster=false;
  let lastPaintAt=-Infinity, lastMoveAt=-Infinity, nextPaintAt=-Infinity;
  let samplePaint=false, lastPaintMoving=false, lastPaintMotion=false, openingPaintUntil=-Infinity;
  const MOTION_PIXEL_BUDGET = 2500000;
  // Small damping steps still repaint, with motion quality held only for visible movement.
  const VISIBLE_MOTION_PX = .4; // CSS pixels per frame, independent of device pixel ratio.
  const previousCameraPosition = camera.position.clone();
  const previousCameraOrientation = camera.quaternion.clone();
  const IDLE_AFTER = 1000, AMBIENT_INTERVAL = 1000 / 30;
  let lastActivityAt = -Infinity, nextAmbientPaintAt = -Infinity;
  const fullPixelRatio=()=>captureMode ? (window.devicePixelRatio||1) : Math.min(window.devicePixelRatio||1,2);
  function paintScale(now,motionQuality,pixelRatio) {
    if (captureMode) return 1;
    if (reduce) {
      samplePaint=false;
      slowFrames=fastFrames=stillSamples=0;
      return 1;
    }
    if (samplePaint) {
      const elapsed=now-lastPaintAt;
      // 只计前一次确实绘出的原尺寸静景。连续两慢帧降级，连续三快帧恢复。
      const fullStill = !document.hidden && !lastPaintMoving && !lastPaintMotion && renderer.getPixelRatio() === pixelRatio;
      const changingMode = slowRaster ? elapsed < 80 : elapsed > 160;
      stillSamples = fullStill && changingMode ? stillSamples + 1 : 0;
      if (stillSamples === (slowRaster ? 3 : 2)) {
        slowRaster = !slowRaster;
        stillSamples = 0;
      }
      if (lastPaintMoving) {
        slowFrames=elapsed>80 ? slowFrames+1 : 0;
        fastFrames=elapsed<34 ? fastFrames+1 : 0;
        if (slowFrames>=2) {
          renderScale=Math.max(.35,renderScale*(elapsed>210?.59:.78));
          slowFrames=0;
        } else if (fastFrames>=30) {
          renderScale=Math.min(1,renderScale+.12);
          fastFrames=0;
        }
      }
      // Let the browser composite and handle input between unusually expensive rasters.
      nextPaintAt=Math.max(nextPaintAt,elapsed>80 ? now+Math.min(150,elapsed*.29) : now);
      samplePaint=false;
    }
    if (!motionQuality) return 1;
    // M5 实测拖动约 40fps，关 MSAA 后约 54fps，单独降到 0.7 倍约 50fps，叠加约 64fps。
    // 约 250 万像素对应 1440×900 @2x 的 0.69 倍，预算内由原有自适应比例决定。
    return Math.min(renderScale,Math.sqrt(MOTION_PIXEL_BUDGET/(W*H*pixelRatio**2)));
  }

  const hasIdleCallback = typeof window.requestIdleCallback === 'function';
  let shaderWarmupId = null, pendingShaders, shaderWarmupState = 'pending';
  function canWarmShaders() {
    return app.state === 'ready' && !document.hidden && !flight && !gestureActive && !inputPending && !sceneDirty &&
      performance.now() - lastActivityAt >= 120;
  }
  function cancelShaderWarmup() {
    if (shaderWarmupId === null) return;
    if (hasIdleCallback) window.cancelIdleCallback(shaderWarmupId);
    else clearTimeout(shaderWarmupId);
    shaderWarmupId = null;
  }
  function warmShaderBatch(deadline) {
    shaderWarmupId = null;
    if (!canWarmShaders()) return;
    const end = performance.now() + 5;
    try {
      // A single r128 link can overrun the deadline. Check again before taking another job.
      for (let count = 0; count < 2 && performance.now() < end && (deadline?.timeRemaining() ?? Infinity) >= 3; count++) {
        pendingShaders ||= inkPrinter.warmShaders();
        const job = pendingShaders.next();
        if (job.done) {
          pendingShaders = undefined;
          shaderWarmupState = 'complete';
          return;
        }
        job.value();
      }
    } catch (error) {
      pendingShaders = undefined;
      shaderWarmupState = 'failed';
      console.warn('Shader warmup stopped:', error);
    } finally {
      if (performance.now() >= end) samplePaint = false; // Keep compiler stalls out of the raster timing sample.
    }
  }
  function scheduleShaderWarmup() {
    if (shaderWarmupState !== 'pending' || shaderWarmupId !== null || !inkPrinter || !canWarmShaders()) return;
    shaderWarmupId = hasIdleCallback ? window.requestIdleCallback(warmShaderBatch) : setTimeout(warmShaderBatch, 16);
  }

  let laneShadowIdleId = null, laneShadowSteps, laneShadowPreparation, bakedLaneShadows;
  let laneShadowPrebakeFailed = false;
  function canPrebakeLaneShadows() {
    return shaderWarmupState === 'complete' && !streetContours && !bakedLaneShadows && !laneShadowPrebakeFailed && canWarmShaders();
  }
  function cancelLaneShadowPrebake() {
    if (laneShadowIdleId === null) return;
    if (hasIdleCallback) window.cancelIdleCallback(laneShadowIdleId);
    else clearTimeout(laneShadowIdleId);
    laneShadowIdleId = null;
  }
  function advanceLaneShadowBake(end) {
    // Keep the single offscreen draw for a fresh idle slot after CPU preparation.
    if (laneShadowPreparation) {
      const prepared = laneShadowPreparation;
      laneShadowPreparation = undefined;
      bakedLaneShadows = bakeLaneShadows(prepared);
      return;
    }
    laneShadowSteps ||= prepareLaneShadowBake();
    while (performance.now() < end) {
      const step = laneShadowSteps.next();
      if (!step.done) continue;
      laneShadowSteps = undefined;
      laneShadowPreparation = step.value;
      return;
    }
  }
  function prebakeLaneShadowBatch(deadline) {
    laneShadowIdleId = null;
    if (!canPrebakeLaneShadows()) return;
    const budget = Math.min(10, deadline?.timeRemaining() ?? 10);
    if (budget < 1) return;
    try { advanceLaneShadowBake(performance.now() + budget); }
    catch (error) {
      laneShadowSteps = undefined;
      laneShadowPrebakeFailed = true;
      console.warn('Lane shadow prebake stopped:', error);
    } finally { samplePaint = false; }
  }
  function scheduleLaneShadowPrebake() {
    if (laneShadowIdleId !== null || !canPrebakeLaneShadows()) return;
    laneShadowIdleId = hasIdleCallback ? window.requestIdleCallback(prebakeLaneShadowBatch) : setTimeout(prebakeLaneShadowBatch, 16);
  }
  let laneShadowTimer = 0;
  function cancelNearLaneShadowTimer() {
    if (laneShadowTimer) { clearTimeout(laneShadowTimer); laneShadowTimer = 0; }
  }
  function nearLaneCamera() {
    const groundY = plantingSurface(camera.position.x, camera.position.z) ?? 0;
    return !streetContours && camera.position.y - groundY < 38 && streetLight.value > .01 &&
      Math.min(Math.hypot(camera.position.x + 218, camera.position.z - 36), Math.hypot(camera.position.x + 62, camera.position.z - 80)) < 78;
  }
  function stepNearLaneShadowBake() {
    laneShadowTimer = 0;
    if (app.state === 'failed' || document.hidden || !nearLaneCamera()) return;
    try {
      advanceLaneShadowBake(performance.now() + 12);
      if (bakedLaneShadows) {
        sceneDirty = true;
        if (frameId === null && !document.hidden) frameId = requestAnimationFrame(frame);
      } else {
        laneShadowTimer = setTimeout(stepNearLaneShadowBake, 16);
      }
    } catch (error) {
      laneShadowSteps = undefined;
      laneShadowPreparation?.contours.geometry.dispose();
      laneShadowPreparation = bakedLaneShadows = undefined;
      console.error('Map rendering failed:', error);
      app.fail('三维画面已中断，请重新加载。');
    }
  }
  app.cleanups.push(() => {
    cancelNearLaneShadowTimer();
    cancelLaneShadowPrebake();
    laneShadowSteps = undefined;
    laneShadowPreparation?.contours.geometry.dispose();
    laneShadowPreparation = bakedLaneShadows = undefined;
  });

  function stopFrame() {
    if (frameId === null) return;
    cancelAnimationFrame(frameId);
    frameId = null;
  }
  function onVisibilityChange() {
    if (document.hidden) {
      stopFrame();
      cancelShaderWarmup();
      cancelLaneShadowPrebake();
      cancelNearLaneShadowTimer();
      gestureActive = false;
      samplePaint = false; // 隐藏的时间不参与光栅化耗时采样。
      return;
    }
    sceneDirty = true;
    if (frameId === null && app.state !== 'failed') frameId = requestAnimationFrame(frame);
  }
  function frame(now = performance.now()) {
    frameId = null;
    if (app.state === 'failed' || document.hidden) return;
    try {
      renderFrame(now);
      if (app.state === 'loading') app.ready();
      else if (!captureMode) {
        scheduleShaderWarmup();
        scheduleLaneShadowPrebake();
      }
    } catch (error) { console.error('Map rendering failed:', error); app.fail('三维画面已中断，请重新加载。'); }
    if (app.state !== 'failed' && !captureMode) frameId = requestAnimationFrame(frame);
  }
  function renderFrame(now, cap) {
    const capturing = captureMode && Boolean(cap);
    if (!captureMode && !reduce && now<openingPaintUntil) return;
    if (layoutDirty) refreshLayout();
    if (capturing) {
      controls.enableDamping = false;
      if (cap.activeView) { activeView = cap.activeView; cameraMode = 'manual'; }
      if (cap.base) applyBaseState(cap.base, { refit: false });
      if (cap.seasonBlend && SEASONS[cap.seasonBlend.from] && SEASONS[cap.seasonBlend.to]) {
        const fromS = SEASONS[cap.seasonBlend.from];
        const toS = SEASONS[cap.seasonBlend.to];
        const p = THREE.MathUtils.clamp(cap.seasonBlend.t, 0, 1);
        const lerpS = (a, b, k) => a + (b - a) * k;
        seasonU.uSnow.value = lerpS(fromS.snow, toS.snow, p);
        seasonU.uSnowLine.value = lerpS(fromS.snowLine, toS.snowLine, p);
        seasonU.uRain.value = lerpS(fromS.rain, toS.rain, p);
        seasonU.uFlakes.value = lerpS(fromS.flakes, toS.flakes, p);
        seasonU.uWaterInk.value = lerpS(fromS.waterInk, toS.waterInk, p);
        seasonU.uSpring.value = lerpS(fromS.spring, toS.spring, p);
        seasonU.uAutumn.value = lerpS(fromS.autumn, toS.autumn, p);
        seasonU.uFogGain.value = lerpS(fromS.fogGain, toS.fogGain, p);
        seasonU.uSunOpacity.value = lerpS(fromS.sunOpacity, toS.sunOpacity, p);
        const qp = Math.round(p * 8) / 8;
        farHills.setSeasonSync({
          washScale: lerpS(fromS.farHills.washScale, toS.farHills.washScale, qp),
          ochre: lerpS(fromS.farHills.ochre, toS.farHills.ochre, qp),
          ridgeBlank: lerpS(fromS.farHills.ridgeBlank, toS.farHills.ridgeBlank, qp),
          cloudGain: lerpS(fromS.farHills.cloudGain, toS.farHills.cloudGain, qp)
        });
      } else if (cap.season) {
        seasonCtrl.apply(cap.season, { immediate: true });
        const sCfg = SEASONS[seasonCtrl.current];
        seasonU.uSnow.value = sCfg.snow;
        seasonU.uSnowLine.value = sCfg.snowLine;
        seasonU.uRain.value = sCfg.rain;
        seasonU.uFlakes.value = sCfg.flakes;
        seasonU.uWaterInk.value = sCfg.waterInk;
        seasonU.uSpring.value = sCfg.spring;
        seasonU.uAutumn.value = sCfg.autumn;
        seasonU.uFogGain.value = sCfg.fogGain;
        seasonU.uSunOpacity.value = sCfg.sunOpacity;
        farHills.setSeasonSync(sCfg.farHills);
      }
      if (cap.pos) camera.position.set(cap.pos.x, cap.pos.y, cap.pos.z);
      if (cap.target) controls.target.set(cap.target.x, cap.target.y, cap.target.z);
      if (typeof cap.fov === 'number') { lens.fov = camera.fov = cap.fov; }
      if (typeof cap.poem === 'boolean') document.body.toggleAttribute('data-capture-poem', cap.poem);
    }
    // Motion follows the wall clock even when WebGL misses multiple display intervals.
    const flying = !capturing && !!flight;
    if (!capturing && flight) flight.time(Math.max(0,(now-flightStart)/1000));
    if (capturing && typeof cap.time === 'number') sceneTime = cap.time;
    else {
      const delta = clock.getDelta();
      if (!reduce) sceneTime += Math.min(delta, .1);
    }
    const t = sceneTime;
    weatherU.uTime.value = t;
    mistMats.forEach(m => m.uniforms.uTime.value = t);

    updateVessels(t);

    birds.forEach(b => {                                            // 环飞，翅随之开合
      const a = b.a + t * b.sp;
      const x = 160 + Math.cos(a) * b.r, z = -200 + Math.sin(a) * b.r * .66;
      b.g.position.set(x, b.y + Math.sin(t * .6 + b.a) * 5, z);
      b.g.rotation.y = Math.atan2(Math.sin(a) * b.r, -Math.cos(a) * b.r * .62) + Math.PI / 2;
      b.g.rotation.z = b.tilt;
      // 远近都只作几笔：按距离补偿大小
      b.g.scale.setScalar(THREE.MathUtils.clamp(camera.position.distanceTo(b.g.position) / 330, .8, 2.6));
      const f = Math.sin(t * b.g.userData.flap + b.g.userData.ph) * .55;
      b.g.userData.w1.rotation.z = f; b.g.userData.w0.rotation.z = -f;
    });

    const ground = Math.max(plantingSurface(camera.position.x, camera.position.z) ?? 0,
      baseMode === 'pedestal' ? groundSampler(countrysideGround, camera.position.x, camera.position.z) : -Infinity);
    // The low platforms need a visitor-height view through the stone gates.
    let clearance = cameraMode === 'preset' && RIDGE_STUDIES[activeView] ? 2.2 : 7, laneCloseness = 0;
    if (cameraMode === 'manual' && camera.position.y < ground + clearance) {
      // Lower the camera floor gradually near a lookout so the steps and street can share the foreground.
      for (const lookout of riverfrontLookouts) {
        const radius = Math.hypot(camera.position.x - lookout.x, camera.position.z - lookout.z);
        clearance = Math.min(clearance, 2.2 + 4.8 * THREE.MathUtils.smoothstep(radius, 5, 18));
      }
      for (const lane of lowViewLanes) {
        const fromEdge = distanceToPath(camera.position.x, camera.position.z, lane) - lane.width/2;
        laneCloseness = Math.max(laneCloseness, 1 - THREE.MathUtils.smoothstep(fromEdge, 0, 3.5));
      }
    }
    clearance = Math.min(clearance, 7 - 4.8 * laneCloseness);
    if (capturing && typeof cap.minClearance === 'number') clearance = Math.min(clearance, cap.minClearance);
    const floorY = ground + clearance;
    if (camera.position.y < floorY) camera.position.y = floorY;
    // At walking height, keep the opposite facade solid while a wall touching the camera still dissolves.
    const streetView = laneCloseness * (1 - THREE.MathUtils.smoothstep(camera.position.y-ground, 3.8, 7));
    streetLight.value=1.-THREE.MathUtils.smoothstep(camera.position.y-ground,24,95);
    if (nearLaneCamera()) {
      cancelLaneShadowPrebake();
      if (!bakedLaneShadows) {
        if (!laneShadowTimer) laneShadowTimer = setTimeout(stepNearLaneShadowBake, 60);
      } else {
        cancelNearLaneShadowTimer();
        streetContours=activateLaneShadows(bakedLaneShadows);
        bakedLaneShadows=undefined;
        registerProjectedDetail(streetContours,streetContours.geometry.boundingSphere);
        previousHeight=0;
      }
    } else if (laneShadowTimer) {
      cancelNearLaneShadowTimer();
    }
    controls.maxPolarAngle=Math.PI*THREE.MathUtils.lerp(.47,.55,streetView);
    // 沿巷转进院落时先收窄相机附近的淡出带，避免对面屋檐出现透底的网点。
    const streetFade = streetView * (1.5 - .5 * streetView);
    cityCloseFade.value.set(6 - 5.4*streetFade, 14 - 11.5*streetFade);
    camU.uCam.value.copy(camera.position);

    const dist = camera.position.distanceTo(controls.target);
    const streetFov=THREE.MathUtils.lerp(lens.fov,camera.aspect<.9?66:51,streetView*(1.-THREE.MathUtils.smoothstep(dist,32,67)));
    // 等效取景跨度：窄视角镜头离景更远，但画面覆盖的地块大小不变，雾带、画心和细部都按此解耦。
    const refFov = W / H < .9 ? 52 : 38;
    const fovRatio = Math.min(1, Math.tan(THREE.MathUtils.degToRad(streetFov / 2)) / Math.tan(THREE.MathUtils.degToRad(refFov / 2)));
    camU.uFovRatio.value = fovRatio;
    const eqDist = dist * fovRatio;
    updateShoreView(eqDist);
    // Close views give the poem column back to the painting; hover still brings it forward.
    const poemNear = eqDist < (document.body.hasAttribute('data-poem-near') ? 175 : 160);
    if (poemNear !== document.body.hasAttribute('data-poem-near')) document.body.toggleAttribute('data-poem-near', poemNear);
    if (bridgeCloseView === 'craft' && cameraMode === 'manual' && dist > 50) {
      applyBridgeClose(activeView, 'whole');
    }
    // A high aerial view needs enough depth precision to separate the water and low banks.
    // Limit the near plane by both height and viewing distance when descending or zooming in.
    const clearanceDepth = Math.min(camera.position.y - floorY, dist);
    // 市界远景可退到万单位之外，近裁面跟随高度外推，避免江面穿过仅高 .75 的地表。
    const clipNear = baseMode === 'pedestal'
      ? Math.max(.5, .01 * clearanceDepth, .06 * (clearanceDepth - 1000))
      : THREE.MathUtils.clamp(.01 * clearanceDepth, .5, 12);
    // The ridge is close behind the Red Chamber. Keep the brick facade clear and wash the farther slope.
    const atRedChamber = 1 - THREE.MathUtils.smoothstep(Math.hypot(
      controls.target.x-honglou.position.x, controls.target.z-honglou.position.z), 10, 32);
    const courtyard = atRedChamber * (1-THREE.MathUtils.smoothstep(eqDist, 120, 220));
    const atPavilion = 1 - THREE.MathUtils.smoothstep(controls.target.distanceTo(qc.position), 9, 18);
    camU.uPavilionMist.value.set(dist, .97*atPavilion*(1-streetView)*(1-THREE.MathUtils.smoothstep(eqDist, 120, 220)));
    // 全城总览把雾推后一程；窄视角景点以画心平面为锚，雾带厚度按等效跨度给足。
    const fogLead = activeView === 'home' && cameraMode === 'preset' ? .2 : .55;
    const cityNear = Math.max(55, dist - eqDist * fogLead);
    const near = THREE.MathUtils.lerp(cityNear, Math.max(55, dist - eqDist * .12), courtyard);
    const fogGain = Math.max(.5, seasonU.uFogGain.value);
    fogU.uNear.value = THREE.MathUtils.lerp(near,22,streetView) / fogGain;
    fogU.uFar.value = THREE.MathUtils.lerp(cityNear + Math.max(420, eqDist * 2.3), dist + 77, courtyard);
    fogU.uFar.value = THREE.MathUtils.lerp(fogU.uFar.value,293,streetView) / fogGain;
    if (baseMode === 'pedestal' && streetView < .01) {
      fogU.uNear.value *= 1.85;
      fogU.uFar.value *= 2.25;
    }
    // 近岭比城区更远，保留其山腹墨色；窄视角拉远机位时同步外推远雾端。
    ridgeFogFar.value = THREE.MathUtils.lerp(Math.max(fogU.uFar.value, 3400 + dist * (1 - fovRatio)), fogU.uFar.value, streetView);
    scene.fog.near = fogU.uNear.value; scene.fog.far = fogU.uFar.value;

    // 平原随镜头铺至完整雾带。把测绘地块包在不透明区，最外圈才与纸色山脚渐融。
    const halfWidth = Math.tan(THREE.MathUtils.degToRad(streetFov / 2)) * camera.aspect;
    const groundRadius = Math.max(Math.hypot(camera.position.x, camera.position.z) + surveyRadius,
      fogU.uFar.value * Math.hypot(1, halfWidth)) * 1.5;
    water.position.set(camera.position.x, 0, camera.position.z);
    water.scale.set(groundRadius, groundRadius, 1);
    waterU.uPlainRadius.value = groundRadius;
    const clipFar = Math.ceil(Math.hypot(groundRadius, groundRadius, camera.position.y)) + 1;
    if (camera.far !== clipFar || Math.abs(camera.near - clipNear) > .04 || Math.abs(camera.fov-streetFov)>.08) {
      camera.fov=streetFov;
      camera.far = clipFar;
      camera.near = clipNear;
      camera.updateProjectionMatrix();
    }

    controls.update();
    // Follow the target after OrbitControls has applied any damped pan.
    const focusDistance = camera.position.distanceTo(controls.target);
    const eqFocus = focusDistance * fovRatio;
    if (sceneDirty && !flight && !capturing) {
      if (cameraMode === 'manual' || !['core', 'home', 'lake'].includes(activeView)) {
        cityAtlas.approach(activeView, controls.target, eqFocus);
      } else cityAtlas.focus(activeView);
    }
    // 只有全城是总览。两江与各景点都有画心：画心之外的街坊聚成团块、退向纸色，
    // 手动拉到很远时才恢复整城均匀的墨色。
    const broadPreset = activeView === 'home';
    const overview = (capturing && typeof cap.overview === 'number')
      ? cap.overview
      : THREE.MathUtils.smoothstep(eqFocus, broadPreset ? 150 : 600, broadPreset ? 300 : 1000);
    const focusInner = Math.max(18, eqFocus * .2) + overview * 600;
    const focusOuter = focusInner + Math.max(50, eqFocus * .45);
    cityFocus.uFocus.value.copy(controls.target);
    cityFocus.uFocusRange.value.set(focusInner, focusOuter);
    cityFocus.uFocusStrength.value = (walkSelect.hidden ? 1 - streetView : 0) * (1 - overview);
    // Reduced motion freezes the water, wind, boats and birds. Repaint the geometry on a
    // camera or layout change; keyboard focus and labels still update independently.
    if (sceneDirty || captureMode) fitSunToSky(streetView);
    const moving=!!flight || sceneDirty;
    if (moving || gestureActive || inputPending) {
      lastActivityAt = now;
      nextAmbientPaintAt = -Infinity;
      inputPending = false;
    }
    const ambientOnly = !reduce && now - lastActivityAt >= IDLE_AFTER;
    const firstPaint=!captureMode && !reduce && app.state==='loading';
    const translation = camera.position.distanceTo(previousCameraPosition) / Math.max(1, focusDistance);
    const rotation = camera.quaternion.angleTo(previousCameraOrientation);
    if ((translation > 1e-5 || rotation > 1e-5) && tip.style.opacity !== '0') clearTip();
    previousCameraPosition.copy(camera.position);
    previousCameraOrientation.copy(camera.quaternion);
    // H / (2 * tan(fov / 2)) converts radians to CSS pixels near the view center.
    // Use the larger estimate because orbiting often couples translation and rotation.
    const motionPx = Math.max(translation, rotation) * (.5 * H * camera.projectionMatrix.elements[5]);
    if (!captureMode && !reduce && !firstPaint && (gestureActive || flying || motionPx >= VISIBLE_MOTION_PX)) lastMoveAt=now;
    const motionQuality=captureMode ? false : (!reduce && !firstPaint && now-lastMoveAt<650);
    const pixelRatio=fullPixelRatio();
    // Present a real opening frame before queuing full-size animated buffers.
    const scale=firstPaint ? .60 : paintScale(now,motionQuality,pixelRatio);
    const ratio=pixelRatio*scale;
    const resolutionDirty=renderer.getPixelRatio()!==ratio;
    const paintDirty=resolutionDirty || motionQuality!==lastPaintMotion;
    // Leave time for pointer/DOM updates on slow rasterizers once the full-size still is restored.
    const idleInterval=ambientOnly && renderScale<.85 && scale===1 ? 1200 : 0;
    const ambientDue = !ambientOnly || now >= nextAmbientPaintAt;
    const readyToPaint=captureMode ? true : (now>=nextPaintAt && (paintDirty || ambientDue));
    if (captureMode || (reduce ? sceneDirty || paintDirty : readyToPaint &&
        (moving || paintDirty || now-lastPaintAt>=idleInterval))) {
      if (resolutionDirty) renderer.setDrawingBufferSize(W,H,ratio);
      prepareBridgeReflections();
      updateLandscapeVisibility(eqFocus);
      inkPrinter ||= inkPrint();
      inkPrinter.render(streetView*.68, 1-streetView, motionQuality);
      lastPaintAt=now;
      lastPaintMoving=moving;
      lastPaintMotion=motionQuality;
      samplePaint=!captureMode && !firstPaint;
      if (ambientOnly) {
        const next = nextAmbientPaintAt + AMBIENT_INTERVAL;
        nextAmbientPaintAt = next > now ? next : now + AMBIENT_INTERVAL;
      }
      if (firstPaint) openingPaintUntil=performance.now()+760;
      sceneDirty = false;
    }
    if (!captureMode) {
      const focusMarks = layout.compact && !['home','core','lake','bridge','yingwuzhou'].includes(activeView) ? .38 : markFarScale;
      overlays.draw(W, H, activeView, uiBlocks, focusMarks, fogU.uFar.value);
    }
  }
  const inputEvents = ['pointerdown', 'pointermove', 'pointerup', 'wheel', 'keydown', 'focusin', 'click', 'scroll'];
  for (const type of inputEvents) document.addEventListener(type, noteInput, { capture: true, passive: true });
  document.addEventListener('visibilitychange', onVisibilityChange);
  app.cleanups.push(() => {
    cancelShaderWarmup();
    pendingShaders = undefined;
    for (const type of inputEvents) document.removeEventListener(type, noteInput, true);
    document.removeEventListener('visibilitychange', onVisibilityChange);
  });
  enterScene();
  await cityAtlas.focus(activeView);
  // ?debug 时把内部状态挂出来，供浏览器里核对；正常访问不暴露。就绪与否仍以 app.ready() 置的 window.__ready 为准
  if (/[?&]debug\b/.test(location.search)) window.__dbg = {
    campusGrounds: cityAtlas.campusGrounds,
    get slowRaster() { return slowRaster; },
    get pixelRatio() { return renderer.getPixelRatio(); },
    get printMSAA() { return inkPrinter?.multisample ?? false; },
    get shaderWarmupState() { return shaderWarmupState; },
    get base() { return baseMode; }, setBase: applyBaseState, pedestalGroup,
    farHills, season: seasonCtrl, GEO, LAKES, LAND_HOLES, HILLS, HILL, YZ, HAN, HANKOU, HANYANG, WUCHANG, AT, VIEWS, MARKS: overlays.marks, LABELS: overlays.labels,
    LAND_Y, terrainTop, plantingSurface, cityGround, landmarkGrounds, towerPark, towerRidge, BRIDGES, approachRoads, roadAt, approachHalfWidth, vessels, updateVessels, reliefAt, onLand, inPoly, geo, camera, controls, flyTo, scene,
    CORE_AREAS, CORE_BOXES, CORE_WALK_POINTS, coreAreaAt, inGuard, STREETS
  };
  if (captureMode) window.__capture = {
    AT, VIEWS, SEASONS, terrainTop, plantingSurface, camera, controls, scene, farHills,
    get printMSAA() { return inkPrinter?.multisample ?? false; },
    get printSize() { return inkPrinter?.drawingSize ?? { width: 0, height: 0 }; },
    async warmup() {
      await document.fonts.ready;
      if (inkPrinter) {
        pendingShaders ||= inkPrinter.warmShaders();
        for (const job of pendingShaders) job();
        pendingShaders = undefined;
        shaderWarmupState = 'complete';
      }
      farHills.resetAngle();
    },
    async step(spec) {
      renderFrame(0, spec);
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }
  };
