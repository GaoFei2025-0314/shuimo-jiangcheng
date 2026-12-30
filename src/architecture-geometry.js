  const sheshanCompound = new Set(['tower', 'honglou', 'park_paifang', 'park_pavilion', 'park_pavilion_north',
    'park_stupa', 'park_cranes', 'park_bell', 'park_spring', 'park_summer', 'park_autumn', 'park_winter', 'park_yuefei']);
  const bounceLandmarks = new Set([...sheshanCompound, 'tv', 'qc', 'tiemen', 'guiyuan', 'hongshan', 'qintai', 'lake', 'chutian', 'wuda', 'museum', 'watertower', 'customs']);
  // The neighborhood window panels are baked as two consecutive triangles.
  // Derive pane coordinates on their own plane, so sash and weathering follow every instance.
  function cityPaneCoordinates(coordinates,faces) {
    const values=new Float32Array(faces.length*4);
    for (let i=0;i+5<faces.length;i+=6) {
      const ids=faces.subarray(i,i+6);
      if (new Set(ids).size!==4) continue;
      const bounds=axis=>{
        const points=Array.from(ids,id=>coordinates[id*3+axis]);
        return [Math.min(...points),Math.max(...points)];
      };
      const x=bounds(0), y=bounds(1), z=bounds(2);
      const dx=x[1]-x[0], dy=y[1]-y[0], dz=z[1]-z[0];
      const axis=dx>=dz?0:2, width=Math.max(dx,dz);
      if (width<.12 || dy<.12 || Math.min(dx,dz)>.07) continue;
      const low=axis===0?x[0]:z[0];
      for (const [j,id] of ids.entries()) {
        const row=(i+j)*4;
        values[row]=(coordinates[id*3+axis]-low)/width;
        values[row+1]=(coordinates[id*3+1]-y[0])/dy;
        values[row+2]=dy/width;
        values[row+3]=Math.round(x[0]*7.61+z[0]*13.57+y[0]*3.91);
      }
    }
    return values;
  }
  function decodeOctahedralNormals(oct) {
    const count = oct.length >> 1, out = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      let x = oct[i * 2] / 127, y = oct[i * 2 + 1] / 127;
      const z = 1 - Math.abs(x) - Math.abs(y);
      if (z < 0) {
        const ox = x, oy = y;
        x = (1 - Math.abs(oy)) * (ox >= 0 ? 1 : -1);
        y = (1 - Math.abs(ox)) * (oy >= 0 ? 1 : -1);
      }
      const inv = 1 / (Math.hypot(x, y, z) || 1);
      out[i * 3] = x * inv; out[i * 3 + 1] = y * inv; out[i * 3 + 2] = z * inv;
    }
    return out;
  }
  // Shared local geometry. Placement and shading belong to each scene.
  function architectureGeometry(name, { material: key, vertices, indices: triangles, light, smooth: ranges, frame, normals }) {
    const coordinates = new Float32Array(vertices.length);
    if (frame) {
      const ox = frame[0], oy = frame[1], oz = frame[2], scale = frame[3];
      for (let i = 0; i < vertices.length; i += 3) {
        coordinates[i] = ox + vertices[i] * scale;
        coordinates[i + 1] = oy + vertices[i + 1] * scale;
        coordinates[i + 2] = oz + vertices[i + 2] * scale;
      }
    } else {
      for (let i = 0; i < vertices.length; i++) coordinates[i] = vertices[i] / 128;
    }
    const indexed = new THREE.BufferGeometry();
    indexed.setAttribute('position', new THREE.BufferAttribute(coordinates, 3));
    const sky = sheshanCompound.has(name)
      ? Uint8Array.from(light, v => Math.min(255, Math.round(64 + v * 0.75)))
      : bounceLandmarks.has(name)
        ? Uint8Array.from(light, v => Math.min(255, Math.round(42 + v * 0.84)))
        : light;
    indexed.setAttribute('skyVisibility', new THREE.BufferAttribute(sky, 1, true));
    indexed.setIndex(new THREE.BufferAttribute(triangles, 1));
    let geometry;
    if (normals && key !== 'cityShade') {
      indexed.setAttribute('normal', new THREE.BufferAttribute(decodeOctahedralNormals(normals), 3));
      geometry = indexed;
    } else {
      geometry = indexed.toNonIndexed();
      if (key === 'cityShade') geometry.setAttribute('cityPane',
        new THREE.Float32BufferAttribute(cityPaneCoordinates(coordinates, triangles), 4));
      geometry.computeVertexNormals();
      if (ranges) {
        // Average normals within each smooth Blender object, keeping adjoining steelwork flat.
        const flatNormals = geometry.getAttribute('normal');
        for (let i = 0; i < ranges.length; i += 2) {
          const start = ranges[i], end = ranges[i + 1];
          indexed.setIndex(new THREE.BufferAttribute(triangles.subarray(start, end), 1));
          indexed.computeVertexNormals();
          const tubeNormals = indexed.getAttribute('normal');
          for (let corner = start; corner < end; corner++) {
            const v = triangles[corner];
            flatNormals.setXYZ(corner, tubeNormals.getX(v), tubeNormals.getY(v), tubeNormals.getZ(v));
          }
        }
      }
    }
    return geometry;
  }
  function placeTiemen(object, quayScale) {
    if (quayScale) {
      // Keep the map's stair and passages aligned despite the non-uniform quay.
      object.position.set(20, .028, 8);
      object.scale.setScalar(.274).divide(quayScale);
    } else {
      // Main pavilion meshes reverse the map's (.85, .92, .60) quay scale; restoring it yields .66 * .85 per metre.
      // Mount Tiemen (26 m) at that same scale beside Qingchuan (17.5 m above terrace).
      object.position.set(30.2, 0, 1.41);
      object.scale.setScalar(.66 * .85);
    }
    return object;
  }
  // A prototype is decoded once and drawn at each authored transform.
  const instanceMatrix = new THREE.Matrix4(), instanceBox = new THREE.Box3();
  function instancedPart(geometry, material, transforms) {
    const copies = transforms.length / 12, bounds = new THREE.Box3();
    const mesh = new THREE.InstancedMesh(geometry, material, copies);
    geometry.computeBoundingBox();
    for (let i = 0; i < copies; i++) {
      const t = transforms.subarray(i * 12, i * 12 + 12);
      instanceMatrix.set(t[0], t[3], t[6], t[9], t[1], t[4], t[7], t[10], t[2], t[5], t[8], t[11], 0, 0, 0, 1);
      mesh.setMatrixAt(i, instanceMatrix);
      bounds.union(instanceBox.copy(geometry.boundingBox).applyMatrix4(instanceMatrix));
    }
    // r128 culls and measures an InstancedMesh by its geometry bounds alone, so cover every copy.
    const local = geometry.boundingBox, sphere = local.getBoundingSphere(new THREE.Sphere());
    geometry.boundingBox = bounds;
    geometry.boundingSphere = bounds.getBoundingSphere(new THREE.Sphere());
    // r128 tests the ray in each copy's local frame. Group bounds can exclude the prototype entirely.
    const cast = mesh.raycast;
    mesh.raycast = function (ray, hits) {
      const box = geometry.boundingBox, ball = geometry.boundingSphere;
      geometry.boundingBox = local;
      geometry.boundingSphere = sphere;
      try {
        cast.call(this, ray, hits);
      } finally {
        geometry.boundingBox = box;
        geometry.boundingSphere = ball;
      }
    };
    return mesh;
  }
  // Visit every drawn copy of a landmark at the chosen detail level, with its matrix in the landmark's frame.
  const landmarkInverse = new THREE.Matrix4(), landmarkCopy = new THREE.Matrix4();
  function eachLandmarkCopy(group, visit, level = 'near') {
    group.updateMatrixWorld(true);
    landmarkInverse.copy(group.matrixWorld).invert();
    group.traverse(mesh => {
      if (!mesh.isMesh) return;
      for (let node = mesh.parent; node !== group; node = node.parent) {
        if (node.parent?.isLOD && node.name !== (level === 'near' ? '近景细模' : '远景简模')) return;
      }
      const local = new THREE.Matrix4().multiplyMatrices(landmarkInverse, mesh.matrixWorld);
      for (let i = 0; i < (mesh.isInstancedMesh ? mesh.count : 1); i++) {
        if (!mesh.isInstancedMesh) { visit(mesh, local); continue; }
        mesh.getMatrixAt(i, instanceMatrix);
        visit(mesh, landmarkCopy.multiplyMatrices(local, instanceMatrix));
      }
    });
  }
