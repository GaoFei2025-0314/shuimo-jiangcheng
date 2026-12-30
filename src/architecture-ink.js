  // 三维地图专用的界画设色。色样是半透明底色，原有光照、遮蔽与投影仍参与明暗。
  // 成组用色，匾额、文字、桥梁专用涂装维持自身对比。
  const buildingWashes = new Map();
  function setBuildingWash(keys, colour, opacity, brush = 0) {
    const c = new THREE.Color(colour);
    const wash = new THREE.Vector4(c.r, c.g, c.b, opacity);
    for (const key of keys) buildingWashes.set(key, { uWash: { value: wash }, uBrush: { value: brush } });
  }
  const tileBrush = 1, screenBrush = 2, masonryBrush = 3, slateBrush = 4, glazedSheet = 5;
  setBuildingWash(['towerTile'], 0xe7d6b2, .58, glazedSheet);
  setBuildingWash(['towerRib'], 0xb78f5c, .63);
  setBuildingWash(['chuTile','redPantile'], 0xdb9b76, .56, tileBrush);
  setBuildingWash(['qcSlate','blueTile','glaze','cityRoof'], 0xa5b5b0, .58, tileBrush);
  setBuildingWash(['roofGold','bronze','qcGilt'], 0xe7c68d, .54);
  setBuildingWash(['towerRed','qcRed','vermilion','chuLacquer','oldOchre'], 0xdb9470, .66);
  setBuildingWash(['timber','qcWood'], 0x925b45, .50);
  setBuildingWash(['qcPaint'], 0x91aaa2, .52);
  setBuildingWash(['patina'], 0x98afa9, .53, tileBrush);
  setBuildingWash(['shadow','qcScreen'], 0xe1d6b9, .78, screenBrush);
  setBuildingWash(['jhWindow','wtGlass','deepGlass','tvGlass'], 0xa4b4b7, .54);
  setBuildingWash(['ink','cobalt'], 0x737d83, .45, slateBrush);
  setBuildingWash(['gateScreen'], 0xc2b497, .69, screenBrush);
  setBuildingWash(['plaster','cityWall','enamelWhite','jhTrim'], 0xfaf3de, .49);
  setBuildingWash(['stone','granite','paleGranite','jhGranite','wtStone','cityBrick'], 0xe6dfcd, .40, masonryBrush);
  setBuildingWash(['firedBrick','wtBrick','wtTrim','brownAshlar'], 0xd7a889, .43, masonryBrush);

  // 黄鹤楼的筒瓦和滴水单独钩赭线。铁门关与归元寺的窗洞、百叶复用了墨色底板。
  function washKey(name, key) {
    if (name === 'tower' && key === 'roofGold') return 'towerRib';
    return key === 'plaqueInk' && (name === 'tiemen' || name === 'guiyuan') ? 'gateScreen' : key;
  }

  // 落笔用模型局部坐标。重复的瓦坡、槅扇随构件转动，远处细线按屏幕像素宽度收笔。
  const washVaryings = `
    varying vec3 vBrushPoint, vBrushNormal;
  `;
  const washVertex = `
    vBrushPoint = position;
    vBrushNormal = normal;
  `;
  const buildingWashShader = washVaryings + `
    uniform vec4 uWash;
    uniform float uBrush;
    float washSeed(vec2 p) {
      vec3 q = fract(p.xyx * vec3(.1031,.1030,.0973));
      q += dot(q,q.yzx+33.33);
      return fract((q.x+q.y)*q.z);
    }
    float washNoise(vec2 p) {
      vec2 i = floor(p), f = fract(p);
      f *= f*(3.-2.*f);
      return mix(mix(washSeed(i), washSeed(i+vec2(1.,0.)), f.x),
                 mix(washSeed(i+vec2(0.,1.)), washSeed(i+1.), f.x), f.y);
    }
    float brushLine(float coord, float stroke, float footprint) {
      float d = abs(fract(coord+.5)-.5);
      return (1.-smoothstep(stroke,stroke+.55*footprint,d))
           * (1.-smoothstep(.22,.62,footprint));
    }
    vec3 buildingWash(vec3 surface, float sky) {
      vec3 p = vBrushPoint;
      vec3 n = normalize(vBrushNormal);
      vec2 plane = abs(n.x)>abs(n.z) ? p.zy : p.xy;
      if (abs(n.y)>.77) plane = p.xz;
      float pool = washNoise(plane*.81);
      float grain = washNoise(plane*vec2(5.2,2.9)+pool);
      float drag = washNoise(plane*vec2(2.9,.28)+.15*grain);
      float pigment = .085*(pool-.5)+.062*(grain-.5)+.053*(drag-.5);
      float l = dot(surface,vec3(.26,.62,.12));
      float light = .14*(sky-.58)+.14*(l-.5);
      vec3 underpaint = uWash.rgb + light;
      float opacity = uWash.a;
      if (uBrush==${glazedSheet}.) {
        // 黄鹤楼的筒瓦已逐垄建在屋面上，翘角处随曲面收束。只染釉色，避免第二组直线穿过瓦垄。
        vec2 glaze = vec2(p.x*.86,p.z*1.18+p.y*.42);
        float amber = washNoise(glaze+.24*pool);
        float patina = washNoise(glaze*4.65+.12*grain);
        pigment += .087*(amber-.5)+.063*(patina-.5)-.12*(1.-smoothstep(.08,.65,n.y));
      } else if (uBrush==${tileBrush}. || uBrush==${slateBrush}.) {
        // 顺主坡勾瓦垄。相邻的一细线、一留白让瓦背圆起，飞檐处留出模型自身的脊饰。
        vec2 roof = abs(n.z)>=abs(n.x) ? p.xz : p.zx;
        float column = roof.x*2.65 + .067*pool;
        float width = fwidth(column);
        float wet = brushLine(column,.064,width);
        float dry = brushLine(column-.24,.070,width);
        float sweep = washNoise(vec2(roof.x*2.65,roof.y*.42)+pool*.16);
        float body = smoothstep(.16,.68,n.y);
        pigment += body*((.115*dry-.18*wet)*(.27+.71*grain)+.10*(sweep-.5));
        if (uBrush==${slateBrush}.) {
          // 净瓦与木栏同用墨色，只给朝天的坡面铺花青。
          float pitch = body*(1.-smoothstep(.972,.998,n.y));
          underpaint += vec3(.23,.23,.22)*pitch;
          opacity += .21*pitch;
        } else underpaint -= .13*(1.-body);
      } else if (uBrush==${screenBrush}.) {
        // 柱后是透亮的内厅。槅心淡染，下裙积墨，廊柱和真实窗棂在前面切出深线。
        float upright = 1.-smoothstep(.12,.54,abs(n.y));
        float stile = plane.x*1.32;
        float mullion = brushLine(stile,.032,fwidth(stile));
        float panel = washNoise(vec2(floor(stile),p.y*.47));
        float glow = smoothstep(.16,.82,panel+.20*(drag-.5));
        underpaint += vec3(.08,.085,.095)*(glow-.5);
        pigment += .08*(sky-.45) - .14*mullion*upright - .16*(1.-upright);
      } else if (uBrush==${masonryBrush}.) {
        // 石面只在局部露出错缝，余处由浅墨连成整面。
        vec2 courses = plane*vec2(.76,1.94);
        vec2 size = fwidth(courses);
        courses.x += mod(floor(courses.y),2.)*.5;
        float joint = max(brushLine(courses.x,.009,size.x),brushLine(courses.y,.02,size.y));
        pigment += .045*(washSeed(floor(courses))-.5) - .095*joint*smoothstep(.34,.82,pool);
      }
      return clamp(mix(surface,underpaint,opacity)+pigment,0.,1.);
    }
  `;
