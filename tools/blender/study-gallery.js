// Included only in the standalone portfolio. Every file is an independent,
// self-contained GLB from study_export.py. Never load a file over the network.
window.wuhanStudio = async function (key, decodeBase64, instancedPart) {
  const payload = document.getElementById('glb-' + key);
  const compressed = new Blob([decodeBase64(payload.textContent)]);
  const data = await new Response(compressed.stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
  const { scene } = await new Promise((resolve, reject) => {
    new THREE.GLTFLoader().parse(data, '', resolve, reject);
  });
  // Flatten Blender collections. Restore draw-call sharing for repeating bays,
  // railings and cable segments, retaining every placement and material.
  scene.updateMatrixWorld(true);
  const batches = new Map(), materials = new Set(), textures = new Set();
  scene.traverse(node => {
    if (!node.isMesh) return;
    const { geometry, material, matrixWorld } = node;
    const id = geometry.id + ':' + material.id;
    if (!batches.has(id)) batches.set(id, { geometry, material, matrices: [] });
    batches.get(id).matrices.push(matrixWorld);
    materials.add(material);
  });
  if (!batches.size) throw new Error('Empty GLB: ' + key);
  for (const material of materials) {
    for (const value of Object.values(material)) if (value?.isTexture) textures.add(value);
  }
  const meshes = [];
  for (const { geometry, material, matrices } of batches.values()) {
    let mesh;
    if (matrices.length === 1) {
      mesh = new THREE.Mesh(geometry, material);
      mesh.applyMatrix4(matrices[0]);
    } else {
      const transforms = new Float32Array(matrices.length * 12);
      let cursor = 0;
      for (const matrix of matrices) {
        for (let j = 0; j < 16; j++) if (j % 4 !== 3) transforms[cursor++] = matrix.elements[j];
      }
      mesh = instancedPart(geometry, material, transforms);
    }
    mesh.castShadow = mesh.receiveShadow = true;
    meshes.push(mesh);
  }
  const download = document.getElementById('study-download');
  let url;
  return {
    meshes,
    present(name) {
      url = URL.createObjectURL(new Blob([data], { type: 'model/gltf-binary' }));
      const number = String(window.wuhanStudio.order.indexOf(key) + 1).padStart(2, '0');
      download.download = number + ' ' + name + ' - ' + key + '.glb';
      download.href = url;
      download.hidden = false;
    },
    dispose() {
      for (const mesh of meshes) {
        if (mesh.isInstancedMesh) mesh.dispose();
        mesh.geometry.dispose();
      }
      for (const material of materials) material.dispose();
      for (const texture of textures) {
        texture.dispose();
        texture.image?.close?.();
      }
      if (url) {
        URL.revokeObjectURL(url);
        download.hidden = true;
        download.removeAttribute('href');
      }
    }
  };
};

// The embedded blocks and the two ZIPs are emitted by handoff.py in the same order.
window.wuhanStudio.order = Array.from(document.querySelectorAll('script[id^="glb-"]'), entry => entry.id.slice(4));
