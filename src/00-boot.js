  /* 统一管理地图的就绪状态和失败后的重新加载。 */
  const app = {
    state: 'loading', cleanups: [],
    fail(message) {
      if (this.state === 'failed') return;
      this.state = 'failed';
      window.__ready = false;
      document.body.dataset.state = 'failed';
      document.getElementById('stage').setAttribute('aria-busy', 'false');
      document.getElementById('loadMessage').textContent = message;
      document.getElementById('retry').hidden = false;
      document.querySelectorAll('#nav button, #map-actions button, #walk-view, #sound, #atlas-open, .mark, .panel-toggle').forEach(b => { b.disabled = true; });
      this.cleanups.forEach(stop => { try { stop(); } catch (_) { /* 尽力释放，仍保留恢复入口 */ } });
      if (document.activeElement && document.activeElement.disabled) document.getElementById('retry').focus();
    },
    ready() {
      if (this.state !== 'loading') return;
      this.state = 'ready';
      window.__ready = true;
      document.body.dataset.state = 'ready';
      document.getElementById('stage').setAttribute('aria-busy', 'false');
      document.querySelectorAll('#nav button, #map-actions button, #walk-view, #sound, #atlas-open, .panel-toggle').forEach(b => { b.disabled = false; });
    }
  };
  window.__ready = false;
  document.body.dataset.state = 'loading';
  document.getElementById('retry').addEventListener('click', () => window.location.reload());

  function startMap(initialize) {
    if (!window.THREE?.OrbitControls || !window.THREE?.BufferGeometryUtils || !window.gsap) {
      app.fail('内置场景资源不完整，请重新加载。');
      return;
    }
    initialize().catch(error => {
      console.error('Map initialization failed:', error);
      app.fail('三维场景未能初始化，请检查浏览器图形加速后重新加载。');
    });
  }
