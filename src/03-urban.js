  // 城区道路和地形共用黄鹤楼原点与等距投影。先解码为折线，绘路与街屋放样只取这一份坐标。
  async function unpackStreets(encoded) {
    const bytes = new Blob([decodeBase64(encoded)]).stream().pipeThrough(new DecompressionStream('deflate'));
    const view = new DataView(await new Response(bytes).arrayBuffer()), roads = [];
    for (let k = 0; k < view.byteLength;) {
      const flags = view.getUint16(k, true), count = view.getUint16(k+2, true);
      k += 4;
      if (flags > 7 || count < 2 || k + count*4 > view.byteLength) throw new Error('道路记录损坏');
      let x = 0, z = 0;
      const points = [];
      for (let i = 0; i < count; i++, k += 4) {
        x += view.getInt16(k, true) / 4;
        z += view.getInt16(k+2, true) / 4;
        points.push([x, z]);
      }
      roads.push({ rank: flags & 3, bridge: Boolean(flags & 4), points });
    }
    return roads;
  }

  function streetWidths() { return [1.15,1.72,2.55,3]; }
  function paintStreets(roads, grid) {
    // 地面纹理由道路边线、路心留白、沿街屋影三个通道合成。只在陆地表面取样，江湖上不铺路。
    const canvas = document.createElement('canvas');
    canvas.width = grid.width*4;
    canvas.height = grid.height*4;
    const ctx = canvas.getContext('2d', { alpha: false });
    const scale = 4/grid.step;
    ctx.setTransform(scale, 0, 0, scale, -grid.x*scale, -grid.z*scale);
    ctx.lineJoin = ctx.lineCap = 'round';
    const streetPens = streetWidths(), paths = streetPens.map(() => new Path2D());
    let seed = 420100;
    const random = () => (seed = (Math.imul(seed,1664525)+1013904223) >>> 0) / 4294967296;
    ctx.fillStyle = '#000099';
    for (const { points, rank, bridge } of roads) {
      const path = paths[rank];
      path.moveTo(...points[0]);
      for (let i = 1; i < points.length; i++) {
        const [x,z] = points[i-1], [u,v] = points[i];
        path.lineTo(u,v);
        if (bridge || rank === 3) continue;
        const length = Math.hypot(u-x,v-z), dx = (u-x)/length, dz = (v-z)/length;
        for (let d = 3; d < length-2; d += 4+random()*4) {
          const offset = (random() < .5 ? 1 : -1) * (streetPens[rank]+2+random()*3);
          ctx.setTransform(dx*scale,dz*scale,-dz*scale,dx*scale,
            (x+dx*d-dz*offset-grid.x)*scale, (z+dz*d+dx*offset-grid.z)*scale);
          ctx.fillRect(-1,-1,2+random()*3,1.5+random()*1.8);
        }
      }
    }
    ctx.setTransform(scale, 0, 0, scale, -grid.x*scale, -grid.z*scale);
    ctx.globalCompositeOperation = 'lighter';
    for (const [i,path] of paths.entries()) {
      ctx.strokeStyle = ['#7d0000','#ab0000','#d90000','#d90000'][i];
      ctx.lineWidth = streetPens[i]+1.15;
      ctx.stroke(path);
      ctx.strokeStyle = ['#008000','#00b000','#00ee00','#00ff00'][i];
      ctx.lineWidth = streetPens[i];
      ctx.stroke(path);
    }
    const map = new THREE.CanvasTexture(canvas);
    map.flipY = false;
    map.anisotropy = Math.min(4,renderer.capabilities.getMaxAnisotropy());
    app.cleanups.push(()=>map.dispose());
    return map;
  }

  function townCover(x,z) {
    const i = Math.floor((x-URBAN.x)/URBAN.step), j = Math.floor((z-URBAN.z)/URBAN.step);
    if (i < 0 || i >= URBAN.width || j < 0 || j >= URBAN.height) return null;
    const p = 4*(i+j*URBAN.width), bytes = townMap.image.data;
    return { trees: bytes[p+1]/255, built: bytes[p+2]/255, water: bytes[p+3]/255 };
  }

  // 用与画路相同的折线检查屋基、树丛和交叉口，街宽包含两侧的留白。
  function indexStreets(roads) {
    const bins = new Map(), cell = 24, segments = [], streetPens = streetWidths();
    const key = (x,z) => Math.floor(x/cell)+Math.floor(z/cell)*1024;
    for (const { rank, points, bridge } of roads) {
      for (let i = 1; i < points.length; i++) {
        const [x,z] = points[i-1], [u,v] = points[i];
        const length = Math.hypot(u-x,v-z), width = streetPens[rank];
        const road = { a:{x,z}, b:{x:u,z:v}, width, length, rank, bridge };
        if (!bridge && rank < 3 && length >= 10) segments.push(road);
        for (let a = Math.floor((Math.min(x,u)-8)/cell); a <= Math.floor((Math.max(x,u)+8)/cell); a++)
          for (let b = Math.floor((Math.min(z,v)-8)/cell); b <= Math.floor((Math.max(z,v)+8)/cell); b++) {
            const k = a+b*1024;
            if (!bins.has(k)) bins.set(k,[]);
            bins.get(k).push(road);
          }
      }
    }
    return { segments, at:(x,z) => bins.get(key(x,z)) ?? [] };
  }
  const streetIndex = indexStreets(townRoads);

  // 单次绘制中远景林冠。近处让给带树干、叶簇和投影的立体树，远处几笔并作一丛。
  function addTownGroves(points,traits) {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(points,3));
    geometry.setAttribute('traits',new THREE.Float32BufferAttribute(traits,2));
    const material = new THREE.ShaderMaterial({
      uniforms: { ...fogU,...seasonU,...camU,...pedestalU, uPixels:{value:1} },
      transparent:true, depthWrite:false,
      vertexShader: `
        ${pedestalClip}
        attribute vec2 traits;
        uniform float uNear,uFar,uPixels,uFovRatio;
        varying float vTone,vCover;
        void main(){
          vec3 centre = position + vec3(0.,traits.x*.42,0.);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(centre,1.);
          float d = gl_Position.w;
          vTone = traits.y;
          float mist = smoothstep(uNear,uFar,d);
          vCover = smoothstep(84.,225.,d*uFovRatio)*(1.-mist)*(1.-.70*mist);
          vCover *= 1.-smoothstep(970.,1950.,d*uFovRatio);
          if (vCover < .01 || outsideCity(position.xz)) gl_Position = vec4(2.,2.,2.,1.);
          gl_PointSize = clamp(traits.x*.5*projectionMatrix[1][1]*uPixels/max(d,1.),1.,56.);
        }`,
      fragmentShader: `
        ${NOISE}
        uniform float uSpring,uAutumn,uSnow;
        varying float vTone,vCover;
        void main(){
          vec2 p = 2.*gl_PointCoord-1.;
          p.x += .15*(vTone-.5)*p.y;
          float ink = vnoise(p*7.6+vTone*32.);
          float spread = vnoise(p*3.1-vTone*17.);
          float dry = vnoise(p*vec2(16.,23.)+vTone*54.);
          float edge = .31*(ink-.5)+.38*(spread-.5)+.19*(dry-.5);
          float trunk = (1.-smoothstep(.0,.108,abs(p.x)))*smoothstep(.0,.34,p.y)*(1.-smoothstep(.74,.94,p.y));
          float broad = length(vec2(p.x*1.09,(p.y+.21)*1.17));
          float pine = max(abs(p.x)*1.34-p.y*.44,abs(p.y+.2)*.98);
          float r = mix(broad,pine,smoothstep(.66,.79,vTone))+edge;
          float leaf = 1.-smoothstep(.67,.85,r);
          float shade = clamp(.46-.23*p.x-.37*p.y+.31*(spread-.5)+.18*(ink-.5),0.,1.);
          vec3 pigment = mix(vec3(.145,.21,.20),vec3(.60,.62,.49),shade);
          pigment += .12*(vTone-.35)+uSpring*vec3(.03,.07,.02);
          pigment = mix(pigment,vec3(.64,.36,.16),uAutumn*(.28+.59*vTone));
          pigment = mix(pigment,vec3(.88,.89,.87),uSnow*shade);
          pigment = mix(pigment,vec3(.23,.20,.16),trunk);
          gl_FragColor = vec4(pigment,vCover*max(trunk,leaf)*(.45+.20*ink+.32*dry));
        }`
    });
    const trees = new THREE.Points(geometry,material);
    trees.name = '三镇林带与湖岸柳丛';
    trees.raycast = () => {};
    trees.onBeforeRender = r => { material.uniforms.uPixels.value = r.getRenderTarget()?.height || r.domElement.height; };
    scene.add(trees);
    app.cleanups.push(()=>{geometry.dispose(); material.dispose();});
  }
