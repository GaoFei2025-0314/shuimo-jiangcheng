# 核心区真实街区：沿街填屋型

## 意图

近看时街区不够精致。截图里的主要毛病不是单栋房子的细节，而是街区结构：房子散在空白纸面上，朝向各异，彼此之间没有街巷；道路是几条浅色带子，路口和房屋对不上；院墙、路灯、街沿这些街边设施几乎没有。整个画面像模型摆在桌上，不像一座有街有巷的城。

这次在三处核心区改用 OpenStreetMap（OSM）的真实路网围出街区，再沿街面一栋挨一栋排现有屋型，街区内部留出后巷和院子，并补上街沿、院墙和路灯。数据由离线脚本拉取，在 Blender 里清洗、成块、分地块并出审图，最后导出成和地标、树木一样的生成文件。网页读取这份文件来落位房屋和道路。

用户选定混合方案（核心区真实、其余保持画意），房子的摆法选「沿街填屋型」。

## 目标

1. 三处核心区的房屋都沿真实街道排列：正面朝街，同一街面共用建筑线，相邻屋舍首尾相接或只留窄缝。
2. 街区内部有后巷和院落，不再是一片空白纸面。
3. 路网分级可见：主路宽、带街沿和行道树；支路窄；后巷是石土小径。路口形状来自真实交叉口。
4. 街边设施：街沿线、院墙与门头、路灯、少量行道树。墨线和设色沿用现有材质。
5. 在两江近景（`repeat-tower-lanes`、`repeat-hankou-lanes` 等取景）里，一眼能读出「这是一条街」。

## 非目标

- 不新增屋型，不改屋型本身的建模。屋型精修是下一步，单独做。
- 不追求测绘精度，也不一栋对一栋还原真实建筑轮廓。
- 核心区以外的街坊、地标、桥、树和远山都不动。
- 网页运行时不联网取 OSM 数据。

## 反目标（技术上做成了也算失败）

- **画面变挤变碎**：真实小路全画出来，满屏细线和小房子，丢了水墨留白。
- **观画步行视角被破坏**：`walk-hy-*`、`walk-wc-*` 八个街巷近景是手工贴合的（`fittedRoofs`、滨水院埕、茶巷等），这些地方任何一处错位都算失败。
- **性能或体积明显变差**：帧率下降超过 5%，或单文件增长超过 400 KB。
- **地标被街区挤占**：地标包围盒、桥头引道、山坡上不能长出房子。

## 约束

- **坐标**：沿用 `src/01-core.js` 的投影：`O = [114.29694, 30.54694]`，`MPU = 13`，`M_LON = 111320·cos(30.55°)`，`M_LAT = 110900`，`+x` 正东，`−z` 正北。Python 端必须用同一组常数。
- **尺度矛盾**：屋型是夸张比例。`halfWidth = 5.25`、`halfDepth = 3.95`，按 0.78–1.08 的缩放，一栋屋占地约 100–150 米见方，而汉口老街区的真实街块只有 100–200 米。结论（我的决定）：
  - 核心区屋型缩放取 **0.50–0.62**，接近滨水街坊现用的 0.58，约 65 × 50 米。
  - 只取 `primary / secondary / tertiary` 三级道路，加上筛选后的 `residential / unclassified / living_street` 围街块。
  - 短于 6 单位的路段、面积小于 60 平方单位的街块并掉。
  - 更细的后巷不取自 OSM，在街块内部按背靠背两排之间的缝隙生成。
- **预算**：三角形总数 ≤ 1,500,000（`tests/browser/model-budget.spec.cjs`）。每个屋型变体的三角形数不得超过基线的 3 倍。单文件增长 ≤ 400 KB。
- **许可**：OSM 数据是 ODbL 1.0。页面右下角已有「© OpenStreetMap 贡献者」署名，README「数据与许可」一节补一句：街道数据也来自 OSM。
- **文件规范（Tidy）**：
  - 原始下载放 `output/osm/`，该目录已被 `/output` 忽略。
  - 生成文件 `src/streets.gen.js` 入库，与其它 `.gen.js` 一致。
  - 新脚本放 `tools/geodata/` 和 `tools/blender/`，文件名用 ASCII。
  - README 的目录表同步更新。

## 范围：三处核心区

| 键 | 名称 | 经纬度范围（西, 南, 东, 北） | 框内被遮罩裁剪的现有 `district()` |
|---|---|---|---|
| `hankou` | 汉口江滩老街（江汉关至水塔） | 114.278, 30.571, 114.300, 30.590 | `district(114.292, 30.580, …oldTown)` |
| `wuchang` | 武昌蛇山至昙华林 | 114.290, 30.538, 114.312, 30.562 | `district(114.295, 30.540…)`、`district(114.302, 30.557…)` |
| `hanyang` | 汉阳龟山至归元寺、古琴台 | 114.247, 30.540, 114.272, 30.562 | `district(114.266, 30.554…)`、`district(114.251, 30.543…)` |

- **范围的取法（我的决定）**：范围是轴对齐的经纬框；实际生效的是框内、陆地上、地标保护区以外的部分。
- **`urbanCore()` 楼群不动**：三处高层楼群照旧保留，作为天际线。核心区街块与它们重叠的地方，由已有的 `occupied()` 检查自然避让。

## 不能碰的地方（保护区）

下面这些照原样保留。新街块在它们周围避让，不得覆盖或改变它们：

- `fittedRoofs` 里的 12 个手工贴合屋位。
- `riverfrontBlocks`、`buildRiverfrontAlleys`、`tieHanyangTeaLane`、`dressRiverfrontGround`、`dressNeighborhoodCourts`、`buildBridgeQuarterDetails`、`buildHanyangBridgeCourts`、`buildHanyangTeaStreetApartments`、`buildWuchangStreetEaves` 生成的所有物件。
- `buildDistrictRoutes()` 里的两桥街道、武昌内陆街廊和滨水步道。
- 地标包围盒外扩 2.2（沿用 `landmarks`）、桥头引道（`offBridge`）、坡地（`terrainTop > LAND_Y + .48`）。

**实现方式（我的决定，经 Gemini 审阅后修订）**

- **保留全部 9 个 `district()` 调用，只做空间裁剪。** 这 5 个 `district()` 不能删：
  - 武昌 `district(114.295, 30.540, …)` 生成了 `fittedRoofs` 里武昌的 5 个屋位；
  - 汉阳、武昌两处 `district()` 规划的街道，经 `pavedLine()` 变成 5 段 `oldStreetBed` 旧巷收口；
  - 9 个调用共用同一个 `citySeed` 随机序列，删掉中间几个，其余街坊的布局会跟着变。

  做法是给 `buildLot()` 加一道核心区遮罩：屋心落在核心区经纬框内、又不在步行保护圈内的地块，直接返回 `false`。`cityRandom()` 在调用 `buildLot()` 之前就已取过数，所以随机序列不变。被遮罩的街块不会登记进 `blocks`，它的 `plannedStreets` 也就不生成。
- **只在新内容落地处遮罩（用户决定 2026-11-29「空地保留旧房」）**：旧 `district()` 屋舍和旧网格街只在新布局附近放了屋或路的地方才让位（屋矩形碰到外扩 1.0 的新屋才让位，旧屋压着的新路由网页端按占地切开；旧街离新路中线不到两半路宽 + 0.3 或离新屋 1.0 以内才让位），其余核心区空地照旧保留旧房；短于 15、两侧半路宽 + 7 内没有屋舍的新路段收回不画。
- **步行保护圈**：以 8 个 `walk-*` 镜头的目标点，加上 12 个 `fittedRoofs` 屋位为圆心，各取半径 18 单位。圈内保留原有的 `district()` 街坊；新的街道、房屋、院墙和路灯都不进圈。保护圈的圆心和半径同时写进 Blender 脚本（成块前先裁掉）和网页端（落位时再检查一遍）。
- **落位顺序**：`buildCoreStreets()` 放在 `riverfrontBlocks` 落位循环之后、`cityGround.occupied = …` 之前。这样 `urbanCore()` 楼群、滨水街坊和滨水步道都已先占好位置，新街块只做避让，不会抢它们的地方。之后的 `dressNeighborhoodCourts(lots)` 等收尾函数照常运行，新屋舍也能用上院埕装饰。
- **沿街紧排需要专用检查**：`buildLot()` 用屋型外接圆做避让，这对沿街紧排太保守。按设计的退线和间距，每栋沿街屋都会被自己临的那条街拒绝，相邻屋和背靠背屋也会互相拒绝。所以给 `buildLot()` 加一个 `tight` 选项，只在核心区地块上开启：
  - 屋与屋之间改用矩形对矩形（分离轴）判断，允许 0.05 的间隙；
  - 屋与路之间改用矩形到路段的距离，要求不小于半路宽 + 0.15；
  - `fits()`、`landmarkAt()`、`offBridge()`、坡度这几项检查保持不变。
- **新路面也要避让**：`districtRoute()` 本身不检查 `occupied()`、`offBridge()` 和 `roadAt()`。所以网页端先把每条新路线按 1 单位切成小段，碰到已有屋舍、桥头引道（`roadAt` 距离小于 `approachHalfWidth + .85`）或步行保护圈的段落就切掉，剩下的连续段再交给 `districtRoute()`。短于 3 单位的残段丢掉。
- **与手绘主干道去重**：`buildDistrictRoutes()` 已经画了两桥街道、武珞路、中北路等。Blender 脚本读这些中心线（从 `capture-city.cjs` 采出的 `cityGround.streets` 里取带 `group` 的那些），凡是和它们相距小于 4 单位、方向夹角小于 20° 的 OSM 路段，一律丢弃，以手绘主干道为准。手绘主干道同时作为切街块的边界参与成块。
- **与 `urbanCore()` 楼群的关系**：楼群照常落位，它自带的网格街道也保留。Blender 用采出的楼群屋位外扩 2 单位作为禁建区，新地块和设施都不进去；OSM 路网可以从楼群旁边穿过，压到楼的路段由网页端按上一条规则切掉。

## 做法

### 一、取数据：`tools/geodata/osm.py`

- 用 Overpass API 按上面三个框各请求一次，结果存为 `output/osm/<键>.json`。文件已存在就跳过，加 `--refresh` 才重新下载。
- 请求时 User-Agent 用通用名 `shuimo-jiangcheng-geodata`。
- 取以下内容：
  - **道路**：`highway` 为 primary / secondary / tertiary / residential / unclassified / living_street / pedestrian 的路段。
  - **建筑**：`building` 轮廓，包括 tags 和 `building:levels`。
  - **院落类用地**：`amenity` 为 school / hospital / university / place_of_worship，以及 `landuse` 为 residential / commercial / industrial 的多边形。
  - **广场与公园**：`leisure=park`、`place=square` 的多边形。
- 投影在后面的 Blender 脚本里做，这一步只存原始经纬度。

### 二、Blender 里成块和分地块：`tools/blender/streets.py`

通过 Blender MCP 的 `execute_code` 运行，和 `build.py` 的调用方式相同。

1. **投影与清洗**
   - 经纬度换成地图单位。
   - 双向分离的车道按中线合并：同名、平行、间距小于 2.5 单位的两条合为一条。
   - 端点距离小于 1.2 单位的路口吸附到一起。
   - 用 Douglas–Peucker 简化，容差 0.35 单位。
   - 丢掉落在水体、陆地之外、地标保护区内的路段。
   - 水体判定在 Blender 里重建：读 `src/geodata.gen.js` 的岸线，或读 `capture-city.cjs` 采出的地形。
2. **分级**
   - primary、secondary 定为**主街**，宽 3.3；
   - tertiary 定为**街**，宽 2.4；
   - residential、unclassified、living_street 定为**巷**，宽 1.5；
   - pedestrian 定为**步行街**，宽 1.8，用石板铺装。
   - 巷级路段只保留两端都连到更高级道路、长度 ≥ 6 的，其余丢掉。
3. **成街块**
   - 路网连同岸线一起切成多边形。
   - 面积 < 60 平方单位的街块并入相邻街块；> 900 的从最长边中点补一条巷，分成两块。
4. **分地块（沿街填屋型）**
   - 每个街块向内退「道路半宽 + 0.4」作为建筑线。
   - 沿建筑线每条边，按屋型宽度（`2·halfWidth·scale`）排地块，相邻地块留 0–0.3 的缝。正面朝街，背面朝街块中心。
   - 街块进深够放两排背靠背时，两排之间留 1.1–1.5 宽的后巷，后巷两端接到街上。
   - 进深只够一排时，后面留作院子。
   - 屋角处转向的地块按角平分线处理；放不下的角位留空，做成院墙转角。
5. **选屋型与高度**
   - 看地块中心附近 OSM 建筑的 tags：
     - `industrial / warehouse` 选 `wharf`；
     - `apartments` 或楼层 ≥ 6 选 `apartment`；
     - `commercial / retail` 且临主街，选 `arcade`；
     - 其余选 `lane`。
   - 汉口江滩临主街一侧提高 `arcade` 的比例，用来呼应租界洋行街。
   - 高度：有 `building:levels` 时，按楼层数换成屋型的高度比例，限制在 0.45–1.1；没有时按区域给默认值。
   - **留白规则（用户决定）**：
     - 地块附近 OSM 建筑缺失，但街块落在 `landuse = residential / commercial / industrial` 或院落类用地内时，照常排房：
       - 居住用地默认排 `lane`；
       - 商业用地默认排 `arcade`；
       - 工业用地默认排 `wharf`。
     - 既无建筑、也无用地标注的街块留空，作为留白。
     - 公园和广场一律不排房。
6. **街边设施**
   - 主街和街两侧每 7–9 单位放一盏路灯，与已有的 `cityGround.verges` 行道树错开。
   - 院落类用地的边界画低院墙，并在临街最长边的中点开一个门头。
   - 广场和公园只画铺地轮廓，不放房子。
7. **审图**
   - 输出 `output/architecture/streets-<键>.png`，每区一张俯视图；
   - 输出 `output/architecture/streets.blend`，按区分集合，可以手调后重新导出。
8. **导出 `src/streets.gen.js`**
   ```js
   const STREETS = {
     hankou: {
       routes: [{ cls:'main'|'street'|'lane'|'walk', points:[[x,z],...] }],
       lots:   [[kind, x, z, yaw, scale, height], ...],
       walls:  [[[x,z],...], ...],
       gates:  [[x, z, yaw], ...],
       lamps:  [[x, z, yaw], ...],
       plazas: [[[x,z],...], ...]
     },
     wuchang: {...}, hanyang: {...}
   };
   ```
   坐标保留两位小数。

### 三、网页落位：`src/04-streets.js`

- 新文件，由 `build.sh` 拼在 `04-scene.js` 之前，与 `04-districts.js` 同级。函数 `buildCoreStreets(route, lot)` 在 `buildCityBlocks()` 里调用，位置在 `buildDistrictRoutes(...)` 之后。
- **道路**：先按上面的规则切掉冲突段，再调用已有的 `districtRoute()`。
  - 宽度按分级给；巷级用 `earthy:true`，步行街用 `material:'BankStone'`。
  - `plain:true` 的路面现在只是纯色带，没有描边。所以给 `districtRoute()` 加一个 `edged` 选项：照 `riverfront` 的做法写入 `walkEdge` 属性，并用 `riverfrontPavingInk()` 画边缘墨线，但不走 `riverfront` 的延迟登记，也不触发 `walkCutsLot` 删屋。
  - 主街和街开 `edged`，巷不开。街沿就用这道描边墨线表示，不加实体几何。
- **行道树**：主街两侧每 9–11 单位往 `cityGround.verges` 推一个点，左右交错，路口两侧各留出 4 单位不种。树种和避让交给 `04-planting.js` 的现有流程。
- **房屋**：对每个 lot 调用 `buildLot(kind, {x,z}, yaw, scale, height, {tight:true})`。被拒绝的地块直接跳过，不重试。变体由已有的 `chooseVariant` 和 `lotVariants` 决定。
- **院墙、门头、路灯**：新增三个 `InstancedMesh`，用 `inkMat` 的现有墨色。
  - 院墙用细长方体；门头沿用「里分」门楼的简化体量；路灯是一根杆加一盏灯。
  - 三者合计不超过 40,000 个三角形。
  - 每个实例落位前同样检查 `occupied()`、引道和步行保护圈，冲突的不放。
- **广场**：只有 `place=square` 和步行广场画成浅色铺地面片，外加一圈墨线边框。`leisure=park` 只在 Blender 里用作禁建区，不导出铺地，所以龟山、蛇山、江滩这些公园的现有地貌不受影响。
- **5 个 `district()` 调用全部保留**，改用核心区遮罩裁剪，见上面的「实现方式」。

### 四、测试：`tests/browser/street-blocks.spec.cjs`

1. **正面朝街**：三处核心区里，`buildCoreStreets` 落位的房屋至少 85% 满足：屋前中点到最近的街道中线距离 ≤ 半路宽 + 1.2，且朝向与路段方向的夹角在 90° ± 15° 以内。
2. **房不压路**：没有房屋的占地矩形与任何街道或巷的路面相交。
3. **留白与密度**：
   - 每区新增房屋落在 80–320 栋之间。
   - 三区合计不超过 750 栋。
   - 三角形预算是硬上限，它决定了房屋数量的上界：
     - 现场景共 1,293,507 个三角形，预算上限 1,500,000，余量约 206,000；
     - 屋型平均约 350 个三角形，被遮罩裁掉的旧街坊还能腾出一部分；
     - 院墙、门头、路灯合计占用 40,000。

   如果数量超出，在 Blender 里先取消巷级街块的背靠背双排（只排临街一排），仍然超出就提高巷级路段的长度门槛。
4. **保护区原样**：`fittedRoofs` 的 12 个屋位在场景里仍然存在，位置不变。八个 `walk-*` 视角的现有回归测试全部通过。
5. **预算**：现有的 `model-budget.spec.cjs` 照常通过。

另外，用 `/tmp/shuimo-leaves/capture.cjs` 的 `repetition` 和 `walk` 取景，前后各截一组图，人工对比。

## 方案比较

| 方案 | 做法 | 取舍 | 结果 |
|---|---|---|---|
| 一、全面真实数据 | 全城用 OSM 路网和建筑轮廓 | 位置最准；工作量最大，画面易碎，体积大 | 未选 |
| 二、只精修屋型 | 位置不变，只给屋型加细节 | 改动小；街区结构的问题还在 | 未选 |
| **三、混合** | 三处核心区用真实路网围街块，屋型沿街填 | 真实感和画意兼顾，体积可控 | **用户选定** |

房屋摆法另有两种：

- **沿街填屋型**：屋型沿街面排列，街块内部生成后巷和院子。**用户选定。**
- **按真实轮廓一对一**：每个 OSM 轮廓放一栋屋型。数据有碎片、有空洞，需要大量清理，而且和夸张比例冲突。未选。

## 留给实现者的决定

- 简化容差、吸附距离、街块面积阈值都可以微调，以审图和截图为准。
- 门头、路灯的具体造型，满足三角形预算即可。
- 汉口段的 Overpass 数据被限流时，可以加重试，或换用 `overpass.kumi.systems` 镜像。
- `streets.blend` 手调后再导出，是否覆盖 `streets.gen.js` 由实现者决定。如果做成工作流，README 要写明。
