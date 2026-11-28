# 树叶笔触 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 近、中景树叶由菱形片改为着色器画出的墨笔触（点叶、松针、柳丝），团块边缘打散。

**Architecture:** `tools/blender/trees.py` 把叶片改成带 UV 与笔触类型属性的方片，导出到 `src/vegetation.gen.js`；`src/04-planting.js` 的 `unpackTree()` 读入新属性，`plantMaterial` 片元着色器按类型画笔触并 `discard` 笔触外部分。

**Tech Stack:** Blender（MCP 127.0.0.1:9876）、three.js r128 ShaderMaterial、Playwright（Chromium + WebKit）、node:test。

**Spec:** `docs/superpowers/specs/2026-11-27-leaf-strokes-design.md`

## Global Constraints

- 只改 `tools/blender/trees.py`、`src/vegetation.gen.js`（生成）、`src/04-planting.js` 与测试；不改树形、变体、摆放、风动、纸花树、远景几何。
- 全城（home）、两江（core）画面与现状基本一致。
- 帧率（1440×900 Chromium，`node /private/tmp/claude-501/-Users-gf--claude-spares-spare-tnKzZb/b1a8738f-204e-421a-924d-cd1342d2bd17/scratchpad/perf.cjs "$PWD" 8765`，改前改后各两次）下降 ≤ 5%；全场三角面 ≤ 1,500,000；`dist/index.html` ≤ 12 MB。
- 不删不放宽测试；临时文件放 `/tmp/shuimo-leaves/`；不推送。

## Review Focus

1. 树冠不变稀、不露底，远看林带浓度不变。
2. 镂空边缘不锯齿、不闪烁，拖动时笔触不抖。
3. 树影（若阴影走单独的深度材质）跟随笔触镂空，不残留菱形。
4. 樱花仍读作粉色，柳读作垂丝。
5. 竖屏 390×844 与图录渲染不受影响。

---

### Task 1: 叶片方片与属性

**Files:** Modify `tools/blender/trees.py`、`src/04-planting.js`（`unpackTree`）；Test `tests/browser/variety.spec.cjs` 或新建 `tests/browser/leaf-strokes.spec.cjs`

- [ ] **Step 1:** 先拍改前基线（帧率两次；截图同设计「测试与验收」所列，加 2～3 张树冠特写），存 `/tmp/shuimo-leaves/before/`。
- [ ] **Step 2:** 写测试 `near foliage carries brush stroke coordinates`：每个 `Vegetation / <species> / foliage` 近、中档几何有 `uv` 与笔触类型属性，类型值覆盖该树种应有的笔触（柳含柳丝、松含松针、阔叶与樱含点叶）；远档几何的顶点数与改前一致（写死）。运行，Expected：FAIL。
- [ ] **Step 3:** `trees.py` 的 `leaf()` 改为带 UV 的方片并导出类型属性；Blender MCP 运行 `runpy.run_path("<项目绝对路径>/tools/blender/build.py", run_name="__main__")` 重建，`npm run build`；`unpackTree()` 读入新属性。运行 Step 2 测试，Expected：PASS。
- [ ] **Step 4:** Commit `feat(trees): export leaf quads with brush coordinates`。

### Task 2: 着色器笔触与调参

**Files:** Modify `src/04-planting.js`

- [ ] **Step 1:** `plantMaterial` 片元着色器按类型画笔触（点叶/「介」字叶、攒针、垂丝），笔触外 `discard`；团块边缘按世界噪声打散；若树影用单独深度材质，同步镂空。
- [ ] **Step 2:** 截图并拼改前/改后左右对比，存 `/tmp/shuimo-leaves/pairs/`，逐张看。调参直到：近看读作笔触、树冠不露底不变浅、无锯齿、远景与全城不变。
- [ ] **Step 3:** 运行 Task 1 测试与 `npx playwright test tests/browser/variety.spec.cjs tests/browser/visual-study.spec.cjs`，Expected：PASS。
- [ ] **Step 4:** Commit `feat(trees): paint leaves as ink brush strokes`。

### Task 3: 收尾

- [ ] **Step 1:** 帧率两次，下降 ≤ 5%；记录全场面数与 `dist/index.html` 字节数。
- [ ] **Step 2:** README 中描述树叶画法的句子若已不准确，更新。
- [ ] **Step 3:** 完整 `npm test`，Expected：全部 PASS（已知偶发：WebKit「reduced motion…」、Chromium「far hills pan continuously…」、Chromium 两桥图录解码；出现须单独复跑通过）。
- [ ] **Step 4:** `python3 ~/.codex/skills/tidy/scripts/audit.py .`，处理本轮引入的问题。
- [ ] **Step 5:** Commit `docs: describe the brushed leaves`（若无文档改动可省）。
