  const vegetationWind = `
    uniform float uTime;
    uniform vec2 uWindDirection;
    vec2 windAt(vec2 root) {
      vec2 downwind = uWindDirection;
      vec2 across = vec2(-downwind.y, downwind.x);
      float travel = dot(root, downwind);
      float broad = sin(uTime * 1.32 - travel * .067 + .48 * sin(dot(root, across) * .042));
      float fine = sin(uTime * 2.41 - travel * .15 + dot(root, across) * .046);
      return downwind * (.23 + .67 * broad + .15 * fine) + across * (.23 * fine);
    }`;

  /* ── 地标场地：岸线、前庭与坡阶 ── */
  const landmarkGrounds = {
    xingyin: { bridges: [], paths: [], shade: [] },
    museum: { paths: [], lines: [], shade: [] },
    tower: { paths: [], steps: [], shade: [] },
    guiyuan: { paths: [], shade: [] },
    qintai: { shade: [] }
  };
  function buildLandmarkGrounds() {
    const inkFog='col = mix(col, uFog, mist);';
    const grassColor=`
      vec3 grassColor(vec3 ink, vec3 paper, float tone, float washHeight) {
        float patches = fbm(vW.xz * .51 + vec2(7.4, 2.1));
        return mix(uFog * .937, mix(ink, paper, clamp(tone + (patches - .51) * .26, 0., 1.)),
          smoothstep(.742, .867, washHeight));
      }
    `;
    const stone = inkMat(.30, false, ['#8b826d', '#d9cbb4']);
    const curb = inkMat(.20, false, ['#777362', '#c5b8a2']);
    const terrace = inkMat(.43, false, ['#857b66', '#e2d5bd']);
    const lakesideGrass = inkMat(.27, false, ['#7a7b61', '#b0ad91']);
    const shoreGrass = lakesideGrass.clone();
    shoreGrass.uniforms = lakesideGrass.uniforms;
    shoreGrass.vertexShader='attribute float wetEdge; varying float vWetEdge;\n'+shoreGrass.vertexShader.replace(
      'vW = w.xyz;', 'vWetEdge = wetEdge; vW = w.xyz;');
    shoreGrass.fragmentShader='varying float vWetEdge;\n'+shoreGrass.fragmentShader
      .replace('void main(){', `${grassColor} void main(){`)
      .replace(inkFog, `col = grassColor(uInk, uPaper, tone, vW.y + .12 * vWetEdge); ${inkFog}`);
    const tuftShape = new THREE.IcosahedronGeometry(1,0);
    const hillsideStone = inkMat(.26, false, ['#777562', '#c3b7a0']);
    const landHeightAt = p => plantingSurface(p.x,p.z) ?? LAND_Y;
    const local = (site,x,y,z) => site.localToWorld(V(x,y,z));
    const plan = (site,x,z) => local(site,x,0,z);
    for (const site of [xingyin,museum,tower]) site.updateMatrixWorld(true);

    function surface(name, group, material, key, geometry) {
      const mesh = new THREE.Mesh(geometry,material);
      mesh.name = name;
      mesh.userData.landscapeSurface = { group, name, material: key };
      scene.add(mesh);
      return mesh;
    }
    function faces(name, group, material, key, points, indices) {
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position',new THREE.Float32BufferAttribute(points.flatMap(p=>p.toArray()),3));
      geometry.setIndex(indices);
      geometry.computeVertexNormals();
      return surface(name,group,material,key,geometry);
    }
    function section(a,b,center,width) {
      const dx = b.x-a.x, dz = b.z-a.z, h = width/(2*Math.hypot(dx,dz));
      return [V(center.x-dz*h,center.y,center.z+dx*h),
              V(center.x+dz*h,center.y,center.z-dx*h)];
    }
    function ribbon(name, group, material, key, rows, padding) {
      const points = rows.flatMap(([a,b])=>[a,b]);
      const indices = [];
      for (let i=2;i<points.length;i+=2) indices.push(i-2,i,i-1,i-1,i,i+1);
      if (padding) {
        const n = points.length;
        points.push(...points.map(p=>V(p.x,padding(p),p.z)));
        for (const start of [0,1]) {
          for (let i=start;i<n-2;i+=2) {
            const wall = [i,i+2,n+i+2,i,n+i+2,n+i];
            indices.push(...(start ? wall : wall.reverse()));
          }
        }
        indices.push(0,1,n+1,0,n+1,n,n-2,2*n-2,2*n-1,n-2,2*n-1,n-1);
      }
      return faces(name,group,material,key,points,indices);
    }
    function pathRecord(place, rows, name) {
      const points = rows.map(([a,b])=>a.clone().lerp(b,.5));
      place.paths.push(points);
      for (let i=1;i<points.length;i++)
        cityGround.streets.push({a:points[i-1],b:points[i],width:rows[i][0].distanceTo(rows[i][1]),name});
      return points;
    }
    function nearestShore(p) {
      let nearest, distance = Infinity;
      for (let i=1;i<LAKE.length;i++) {
        const [ax,az] = LAKE[i-1], [bx,bz] = LAKE[i];
        const dx = bx-ax, dz = bz-az, length2 = dx*dx+dz*dz;
        if (length2 < 1e-9) continue;
        const t = THREE.MathUtils.clamp(((p.x-ax)*dx+(p.z-az)*dz)/length2,0,1);
        const q = V(ax+t*dx,LAND_Y,az+t*dz), d = p.distanceToSquared(q);
        if (d < distance) { nearest=q; distance=d; }
      }
      return nearest;
    }

    const mouths = [];
    function shoreX(z) {
      const near = xingyin.position.x-8;
      let closest = Infinity;
      for (let i=1;i<LAKE.length;i++) {
        const [ax,az]=LAKE[i-1], [bx,bz]=LAKE[i];
        if ((az>z)===(bz>z)) continue;
        const x=ax+(bx-ax)*(z-az)/(bz-az);
        if (Math.abs(x-near)<Math.abs(closest-near)) closest=x;
      }
      return Number.isFinite(closest) ? closest : nearestShore(V(near,LAND_Y,z)).x;
    }
    const lakesideWalk = z => V(shoreX(z)-4.75-.22*Math.sin((z+174)*.18),LAND_Y+.14,z);

    // Coordinates of the model's last two deck stations, in its local X/Y/Z frame.
    function connectFootbridges() {
      for (const [name,start,end,width,landingLift] of [
        ['荷风桥',[-.49,1.05,31.45],[-.65,.91,35.7],3.58,[.020,.043,.020,.004]],
        ['落羽桥',[-16.08,1.01,-21.55],[-21.55,.90,-26.48],2.93,[.032,.066,.027,.006]]
      ]) {
        const previous = local(xingyin,...start), tip = local(xingyin,...end);
        const bank = nearestShore(tip);
        const inward = V(bank.x-tip.x,0,bank.z-tip.z).normalize();
        const tangent = V(tip.x-previous.x,0,tip.z-previous.z).normalize();
        const throat = tip.clone().addScaledVector(tangent,.52).addScaledVector(inward,.46);
        throat.y = tip.y + .035;
        const lip = bank.clone().addScaledVector(inward,-.48); lip.y = LAND_Y+.075;
        const land = bank.clone().addScaledVector(inward,1.82);
        land.y = landHeightAt(land)+.129;
        const walk = lakesideWalk(land.z+(name==='荷风桥' ? .9 : -.9));
        walk.x+=.37;
        walk.y-=.011;
        const controls = [tip,throat,lip,land,walk];
        const nodes = new THREE.CatmullRomCurve3(controls).getPoints(12);
        // Grade only the four intermediate stations that cross the grass lip.
        for (const [i,lift] of landingLift.entries()) nodes[i+4].y+=lift;
        const endRow = section(previous,tip,tip,width*xingyin.scale.x);
        const rows = [endRow,...nodes.slice(1).map((p,i)=>section(nodes[i],nodes[Math.min(i+2,nodes.length-1)],p,
          THREE.MathUtils.lerp(width*xingyin.scale.x,1.51,Math.sin((i+1)/12*Math.PI*.72))))];
        ribbon(name+' · 贴岸石质登陆台','东湖听涛',curb,'BankStone',rows.slice(0,10),
          p=>onLand(p.x,p.z) ? landHeightAt(p)-.12 : -.18);
        const bankPath=ribbon(name+' · 岸上步径','东湖听涛',stone,'Path',rows.slice(9));
        pathRecord(landmarkGrounds.xingyin,rows);
        landmarkGrounds.xingyin.bridges.push({name,endFace:[endRow[0],tip,endRow[1]],land});
        mouths.push({tip,bank,bankPath});
        landmarkGrounds.xingyin.shade.push(walk.clone().add(V(-4.0,0,2.1)));
      }
    }
    connectFootbridges();
    function plantLakeBank() {
      const wetBank=inkMat(.21,false,['#79765f','#a7a78b']);
      const toeStone=inkMat(.23,false,['#867d65','#b5b19b']);
      function shoreWindMaterial(material, strength) {
        material.uniforms = { ...material.uniforms, ...weatherU, uWindStrength: { value: strength } };
        material.vertexShader = vegetationWind + `
          attribute vec4 stemWind;
          uniform float uWindStrength;
        ` + material.vertexShader.replace('vec4 w = modelMatrix * local;', `
          vec4 w = modelMatrix * local;
          vec2 root = (modelMatrix * vec4(stemWind.x, 0., stemWind.y, 1.)).xz;
          vec2 gust = windAt(root);
          float flex = .70 * uWindStrength * stemWind.w * stemWind.z * stemWind.z;
          w.xz += flex * gust;
          w.y -= flex * .12 * dot(gust, gust);
        `);
        material.userData.windVegetation = true;
        return material;
      }
      const grassInk = shoreWindMaterial(inkMat(.27, true, ['#6d7865', '#aeb49b']), .55);
      const reedInk = shoreWindMaterial(inkMat(.25, true, ['#536b59','#88977b']), .67);
      const middle = (mouths[0].bank.z+mouths[1].bank.z)/2;
      const margin = Math.abs(mouths[0].bank.z-mouths[1].bank.z)/2+10.5;
      const lane=scene.children.find(node=>node.userData.lakeGreenway)?.geometry.attributes.position;
      function meetGreenway(p,tail) {
        if (!lane || tail>=5.8) return;
        let closest, distance=Infinity;
        for (let i=0;i<lane.count;i++) {
          const j=(i+1)%lane.count, az=lane.getZ(i), bz=lane.getZ(j);
          if ((az>p.z)===(bz>p.z)) continue;
          const t=(p.z-az)/(bz-az), x=THREE.MathUtils.lerp(lane.getX(i),lane.getX(j),t);
          if (Math.abs(x-p.x)>=distance) continue;
          distance=Math.abs(x-p.x);
          closest=V(x,THREE.MathUtils.lerp(lane.getY(i),lane.getY(j),t)+.003,p.z);
        }
        if (closest) p.lerp(closest,1-THREE.MathUtils.smoothstep(tail,0,5.8));
      }
      const endDistance=`${margin.toFixed(4)} - abs(vW.z - (${middle.toFixed(4)}))`;
      // 草坡、岸脚和步道在桥口以外一同收笔，露出原有纸纹和树影。
      // 保留可见坡面的深度，避免后处理把下方的湖岸再勾一遍。
      function featherBank(mat, coverage='1.') {
        mat.transparent=true;
        mat.fragmentShader=mat.fragmentShader.replace('gl_FragColor = vec4(col, 1.);', `
          float cover = smoothstep(.4, 6.3 + 1.5 * vnoise(vW.xz * .62), ${endDistance}) * ${coverage};
          if (cover < .001) discard;
          gl_FragColor = vec4(col, cover);`);
      }
      const lawn=[], slope=[], foot=[], promenade=[], tufts=new Acc(), rocks=new Acc(), reeds=new Acc();
      // Use a local seed so planting changes do not move other procedural scenery.
      let plantSeed = 813;
      const plantRandom = () => (plantSeed = plantSeed * 16807 % 2147483647) / 2147483647;
      function weightStem(geometry, root, tip) {
        const positions = geometry.attributes.position;
        const stem = tip.clone().sub(root), lengthSquared = stem.lengthSq(), point = V(0,0,0), weights = [];
        for (let i = 0; i < positions.count; i++) {
          point.fromBufferAttribute(positions, i).sub(root);
          const height = THREE.MathUtils.clamp(point.dot(stem) / lengthSquared, 0, 1);
          weights.push(root.x, root.z, height < .001 ? 0 : height, stem.y);
        }
        geometry.setAttribute('stemWind', new THREE.Float32BufferAttribute(weights, 4));
      }
      function plantBlades(batch, root, scale) {
        const positions = [], weights = [], indices = [];
        const count = 3 + Math.floor(plantRandom() * 5), phase = plantRandom() * Math.PI * 2;
        for (let blade = 0; blade < count; blade++) {
          const yaw = phase + (blade + plantRandom() * .7) * 2.4;
          const dx = Math.cos(yaw), dz = Math.sin(yaw);
          const height = (.31 + .51 * plantRandom()) * scale, spread = (.12 + .18 * plantRandom()) * scale;
          const girth = .62 + .45 * scale;
          const start = positions.length / 3;
          for (const [progress, width, lean] of [[0, .046, .13], [.48, .032, .38], [1, 0, 1]]) {
            const x = root.x + dx * lean * spread, z = root.z + dz * lean * spread;
            const y = root.y + progress * height;
            positions.push(x - dz * width * girth, y, z + dx * width * girth);
            weights.push(root.x, root.z, progress, height);
            if (width > 0) {
              positions.push(x + dz * width * girth, y, z - dx * width * girth);
              weights.push(root.x, root.z, progress, height);
            }
          }
          indices.push(start, start + 1, start + 2, start + 1, start + 3, start + 2, start + 2, start + 3, start + 4);
        }
        const geometry = new THREE.BufferGeometry();
        geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
        geometry.setAttribute('stemWind', new THREE.Float32BufferAttribute(weights, 4));
        geometry.setIndex(indices);
        geometry.computeVertexNormals();
        batch.push(geometry);
      }
      for (let i=0;i<=80;i++) {
        const z=middle+margin*(i/40-1), bank=shoreX(z);
        const tail=margin-Math.abs(z-middle);
        const blend=THREE.MathUtils.smoothstep(tail,0,5.8);
        const mouth=Math.min(...mouths.map(({bank})=>Math.abs(z-bank.z)));
        const stoneNose=.59*(1-THREE.MathUtils.smoothstep(mouth,.7,4.2));
        const edge=bank+.075+blend*(.32+.17*Math.sin((z-middle)*.45)+stoneNose);
        const crest=V(edge,LAND_Y+.044*blend+.008,z);
        const freeBank=blend*THREE.MathUtils.smoothstep(mouth,2.4,5.2);
        const shoulder=V(edge+.13+.59*blend+freeBank*(.21*Math.sin(z*.42)+.10*Math.sin(z*1.2)),
          LAND_Y-.32+freeBank*(.10*Math.sin(z*.31)+.05*Math.sin(z*.88)),z);
        const lower=V(edge+.29+1.05*blend,LAND_Y-.60,z);
        const toe=V(edge+.47+1.32*blend,LAND_Y-.755,z);
        lawn.push([V(bank-5.4-(7.55+1.90*Math.sin(z*.27))*blend,LAND_Y-.027,z),
                   V(bank-5.1-3.65*blend,LAND_Y+.063*blend,z), V(bank-4.75,LAND_Y+.113*blend,z),
                   V(bank-.54,LAND_Y+.090*blend,z),crest]);
        slope.push([crest,shoulder,lower]);
        foot.push([lower,toe]);
        const p=lakesideWalk(z);
        meetGreenway(p,tail);
        const w=.09+1.21*THREE.MathUtils.smoothstep(tail,0,5.4);
        promenade.push([V(p.x-w/2,p.y,z),V(p.x+w/2,p.y,z)]);
        if (blend>.9 && i%4===2) {
          const scale=.24+.12*Math.sin(i*1.9)+.17*stoneNose;
          rocks.place(tuftShape,lower.x-.18,lower.y+.024,z,scale*1.3,scale*.58,scale*1.6,z);
        }
      }
      function scatterBankPlants(grass, bankSlope) {
        const ray=new THREE.Raycaster(V(0,0,0),V(0,-1,0));
        function rooted(mesh,x,z) {
          if (mouths.some(({bank})=>Math.abs(z-bank.z)<3.4)) return null;
          ray.ray.origin.set(x,LAND_Y+1,z);
          const hit=ray.intersectObject(mesh)[0];
          return hit && hit.point;
        }

        for (let z=middle-margin+6; z<middle+margin-6; z+=1.3+3.7*plantRandom()) {
          const x=shoreX(z)-7.2-2.0*plantRandom();
          const count=1+Math.floor(plantRandom()*4), footprint=.45+plantRandom()*1.15;
          for (let i=0; i<count; i++) {
            const root=rooted(grass,x+(plantRandom()-.5)*footprint,z+(plantRandom()-.5)*footprint*1.8);
            if (root) plantBlades(tufts,root,.36+.39*plantRandom());
          }
        }
        for (let z=middle-margin+6; z<middle+margin-6; z+=2.8+5.9*plantRandom()) {
          const count=3+Math.floor(plantRandom()*6), footprint=.54+plantRandom()*1.9;
          for (let i=0; i<count; i++) {
            const station=z+(plantRandom()-.5)*footprint;
            const x=shoreX(station)+.68+.88*plantRandom();
            const root=rooted(bankSlope,x,station);
            if (!root) continue;
            if (plantRandom()<.64) {
              const tip=root.clone().add(V(.11+.43*plantRandom(),.45+.85*plantRandom(),(plantRandom()-.45)*.46));
              reeds.beam(root,tip,.019+.021*plantRandom());
              weightStem(reeds.l[reeds.l.length-1],root,tip);
            }
            plantBlades(reeds,root,.60+.50*plantRandom());
          }
        }
      }
      function strip(name,mat,key,rows) {
        const columns=rows[0].length, indices=[];
        for (let i=1;i<rows.length;i++) for (let c=0;c<columns-1;c++) {
          const a=(i-1)*columns+c, d=a+columns;
          indices.push(a,d,a+1,a+1,d,d+1);
        }
        return faces(name,'东湖听涛',mat,key,rows.flat(),indices);
      }
      function mixWithGrass(mat, blend, washHeight) {
        const grassUniforms={ uGrassInk: lakesideGrass.uniforms.uInk, uGrassPaper: lakesideGrass.uniforms.uPaper };
        mat.uniforms={ ...mat.uniforms, ...grassUniforms };
        mat.fragmentShader=mat.fragmentShader.replace('void main(){', `
          uniform vec3 uGrassInk, uGrassPaper;
          ${grassColor}
          void main(){
        `).replace(inkFog, `
          float grassTone = clamp((tone - uTone) / (1.0 - uTone) * .73 + .27, 0., 1.);
          col = mix(col, grassColor(uGrassInk, uGrassPaper, grassTone, ${washHeight}), ${blend});
          ${inkFog}
        `);
      }
      const grass=strip('听涛 · 两桥间落岸草坡',shoreGrass,'BankGrass',lawn);
      const wetEdge=lawn.flatMap(row=>{
        const crest=row[row.length-1];
        const weight=THREE.MathUtils.smoothstep(margin-Math.abs(crest.z-middle),0,5.8);
        return [0,0,0,.45*weight,weight];
      });
      grass.geometry.setAttribute('wetEdge',new THREE.Float32BufferAttribute(wetEdge,1));
      featherBank(shoreGrass,`smoothstep(${LAND_Y}, ${LAND_Y + .06}, vW.y + .12 * vWetEdge)`);
      grass.renderOrder=1;
      mixWithGrass(wetBank,'smoothstep(.49, .796, vW.y + (vnoise(vW.xz * 1.2) - .5) * .10)', '.867');
      featherBank(wetBank);
      const bankSlope=strip('听涛 · 近水草土缓坡',wetBank,'WetBank',slope);
      const footInk=toeStone.clone();
      footInk.uniforms=toeStone.uniforms;
      featherBank(footInk);
      ribbon('听涛 · 岸脚浅石','东湖听涛',footInk,'ShoreStone',foot);
      const pathInk=stone.clone();
      pathInk.uniforms=stone.uniforms;
      pathInk.vertexShader='attribute float pathAcross; varying float vPathAcross;\n'+pathInk.vertexShader.replace(
        'vW = w.xyz;', 'vPathAcross = pathAcross; vW = w.xyz;');
      pathInk.fragmentShader='varying float vPathAcross;\n'+pathInk.fragmentShader;
      mixWithGrass(pathInk, `smoothstep(
        .22 + .48 * vnoise(vW.xz * 1.35) + .17 * vnoise(vW.xz * 5.4),
        .91, abs(vPathAcross)) * smoothstep(1.7, 5.4, ${endDistance})`,
        'vW.y - .03');
      featherBank(pathInk);
      const path=ribbon('听涛 · 连续岸侧步道','东湖听涛',pathInk,'Path',promenade);
      // Draw the paths over the grass regardless of camera direction.
      path.renderOrder=2;
      path.geometry.setAttribute('pathAcross',new THREE.Float32BufferAttribute(promenade.flatMap(()=>[-1,1]),1));
      for (const {bankPath} of mouths) {
        const rows=bankPath.geometry.attributes.position.count/2;
        // Feather the branches along the grass while keeping both stone joints solid.
        const across=Array.from({length:rows},(_,i)=>i===0 || i===rows-1 ? [0,0] : [-1,1]).flat();
        bankPath.geometry.setAttribute('pathAcross',new THREE.Float32BufferAttribute(across,1));
        bankPath.material=pathInk;
        bankPath.renderOrder=path.renderOrder;
      }
      scatterBankPlants(grass,bankSlope);
      function windSurface(name, material, key, plants) {
        const geometry = plants.mesh(material, false).geometry;
        geometry.computeBoundingSphere();
        geometry.boundingSphere.radius += 1.16 * material.uniforms.uWindStrength.value;
        surface(name, '东湖听涛', material, key, geometry);
      }
      windSurface('听涛 · 岸草', grassInk, 'BankGrass', tufts);
      surface('听涛 · 登陆口散石','东湖听涛',toeStone,'ShoreStone',rocks.mesh(toeStone,false).geometry);
      windSurface('听涛 · 岸脚疏芦', reedInk, 'Reeds', reeds);
      pathRecord(landmarkGrounds.xingyin,promenade);
      // 水杉从两座步桥之间向北随堤转弯。树列在步道陆侧，桥口留出观湖空隙。
      for (const z of [-224,-219,-214,-209,-205,-201,-197,-193,-189,-182,-178,-174,-169,-165,-154,-150]) {
        const p=lakesideWalk(z); p.x-=3.5 + .75*Math.sin(z*1.4);
        landmarkGrounds.xingyin.shade.push(p);
      }
    }

    plantLakeBank();

    // North forecourt faces the Donghu Road gate of the original museum.
    function buildNorthForecourt() {
      const stations = [[12.22,8.5],[16.70,10.3],[20.6,27.5],[28.8,27.5],[34.2,18.7],[40.4,10.4],[48.5,8.8]];
      const rows = stations.map(([z,w])=>[-w/2,w/2].map(x=>{
          const p=plan(museum,x,z); p.y=landHeightAt(p)+.041; return p;
        }));
      ribbon('省博北馆 · 中轴石铺前庭','湖北省博物馆',terrace,'Path',rows);
      pathRecord(landmarkGrounds.museum,rows);
      landmarkGrounds.museum.lines = [-3.6,0,3.6].map(x=>stations.map(([,w],i)=>rows[i][0].clone().lerp(rows[i][1],.5+x/w)));
      const band = new Acc(), beds = new Acc(), shrubs = new Acc();
      const box = (batch,x,z,w,d,h,offset=0) => {
        const p=plan(museum,x,z), y=landHeightAt(p)+h/2+offset;
        batch.box(w*museum.scale.x,h,d*museum.scale.z,p.x,y,p.z,museum.rotation.y);
      };
      for (const z of [18.5,21.6,24.7,27.8,30.9,34,37.1,40.2,43.3,46.4])
        box(band,0,z,8.38,.075,.016,.042);
      for (const x of [-5.05,5.05])
        box(band,x,25.45,.12,15.25,.022,.043);
      for (const sign of [-1,1]) {
        for (const z of [23.95,27.35,32.8]) {
          const x=sign*(z > 30 ? 7.2 : 9.2);
          box(beds,x,z,z > 30 ? 3.04 : 5.10,2.66,.115,.045);
        }
        // The two side doors face the central court, between the front and rear halls.
        const wing = [plan(museum,sign*10.9,20.9),plan(museum,sign*11.37,18.74),plan(museum,sign*12.72,18.74)];
        for (const p of wing) p.y=landHeightAt(p)+.065;
        const row = wing.map((p,i)=>section(wing[Math.max(0,i-1)],wing[Math.min(i+1,wing.length-1)],p,2.15));
        ribbon('省博北馆 · '+(sign<0?'东':'西')+'翼步道','湖北省博物馆',stone,'Path',row);
        pathRecord(landmarkGrounds.museum,row);
        const sideYard=[[27.42,11.4,20.6],[29.3,9.1,22.9],[37.8,9.35,22.5],
          [42.4,11.7,22.4],[46.8,14.4,19.8]].map(([z,a,b])=>(sign<0?[-b,-a]:[a,b]).map(x=>{
            const p=plan(museum,x,z);
            p.y=landHeightAt(p)+.037;
            return p;
          }));
        ribbon('省博北馆 · '+(sign<0?'东':'西')+'侧庭','湖北省博物馆',lakesideGrass,'BankGrass',sideYard);
        for(const [k,z] of [29.8,31.5,33.2,34.9,40.8,42.5,44.2].entries()){
          const p=plan(museum,sign*(21.8+.27*Math.sin(k*2.3)),z), y=landHeightAt(p);
          shrubs.place(tuftShape,p.x,y+.19,p.z,.71,.42+.07*(k%3),.70,museum.rotation.y+k*.27);
        }
        for(const [x,z] of [[12.2,34.1],[19.0,39.2],[12.0,45.4],[25.0,51.8]])
          landmarkGrounds.museum.shade.push(plan(museum,sign*x,z));
        const gate=plan(museum,sign*5.55,46.75), y=landHeightAt(gate);
        band.box(.66,1.53,.66,gate.x,y+.765,gate.z,museum.rotation.y);
        band.box(.78,.14,.78,gate.x,y+1.59,gate.z,museum.rotation.y);
      }
      surface('省博北馆 · 石带与前庭界柱','湖北省博物馆',curb,'Masonry',band.mesh(curb,false).geometry);
      surface('省博北馆 · 低矮绿地边框','湖北省博物馆',M.bankGrass,'BankGrass',beds.mesh(M.bankGrass,false).geometry);
      surface('省博北馆 · 侧庭低灌木','湖北省博物馆',lakesideGrass,'BankGrass',shrubs.mesh(lakesideGrass,false).geometry);
      const sidewalk = [[-35,48.9,.25],[-30,48.65,1.35],[-20,48.35,2.4],[-4.4,49.68,2.36],
        [4.4,49.68,2.36],[20,48.35,2.4],[30,48.65,1.35],[35,48.9,.25]]
        .map(([x,z,width])=>[z+width/2,z-width/2].map(s=>{
          const p=plan(museum,x,s);p.y=landHeightAt(p)+.052;return p;
        }));
      ribbon('省博北馆 · 东湖路人行带','湖北省博物馆',stone,'Path',sidewalk);
      pathRecord(landmarkGrounds.museum,sidewalk);
    }

    buildNorthForecourt();

    // Extend the two native stair flights straight down the sampled shoulders.
    function buildTowerStairs() {
      const stair = new Acc(), wall = new Acc(), coping = new Acc();
      for (const sign of [-1,1]) {
        const start=15.465,end=sign < 0 ? 32.1 : 31.12, count=Math.ceil((end-start)/.23), run=(end-start)/count;
        const top = local(tower,0,.31,sign*start).y;
        const path = [], edges = [];
        const treads = Array.from({length:count},(_,i)=>{
          const a=start+i*run,b=a+run,mid=(a+b)/2;
          const upperHalf=THREE.MathUtils.lerp(3.2,1.68,THREE.MathUtils.smoothstep(mid,start,start+4.4));
          const half=THREE.MathUtils.lerp(upperHalf,.97,THREE.MathUtils.smoothstep(mid,end-3.45,end));
          const probes=[a,mid,b].flatMap(z=>[-half,0,half].map(x=>landHeightAt(plan(tower,x,sign*z))));
          const crest=Math.max(...probes)+.055;
          const y=Math.max(crest,THREE.MathUtils.lerp(top,crest,THREE.MathUtils.smoothstep(mid,start,start+5.2)));
          return {a,b,mid,half,probes,y};
        });
        for(let i=count-2;i>=0;i--) treads[i].y=Math.max(treads[i].y,treads[i+1].y);
        for (const [i,{a,b,mid,half,probes,y}] of treads.entries()) {
          const foot=Math.min(y-.21,...probes)-.055;
          const p=plan(tower,0,sign*mid); p.y=y;
          stair.box(half*2*tower.scale.x,y-foot,run*tower.scale.z,p.x,(y+foot)/2,p.z,tower.rotation.y);
          const edge=section(plan(tower,0,sign*a),plan(tower,0,sign*b),p,half*2*tower.scale.x);
          path.push(p); edges.push(edge);
          if (i >= 6 && i < count-4) for (const sx of [-1,1]) {
            const q=plan(tower,sx*(half+.18),sign*mid), h=.22+(.12*THREE.MathUtils.smoothstep(mid,start+3,start+9));
            const floor=Math.min(y-.09,landHeightAt(q)-.04);
            wall.box(.33,y+h-floor,run*tower.scale.z,q.x,(y+h+floor)/2,q.z,tower.rotation.y);
            coping.box(.42,.075,run*tower.scale.z,q.x,y+h+.029,q.z,tower.rotation.y);
          }
        }
        const last=path.at(-1), toe=plan(tower,0,sign*end);
        const turn=plan(tower,sign*.65,sign*(end+1.45)),finish=plan(tower,sign*2.35,sign*(end+3.25));
        toe.y=last.y+.005;
        turn.y=finish.y=toe.y;
        const apron=new THREE.CatmullRomCurve3([toe,turn,finish]).getPoints(16);
        const rows=apron.map((p,i)=>section(apron[Math.max(0,i-1)],apron[Math.min(i+1,apron.length-1)],p,1.69)
          .map(q=>{
            const field=landHeightAt(q)+.075;
            q.y=Math.max(field,THREE.MathUtils.lerp(toe.y,field,Math.min(1,i/2)));
            return q;
          }));
        rows[0]=section(last,toe,toe,1.69);
        ribbon('黄鹤楼 · '+(sign<0?'后':'前')+'坡石径','蛇山',hillsideStone,'Path',rows,
          p=>Math.min(p.y-.20,landHeightAt(p)-.08));
        const walk=pathRecord(landmarkGrounds.tower,rows);
        pathRecord(landmarkGrounds.tower,edges);
        landmarkGrounds.tower.steps.push({side:sign, treads:path, sections:edges, landing:toe, walk});
        landmarkGrounds.tower.shade.push(plan(tower,-sign*5.95,sign*(end-1.5)), plan(tower,sign*10.3,sign*(end+4.3)));
      }
      surface('黄鹤楼 · 贴坡石阶','蛇山',hillsideStone,'Path',stair.mesh(hillsideStone,false).geometry);
      surface('黄鹤楼 · 石阶矮护墙','蛇山',curb,'Masonry',wall.mesh(curb,false).geometry);
      surface('黄鹤楼 · 护墙压顶','蛇山',terrace,'Path',coping.mesh(terrace,false).geometry);
    }
    buildTowerStairs();

    // Pick up the south terrace walk at its last stone and climb from the
    // street through a narrow gate and two rest landings.
    function buildSnakeHillLane() {
      const ground = landmarkGrounds.tower;
      const top = ground.steps.find(step=>step.side===1).walk.at(-1);
      const formerGate=plan(tower,-5,39.65);
      const curbDistance=row=>Math.hypot(row.edges[1].outer.x-formerGate.x,row.edges[1].outer.z-formerGate.z);
      const approach=wuhanApproachFeatures[0].stations.reduce((best,row)=>curbDistance(row)<curbDistance(best) ? row : best);
      const {inner,outer}=approach.edges[1];
      const landing=outer.clone().lerp(inner,.05);
      const gate=outer.clone().addScaledVector(approach.normal,2.25);
      const gateLead=plan(tower,-1.6,38.3).addScaledVector(approach.normal,2.1);
      const stations=[top,plan(tower,1,36.65),gateLead,gate,gate.clone().lerp(landing,.48),landing];
      const lane = new Acc(), edge = new Acc();
      const cuts = [3,4,8,4,3];
      for (const [i,count] of cuts.entries()) {
        const a=stations[i], b=stations[i+1];
        const tangent=b.clone().sub(a).setY(0);
        const length=tangent.length(), yaw=Math.atan2(tangent.x,tangent.z);
        tangent.normalize();
        const width=i===2 ? 1.43 : 1.63;
        const rows=[];
        for(let j=0;j<count;j++){
          const p=a.clone().lerp(b,(j+.5)/count);
          const floor=landHeightAt(p)-.06;
          const probes=[-1,0,1].flatMap(side=>[-.5,0,.5].map(along=>
            landHeightAt(p.clone().addScaledVector(tangent,along*length/count)
              .add(V(tangent.z*side*width/2,0,-tangent.x*side*width/2)))));
          const grade=Math.max(...probes)+.075;
          const y=i===cuts.length-1 ? THREE.MathUtils.lerp(grade,landing.y,(j+1)/count) : grade;
          const foot=Math.min(y-.13,floor,...probes);
          lane.box(width,y-foot,length/count+.01,p.x,(y+foot)/2,p.z,yaw);
          p.y=y;
          if (j===0) rows.push(section(a,b,a.clone().setY(y),width));
          rows.push(section(a,b,a.clone().lerp(b,(j+1)/count).setY(y),width));
          if (i===2) for(const side of [-1,1]){
            const q=p.clone().add(V(tangent.z*side*.75,0,-tangent.x*side*.75));
            const base=Math.min(landHeightAt(q)-.06,foot);
            edge.box(.22,y+.23-base,length/count+.01,q.x,(y+.23+base)/2,q.z,yaw);
          }
        }
        pathRecord(ground,rows,'蛇山 · 台地折巷与坡阶');
      }
      surface('蛇山 · 台地折巷与坡阶','蛇山',hillsideStone,'Path',lane.mesh(hillsideStone,false).geometry);
      surface('蛇山 · 巷阶矮坎','蛇山',curb,'Masonry',edge.mesh(curb,false).geometry);

      const yaw=Math.atan2(landing.x-gate.x,landing.z-gate.z);
      const posts=new Acc(), roof=new Acc(), at=(side,along)=>gate.clone().add(V(
        Math.cos(yaw)*side+Math.sin(yaw)*along,0,-Math.sin(yaw)*side+Math.cos(yaw)*along));
      const level=landHeightAt(gate)+.19;
      for (const side of [-1,1]) {
        const p=at(side*1.03,0), bottom=landHeightAt(p)-.05;
        posts.box(.38,level+2.15-bottom,.54,p.x,(level+2.15+bottom)/2,p.z,yaw);
      }
      posts.box(2.38,.22,.58,gate.x,level+2.16,gate.z,yaw);
      const courses=[[-.81,2.30],[-.39,2.52],[0,2.80],[.39,2.52],[.81,2.30]];
      const slopes=courses.map(([z,y])=>[-1.32,1.32].map(x=>at(x,z).setY(level+y)));
      const facesIndex=[];
      for(let i=2;i<slopes.length*2;i+=2) facesIndex.push(i-2,i,i-1,i-1,i,i+1);
      faces('蛇山 · 巷门青瓦','蛇山',M.roof,'Slate',slopes.flat(),facesIndex);
      roof.box(2.72,.13,.17,gate.x,level+2.81,gate.z,yaw);
      surface('蛇山 · 巷门脊瓦','蛇山',M.roof,'Slate',roof.mesh(M.roof,false).geometry);
      surface('蛇山 · 巷门','蛇山',curb,'Masonry',posts.mesh(curb,false).geometry);
    }
    buildSnakeHillLane();

    function buildTempleApron() {
      const group='归元禅寺', ground=landmarkGrounds.guiyuan;
      const rows=[[29.91,-2.35,2.35],[31.2,-5.2,5.2],[34,-9.6,9.4],[36.5,-10.2,10.1],
        [39.3,-8.9,9.25],[41.1,-4.9,6.7],[42.05,-1.85,1.85]].map(([z,left,right],i)=>
        [left,right].map(x=>{
          const p=plan(guiyuan,x,z);
          p.y=i===0 ? local(guiyuan,0,.17,z).y : landHeightAt(p)+.083;
          return p;
        }));
      ribbon('归元禅寺山门前庭',group,terrace,'BankStone',rows,p=>landHeightAt(p)-.055);
      pathRecord(ground,rows,'归元禅寺山门前庭');
      const bands=new Acc(), pads=new Acc();
      for(const [z,width] of [[32.9,7.6],[35.4,12.2],[37.2,13.2],[39.25,12.0],[41.1,7.1]]){
        const p=plan(guiyuan,0,z);
        bands.box(width,.027,.12,p.x,landHeightAt(p)+.088,p.z,guiyuan.rotation.y);
      }
      for (const sign of [-1,1]) {
        const p=plan(guiyuan,sign*13.6,34.3), q=plan(guiyuan,sign*13.4,39.3);
        for(const [a,width,length] of [[p,2.83,3.8],[q,2.5,1.85]])
          pads.box(width,.13,length,a.x,landHeightAt(a)+.02,a.z,guiyuan.rotation.y);
        ground.shade.push(p,q);
      }
      surface('归元禅寺 · 山门石带',group,curb,'BankStone',bands.mesh(curb,false).geometry);
      surface('归元禅寺 · 前庭树池',group,lakesideGrass,'BankGrass',pads.mesh(lakesideGrass,false).geometry);
    }
    buildTempleApron();
    function buildQintaiShore() {
      const ring=LAKES[GEO.lakes.findIndex(lake=>lake.name==='月湖')];
      const rows=[];
      const shade=landmarkGrounds.qintai.shade;
      const avoidPath=cityGround.streets.filter(s=>s.group==='古琴台');
      const clearOfPath=(x,z)=>{
        return avoidPath.every(({a,b,width})=>{
          const dx=b.x-a.x,dz=b.z-a.z;
          const t=THREE.MathUtils.clamp(((x-a.x)*dx+(z-a.z)*dz)/(dx*dx+dz*dz),0,1);
          return Math.hypot(x-a.x-t*dx,z-a.z-t*dz)>width/2+.34;
        });
      };
      let lastTree;
      for(let i=1;i<ring.length-1;i++){
        const [x,z]=ring[i];
        const lateral=x-qintai.position.x;
        if(lateral < -44 || lateral > .7 || z>qintai.position.z-8 || z<qintai.position.z-30)continue;
        const dx=ring[i+1][0]-ring[i-1][0], dz=ring[i+1][1]-ring[i-1][1], length=Math.hypot(dx,dz);
        if (length < .001) continue;
        const dir=V(-dz/length,0,dx/length);
        if (!onLand(x+dir.x*.62,z+dir.z*.62))dir.negate();
        const bank=V(x,0,z);
        const width=1.75+.43*Math.sin(i*.31);
        const row=[.12,width].map(d=>bank.clone().addScaledVector(dir,d));
        if (!row.every(p=>onLand(p.x,p.z)&&clearOfPath(p.x,p.z))) {
          rows.push(null);
          continue;
        }
        for(const p of row)p.y=landHeightAt(p)+.048;
        rows.push(row);
        const tree=bank.clone().addScaledVector(dir,3.2);
        if(!lastTree||lastTree.distanceTo(tree)>4.5){
          shade.push(tree);
          lastTree=tree;
        }
      }
      const vertices=[], triangles=[];
      for (let i=1;i<rows.length;i++){
        const a=rows[i-1], b=rows[i];
        if(!a||!b||a[0].distanceTo(b[0])>2.6)continue;
        for(const tri of [[a[0],a[1],b[0]],[a[1],b[1],b[0]]]){
          if(!triangleOnLand(...tri.map(p=>p.toArray())))continue;
          const [p,q,r]=tri;
          const normal=q.clone().sub(p).cross(r.clone().sub(p));
          const start=vertices.length;
          vertices.push(...(normal.y>0?tri:[p,r,q]));
          triangles.push(start,start+1,start+2);
        }
      }
      if (triangles.length)
        faces('古琴台 · 月湖草岸','古琴台',lakesideGrass,'BankGrass',vertices,triangles);
      shade.push(...[[-10,24],[-19,21],[-22,4],[-34,26],[-35,-2]].map(([x,z])=>plan(qintai,x,z)));
    }
    buildQintaiShore();

    // The grass rises gently to the inland shoulder and breaks into smaller
    // patches as the spit narrows. Keep both walking branches at the old grade.
    const yuCourts = ['yuji', 'yubei'].map(key => cityAtlas.sites.get(key).bounds);
    for(const [i,stations] of [
      [[-166,-131,1.2,.17],[-161,-130,2.0,.45],[-154,-130,3.8,.75],[-148,-130,3.35,.64],[-142,-130,1.5,.12]],
      [[-144,-127,1.1,.13],[-139,-126,2.7,.57],[-135,-125,2.8,.54],[-131,-124,1.0,.10]],
      [[-125,-136,1.3,.12],[-122,-138,1.85,.33],[-119,-140,1.38,.03]],
    ].entries()){
      const vertices=[], indices=[];
      const curve=values=>new THREE.CatmullRomCurve3(values.map(p=>V(...p)),false,'catmullrom',.5);
      const axis=curve(stations.map(([x,z])=>[x,0,z]));
      const profile=curve(stations.map(([, ,width,height])=>[width,height,0]));
      const samples=(stations.length-1)*6;
      for(let j=0;j<=samples;j++) {
        const t=j/samples, {x,z}=axis.getPoint(t), size=profile.getPoint(t);
        const taper=THREE.MathUtils.smoothstep(Math.min(t,1-t),0,.18);
        const riseWidth=size.x*Math.max(.08,taper);
        const height=size.y*taper;
        for(const side of [-1,-.5,0,.5,1]){
          const p=V(x,0,z+side*riseWidth);
          // Fade the raised meadow before it reaches the stone benches or the courtyard.
          const gap = Math.min(...yuCourts.map(box => Math.hypot(
            Math.max(box.min.x-p.x, 0, p.x-box.max.x), Math.max(box.min.z-p.z, 0, p.z-box.max.z))));
          p.y=landHeightAt(p)-.005+height*(1-side*side)**2*THREE.MathUtils.smoothstep(gap, .55, 2.35);
          vertices.push(p);
        }
        if(j===0)continue;
        for(let k=0;k<4;k++){
          const a=(j-1)*5+k,b=a+5;
          for(const tri of [[a,a+1,b],[a+1,b+1,b]])
            if(triangleOnLand(...tri.map(index=>vertices[index].toArray())))indices.push(...tri);
        }
      }
      faces('南岸嘴 · 低岸草坡 '+(i+1),'汉阳滨江',M.bankGrass,'BankGrass',vertices,indices);
    }

    // 其余精修地标「台基—挡墙—散水—接触墨晕」一体化接地构造（均设 raycast=noop，避免干扰既有精确射线测试）。
    function buildLandmarkPlinths() {
      for (const site of [tower, tv, wuda, chutian, hongshan, honglou, museum, guiyuan, qintai, customs, watertower, xingyin]) {
        if (site) site.updateMatrixWorld(true);
      }
      const plinthStone = inkMat(.28, false, ['#7c786a', '#cdc5b0']);
      const plinthWall = inkMat(.21, false, ['#6a665a', '#b3a893']);
      const plinthCap = inkMat(.36, false, ['#867f6e', '#dad2be']);
      const wetBaseStone = inkMat(.15, false, ['#616a61', '#a4a696']);
      wetBaseStone.defines.TIDAL_STONE = 1;

      const plinthShadowMat = new THREE.ShaderMaterial({
        uniforms: { ...fogU, uInk: sharedInk.uInk },
        vertexShader: `attribute float aoAlpha; varying float vAoAlpha; varying float vD;
          void main(){ vAoAlpha = aoAlpha; vec4 mv = modelViewMatrix * vec4(position, 1.); vD = -mv.z; gl_Position = projectionMatrix * mv; }`,
        fragmentShader: `uniform vec3 uInk, uFog; uniform float uNear, uFar; varying float vAoAlpha; varying float vD;
          void main(){
            float haze = smoothstep(uNear, uFar, vD);
            float a = vAoAlpha * (1. - haze) * .28;
            if (a < .002) discard;
            gl_FragColor = vec4(uInk, a);
          }`,
        transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2
      });
      app.cleanups.push(() => { plinthStone.dispose(); plinthWall.dispose(); plinthCap.dispose(); wetBaseStone.dispose(); plinthShadowMat.dispose(); });

      const addNoop = (name, group, mat, key, geo) => {
        const m = new THREE.Mesh(geo, mat);
        m.name = name;
        m.userData.landscapeSurface = { group, name, material: key };
        m.raycast = function () {};
        scene.add(m);
        return m;
      };
      const addBatch = (acc, name, group, mat, key) => {
        if (!acc.l.length) return null;
        return addNoop(name, group, mat, key, acc.mesh(mat, false).geometry);
      };
      const addAoLoop = (name, group, ringPts, outerWidth, yLift = .028, maxTop = Infinity) => {
        const verts = [], alphas = [], idx = [];
        for (let i = 0; i < ringPts.length; i++) {
          const p = ringPts[i], prev = ringPts[(i + ringPts.length - 1) % ringPts.length], next = ringPts[(i + 1) % ringPts.length];
          const tx = next.x - prev.x, tz = next.z - prev.z, len = Math.hypot(tx, tz) || 1;
          // 假设外环顺/逆时针均可，用质心方向校正朝外法向
          let nx = tz / len, nz = -tx / len;
          const out = p.outDir;
          if (out && nx * out.x + nz * out.z < 0) { nx = -nx; nz = -nz; }
          const q = V(p.x + nx * outerWidth, 0, p.z + nz * outerWidth);
          const py = Math.min(maxTop, (onLand(p.x, p.z) ? landHeightAt(p) : LAND_Y) + yLift);
          const qy = Math.min(maxTop, (onLand(q.x, q.z) ? landHeightAt(q) : LAND_Y) + yLift * .5);
          verts.push(p.x, py, p.z, q.x, qy, q.z);
          alphas.push(1, 0);
        }
        for (let i = 0; i < ringPts.length; i++) {
          const a = i * 2, b = ((i + 1) % ringPts.length) * 2;
          idx.push(a, a + 1, b, b, a + 1, b + 1);
        }
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3));
        g.setAttribute('aoAlpha', new THREE.Float32BufferAttribute(alphas, 1));
        g.setIndex(idx); g.computeVertexNormals();
        return addNoop(name, group, plinthShadowMat, 'BankStone', g);
      };
      const rectPerimeter = (site, x0, x1, z0, z1, gapFn, stepLocal = 3.2) => {
        const segs = [];
        const addEdge = (ax, az, bx, bz, nx, nz) => {
          const dist = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.round(dist / stepLocal));
          for (let i = 0; i < n; i++) {
            const t0 = i / n, t1 = (i + 1) / n, tm = (t0 + t1) * .5;
            const mx = ax + (bx - ax) * tm, mz = az + (bz - az) * tm;
            if (gapFn && gapFn(mx, mz)) continue;
            segs.push([
              [ax + (bx - ax) * t0, az + (bz - az) * t0],
              [ax + (bx - ax) * t1, az + (bz - az) * t1],
              [nx, nz]
            ]);
          }
        };
        addEdge(x0, z1, x1, z1, 0, 1);
        addEdge(x1, z1, x1, z0, 1, 0);
        addEdge(x1, z0, x0, z0, 0, -1);
        addEdge(x0, z0, x0, z1, -1, 0);
        return segs;
      };
      const buildRetainingRect = ({ site, group, nameWall, nameCap, nameAo, x0, x1, z0, z1, topLocal, gapFn, buttressStep = 0, apronW = .55, dropMax = 2.6, aoW = 1.0, maxTop = Infinity }) => {
        const wallAcc = new Acc(), capAcc = new Acc(), aoPts = [];
        const segs = rectPerimeter(site, x0, x1, z0, z1, gapFn, 4.5);
        let segIdx = 0;
        for (const [[ax, az], [bx, bz], [nx, nz]] of segs) {
          const pa = plan(site, ax, az), pb = plan(site, bx, bz);
          const mid = pa.clone().lerp(pb, .5);
          const dirOut = site.localToWorld(V(nx, 0, nz)).sub(site.localToWorld(V(0, 0, 0))).setY(0).normalize();
          const len = pa.distanceTo(pb) + .04;
          const yaw = Math.atan2(pb.x - pa.x, pb.z - pa.z);
          const gMid = landHeightAt(mid);
          const topY = topLocal == null ? gMid + .10 : local(site, 0, topLocal, 0).y;
          const botY = Math.min(topY - .24, Math.max(topY - dropMax, gMid - .22));
          wallAcc.box(.42, Math.max(.26, topY - botY), len, mid.x, (topY + botY) * .5, mid.z, yaw);
          capAcc.box(.56, .085, len + .04, mid.x, topY + .035, mid.z, yaw);
          // 散水石带顺坡外挑，但封顶在 topY - .03 以下避免山麓后缘跳上切坡陡坎。
          const apMid = mid.clone().addScaledVector(dirOut, apronW * .5);
          const apY = Math.min(topY - .03, landHeightAt(apMid));
          capAcc.box(apronW, .09, len + .02, apMid.x, apY + .018, apMid.z, yaw);
          if (buttressStep && segIdx % buttressStep === 0 && topY - botY > .65) {
            const bMid = mid.clone().addScaledVector(dirOut, .32);
            wallAcc.box(.52, Math.max(.32, (topY - botY) * .88), .46, bMid.x, botY + (topY - botY) * .44, bMid.z, yaw);
          }
          aoPts.push(Object.assign(mid.clone().addScaledVector(dirOut, apronW * .85), { outDir: dirOut }));
          segIdx++;
        }
        addBatch(wallAcc, nameWall, group, plinthWall, 'Masonry');
        addBatch(capAcc, nameCap, group, plinthCap, 'BankStone');
        if (nameAo && aoPts.length >= 3 && !gapFn) addAoLoop(nameAo, group, aoPts, aoW, .028, maxTop);
      };
      const addRectAo = (name, group, site, x0, x1, z0, z1, width, maxTop = Infinity) => {
        const raw = [];
        for (const [[ax, az], [bx, bz], [nx, nz]] of rectPerimeter(site, x0, x1, z0, z1, null, 4.0)) {
          const p = plan(site, ax, az);
          const outDir = site.localToWorld(V(nx, 0, nz)).sub(site.localToWorld(V(0, 0, 0))).setY(0).normalize();
          raw.push(Object.assign(p, { outDir }));
        }
        if (raw.length >= 3) addAoLoop(name, group, raw, width, .028, maxTop);
      };

      // 1. 黄鹤楼 · 主台条石挡墙、扶壁与压顶散水（避开南北石阶口与西侧上院接口）
      buildRetainingRect({
        site: tower, group: '蛇山',
        nameWall: '黄鹤楼 · 主台条石挡墙与扶壁', nameCap: '黄鹤楼 · 台缘条石压顶与散水', nameAo: null,
        x0: -12.6, x1: 12.6, z0: -15.7, z1: 15.7, topLocal: -.48,
        gapFn: (x, z) => (Math.abs(z) > 15 && Math.abs(x) < 4.1) || (x < -12 && z > -10.8 && z < 10.6),
        buttressStep: 2, apronW: .62, dropMax: 3.1
      });
      addRectAo('黄鹤楼 · 主台接触墨晕', '蛇山', tower, -12.9, 12.9, -16.0, 16.0, 1.35);

      // 2. 龟山电视塔 · 峰顶圆台条石护坡与压顶（避开入口阶口，顶高贴合 footing=0 以下）
      {
        const wallAcc = new Acc(), capAcc = new Acc(), aoPts = [];
        const segs = 36, rWall = 16.25;
        for (let i = 0; i < segs; i++) {
          const a0 = i / segs * Math.PI * 2, a1 = (i + 1) / segs * Math.PI * 2, am = (a0 + a1) * .5;
          const x = Math.sin(am) * rWall, z = Math.cos(am) * rWall;
          if (z > 14.5 && Math.abs(x) < 2.8) continue;
          const p0 = plan(tv, Math.sin(a0) * rWall, Math.cos(a0) * rWall);
          const p1 = plan(tv, Math.sin(a1) * rWall, Math.cos(a1) * rWall);
          const mid = p0.clone().lerp(p1, .5);
          const outDir = V(Math.sin(am), 0, Math.cos(am));
          const len = p0.distanceTo(p1) + .05;
          const yaw = Math.atan2(p1.x - p0.x, p1.z - p0.z);
          const topY = local(tv, 0, -.04, 0).y;
          const gY = landHeightAt(mid);
          const botY = Math.min(topY - .26, gY - .25);
          wallAcc.box(.48, Math.max(.28, topY - botY), len, mid.x, (topY + botY) * .5, mid.z, yaw);
          capAcc.box(.66, .09, len + .04, mid.x, topY + .03, mid.z, yaw);
          aoPts.push(Object.assign(mid.clone().addScaledVector(outDir, .45), { outDir }));
        }
        addBatch(wallAcc, '龟山电视塔 · 峰顶圆台条石护坡与压顶', '龟山', plinthWall, 'Masonry');
        addBatch(capAcc, '龟山电视塔 · 圆台石压边', '龟山', plinthCap, 'BankStone');
        if (aoPts.length >= 3) addAoLoop('龟山电视塔 · 台脚接触墨晕', '龟山', aoPts, 1.15);
      }

      // 3. 武大老斋舍 · 依山花岗岩勒脚与挡墙（留出中央三孔券门与樱道石阶起点）
      buildRetainingRect({
        site: wuda, group: '珞珈山',
        nameWall: '武大老斋舍 · 依山花岗岩勒脚与挡墙', nameCap: '武大老斋舍 · 台沿石压顶', nameAo: null,
        x0: -25.0, x1: 25.0, z0: -8.0, z1: 7.5, topLocal: -.36,
        gapFn: (x, z) => z > 6.8 && Math.abs(x) < 3.4,
        buttressStep: 3, apronW: .52, dropMax: 2.4
      });
      addRectAo('武大老斋舍 · 勒脚接触墨晕', '珞珈山', wuda, -25.3, 25.3, -8.3, 7.8, 1.05, local(wuda, 0, -.25, 0).y);

      // 4. 楚天台 · 峰顶须弥石台压边与护坡（避开南侧 z>=12.2 登台石阶轴线，不注册 plantingSurface）
      buildRetainingRect({
        site: chutian, group: '磨山',
        nameWall: '楚天台 · 峰顶须弥石台护坡', nameCap: '楚天台 · 峰顶须弥石台压边与护坡', nameAo: null,
        x0: -14.5, x1: 14.5, z0: -14.3, z1: 12.4, topLocal: -.32,
        gapFn: (x, z) => z >= 12.0 && Math.abs(x) < 5.0,
        buttressStep: 2, apronW: .58, dropMax: 2.8
      });
      if (typeof moshanGate !== 'undefined' && moshanGate) {
        const gAcc = new Acc();
        for (const sx of [-4.25, 4.25]) {
          const p = plan(chutian, sx, 108);
          const gy = landHeightAt(p);
          gAcc.box(2.1 * chutian.scale.x, .32, 2.3 * chutian.scale.z, p.x, gy + .02, p.z, chutian.rotation.y);
          gAcc.box(2.45 * chutian.scale.x, .10, 2.65 * chutian.scale.z, p.x, gy - .02, p.z, chutian.rotation.y);
        }
        addBatch(gAcc, '楚天台 · 双凤标石砌底座散水', '磨山', plinthStone, 'BankStone');
      }

      // 5. 洪山宝塔 · 宝通禅寺层台条石挡墙与散水（避开 z=25.84, 13.54 采样区与中轴石阶）
      buildRetainingRect({
        site: hongshan, group: '洪山',
        nameWall: '宝通禅寺 · 层台条石挡墙与散水', nameCap: '宝通禅寺 · 上院石压边', nameAo: null,
        x0: -13.7, x1: 13.7, z0: -9.7, z1: 7.6, topLocal: -.35,
        gapFn: (x, z) => z > 7.0 && Math.abs(x) < 3.8,
        buttressStep: 2, apronW: .48, dropMax: 2.8
      });

      // 6. 红楼 · 花岗岩台明、前院散水与界石（收束椭球草包为庄重民国议会广场台明）
      buildRetainingRect({
        site: honglou, group: '红楼',
        nameWall: '红楼 · 花岗岩台明、前院散水与界石', nameCap: '红楼 · 台明石压边与界石', nameAo: '红楼 · 台明接触墨晕',
        x0: -39.2, x1: 39.2, z0: -22.4, z1: 31.1, topLocal: -.66,
        gapFn: null, buttressStep: 4, apronW: .70, dropMax: 1.9, aoW: 1.35, maxTop: local(honglou, 0, -.60, 0).y
      });

      // 7. 湖北省博物馆 · 楚风高台条石勒脚与散水（严格停在 z<=12.5 以避开北前庭射线区）
      buildRetainingRect({
        site: museum, group: '湖北省博物馆',
        nameWall: '省博 · 楚风高台条石勒脚与散水', nameCap: '省博 · 高台条石压顶', nameAo: null,
        x0: -25.5, x1: 25.5, z0: -23.5, z1: 12.5, topLocal: -.12,
        gapFn: (x, z) => z > 11.8 && Math.abs(x) < 5.6,
        buttressStep: 4, apronW: .68, dropMax: 1.2
      });
      addRectAo('省博 · 高台接触墨晕', '湖北省博物馆', museum, -25.9, 25.9, -23.9, 12.3, 1.2);

      // 8. 归元禅寺 · 外垣青石勒脚与散水（斜收落地，消除 +0.06 防闪烁抬升微缝）
      {
        const acc = new Acc(), topY = LAND_Y + .08, botY = LAND_Y - .04;
        for (const [[ax, az], [bx, bz], [nx, nz]] of rectPerimeter(guiyuan, -29.5, 29.5, -24.5, 29.6, (x, z) => z > 28.8 && Math.abs(x) < 3.6, 3.5)) {
          const pa = plan(guiyuan, ax, az), pb = plan(guiyuan, bx, bz), mid = pa.clone().lerp(pb, .5);
          const len = pa.distanceTo(pb) + .05, yaw = Math.atan2(pb.x - pa.x, pb.z - pa.z);
          acc.box(.52, topY - botY + .06, len, mid.x, (topY + botY) * .5, mid.z, yaw);
        }
        addBatch(acc, '归元禅寺 · 外垣青石勒脚与散水', '归元禅寺', plinthStone, 'BankStone');
        addRectAo('归元禅寺 · 外垣接触墨晕', '归元禅寺', guiyuan, -29.8, 29.8, -24.8, 29.8, 1.05);
      }

      // 9. 古琴台 · 外垣条石台明与临湖石驳岸
      {
        const acc = new Acc(), bankAcc = new Acc(), topY = LAND_Y + .09, botY = LAND_Y - .05;
        for (const [[ax, az], [bx, bz]] of rectPerimeter(qintai, -20.5, 20.5, -16.5, 18.0, (x, z) => z > 17.2 && Math.abs(x) < 3.2, 3.0)) {
          const pa = plan(qintai, ax, az), pb = plan(qintai, bx, bz), mid = pa.clone().lerp(pb, .5);
          const len = pa.distanceTo(pb) + .05, yaw = Math.atan2(pb.x - pa.x, pb.z - pa.z);
          acc.box(.48, topY - botY + .06, len, mid.x, (topY + botY) * .5, mid.z, yaw);
          if (az < -15.5 && bz < -15.5) {
            bankAcc.box(.64, .34, len, mid.x, LAND_Y - .08, mid.z, yaw);
          }
        }
        addBatch(acc, '古琴台 · 外垣条石台明与临湖石驳岸', '古琴台', plinthStone, 'BankStone');
        addBatch(bankAcc, '古琴台 · 临月湖亲水石阶条石', '古琴台', wetBaseStone, 'ShoreStone');
        addRectAo('古琴台 · 外垣接触墨晕', '古琴台', qintai, -20.8, 20.8, -16.8, 18.2, .95);
      }

      // 10. 江汉关 · 花岗岩基座散水与沿江石槛
      {
        const box = new THREE.Box3().setFromObject(customs);
        const cx = (box.min.x + box.max.x) * .5, cz = (box.min.z + box.max.z) * .5;
        const hw = (box.max.x - box.min.x) * .5, hd = (box.max.z - box.min.z) * .5;
        const lx = Math.max(8, hw / customs.scale.x * .62), lz = Math.max(8, hd / customs.scale.z * .62);
        const acc = new Acc();
        for (const [[ax, az], [bx, bz]] of rectPerimeter(customs, -lx, lx, -lz, lz, null, 4.0)) {
          const pa = plan(customs, ax, az), pb = plan(customs, bx, bz), mid = pa.clone().lerp(pb, .5);
          const gY = landHeightAt(mid), len = pa.distanceTo(pb) + .08, yaw = Math.atan2(pb.x - pa.x, pb.z - pa.z);
          acc.box(.66, .20, len, mid.x, gY + .03, mid.z, yaw);
        }
        addBatch(acc, '江汉关 · 花岗岩基座散水与沿江石槛', '江汉关', plinthCap, 'BankStone');
        addRectAo('江汉关 · 基座接触墨晕', '江汉关', customs, -lx - .35, lx + .35, -lz - .35, lz + .35, 1.1);
      }

      // 11. 汉口水塔 · 八角石基散水与街角护石
      {
        const acc = new Acc(), aoPts = [];
        const r = 4.6, g0 = landHeightAt(watertower.position);
        for (let i = 0; i < 8; i++) {
          const a0 = i / 8 * Math.PI * 2 + Math.PI / 8, a1 = (i + 1) / 8 * Math.PI * 2 + Math.PI / 8, am = (a0 + a1) * .5;
          const p0 = V(watertower.position.x + Math.sin(a0) * r, g0, watertower.position.z + Math.cos(a0) * r);
          const p1 = V(watertower.position.x + Math.sin(a1) * r, g0, watertower.position.z + Math.cos(a1) * r);
          const mid = p0.clone().lerp(p1, .5), len = p0.distanceTo(p1) + .08, yaw = Math.atan2(p1.x - p0.x, p1.z - p0.z);
          acc.box(.62, .22, len, mid.x, landHeightAt(mid) + .04, mid.z, yaw);
          // 街角护石
          acc.box(.32, .38, .32, p0.x, landHeightAt(p0) + .12, p0.z, yaw);
          aoPts.push(Object.assign(mid.clone(), { outDir: V(Math.sin(am), 0, Math.cos(am)) }));
        }
        addBatch(acc, '汉口水塔 · 八角石基散水与街角护石', '汉口水塔', plinthStone, 'BankStone');
        addAoLoop('汉口水塔 · 基座接触墨晕', '汉口水塔', aoPts, .90);
      }

      // 12. 东湖行吟阁 · 湖心洲青石驳岸与浸水石脚（远离两座步桥桥头 z=31.45 / -21.55）
      {
        const acc = new Acc();
        for (const [[ax, az], [bx, bz]] of rectPerimeter(xingyin, -7.2, 7.2, -11.5, 13.5, null, 2.8)) {
          const pa = plan(xingyin, ax, az), pb = plan(xingyin, bx, bz), mid = pa.clone().lerp(pb, .5);
          const len = pa.distanceTo(pb) + .05, yaw = Math.atan2(pb.x - pa.x, pb.z - pa.z);
          acc.box(.54, .78, len, mid.x, .10, mid.z, yaw);
        }
        addBatch(acc, '行吟阁 · 湖心洲青石驳岸与浸水石脚', '东湖听涛', wetBaseStone, 'ShoreStone');
      }
    }
    buildLandmarkPlinths();

    // 四处外围名胜轻量步径：贴合实测地面，配 walkEdge 供暮雪护边并登记 scenicWalk 放开近地镜头下限。
    function buildScenicWalks() {
      for (const site of [wuda, chutian, hongshan, qintai]) site.updateMatrixWorld(true);
      const scenicStone = hillsideStone.clone();
      scenicStone.uniforms = hillsideStone.uniforms;
      scenicStone.defines = { ...hillsideStone.defines, WALK_WEAR: 1 };
      app.cleanups.push(() => scenicStone.dispose());

      const RAIL_U = [-1, -.5, 0, .5, 1];
      function layScenicWalk(name, group, controls, widthAt) {
        if (controls.length < 2) return;
        const curve = new THREE.CatmullRomCurve3(controls, false, 'catmullrom', .5);
        const totalLen = Math.max(1, curve.getLength());
        const baseSteps = Math.max(24, Math.ceil(totalLen / .75));
        const sampleRow = t => {
          const center = curve.getPointAt(t);
          const tPrev = Math.max(0, t - .008), tNext = Math.min(1, t + .008);
          const prev = curve.getPointAt(tPrev), next = curve.getPointAt(tNext);
          const width = typeof widthAt === 'function' ? widthAt(t) : widthAt;
          const [left, right] = section(prev, next, center, width);
          const rails = RAIL_U.map(u => {
            const alpha = (u + 1) * .5;
            const p = left.clone().lerp(right, alpha);
            if (!onLand(p.x, p.z)) return null;
            p.y = landHeightAt(p) + .06;
            return p;
          });
          if (rails.some(p => !p)) return null;
          return { t, width, rails, center: rails[2].clone() };
        };
        const seedTs = Array.from({ length: baseSteps + 1 }, (_, i) => i / baseSteps);
        const rows = [];
        const appendSubdivided = (rA, rB, depth) => {
          if (depth < 3 && rB.t - rA.t > .004) {
            const rMid = sampleRow((rA.t + rB.t) * .5);
            if (rMid) {
              let maxDev = 0;
              for (let c = 0; c < RAIL_U.length; c++) {
                maxDev = Math.max(maxDev, Math.abs(rMid.rails[c].y - (rA.rails[c].y + rB.rails[c].y) * .5));
              }
              if (maxDev > .012) {
                appendSubdivided(rA, rMid, depth + 1);
                appendSubdivided(rMid, rB, depth + 1);
                return;
              }
            }
          }
          rows.push(rB);
        };
        let prevRow = null;
        for (const t of seedTs) {
          const cur = sampleRow(t);
          if (!cur) continue;
          if (!prevRow) rows.push(cur);
          else appendSubdivided(prevRow, cur, 0);
          prevRow = cur;
        }
        if (rows.length < 2) return;
        const cols = RAIL_U.length;
        const points = rows.flatMap(r => r.rails);
        const edges = rows.flatMap(() => RAIL_U);
        const indices = [];
        const tris = [];
        for (let i = 1; i < rows.length; i++) {
          for (let c = 0; c < cols - 1; c++) {
            const a = (i - 1) * cols + c, b = a + 1, d = i * cols + c, e = d + 1;
            const pA = points[a], pB = points[b], pD = points[d], pE = points[e];
            const midX = (pA.x + pB.x + pD.x + pE.x) * .25, midZ = (pA.z + pB.z + pD.z + pE.z) * .25;
            const targetY = onLand(midX, midZ) ? landHeightAt(V(midX, 0, midZ)) + .06 : (pA.y + pE.y) * .5;
            const splitAE = Math.abs((pA.y + pE.y) * .5 - targetY) <= Math.abs((pB.y + pD.y) * .5 - targetY);
            const candidates = splitAE ? [[a, d, e], [a, e, b]] : [[a, d, b], [b, d, e]];
            for (const [i0, i1, i2] of candidates) {
              if (triangleOnLand(points[i0].toArray(), points[i1].toArray(), points[i2].toArray())) {
                indices.push(i0, i1, i2);
                tris.push([i0, i1, i2]);
              }
            }
          }
        }
        if (!indices.length) return;
        // Guard interior convex crests so no triangle dips into underlying shoulder meshes.
        for (const [i0, i1, i2] of tris) {
          const p0 = points[i0], p1 = points[i1], p2 = points[i2];
          let lift = 0;
          for (const [w0, w1, w2] of [[1 / 3, 1 / 3, 1 / 3], [.5, .25, .25], [.25, .5, .25], [.25, .25, .5]]) {
            const qx = p0.x * w0 + p1.x * w1 + p2.x * w2;
            const qz = p0.z * w0 + p1.z * w1 + p2.z * w2;
            if (!onLand(qx, qz)) continue;
            const planeY = p0.y * w0 + p1.y * w1 + p2.y * w2;
            const need = landHeightAt(V(qx, 0, qz)) + .04 - planeY;
            if (need > lift) lift = need;
          }
          if (lift > 0) {
            const cap = Math.min(lift, .05);
            p0.y += cap; p1.y += cap; p2.y += cap;
          }
        }
        const geometry = new THREE.BufferGeometry();
        geometry.setAttribute('position', new THREE.Float32BufferAttribute(points.flatMap(p => p.toArray()), 3));
        geometry.setAttribute('walkEdge', new THREE.Float32BufferAttribute(edges, 1));
        geometry.setIndex(indices);
        geometry.computeVertexNormals();
        surface(name, group, scenicStone, 'Path', geometry);
        for (let i = 1; i < rows.length; i++) {
          cityGround.streets.push({
            a: rows[i - 1].center,
            b: rows[i].center,
            width: rows[i].width,
            group,
            name,
            scenicWalk: true,
            planted: true
          });
        }
      }

      layScenicWalk(
        '武大 · 樱道石阶',
        '珞珈山',
        [[0, 7.6], [0, 10.4], [-1.2, 13.0], [-8.5, 13.4], [-18.5, 14.2], [-30.0, 15.8], [-41.5, 18.0]]
          .map(([x, z]) => plan(wuda, x, z)),
        t => THREE.MathUtils.lerp(2.15, 1.85, t)
      );

      // The Moshan stair follows the landings of its own graded shoulder.
      // Keep separate vertices along each edge so the treads and risers do not share normals.
      function layMoshanStair({ rows }) {
        const name = '楚天台 · 登台石阶', group = '楚天台';
        const width = 7.28 * chutian.scale.x;
        const positions = [], indices = [], edges = [];
        const pave = (a, b, left = -1, right = 1) => {
          const v = positions.length / 3;
          for (const p of [a, b]) {
            for (const side of [left, right]) {
              positions.push(p.x + side * width / 2, p.y + .05, p.z);
              edges.push(side);
            }
          }
          indices.push(v, v + 2, v + 1, v + 1, v + 2, v + 3);
        };
        // Sample the centreline at both path joins. On the straight flights the shader
        // interpolates the same wear gradient between the two edges of each step.
        function landing(a, b) {
          pave(a, b, -1, 0);
          pave(a, b, 0, 1);
        }
        // Each landing and the tread that follows it form one continuous flat slab.
        let back = rows[0].p;
        for (let i = 1; i < rows.length; i++) {
          const a = rows[i - 1].p, { p: b, steps } = rows[i];
          for (let step = 1; step <= steps; step++) {
            const foot = a.clone().lerp(b, step / steps);
            const lip = foot.clone().setY(back.y);
            if (back === rows[0].p) landing(back, lip);
            else pave(back, lip);
            pave(lip, foot);
            back = foot;
          }
          cityGround.streets.push({ a, b, width, group, name, scenicWalk: true, planted: true });
        }
        landing(back, rows.at(-1).p);
        const geometry = new THREE.BufferGeometry();
        geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
        geometry.setAttribute('walkEdge', new THREE.Float32BufferAttribute(edges, 1));
        geometry.setIndex(indices);
        geometry.computeVertexNormals();
        surface(name, group, scenicStone, 'Path', geometry);
      }
      layMoshanStair(moshanStair);

      layScenicWalk(
        '宝通禅寺 · 山门石阶',
        '宝通禅寺',
        [[0, 10.5], [0, 18.1], [0, 29.1], [0, 31.8], [1.0, 33.0], [1.6, 33.8]]
          .map(([x, z]) => plan(hongshan, x, z)),
        t => THREE.MathUtils.lerp(2.15, 1.90, t)
      );

      const moonLakeIdx = GEO.lakes.findIndex(lake => lake.name === '月湖');
      if (moonLakeIdx >= 0) {
        const ring = LAKES[moonLakeIdx];
        const closed = ring.length > 1 && ring[0][0] === ring[ring.length - 1][0] && ring[0][1] === ring[ring.length - 1][1]
          ? ring.slice(0, -1) : ring;
        const m = closed.length;
        const inShoreWindow = ([x, z]) => {
          const lateral = x - qintai.position.x;
          return lateral >= -42 && lateral <= 0 && z <= qintai.position.z - 8 && z >= qintai.position.z - 30;
        };
        const firstOut = closed.findIndex(p => !inShoreWindow(p));
        const start = firstOut < 0 ? 0 : (firstOut + 1) % m;
        const shoreControls = [];
        for (let step = 0; step < m; step++) {
          const idx = (start + step) % m;
          const [x, z] = closed[idx];
          if (!inShoreWindow([x, z])) {
            if (shoreControls.length) break;
            continue;
          }
          const prev = closed[(idx - 1 + m) % m], next = closed[(idx + 1) % m];
          const dx = next[0] - prev[0], dz = next[1] - prev[1], len = Math.hypot(dx, dz);
          if (len < 1e-4) continue;
          const dir = V(-dz / len, 0, dx / len);
          if (!onLand(x + dir.x * .62, z + dir.z * .62)) dir.negate();
          const p = V(x, 0, z).addScaledVector(dir, 2.25);
          if (onLand(p.x, p.z)) shoreControls.push(p);
        }
        const filtered = shoreControls.filter((_, i) => i === 0 || i === shoreControls.length - 1 || i % 2 === 0);
        layScenicWalk('古琴台 · 临月湖曲径', '古琴台', filtered, 1.36);
      }
    }
    buildScenicWalks();

    // Cap the stepped edges and return their outer sides into the sloping soil.
    for (const sign of [-1, 1]) {
      const edge = sign * 3.64 * chutian.scale.x;
      const rows = moshanStair.rows.slice(0, -2).map(({ p }) => [0, .24].map(dx =>
        V(p.x + edge + sign * dx, p.y + .25, p.z)).sort((a, b) => a.x - b.x));
      ribbon('磨山 · 石阶压边', '楚天台', curb, 'BankStone', rows, p => p.y - .33);
    }
  }
  buildLandmarkGrounds();
