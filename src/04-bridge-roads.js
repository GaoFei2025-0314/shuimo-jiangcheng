  // Both approaches fade from the exported deck pigment to the city street finish.
  const approachPaving = (() => {
    const asphalt = M.bankPath.clone();
    asphalt.uniforms = { ...M.bankPath.uniforms,
      deckInk: architectureMaterials.deck.uniforms.uInk,
      deckPaper: architectureMaterials.deck.uniforms.uPaper,
    };
    asphalt.vertexShader = 'attribute float deckPigment; attribute float jointSky; varying float vDeckPigment; varying float vJointSky;\n' + asphalt.vertexShader
      .replace('vW = w.xyz;', 'vDeckPigment = deckPigment; vJointSky = jointSky; vW = w.xyz;');
    asphalt.fragmentShader = 'varying float vDeckPigment; varying float vJointSky; uniform vec3 deckInk, deckPaper;\n' + asphalt.fragmentShader
      .replace('1., uTone),', '1., mix(uTone, .04, vDeckPigment)),')
      .replace('vec3 col = kmMix(uPaper, uInk, 1. - tone);',
        `vec3 deckCol = kmMix(deckPaper, deckInk, 1. - tone) * mix(.62, 1., vJointSky);
        if (uCun < .5) {
          float sunFace = smoothstep(.74, .98, dot(n, normalize(uLight)) * .5 + .5);
          float grazing = 1. - abs(dot(n, normalize(uCam - vW)));
          float sunRim = sunFace * smoothstep(.35, .85, vJointSky) * smoothstep(.18, .78, grazing) * (1. - max(uSnow, uRain));
          deckCol = mix(deckCol, vec3(.78, .66, .48), sunRim * (.09 + .025 * uAutumn));
        }
        vec3 col = mix(kmMix(uPaper, uInk, 1. - tone), deckCol, vDeckPigment);`);
    return asphalt;
  })();

  function vergeWash(tone, colors) {
    const ink=inkMat(tone,false,colors);
    ink.vertexShader='attribute float vergeCover; varying float vVergeCover;\n'+
      ink.vertexShader.replace('vW = w.xyz;','vVergeCover = vergeCover; vW = w.xyz;');
    ink.fragmentShader='varying float vVergeCover;\n'+
      ink.fragmentShader.replace('vec4(col, 1.);',`vec4(col, vVergeCover *
          (.88 + .12 * vnoise(vW.xz * .63))); `);
    ink.transparent=true;
    ink.depthWrite=false;
    return ink;
  }

  /* 鹦鹉洲大桥 · 从现有桥面断面接续两岸车行道与人行道。 */
  function yingwuzhouJunction(side) {
    yingwuzhou.updateMatrixWorld(true);
    return yingwuzhou.localToWorld(V(side < 0 ? 0 : 4.8, 0, side * 150));
  }

  function yingwuzhouNorthStreetEnd(side) {
    yingwuzhou.updateMatrixWorld(true);
    return yingwuzhou.localToWorld(V(side < 0 ? 18 : 28.8, 0, side * 150));
  }

  const yingwuzhouRiverWalkEnds = new Map();

  function buildYingwuzhouRoads(route, reservePath, lot) {
    yingwuzhou.updateMatrixWorld(true);
    const ywzDeck = yingwuzhou.children.find(n => n.material === architectureMaterials.deck && !n.isInstancedMesh);
    ywzDeck?.updateMatrixWorld(true);
    const ywzDeckPos = ywzDeck?.geometry.getAttribute('position');
    const ywzDeckSky = ywzDeck?.geometry.getAttribute('skyVisibility');
    function ywzJointSky(row) {
      if (!ywzDeckPos || !ywzDeckSky) return [.92, .92];
      const pt = V(0, 0, 0), hits = [];
      const alongX = -row.nz, alongZ = row.nx;
      for (let i = 0; i < ywzDeckPos.count; i++) {
        pt.fromBufferAttribute(ywzDeckPos, i).applyMatrix4(ywzDeck.matrixWorld);
        const dx = pt.x - row.center.x, dz = pt.z - row.center.z;
        if (Math.abs(pt.y - row.y) > .08 || Math.abs(dx * alongX + dz * alongZ) > .15) continue;
        hits.push({ off: dx * row.nx + dz * row.nz, sky: ywzDeckSky.getX(i) / 255 });
      }
      hits.sort((a, b) => a.off - b.off);
      if (hits.length < 2 || hits.at(-1).off - hits[0].off < 1) return [.92, .92];
      const a = hits[0], b = hits.at(-1), span = b.off - a.off;
      return [-row.half, row.half].map(off =>
        THREE.MathUtils.lerp(a.sky, b.sky, THREE.MathUtils.clamp((off - a.off) / span, 0, 1))
      );
    }
    const group = '鹦鹉洲长江大桥';
    const lanePaint = inkMat(.04, false, ['#c7c0a9', '#eee5d0']);
    const grassWash = vergeWash(.24,['#807d65','#ccc6aa']);
    const dryWash = vergeWash(.34,['#97896f','#d7ccb3']);
    const toeStone = inkMat(.18, false, ['#71675a', '#ab9c83']);
    const step = .65, run = 50, count = Math.ceil(run / step);
    const toWorld = (x, z) => yingwuzhou.localToWorld(V(x, 0, z));
    // Match the same 1/128-unit encoding used by the exported bridge mesh.
    const encoded = value => Math.round(value * 128) / 128;
    const deckY = yingwuzhou.position.y + encoded(7.70 - (100 - 71.5) * .095);
    const deckEdge = encoded(15.47 / 2);
    const deckThickness = encoded(.43);
    const junctionHalf = 5.2;
    for (const side of [-1, 1]) {
      const bank = side < 0 ? '汉阳' : '武昌';
      const name = '鹦鹉洲' + bank + '引道';
      const junction = yingwuzhouJunction(side);
      const rampGround = (x, z) => plantingSurface(x, z) ?? terrainTop(x, z);
      const junctionY = terrainTop(junction.x, junction.z) + .068;
      const smooth = THREE.MathUtils.smoothstep;
      const mix = THREE.MathUtils.lerp;
      const nodes = Array.from({length: count + 1}, (_, i) => {
        const t = i / count, z = 100 + t * run;
        const center = toWorld(side < 0 ? 0 : 4.8 * smooth(t, .25, .88), side * z);
        const taper = smooth(t, .11, .91);
        // Match the exported main-span deck slope (-0.095 in local z) so quantized lighting never steps across z = ±100.
        const y = mix(deckY, junctionY, smooth(t, 0, 1)) - (.095 * yingwuzhou.scale.y) * run * t * (1-t) ** 2;
        return { center, y, half: mix(deckEdge, junctionHalf, taper), taper, z };
      });
      const rows = nodes.map((node, i) => {
        const a = nodes[Math.max(0, i-1)].center, b = nodes[Math.min(count, i+1)].center;
        const dx = b.x-a.x, dz = b.z-a.z, length = Math.hypot(dx,dz);
        return { ...node, nx: dz/length, nz: -dx/length };
      });
      const point = (row, x, y) => [row.center.x+row.nx*x, y, row.center.z+row.nz*x];
      const pavement = row => [point(row,-row.half,row.y), point(row,row.half,row.y)];
      function ribbon(sections, vertices, indices) {
        const first = vertices.length / 3;
        for (const section of sections) vertices.push(...section.flat());
        for (let i=0;i<sections.length-1;i++) {
          const a=first+i*2;
          indices.push(a,a+2,a+1,a+1,a+2,a+3);
        }
      }
      function strip(section, start, end, vertices, indices) {
        ribbon(rows.slice(start,end+1).map(section),vertices,indices);
      }
      function solid(sections, vertices, indices) {
        const first = vertices.length / 3;
        for (const section of sections) vertices.push(...section.flat());
        const last = first + (sections.length-1)*4;
        indices.push(first,first+2,first+1,first,first+3,first+2);
        for (let start=first;start<last;start+=4) {
          for (let j=0;j<4;j++) {
            const a=start+j, b=start+(j+1)%4;
            indices.push(a,b,a+4,b,b+4,a+4);
          }
        }
        indices.push(last,last+1,last+2,last,last+2,last+3);
      }
      function show(label, material, ink, vertices, indices, pigment, cover, skyAttr) {
        const shape = new THREE.BufferGeometry();
        shape.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));
        if (pigment) shape.setAttribute('deckPigment',new THREE.Float32BufferAttribute(pigment,1));
        if (cover) shape.setAttribute('vergeCover',new THREE.Float32BufferAttribute(cover,1));
        if (skyAttr) shape.setAttribute('jointSky',new THREE.Float32BufferAttribute(skyAttr,1));
        if (ink.defines?.ARCHITECTURE_AO) {
          shape.setAttribute('skyVisibility',new THREE.BufferAttribute(new Float32Array(vertices.length/3).fill(.92),1));
        }
        shape.setIndex(indices);
        shape.computeVertexNormals();
        const mesh = new THREE.Mesh(shape,ink);
        mesh.name = name + ' · ' + label;
        mesh.userData.landscapeSurface = { group, name:mesh.name, material };
        scene.add(mesh);
      }

      const road = [], roadTris = [], base = [], baseTris = [];
      const grass = [], grassTris = [], earth = [], earthTris = [], edging = [], edgingTris = [];
      const grassCover = [], earthCover = [];
      const courses = [], courseTris = [];
      function landOnly(vertices, indices) {
        const visible = [];
        for (let i=0;i<indices.length;i+=3) {
          const face = indices.slice(i,i+3);
          if (triangleOnLand(...face.map(j => vertices.slice(j*3,j*3+3)))) visible.push(...face);
        }
        return visible;
      }
      strip(pavement,0,count,road,roadTris);
      for (const direction of [-1,1]) {
        // A stone retaining face embeds in sampled land and disappears into the last grade.
        strip(row => {
          const top = point(row,direction*row.half,row.y);
          const ground = rampGround(top[0],top[2]);
          const toe = point(row,direction*(row.half+Math.max(0,row.y-ground)*.36), row.y);
          toe[1] = Math.min(row.y-.03,rampGround(toe[0],toe[2])-.035);
          return direction < 0 ? [toe,top] : [top,toe];
        },0,count,base,baseTris);

        // Low grass folds climb partway up the retaining slope and thin into sampled ground.
        const profile = (row, i) => {
          const edge = point(row,direction*row.half,row.y);
          const rise = Math.max(0,row.y-rampGround(edge[0],edge[2]));
          const toe = row.half+rise*.36;
          const wave = .52+.28*Math.sin(i*.42+direction*1.4+side)+.18*Math.cos(i*.19-side);
          const taper = smooth(i,2,13)*(1-smooth(i,count*.70,count*.88));
          const toGround = (offset, lift) => {
            const p = point(row,direction*offset,row.y);
            p[1] = rampGround(p[0],p[2])+lift;
            return p;
          };
          const inner = toGround(toe-rise*(.07+.10*wave)*taper,.04);
          inner[1] += rise*(.22+.32*wave)*taper;
          const hump = toGround(toe+(.95+.68*wave)*taper,.026+.24*taper);
          const fringe = toe+(2.55+1.45*wave)*taper;
          const verge = toGround(fringe,.024);
          const bare = toGround(fringe+(.85+.42*Math.sin(i*.24+side*direction))*taper,.016);
          return { inner,hump,verge,bare };
        };
        // Bed the riverward end of both banks' ramps in short, staggered granite courses, leaving i=14..24 open for the riverside underpass portal.
        for (let course=0;course<4;course++) {
          const stop=34-course*6+(direction>0?2:0);
          for (let first=3+(course%2)*2;first+3<=stop;first+=5) {
            const endIdx = Math.min(stop, first + 5);
            if (first < 24 && endIdx > 14) continue;
            const sections=[first,endIdx].map((i,end)=>{
              const row=rows[i], edge=point(row,direction*row.half,row.y);
              const ground=rampGround(edge[0],edge[2]);
              const bottom=ground+.055+course*.43;
              const top=Math.min(bottom+.40+.035*Math.sin(first*1.7+course),row.y-.30);
              if (top<bottom+.20) return null;
              const section=(height,projection)=>point(row,direction*(row.half+(row.y-height)*.36+projection),height);
              const ledge=.30+.055*Math.sin(i*.74+course)+.095*(3-course);
              const corners=[section(bottom,-.06),section(bottom,ledge+.05),section(top,ledge),section(top,-.06)];
              const shift=end?-.035:.035;
              for (const q of corners) { q[0]-=row.nz*shift;q[2]+=row.nx*shift; }
              return direction>0?corners:corners.reverse();
            });
            if (sections.every(Boolean)) solid(sections,courses,courseTris);
          }
        }
        const heels = rows.map(profile);
        const pair = (a,b) => direction < 0 ? [b,a] : [a,b];
        const edgeStart = Math.floor(count*.25), edgeEnd = Math.floor(count*.82);
        const banking = heels.slice(3,edgeEnd+1);
        function washBand(from,to,innerCover,outerCover,positions,indices,coverage) {
          const sections = banking.map((p,i) => {
            const endFade = smooth(Math.min(i,banking.length-1-i),0,6);
            coverage.push(...pair(innerCover*endFade,outerCover*endFade));
            return pair(p[from],p[to]);
          });
          ribbon(sections,positions,indices);
        }
        washBand('inner','hump',.97,.95,grass,grassTris,grassCover);
        washBand('hump','verge',.95,.41,grass,grassTris,grassCover);
        washBand('verge','bare',.41,0,earth,earthTris,earthCover);
        for (let first=edgeStart+(direction===side ? 4 : 0);first<edgeEnd;first+=13) {
          if (first < 25 && first + 5 > 13) continue;
          const ledge = heels.slice(first,Math.min(first+5,edgeEnd)+1);
          if (ledge.length < 3) continue;
          ribbon(ledge.map(({hump,verge},i) => {
            const raised = i>0 && i<ledge.length-1;
            const inner = V(...hump).lerp(V(...verge),raised ? .62 : .85);
            const outer = V(...hump).lerp(V(...verge),raised ? .96 : .92);
            inner.y += raised ? .13 : .025;
            outer.y += raised ? .065 : .015;
            return pair(inner.toArray(),outer.toArray());
          }),edging,edgingTris);
        }
      }
      const pigment = rows.flatMap(row => {
        const ink = 1 - smooth(row.z,101.5,148);
        return [ink,ink];
      });
      const [skyL, skyR] = ywzJointSky(rows[0]);
      const jointSky = rows.flatMap(() => [skyL, skyR]);
      show('车行面','ApproachPaving',approachPaving,road,roadTris,pigment,null,jointSky);
      show('坡脚挡面','BankStone',M.bankStone,base,baseTris);
      if (courses.length) show('临江端错缝石护脚','ShoreStone',M.bankStone,courses,courseTris);
      show('坡脚草土','BankGrass',grassWash,grass,landOnly(grass,grassTris),null,grassCover);
      show('坡脚露土','Path',dryWash,earth,landOnly(earth,earthTris),null,earthCover);
      show('坡脚石缘','BankStone',toeStone,edging,landOnly(edging,edgingTris));

      // A short abutment closes the exposed end of the two retaining faces below the deck.
      const abutment=[], abutmentTris=[];
      const joint = rows[0];
      const reach = 1.35;
      const bridgeSeat = {
        ...joint, center:joint.center.clone().add(V(joint.nz*reach,0,-joint.nx*reach)),
        y:deckY+.095*reach/yingwuzhou.scale.z,
      };
      const abutmentSections = [bridgeSeat,rows[1]].map((row,i) => {
        const topY = row.y-deckThickness, topHalf = row.half-.04;
        const bottom = [-1,1].map(direction => {
          const edge = point(row,direction*row.half,row.y);
          const grade = rampGround(edge[0],edge[2]);
          const flare = i===0 ? .20 : Math.max(0,row.y-grade)*.36;
          const p = point(row,direction*(topHalf+flare),topY);
          p[1] = Math.min(topY-.10,rampGround(p[0],p[2])-.12);
          return p;
        });
        return [...bottom,point(row,topHalf,topY),point(row,-topHalf,topY)];
      });
      solid(abutmentSections,abutment,abutmentTris);
      show('桥台端墙','Masonry',architectureMaterials.stone,abutment,abutmentTris);

      const walks=[], walkTris=[], returns=[], returnTris=[], marks=[], markTris=[];
      const rails=[], railTris=[];
      const turnStart = count - 8;
      const forward = rows[count].center.clone().sub(rows[count-1].center).normalize();
      const railEnd = rows.findIndex((row,i) => i >= count*.30 &&
        row.y-rampGround(row.center.x,row.center.z)<.45);
      const rectangle = (row,x,y,half,height) => [
        point(row,x-half,y),point(row,x+half,y),point(row,x+half,y+height),point(row,x-half,y+height),
      ];
      for (const direction of [-1,1]) {
        const walk = row => {
          const outer = mix(encoded(7.15 + .93 / 2), junctionHalf - .06, row.taper);
          const inner = mix(encoded(7.15 - .93 / 2), junctionHalf - .80, row.taper);
          const y = row.y + mix(encoded(.15),.045,smooth(row.z,140,150));
          return direction<0 ? [point(row,-outer,y),point(row,-inner,y)] :
            [point(row,inner,y),point(row,outer,y)];
        };
        strip(walk,0,turnStart,walks,walkTris);
        strip(row => {
          const [a,b]=walk(row);
          const top = direction < 0 ? b : a;
          const bottom = [top[0],row.y-.015,top[2]];
          return direction < 0 ? [top,bottom] : [bottom,top];
        },0,turnStart,walks,walkTris);

        // Carry the existing paired steel rails onto the raised sidewalk, then lower the handrail.
        const lastRail = railEnd > 0 ? railEnd : turnStart;
        const railRows = rows.slice(0,lastRail+1);
        const railX = row => direction*mix(encoded(7.63),junctionHalf-.14,row.taper);
        const drop = i => smooth(i/lastRail,.68,1)*.47;
        for (const height of [.29,.99]) {
          solid(railRows.map((row,i) => rectangle(row,railX(row),row.y+height-.11-
            drop(i)*(height>.5 ? 1 : .13),.065,.11)),rails,railTris);
        }
        const posts = railRows.filter((_,i) => i%3===1 && i<lastRail-1);
        posts.push(railRows.at(-1));
        for (const row of posts) {
          const i = railRows.indexOf(row);
          const top = row.y+.97-drop(i);
          const bottom = row.y+mix(encoded(.15),.045,smooth(row.z,140,150))-.04;
          solid([-.066,.066].map(along => rectangle({
            ...row, center:row.center.clone().add(V(-row.nz*along,0,row.nx*along)),
          },railX(row),bottom,.052,top-bottom)),rails,railTris);
        }

        // Each sidewalk curves away from the crossing, then lowers beside the cross street.
        const first = walk(rows[turnStart]);
        const a = V(...first[0]).lerp(V(...first[1]),.5);
        const outward = V(rows[count].nx * direction,0,rows[count].nz * direction);
        const crossStreetHalf = direction === side ? 1.95 : 1.625;
        const landing = junction.clone().addScaledVector(forward,-crossStreetHalf-.36).addScaledVector(outward,9);
        const curve = new THREE.CubicBezierCurve3(a, a.clone().addScaledVector(forward,1.45),
          landing.clone().addScaledVector(outward,-3.4).setY(a.y), landing.clone().setY(a.y));
        const corners = [first];
        for (let i=1;i<=15;i++) {
          const t=i/15, p=curve.getPoint(t), along=curve.getTangent(t);
          const half=mix(.37,.32,smooth(t,.65,1));
          const grade=terrainTop(p.x,p.z);
          p.y=mix(a.y,grade+.03,smooth(t,.04,1));
          const across=V(along.z,0,-along.x).normalize().multiplyScalar(half);
          corners.push([p.clone().sub(across).toArray(),p.clone().add(across).toArray()]);
        }
        if (direction === side) {
          yingwuzhouRiverWalkEnds.set(side, {
            edge: corners.at(-1).map(p => V(...p)),
            previous: corners.at(-2).map(p => V(...p)),
          });
        }
        ribbon(corners,returns,returnTris);
        ribbon(corners.map(([left,right])=>{
          const top=direction<0 ? right : left;
          const base=[top[0],terrainTop(top[0],top[2])-.025,top[2]];
          return direction<0 ? [top,base] : [base,top];
        }),returns,returnTris);
        for (const lane of [1,2,3]) {
          // The outer bridge lane merges on the ramp. Two lanes feed each side of the junction.
          const end = lane===1 ? count-7 : Math.floor(count*(lane===2 ? .88 : .59));
          for (let start=1;start<end;start+=7) {
            strip(row => {
              const x = direction*lane*mix(2,1.52,row.taper), y = row.y+.016;
              return [point(row,x-.038,y),point(row,x+.038,y)];
            },start,Math.min(start+3,end),marks,markTris);
          }
        }
      }
      const medianEnd = Math.floor(count*.27);
      strip(row => {
        const taper = smooth(row.z,100,114), half = mix(encoded(.24),.045,taper);
        const y = row.y + mix(encoded(.10),.022,taper);
        return [point(row,-half,y),point(row,half,y)];
      },0,medianEnd,marks,markTris);
      strip(row => [point(row,-.045,row.y+.022),point(row,.045,row.y+.022)],medianEnd,count-5,marks,markTris);
      for (let bar=-9;bar<=9;bar++) {
        const x = bar*.43;
        strip(row => [point(row,x-.13,row.y+.018),point(row,x+.13,row.y+.018)],count-5,count-3,marks,markTris);
      }
      const medianRailRows = rows.slice(0, 11);
      solid(medianRailRows.map((row, i) => rectangle(row, 0, row.y + mix(.67, .06, smooth(i / 10, 0, 1)), .040, .09)), rails, railTris);
      for (const i of [0, 4, 8]) {
        const row = medianRailRows[i];
        const bottom = row.y + .04;
        const top = row.y + mix(.67, .06, smooth(i / 10, 0, 1)) + .07;
        solid([-.052, .052].map(along => rectangle({
          ...row, center: row.center.clone().add(V(-row.nz * along, 0, row.nx * along)),
        }, 0, bottom, .044, top - bottom)), rails, railTris);
      }
      show('引桥步道护栏','SuspensionOrange',architectureMaterials.suspensionOrange,rails,railTris);
      show('路缘与人行道','BankStone',M.bankStone,walks,walkTris);
      show('横街人行转角','BankStone',M.bankStone,returns,returnTris);
      for (let i=0;i<count;i++) {
        reservePath({a:rows[i].center,b:rows[i+1].center,width:2*rows[i].half,group,name});
      }

      const streetGroup = bank+'桥头街坊';
      const offset = side < 0 ? 0 : 4.8;
      const street = (x,z) => toWorld(offset+x,side*z);
      const innerJunction = street(side < 0 ? 3 : 2.7, side < 0 ? 200 : 203);
      const streetName = side < 0 ? '马鹦路与鹦鹉大道路口' : '复兴路街口';
      const receiving = route({ name:streetName, group:streetGroup, width:5.8, entryHeight:junctionY,
        widthAt: distance => mix(junctionHalf*2,5.8,smooth(distance,10,29)),
        points:[junction,street(0,157),street(2,174),street(4,188),innerJunction], connect:true });
      if (receiving) {
        // Use the street's own sampled cross sections so the paint follows the road crown.
        function receivingMark(section, offset) {
          const [left, center, right] = section;
          const edge = offset < 0 ? left : right;
          const u = Math.abs(offset);
          return [mix(center[0],edge[0],u),mix(center[1],edge[1],u)+.018,mix(center[2],edge[2],u)];
        }
        ribbon(receiving.slice(3,-2).map(section =>
          [-.014,.014].map(offset => receivingMark(section,offset))),marks,markTris);
        for (const direction of [-1,1]) {
          for (let start=3;start<Math.min(19,receiving.length-2);start+=3) {
            ribbon(receiving.slice(start,start+2).map(section =>
              [direction*.30-.012,direction*.30+.012].map(offset => receivingMark(section,offset))),marks,markTris);
          }
        }
      }
      show('车道线','RoadPaint',lanePaint,marks,markTris);
      route({ name:bank+'桥头横街', group:streetGroup, width:3.9, entryHeight:junctionY, junctionLift:.016,
        points:[junction,yingwuzhouNorthStreetEnd(side)] });
      // The smaller branch returns to the inland street instead of stopping in the field.
      const returnLane = [junction, street(-17,150), street(-22,156), street(-23,169),
        street(-19,183), street(-12,195), innerJunction];
      // Round the lane corners inside the block while keeping the two street mouths fixed.
      const lane = [returnLane[0]];
      for (let i=1; i<returnLane.length-1; i++) {
        const corner = returnLane[i];
        const toward = next => corner.clone().lerp(next, Math.min(.30,3.0/corner.distanceTo(next)));
        const bend = new THREE.QuadraticBezierCurve3(toward(returnLane[i-1]),corner,toward(returnLane[i+1]));
        lane.push(...bend.getPoints(5));
      }
      lane.push(innerJunction);
      route({ name:bank+'桥头里巷', group:streetGroup, width:3.25, entryHeight:junctionY, junctionLift:.016, points:lane });

      // The cross street feeds a low sidewalk alongside the receiving street and shopfront courts.
      const footway = new THREE.CatmullRomCurve3(
        [[8.4,150],[7.3,155],[7.8,166],[8.8,177],[8.7,184],[6.9,188]].map(([x,z])=>street(x,z)));
      route({name:bank+'桥头步道',group:bank+'桥头步行环境',planted:true,width:1.34,material:'BankStone',surfaceLift:.014,
        points:footway.getSpacedPoints(Math.ceil(footway.getLength()/1.2))});
      const court=[], courtTris=[];
      function forecourt(x,z) {
        const stations = [-2.35,-1.15,0,1.15,2.35].map((along,i) => {
          const inset = i===0 || i===4 ? .38 : 0;
          const near = street(x-2.6+inset,z+along);
          const far = street(x+1.68-inset,z+along);
          const section = [near,far].map(p => [p.x,terrainTop(p.x,p.z)+.088,p.z]);
          return side < 0 ? section.reverse() : section;
        });
        ribbon(stations,court,courtTris);
      }

      // Staggered shopfronts leave open sightlines toward the deck and mark the smaller street.
      const fronts = side < 0 ? [
        [-15,118],[-13,130],[14,139],[10,159],[15,174,10.8],[-10,162],[-12,176],
        [-29,156],[-32,169],[-29,183],[-18,201],[11,190],[-9,185]
      ] : [
        [-14,111],[13,117],[-16,126],[16,130],[-15,139],[16,140],[14,159,9.9],
        [15,173,10.7],[14,187],[-11,161],[-13,176],[-8,184],[-29,156],
        [-33,169],[-28,184],[-21,197],[-10,206],[13,207],[-12,193]
      ];
      for (const [i,[x,z,yardX]] of fronts.entries()) {
        const p = street(x,z);
        const toward = street(x + (x < 0 ? 1 : -1),z);
        const yaw = Math.atan2(toward.x-p.x,toward.z-p.z);
        const scale = yardX ? .60 : .67 + .10 * (1 + Math.sin(i*2.3));
        const height = (yardX ? .45 : side < 0 ? .47 : .52) + .14 * (1 + Math.sin(i*1.77));
        if (lot(i%5===3 ? 'arcade' : 'lane',p,yaw,scale,height) && yardX) {
          forecourt(yardX,z);
        }
      }
      // The existing Hanyang wharf warehouse also opens onto this sidewalk.
      if (side < 0) forecourt(10.1,161.3);
      show('房前院落','Path',M.bankPath,court,landOnly(court,courtTris));
      for (const [x,z] of [[-11,119],[11,126],[-10,140],[9,145],[10,155],[-9,162],[9,180],
        [-27,160],[-27,175],[-20,192]]) cityGround.verges.push(street(x,z));
      for (const [x,z] of [[-12,117],[-12,123],[12.1,130],[10,143],[11,146],[10.6,153],
        [-9.6,168],[11.3,180],[11.6,183]]) cityGround.bridgeGardens.push(street(x,z));
    }
  }

  /* 两座跨江大桥 · 桥岸土木交界构造（台基踏道、八字翼墙、廊下穿券、京广铁路路堑洞门、锚碇台院、条石驳岸、抛石护坦与接地暗墨）。 */
  function buildBridgeShoreArticulation() {
    bridge.updateMatrixWorld(true);
    yingwuzhou.updateMatrixWorld(true);

    const graniteMat = inkMat(.24, false, ['#787262', '#cbc0aa']);
    const copingMat = inkMat(.41, false, ['#867d68', '#e1d5bd']);
    const portalDarkMat = inkMat(.12, false, ['#433d34', '#696053']);
    const ballastMat = inkMat(.17, false, ['#666155', '#a19886']);
    const railSteelMat = inkMat(.08, false, ['#494742', '#757067']);
    const undercroftMat = inkMat(.28, false, ['#787263', '#cbc2ac']);
    undercroftMat.defines = { ...undercroftMat.defines, WALK_WEAR: 1 };
    undercroftMat.vertexShader = 'attribute float walkAlpha; varying float vWalkAlpha;\n' +
      undercroftMat.vertexShader.replace('vW = w.xyz;', 'vWalkAlpha = walkAlpha; vW = w.xyz;');
    undercroftMat.fragmentShader = 'varying float vWalkAlpha;\n' +
      undercroftMat.fragmentShader.replace('gl_FragColor = vec4(col, 1.);',
        'gl_FragColor = vec4(col, vWalkAlpha * (1. - .18 * smoothstep(.78, 1., abs(vWalkEdge))) * (.90 + .10 * vnoise(vW.xz * .75)));');
    undercroftMat.transparent = true;
    undercroftMat.depthWrite = false;
    const riprapMat = inkMat(.15, false, ['#636b60', '#a5a796']);
    riprapMat.defines = { ...riprapMat.defines, TIDAL_STONE: 1 };
    const approachGrassWash = vergeWash(.24, ['#807d65', '#ccc6aa']);
    const contactWashMat = vergeWash(.17, ['#4f493d', '#7a705e']);
    const ochreWashMat = vergeWash(.35, ['#918168', '#d7cab0']);
    const celadonWashMat = vergeWash(.28, ['#858168', '#d1cbb0']);
    app.cleanups.push(() => {
      graniteMat.dispose(); copingMat.dispose(); portalDarkMat.dispose();
      ballastMat.dispose(); railSteelMat.dispose(); undercroftMat.dispose();
      riprapMat.dispose(); approachGrassWash.dispose(); contactWashMat.dispose();
      ochreWashMat.dispose(); celadonWashMat.dispose();
    });

    const groundAt = (x, z) => onLand(x, z) ? (plantingSurface(x, z) ?? terrainTop(x, z)) : -.28;
    const contactPos = [], contactCov = [], contactIdx = [];

    function emitMesh(name, group, materialKey, mat, geometry) {
      if (!geometry) return null;
      const count = geometry.index ? geometry.index.count : (geometry.attributes.position?.count ?? 0);
      if (!count) { geometry.dispose(); return null; }
      const mesh = new THREE.Mesh(geometry, mat);
      mesh.name = name;
      mesh.userData.landscapeSurface = { group, name, material: materialKey };
      mesh.userData.bridgeShoreArticulation = true;
      scene.add(mesh);
      return mesh;
    }

    function emitAcc(name, group, materialKey, mat, acc) {
      if (!acc.l.length) return null;
      return emitMesh(name, group, materialKey, mat, acc.mesh(mat, false).geometry);
    }

    function pushUpTri(indices, pts, a, b, c) {
      const p = pts[a], q = pts[b], r = pts[c];
      if ((q.x - p.x) * (r.z - p.z) - (q.z - p.z) * (r.x - p.x) < 0) indices.push(a, b, c);
      else indices.push(a, c, b);
    }

    function pushOutQuad(indices, pts, b0, b1, t1, t0, cx, cz) {
      const p0 = pts[b0], p1 = pts[b1], q0 = pts[t0];
      const e1x = p1.x - p0.x, e1y = p1.y - p0.y, e1z = p1.z - p0.z;
      const e2x = q0.x - p0.x, e2y = q0.y - p0.y, e2z = q0.z - p0.z;
      const nx = e1y * e2z - e1z * e2y, nz = e1z * e2x - e1x * e2z;
      const mx = (p0.x + p1.x) * .5 - cx, mz = (p0.z + p1.z) * .5 - cz;
      if (nx * mx + nz * mz >= 0) indices.push(b0, b1, t1, b0, t1, t0);
      else indices.push(b0, t1, b1, b0, t0, t1);
    }

    // Loft a convex/star-shaped 2D footprint [x, z][] from skirted bottom into ground up to topY(x, z).
    function addSkirtedPlinth(ptsArr, idxArr, footprint, topAt, bottomDrop = .20) {
      const n = footprint.length;
      if (n < 3) return;
      let cx = 0, cz = 0, topSum = 0;
      for (const [x, z] of footprint) { cx += x / n; cz += z / n; }
      const base = ptsArr.length;
      for (const [x, z] of footprint) {
        const ty = typeof topAt === 'function' ? topAt(x, z) : topAt;
        const by = Math.min(ty - .16, groundAt(x, z) - bottomDrop);
        topSum += ty / n;
        ptsArr.push(V(x, by, z));
      }
      const topBase = ptsArr.length;
      for (const [x, z] of footprint) {
        const ty = typeof topAt === 'function' ? topAt(x, z) : topAt;
        ptsArr.push(V(x, ty, z));
      }
      const centerIdx = ptsArr.length;
      ptsArr.push(V(cx, topSum, cz));
      for (let i = 0; i < n; i++) {
        const next = (i + 1) % n;
        pushOutQuad(idxArr, ptsArr, base + i, base + next, topBase + next, topBase + i, cx, cz);
        pushUpTri(idxArr, ptsArr, centerIdx, topBase + i, topBase + next);
      }
    }

    function addContactSkirt(footprint, spread = .95, alpha = .74) {
      const n = footprint.length;
      if (n < 3) return;
      let cx = 0, cz = 0;
      for (const [x, z] of footprint) { cx += x / n; cz += z / n; }
      const first = contactPos.length / 3;
      for (const [x, z] of footprint) {
        const dx = x - cx, dz = z - cz, len = Math.hypot(dx, dz) || 1;
        const ox = x + dx / len * spread, oz = z + dz / len * spread;
        const iy = groundAt(x, z) + .026, oy = groundAt(ox, oz) + .022;
        contactPos.push(x, iy, z, ox, oy, oz);
        contactCov.push(alpha, 0);
      }
      for (let i = 0; i < n; i++) {
        const next = (i + 1) % n;
        const i0 = first + i * 2, o0 = i0 + 1, i1 = first + next * 2, o1 = i1 + 1;
        for (const [a, b, c] of [[i0, o0, o1], [i0, o1, i1]]) {
          const pa = contactPos.slice(a * 3, a * 3 + 3);
          const pb = contactPos.slice(b * 3, b * 3 + 3);
          const pc = contactPos.slice(c * 3, c * 3 + 3);
          if (!triangleOnLand(pa, pb, pc)) continue;
          if ((pb[0] - pa[0]) * (pc[2] - pa[2]) - (pb[2] - pa[2]) * (pc[0] - pa[0]) < 0) contactIdx.push(a, b, c);
          else contactIdx.push(a, c, b);
        }
      }
    }

    function flushGeo(pts, idx, withWalkEdge = false, edges = null, alphas = null) {
      if (!idx.length) return null;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pts.flatMap(p => p.toArray()), 3));
      if (withWalkEdge && edges) g.setAttribute('walkEdge', new THREE.Float32BufferAttribute(edges, 1));
      if (alphas) g.setAttribute('walkAlpha', new THREE.Float32BufferAttribute(alphas, 1));
      g.setIndex(idx);
      g.computeVertexNormals();
      return g;
    }

    const ochrePos = [], ochreCov = [], ochreIdx = [];
    const celadonPos = [], celadonCov = [], celadonIdx = [];
    // Multi-ring radial Song-painting ground wash halo (ochre earth -> celadon moss -> paper).
    function addRadialWashHalo(posArr, covArr, idxArr, cx, cz, alongDir, acrossDir, rInAlong, rInAcross, rOutAlong, rOutAcross, alphaIn, lift = .020) {
      const segs = 14, first = posArr.length / 3;
      for (let i = 0; i < segs; i++) {
        const a = (i / segs) * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
        const wobble = .92 + .08 * Math.sin(a * 3 + cx * .13);
        const ix = cx + (alongDir.x * ca * rInAlong + acrossDir.x * sa * rInAcross) * wobble;
        const iz = cz + (alongDir.z * ca * rInAlong + acrossDir.z * sa * rInAcross) * wobble;
        const ox = cx + (alongDir.x * ca * rOutAlong + acrossDir.x * sa * rOutAcross) * wobble;
        const oz = cz + (alongDir.z * ca * rOutAlong + acrossDir.z * sa * rOutAcross) * wobble;
        posArr.push(ix, groundAt(ix, iz) + lift, iz, ox, groundAt(ox, oz) + lift - .003, oz);
        covArr.push(alphaIn, 0);
      }
      const centerIdx = posArr.length / 3;
      posArr.push(cx, groundAt(cx, cz) + lift + .002, cz);
      covArr.push(alphaIn * .92);
      for (let i = 0; i < segs; i++) {
        const next = (i + 1) % segs;
        const i0 = first + i * 2, o0 = i0 + 1, i1 = first + next * 2, o1 = i1 + 1;
        for (const [u, v, w] of [[centerIdx, i0, i1], [i0, o0, o1], [i0, o1, i1]]) {
          const pu = posArr.slice(u * 3, u * 3 + 3), pv = posArr.slice(v * 3, v * 3 + 3), pw = posArr.slice(w * 3, w * 3 + 3);
          if (!triangleOnLand(pu, pv, pw)) continue;
          if ((pv[0] - pu[0]) * (pw[2] - pu[2]) - (pv[2] - pu[2]) * (pw[0] - pu[0]) < 0) idxArr.push(u, v, w);
          else idxArr.push(u, w, v);
        }
      }
    }

    // Loft a straight, non-self-intersecting battered wing/retaining wall + overhanging stone coping cap.
    function addSlopedWingWall(wallPts, wallIdx, copPts, copIdx, pA, topA, pB, topB, halfThick = .46) {
      const dx = pB.x - pA.x, dz = pB.z - pA.z, len = Math.hypot(dx, dz);
      if (len < .1) return;
      const nx = -dz / len, nz = dx / len;
      const cx = (pA.x + pB.x) * .5, cz = (pA.z + pB.z) * .5;
      const quad = [
        [pA.x - nx * halfThick, pA.z - nz * halfThick, topA],
        [pA.x + nx * halfThick, pA.z + nz * halfThick, topA],
        [pB.x + nx * halfThick, pB.z + nz * halfThick, topB],
        [pB.x - nx * halfThick, pB.z - nz * halfThick, topB]
      ];
      const base = wallPts.length;
      for (const [x, z, ty] of quad) {
        const batter = Math.max(0, ty - groundAt(x, z)) * .16;
        const bx = x + (x - cx) / (halfThick + .5) * batter * .25;
        const bz = z + (z - cz) / (halfThick + .5) * batter * .25;
        wallPts.push(V(bx, Math.min(ty - .20, groundAt(bx, bz) - .28), bz));
      }
      const topStart = wallPts.length;
      for (const [x, z, ty] of quad) wallPts.push(V(x, ty, z));
      for (let i = 0; i < 4; i++) {
        const next = (i + 1) % 4;
        pushOutQuad(wallIdx, wallPts, base + i, base + next, topStart + next, topStart + i, cx, cz);
      }
      pushUpTri(wallIdx, wallPts, topStart, topStart + 1, topStart + 2);
      pushUpTri(wallIdx, wallPts, topStart, topStart + 2, topStart + 3);
      addContactSkirt(quad.map(([x, z]) => [x, z]), .85, .68);

      // Overhanging dressed-stone coping slab on top of the wing wall
      const ch = halfThick + .11, ext = .12;
      const ux = dx / len * ext, uz = dz / len * ext;
      const cQuad = [
        [pA.x - ux - nx * ch, pA.z - uz - nz * ch, topA],
        [pA.x - ux + nx * ch, pA.z - uz + nz * ch, topA],
        [pB.x + ux + nx * ch, pB.z + uz + nz * ch, topB],
        [pB.x + ux - nx * ch, pB.z + uz - nz * ch, topB]
      ];
      const cBot = copPts.length;
      for (const [x, z, ty] of cQuad) copPts.push(V(x, ty - .01, z));
      const cTop = copPts.length;
      for (const [x, z, ty] of cQuad) copPts.push(V(x, ty + .14, z));
      for (let i = 0; i < 4; i++) {
        const next = (i + 1) % 4;
        pushOutQuad(copIdx, copPts, cBot + i, cBot + next, cTop + next, cTop + i, cx, cz);
      }
      pushUpTri(copIdx, copPts, cTop, cTop + 1, cTop + 2);
      pushUpTri(copIdx, copPts, cTop, cTop + 2, cTop + 3);
    }
    // Terrain-hugging 3-rail stone path ribbon (walkEdge = -1, 0, +1) strictly on land, with feathered ends.
    function buildGroundRibbon(ptsOut, idxOut, edgesOut, alphasOut, centerline, width, lift = .048, withContact = false, featherRatio = .22) {
      const rows = [];
      for (let i = 0; i < centerline.length; i++) {
        const cur = centerline[i];
        const prev = centerline[Math.max(0, i - 1)], next = centerline[Math.min(centerline.length - 1, i + 1)];
        const tx = next.x - prev.x, tz = next.z - prev.z, len = Math.hypot(tx, tz) || 1;
        const nx = -tz / len, nz = tx / len;
        const tNorm = i / Math.max(1, centerline.length - 1);
        const w = typeof width === 'function' ? width(tNorm) : width;
        const rails = [-1, 0, 1].map(u => {
          const rx = cur.x + nx * u * w * .5, rz = cur.z + nz * u * w * .5;
          if (!onLand(rx, rz)) return null;
          return V(rx, groundAt(rx, rz) + lift, rz);
        });
        if (rails.every(Boolean)) rows.push({ rails, nx, nz, w });
      }
      if (rows.length < 2) return;
      const startIdx = ptsOut.length;
      for (let i = 0; i < rows.length; i++) {
        const r = rows[i];
        const uEnd = Math.min(i, rows.length - 1 - i) / Math.max(1, (rows.length - 1) * featherRatio);
        const a = featherRatio > 0 ? THREE.MathUtils.smoothstep(Math.min(1, uEnd), 0, 1) : 1;
        ptsOut.push(...r.rails);
        edgesOut.push(-1, 0, 1);
        if (alphasOut) alphasOut.push(a, a, a);
      }
      for (let i = 1; i < rows.length; i++) {
        for (let c = 0; c < 2; c++) {
          const a = startIdx + (i - 1) * 3 + c, b = a + 1, d = startIdx + i * 3 + c, e = d + 1;
          for (const [i0, i1, i2] of [[a, d, e], [a, e, b]]) {
            if (triangleOnLand(ptsOut[i0].toArray(), ptsOut[i1].toArray(), ptsOut[i2].toArray())) {
              pushUpTri(idxOut, ptsOut, i0, i1, i2);
            }
          }
        }
      }
      if (withContact) {
        for (const side of [-1, 1]) {
          const base = contactPos.length / 3;
          for (const r of rows) {
            const edgePt = side < 0 ? r.rails[0] : r.rails[2];
            const ox = edgePt.x + r.nx * side * .55, oz = edgePt.z + r.nz * side * .55;
            contactPos.push(edgePt.x, groundAt(edgePt.x, edgePt.z) + .024, edgePt.z, ox, groundAt(ox, oz) + .02, oz);
            contactCov.push(.48, 0);
          }
          for (let i = 1; i < rows.length; i++) {
            const i0 = base + (i - 1) * 2, o0 = i0 + 1, i1 = base + i * 2, o1 = i1 + 1;
            for (const [a, b, c] of [[i0, o0, o1], [i0, o1, i1]]) {
              const pa = contactPos.slice(a * 3, a * 3 + 3), pb = contactPos.slice(b * 3, b * 3 + 3), pc = contactPos.slice(c * 3, c * 3 + 3);
              if (!triangleOnLand(pa, pb, pc)) continue;
              if ((pb[0] - pa[0]) * (pc[2] - pa[2]) - (pb[2] - pa[2]) * (pc[0] - pa[0]) < 0) contactIdx.push(a, b, c);
              else contactIdx.push(a, c, b);
            }
          }
        }
      }
    }

    // Low-poly faceted riprap mound seated partly into shallow water / bank toe.
    function addRiprapMound(ptsOut, idxOut, cx, cz, rx, rz, crestY, yaw, phase) {
      const sides = 7;
      const c = Math.cos(yaw), s = Math.sin(yaw);
      const baseIdx = ptsOut.length;
      const botY = Math.min(-.36, groundAt(cx, cz) - .24);
      for (let k = 0; k < sides; k++) {
        const a = k / sides * Math.PI * 2;
        const jitter = .82 + .22 * Math.sin(a * 2 + phase) + .12 * Math.cos(a * 3 - phase);
        const lx = Math.cos(a) * rx * jitter, lz = Math.sin(a) * rz * jitter;
        const wx = cx + c * lx - s * lz, wz = cz + s * lx + c * lz;
        ptsOut.push(V(wx, botY, wz));
      }
      const midIdx = ptsOut.length;
      for (let k = 0; k < sides; k++) {
        const a = k / sides * Math.PI * 2 + .18;
        const jitter = .66 + .18 * Math.cos(a * 2 - phase);
        const lx = Math.cos(a) * rx * jitter, lz = Math.sin(a) * rz * jitter;
        const wx = cx + c * lx - s * lz, wz = cz + s * lx + c * lz;
        ptsOut.push(V(wx, crestY * .72, wz));
      }
      const topIdx = ptsOut.length;
      ptsOut.push(V(cx + c * rx * .08, crestY, cz + s * rx * .08));
      for (let k = 0; k < sides; k++) {
        const next = (k + 1) % sides;
        pushOutQuad(idxOut, ptsOut, baseIdx + k, baseIdx + next, midIdx + next, midIdx + k, cx, cz);
        pushUpTri(idxOut, ptsOut, topIdx, midIdx + k, midIdx + next);
      }
    }

    // Sample shoreline crossing point along local ray (u -> shore s) using binary search on onLand.
    function traceShoreline(localToWorldFn, uValues, landS, waterS) {
      return uValues.map(u => {
        let lo = waterS, hi = landS;
        for (let iter = 0; iter < 16; iter++) {
          const mid = (lo + hi) * .5;
          const p = localToWorldFn(u, mid);
          if (onLand(p.x, p.z)) hi = mid; else lo = mid;
        }
        const shore = localToWorldFn(u, (lo + hi) * .5);
        const landPt = localToWorldFn(u, hi + Math.sign(landS - waterS) * 2.2);
        const waterPt = localToWorldFn(u, lo - Math.sign(landS - waterS) * 1.6);
        const inDir = V(landPt.x - waterPt.x, 0, landPt.z - waterPt.z).normalize();
        return { u, shore, inDir };
      });
    }

    // Build a two-tier dressed-stone shoreline revetment + coping + riprap clusters.
    function buildShoreRevetment(groupName, labelPrefix, localToWorldFn, uMin, uMax, landS, waterS, phaseSeed) {
      const steps = 16;
      const us = Array.from({ length: steps + 1 }, (_, i) => THREE.MathUtils.lerp(uMin, uMax, i / steps));
      const trace = traceShoreline(localToWorldFn, us, landS, waterS);
      const revPts = [], revIdx = [], copPts = [], copIdx = [], ripPts = [], ripIdx = [];
      const rows = trace.map(({ shore, inDir }, i) => {
        const endTaper = THREE.MathUtils.smoothstep(Math.min(i, steps - i), 0, 2.5);
        const crestH = .42 + .26 * endTaper;
        const bermH = .18 + .12 * endTaper;
        const pToe = shore.clone().addScaledVector(inDir, -1.15).setY(-.38);
        const pWater = shore.clone().addScaledVector(inDir, -.28).setY(bermH);
        const pBerm = shore.clone().addScaledVector(inDir, .62).setY(bermH + .04);
        const gIn = Math.max(LAND_Y, groundAt(shore.x + inDir.x * 1.65, shore.z + inDir.z * 1.65));
        const topY = Math.max(gIn + .08 * endTaper, LAND_Y + .06 * endTaper, crestH);
        const pCrest = shore.clone().addScaledVector(inDir, 1.35).setY(topY);
        const pBack = shore.clone().addScaledVector(inDir, 2.35);
        const backGround = onLand(pBack.x, pBack.z) ? groundAt(pBack.x, pBack.z) : LAND_Y;
        pBack.y = Math.min(topY - .04, backGround + .035);
        const pSkirt = pBack.clone().setY(Math.min(pBack.y - .18, backGround - .22));
        return { shore, inDir, pToe, pWater, pBerm, pCrest, pBack, pSkirt, topY, endTaper };
      });
      const cols = 6;
      for (const r of rows) revPts.push(r.pToe, r.pWater, r.pBerm, r.pCrest, r.pBack, r.pSkirt);
      for (let i = 1; i < rows.length; i++) {
        for (let c = 0; c < cols - 1; c++) {
          const a = (i - 1) * cols + c, b = a + 1, d = i * cols + c, e = d + 1;
          pushUpTri(revIdx, revPts, a, d, e);
          pushUpTri(revIdx, revPts, a, e, b);
        }
      }
      // Projecting coping stones along the upper crest
      const copAcc = new Acc();
      for (let i = 1; i < rows.length - 1; i++) {
        const a = rows[i - 1].pCrest, b = rows[i].pCrest;
        const len = Math.hypot(b.x - a.x, b.z - a.z);
        if (len < .05) continue;
        const midX = (a.x + b.x) * .5, midZ = (a.z + b.z) * .5;
        const yaw = Math.atan2(b.x - a.x, b.z - a.z);
        copAcc.box(.48, .11, len * .94, midX, (a.y + b.y) * .5 + .045, midZ, yaw);
      }
      // Clustered riprap boulders at the waterline toe, heaviest near the bridge axis (center of trace)
      for (const idx of [2, 4, 6, 7, 8, 9, 10, 12, 14]) {
        const r = rows[idx];
        if (!r) continue;
        const nearAxis = 1 - Math.abs(idx - steps * .5) / (steps * .5);
        const out = r.shore.clone().addScaledVector(r.inDir, -.35 - .55 * (idx % 2));
        const yaw = Math.atan2(r.inDir.x, r.inDir.z) + idx * .7;
        addRiprapMound(ripPts, ripIdx, out.x, out.z, .95 + .75 * nearAxis, .72 + .52 * nearAxis, .22 + .24 * nearAxis, yaw, phaseSeed + idx);
      }
      emitMesh(labelPrefix + ' · 条石驳岸', groupName, 'BankStone', graniteMat, flushGeo(revPts, revIdx));
      emitAcc(labelPrefix + ' · 驳岸压顶石', groupName, 'ShoreStone', copingMat, copAcc);
      emitMesh(labelPrefix + ' · 岸脚抛石护坦', groupName, 'ShoreStone', riprapMat, flushGeo(ripPts, ripIdx));
    }

    /* ── 一、武汉长江大桥（bridge）桥岸构造 ── */
    const wGroup = '武汉长江大桥';
    // Exact mapping matching tools/blender/bridge.py (including bend_hanyang for s > 83).
    function wuhanBridgePt(xBl, zBl, s) {
      let u = xBl, sBent = s;
      if (s > 83) {
        const d = s - 83, t = Math.min(1, d / 12);
        const offset = 1.24 * (12 * t ** 3 * (1 - .5 * t) + Math.max(0, d - 12));
        const slope = 1.24 * t * t * (3 - 2 * t);
        // Ease the cross-section without folding the inner edge of the footway.
        const shift = slope / Math.hypot(bridgeLengthRatio, 1.24);
        u = offset + xBl * Math.sqrt(1 - shift * shift);
        sBent = s - xBl * shift / bridgeLengthRatio;
      }
      return bridge.localToWorld(V(u, zBl, sBent));
    }

    const wGranitePts = [], wGraniteIdx = [], wCopingPts = [], wCopingIdx = [];
    const wCopingAcc = new Acc(), wGraniteAcc = new Acc();
    const wDarkAcc = new Acc(), wBallastPts = [], wBallastIdx = [], wRailPts = [], wRailIdx = [];
    const wUndercroftPts = [], wUndercroftIdx = [], wUndercroftEdges = [], wUndercroftAlphas = [];
    const wDeckLocalZ = absS => 14.1 - Math.max(0, absS - 72) * ((14.1 - (11.9 - 82 * .127)) / 82);
    const wDeckWorldY = s => wuhanBridgePt(0, wDeckLocalZ(Math.abs(s)), s).y;

    for (const sign of [-1, 1]) {
      const bank = sign < 0 ? '武昌' : '汉阳';

      // 1. 主桥台（s = ±72）外八字条石翼墙 + 桥岸条石驳岸与抛石护坦
      for (const sideX of [-1, 1]) {
        const pInner = wuhanBridgePt(sideX * 5.55, 5.35, sign * 72.1);
        const pOuter = wuhanBridgePt(sideX * 10.9, 0, sign * 76.6);
        const outerTop = Math.min(pInner.y - 1.1, Math.max(LAND_Y + .52, groundAt(pOuter.x, pOuter.z) + .64));
        addSlopedWingWall(wGranitePts, wGraniteIdx, wCopingPts, wCopingIdx, pInner, pInner.y, pOuter, outerTop, .48);
      }

      buildShoreRevetment(
        wGroup,
        wGroup + ' · ' + bank,
        (u, s) => wuhanBridgePt(u, 0, s),
        -18, 18,
        sign * 78, sign * 63,
        sign < 0 ? 1.3 : 4.7
      );

      // 2. 四座桥头堡（s = ±82, x = ±8.6）双层花岗岩须弥台基、连廊前庭与折跑登桥踏道
      const octFoot = (cx, s, rad) => {
        const cut = rad * .28;
        return [
          [rad, rad - cut], [rad - cut, rad], [-rad + cut, rad], [-rad, rad - cut],
          [-rad, -rad + cut], [-rad + cut, -rad], [rad - cut, -rad], [rad, -rad + cut]
        ].map(([dx, ds]) => {
          const p = wuhanBridgePt(cx + dx, 0, s + ds);
          return [p.x, p.z];
        });
      };
      const towerBases = [-1, 1].map(sideX => {
        const center = wuhanBridgePt(sideX * 8.6, 0, sign * 82);
        const gBase = Math.max(LAND_Y, groundAt(center.x, center.z));
        const lowerTop = gBase + .46, upperTop = gBase + 1.06;
        const lowerLoop = octFoot(sideX * 8.6, sign * 82, 4.65);
        const upperLoop = octFoot(sideX * 8.6, sign * 82, 3.62);
        const copingLoop = octFoot(sideX * 8.6, sign * 82, 3.80);
        addSkirtedPlinth(wGranitePts, wGraniteIdx, lowerLoop, lowerTop, .28);
        addSkirtedPlinth(wGranitePts, wGraniteIdx, upperLoop, upperTop, .22);
        addContactSkirt(lowerLoop, 1.05, .78);
        // Projecting coping collar around upper plinth
        for (let k = 0; k < copingLoop.length; k++) {
          const [ax, az] = copingLoop[k], [bx, bz] = copingLoop[(k + 1) % copingLoop.length];
          const len = Math.hypot(bx - ax, bz - az);
          wCopingAcc.box(.34, .14, len + .08, (ax + bx) * .5, upperTop + .05, (az + bz) * .5, Math.atan2(bx - ax, bz - az));
        }
        // Stepped approach flight descending outward onto lower riverbank terraces (skip cliff-facing flanks)
        const toeProbe = wuhanBridgePt(sideX * (8.6 + 6.8), 0, sign * 82);
        const stairSteps = onLand(toeProbe.x, toeProbe.z) && groundAt(toeProbe.x, toeProbe.z) < upperTop - .28 ? 7 : 0;
        for (let st = 0; st < stairSteps; st++) {
          const frac = (st + .5) / stairSteps;
          const localX = sideX * (8.6 + 3.55 + st * .52);
          const p = wuhanBridgePt(localX, 0, sign * 82);
          if (!onLand(p.x, p.z)) continue;
          const g = groundAt(p.x, p.z);
          const stepTop = Math.max(g + .06, THREE.MathUtils.lerp(upperTop - .06, g + .08, frac));
          const foot = Math.min(stepTop - .18, g - .18);
          const dirP = wuhanBridgePt(localX + sideX, 0, sign * 82);
          const yaw = Math.atan2(dirP.x - p.x, dirP.z - p.z);
          wGraniteAcc.box(2.15, stepTop - foot, .46, p.x, (stepTop + foot) * .5, p.z, yaw);
          if (st === 0 || st === stairSteps - 1 || st === 3) {
            for (const cheek of [-1, 1]) {
              const cp = wuhanBridgePt(localX, 0, sign * (82 + cheek * 1.48));
              const cTop = stepTop + .24;
              wCopingAcc.box(.26, cTop - foot, .52, cp.x, (cTop + foot) * .5, cp.z, yaw);
            }
          }
        }
        return { gBase, lowerTop };
      });
      // Shared granite threshold linking both bridgehead pavilions under the span at s = ±82
      const courtLoop = [
        wuhanBridgePt(-5.8, 0, sign * 79.4),
        wuhanBridgePt(5.8, 0, sign * 79.4),
        wuhanBridgePt(5.8, 0, sign * 84.6),
        wuhanBridgePt(-5.8, 0, sign * 84.6)
      ].map(p => [p.x, p.z]);
      const courtTop = Math.max(towerBases[0].gBase, towerBases[1].gBase) + .30;
      addSkirtedPlinth(wGranitePts, wGraniteIdx, courtLoop, courtTop, .24);
      // Song-painting three-ring ground halo around the Wuhan bridgehead compound
      const bhCenter = wuhanBridgePt(0, 0, sign * 88);
      const bhAlong = wuhanBridgePt(0, 0, sign * 90).sub(bhCenter).setY(0).normalize();
      const bhAcross = V(-bhAlong.z, 0, bhAlong.x);
      addRadialWashHalo(ochrePos, ochreCov, ochreIdx, bhCenter.x, bhCenter.z, bhAlong, bhAcross, 7.5, 11.2, 14.5, 17.8, .44, .021);
      addRadialWashHalo(celadonPos, celadonCov, celadonIdx, bhCenter.x, bhCenter.z, bhAlong, bhAcross, 11.5, 14.8, 22.5, 25.5, .28, .018);

      // 3. 联拱引桥（ay = 84..144）墩座水平勒脚、拱下条石廊底铺地与近岸穿券沿江横路（|s| = 90）
      for (const ay of [84, 96, 108, 120, 132, 144]) {
        const pierDeckY = wDeckWorldY(sign * ay);
        for (const px of [-4.13, 4.13]) {
          const corners = [
            wuhanBridgePt(px - 1.15, 0, sign * (ay - 1.22)),
            wuhanBridgePt(px + 1.15, 0, sign * (ay - 1.22)),
            wuhanBridgePt(px + 1.15, 0, sign * (ay + 1.22)),
            wuhanBridgePt(px - 1.15, 0, sign * (ay + 1.22))
          ];
          if (!corners.every(p => onLand(p.x, p.z))) continue;
          const maxG = Math.max(...corners.map(p => groundAt(p.x, p.z)));
          // Skip uphill piers already embedded close to the arch soffit so collars never pierce the road deck.
          if (maxG > pierDeckY - 1.45) continue;
          const collarTop = Math.min(maxG + .26, pierDeckY - 1.20);
          const loop = corners.map(p => [p.x, p.z]);
          addSkirtedPlinth(wGranitePts, wGraniteIdx, loop, collarTop, .22);
          addContactSkirt(loop, .65, .66);
          const center = wuhanBridgePt(px, 0, sign * ay);
          const ahead = wuhanBridgePt(px, 0, sign * (ay + 1));
          wCopingAcc.box(2.42 * bridgeScale + .24, .11, 2.52 * bridgeScale * bridgeLengthRatio + .24,
            center.x, collarTop + .045, center.z, Math.atan2(ahead.x - center.x, ahead.z - center.z));
        }
      }

      // Undercroft stone gallery ribbon running beneath the approach arches (|s| = 83..150)
      const underCenters = Array.from({ length: 24 }, (_, i) => wuhanBridgePt(0, 0, sign * (83 + i * 2.9)));
      buildGroundRibbon(wUndercroftPts, wUndercroftIdx, wUndercroftEdges, wUndercroftAlphas, underCenters, 5.2, .045, true, .14);

      // Cross-arch riverside roadway threading cleanly through the first clear coastal arch bay (|s| = 90)
      const crossArchCenters = Array.from({ length: 23 }, (_, i) => {
        const u = -22 + i * 2;
        return wuhanBridgePt(u, 0, sign * 90 + Math.sin(u * .09) * .8);
      });
      buildGroundRibbon(wUndercroftPts, wUndercroftIdx, wUndercroftEdges, wUndercroftAlphas, crossArchCenters, u => THREE.MathUtils.lerp(2.7, 3.25, Math.sin(u * Math.PI)), .055, false, .26);

      // 4. 下层京广铁路延伸（自 |s| = 106.6 盲端接出，双轨碎石道床 + 石砌高架/路堑挡墙 + 山麓八字洞门）
      const railStartS = 106.6, railEndS = sign < 0 ? 129.5 : 123.5;
      const railCount = 14;
      const startWorld = wuhanBridgePt(0, 7.10, sign * railStartS);
      const railStations = Array.from({ length: railCount + 1 }, (_, i) => {
        const t = i / railCount;
        const s = THREE.MathUtils.lerp(railStartS, railEndS, t);
        // Stay clear of Tortoise Hill's steep -x summit shoulder while diverging gently along its south toe.
        const lateralShift = sign > 0 ? 1.8 * THREE.MathUtils.smoothstep(t, .10, .95) : 0;
        const center = wuhanBridgePt(lateralShift, 0, sign * s);
        const left = wuhanBridgePt(lateralShift - 3.25, 0, sign * s);
        const right = wuhanBridgePt(lateralShift + 3.25, 0, sign * s);
        const gMid = groundAt(center.x, center.z);
        const ceilingY = wDeckWorldY(sign * s) - 1.15;
        const endBedY = Math.min(ceilingY - .85, sign < 0 ? Math.max(gMid + .42, 3.35) : Math.max(gMid + .38, 2.95));
        const bedY = Math.min(ceilingY - .65, THREE.MathUtils.lerp(startWorld.y - .32, endBedY, THREE.MathUtils.smoothstep(t, 0, 1)));
        return { t, s, center, left, right, bedY, gMid, ceilingY };
      });
      // Substructure & side parapets/retaining walls along the railway corridor
      for (let i = 0; i < railCount; i++) {
        const a = railStations[i], b = railStations[i + 1];
        if (!onLand(a.center.x, a.center.z) || !onLand(b.center.x, b.center.z)) continue;
        const quad = [
          [a.left.x, a.left.z], [a.right.x, a.right.z],
          [b.right.x, b.right.z], [b.left.x, b.left.z]
        ];
        const avgBed = (a.bedY + b.bedY) * .5;
        const maxCeil = Math.min(a.ceilingY, b.ceilingY);
        addSkirtedPlinth(wGranitePts, wGraniteIdx, quad, avgBed - .08, .25);
        if (i % 2 === 0) addContactSkirt(quad, .62, .58);
        // Twin ballast bed strip on top
        const bIdx = wBallastPts.length;
        const insetL_A = a.center.clone().lerp(a.left, .82).setY(a.bedY + .03);
        const insetR_A = a.center.clone().lerp(a.right, .82).setY(a.bedY + .03);
        const insetL_B = b.center.clone().lerp(b.left, .82).setY(b.bedY + .03);
        const insetR_B = b.center.clone().lerp(b.right, .82).setY(b.bedY + .03);
        wBallastPts.push(insetL_A, insetR_A, insetL_B, insetR_B);
        pushUpTri(wBallastIdx, wBallastPts, bIdx, bIdx + 2, bIdx + 3);
        pushUpTri(wBallastIdx, wBallastPts, bIdx, bIdx + 3, bIdx + 1);
        // Side stone parapets strictly capped below the upper highway deck soffit
        const segLen = Math.hypot(b.center.x - a.center.x, b.center.z - a.center.z);
        const yaw = Math.atan2(b.center.x - a.center.x, b.center.z - a.center.z);
        for (const sideU of [-.92, .92]) {
          const pa = sideU < 0 ? a.left : a.right, pb = sideU < 0 ? b.left : b.right;
          const gSide = Math.max(groundAt(pa.x, pa.z), groundAt(pb.x, pb.z));
          const wallTop = Math.min(maxCeil, Math.max(avgBed + .44, Math.min(avgBed + 1.05, gSide + .24)));
          const wallFoot = Math.min(avgBed - .14, gSide - .18);
          if (wallTop > wallFoot + .12) {
            wCopingAcc.box(.34, wallTop - wallFoot, segLen + .06, (pa.x + pb.x) * .5, (wallTop + wallFoot) * .5, (pa.z + pb.z) * .5, yaw);
          }
        }
        // Lightweight ribbon rails (2 tris per rail per segment)
        const acrossX = a.right.x - a.left.x, acrossZ = a.right.z - a.left.z;
        const acrossLen = Math.hypot(acrossX, acrossZ) || 1;
        const rx = acrossX / acrossLen * .055, rz = acrossZ / acrossLen * .055;
        for (const trackOff of [-.42, -.16, .16, .42]) {
          const ta = a.center.clone().lerp(trackOff < 0 ? a.left : a.right, Math.abs(trackOff));
          const tb = b.center.clone().lerp(trackOff < 0 ? b.left : b.right, Math.abs(trackOff));
          const rBase = wRailPts.length;
          wRailPts.push(
            V(ta.x - rx, a.bedY + .065, ta.z - rz), V(ta.x + rx, a.bedY + .065, ta.z + rz),
            V(tb.x - rx, b.bedY + .065, tb.z - rz), V(tb.x + rx, b.bedY + .065, tb.z + rz)
          );
          pushUpTri(wRailIdx, wRailPts, rBase, rBase + 2, rBase + 3);
          pushUpTri(wRailIdx, wRailPts, rBase, rBase + 3, rBase + 1);
        }
      }
      // Masonry hillside railway portal (八字洞门) at railEndS, capped cleanly below highway soffit
      const portal = railStations.at(-1), beforePortal = railStations.at(-2);
      const portalYaw = Math.atan2(portal.center.x - beforePortal.center.x, portal.center.z - beforePortal.center.z);
      const pGround = groundAt(portal.center.x, portal.center.z);
      const portalTop = Math.min(portal.ceilingY - .15, Math.max(portal.bedY + 1.85, Math.min(portal.bedY + 2.25, pGround + .75)));
      const portalFoot = Math.min(portal.bedY - .35, pGround - .28);
      const boreH = Math.max(.95, Math.min(1.55, portalTop - portal.bedY - .34));
      wGraniteAcc.box(6.1, portalTop - portalFoot, 1.10, portal.center.x, (portalTop + portalFoot) * .5, portal.center.z, portalYaw);
      wCopingAcc.box(6.5, .20, 1.34, portal.center.x, portalTop + .08, portal.center.z, portalYaw);
      const towardBridge = beforePortal.center.clone().sub(portal.center).setY(0).normalize();
      const boreCenter = portal.center.clone().addScaledVector(towardBridge, .52);
      wDarkAcc.box(4.1, boreH, .18, boreCenter.x, portal.bedY + boreH * .5, boreCenter.z, portalYaw);
      wCopingAcc.box(4.6, .18, .32, boreCenter.x, portal.bedY + boreH + .08, boreCenter.z, portalYaw);
      const pAcross = V(-towardBridge.z, 0, towardBridge.x);
      for (const sideW of [-1, 1]) {
        const wMid = portal.center.clone().addScaledVector(pAcross, sideW * 3.55).addScaledVector(towardBridge, 1.05);
        const wFoot = Math.min(portalFoot, groundAt(wMid.x, wMid.z) - .22);
        const wTop = Math.max(wFoot + .45, portalTop - .32);
        wGraniteAcc.box(.56, wTop - wFoot, 2.25, wMid.x, (wTop + wFoot) * .5, wMid.z, portalYaw - sideW * .34);
        wCopingAcc.box(.70, .14, 2.35, wMid.x, wTop + .06, wMid.z, portalYaw - sideW * .34);
      }
    }

    // 5. 武汉长江大桥 station ±154 落地引道（wuhanApproachFeatures）收分挡土墙、压顶条石与草土放坡
    const wApproachWallPts = [], wApproachWallIdx = [];
    const wApproachGrassPts = [], wApproachGrassIdx = [], wApproachGrassCov = [];
    for (const feature of wuhanApproachFeatures) {
      const { stations } = feature;
      for (const bankIdx of [0, 1]) {
        const sgn = bankIdx === 0 ? -1 : 1;
        const wallRows = [], grassRows = [];
        for (let i = 0; i < stations.length; i++) {
          const st = stations[i], outer = st.edges[bankIdx].outer;
          if (!onLand(outer.x, outer.z)) continue;
          const g = groundAt(outer.x, outer.z);
          const rise = Math.max(0, outer.y - g);
          const batter = .06 + rise * .34;
          const toe = outer.clone().addScaledVector(st.normal, sgn * batter);
          const toeG = onLand(toe.x, toe.z) ? groundAt(toe.x, toe.z) : g;
          toe.y = Math.min(outer.y - .10, toeG - .18);
          wallRows.push({ outer, toe, rise, normal: st.normal });
          if (rise > .08 && i < stations.length - 2) {
            const innerG = outer.clone().addScaledVector(st.normal, sgn * (batter * .75));
            innerG.y = (onLand(innerG.x, innerG.z) ? groundAt(innerG.x, innerG.z) : g) + .04 + Math.min(.22, rise * .16);
            const outerG = outer.clone().addScaledVector(st.normal, sgn * (batter + 1.65));
            outerG.y = (onLand(outerG.x, outerG.z) ? groundAt(outerG.x, outerG.z) : g) + .02;
            grassRows.push({ innerG, outerG });
          }
          // Continuous ribbon coping along raised approach sections (stepped every 3 stations to stay lightweight)
          if (i > 2 && i % 3 === 0 && rise > .16) {
            const prevOuter = stations[i - 3].edges[bankIdx].outer;
            const segLen = Math.hypot(outer.x - prevOuter.x, outer.z - prevOuter.z);
            if (segLen > .08) {
              const mx = (outer.x + prevOuter.x) * .5 + st.normal.x * sgn * .08;
              const mz = (outer.z + prevOuter.z) * .5 + st.normal.z * sgn * .08;
              wCopingAcc.box(.28, .10, segLen + .05, mx, (outer.y + prevOuter.y) * .5 - .02, mz,
                Math.atan2(outer.x - prevOuter.x, outer.z - prevOuter.z));
            }
          }
        }
        if (wallRows.length >= 2) {
          const base = wApproachWallPts.length;
          for (const r of wallRows) wApproachWallPts.push(r.outer, r.toe);
          for (let i = 1; i < wallRows.length; i++) {
            const a = base + (i - 1) * 2, b = a + 1, c = base + i * 2, d = c + 1;
            const cx = stations[i].center.x, cz = stations[i].center.z;
            pushOutQuad(wApproachWallIdx, wApproachWallPts, b, d, c, a, cx, cz);
          }
        }
        if (grassRows.length >= 3) {
          const base = wApproachGrassPts.length / 3;
          grassRows.forEach((r, idx) => {
            const fade = THREE.MathUtils.smoothstep(Math.min(idx, grassRows.length - 1 - idx), 0, 3);
            wApproachGrassPts.push(r.innerG.x, r.innerG.y, r.innerG.z, r.outerG.x, r.outerG.y, r.outerG.z);
            wApproachGrassCov.push(.86 * fade, 0);
          });
          for (let i = 1; i < grassRows.length; i++) {
            const i0 = base + (i - 1) * 2, o0 = i0 + 1, i1 = base + i * 2, o1 = i1 + 1;
            for (const [u, v, w] of [[i0, o0, o1], [i0, o1, i1]]) {
              const pu = wApproachGrassPts.slice(u * 3, u * 3 + 3);
              const pv = wApproachGrassPts.slice(v * 3, v * 3 + 3);
              const pw = wApproachGrassPts.slice(w * 3, w * 3 + 3);
              if (!triangleOnLand(pu, pv, pw)) continue;
              if ((pv[0] - pu[0]) * (pw[2] - pu[2]) - (pv[2] - pu[2]) * (pw[0] - pu[0]) < 0) wApproachGrassIdx.push(u, v, w);
              else wApproachGrassIdx.push(u, w, v);
            }
          }
        }
      }
    }

    if (wCopingPts.length) wCopingAcc.push(flushGeo(wCopingPts, wCopingIdx));
    emitMesh('武汉长江大桥 · 台基与翼墙', wGroup, 'Masonry', graniteMat, flushGeo(wGranitePts, wGraniteIdx));
    emitAcc('武汉长江大桥 · 台阶与洞门砌体', wGroup, 'Masonry', graniteMat, wGraniteAcc);
    emitAcc('武汉长江大桥 · 压顶与线脚条石', wGroup, 'BankStone', copingMat, wCopingAcc);
    emitAcc('武汉长江大桥 · 铁路涵洞暗膛', wGroup, 'Masonry', portalDarkMat, wDarkAcc);
    emitMesh('武汉长江大桥 · 京广线碎石道床', wGroup, 'Path', ballastMat, flushGeo(wBallastPts, wBallastIdx));
    emitMesh('武汉长江大桥 · 京广线双轨', wGroup, 'Masonry', railSteelMat, flushGeo(wRailPts, wRailIdx));
    emitMesh('武汉长江大桥 · 联拱廊下与穿券铺地', wGroup, 'Path', undercroftMat, flushGeo(wUndercroftPts, wUndercroftIdx, true, wUndercroftEdges, wUndercroftAlphas));
    emitMesh('武汉长江大桥 · 引道坡脚收分挡墙', wGroup, 'BankStone', M.bankStone, flushGeo(wApproachWallPts, wApproachWallIdx));
    if (wApproachGrassIdx.length) {
      const gg = new THREE.BufferGeometry();
      gg.setAttribute('position', new THREE.Float32BufferAttribute(wApproachGrassPts, 3));
      gg.setAttribute('vergeCover', new THREE.Float32BufferAttribute(wApproachGrassCov, 1));
      gg.setIndex(wApproachGrassIdx);
      gg.computeVertexNormals();
      emitMesh('武汉长江大桥 · 引道坡脚草土', wGroup, 'BankGrass', approachGrassWash, gg);
    }

    /* ── 二、鹦鹉洲长江大桥（yingwuzhou）桥岸构造 ── */
    const yGroup = '鹦鹉洲长江大桥';
    const yPt = (x, y, z) => yingwuzhou.localToWorld(V(x, y, z));
    const yGranitePts = [], yGraniteIdx = [], yCopingPts = [], yCopingIdx = [];
    const yCopingAcc = new Acc(), yGraniteAcc = new Acc();
    const yDarkAcc = new Acc(), yRipPts = [], yRipIdx = [];
    const yUndercroftPts = [], yUndercroftIdx = [], yUndercroftEdges = [], yUndercroftAlphas = [];
    const yDeckBase = yingwuzhou.position.y + (Math.round((7.70 - (100 - 71.5) * .095) * 128) / 128);

    for (const side of [-1, 1]) {
      const bank = side < 0 ? '汉阳' : '武昌';
      const shoreLandZ = side < 0 ? -91 : 83, shoreWaterZ = side < 0 ? -74 : 71;

      // 1. 两岸桥头条石驳岸 + 边塔/浅滩防冲抛石护坦
      buildShoreRevetment(
        yGroup,
        yGroup + ' · ' + bank,
        (u, z) => yPt(u, 0, z),
        -16, 16,
        shoreLandZ, shoreWaterZ,
        side < 0 ? 2.4 : 5.9
      );
      // Scour protection riprap shelves around the river-edge side tower (z = ±71.5) and Hanyang near-shore pier (-83)
      for (const [lx, lz, rx, rz, h] of [
        [-9.2, side * 71.5, 2.2, 1.8, .28], [9.2, side * 71.5, 2.2, 1.8, .28],
        ...(side < 0 ? [[-5.2, -83, 1.6, 1.3, .22], [5.2, -83, 1.6, 1.3, .22]] : [])
      ]) {
        const p = yPt(lx, 0, lz);
        addRiprapMound(yRipPts, yRipIdx, p.x, p.z, rx, rz, h, yingwuzhou.rotation.y + lx * .1, lx + lz);
      }

      // 2. 四座悬索锚碇（z = ±91, x = ±7.34）双层条石台座、连台院落与陆上边跨墩勒脚
      const anchChamfer = (cx, cz, hw, hd, cut) => [
        [-hw + cut, -hd], [hw - cut, -hd], [hw, -hd + cut], [hw, hd - cut],
        [hw - cut, hd], [-hw + cut, hd], [-hw, hd - cut], [-hw, -hd + cut]
      ].map(([dx, dz]) => {
        const p = yPt(cx + dx, 0, cz + dz);
        return [p.x, p.z];
      });
      for (const sx of [-1, 1]) {
        const center = yPt(sx * 7.34, 0, side * 91);
        if (!onLand(center.x, center.z)) continue;
        const g = Math.max(LAND_Y, groundAt(center.x, center.z));
        const lowTop = g + .44, highTop = g + .96;
        const lowLoop = anchChamfer(sx * 7.34, side * 91, 4.05, 5.45, .65);
        const highLoop = anchChamfer(sx * 7.34, side * 91, 3.15, 4.55, .52);
        const capLoop = anchChamfer(sx * 7.34, side * 91, 3.34, 4.74, .54);
        if (lowLoop.every(([x, z]) => onLand(x, z))) {
          addSkirtedPlinth(yGranitePts, yGraniteIdx, lowLoop, lowTop, .26);
          addContactSkirt(lowLoop, 1.10, .78);
        }
        if (highLoop.every(([x, z]) => onLand(x, z))) {
          addSkirtedPlinth(yGranitePts, yGraniteIdx, highLoop, highTop, .22);
          for (let k = 0; k < capLoop.length; k++) {
            const [ax, az] = capLoop[k], [bx, bz] = capLoop[(k + 1) % capLoop.length];
            const len = Math.hypot(bx - ax, bz - az);
            yCopingAcc.box(.32, .14, len + .08, (ax + bx) * .5, highTop + .05, (az + bz) * .5, Math.atan2(bx - ax, bz - az));
          }
        }
        // Short inspection stair on the outer flank of each anchorage podium
        const ahead = yPt(sx * 7.34, 0, side * 92);
        const yaw = Math.atan2(ahead.x - center.x, ahead.z - center.z);
        for (let st = 0; st < 4; st++) {
          const sp = yPt(sx * (7.34 + 3.25 + st * .45), 0, side * 91);
          if (!onLand(sp.x, sp.z)) continue;
          const sg = groundAt(sp.x, sp.z);
          const sTop = THREE.MathUtils.lerp(highTop - .08, sg + .08, (st + .5) / 4);
          const sFoot = Math.min(sTop - .16, sg - .16);
          yGraniteAcc.box(.44, sTop - sFoot, 1.95, sp.x, (sTop + sFoot) * .5, sp.z, yaw);
        }
      }
      // Shared anchorage compound terrace linking the twin anchorages & under-deck walk (|z| = 87.2..99.6)
      const compoundZ0 = side < 0 ? -87.2 : 85.2, compoundZ1 = side * 99.6;
      const compoundLoop = [
        yPt(-10.8, 0, compoundZ0), yPt(10.8, 0, compoundZ0),
        yPt(10.8, 0, compoundZ1), yPt(-10.8, 0, compoundZ1)
      ];
      if (compoundLoop.every(p => onLand(p.x, p.z))) {
        const cPts = compoundLoop.map(p => [p.x, p.z]);
        const cTop = Math.max(...compoundLoop.map(p => groundAt(p.x, p.z))) + .20;
        addSkirtedPlinth(yGranitePts, yGraniteIdx, cPts, cTop, .22);
        addContactSkirt(cPts, .85, .64);
      }
      // Song-painting three-ring ground halo around the Yingwuzhou anchorage & levee compound
      const yhCenter = yPt(0, 0, side * 98);
      const yhAlong = yPt(0, 0, side * 100).sub(yhCenter).setY(0).normalize();
      const yhAcross = V(-yhAlong.z, 0, yhAlong.x);
      addRadialWashHalo(ochrePos, ochreCov, ochreIdx, yhCenter.x, yhCenter.z, yhAlong, yhAcross, 8.2, 11.8, 15.8, 18.8, .42, .021);
      addRadialWashHalo(celadonPos, celadonCov, celadonIdx, yhCenter.x, yhCenter.z, yhAlong, yhAcross, 12.2, 15.5, 23.5, 26.5, .26, .018);
      // Overland approach pier plinth collars (z = ±97.2 and Wuchang z = +83)
      for (const [pz, pw] of [[97.2, 13.1], ...(side > 0 ? [[83, 12.8]] : [])]) {
        const pLoop = anchChamfer(0, side * pz, pw * .5 + .55, 2.05, .42);
        if (!pLoop.every(([x, z]) => onLand(x, z))) continue;
        const maxG = Math.max(...pLoop.map(([x, z]) => groundAt(x, z)));
        const pTop = maxG + .34;
        addSkirtedPlinth(yGranitePts, yGraniteIdx, pLoop, pTop, .24);
        addContactSkirt(pLoop, .72, .68);
        const pc = yPt(0, 0, side * pz), pa = yPt(0, 0, side * (pz + 1));
        yCopingAcc.box(pw + 1.28, .12, 4.28 * yingwuzhou.scale.z, pc.x, pTop + .05, pc.z,
          Math.atan2(pa.x - pc.x, pa.z - pc.z));
      }

      // 3. z = ±100 外八字桥台翼墙、挡墙挑出压顶条石与 |z| = 112 沿江穿桥框构门洞及横街
      for (const sx of [-1, 1]) {
        const pIn = yPt(sx * 7.55, 0, side * 100.3);
        const pOut = yPt(sx * 10.55, 0, side * 99.2);
        if (!onLand(pIn.x, pIn.z) || !onLand(pOut.x, pOut.z)) continue;
        const topIn = yDeckBase - .46, topOut = groundAt(pOut.x, pOut.z) + .42;
        addSlopedWingWall(yGranitePts, yGraniteIdx, yCopingPts, yCopingIdx, pIn, topIn, pOut, topOut, .42);
      }

      // Framed riverside cross-underpass portal (沿江穿桥框构门洞) at z = ±112 + cross street ribbon
      const portalZ = 112;
      const tPortal = (portalZ - 100) / 50;
      const portalShiftX = side < 0 ? 0 : 4.8 * THREE.MathUtils.smoothstep(tPortal, .25, .88);
      const junction = yingwuzhouJunction(side);
      const rampGround = (x, z) => plantingSurface(x, z) ?? terrainTop(x, z);
      const junctionY = terrainTop(junction.x, junction.z) + .068;
      const rampYAtPortal = THREE.MathUtils.lerp(yDeckBase, junctionY, THREE.MathUtils.smoothstep(tPortal, 0, 1))
        - (.095 * yingwuzhou.scale.y) * 50 * tPortal * (1 - tPortal) ** 2;
      const rampHalfAtPortal = THREE.MathUtils.lerp(7.735, 5.2, THREE.MathUtils.smoothstep(tPortal, .11, .91));
      const pCenter = yPt(portalShiftX, 0, side * portalZ);
      const pAhead = yPt(portalShiftX, 0, side * (portalZ + 2));
      const rampYaw = Math.atan2(pAhead.x - pCenter.x, pAhead.z - pCenter.z);
      const acrossDir = V(Math.cos(rampYaw), 0, -Math.sin(rampYaw));
      const gPortal = groundAt(pCenter.x, pCenter.z);
      const lintelTop = Math.min(rampYAtPortal - .36, gPortal + 2.55);
      if (lintelTop > gPortal + 1.35) {
        const clearH = lintelTop - gPortal;
        for (const sx of [-1, 1]) {
          const outDist = rampHalfAtPortal + Math.max(0, rampYAtPortal - gPortal) * .36 + .08;
          const darkCenter = pCenter.clone().addScaledVector(acrossDir, sx * (outDist - .06));
          const frameCenter = pCenter.clone().addScaledVector(acrossDir, sx * (outDist + .10));
          const foot = gPortal - .20;
          // Dark shadow opening recessed behind the stone jamb & lintel frame
          yDarkAcc.box(.22, clearH - .22, 4.2, darkCenter.x, gPortal + (clearH - .22) * .5, darkCenter.z, rampYaw);
          // Stone lintel beam & coping cornice over the portal mouth
          yGraniteAcc.box(.56, .34, 5.35, frameCenter.x, lintelTop - .05, frameCenter.z, rampYaw);
          yCopingAcc.box(.68, .13, 5.55, frameCenter.x, lintelTop + .15, frameCenter.z, rampYaw);
          // Paired stone jamb piers framing left & right of the underpass opening
          for (const sideAlong of [-2.35, 2.35]) {
            const jamb = frameCenter.clone().add(V(Math.sin(rampYaw) * sideAlong, 0, Math.cos(rampYaw) * sideAlong));
            yGraniteAcc.box(.58, lintelTop - foot, .58, jamb.x, (lintelTop + foot) * .5, jamb.z, rampYaw);
          }
        }
        // Cross-underpass paved carriageway threading from riverward side to inland side, feathered into ground at both ends
        const crossPts = Array.from({ length: 21 }, (_, i) => {
          const d = -18 + i * 1.8;
          return pCenter.clone().addScaledVector(acrossDir, d);
        });
        buildGroundRibbon(yUndercroftPts, yUndercroftIdx, yUndercroftEdges, yUndercroftAlphas, crossPts, 3.35, .055, false, .26);
      }
    }

    if (yCopingPts.length) yCopingAcc.push(flushGeo(yCopingPts, yCopingIdx));
    emitMesh('鹦鹉洲长江大桥 · 锚碇台院与翼墙', yGroup, 'Masonry', graniteMat, flushGeo(yGranitePts, yGraniteIdx));
    emitAcc('鹦鹉洲长江大桥 · 踏步与穿桥门框', yGroup, 'Masonry', graniteMat, yGraniteAcc);
    emitAcc('鹦鹉洲长江大桥 · 台院压顶条石', yGroup, 'BankStone', copingMat, yCopingAcc);
    emitAcc('鹦鹉洲长江大桥 · 穿桥通道暗膛', yGroup, 'Masonry', portalDarkMat, yDarkAcc);
    emitMesh('鹦鹉洲长江大桥 · 边塔防冲抛石', yGroup, 'ShoreStone', riprapMat, flushGeo(yRipPts, yRipIdx));
    emitMesh('鹦鹉洲长江大桥 · 沿江穿桥横路', yGroup, 'Path', undercroftMat, flushGeo(yUndercroftPts, yUndercroftIdx, true, yUndercroftEdges, yUndercroftAlphas));

    for (const [label, posA, covA, idxA, matKey, matObj] of [
      ['两桥岸际草青远晕', celadonPos, celadonCov, celadonIdx, 'BankGrass', celadonWashMat],
      ['两桥岸际熟土赭晕', ochrePos, ochreCov, ochreIdx, 'Path', ochreWashMat],
      ['两桥岸际构造接地墨', contactPos, contactCov, contactIdx, 'Path', contactWashMat]
    ]) {
      if (!idxA.length) continue;
      const cg = new THREE.BufferGeometry();
      cg.setAttribute('position', new THREE.Float32BufferAttribute(posA, 3));
      cg.setAttribute('vergeCover', new THREE.Float32BufferAttribute(covA, 1));
      cg.setIndex(idxA);
      cg.computeVertexNormals();
      emitMesh(label, '两桥岸际构造', matKey, matObj, cg);
    }
  }
