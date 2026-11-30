# 核心区真实街区 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 汉口江滩、武昌蛇山—昙华林、汉阳龟山—归元寺三处核心区，改用 OSM 真实路网围出的街块，沿街排列现有屋型，并补上后巷、描边街沿、行道树、院墙、门头和路灯。

**Architecture:**
- 离线一：`tools/geodata/osm.py` 拉取 OSM 原始数据。
- 离线二：`tools/blender/capture-core.cjs` 从网页采集避让上下文（陆地、坡地、地标、引道、手绘主干道、高层楼群、保护圈）。
- 离线三：纯 Python 几何模块 `tools/blender/streetgeo.py` 负责清洗、成块、排地块、选屋型、放设施。它不依赖 bpy，可以单元测试。
- 离线四：Blender 入口 `tools/blender/streets.py` 调用该模块，出审图和 `.blend`，并写出 `src/streets.gen.js`。
- 网页端：`src/04-streets.js` 读生成文件，经 `buildLot(…, {tight:true})` 落位房屋，经带 `edged` 选项的 `districtRoute()` 画路，再落位院墙、门头、路灯和广场。现有 9 个 `district()` 全部保留，改用核心区遮罩裁剪。

**Tech Stack:** Python 3 标准库（urllib、json、math、unittest）；Blender 5.2 bpy（经 127.0.0.1:9876 的 MCP socket 执行）；three.js r128；Playwright 1.61。

**Spec:** `docs/superpowers/specs/2026-11-29-street-blocks-design.md`

## Global Constraints

- **投影**：`O = [114.29694, 30.54694]`、`MPU = 13`、`M_LON = 111320·cos(30.55°)`、`M_LAT = 110900`，`x = (lon−O₀)·M_LON/MPU`，`z = −(lat−O₁)·M_LAT/MPU`。
- **三个核心框**（西, 南, 东, 北）：
  - `hankou`：114.278, 30.571, 114.300, 30.590
  - `wuchang`：114.290, 30.538, 114.312, 30.562
  - `hanyang`：114.247, 30.540, 114.272, 30.562
- **屋型**：`halfWidth = 5.25`、`halfDepth = 3.95`。核心区缩放 0.50–0.62。正面是局部 `+z`，世界方向为 `(sin yaw, cos yaw)`，与 `district()` 一致。
- **道路分级**：
  - primary、secondary 为 `main`，宽 3.3；
  - tertiary 为 `street`，宽 2.4；
  - residential、unclassified、living_street 为 `lane`，宽 1.5；
  - pedestrian 为 `walk`，宽 1.8。
  - `lane` 级只保留两端都接到更高级道路、且长度 ≥ 6 的路段。
- **清洗参数**：
  - 双幅路合并：同名、平行、间距 < 2.5；
  - 路口吸附：1.2；
  - Douglas–Peucker 容差：0.35；
  - 丢弃 OSM 路段的条件：与手绘主干道相距 < 4 且夹角 < 20°。
- **街块**：
  - 面积 < 60 的并入相邻块；> 900 的从最长边中点补一条 `lane` 分开。
  - 退线 = 半路宽 + 0.4；相邻地块缝 0–0.3；背靠背后巷宽 1.1–1.5。
- **留白规则（用户决定）**：
  - 地块附近有 OSM 建筑，按 tags 选屋型；
  - 没有建筑但落在用地内，按用地类型默认：居住 `lane`、商业 `arcade`、工业 `wharf`；院落类用地按居住处理；
  - 既无建筑也无用地，留空；
  - 公园和广场不排房。
- **保护圈**：
  - 圆心：8 个 `walk-*` 视角（hy/wc 的 in、door、court、out）的镜头位置，镜头目标点距镜头 ≤ 30 时也算；外加 12 个 `fittedRoofs` 屋位。
  - 半径 18。
  - 圈内不放新街、新屋、新设施；旧 `district()` 屋舍保留。
- **预算**：
  - 三角形总数 ≤ 1,500,000（基线 1,293,507）；
  - 院墙、门头、路灯合计 ≤ 40,000 三角形；
  - 每区新增房屋 80–320 栋，三区合计 ≤ 750；
  - 单文件增长 ≤ 400 KB；
  - 帧率下降 ≤ 5%。
- **文件**：
  - 原始数据放 `output/osm/`，已被忽略；
  - `src/streets.gen.js` 入库；
  - 文件名用 ASCII；
  - README 目录表同步更新；
  - 页面署名已含 OSM，README「数据与许可」补一句「街道数据也来自 OSM」。

## Review Focus

1. **Overpass 返回空、被限流或只返回部分数据**：脚本应报错退出，不写出空文件，否则会悄悄把一整区变成留白。（Task 1 测试）
2. **街块一侧是江岸，没有路围合**：岸线也算街块边界，地块的四角都必须在陆地上。（Task 6 测试 `core lots stand on flat land`）
3. **蛇山、龟山坡脚的街块**：坡上地块要被拒绝，不能出现半截埋进山体的房子。（Task 6 同一测试）
4. **路灯、院墙、门头落在路面、桥头引道或保护圈里**：设施要和房屋一样避让。（Task 7 测试）
5. **环岛和匝道这类闭合小环**：小环会生成面积极小的街块，必须被并掉，不能长出一栋孤零零的房子。（Task 2 测试 `tiny loop merges into neighbour`）

---

### Task 1: 拉取 OSM 原始数据

**Files:**
- Create: `tools/geodata/osm.py`
- Create: `tests/python/test_osm.py`
- Modify: `package.json`（加 `"test:python": "python3 -m unittest discover -s tests/python -t ."`，并把 `test` 改为依次运行 `test:build`、`test:python`、`test:browser`）

**Interfaces:**
- Produces:
  - `AREAS: dict[str, tuple[float,float,float,float]]`，键为 hankou、wuchang、hanyang，值为（西, 南, 东, 北）；
  - `overpass_query(bbox) -> str`；
  - `validate(payload: dict, area: str) -> dict`：数据不合格时抛 `ValueError`；
  - CLI `python3 tools/geodata/osm.py [--refresh] [--only KEY]`，写出 `output/osm/<key>.json`，内容是 Overpass 的原始 `elements`（`out geom tags`）。

- [ ] **Step 1: 写失败测试** `tests/python/test_osm.py`
  - `test_query_names_every_layer`：查询串包含 `highway~"^(primary|secondary|tertiary|residential|unclassified|living_street|pedestrian)$"`、`building`、`landuse~"^(residential|commercial|industrial)$"`、`amenity~"^(school|hospital|university|place_of_worship)$"`、`leisure=park`、`place=square`，以及 `out geom tags`。
  - `test_validate_rejects_empty_and_partial`：
    - `{"elements": []}` 抛 `ValueError`；
    - 含 `"remark": "runtime error…"` 的抛 `ValueError`；
    - 有道路但建筑数为 0 的抛 `ValueError`。
  - `test_validate_accepts_minimal`：1 条 highway 加 1 个 building 时，原样返回。
- [ ] **Step 2: 运行，确认失败**
  - Run: `python3 -m unittest tests.python.test_osm -v`
  - Expected: `ModuleNotFoundError` 或 `ImportError`
- [ ] **Step 3: 实现 `tools/geodata/osm.py`**
  - 用 `urllib.request` POST 到 `https://overpass-api.de/api/interpreter`，User-Agent 设为 `shuimo-jiangcheng-geodata`。
  - 遇到 429 或 504 时，退避 30 秒和 90 秒后换 `https://overpass.kumi.systems/api/interpreter` 重试。
  - 目标文件已存在且没有 `--refresh` 时跳过。
  - 写盘前先调 `validate()`。
  - 测试导入用 `importlib` 按路径加载，不要往 `sys.path` 塞根目录。
- [ ] **Step 4: 运行测试，确认通过**
  - Run: `python3 -m unittest tests.python.test_osm -v`
  - Expected: 3 个 OK
- [ ] **Step 5: 下载数据**
  - Run: `python3 tools/geodata/osm.py`
  - Expected: 输出三行 `<key>: N ways, M buildings`。每区道路 ≥ 300、建筑 ≥ 200，`output/osm/` 下出现三个 json。
- [ ] **Step 6: 提交**（只提交脚本、测试和 package.json，不提交 output）
  ```bash
  git add tools/geodata/osm.py tests/python/test_osm.py package.json
  git commit -m "feat(geodata): fetch OpenStreetMap streets for the three core districts"
  ```

### Task 2: 路网清洗与成块（纯 Python）

**Files:**
- Create: `tools/blender/streetgeo.py`
- Create: `tests/python/test_streetgeo_network.py`

**Interfaces:**
- Consumes: Task 1 的 `output/osm/<key>.json` 格式（`elements`，其中 way 带 `geometry: [{lat, lon}]` 和 `tags`）。
- Produces:
  - `project(lon, lat) -> (x, z)`
  - `CLASS_WIDTH = {"main": 3.3, "street": 2.4, "lane": 1.5, "walk": 1.8}`
  - `classify(tags) -> str | None`
  - `network(elements, context) -> list[Route]`，其中 `Route = {"cls": str, "points": [(x, z), …]}`
  - `blocks(routes, context) -> list[Block]`，其中 `Block = {"ring": [(x, z), …], "edges": [{"a": (x, z), "b": (x, z), "cls": str | "shore"}], "area": float}`
  - `context` 是 Task 4 采集的 dict，结构见 Task 4。本任务的测试用手写的小 context：`{"grid": None, "handStreets": [], "towers": [], "guards": []}`，其中 `grid=None` 表示处处可建。

- [ ] **Step 1: 写失败测试** `tests/python/test_streetgeo_network.py`
  - `test_project_matches_web`：`project(114.29694, 30.54694) == (0, 0)`；`project(114.30694, 30.54694)` 的 x 约为 73.17，偏差 < 0.01。
  - `test_classify`：
    - primary 和 secondary 得 `main`，tertiary 得 `street`，living_street 得 `lane`，pedestrian 得 `walk`；
    - service 和 footway 得 `None`。
  - `test_dual_carriageway_merges`：两条同名、平行、间距 2.0 的 primary，合并成一条 `main`，位于两者中线（偏差 < 0.1）。
  - `test_junction_snap`：两个端点相距 1.0，合并后共点。
  - `test_dangling_lane_dropped`：一端悬空的 `lane` 被丢掉；两端都接到 `street` 的 `lane` 保留。
  - `test_hand_street_wins`：与 `context.handStreets` 里的线段相距 3、夹角 10° 的 OSM 路段被丢掉。
  - `test_grid_square_makes_four_blocks`：3×3 的 `street` 网格，间距 30，切出 4 个内块，每块面积约 900 减去路宽占地（容差 5%），每块 `edges` 共 4 条。
  - `test_tiny_loop_merges_into_neighbour`：在某个块里加一个边长 6 的闭合小环（面积 36 < 60），块数不变，没有面积 < 60 的块。
  - `test_large_block_split`：边长 40 的单块（面积 1600 > 900）切成两块，新增的边 `cls == "lane"`。
- [ ] **Step 2: 运行，确认失败**
  - Run: `python3 -m unittest tests.python.test_streetgeo_network -v`
  - Expected: ImportError
- [ ] **Step 3: 在 `streetgeo.py` 实现上面的函数**
  - 投影常数照抄 Global Constraints。
  - 成块用纯 Python：
    1. 先把所有线段在交点处打断。线段约 1000 条，O(n²) 可以接受。
    2. 建无向平面图，每个结点上的出边按极角排序。
    3. 沿每条有向边，每次取「最左转」的下一条边，绕出所有面。
    4. 丢掉面积最大的外环。
  - 当 `context["grid"]` 存在时，再用岸线（陆地格的边界）闭合开口块，这类边的 `cls` 记为 `"shore"`。不准用 shapely。
- [ ] **Step 4: 运行，确认通过**
  - Run: `python3 -m unittest tests.python.test_streetgeo_network -v`
  - Expected: 9 个 OK
- [ ] **Step 5: 提交**
  ```bash
  git add tools/blender/streetgeo.py tests/python/test_streetgeo_network.py
  git commit -m "feat(streets): clean OSM roads and cut street blocks"
  ```

### Task 3: 沿街排地块、选屋型、放设施（纯 Python）

**Files:**
- Modify: `tools/blender/streetgeo.py`
- Create: `tests/python/test_streetgeo_lots.py`

**Interfaces:**
- Consumes:
  - Task 2 的 `Block`、`CLASS_WIDTH`、`project`；
  - Task 1 的建筑和用地元素。
- Produces:
  - `frontage_lots(block, context) -> list[Lot]`，其中 `Lot = (kind, x, z, yaw, scale, height)`，`kind` 先填 `None`；
  - `assign_kinds(lots, block, elements, area_key) -> list[Lot]`：去掉留白地块，填好 kind 和 height；
  - `facilities(routes, blocks, elements, context) -> {"walls": [[(x,z),…]], "gates": [(x,z,yaw)], "lamps": [(x,z,yaw)], "plazas": [[(x,z),…]], "verges": [(x,z)]}`；
  - `layout(area_key, elements, context) -> dict`：键为 `routes`、`lots`、`walls`、`gates`、`lamps`、`plazas`、`verges`，格式与 spec 里 `STREETS` 的一项一致，另多一个 `verges`。

- [ ] **Step 1: 写失败测试** `tests/python/test_streetgeo_lots.py`（用 Task 2 测试里的 30 间距网格块）
  - `test_lots_face_their_street`：
    - 每个 lot 的正面方向 `(sin yaw, cos yaw)` 与所临街边法线（指向街）的点积 ≥ cos 15°；
    - 正面中点 `(x, z) + front·3.95·scale` 到街中线的距离 ≤ 半路宽 + 0.4 + 0.05。
  - `test_lots_tile_without_overlap`：
    - 同一块内任意两个 lot 的矩形（半宽 5.25·s、半深 3.95·s）不相交（分离轴判断）；
    - 同一街边上相邻 lot 的间隙在 0 到 0.3 之间。
  - `test_scale_range`：所有 scale 都在 [0.50, 0.62] 内。
  - `test_back_to_back_lane`：对进深 ≥ 2·(2·3.95·0.56) + 1.3 + 2·退线 的块，生成两排；两排背面之间的距离在 1.1 到 1.5 之间。
  - `test_kinds_from_tags`：
    - 地块中心 6 单位内有 `building=warehouse` 的得 `wharf`；
    - 有 `building:levels=7` 的得 `apartment`；
    - 临 `main`、tag 为 `commercial` 的得 `arcade`；
    - 无建筑但在 `landuse=residential` 内的得 `lane`；
    - 在 `landuse=commercial` 内的得 `arcade`；
    - 什么都没有的被去掉。
  - `test_height_clamped`：levels=1 时 height ≥ 0.45，levels=30 时 height ≤ 1.1。
  - `test_guard_circle_empty`：`context.guards = [{"x": 15, "z": 15, "r": 18}]` 时，圈内没有 lot，也没有 lamp、gate、wall 顶点。
  - `test_lamps_spacing_off_road`：
    - `main` 和 `street` 上相邻路灯间距在 7 到 9 之间；
    - 每盏灯到街中线的距离在 半路宽 + 0.3 到 半路宽 + 1.0 之间；
    - 路口 4 单位内没有灯。
  - `test_park_no_lots`：块落在 `leisure=park` 多边形内时，得到 0 个 lot，也不生成 plaza。`place=square` 生成一个 plaza。
- [ ] **Step 2: 运行，确认失败**
  - Run: `python3 -m unittest tests.python.test_streetgeo_lots -v`
  - Expected: AttributeError 或 ImportError
- [ ] **Step 3: 实现**
  - **排地块**：
    1. 每条街边先求可用长度 `L`。
    2. 初始 `s = 0.56`，屋宽 `w = 10.5·s`，地块数 `n = floor((L + 0.15) / (w + 0.15))`。
    3. 再把 `s` 在 [0.50, 0.62] 内调整，使排满后余量最小。
    4. 屋角放不下的位置留空。
  - **选屋型**按 spec 第 5 步。层高参考：lane 2、arcade 3、wharf 2、apartment 6。没有层数时按区给默认值：hankou 0.8、wuchang 0.7、hanyang 0.65。
  - **行道树**：只沿 `main` 种，每 9–11 单位一株，左右交错，路口两侧各让出 4 单位。
  - **院墙**：取院落类用地的边界线，在临街最长边的中点开门。
  - 所有设施和地块都先过 `context.grid` 判断：陆地、非坡地、非地标、非引道。再判断不在 towers 外扩 2 的矩形内、不在保护圈内。
- [ ] **Step 4: 运行，确认通过**
  - Run: `python3 -m unittest discover -s tests/python -t . -v`
  - Expected: 全部 OK
- [ ] **Step 5: 提交**
  ```bash
  git add tools/blender/streetgeo.py tests/python/test_streetgeo_lots.py
  git commit -m "feat(streets): lay frontage lots, house kinds and street furniture"
  ```

### Task 4: 网页遮罩、紧排检查与采集上下文

**Files:**
- Create: `src/04-streets.js`（本任务只放常量和遮罩工具，Task 6 再加落位）
- Modify: `build.sh`（`src/streets.gen.js` 接在 `vegetation.gen.js` 之后，`04-streets.js` 接在 `04-districts.js` 之后、`04-scene.js` 之前）
- Create: `src/streets.gen.js`，先写占位：`const STREETS = {hankou:null,wuchang:null,hanyang:null};`
- Modify: `src/04-scene.js`，改 `buildLot`（约 3194 行）和 `buildCityBlocks` 开头
- Create: `tools/blender/capture-core.cjs`
- Create: `tests/browser/street-blocks.spec.cjs`

**Interfaces:**
- Produces（`04-streets.js` 的全局常量和函数，`04-scene.js` 里可直接使用）：
  - `CORE_AREAS = {hankou:[114.278,30.571,114.300,30.590], wuchang:[…], hanyang:[…]}`
  - `coreAreaAt(x, z) -> string | null`：用 `geo()` 把框换成地图单位后判断。
  - `coreGuards(walkPoints, fittedRoofs) -> [{x, z, r: 18}]`
  - `CORE_WALK_POINTS`：8 个 walk 视角的镜头 xz 坐标，目标点距镜头 ≤ 30 的也算。坐标照抄 `src/05-runtime.js:253-262` 的 `hy-in/door/court/out`、`wc-in/door/court/out`。
  - `inGuard(guards, x, z, pad = 0) -> boolean`
- Produces（`04-scene.js`）：
  - `buildLot(kind, at, yaw, scale, height, {tight = false, maskCore = false} = {})`：`tight` 为 true 时改用矩形对矩形和矩形对路段判断，规则见 spec；两个选项都为 false 时行为不变。
  - `cityGround.coreGuards`；`cityGround.coreLots`：每项为 `{x, z, c, s, scale, kind, area}`，Task 6 起填充，本任务先是空数组。
  - **遮罩**：只作用于 `district()` 发出的调用；滨水街坊、手工屋舍和 `urbanCore` 楼群都属于 spec 的保护对象，不受遮罩影响。
    - `district()` 调 `buildLot` 时传 `{maskCore: true}`。
    - 带这个选项时，若 `coreAreaAt(x, z)` 非空，且 `!inGuard(cityGround.coreGuards, x, z)`，计数 `cityGround.coreMasked++`，然后返回 false。
    - 成功落位的 `district()` 屋舍，把 `{x, z}` 记进 `cityGround.districtLots`。
- Produces（`capture-core.cjs`）：写出 `output/osm/core-context.json`：
  ```
  { areas: {key: {x0, z0, x1, z1}},
    grid: {key: {x0, z0, w, h, cell: 1, flags: base64 Uint8Array}},
    handStreets: [{a: [x, z], b: [x, z], width, group}],
    towers: [{x, z, c, s, hw, hd}],
    guards: [{x, z, r}] }
  ```
  - `flags` 的位：bit0 陆地（`onLand`）；bit1 地标（地标包围盒外扩 2.2）；bit2 引道（`roadAt` 距离 < `approachHalfWidth + .85`）；bit3 坡地（`terrainTop > LAND_Y + .48`）。
  - `handStreets` 取 `cityGround.streets` 里带 `group` 的项。
  - `towers` 取 `City / highrise|terrace_tower|slab_tower` 的实例。

- [ ] **Step 1: 写失败测试**（`street-blocks.spec.cjs`，沿用 `fixtures.cjs` 的写法：`page.goto('/?debug')`，再等 `window.__ready && window.__dbg`）
  - `fitted walk houses keep their places`：12 个 `fittedRoofs` 坐标逐一检查，`City / lane*` 或 `City / apartment*` 的实例里，距该坐标 < 0.28 的恰好有 1 个。坐标照抄 `src/04-scene.js:3087-3089`。
  - `core boxes are cleared of grid districts outside the walk guards`：
    - `cityGround.districtLots` 里，落在 `coreAreaAt` 内且不在 `inGuard` 内的数量为 0；
    - `cityGround.coreMasked > 50`，证明遮罩确实生效了。
  - `guards cover every walk view`：8 个 walk 视角的镜头位置都满足 `inGuard`。
- [ ] **Step 2: 运行，确认失败**
  - Run: `npm run build && npx playwright test tests/browser/street-blocks.spec.cjs`
  - Expected: 第 2、3 条 FAIL，原因是 `coreAreaAt` 或 `cityGround.coreGuards` 未定义。
- [ ] **Step 3: 实现上面的接口**
  - 改 `buildLot` 的签名为 `buildLot(kind, at, yaw, scale, height, {tight = false, maskCore = false} = {})`。
  - **裁定**：spec 写的保护圈圆心是「镜头目标点」，但 `-out` 视角的目标点远在桥上，所以改用镜头位置；近处的目标点（距镜头 ≤ 30）也算圆心。
  - 遮罩判断放在函数最前面，这样 `cityRandom()` 的调用顺序不变。
  - `capture-core.cjs` 照 `capture-city.cjs` 的方式载入 dist。
- [ ] **Step 4: 运行，确认通过**
  - Run: `npm run build && npx playwright test tests/browser/street-blocks.spec.cjs`
  - Expected: 3 passed
- [ ] **Step 5: 回归**
  - Run: `npx playwright test tests/browser/interaction.spec.cjs tests/browser/visual-study.spec.cjs`
  - Expected: 全部通过（walk 视角相关的测试都在这两个文件里）。
- [ ] **Step 6: 采集上下文**
  - Run: `node tools/blender/capture-core.cjs`
  - Expected: 输出三区的格网尺寸，以及 handStreets ≥ 10、towers ≥ 15；`output/osm/core-context.json` 存在。
- [ ] **Step 7: 提交**
  ```bash
  git add src/04-streets.js src/streets.gen.js src/04-scene.js build.sh tools/blender/capture-core.cjs tests/browser/street-blocks.spec.cjs
  git commit -m "feat(streets): mask core boxes and capture the avoidance context"
  ```

### Task 5: Blender 入口，出审图和生成文件

**Files:**
- Create: `tools/blender/streets.py`
- Modify: `src/streets.gen.js`（由脚本生成）

**Interfaces:**
- Consumes:
  - Task 2、3 的 `streetgeo.layout()`；
  - Task 1 的 `output/osm/*.json`；
  - Task 4 的 `core-context.json`。
- Produces:
  - `src/streets.gen.js`：`const STREETS = {hankou: L, wuchang: L, hanyang: L};`，`L` 是 `layout()` 的结果，坐标保留两位小数。
  - `output/architecture/streets.blend`：三区各一个集合，含路面、地块方框和设施。
  - `output/architecture/streets-<key>.png`：正交俯视图，1600 px 宽。

- [ ] **Step 1: 实现 `streets.py`**
  - `streetgeo` 用 `importlib` 按路径加载。
  - 在临时场景里，路面画成带宽度的面，地块画成按屋型尺寸的扁方盒，设施画成点或线。
  - 正交相机对准每区的包围框。
  - 写 `.blend` 和 PNG；最后写 `streets.gen.js`，并打印每区的 lots、routes、lamps 数量。
- [ ] **Step 2: 在 Blender 里运行**
  - Run：
    ```
    python3 -c "import socket,json;s=socket.create_connection(('127.0.0.1',9876));s.sendall(json.dumps({'type':'execute_code','params':{'code':\"import runpy; runpy.run_path('$PWD/tools/blender/streets.py', run_name='__main__')\"}}).encode());print(s.recv(65536).decode())"
    ```
  - Expected:
    - 输出 `"status": "success"`；
    - 每区 lots 在 80 到 320 之间，三区合计 ≤ 750；
    - 三张 PNG 存在；
    - `wc -c src/streets.gen.js` ≤ 300000。
- [ ] **Step 3: 看审图**
  - 用 Read 打开三张 PNG，逐张确认：
    - 房子沿街成排；
    - 保护圈处是空的；
    - 江面和山上没有地块；
    - 没有孤立的小块。
  - 不合格就回到 Task 2 或 Task 3 调参数，重跑 Step 2。
- [ ] **Step 4: 提交**
  ```bash
  git add tools/blender/streets.py src/streets.gen.js
  git commit -m "feat(streets): bake core street layouts from Blender"
  ```

### Task 6: 网页落位道路与房屋

**Files:**
- Modify: `src/04-streets.js`（加 `buildCoreStreets`）
- Modify: `src/04-scene.js`（`districtRoute` 加 `edged`；在 `riverfrontBlocks` 落位循环之后、`cityGround.occupied = …` 之前调用 `buildCoreStreets`）
- Modify: `tests/browser/street-blocks.spec.cjs`

**Interfaces:**
- Consumes：Task 4 的 `buildLot(…, {tight: true})`、`inGuard`、`cityGround.coreGuards`；Task 5 的 `STREETS`。
- Produces:
  - `buildCoreStreets({route, lot, occupied, roadAt, approachHalfWidth, guards}) -> void`；
  - `districtRoute({…, edged: false})`：`edged` 为 true 时写入 `walkEdge`，材质用 `riverfrontPavingInk(base, true)`，不做 `riverfront` 的延迟登记，也不触发 `walkCutsLot`；
  - `cityGround.coreLots` 填充，每项为 `{x, z, c, s, scale, kind, area}`；
  - `cityGround.coreRoutes`：每项为 `{a, b, width, cls, area}`，即切段后实际画出的路段。

- [ ] **Step 1: 补测试**（追加到 `street-blocks.spec.cjs`）
  - `core houses face a street`：每区 `coreLots` 中至少 85% 满足：正面中点到最近 `coreRoutes` 中线的距离 ≤ 半路宽 + 1.2，且正面方向与该路段方向的夹角在 90° ± 15° 以内（即 `|dot| ≤ .259`）。
  - `core houses stay off every road`：每个 core lot 的矩形到 `cityGround.streets` 中每条路段的距离 ≥ 半路宽。
  - `core lots stand on flat land`：每个 core lot 的四角都满足 `onLand`，且 `terrainTop ≤ LAND_Y + .48`。
  - `core density stays in range`：每区 `coreLots` 数量在 80 到 320 之间，三区合计 ≤ 750。
  - `core roads avoid guards and approaches`：`coreRoutes` 的每个端点和中点都不在保护圈内，且 `roadAt(x,z)?.distance ≥ approachHalfWidth + .85`。
- [ ] **Step 2: 运行，确认失败**
  - Run: `npm run build && npx playwright test tests/browser/street-blocks.spec.cjs`
  - Expected: 新增的 5 条 FAIL（`coreLots` 为空）
- [ ] **Step 3: 实现 `buildCoreStreets`**
  - 路线按 1 单位切段，碰到 `occupied(x,z,width/2+.3)`、引道或保护圈的段落切掉，残段短于 3 的丢掉。
  - 每一段调 `districtRoute`：`main` 和 `street` 用 `{plain: true, edged: true}`，`lane` 用 `{earthy: true}`，`walk` 用 `{material: 'BankStone', edged: true}`。
  - group 设为「`<区名>真实街区`」，区名用汉口、武昌、汉阳。
  - lot 逐个调 `buildLot(kind, {x,z}, yaw, scale, height, {tight: true})`，成功的记进 `coreLots`。
  - verges 逐个 push 进 `cityGround.verges`。
- [ ] **Step 4: 运行，确认通过**
  - Run: `npm run build && npx playwright test tests/browser/street-blocks.spec.cjs`
  - Expected: 8 passed
- [ ] **Step 5: 提交**
  ```bash
  git add src/04-streets.js src/04-scene.js tests/browser/street-blocks.spec.cjs
  git commit -m "feat(streets): lay real core streets and frontage houses"
  ```

### Task 7: 院墙、门头、路灯与广场

**Files:**
- Modify: `src/04-streets.js`
- Modify: `tests/browser/street-blocks.spec.cjs`

**Interfaces:**
- Consumes：Task 6 的 `buildCoreStreets` 和 `cityGround.coreRoutes`。
- Produces：场景里新增四个对象：
  - `City furniture / walls`、`City furniture / gates`、`City furniture / lamps`，均为 `InstancedMesh`，材质用 `inkMat` 现有墨色；
  - `City furniture / plazas`，铺地面片，材质沿用 `M.bankPath`，另加一圈墨线边框。
- 每个实例落位前，检查 `occupied()`、引道和保护圈；冲突的不放。

- [ ] **Step 1: 补测试**
  - `furniture stays within budget`：三个 InstancedMesh 的「几何三角形数 × count」之和 ≤ 40,000。
  - `furniture keeps off roads, approaches and guards`：每盏路灯、每个门头中心到 `cityGround.streets` 的距离 ≥ 半路宽，`roadAt` 距离 ≥ `approachHalfWidth + .85`，且不在保护圈内。
  - `lamps line the main streets`：每区至少 20 盏路灯。
- [ ] **Step 2: 运行，确认失败**
  - Run: `npm run build && npx playwright test tests/browser/street-blocks.spec.cjs`
  - Expected: 3 条 FAIL
- [ ] **Step 3: 实现**
  - 院墙：高 0.55、厚 0.12 的长方体，每段墙一个实例。
  - 门头：两根柱加一块额枋，总高 1.1。
  - 路灯：一根高 1.4 的杆加一盏 0.18 的灯。
- [ ] **Step 4: 运行，确认通过**
  - Run: `npm run build && npx playwright test tests/browser/street-blocks.spec.cjs tests/browser/model-budget.spec.cjs`
  - Expected: 全部通过
- [ ] **Step 5: 提交**
  ```bash
  git add src/04-streets.js tests/browser/street-blocks.spec.cjs
  git commit -m "feat(streets): add compound walls, gates, lamps and squares"
  ```

### Task 8: 验收、文档与整洁

**Files:**
- Modify: `README.md`：目录表加 `streets.gen.js`、`04-streets.js`、`tools/geodata/osm.py`、`tools/blender/streetgeo.py`、`tools/blender/streets.py`、`tools/blender/capture-core.cjs`；「Blender 建模与渲染」加一小节，写重新生成核心街区的四条命令；「数据与许可」加「街道数据也来自 OSM」。
- Modify: `.claude/tidy.json`：仅当审计提示新目录 `tests/python/` 未声明时才改。

- [ ] **Step 1: 前后截图对比**
  - 在 master 构建和本分支构建上，各运行一次：`node /tmp/shuimo-leaves/capture.cjs "$PWD" <scratchpad>/<before|after> walk repetition guiyuan tower`。
  - Expected:
    - 8 张 `walk-*` 图前后肉眼一致；
    - `repeat-hankou-lanes`、`repeat-tower-lanes` 中能读出成排沿街的房屋和带描边的街道。
- [ ] **Step 2: 体积**
  - 分别在 master 和本分支运行 `npm run build`，对比 `wc -c dist/index.html`。
  - Expected: 增长 ≤ 400 KB。
- [ ] **Step 3: 帧率**
  - 用与树叶分支相同的交替对比方法，在 scratchpad 里写临时脚本，静止和拖动各跑 6 轮。
  - Expected: 两项下降都 ≤ 5%。
- [ ] **Step 4: 全量测试**
  - Run: `npm test`
  - Expected: 全部通过。已知的不稳定用例（WebKit reduced-motion、Chromium far-hills pan、双桥图录解码）失败时重跑一次，以重跑结果为准。
- [ ] **Step 5: 整洁审计**
  - Run: `python3 ~/.codex/skills/tidy/scripts/audit.py .`
  - Expected: 0 个错误。
- [ ] **Step 6: 提交**
  ```bash
  git add README.md .claude/tidy.json
  git commit -m "docs: describe the real core street blocks"
  ```
