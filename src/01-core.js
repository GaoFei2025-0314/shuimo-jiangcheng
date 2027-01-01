  const BGU = THREE.BufferGeometryUtils;

  /* ═════════ 一、真实地理投影 ═════════
     以黄鹤楼为原点，等距圆柱投影：+x 正东，−z 正北。
     水平 1:1（1 单位 = 13 米），山地轻度放大，楼塔单独定标。 */
  const MPU = 13;                                  // 每单位米数
  const O = [114.29694, 30.54694];                 // 黄鹤楼 30°32′49″N 114°17′49″E
  const M_LON = 111320 * Math.cos(30.55 * Math.PI / 180), M_LAT = 110900;
  const geo = (lon, lat) => ({ x: (lon - O[0]) * M_LON / MPU, z: -(lat - O[1]) * M_LAT / MPU });
  const gv = (lon, lat, y) => { const p = geo(lon, lat); return new THREE.Vector3(p.x, y || 0, p.z); };

  const SITE = {                                   // 各景点实测坐标
    tower:   [114.29694, 30.54694],   // 黄鹤楼
    bridge:  [114.28282, 30.55208],   // 武汉长江大桥 桥心：OSM 桥梁节点沿桥轴移到江心（约 85 米，水体掩膜与场景实测）；原手工值偏东南约 600 米
    tv:      [114.27508, 30.55802],   // 龟山电视塔（OSM；与 DEM 龟山峰顶相距 45 米）
    qc:      [114.27980, 30.55867],   // 晴川阁·禹稷行宫
    customs: [114.29208, 30.57874],   // 江汉关
    wuda:    [114.36250, 30.53950],   // 武大老斋舍
    hongshan:   [114.33497, 30.53454],   // 宝通禅寺（Nominatim），洪山宝塔在寺内
    watertower: [114.28471, 30.58153],   // 汉口水塔（OSM building=water_tower）
    museum:     [114.35973, 30.56374],   // 湖北省博物馆（OSM tourism=museum）
    honglou:    [114.30084, 30.54445],   // 红楼 · 辛亥革命博物院北区（Nominatim）
    yingwuzhou: [114.27612, 30.53310],   // 鹦鹉洲长江大桥 桥心：沿 OSM 桥向，取江面两岸之间的中点（水体掩膜）
    guiyuan:    [114.25369, 30.54784],   // 归元禅寺（Nominatim）
    qintai:     [114.25833, 30.55667],   // 古琴台示意中心：公开点位与汉阳区「龟山西、月湖东南畔」一致
    xingyin: [114.37112, 30.56733],   // 听涛景区行吟阁，OSM 建筑轮廓中心
    chutian: [114.40500, 30.55450]    // 东湖磨山·楚天台（原纬度 30.5445 为笔误；DEM 磨山峰顶在 30.5543）
  };
  const AT = {}; Object.keys(SITE).forEach(k => AT[k] = geo(SITE[k][0], SITE[k][1]));

  // 地表、江面和岸线勾墨共用沙盘边界；纹理红通道的中值为轮廓线。
  const pedestalU = {
    uPedestal: { value: 0 }, uCityEdge: { value: null }, uEdgeRect: { value: new THREE.Vector4() }
  };
  const pedestalClip = `
    uniform float uPedestal;
    uniform sampler2D uCityEdge;
    uniform vec4 uEdgeRect;
    float cityEdge(vec2 p) { return texture2D(uCityEdge, (p-uEdgeRect.xy) / uEdgeRect.zw).r; }
    bool outsideCity(vec2 p) { return uPedestal > .5 && cityEdge(p) < .5; }
  `;

  const stage = document.getElementById('stage');
  // 场景已在水墨离屏缓冲做多重采样，最终画布只贴一张铺满视口的纸。
  const renderer = new THREE.WebGLRenderer({ antialias: false, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setClearColor(0x000000, 0);
  stage.appendChild(renderer.domElement);
  renderer.domElement.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    app.fail('三维画面已中断，请重新加载。');
  });
  app.cleanups.push(() => renderer.dispose());

  const PAPER = new THREE.Color('#F2EFE6');
  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(PAPER, 300, 1800);                    // 随镜头距离逐帧调整
  const camera = new THREE.PerspectiveCamera(38, 1, 0.5, 9000);

  /* ═════════ 二、水墨 Shader ═════════ */
  const NOISE = `
    float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float vnoise(vec2 p){
      vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
      return mix(mix(hash(i), hash(i+vec2(1.,0.)), f.x), mix(hash(i+vec2(0.,1.)), hash(i+vec2(1.,1.)), f.x), f.y);
    }
    float fbm(vec2 p){ float a = .5, s = 0.; for(int i=0;i<4;i++){ s += a*vnoise(p); p *= 2.03; a *= .5; } return s; }
  `;
  const PIGMENT_KM = `
    // Kubelka-Munk 减色颜料罩染：淡墨透出暖宣纸光，浓墨非线性压实成松烟润度。
    vec3 kmMix(vec3 paper, vec3 pigment, float load){
      float t = clamp(load, 0., 1.);
      vec3 pLin = max(paper, 0.) * max(paper, 0.);
      vec3 iLin = max(pigment, 0.) * max(pigment, 0.);
      vec3 glaze = pLin * exp(-t * 2.65 * (1. - iLin));
      vec3 body = mix(glaze, iLin, smoothstep(.24, .92, t));
      return sqrt(clamp(mix(pLin, body, smoothstep(0., .12, t) * .28 + .72 * t), 0., 1.));
    }
    vec3 kmGlaze(vec3 base, vec3 glaze, float thickness){
      vec3 bLin = max(base, 0.) * max(base, 0.);
      vec3 gLin = clamp(glaze * glaze, .01, 1.);
      vec3 atten = exp(-clamp(thickness, 0., 2.5) * (1. - gLin));
      return sqrt(clamp(bLin * atten, 0., 1.));
    }
  `;
  const HEIGHT_MIST = `
    // 高程分层空气透视（Aerial Perspective）：前景保持清晰，远方低地河谷先入雾留白，山脊主楼保持对比。
    float heightMist(vec3 worldPos, float viewDist, float nearD, float farD, float snow, float rain){
      float baseMist = smoothstep(nearD, farD, viewDist);
      float lowFactor = 1. - smoothstep(2.2, 22., max(0., worldPos.y));
      float valleyGain = mix(.18, .38, clamp(rain + snow * .55, 0., 1.));
      float stratified = smoothstep(nearD * .96, mix(farD, farD * .68, lowFactor * (.52 + .48 * valleyGain)), viewDist);
      float cloudWave = sin(worldPos.x * .0052 + worldPos.z * .0039 + fbm(worldPos.xz * .0042) * 3.2) * .5 + .5;
      float cloudBand = exp(-pow((worldPos.y - 6.5) / 4.0, 2.)) * smoothstep(.46, .84, cloudWave)
        * smoothstep(nearD * 1.05, farD * .88, viewDist) * (1. - smoothstep(farD * .90, farD * 1.15, viewDist));
      return clamp(max(baseMist, stratified) + cloudBand * .18, 0., 1.);
    }
  `;
  const fogU = { uFog: { value: PAPER }, uNear: { value: 300 }, uFar: { value: 1800 } };
  const textureLoader=new THREE.TextureLoader();
  async function unpackCountryside({width, height, data}) {
    const stream = new Blob([decodeBase64(data)]).stream().pipeThrough(new DecompressionStream('deflate'));
    const bands = new Uint8Array(await new Response(stream).arrayBuffer());
    const size = width*height;
    if (bands.length !== size*4) throw new Error('市域栅格尺寸不符');
    const pixels = new Uint8Array(bands.length);
    for (let b = 0; b < 4; b++) for (let i = 0; i < size; i++) pixels[i*4+b] = bands[b*size+i];
    const map = new THREE.DataTexture(pixels,width,height,THREE.RGBAFormat);
    map.magFilter = map.minFilter = THREE.LinearFilter;
    map.needsUpdate = true;
    app.cleanups.push(()=>map.dispose());
    return map;
  }
  const [fabricAtlas,windowAtlas,laneEarth,laneFoliage,laneMoss,ARCHITECTURE,countryMap,townMap,townRoads] = await Promise.all([
    ...[laneMaterialImage,laneWindowImage,laneEarthImage,laneFoliageImage,laneMossImage].map(url=>textureLoader.loadAsync(url)),
    unpackArchitecture(PACKED_ARCHITECTURE), unpackCountryside(COUNTRYSIDE),
    unpackCountryside(URBAN), unpackStreets(URBAN.roads)
  ]);
  laneEarth.wrapS=laneEarth.wrapT=THREE.MirroredRepeatWrapping;
  for (const atlas of [fabricAtlas,windowAtlas,laneEarth,laneFoliage,laneMoss]) {
    atlas.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());
    app.cleanups.push(()=>atlas.dispose());
  }
  // 山体皴法色调笔触贴图（Tonal Art Map）：R 顺向披麻皴、G 斧劈/重披麻皴、B 攒三聚五苔点，四方连续。
  const hillTam = (() => {
    const N = 512, canvas = document.createElement('canvas');
    canvas.width = canvas.height = N;
    const ctx = canvas.getContext('2d');
    const makeLayer = draw => {
      const c = document.createElement('canvas'); c.width = c.height = N;
      const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, N, N);
      draw(g); return g.getImageData(0, 0, N, N).data;
    };
    let s = 20261204;
    const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    const wrap = (g, fn) => { for (const ox of [-N, 0, N]) for (const oy of [-N, 0, N]) { g.save(); g.translate(ox, oy); fn(); g.restore(); } };
    const strokeHemp = (g, count, wMin, wMax, alpha) => {
      g.lineCap = 'round';
      for (let i = 0; i < count; i++) {
        const x = rnd() * N, y = rnd() * N, len = 64 + rnd() * 124;
        const sway = (rnd() - .5) * 24, lean = (rnd() - .5) * 16, w = wMin + rnd() * (wMax - wMin);
        const a = alpha * (.52 + .48 * rnd());
        const gapAt = .35 + .45 * rnd();
        wrap(g, () => {
          g.strokeStyle = `rgba(255,255,255,${a.toFixed(3)})`;
          g.lineWidth = w;
          g.beginPath();
          g.moveTo(x, y);
          g.bezierCurveTo(x + sway, y + len * .33, x - sway * .55 + lean * .5, y + len * .68, x + lean, y + len);
          g.stroke();
          // 收笔尖细加顿与中间轻微飞白
          g.lineWidth = w * .55;
          g.strokeStyle = `rgba(255,255,255,${(a * .65).toFixed(3)})`;
          g.beginPath();
          g.moveTo(x + lean * .92, y + len * .92);
          g.lineTo(x + lean * 1.12, y + len * 1.12);
          g.stroke();
          if (rnd() > .48) {
            g.strokeStyle = 'rgba(0,0,0,0.45)';
            g.lineWidth = w * .9;
            g.beginPath();
            g.moveTo(x + sway * .4, y + len * gapAt);
            g.lineTo(x + lean * .4, y + len * (gapAt + .08));
            g.stroke();
          }
        });
      }
    };
    const strokeAxe = (g, count) => {
      for (let i = 0; i < count; i++) {
        const x = rnd() * N, y = rnd() * N;
        const w = 8 + rnd() * 14, h = 24 + rnd() * 44;
        const tilt = (rnd() - .5) * .45;
        const a = .48 + .42 * rnd();
        wrap(g, () => {
          g.translate(x, y);
          g.rotate(tilt);
          const grad = g.createLinearGradient(0, 0, w, h * .65);
          grad.addColorStop(0, `rgba(255,255,255,${a.toFixed(3)})`);
          grad.addColorStop(.55, `rgba(255,255,255,${(a * .52).toFixed(3)})`);
          grad.addColorStop(1, 'rgba(255,255,255,0)');
          g.fillStyle = grad;
          g.beginPath();
          g.moveTo(0, 0);
          g.lineTo(w, h * .18);
          g.lineTo(w * .72, h);
          g.lineTo(-w * .15, h * .76);
          g.closePath();
          g.fill();
        });
      }
    };
    const rData = makeLayer(g => strokeHemp(g, 136, 2.0, 3.8, .88));
    const gData = makeLayer(g => {
      const tmp = document.createElement('canvas'); tmp.width = tmp.height = N;
      tmp.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(rData), N, N), 0, 0);
      g.drawImage(tmp, 0, 0);
      strokeHemp(g, 145, 2.6, 5.2, .80);
      strokeAxe(g, 76);
    });
    const bData = makeLayer(g => {
      for (let c = 0; c < 44; c++) {
        const cx = rnd() * N, cy = rnd() * N, dots = 3 + Math.floor(rnd() * 4);
        for (let k = 0; k < dots; k++) {
          const dx = cx + (rnd() - .5) * 44, dy = cy + (rnd() - .5) * 32;
          const rx = 4.6 + rnd() * 4.5, ry = 2.4 + rnd() * 2.4, rot = (rnd() - .5) * .7;
          const a = .72 + .28 * rnd();
          wrap(g, () => {
            g.fillStyle = `rgba(255,255,255,${a.toFixed(3)})`;
            g.beginPath();
            g.ellipse(dx, dy, rx, ry, rot, 0, Math.PI * 2);
            g.fill();
          });
        }
      }
    });
    const out = ctx.createImageData(N, N), d = out.data;
    for (let i = 0; i < d.length; i += 4) { d[i] = rData[i]; d[i + 1] = gData[i]; d[i + 2] = bData[i]; d[i + 3] = 255; }
    ctx.putImageData(out, 0, 0);
    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
    app.cleanups.push(() => tex.dispose());
    return tex;
  })();
  function attachHillFlow(geometry) {
    const pos = geometry.attributes.position, nor = geometry.attributes.normal;
    if (!pos || !nor) return geometry;
    const flow = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) {
      const nx = nor.getX(i), nz = nor.getZ(i), len = Math.hypot(nx, nz);
      flow[i * 3] = len > 1e-4 ? nx / len : 0;
      flow[i * 3 + 1] = len > 1e-4 ? nz / len : 1;
      flow[i * 3 + 2] = 0;
    }
    geometry.setAttribute('hillFlow', new THREE.BufferAttribute(flow, 3));
    return geometry;
  }
  const groundContacts = [];
  const contactU = { uContact: { value: null }, uContactRect: { value: new THREE.Vector4() }, uTown: { value: null }, uMassing: { value: 1 } };
  const camU = { uCam: { value: new THREE.Vector3() }, uFovRatio: { value: 1 }, uPavilionMist: { value: new THREE.Vector2() } };
  const streetLight = { value: 0 };
  const sharedInk = { uStreetLight: streetLight, uInk: { value: new THREE.Color('#29332f') }, uPaper: { value: PAPER }, uLight: { value: new THREE.Vector3(-.45, .85, .5) } };
  const seasonU = {
    uSnow: { value: 0 },
    uSnowLine: { value: .64 },
    uRain: { value: 0 },
    uFlakes: { value: 0 },
    uWaterInk: { value: 0 },
    uSpring: { value: 0 },
    uAutumn: { value: 0 },
    uFogGain: { value: 1 },
    uSunOpacity: { value: 1 }
  };

  const inkVert = `
    #ifdef RIDGE_CLOUD
      uniform vec3 uCam;
      varying vec2 vRidge;
    #endif
    #ifdef HILL_CUN
      attribute vec3 hillFlow;
      varying vec3 vHillFlow;
    #endif
    #ifdef WALK_WEAR
      #ifdef PAVED_RIBBON
        attribute vec2 pavingUV;
      #else
        attribute float walkEdge;
        #ifdef CORE_SLABS
          attribute float walkRun;
        #endif
      #endif
      varying vec2 vWalkUV;
    #endif
    #ifdef ARCHITECTURE_AO
      attribute float skyVisibility; varying float vSky;
    #endif
    #ifdef BUILDING_WASH
      ${washVaryings}
    #endif
    #ifdef ARCHITECTURE_WASH
      uniform vec3 uFocus;
      varying vec2 vFocusOffset;
      varying vec2 vHouse;
    #endif
    #ifdef CITY_DETAIL
      varying vec3 vCityPosition;
      varying vec3 vCityNormal;
      #ifdef CITY_JOINERY
        attribute vec4 cityPane;
        varying vec4 vCityPane;
      #endif
    #endif
    varying vec3 vN; varying vec3 vW; varying float vD; varying vec3 vC;
    void main(){
      #ifdef RIDGE_CLOUD
        vRidge = vec2(position.y, 2. * uv.y - 1.);
      #endif
      #ifdef HILL_CUN
        vHillFlow = hillFlow;
      #endif
      #ifdef WALK_WEAR
        #ifdef PAVED_RIBBON
          vWalkUV = pavingUV;
        #elif defined(CORE_SLABS)
          vWalkUV = vec2(walkEdge,walkRun);
        #else
          vWalkUV = vec2(walkEdge,0.);
        #endif
      #endif
      #ifdef ARCHITECTURE_AO
        vSky = skyVisibility;
      #endif
      #ifdef BUILDING_WASH
        ${washVertex}
      #endif
      #ifdef CITY_DETAIL
        vCityPosition = position;
        vCityNormal = normal;
        #ifdef CITY_JOINERY
          vCityPane = cityPane;
          #ifdef USE_INSTANCING
            vCityPane.w += floor(instanceMatrix[3].x*.32) + floor(instanceMatrix[3].z*.17);
          #endif
        #endif
      #endif
      vec4 local = vec4(position, 1.0);
      vec3 localNormal = normal;
      #ifdef USE_INSTANCING
        local = instanceMatrix * local;
        mat3 basis = mat3(instanceMatrix);
        localNormal = basis * (normal / vec3(dot(basis[0], basis[0]), dot(basis[1], basis[1]), dot(basis[2], basis[2])));
      #endif
      vec4 w = modelMatrix * local;
      #ifdef RIDGE_CLOUD
        // Plan-Oblique 卷轴远山抬升：低俯角时让远岭峰脊微幅立起，呼应纸面三叠远岫
        float ridgeDist = length(w.xz - uCam.xz);
        float lowPitch = 1. - smoothstep(130., 460., uCam.y);
        w.y += smoothstep(560., 1480., ridgeDist) * lowPitch * max(0., position.y) * 24.;
      #endif
      #ifdef ARCHITECTURE_WASH
        #ifdef USE_INSTANCING
          vFocusOffset = w.xz - uFocus.xz;
          vHouse = (modelMatrix * vec4(instanceMatrix[3].xyz, 1.)).xz;
        #else
          // Landmarks can share city materials. Keep their focus distance inside the solid band.
          vFocusOffset = vec2(0.);
          vHouse = vec2(-1e4);
        #endif
      #endif
      mat3 worldBasis = mat3(modelMatrix);
      vec3 scaleSquared = vec3(dot(worldBasis[0], worldBasis[0]), dot(worldBasis[1], worldBasis[1]), dot(worldBasis[2], worldBasis[2]));
      vW = w.xyz; vN = normalize(worldBasis * (localNormal / scaleSquared));
      vC = (modelMatrix * vec4(0., 0., 0., 1.)).xyz;          // 物体中心，皴笔以此放射
      vec4 mv = viewMatrix * w; vD = -mv.z;
      gl_Position = projectionMatrix * mv;
    }`;
  // 三镇测绘边缘和外围平原共用一层墨，河岸勾线也在同一带收笔。
  const surveyMargin = `
    float surveyMargin(vec2 p){return smoothstep(1250.,1850.,length(p));}
  `;
  const plainWash = surveyMargin + `
    vec3 plainWash(vec3 paper,vec2 p){
      float wash = vnoise(p * vec2(.00043,.0016) + .65*vnoise(p*.0008));
      return paper*(.975-.065*wash);
    }
  `;
  const shoreReach = 24, downstreamFade = '1090.,1610.';
  const shoreWash = `
    uniform float uShoreView;
    uniform sampler2D uFlow;
    uniform vec4 uRect;
    // The lower half of the flow atlas retains the original water mask and flow data.
    vec2 flowUv(vec2 uv,float tile){
      return clamp(uv,.0015,.9985)*vec2(1.,.5)+vec2(0.,tile);
    }
    float waterReach(vec2 p, vec2 uv){
      vec2 margin = min(uv,1.-uv)*uRect.zw;
      // 长丰桥横跨 x ≈ -1003 的汉江，向西留一段上游河道再淡入纸面。
      if (uPedestal < .5) margin = min(margin, vec2(p.x+1180.,900.-p.y));
      return smoothstep(0.,60.,min(margin.x,margin.y));
    }
    vec3 washShore(vec3 color,vec2 p,vec2 uv,vec3 paper,float strength){
      if(strength<=0. || min(uv.x,uv.y)<=0. || max(uv.x,uv.y)>=1.) return color;
      float shore = (texture2D(uFlow,flowUv(uv,.5)).r*2.-1.)*${shoreReach}.;
      if(abs(shore)>=${shoreReach}.) return color;
      float spread = vnoise(p*.033);
      float grain = vnoise(p*.13+vec2(7.,19.));
      float edge = shore+(spread-.5)*6.+(grain-.5)*2.5;
      float wash = smoothstep(-mix(9.,17.,spread),-4.,edge)
                 * (1.-smoothstep(4.,mix(7.,13.,spread),edge));
      float wetInk = 1.-smoothstep(1.,mix(4.,8.,spread),abs(edge-2.));
      float shoal = smoothstep(4.,6.,edge)*(1.-smoothstep(7.,12.,edge));
      vec3 pigment = mix(paper,vec3(.44,.54,.50),.23+.085*wetInk+.045*grain-.026*shoal);
      // The ink runs out with the river and leaves the texture's clamped edges clear.
      float reach = waterReach(p,uv)*(1.-smoothstep(${downstreamFade},p.x));
      return mix(color,pigment,wash*strength*reach);
    }
  `;
  const inkFrag = NOISE + PIGMENT_KM + HEIGHT_MIST + plainWash + pedestalClip + `
    #ifdef BUILDING_WASH
      ${buildingWashShader}
    #endif
    #ifdef SHORE_WASH
      ${shoreWash}
    #endif
    #ifdef RIDGE_CLOUD
      varying vec2 vRidge;
    #endif
    #ifdef HILL_CUN
      varying vec3 vHillFlow;
    #endif
    #ifdef WALK_WEAR
      varying vec2 vWalkUV;
    #endif
    #ifdef ARCHITECTURE_AO
      varying float vSky;
      #ifdef ARCHITECTURE_SHADOW
        uniform float uArchShadow;
      #endif
      #ifdef LANDMARK_BOUNCE
        uniform float uArchReflect;
      #endif
      #ifdef ARCHITECTURE_WASH
        varying vec2 vFocusOffset;
        varying vec2 vHouse;
        uniform vec2 uFocusRange;
        uniform float uCityWash, uFocusStrength, uMassing;
      #endif
    #endif
    #ifdef GROUND_CONTACT
      uniform sampler2D uContact, uTown;
      uniform float uMassing;
      uniform vec4 uContactRect;
    #endif
    #if defined(CITY_DETAIL) || defined(COURT_TIMBER)
      uniform sampler2D uMaterialAtlas;
      vec3 paintedSurface(vec2 uv,vec2 quadrant){
        vec2 tile = 1.-abs(mod(uv,2.)-1.);
        return texture2D(uMaterialAtlas,quadrant*.5+(.003+tile*.994)*.5).rgb;
      }
      float density(vec3 tone){return dot(tone,vec3(.299,.587,.114));}
    #endif
    #ifdef CITY_JOINERY
      uniform sampler2D uWindowAtlas;
      uniform float uApartmentWindow;
    #endif
    #if defined(COURT_EARTH) || defined(HILL_CUN)
      uniform sampler2D uSurvey;
      uniform sampler2D uStreets;
      uniform vec4 uTownRect;
    #endif
    #ifdef COURT_EARTH
      uniform sampler2D uLaneEarth;
      uniform sampler2D uCountry;
      uniform vec4 uCountryRect;
    #endif
    #ifdef HILL_CUN
      uniform sampler2D uHillTam;
    #endif
    #ifdef LANE_SHADOW
      uniform sampler2D uLaneShadow;
      uniform mat4 uLaneLight;
      uniform vec2 uShadowTexel;
      float shadowAt(vec2 uv,float receiver){
        vec4 packedDepth=texture2D(uLaneShadow,uv);
        float depth=dot(packedDepth,vec4(1./16777216.,1./65536.,1./256.,1.)*(255./256.));
        return step(depth,receiver);
      }
      // 对深度比较的结果作二次 B 样条插值，瓦檐和窗棂投影不再逐格跳变。
      vec3 shadowWeights(float d){
        return vec3(.5*(.5-d)*(.5-d),.75-d*d,.5*(.5+d)*(.5+d));
      }
      float shadowRow(vec2 at,float receiver,vec3 weights){
        vec2 dx=vec2(uShadowTexel.x,0.);
        return dot(weights,vec3(shadowAt(at-dx,receiver),shadowAt(at,receiver),shadowAt(at+dx,receiver)));
      }
      float streetShade(vec3 world,float viewDepth){
        float nearSet=min(length(world.xz-vec2(-218.,36.)),length(world.xz-vec2(-62.,80.)));
        float strength=(1.-smoothstep(34.,53.,nearSet))*(1.-smoothstep(110.,230.,viewDepth));
        if(strength<=0.) return 0.;
        vec3 uvz=(uLaneLight*vec4(world,1.)).xyz*.5+.5;
        float receiver=uvz.z-.0013;
        vec2 pixel=uvz.xy/uShadowTexel;
        vec2 at=(floor(pixel)+.5)*uShadowTexel;
        vec2 d=fract(pixel)-.5, dy=vec2(0.,uShadowTexel.y);
        vec3 weights=shadowWeights(d.x);
        return strength*dot(shadowWeights(d.y),vec3(shadowRow(at-dy,receiver,weights),
            shadowRow(at,receiver,weights),shadowRow(at+dy,receiver,weights)));
      }
    #endif
    uniform vec3 uFog, uInk, uPaper, uLight, uCam;
    uniform float uStreetLight, uFovRatio;
    #if defined(ARCHITECTURE_AO) && !defined(CITY_DETAIL)
      uniform vec2 uPavilionMist;
    #endif
    uniform float uNear, uFar, uTone, uRim, uCun, uFoot; uniform vec2 uFade;
    uniform float uSnow, uSnowLine, uSpring, uAutumn, uRain;
    #ifdef CITY_DETAIL
      varying vec3 vCityPosition;
      varying vec3 vCityNormal;
      #ifdef CITY_JOINERY
        varying vec4 vCityPane;
      #endif
      float cityLine(float p, float width) {
        float aa = min(.27, fwidth(p));
        return 1. - smoothstep(width, width + aa + .007, abs(fract(p) - .5));
      }
    #endif
    varying vec3 vN; varying vec3 vW; varying float vD; varying vec3 vC;
    void main(){
      float near = 1.0;
      if(outsideCity(vW.xz)) discard;
      float vSpan = vD * uFovRatio;
      if(uFade.y > .5){                                   // 镜头穿过时，屋舍化入宣纸
        near = smoothstep(uFade.x, uFade.y, distance(vW, uCam));
        // A one-pixel screen door keeps close roof tiles from dissolving in large blocks.
        if(near <= fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715))))) discard;
      }
      vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n;
      if(uCun > .5){
        // 石分三面：在陡坡处用定向微岭噪声轻折法线，临江陡岩增强折面对比，化解圆润 DEM 土包感
        float facetA = vnoise(vW.xz * .095 + vec2(3.1, 7.4)) - .5;
        float facetB = vnoise(vW.xz * .095 + vec2(11.7, 2.3)) - .5;
        float flank = smoothstep(.08, .48, length(n.xz)) * smoothstep(2.2, 10., vW.y);
        float cliffFacet = smoothstep(.38, .78, length(n.xz)) * smoothstep(1.2, 7.5, vW.y);
        n = normalize(n + vec3(facetA, 0., facetB) * (.36 * flank + .24 * cliffFacet));
      }
      float d = dot(n, normalize(uLight)) * .5 + .5;
      // 山体受天光漫射，背阴陡坡不压成死黑块面。
      d = mix(d, .58 + .30 * clamp(n.y, 0., 1.), .46 * uCun);
      #if defined(ARCHITECTURE_AO) && defined(LANDMARK_BOUNCE)
        // 近中景建筑受天空漫射与台基/重檐地面反光补亮，远景总览保持焦墨画眼对比。
        float closeBounce = 1. - smoothstep(135., 240., vD);
        float skyFill = .5 + .5 * n.y;
        float groundBounce = smoothstep(-.15, .85, -n.y);
        float wallBounce = (1. - abs(n.y)) * (.5 + .5 * dot(n, normalize(vec3(-uLight.x, .35, -uLight.z))));
        float indirect = mix(.36, .62, skyFill) * .52 + groundBounce * .34 + wallBounce * .24;
        d = mix(d, max(d, indirect * (.72 + .28 * vSky)), closeBounce);
      #endif
      float blot = fbm(vW.xz * .32 + vW.y * .45) * .28 + fbm(vW.xy * 1.8 + vW.z) * .1;
      float hatch = sin((vW.x + vW.z) * 2.6 + vW.y * 3.5 + fbm(vW.xz * .7) * 7.0) * .5 + .5;
      float t = d + (blot - .17) - smoothstep(.72, 1., hatch) * .1 * (1. - d);
      // 墨分五色柔阶过渡（焦、浓、重、淡、清）
      float soft = .09 + .10 * uCun;
      float lv = smoothstep(.24, .24 + soft, t) + smoothstep(.42, .42 + soft, t)
               + smoothstep(.60, .60 + soft, t) + smoothstep(.78, .78 + soft, t);
      float tone = mix(.16, .93, lv / 4.0);
      #if defined(ARCHITECTURE_AO) && defined(LANDMARK_BOUNCE)
        tone -= (1. - smoothstep(0., 9., vW.y)) * mix(.09, .035, closeBounce);
      #else
        tone -= (1. - smoothstep(0., 9., vW.y)) * .09;
      #endif
      tone = clamp(mix(clamp(tone, 0., 1.), 1., uTone), 0., 1.);
      tone = mix(1., tone, .18 + .82 * near);

      if(uCun > .5){                                      // 短皴顺坡分组，近景退让主楼，远处只余山势
        vec2 p = vW.xz;
        float closeCalm = smoothstep(65., 165., vSpan);
        float grade = length(n.xz);
        vec2 downhill = n.xz / max(grade, .02);
        float steep = smoothstep(.12,.72,grade);
        float rise = smoothstep(1.2,6.,vW.y);
        float nearHill = (1.-smoothstep(145.,540.,vSpan)) * (.28 + .72 * closeCalm);
        float wash = fbm(p*.053);
        float body = smoothstep(.27,.69,wash);
        tone -= steep*(.032+.085*body)*(.48+.52*rise)*(.30+.70*closeCalm);
        // Slopes turned from the light take a darker wash, so each spur and gully reads as 山势.
        float turned = 1.-smoothstep(.34,.70,d);
        // Dry-brush gaps break the shaded flank into separate strokes instead of one long band.
        turned *= .38+.62*smoothstep(.30,.62,vnoise(p*.09+downhill*1.7));
        tone -= steep*turned*(.048+.042*body)*(.55+.45*rise)*(.28+.72*closeCalm);
        if(nearHill > .001){
          // Sample ahead and behind each point instead of drawing unbroken periodic lines.
          vec2 q = p*.19+vec2(vW.y*.025);
          vec2 reach = downhill*.69;
          float trail = (vnoise(q-reach)+2.*vnoise(q)+vnoise(q+reach))*.25;
          float group = smoothstep(.31,.65,fbm(p*.082+vec2(14.,7.)));
          float brush = group*smoothstep(.42,.74,trail);
          float lift = smoothstep(.58,.88,d)*(1.-body);
          tone += nearHill*steep*rise*(.16*lift-.14*brush-.04*body);
        }
        // 近景窄视角下背山让出纸气，避免满幅陡坡压暗主建筑。
        tone = mix(tone, max(tone, .68 + .14 * body), (1. - closeCalm) * .62);
        // From the overview heights a hill reads by its mass: the body above the foot takes a
        // broad wash, deeper on the steep flanks, so 龟蛇二山 hold against the pale city.
        float farHill = smoothstep(125.,450.,vSpan);
        float mass = smoothstep(1.2,7.,vW.y);
        tone -= farHill*mass*(.19+.23*steep+.08*body);
        tone = clamp(tone+(fbm(p*.027)-.5)*.15,0.,1.);
      }
      #ifdef TIDAL_STONE
        // Wicking breaks the damp edge above the water plane (world y = 0) and rises slightly in misty rain.
        float tideMark = (.28 + .14 * uRain) + .31 * vnoise(vW.xz * 1.65);
        float damp = 1. - smoothstep(tideMark - .19, tideMark + .24, vW.y);
        float closeStone = 1. - smoothstep(135., 310., vD);
        // Exposed bedding follows the same slant across adjacent slabs and breaks at dry patches.
        vec2 bedding = vec2(dot(vW.xz, vec2(.43, -.90)), dot(vW.xz, vec2(.90, .43)));
        float broken = vnoise(bedding * vec2(.54, 1.1));
        float seam = abs(fract(bedding.y * .80 + vW.y * .95 + .34 * broken) - .5);
        float vein = (1. - smoothstep(.022, .125, seam)) * smoothstep(.39, .74, broken);
        tone *= 1. - closeStone * (.42 * damp + .35 * vein);
      #endif
      if(uRim > .5){                                      // 廓：侧影处落墨，代替硬描边
        float rim = pow(1.0 - abs(dot(n, normalize(uCam - vW))), 1.9);
        tone = mix(tone, .05, clamp(rim, 0., 1.) * .40);
      }
      if(uFoot > .5){                                     // 山脚化入云气，只虚下缘
        tone = mix(mix(1., tone, .42), tone, smoothstep(.4, 7.5, vW.y));
      }

      vec3 col = kmMix(uPaper, uInk, 1. - tone);
      #if defined(PACKED_EARTH) && !defined(WALK_WEAR)
        // 山径只有踩实的土色与雨渍，不铺设城里的条石。
        float grit=vnoise(vW.xz*13.4);
        float mud=vnoise(vW.xz*1.67+grit*.15);
        float track=1.-smoothstep(38.,125.,vSpan);
        col+=track*(.083*(mud-.5)+.068*(grit-.5)-.10*uRain*mud);
      #endif
      #ifdef WALK_WEAR
        // 石面与巷道共用沿路坐标，接缝随弯道转向。石阶、门前铺石保留已建模的真缝。
        float pavingNear = 1.-smoothstep(48.,155.,vSpan);
        float side = abs(vWalkUV.x);
        float grain = vnoise(vW.xz*2.15);
        float speck = vnoise(vW.xz*14.8);
        float stain = vnoise(vW.xz*.49 + grain*.16);
        float margin = smoothstep(.45,.99,side+.21*(grain-.5));
        float hollow = smoothstep(.52,.79,stain+.15*(speck-.5));
        float polish = (1.-smoothstep(.12,.79,side))*(.38+.62*grain);
        float stone = .044*polish + .084*(grain-.5) + .039*(speck-.5);
        stone -= .069*hollow + margin*(.07+.067*grain);
        #if defined(PAVED_RIBBON) || defined(CORE_SLABS)
          float scratch = vnoise(vWalkUV*vec2(37.,2.6)+.36*grain);
          stone += .05*(scratch-.5) + .039*(vnoise(vWalkUV*vec2(10.,.37))-.5);
        #endif
        #ifdef CORE_SLABS
          // 错缝条石，一侧积墨，一侧露浅边。接近像素宽度时逐渐收掉石缝，免得远看像格纸。
          #ifdef PACKED_EARTH
            // 老里巷的两列踏石时隐时现，土埂在路肩打断石缝。
            float course = vWalkUV.x+1. + .052*(stain-.5);
          #else
            float course = (vWalkUV.x*.5+.5)*3. + .026*(stain-.5);
          #endif
          float lane = floor(course);
          float along = vWalkUV.y*.88 + .52*mod(lane,2.) + .32*hash(vec2(lane,3.));
          vec2 grid = vec2(course,along)+.014*(speck-.5);
          vec2 aa = clamp(fwidth(vec2(course,vWalkUV.y*.88)),.003,.5);
          vec2 seam = fract(grid+.5)-.5;
          vec2 clear = 1.-smoothstep(.11,.39,aa);
          vec2 joint = clear*(1.-smoothstep(vec2(.004),vec2(.017,.024)+.53*aa,abs(seam)));
          vec2 lip = clear*(1.-smoothstep(vec2(.005),vec2(.027,.037)+.50*aa,abs(seam-vec2(.025,.034))));
          float slab = hash(floor(grid)+19.);
          float split = .42+.58*smoothstep(.12,.80,.67*grain+.33*speck);
          float tooling = (.098*max(lip.x,lip.y)-.22*max(joint.x,joint.y))*split;
          float courseTone = .105*(slab-.5)*min(clear.x,clear.y)+tooling;
          #ifdef PACKED_EARTH
            float exposed = smoothstep(.19,.65,.59*stain+.32*grain+.09*speck)*(1.-margin);
            stone += (.078+courseTone)*exposed-.048*margin;
          #else
            float curb = smoothstep(.81,.84,side);
            stone += courseTone*(1.-curb);
            stone += curb*(.055-.14*smoothstep(.9,.98,side))-.11*exp(-78.*abs(side-.84));
          #endif
        #endif
        vec3 paving = mix(col,vec3(.63,.66,.64),.26+.16*margin) + stone;
        paving = mix(paving,vec3(.49,.55,.54),uRain*(.19+.45*hollow));
        paving += uRain*polish*vec3(.10,.12,.13);
        col = mix(col,paving,pavingNear);
      #endif
      #ifdef COURT_EARTH
        float marginFade = surveyMargin(vW.xz);
        col = mix(col, plainWash(uFog,vW.xz), marginFade);
        // 市域栅格的四通道为相对起伏、水体、林地与农田。近景三镇保持原有的精细地表。
        if (uPedestal > .5) {
          vec2 p = vW.xz;
          vec2 coord = (p-uCountryRect.xy)/uCountryRect.zw;
          vec4 land = texture2D(uCountry,coord);
          float paperEdge = 1. - smoothstep(.5,.95,cityEdge(p));
          float brush = fbm(p*.028);
          col = mix(col, vec3(.49,.54,.49), paperEdge*(.1+.25*brush));
          if (dot(land,vec4(1.)) > .002) {
            // 平畴沿田埂交错留白，远景只留大块干湿浓淡。
            vec2 lines = vec2(dot(p,vec2(.026,.010)),dot(p,vec2(-.007,.032))) + fbm(p*.005)*2.;
            vec2 gap = abs(fract(lines)-.5);
            float cell = hash(floor(lines));
            float bund = 1.-smoothstep(.01,.035+min(.16,fwidth(lines.x)),min(gap.x,gap.y));
            vec3 stubble = mix(vec3(.84,.78,.61),vec3(.62,.60,.46),cell);
            col = mix(col,stubble,sqrt(land.a)*(.42+.33*brush+.24*bund));
            // 用高程差引导披麻皴，背光和林冠洇为一体。
            vec2 ds = vec2(10.)/uCountryRect.zw;
            vec2 slope = vec2(texture2D(uCountry,coord-vec2(ds.x,0.)).r-texture2D(uCountry,coord+vec2(ds.x,0.)).r,
                              texture2D(uCountry,coord-vec2(0.,ds.y)).r-texture2D(uCountry,coord+vec2(0.,ds.y)).r);
            vec3 face = normalize(vec3(slope.x*8.,1.,slope.y*8.));
            float light = dot(face,normalize(uLight));
            float rock = smoothstep(.01,.32,land.r);
            float split = fbm(vec2(.12*p.x-.065*p.y,.019*p.y)+brush*2.);
            vec3 ridge = mix(vec3(.33,.40,.40),vec3(.89,.86,.75),smoothstep(-.4,1.,light));
            col = mix(col,ridge*(.84+.29*split),rock*.92);
            float grove = smoothstep(.02,.83,land.b);
            vec3 trees = mix(vec3(.29,.36,.31), vec3(.62,.62,.43), .32+.68*light);
            trees = mix(trees,vec3(.63,.41,.23),uAutumn*(.3+.56*brush));
            trees += uSpring*vec3(.054,.082,.02);
            col = mix(col,trees,grove*(.55+.28*brush+.17*split));
            // 湿岸、浅滩与湖心沿实测水线逐层加深。水波留出横白。
            float water = smoothstep(.10,.74,land.g);
            float shore = 1.-smoothstep(.0,.25,abs(land.g-.29));
            float swell = fbm(p*vec2(.012,.085) + .45*brush);
            vec3 lakeWash = mix(vec3(.68,.78,.77),vec3(.42,.59,.65),.28+.55*brush+.26*land.g);
            lakeWash += .14*smoothstep(.52,.74,swell)+.1*(swell-.45);
            col = mix(col,lakeWash,water*.73);
            col = mix(col,vec3(.26,.38,.40),shore*(.25+.40*brush));
          }
        }
        // 微地形台地轻柔坡面晕染：三镇低地岗垄隆起处赋予淡暖赭/青灰层次，俯瞰可见地势高下。
        float microSlope = smoothstep(.02, .16, length(n.xz)) * smoothstep(.78, 1.35, vW.y) * (1. - marginFade);
        if (microSlope > .001) {
          float sunSide = dot(n, normalize(uLight)) * .5 + .5;
          vec3 microWash = mix(vec3(.61, .64, .62), vec3(.78, .74, .66), sunSide);
          col = mix(col, microWash, microSlope * .20 * (1. - smoothstep(420., 1100., vSpan)));
        }
        // 郊野覆被：城外空地铺淡青灰陂塘与水墨田埂，消掉大块无交代的死白，近测绘边与入雾处收笔。
        float countryVis = (1. - marginFade) * (1. - smoothstep(180., 920., vSpan));
        if (countryVis > .001) {
          vec2 cUv = (vW.xz - uContactRect.xy) / uContactRect.zw;
          float inRect = step(0., cUv.x) * step(cUv.x, 1.) * step(0., cUv.y) * step(cUv.y, 1.);
          float built = inRect * max(texture2D(uContact, cUv).r, smoothstep(.06, .34, texture2D(uTown, cUv).r));
          float openLand = (1. - built) * countryVis;
          if (openLand > .01) {
            float marsh = smoothstep(.46, .74, fbm(vW.xz * .013 + vec2(2.1, 6.4)));
            float soilPatch = smoothstep(.48, .76, fbm(vW.xz * .019 + vec2(8.3, 1.9)));
            col = mix(col, mix(uFog, vec3(.63, .69, .67), .36), openLand * marsh * .26);
            col = mix(col, mix(uFog, vec3(.74, .71, .62), .34), openLand * soilPatch * (1. - marsh) * .22);
            float fields = smoothstep(.46, .70, fbm(vW.xz * .011 + vec2(4.7, 9.2))) * smoothstep(340., 560., length(vW.xz));
            if (fields > .01 && vSpan < 760.) {
              vec2 warp = vec2(fbm(vW.xz * .012), fbm(vW.xz * .012 + vec2(5.3, 2.9))) * 2.3;
              vec2 pGrid = vec2(dot(vW.xz, vec2(.036, .015)), dot(vW.xz, vec2(-.013, .046))) + warp;
              vec2 aa = clamp(fwidth(pGrid), .008, .25);
              float bundX = 1. - smoothstep(.010, .024 + aa.x, abs(fract(pGrid.x) - .5));
              float bundY = 1. - smoothstep(.010, .024 + aa.y, abs(fract(pGrid.y) - .5));
              float dry = smoothstep(.38, .76, vnoise(vW.xz * .22));
              float bund = max(bundX, bundY * .65) * dry * fields * smoothstep(90., 180., vSpan) * (1. - smoothstep(360., 760., vSpan));
              col = mix(col, vec3(.46, .50, .48), openLand * bund * .12);
            }
            float pond = smoothstep(.65, .82, fbm(vW.xz * .017 + vec2(11.4, 3.7))) * marsh;
            col = mix(col, mix(uFog, vec3(.55, .64, .63), .26), openLand * pond * .14);
          }
        }
        float toLane=min(length(vW.xz-vec2(-215.,39.)),length(vW.xz-vec2(-65.,81.)));
        float earthMix=(1.-smoothstep(39.,68.,toLane))*(1.-smoothstep(100.,170.,vD));
        if(earthMix>.001){
          vec2 field=vW.xz*.15;
          vec3 soil=texture2D(uLaneEarth,field).rgb;
          float pooled=fbm(vW.xz*.13);
          float damp=smoothstep(.40,.71,pooled+.22*(vnoise(vW.xz*.78)-.5));
          soil=mix(soil,soil*vec3(.79,.82,.86),damp);
          // 路肩土色留白，靠近时只在低洼处积一点冷色和断续的干笔。
          float value=dot(soil,vec3(.26,.59,.15));
          soil=mix(value*uPaper,soil,.60);
          vec3 clay=uPaper*mix(vec3(.78,.77,.73),vec3(.91,.91,.88),pooled);
          col=mix(col,soil*.68+clay*.32,earthMix*(.49+.21*pooled));
          float verge=earthMix*(1.-smoothstep(19.,62.,vD));
          float silt=vnoise(vW.xz*vec2(1.7,3.9)+pooled);
          float fleck=vnoise(vW.xz*vec2(7.4,22.)+silt);
          float cool=smoothstep(.36,.81,.52*damp+.39*silt+.09*fleck);
          col=mix(col,vec3(.51,.55,.52),verge*cool*(.19+.19*uRain));
          col+=verge*(.043*(silt-.5)+.049*(fleck-.5)-.096*smoothstep(.73,.89,fleck)*cool);
        }
      #endif
      #ifdef GROUND_CONTACT
        vec2 uv = (vW.xz-uContactRect.xy)/uContactRect.zw;
        float field = texture2D(uContact,uv).r;
        float nearContact = 1.-smoothstep(220.,720.,vSpan);
        float foot = field * nearContact * smoothstep(.08,.32,n.y) * (1.-.6*uMassing);
        // 屋基按真实首层包围盒与转角烘焙。近看用浅墨托住墙脚，远景沿用原有城镇明度。
        float doorstep = 1.-smoothstep(29.,81.,vSpan);
        foot += doorstep*smoothstep(.02,.36,field)*(.26+.10*vnoise(vW.xz*2.7))*smoothstep(.32,.86,n.y);
        col = mix(col,mix(vec3(.46,.43,.36),vec3(.26,.34,.275),uCun),foot);
        #ifdef COURT_EARTH
          // From the overview the built-up towns lie as one pale ink wash over the paper.
          // A deep mip of the same footprint field blurs each house into its town.
          float townView = smoothstep(260.,720.,vSpan);
          if (townView > .001) {
            // Outside the surveyed rectangle the clamped edge texels would smear into long bands.
            float inField = step(0.,uv.x)*step(uv.x,1.)*step(0.,uv.y)*step(uv.y,1.);
            float town = inField*smoothstep(.07,.42,texture2D(uTown,uv).r);
            float grain = .82+.36*fbm(vW.xz*.011);
            col = mix(col,vec3(.56,.57,.52),townView*town*.62*grain*(1.-.6*uMassing));
          }
        #endif
      #endif
      #ifdef HILL_CUN
        // 主曲率/坡向流场对齐 Tonal Art Maps（披麻皴 + 斧劈皴 + 苔点 + 山脊焦墨），近景退让主建筑。
        {
          float grade = length(n.xz);
          float steep = smoothstep(.08, .58, grade);
          float rise = smoothstep(2.0, 10.5, vW.y);
          float cunVis = 1. - smoothstep(420., 1060., vSpan);
          if (cunVis > .001) {
            float closeSoft = .42 + .58 * smoothstep(55., 155., vSpan);
            float flowLen = length(vHillFlow.xy);
            vec2 flow = flowLen > .1 ? vHillFlow.xy / flowLen : (grade > .02 ? n.xz / grade : vec2(0., 1.));
            vec2 perp = vec2(-flow.y, flow.x);
            vec2 warp = (vec2(fbm(vW.xz * .045), fbm(vW.xz * .045 + vec2(9.3, 4.1))) - .5) * .38;
            // 沿等高切向与顺坡流向构建局部坐标系采样 TAM，笔触顺山势流下
            vec2 flowUV = vec2(dot(vW.xz, perp) * .042, dot(vW.xz, flow) * .034 - vW.y * .065) + warp;
            vec2 worldUV = vec2((vW.x + vW.z) * .036, vW.y * .092) + warp;
            vec3 tam = mix(texture2D(uHillTam, worldUV).rgb, texture2D(uHillTam, flowUV).rgb, smoothstep(.05, .32, grade));
            float shade = clamp((1. - d) * .84 + steep * .34, 0., 1.);
            float steepRock = smoothstep(.38, .78, grade) * smoothstep(1.2, 7.5, vW.y);
            float bundle = smoothstep(.33, .74, fbm(vW.xz * .058 + vec2(4.2, 1.7)));
            float lightCun = tam.r * smoothstep(.10, .48, shade) * (.15 + .85 * bundle);
            float heavyCun = tam.g * smoothstep(.42 - .14 * steepRock, .82 - .10 * steepRock, shade) * (.22 + .78 * bundle);
            float cunStroke = max(lightCun * .74, heavyCun * (.98 + .26 * steepRock)) * steep * (.42 + .58 * rise);
            float rockEdge = steepRock * smoothstep(.34, .76, vnoise(vW.xz * .26 + vec2(vW.y * .15, 2.3))) * (1. - smoothstep(.58, .88, d));
            float mossBand = smoothstep(.36, .74, fbm(vW.xz * .082 + vec2(12.3, 5.8)));
            float mossDot = tam.b * smoothstep(.30, .74, rise) * (.18 + .82 * mossBand) * (.20 + .80 * steep);
            float rim = pow(1. - abs(dot(n, normalize(uCam - vW))), 2.0);
            float dryRim = smoothstep(.24, .68, vnoise(vW.xz * .17));
            float ridgeCore = clamp(vHillFlow.z, 0., 1.) * smoothstep(.24, .68, vnoise(vW.xz * .13 + vec2(5., 9.)));
            float ridgeInk = (rim * dryRim * .75 + ridgeCore * .78 + rockEdge * .36) * smoothstep(.14, .52, rise);
            float sunLift = smoothstep(.56, .89, d) * (1. - cunStroke) * rise * .22;
            col = mix(col, uFog, sunLift);
            float inkLoad = clamp(cunStroke * .92 + mossDot * .82 + ridgeInk * .70, 0., .92) * closeSoft * cunVis * smoothstep(.55, 2.5, vW.y);
            col = kmMix(col, vec3(.11, .15, .14), inkLoad);
          }
        }
      #endif
      if(uCun > .5) col = mix(uFog * .948, col, smoothstep(.74, 2.65, vW.y));
      #if defined(COURT_EARTH) || defined(HILL_CUN)
        // 同一组地理纹理跨过平原、山脚和台地，路心留绢，路边积墨。密度随视距收放。
        vec2 townUV = (vW.xz-uTownRect.xy)/uTownRect.zw;
        vec2 border = min(townUV,1.-townUV);
        float survey = smoothstep(.005,.083,min(border.x,border.y));
        if (survey > .001) {
          vec2 p = vW.xz;
          float close = 1.-smoothstep(60.,174.,vSpan);
          float grain = vnoise(p*.72);
          float pools = fbm(p*.055 + .22*grain);
          vec2 wicking = vec2(pools-.5, vnoise(p*.08)-.5);
          vec4 land = texture2D(uSurvey,townUV+wicking*6./uTownRect.zw);
          vec3 road = texture2D(uStreets,townUV).rgb;
          float upland = smoothstep(.85,4.8,vW.y);
          float waterEdge = smoothstep(.06,.42,land.a);
          float moss = smoothstep(.29,.78,pools+.18*(grain-.5));
          float canopy = clamp(land.g*(.85+.32*moss) + .32*waterEdge + .26*upland,0.,1.);
          // 留出引桥与三处精细步行街的原有铺装，远处街坊收成深浅两层浅赭。
          float detail = 1.-smoothstep(80.,320.,vSpan);
          float inner = min(length((p-vec2(-62.,-4.))*.011),min(
            length((p-vec2(-264.,-20.))*.009),length((p-vec2(-67.,-286.))*.009)));
          float streetVis = survey*mix(.24,1.,smoothstep(.55,1.2,inner))*(1.-.85*close);
          float blocks = land.b * (1.-waterEdge) * (1.-upland);
          float wash = .055+.10*pools+.07*(1.-land.r);
          col = mix(col, vec3(.61,.56,.46), blocks*survey*wash*(1.-.7*detail));
          col = mix(col, vec3(.26,.29,.28), blocks*streetVis*road.b*.59);
          vec3 leaf = mix(vec3(.28,.39,.35),vec3(.63,.65,.47),.30+.46*land.r+.2*pools);
          leaf = mix(leaf,vec3(.67,.40,.21),uAutumn*(.34+.51*pools));
          leaf += uSpring*vec3(.068,.06,.012);
          float leafInk = canopy*(.35+.25*moss+.10*grain+.12*(1.-land.r));
          col = mix(col,leaf,survey*leafInk*(1.-.28*close));
          float brush = smoothstep(.35,.69,grain*.38+pools*.62);
          col *= 1. - survey*(.12*canopy*brush+.10*max(0.,.5-land.r));
          streetVis *= (1.-.66*waterEdge)*(1.-smoothstep(.15,.6,length(n.xz)));
          float edge = max(0.,road.r-road.g*.65);
          col = mix(col,vec3(.35,.33,.28),edge*streetVis*(.46+.20*pools));
          col = mix(col,mix(vec3(.87,.81,.67),uFog,.53+.26*grain),streetVis*road.g*.91);
        }
      #endif
      #ifdef LOW_FOLIAGE
        // 叶丛以不同方向的干湿笔触点染，近地和轮廓处收淡，避免透出几何切边。
        vec2 twigs = vW.xz*vec2(6.8,7.1) + vW.y*vec2(1.3,7.8);
        float speckle = vnoise(vW.xy*vec2(17.,27.)+vW.z*vec2(-9.,7.));
        float dab = .51*vnoise(twigs)+.26*speckle+.23*vnoise(vW.zy*8.+vW.x*vec2(.7,-5.2));
        float lip = max(0.,dot(n,normalize(uCam-vW)));
        float leafCover = smoothstep(.15,.81,lip*.24+.29*n.y+2.0*(dab-.42))
          *smoothstep(.0,.60,lip)*smoothstep(.01,.80,n.y);
        float head = smoothstep(.16,1.10,.19*n.y+.10*n.z+.66*dab+.40*(speckle-.5)+.1*vnoise(vW.xz*.65));
        vec3 shrub = mix(vec3(.21,.26,.23),vec3(.66,.69,.52),head);
        shrub += .3*(speckle-.5)+.055*uSpring+.32*(uTone-.25);
        shrub = mix(shrub,vec3(.6,.36,.18),uAutumn*(.3+.52*dab));
        col = mix(shrub,uPaper,.15*smoothstep(115.,320.,vSpan));
      #endif
      #ifdef ARCHITECTURE_AO
        #ifdef LANDMARK_BOUNCE
          col *= mix(mix(.62, .72, closeBounce), 1., vSky);
        #else
          col *= mix(.62, 1., vSky);
        #endif
        #ifdef BRIDGE_PAINT
          // Near the observer the bridge picks up the broken colour of the surrounding print.
          float bridgeNear = 1.-smoothstep(24.,68.,vD);
          if (bridgeNear>.001) {
            vec2 surfaceUV = vW.xz + vW.y*vec2(.63,1.19);
            float fleck = vnoise(surfaceUV*7.8)-.5;
            float exposure = smoothstep(.42,.91,vSky);
            float wash = exposure*(.25+.75*smoothstep(.35,.72,vnoise(surfaceUV*.86)));
            col = mix(col, vec3(.82,.79,.68), bridgeNear*.058*wash);
            col *= 1.+bridgeNear*.075*fleck;
          }
        #endif
        #ifdef ARCHITECTURE_SHADOW
          float sheltered = 1. - smoothstep(.40, .83, vSky);
          float underside = smoothstep(.10, .85, -n.y);
          #ifdef LANDMARK_BOUNCE
            col = mix(col, uInk, clamp(uArchShadow * mix(1.16, .72, closeBounce) * sheltered * (.70 + .30 * underside), 0., mix(.92, .62, closeBounce)));
          #else
            col = mix(col, uInk, clamp(uArchShadow * 1.16 * sheltered * (.70 + .30 * underside), 0., .92));
          #endif
        #endif
        #ifdef LANDMARK_BOUNCE
          if (closeBounce > .001) {
            vec3 viewDir = normalize(uCam - vW);
            vec3 lightDir = normalize(uLight);
            float ndv = abs(dot(n, viewDir));
            float fresnel = pow(1. - ndv, 2.2);
            float shadeMask = 1. - smoothstep(.38, .82, dot(n, lightDir) * .5 + .5);
            float eaveUp = smoothstep(-.10, .85, -n.y);
            // 1. 台基与重檐暖色漫反射回光（浅石与金瓦向上反光）
            vec3 warmBounce = vec3(.78, .71, .58);
            float bounceAmt = (eaveUp * .26 + shadeMask * (1. - abs(n.y)) * .19) * (1. - .35 * uRain) * closeBounce;
            col = mix(col, max(col, col * .58 + warmBounce * .42), bounceAmt);
            // 2. 天光与江雾菲涅尔掠射反射（拉开暗部转折与体面）
            vec3 skyReflect = mix(uFog, vec3(.86, .84, .76), .35);
            float rimRefl = fresnel * (.12 + .15 * smoothstep(.20, .85, vSky)) * (1. - .25 * uRain) * closeBounce;
            col = mix(col, skyReflect, rimRefl);
            // 3. 琉璃瓦、彩漆与铜饰柔和镜面高光
            vec3 halfVec = normalize(lightDir + viewDir);
            float spec = pow(max(0., dot(n, halfVec)), 18.) * smoothstep(.22, .80, vSky) * (1. - max(uSnow, uRain) * .6);
            col = mix(col, vec3(.93, .87, .74), spec * uArchReflect * closeBounce);
          }
        #endif
        #ifdef BUILDING_WASH
          float nearWash = 1.-smoothstep(145.,305.,vSpan);
          if (nearWash>.001) col = mix(col,buildingWash(col,vSky),nearWash);
        #endif
        #ifndef CITY_DETAIL
          if (uCun < .5) {
            float sunFace = smoothstep(.74, .98, dot(n, normalize(uLight)) * .5 + .5);
            float grazing = 1. - abs(dot(n, normalize(uCam - vW)));
            float sunRim = sunFace * smoothstep(.35, .85, vSky) * smoothstep(.18, .78, grazing) * (1. - max(uSnow, uRain));
            col = mix(col, vec3(.78, .66, .48), sunRim * (.09 + .025 * uAutumn));
          }
        #endif
        #ifdef ARCHITECTURE_WASH
          float focusWash = 0.;
          if (uFocusStrength > 0.) {
            float radius = length(vFocusOffset);
            float t = clamp((radius - uFocusRange.x) / (uFocusRange.y - uFocusRange.x), 0., 1.);
            if (t > 0. && t < 1.) {
              // Break up the transition in world space while keeping both ends fixed.
              t += (vnoise(vW.xz * .047) - .5) * .88 * t * (1. - t);
            }
            focusWash = smoothstep(0., 1., t) * uFocusStrength;
          }
        #endif
        #ifdef CITY_DETAIL
          float focusDetail = 1. - focusWash;
          float cityNear = (1. - smoothstep(34., 105., distance(vW, uCam))) * focusDetail;
          #ifdef CITY_JOINERY
            // Broad apartment panes catch a shallow daylight reflection before the deeper room.
            bool paleApartment=focusDetail>.001 && uApartmentWindow>.5 && vD<175. && vCityPane.z>.01 && vCityPane.z<1.6 &&
              distance(vW.xz,vec2(-40.09,71.99))>=8.;
            if (paleApartment) {
              float facing=abs(dot(n,normalize(uCam-vW)));
              vec2 pane=vCityPane.xy;
              vec2 edge=min(pane,1.-pane);
              vec2 aa=clamp(fwidth(pane),.004,.16);
              float tone=hash(vec2(vCityPane.w,22.));
              float upper=smoothstep(.16,.92,pane.y);
              float light=.41+.17*upper+.06*tone+.07*(1.-facing);
              vec3 glass=mix(vec3(.31,.39,.38),vec3(.62,.66,.60),light);
              float hem=.61+.24*tone+.018*cos(pane.x*12.);
              float drawn=smoothstep(hem-.10,hem+.03,pane.y);
              float sideFold=smoothstep(.46,.84,abs(2.*pane.x-1.));
              float paper=.11+.45*drawn*step(.52,tone)+.24*sideFold*(1.-step(.40,tone));
              glass=mix(glass,mix(vec3(.57,.59,.54),vec3(.68,.66,.56),tone),paper);
              glass*=.90+.10*smoothstep(.025,.14,min(edge.x,edge.y));
              float sash=1.-smoothstep(.031,.042+aa.x,abs(pane.x-mix(.43,.55,tone)));
              float lintel=1.-smoothstep(.025,.044+aa.y,abs(pane.y-.67));
              float frame=max(1.-smoothstep(.024,.061+aa.x,edge.x),1.-smoothstep(.034,.064+aa.y,edge.y));
              float bars=max(frame*.66,max(sash*.63,lintel*.37));
              glass=mix(glass,vec3(.405,.445,.417)*(.91+.09*upper),bars);
              glass*=mix(.86,1.,vSky);
              float roomDetail=(1.-smoothstep(96.,175.,vD))*focusDetail;
              col=mix(col,glass,roomDetail*.94);
            } else
          #endif
          if (cityNear > .001) {
            vec3 localNormal = normalize(vCityNormal);
            float face = abs(localNormal.x) > abs(localNormal.z) ? vCityPosition.z : vCityPosition.x;
            float height = vCityPosition.y;
            float grain = fbm(vec2(face * .43, height * .31) + vW.xz * .039);
            #ifdef CITY_JOINERY
              if (vCityPane.z > .01) {
                vec2 pane = vCityPane.xy;
                float perimeter = min(min(pane.x, 1. - pane.x), min(pane.y, 1. - pane.y));
                float moulding = 1. - smoothstep(.045, .084, perimeter);
                float tall = smoothstep(2.3, 4., vCityPane.z);
                float variant = hash(vec2(vCityPane.w,16.));
                float sashCenter = mix(.42,.61,hash(vec2(vCityPane.w,17.)));
                float paneAA = clamp(fwidth(pane.x),.004,.052);
                float divider = (1.-smoothstep(.021,.026+paneAA,abs(pane.x-sashCenter)))*step(.16,variant);
                divider = max(divider,step(.74,variant)*(1.-smoothstep(.016,.022+paneAA,abs(pane.x-.28))));
                float transom = mix(1. - smoothstep(.020,.046,abs(pane.y - mix(.28,.48,variant))),
                  cityLine(pane.y * vCityPane.z * .57,.036),tall);
                float wood = max(moulding*.89, max(divider*.66, transom*.73));
                float fadedSky = smoothstep(.21,.96,pane.y);
                float reflection = vnoise(vec2(face*.65, height*.28)+vW.xz*.11);
                float paneTone = .12 + .43*fadedSky + .12*reflection + .07*grain;
                vec3 glass = mix(vec3(.18,.25,.23), vec3(.62,.64,.57), paneTone);
                float section=mod(vCityPane.w,4.);
                vec2 quadrant=vec2(mod(section,2.),floor(section*.5));
                vec3 eyeDir=normalize(uCam-vW);
                vec2 inset=clamp(pane+.065*vec2(dot(eyeDir,vec3(n.z,0.,-n.x)),eyeDir.y),.012,.988);
                vec3 inside=texture2D(uWindowAtlas,quadrant*.5+.005+.49*inset).rgb;
                float curtainLight=.46+.24*hash(vec2(vCityPane.w,4.))+.15*max(0.,dot(eyeDir,n));
                curtainLight*=1.-.80*smoothstep(12.,39.,vD);
                curtainLight*=1.-smoothstep(1.85,2.7,vCityPane.z);
                float recess=(.73+.27*smoothstep(.01,.11,perimeter))*(.88+.12*fadedSky);
                float hem = .76+.17*hash(vec2(vCityPane.w,13.)) + .017*sin(pane.x*23.);
                float gathered = .32-.19*pane.y+.04*sin(pane.y*7.);
                float curtain = 1.-smoothstep(gathered-.04,gathered+.07,mix(pane.x,1.-pane.x,step(.46,variant)));
                float blind = smoothstep(hem-.041,hem+.018,pane.y);
                float folds = .73+.19*sin(pane.x*37.+pane.y*2.7);
                vec3 lining = mix(vec3(.29,.36,.35),vec3(.59,.55,.44),hash(vec2(vCityPane.w,8.)));
                glass *= .79+.22*hash(vec2(vCityPane.w,2.));
                glass = mix(glass,glass*.57+lining*.52,(1.-step(.34,variant))*curtain*folds);
                glass = mix(glass,lining*.80,step(.65,variant)*blind*.88);
                // Reflection, half-blind and occupied light read differently at street distance.
                float occupied=smoothstep(.49,.78,variant);
                vec3 lamplit=mix(inside,vec3(density(inside)),.32)*vec3(1.01,.94,.83)*recess;
                glass = mix(glass,lamplit,curtainLight*occupied*.74);
                glass *= .75+.25*smoothstep(.04,.12,pane.y);
                float skyGlint=smoothstep(.25,.95,pane.y)*(.18+.20*variant);
                glass=mix(glass,vec3(.64,.69,.66),skyGlint*(1.-occupied*.72));
                // The street-facing room beside the arched entry has its own curtain and tea table.
                if (distance(vW.xz,vec2(-40.09,71.99))<8. && vCityPosition.x < -2.30 &&
                    vCityPosition.y<2.14 && vCityPosition.z>3.27) {
                  vec2 curtainUV=clamp(pane+.105*vec2(dot(eyeDir,vec3(n.z,0.,-n.x)),eyeDir.y),.025,.975);
                  vec3 room=texture2D(uWindowAtlas,vec2(.005,.505)+.49*curtainUV).rgb;
                  float light=(.54+.24*max(0.,dot(eyeDir,n)))*(.83+.17*fadedSky);
                  glass=mix(glass,room*vec3(.89,.88,.78)*recess,light);
                }
                glass *= .78 + .22*smoothstep(.01,.14,pane.y);
                vec3 trim = mix(vec3(.29,.26,.21), vec3(.71,.64,.51), .40 + .26*d + .14*grain);
                // Diffuse daylight through the street flat's glazing joins the drawn rooms across both floors.
                if (uApartmentWindow>.5 && distance(vW.xz,vec2(-40.09,71.99))<8.) {
                  float value=density(glass);
                  vec3 inkedRoom=mix(vec3(.32,.35,.32),vec3(.66,.65,.56),smoothstep(.13,.80,value));
                  glass=mix(glass,inkedRoom,.48);
                  // The three front openings already have modeled wooden mullions.
                  bool lowerFrame=vCityPosition.z>3.27 && vCityPosition.y<2.03 && vCityPosition.x>.29;
                  bool upperFrame=vCityPosition.z>2.55 && vCityPosition.z<2.62 &&
                    vCityPosition.y>3.01 && vCityPosition.y<4.08 && vCityPosition.x>2.26;
                  if (lowerFrame || upperFrame) wood=moulding*.76;
                }
                // 窗心留出一层浅花青天光，暗部只压在窗框、下槛和收进去的门下。
                float daylight = (.17+.29*fadedSky)*(.64+.36*reflection);
                glass = mix(glass,mix(vec3(.65,.68,.68),vec3(.89,.83,.71),variant),daylight);
                trim = mix(trim,vec3(.35,.25,.17),.29);
                vec3 sash = mix(glass, trim, wood) * mix(.88,1.,vSky);
                col = mix(col, sash, cityNear * .91);
              }
            #elif defined(CITY_TILE)
              vec2 roof = abs(localNormal.z) >= abs(localNormal.x) ? vCityPosition.xz : vCityPosition.zx;
              float slope = smoothstep(.18,.60,localNormal.y)*(1.-smoothstep(.94,1.,localNormal.y));
              vec3 clayWash=paintedSurface(roof*vec2(.26,.32),vec2(0.,0.));
              float underEave=smoothstep(1.48,2.85,abs(roof.y));
              float roofWash=mix(.28,.94,max(underEave,1.-smoothstep(.08,.65,dot(n,normalize(uLight)))));
              col *= 1.+cityNear*slope*roofWash*clamp((density(clayWash)-.32)*1.48,-.34,.43);
              float row = roof.y * 3.35;
              float column = roof.x * 3.15 + mod(floor(row),2.) * .16;
              float clay = vnoise(roof * 1.65 + vW.xz * .043);
              float tile = vnoise(vec2(floor(column),floor(row)) + vW.xz*.026);
              float channel = cityLine(column,.077) * mix(.29,1.,tile);
              float overlap = cityLine(row + .042*(clay-.5),.038);
              float relief = slope * roofWash * (.12*channel + .047*overlap + .085*tile);
              col *= 1. - cityNear * (.052 + relief + .12*(1.-clay));
              // 青瓦背光时仍有冷灰的反光，檐板按木纹方向留一道断续的亮边。
              float fascia = 1.-smoothstep(.05,.31,abs(localNormal.y));
              float wood = vnoise(vec2(face*.89,height*49.)+vec2(grain,clay*.39));
              float split = vnoise(vec2(face*6.7,height*3.1));
              float woodLine = cityLine(height*4.4+.045*(grain-.5),.024);
              vec3 soffit = mix(vec3(.39,.39,.37),vec3(.66,.59,.46),.42*split+.42*grain);
              soffit += .12*(wood-.5)-.15*woodLine*(.13+.87*split);
              col = mix(col,soffit,cityNear*fascia*.49);
              col = mix(col,vec3(.68,.72,.72),cityNear*slope*(.16+.16*clay));
            #else
              float upright = 1. - smoothstep(.18,.65,abs(localNormal.y));
              #ifdef CITY_BRICK
                vec2 stoneGrain = vec2(face+height*.41, height-face*.28);
                vec3 lime=paintedSurface(stoneGrain*vec2(.37,.39),vec2(1.,1.));
                // Exposed courses use the painted brick quadrant. Lime survives in broader patches.
                vec2 brickUV=vec2(face*.255,height*.35)+vW.xz*.012;
                vec3 fired=paintedSurface(brickUV,vec2(0.,1.));
                float exposed=.23+.53*smoothstep(.31,.66,grain);
                float weather=mix(.87+.34*density(lime),.74+.82*density(fired),exposed);
                col=mix(col,col*weather,cityNear*upright);
              #else
                vec3 wash=paintedSurface(vec2(face*.20,height*.22),vec2(1.,1.));
                col=mix(col,col*(.45+.82*density(wash)),cityNear*upright*.89);
              #endif
              float foot = (1.-smoothstep(.18,1.66,height)) * upright;
              float rain = vnoise(vec2(face * 1.85,height * .16) + vW.xz * .03);
              float stain = smoothstep(.24,.78,grain*.64+rain*.36);
              float dusty = vnoise(vec2(face,height)*5.1+vW.xz*.19);
              float shoe = 1.-smoothstep(.28,.60,height+.11*(rain-.5));
              float surface = .024 + .135*foot + (.085*stain + .046*dusty)*upright;
              #ifdef CITY_BRICK
                float bed = height * 7.65;
                float brick = face*3.15+mod(floor(bed+.5),2.)*.50;
                vec2 block = floor(vec2(brick,bed)+.5);
                float chipped = vnoise(block+vW.xz*.043);
                float runoff = smoothstep(.53,.85,rain) * smoothstep(1.28,2.43,height) *
                  (1.-smoothstep(2.78,3.38,height));
                surface += .11 * upright * runoff;
                float courses = cityLine(bed+.059*(dusty-.5),.042);
                float firing = vnoise(block+vec2(.11,.63)+vW.xz*.018);
                // Only the damp plinth, chips and turning edges need every mortar joint.
                float halfSpan=abs(localNormal.x)>abs(localNormal.z)?2.72:4.8;
                float turn=1.-smoothstep(.13,1.06,abs(halfSpan-abs(face)));
                float sunlit=smoothstep(-.30,.60,dot(n,normalize(uLight)));
                float paper=smoothstep(.32,.72,grain+.17*(rain-.5))*sunlit;
                float drawBrick=clamp(.04+.87*turn+.88*foot+.55*(1.-sunlit)+.19*(1.-paper),0.,1.);
                float glaze=smoothstep(.46,.75,grain+.13*(firing-.5));
                col*=1.+cityNear*upright*drawBrick*(.19*(firing-.44)+.038*(dusty-.52));
                col=mix(col,col*vec3(1.14,1.035,.937),cityNear*upright*glaze*.68);
                col=mix(col,vec3(.66,.645,.58),cityNear*upright*paper*.24*(1.-foot));
                float limecoat=smoothstep(.52,.76,grain*.6+.4*rain);
                col=mix(col,vec3(.67,.665,.601),cityNear*upright*(.095+.27*limecoat));
                // 墙角和溅水处露出成片青砖。砖色、破损和灰缝共用同一块砖的位置。
                float worn = 1.-smoothstep(.30,.51,.48*grain+.28*rain+.14*dusty+.10*chipped);
                worn *= drawBrick*(.30+.70*max(turn,foot));
                vec3 bare = vec3(.41,.44,.435)+.17*(firing-.5)+.06*(dusty-.5);
                col = mix(col,bare,cityNear*upright*worn*.71);
                float joints = cityLine(brick,.039);
                surface -= upright * (.11*courses+.081*joints) * (.30+.70*chipped)*(drawBrick+.63*worn);
              #else
                surface += upright * (.016 + .018*rain) * cityLine(height * 1.6,.034);
              #endif
              col *= 1. - cityNear * surface;
              col = mix(col,uInk,cityNear*(.085*foot+.14*shoe*upright));
            #endif
          }
        #endif
        #ifdef CITY_DETAIL
          // Middle distance: houses are washed, not modelled. Ink pools at the wall foot with a
          // ragged tide line, dry strokes run down walls and roof slopes, sunlit walls keep
          // flecks of bare paper, and each small quarter carries its own depth of ink.
          float cityMid = (1. - smoothstep(240., 430., vSpan)) * (1. - focusWash);
          if (cityMid > .001) {
            vec3 midNormal = normalize(vCityNormal);
            float midUp = 1. - smoothstep(.18, .65, abs(midNormal.y));
            float midH = vCityPosition.y;
            float midFace = abs(midNormal.x) > abs(midNormal.z) ? vCityPosition.z : vCityPosition.x;
            // One wall noise sets both the ragged tide line and the dry streaks.
            float wallNoise = vnoise(vec2(midFace * 1.3, midH * .17) + vW.xz * .03);
            float pool = (1. - smoothstep(.15, 1.35 + .95 * wallNoise, midH)) * midUp;
            float streak = smoothstep(.60, .86, wallNoise) * midUp;
            float roofSlope = smoothstep(.25, .60, midNormal.y) * (1. - smoothstep(.95, 1., midNormal.y));
            float dryRoof = 0.;
            if (roofSlope > .001) {
              vec2 slopeXZ = abs(midNormal.z) >= abs(midNormal.x) ? vCityPosition.xz : vCityPosition.zx;
              dryRoof = smoothstep(.52, .84, vnoise(vec2(slopeXZ.x * 2.9, slopeXZ.y * .45) + vW.xz * .03)) * roofSlope;
            }
            float quarter = vnoise(vW.xz * .085 + 11.) - .5;
            // Upper walls fade toward paper; the eave line itself stays dark under its own shadow.
            float upperWall = smoothstep(1.6, 4.2, midH) * midUp * (.45 + .55 * vSky);
            // Walls turned from the light take a second wash, so every corner reads as a brush edge.
            float shadeSide = (1. - smoothstep(-.25, .45, dot(n, normalize(uLight)))) * midUp;
            float load = .36 * pool + .18 * streak + .20 * dryRoof + .18 * quarter + .17 * shadeSide - .08 * upperWall;
            load *= 1.-.59*cityNear;
            col = load < 0.
              ? mix(col, uPaper, cityMid * clamp(-load, 0., .44))
              : kmMix(col, vec3(.19, .21, .20), cityMid * clamp(load, 0., .46));
          }
        #endif
        #ifdef ARCHITECTURE_WASH
          vec3 luminance = vec3(.24, .65, .11);
          float brightness = dot(col, luminance);
          vec3 neutralPaper = mix(uFog, vec3(dot(uFog, luminance)), .72);
          vec3 wash = mix(vec3(brightness), neutralPaper, .55);
          float distanceWash = uCityWash * smoothstep(86., 425., vSpan);
          #ifdef CITY_TILE
            float backdropWash = focusWash * .74;
          #else
            float backdropWash = focusWash * .89;
          #endif
          // Keep the distance wash and spend only the extra wash on paper colour.
          if (backdropWash > distanceWash) wash = mix(wash, uFog, 1. - distanceWash / backdropWash);
          col = mix(col, wash, max(distanceWash, backdropWash));
          // Far quarters are painted rather than modelled: a dab of roof ink over walls
          // that sink into the paper, feet lost in mist, and drifting cloud bands that
          // leave whole blocks unpainted so the three towns read as clusters, not a grid.
          float farCity = smoothstep(mix(200., 260., uFocusStrength), mix(520., 680., uFocusStrength), vSpan);
          float mistField = fbm(vW.xz * .0045 + vec2(1.9, 6.3));
          float mistCoord = (vW.x * .62 + vW.z * .78) * .0055 + mistField * 1.65;
          float mistBand = smoothstep(.52, .90, .5 + .5 * sin(mistCoord)) * (.45 + .55 * mistField);
          if (farCity > .001) {
            float blot = fbm(vW.xz * .05 + vec2(vW.y * .2));
            float roofFace = smoothstep(.35, .75, n.y);
            float shaded = 1. - smoothstep(-.2, .6, dot(n, normalize(uLight)));
            // 制图综合：墙面沉入城镇纸墨底色，同团块屋顶聚成连片淡墨瓦面并带云气断隔
            vec3 farInk = vec3(.18, .21, .20);
            vec3 townGround = mix(uFog, vec3(.60, .61, .56), .46);
            vec3 roofInk = kmMix(townGround, farInk, .56 - .26 * blot);
            vec3 wallWash = kmMix(townGround, farInk, .04 + .08 * blot + .16 * shaded);
            vec3 painted = mix(wallWash, roofInk, roofFace);
            painted = mix(painted, townGround, (1. - smoothstep(0., 1.6, vCityPosition.y)) * .72);
            float cloud = smoothstep(.50, .68, fbm(vW.xz * .010 + vec2(3.7, 1.3)));
            painted = mix(painted, townGround, cloud * .78);
            painted = mix(painted, mix(townGround, uFog * .965, .52), mistBand * .68);
            col = mix(col, painted, farCity);
          }
          // 制图综合：画心之外不再逐栋着墨。按屋址取低频噪声，相邻的人家落入同一团块，
          // 团块只留一层屋面墨与极淡墙基，团块之间的房舍沉入地面纸色，留出透气留白。
          float massing = uMassing * max(focusWash, farCity * step(-9e3, vHouse.x));
          if (massing > .001) {
            float cluster = fbm(vHouse * .018 + vec2(5.1, 2.7));
            float inMass = .32+.68*smoothstep(.34, .56, cluster);
            float roofFace = smoothstep(.32, .74, n.y);
            vec3 massInk = vec3(.23, .25, .24);
            vec3 gap = mix(uFog, vec3(.60, .61, .56), .38);
            float sideShade = 1.-smoothstep(-.54,.48,dot(n,normalize(uLight)));
            vec3 mass = mix(kmMix(gap, massInk, .09+.20*sideShade), kmMix(gap, massInk, .64), roofFace);
            mass = mix(mass, gap, (1. - smoothstep(.3, 2.2, vCityPosition.y)) * .68);
            vec3 massWash = mix(gap, mass, inMass);
            massWash = mix(massWash, uFog * .965, mistBand * .41 * smoothstep(.05, .55, massing));
            col = mix(col, massWash, massing);
          }
        #endif
      #endif
      #ifdef COURT_TIMBER
        float face=abs(n.x)>abs(n.z)?vW.z:vW.x;
        vec3 grain=paintedSurface(vec2(face*.57,vW.y*.52),vec2(1.,0.));
        col *= mix(1.,.63+density(grain)*1.50,1.-smoothstep(23.,62.,vD));
      #endif
      #ifdef LANE_SHADOW
        if (uStreetLight>.001) {
          float nearby=min(length(vW.xz-vec2(-218.,36.)),length(vW.xz-vec2(-62.,80.)));
          float foreground=uStreetLight*(1.-smoothstep(33.,64.,nearby))*(1.-smoothstep(38.,105.,vD));
          float inkLoad=1.-smoothstep(.22,.75,dot(col,vec3(.29,.58,.13)));
          #ifdef CITY_DETAIL
            col*=mix(vec3(1.),vec3(.93,.95,.96),inkLoad*foreground);
          #else
            col*=mix(vec3(1.),vec3(.78,.82,.85),inkLoad*foreground);
          #endif
          float receiving=smoothstep(.07,.45,dot(n,normalize(uLight)));
          float shadow=receiving*streetShade(vW+n*.13,vD)*uStreetLight;
          col *= mix(vec3(1.),vec3(.63,.69,.75),shadow);
          col *= 1.+foreground*(1.-shadow)*max(0.,dot(n,normalize(uLight)))*vec3(.055,.028,-.019);
        }
      #endif
      #if defined(CITY_BRICK) || defined(CITY_WALL)
        // 石灰水刷过的墙身反光，墙脚随旧砖和雨脚退回灰墨。每栋的水痕从本地墙面起笔。
        float closeWall=(1.-smoothstep(52.,155.,vSpan))*(1.-focusWash);
        if (closeWall>.001) {
          vec3 wallN=normalize(vCityNormal);
          float wall=1.-smoothstep(.20,.70,abs(wallN.y));
          float side=abs(wallN.x)>abs(wallN.z)?vCityPosition.z:vCityPosition.x;
          float h=vCityPosition.y, seed=hash(floor(vHouse*2.));
          vec2 wallUV=vec2(side,h)+seed*21.;
          float bloom=vnoise(wallUV*vec2(.87,.64));
          float trail=vnoise(wallUV*vec2(4.8,.57));
          float bristle=vnoise(wallUV*vec2(18.,1.2));
          float tide=h-(.13+.41*bloom+.17*trail+.055*bristle);
          float wick=smoothstep(-.06,.28,tide);
          float limePatch=smoothstep(.27,.71,.62*bloom+.28*trail+.10*bristle);
          float sun=smoothstep(-.49,.62,dot(n,normalize(uLight)));
          vec3 lime=mix(vec3(.78,.80,.79),vec3(.97,.94,.85),.54*sun+.24*seed+.20*limePatch);
          #ifdef CITY_BRICK
            // 以江汉关和水塔之间的老汉口为中心，连排砖屋中穿插水洗赭红。只染砖身，保留石门框。
            const vec2 oldPort=vec2(${((AT.customs.x+AT.watertower.x)*.5).toFixed(2)},${((AT.customs.z+AT.watertower.z)*.5).toFixed(2)});
            float kiln=(1.-smoothstep(58.,119.,distance(vHouse,oldPort)))*smoothstep(.21,.59,seed);
            vec3 redClay=col*vec3(1.26,.89,.77)+vec3(.04,.012,.009)*(trail-.5);
            col=mix(col,redClay,closeWall*wall*kiln*(.81-.32*limePatch)*(.42+.58*wick));
            float coat=.20+.25*limePatch+.065*seed;
            coat*=1.-.63*kiln;
          #else
            float coat=.14+.16*limePatch;
          #endif
          col=mix(col,lime,closeWall*wall*coat*(.35+.65*wick)*(.82+.18*vSky));
          col*=1.-closeWall*wall*(1.-wick)*(.055+.12*trail+.16*uRain);
        }
      #endif
      #ifdef RIDGE_CLOUD
        // 露出的山腹用减色水墨，山腰云断留白，山脚让平原或后层山色透出。
        float ridgeCover = smoothstep(.04, .62, vRidge.x) * smoothstep(65., 180., vD);
        float ridgeCloud = smoothstep(.38, .76, vnoise(vW.xz * .0038 + vec2(2.4, 8.1)))
          * (1. - smoothstep(.18, .44, abs(vRidge.x - .32)));
        col = mix(col, uFog, .18 + .36 * (1. - ridgeCover) + ridgeCloud * .28);
        float edge = 1. - smoothstep(.006, .018 + min(.09, fwidth(vRidge.y)), abs(vRidge.y));
        float dry = smoothstep(.27, .72, vnoise(vW.xz * .055));
        col = kmMix(col, uInk, .34 * edge * dry * smoothstep(.12, .52, vRidge.x));
      #endif
      #ifdef SHORE_WASH
        col = washShore(col,vW.xz,(vW.xz-uRect.xy)/uRect.zw,uFog,uShoreView);
      #endif
      if (uCun > .5 && uSpring + uAutumn > .001) {
        vec3 hillTint = mix(vec3(1.), vec3(.98, 1.02, .97), uSpring * .18) * mix(vec3(1.), vec3(1.04, .99, .92), uAutumn * .35);
        col = mix(col, min(col * hillTint, uFog * .995), smoothstep(2., 12., vW.y));
      }
      if (uSnow > .001) {
        float snowCover = uSnow * smoothstep(uSnowLine, uSnowLine + .20, clamp(n.y, 0., 1.) + (blot - .19) * .45);
        #ifdef WALK_WEAR
          snowCover *= 1. - .72 * smoothstep(.35, .92, abs(vWalkUV.x));
        #endif
        #ifdef TIDAL_STONE
          snowCover *= smoothstep(.12, .52, vW.y);
        #endif
        col = mix(col, uFog * .985, snowCover * .88);
      }
      float mist = mix(heightMist(vW, vD, uNear, uFar, uSnow, uRain), smoothstep(uNear, uFar, vD), smoothstep(.25, .75, uStreetLight));
      #if defined(ARCHITECTURE_AO) && !defined(CITY_DETAIL)
        // At eye height retain the lightest ink outline of the inhabited far shore.
        mist*=1.-.21*uStreetLight*smoothstep(95.,180.,vD)*(1.-smoothstep(315.,440.,vD));
        // 晴川阁背后的龟山塔座只隔一层山肩，按相对景深退墨，前景城门和江岸保持原色。
        mist=max(mist,uPavilionMist.y*smoothstep(0.,20.,vD-uPavilionMist.x));
      #endif
      col = mix(col, uFog, mist);
      #ifdef RIDGE_CLOUD
        gl_FragColor = vec4(col, ridgeCover);
      #elif defined(LOW_FOLIAGE)
        gl_FragColor = vec4(col, leafCover*(.55+.44*speckle));
      #else
        gl_FragColor = vec4(col, 1.);
      #endif
    }`;
  function inkMat(tone, dbl, tint, fade, o) {
    o = o || {};
    return new THREE.ShaderMaterial({
      vertexShader: inkVert, fragmentShader: inkFrag, side: dbl ? THREE.DoubleSide : THREE.FrontSide,
      extensions: { derivatives: true },
      uniforms: Object.assign({ uTone: { value: tone || 0 }, uFade: { value: new THREE.Vector2(fade ? fade[0] : 0, fade ? fade[1] : 0) },
          uRim: { value: o.rim ? 1 : 0 }, uCun: { value: o.cun ? 1 : 0 }, uFoot: { value: o.foot ? 1 : 0 } },
        fogU, camU, sharedInk, seasonU, pedestalU,
        tint ? { uInk: { value: new THREE.Color(tint[0]) }, uPaper: { value: new THREE.Color(tint[1]) } } : {})
    });
  }
  function lowFoliage(tone, tint) {
    const mat = inkMat(tone, false, tint);
    mat.defines.LOW_FOLIAGE = 1;
    mat.transparent = true;
    mat.depthWrite = false;
    return mat;
  }
  const M = {
    std:  inkMat(0),     land: inkMat(.60),   roof: inkMat(.06, true, ['#29332f', '#9ba49a']), pale: inkMat(.46),
    wall: inkMat(.32),   dbl:  inkMat(.08, true),
    hill: inkMat(.30, false, ['#7c8781', '#e7e2d6'], null, { cun: 1 }),
    bankStone: inkMat(.22, false, ['#72786e', '#c2c1aa']),
    bankGrass: inkMat(.20, false, ['#7e7b63', '#cbc5a8']),
    bankPath: inkMat(.36, false, ['#827d70', '#d6cfb8']),
    pine: inkMat(-.08, false, null, [12, 46]),
    sakura: inkMat(.60, false, ['#7f5a55', '#f0dcd6'])
  };
  for (const ground of [M.land, M.hill]) {
    ground.defines = { GROUND_CONTACT: 1 };
    Object.assign(ground.uniforms, contactU);
  }
  M.land.defines.COURT_EARTH=1;
  const townU = {uSurvey:{value:townMap}, uStreets:{value:paintStreets(townRoads, URBAN)},
    uTownRect:{value:new THREE.Vector4(URBAN.x,URBAN.z,URBAN.width*URBAN.step,URBAN.height*URBAN.step)}};
  Object.assign(M.land.uniforms, townU);
  Object.assign(M.hill.uniforms, townU);
  M.land.uniforms.uLaneEarth={value:laneEarth};
  M.land.uniforms.uCountry={value:countryMap};
  M.land.uniforms.uCountryRect={value:new THREE.Vector4(COUNTRYSIDE.x,COUNTRYSIDE.z,
    COUNTRYSIDE.width*COUNTRYSIDE.step, COUNTRYSIDE.height*COUNTRYSIDE.step)};
  M.hill.defines.HILL_CUN=1;
  M.hill.uniforms.uHillTam={value:hillTam};
  const lineMat  = new THREE.LineBasicMaterial({ color: 0x343d36, fog: true, transparent: true, opacity: .42 });
  const lineMat2 = new THREE.LineBasicMaterial({ color: 0x5a5851, fog: true, transparent: true, opacity: .10 });
  const lineSoft = new THREE.LineBasicMaterial({ color: 0x6b6960, fog: true, transparent: true, opacity: .6 });
  const brushMat = new THREE.MeshBasicMaterial({ color: 0x2a2924, fog: true, side: THREE.DoubleSide });

  // 毛笔勾线：两层略错位的描边，模拟笔锋飞白
  function ink(mesh, thresh, ma, mb, edgeScale = 1.006) {
    const eg = new THREE.EdgesGeometry(mesh.geometry, thresh || 28);
    const a = new THREE.LineSegments(eg, ma || lineMat);
    const b = new THREE.LineSegments(eg, mb || lineMat2);
    b.scale.setScalar(edgeScale); b.position.set(.04, .025, -.04);
    a.raycast = b.raycast = function () {};
    mesh.add(a, b);
    return mesh;
  }

  /* ═════════ 三、几何累加器：把上千个小构件并成一次绘制 ═════════ */
  const dummy = new THREE.Object3D();
  const UBOX = new THREE.BoxGeometry(1, 1, 1);
  const UCYL = new THREE.CylinderGeometry(1, 1, 1, 8);
  const UCONE = new THREE.ConeGeometry(1, 1, 6);
  const UP = new THREE.Vector3(0, 1, 0);
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  function Acc() { this.l = []; }
  Acc.prototype.push = function (g, m) {
    g = g.clone(); if (m) g.applyMatrix4(m);
    if (g.index) g = g.toNonIndexed();
    if (g.attributes.uv) g.deleteAttribute('uv');
    this.l.push(g); return this;
  };
  Acc.prototype.place = function (g, x, y, z, sx, sy, sz, ry) {
    dummy.position.set(x, y, z); dummy.rotation.set(0, ry || 0, 0); dummy.quaternion.setFromEuler(dummy.rotation);
    dummy.scale.set(sx, sy, sz); dummy.updateMatrix(); return this.push(g, dummy.matrix);
  };
  Acc.prototype.box = function (w, h, d, x, y, z, ry) { return this.place(UBOX, x, y, z, w, h, d, ry); };
  Acc.prototype.cyl = function (r, h, x, y, z) { return this.place(UCYL, x, y, z, r, h, r, 0); };
  Acc.prototype.cone = function (r, h, x, y, z, dir) {
    dummy.position.set(x, y, z); dummy.quaternion.setFromUnitVectors(UP, dir.clone().normalize()); dummy.scale.set(r, h, r);
    dummy.updateMatrix(); return this.push(UCONE, dummy.matrix);
  };
  Acc.prototype.beam = function (a, b, t) {
    dummy.position.copy(a).add(b).multiplyScalar(.5); dummy.scale.set(1, 1, 1); dummy.rotation.set(0, 0, 0);
    dummy.lookAt(b); dummy.scale.set(t, t, a.distanceTo(b)); dummy.updateMatrix(); return this.push(UBOX, dummy.matrix);
  };
  Acc.prototype.geo = function (g, x, y, z) {
    dummy.position.set(x, y, z); dummy.quaternion.identity(); dummy.scale.set(1, 1, 1);
    dummy.updateMatrix(); return this.push(g, dummy.matrix);
  };
  Acc.prototype.disc = function (r, t, x, y, z, ry) {
    dummy.position.set(x, y, z); dummy.scale.set(r, t, r);
    dummy.quaternion.setFromAxisAngle(UP, ry || 0).multiply(new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), Math.PI / 2));
    dummy.updateMatrix(); return this.push(UCYL, dummy.matrix);
  };
  Acc.prototype.mesh = function (mat, outline, thresh, ma, mb) {
    if (!this.l.length) return new THREE.Group();
    const m = new THREE.Mesh(BGU.mergeBufferGeometries(this.l, false), mat);
    return outline ? ink(m, thresh, ma, mb) : m;
  };

  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

  function ellipsoid(rx, ry, rz, x, y, z, mat, seg) {
    const g = new THREE.SphereGeometry(1, seg || 28, 18); g.scale(rx, ry, rz);
    const m = new THREE.Mesh(g, mat); m.position.set(x, y, z); return m;
  }
  function hullGeo(pts, depth) {
    const s = new THREE.Shape(); s.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const p = pts[i];
      if (p.length === 4) s.quadraticCurveTo(p[0], p[1], p[2], p[3]); else s.lineTo(p[0], p[1]);
    }
    const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: false, curveSegments: 8 });
    g.rotateX(-Math.PI / 2); return g;
  }
