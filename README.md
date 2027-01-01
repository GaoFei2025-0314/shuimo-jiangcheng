# 水墨江城

> 更新于 2027-01-01 · 111 处地点 · 124 件模型 · 408 张精修图

一张可交互的三维武汉城图，Three.js 手写 NPR 水墨渲染，输出为单文件 HTML。

汉水自西北来，于南岸嘴汇入长江；江北为汉口，两江之间是汉阳，大江东南岸为武昌。
三镇按经纬度投影，水平方向每单位约 13 米。城区山地以实测高差的 1.36 倍起稿，蛇山为衔接桥头与楼台取 2.7 倍，随后平滑山肩和坡脚。单体展厅按米制模型展示，地图上的近邻场地和桥岸另作缩放与避让。

默认从「两江 · 龟蛇锁大江」进入，以龟蛇两山、大桥和黄鹤楼为构图中心；「回全城」可从任一景点返回总览。「观画」可收起题诗、竖牌与导览，按 Esc 或点「退出观画」恢复。
地图标出 111 处地点，包含 13 座桥。点「黄鹤楼」可从西侧看见山脚入口、三层院落和山顶主楼。北阶绕出台基后连接钟台、白云阁、四季牌坊和岳飞广场，南侧支路通往落梅轩。点「建筑图录」可看各自的相机渲染，再从图录定位到地图。红楼可近看门楣与山花、俯瞰后院与两翼。[实拍来源与 Blender 导出步骤](docs/landmark-atlas.md#多视角校形)。黄鹤楼另有顶层四面匾额特写，「细部」按西、东、南、北依次翻看，武汉长江大桥可近看桥头堡、桁架和铸铁栏花，鹦鹉洲长江大桥可顺主缆看到吊杆与边梁的接头。两桥的构件与桥名特写都可定位到地图，并可点「回全桥」或按 Esc 退回全桥。点顶栏「游街巷」或在图录里点「游两岸街巷」，可从八处近景进入茶棚、里分、门院或回望双桥，可选汉阳或武昌的斜俯视，也可切入武大樱道、东湖听涛水杉堤、磨山楚天台石阶、古琴台月湖曲岸与宝通寺山门石阶五处外围「名胜步道」（在对应景点点顶栏「游街巷」可直接步入该处步道）。两侧「‹」「›」可顺序切换全部十五处游览视角。顶栏「四时」（窄屏收在「⋯」内，快捷键 `S` / `Shift+S`）可在「平居浅绛 · 春樱淡绛 · 烟雨空濛 · 秋林霜叶 · 暮雪留白」五卷意境间切换。景点、步道与四时卷色都会保存在网址中，可直接分享。

两江沿岸的里分、洋行、仓房、住宅与塔楼各有两到三种轮廓。三镇腹地沿简化的 OpenStreetMap 道路放样街屋，用每栋 12 个三角形的悬山坡顶体块补齐武昌南片、沙湖至省博走廊、青山北岸、汉口两翼与汉阳南岸的图底肌理，东湖半岛与郊野则铺以散居水村、攒三聚五林带及水墨陂塘田埂覆被。山林和街旁的松、阔叶树、柳、樱和水杉各有三种树形。前一版构图的同尺寸对照见[历史视觉样板](docs/visual-study.md)。

## 建筑展厅

从地图顶栏的「建筑展厅」（手机在「⋯」中），或从图录的「进入三维展厅」打开当前景点。地图和展厅共用单文件，`?gallery#tower` 直达黄鹤楼，`?gallery#gude` 直达古德寺。展厅只初始化相机、灯光和当前展品。目录按汉口、武昌、汉阳、东湖和桥梁筛选，共有汉口 25 件、武昌 59 件、汉阳 19 件、东湖 8 件、桥梁 13 件。

选「高校」可连续翻看 25 所高校的 30 件建筑和 117 张精修图，其中武汉大学 6 件，其他各校各 1 件。在地图的「建筑图录」中选「高校建筑」下的任一地点，进入展厅时会自动打开高校专题。网页版用 `?gallery&campus#scuec`，独立展厅用 `wuhan-models.html#campus/scuec` 直达中南民族大学双子塔。专题内用两位序号，回到「全部」后选一件恢复全册三位编号。

图录把 13 件可独立旋转的模型归在相关地点下。晴川阁可看铁门关，楚天台可看磨山双凤标，黄鹤楼可看五件西区单体，白云阁可看千禧吉祥钟、春夏秋冬四坊和岳飞广场。选定一幅配景后点「进入三维展厅」即可查看这件模型。精修图可在主景和对应单体两处打开。

本地精修展厅 `output/architecture/wuhan-models.html` 可直接打开，默认展示古德寺。点击「GLB」保存当前模型，点击「精修图」对照 Blender 渲染。完整交换文件和分层工程分别在同目录的 `wuhan-glb.zip`、`wuhan-blender.zip`。原尺寸视图包 `wuhan-plates.zip` 按模型分成 124 个目录，每件以全貌开头。三份压缩包、独立展厅和 `wuhan-models.png` 图录共用同一套编号。地图版按地点解压轻量网格，精修展厅保留独立 GLB 的构件和材质。

本地交付还附上六张选景图。`wuhan-campus.png` 展示 25 所高校的代表建筑，`wuhan-seasons.png` 收录武大老斋舍春樱、民大双子塔烟雨、武汉商学院湖畔秋林和武汉设计工程学院图书馆暮雪，`wuhan-highlights.png` 展示古德寺等五处，`wuhan-models.png` 按类别排出全套模型，`wuhan-details.png` 收录二十张近景，`wuhan-elevations.png` 比较九处地标的正投影。立面图的下排比例为上排的十分之一，测量基准见[九处地标的比例复核](docs/landmark-atlas.md#九处地标的比例复核)。这六张图取自展厅和地图，需另行取景。

- 拖动旋转视角，滚轮或双指缩放，放大后可用右键或双指平移。松手 3 秒后恢复缓慢旋转，约 72 秒转一圈。点击「自动旋转」可暂停或继续。系统偏好减少动态效果时默认静止。
- 可在「全部建筑」选择展品，也能用左右按钮按图录顺序切换。「返回地图」定位到当前景点，行吟阁的展厅网址为 `?gallery#lake`，地图网址为 `#view=xingyin`。
- 用 Tab 聚焦画布后，方向键旋转，`+` 和 `-` 缩放，Home 恢复初始视角。Esc 关闭建筑目录。

## 地图近景设色

三维地图和街巷漫游使用 `src/architecture-ink.js` 设色。参考[故宫所刊历代《黄鹤楼图》](https://www.dpm.org.cn/Uploads/file/2025/04/23/1745375111fhtzQLUVm260.pdf#page=2)的柱廊和[夏永《岳阳楼图》](https://www.dpm.org.cn/collection/paint/234416.html)的疏密，瓦垄顺坡，朱柱之后透出窗纸，匾额留重墨。笔触跟随三维构件，远处细线逐渐隐去。建筑展厅与二维建筑图录保留原有设色。

沿街民居借鉴[吴冠中《双燕》](https://hk.art.museum/sc/web/ma/collections/wu-guanzhongs-paintings-and-personal-archives.html)的白墙与深窗。老汉口的赭色砖屋和石巷取材于[咸安坊修缮记录](https://www.wuhan.gov.cn/sy/whyw/202208/t20220801_2015903.shtml)，按街区做艺术化分布。条石按实际道路的走向和里程排布，支巷间露土，山径保留土色。可从 `#walk=wc-court` 看灰瓦和墙脚，从 `#walk=hy-door&season=rain` 看雨天的石板与门槛。

## 构建

```bash
npm ci
npm run build        # src/ → dist/index.html
```

构建产物 `dist/index.html` 是可以直接通过 `file://` 打开的单文件，可离线分发。Three.js r128、OrbitControls、BufferGeometryUtils、GSAP 3.12.5 和页面使用的字体都内联在文件中。WebGL 不可用、图形上下文丢失或场景初始化失败时，页面会显示提示和「重新加载」入口。

`npm ci` 安装锁定版本的库和开发工具。构建需要 Node.js 进行语法检查，优先使用本地 Terser 压缩应用代码。Terser 不可用时会输出经过语法检查的未压缩代码。缺少 Node.js、缺少内联依赖或源码语法错误都会中止构建，并保留上次有效产物。`build.sh` 直接内联已压缩的 `src/architecture.gen.js`。页面初始化时通过 `DecompressionStream` 一次性解压建筑数据，随后同步构建网格。

```bash
npx playwright install chromium webkit
npm test
# 可选：通过 file:// 离线打开单文件并验证音乐开关
node tests/live-smoke.cjs chromium
node tests/live-smoke.cjs webkit
```

`npm test` 运行构建、建筑几何编解码、陆地与湖泊判定等价性、Python 单元测试，以及 Chromium 和 WebKit 的浏览器回归。浏览器用例覆盖单文件离线打开、字体加载和失败恢复。截图、报告和失败追踪保存在 `output/playwright/`。此前的验收记录见 [体验修复验收](docs/repair-map-experience.md)。

### 测试分级

一个任务的各阶段在同一分支上连续提交，只开一个 PR、合并一次。阶段成果用 PR 的 Vercel 预览或截图确认，不靠逐段合并。

| 级别 | 时机 | 命令 | 内容 | 耗时 |
|---|---|---|---|---|
| L1 快速 | 每次改完 | `npm run test:quick` | 构建、几何编解码、地形判定与 Python 单元测试 | 约 10 秒 |
| L2 相关 | 每个阶段提交前 | `npm run test:affected` | L1，再按改动文件挑出相关的浏览器用例，只用 Chromium | 数分钟 |
| L3 全量 | 合并前一次 | `npm test` | 全部用例，Chromium 与 WebKit，两个进程并行 | 约 21 分钟 |

`test:affected` 对比 `origin/master` 与当前分支（含未提交和新建文件），打印每个文件挑中的用例，规则在 `tests/affected.cjs`。改动 `01-core.js`、地形、构建脚本、测试夹具、依赖或未登记的源码时会跑全部浏览器用例；只改文档和离线测试时跳过浏览器。`-- --dry-run` 只列出选择结果，`-- --base <ref>` 换对比基线，其余参数传给 Playwright。新增浏览器用例文件时同步登记到 `tests/affected.cjs`，`tests/affected.test.cjs` 会检查清单是否齐全。

### 重新生成离线字体

页面文案、诗句或地名使用新字符时，运行字体脚本重新提取页面和源码中的字符。脚本从 Google Fonts 官方仓库的固定版本下载 Ma Shan Zheng 和 Noto Serif SC，生成 `assets/fonts/` 中的 WOFF2 子集，并保存 OFL 许可证。[Ma Shan Zheng 许可证](docs/ma-shan-zheng-ofl.txt) · [Noto Serif SC 许可证](docs/noto-serif-sc-ofl.txt)

```bash
python3 -m venv .scratch/fonts/venv
.scratch/fonts/venv/bin/python -m pip install fonttools==4.69.1 brotli==1.2.1
.scratch/fonts/venv/bin/python tools/fonts/subset.py
npm run build
```

修改建筑匾额和门楣题字时，编辑 `tools/fonts/glyphs.py` 中的 `INSCRIPTIONS`，用同一环境运行 `.scratch/fonts/venv/bin/python tools/fonts/glyphs.py`。脚本下载固定版本的霞鹜文楷 TC Medium，将轮廓抽稀后写入 `tools/blender/glyphs.gen.py`，再在 Blender 中重建模型。

## 浏览与无障碍

手机竖屏与矮横屏采用地图优先布局，右上角只留「⋯」与「乐」，题跋、回全城、游街巷、建筑展厅、观画收在「⋯」展开的纸色竖条里（Esc 或点空白处收起）；底部导航可横向滑动，详情按需展开。
界面控件只用宣纸、墨、朱砂三种材料：按钮不画框，键盘焦点统一为朱砂细线；桌面端首次切换景点后题诗淡到三成，悬停或聚焦时复现；点击桌面罗盘可平滑转向正北。
建筑图录按册页装裱，显示当前页码，可用两侧「‹」「›」、触屏左右滑动或方向键翻页。
全城和景点镜头根据界面实际占用空间自动取景；窗口变化只重排预设镜头，手动浏览的位置保留。全城、两江、黄鹤楼（与两江共享镜头）及东湖保留宽视角以展平远江天；其余建筑景点改用窄视角接近界画的平行透视，雾带、画心半径、远山天际线与像素级细部均按等效取景跨度与镜头距离解耦。
单指旋转，双指缩放或平移；桌面使用拖拽和滚轮。开始手势会立即取消正在进行的镜头切换。
牌签之间和界面之间保留至少 8px 间距；隐藏牌签不会进入键盘焦点，所有景点仍可用底部导航访问。
入场时远山先显，城市随墨晕从画心向外洇开，导览在动画期间即可使用。
浏览景点和「两江」时，画面以画心为准经营疏密：画心内的景物压深一层墨，保留窗瓦细节；画心外的街屋不再逐栋着墨，相邻人家按屋址聚成几处团块屋面，团块之间的房舍沉入地面淡墨，留出纸色。支持深度纹理时，画心外的楼群再经一道四象限 Kuwahara 抽象，碎屋抹成色块，描线随之淡细。只有「全城」保持整城均匀的墨色，手动拉到很远时也会恢复。街巷模式关闭这层淡化，以便近看窗格、瓦片和线脚。
全图设色锁在浅绛色谱：印版最后一道与建筑图录册页都把色相收拢到赭石与花青两段，并压低花青彩度，金顶、红砖和钢桥一律成赭石，草木与江水成淡苍青；朱砂只留给页面上的日与印章，落日边缘带宣纸水渍积色。印版描线按深度跃变与受光区分重按外廓与轻提内折；三叠远山按主次峰势起伏并留山腰横云，两江与群湖中泓留出纸光、近岸配木栈桥与乌篷泊舟点景。山体在启动时生成四方连续的色调笔触贴图（淡披麻皴、重披麻皴与攒三聚五苔点），按坡度与受光顺坡分组铺笔、留出飞白，并在近景镜头下适当退让主景建筑，远处自然退成山势淡墨。颜料颗粒、干笔断线和描线粗细的噪声都锚定在场景表面，随镜头一起移动，不会像隔着一层毛玻璃。
系统开启“减少动态效果”后，地图直接显示终态，镜头直接切换，水面、树草、烟雾、舟船和飞鸟停止自动运动，偏好变化即时生效。
镜头和交互静止约一秒后，环境动画以约 30 帧每秒绘制。重新交互时恢复正常绘制节奏，页面隐藏时暂停绘制。
拖动或飞行时，以及镜头停下后的约 650ms 内，地图关闭印版 MSAA 与画心外 Kuwahara 采样，将绘制缓冲限制在约 250 万像素内，随后恢复静景画质。
首帧绘制并就绪后，地图在空闲时分批预热场景和离屏通道的着色器，拖动、飞行或隐藏页面时暂停。
着色器预热后，地图在空闲时分批准备并烘焙街巷阴影，镜头靠近街巷时才启用阴影和描线。

## 目录

```
.claude/tidy.json   目录规范入口，链接到根目录的 .tidy.json
src/
  00-shell.html      地图与展厅的页面骨架、样式和控件
  00-boot.js         内联依赖检查、就绪状态与失败恢复
  geodata.gen.js     由 tools/geodata/extract.py 生成的河道、湖、山和沙盘外轮廓数据（勿手改；拼在 01-core.js 之前）
  countryside.gen.js 由 tools/geodata/countryside.py 生成的市域沙盘高程、水体、林地和耕地栅格
  urban.gen.js       由 tools/geodata/urban.py 生成的三镇道路折线和地表栅格
  01-core.js         经纬度投影、水墨 Shader、几何累加器、通用构件
  architecture.gen.js  Blender 导出的建筑几何，包含材质分块表和 deflate 数据
  architecture-sites.js       96 个新增地点的实地坐标、沙盘位置、展厅分区和文字
  architecture-atlas.gen.js   新增地点的独立压缩网格、边界、相机和图录
  architecture-studies.gen.js 米制鹦鹉洲长江大桥和蛇山六件单体的独立网格与取景
  architecture-codec.js  将内嵌建筑数据一次性还原为类型化数组
  architecture-geometry.js  地图与展厅共用的材质分块几何、烘焙遮蔽、法线与实例变换
  architecture-ink.js  三维地图专用的建筑设色、瓦垄、窗扇和石材笔触
  gallery.js         独立建筑展厅入口、取景、光影、交互与展品切换
  architecture-plates.gen.js  由同次渲染生成，包含建筑图录和细部镜头的 JPEG
  vegetation.gen.js  Blender 烘焙的树木三级网格、着色和笔触属性、纸花小枝锚点
  streets.gen.js     由 tools/blender/streets.py 生成的三处核心区 OpenStreetMap 街块数据：路线、屋基、院墙、门头、路灯、广场与行道树点（routes/lots/walls/gates/lamps/plazas/verges；勿手改）
  02-landmarks.js    加载景点网格与材质，构建江上舟船
  03-terrain.js      两江河道、湖、山体（读 geodata.gen.js）、长江复式江滩与防洪大堤横断面、龟蛇临江山肩、水纹图与江面深泓浅滩 Shader
  03-urban.js        三镇路网解码、沿街用地索引、道路墨线与中远景林带
  04-bridge-roads.js 两桥桥面色阶连续过渡、鹦鹉洲两岸引道与街坊，以及两桥桥岸土木交界与三环宋画水晕（台基踏道、八字翼墙、羽化穿券横路、京广线洞门、湿墨驳岸与抛石护坦）
  04-atlas.js        新地点的近远景切换、地基、桥岸引道与相机
  04-*-grounds.js    古德寺、汉口街角、25 所高校、楚城、东湖、国博、车站和既有名胜的步道与场地
  04-districts.js    三镇街廊、连接两桥的岸上道路、街旁房舍与景点连接线
  04-streets.js      核心区经纬框、步行保护圈、网格街坊遮罩与紧排几何；读取 streets.gen.js 的真实街块
  04-landmark-grounds.js  听涛两桥、北馆前庭与蛇山登楼石阶
  04-scene.js        景点落位、山顶台地、街区与道路、舟船、飞鸟、烟波
  04-tower-park.js   黄鹤楼公园西区院落、东侧山脊、台地与石阶游线
  04-planting.js     山林、滨水与街旁植栽的变体选择、避让、风动和实例布局
  05-layout.js       紧凑面板、可用画幅与包围盒取景
  05-overlays.js     地图与展厅共用的景点名称、地名与牌签投影、碰撞避让、尺寸和排版缓存
  05-far-hills.js    绘制三层水墨远山，随地平线与方位角定位，提供山脊高度供朱砂日避让，并随四时切换山色与雪顶
  05-seasons.js      五卷四时参数表、共享 Uniform 平滑过渡状态机与 URL 片段解析/格式化纯函数
  05-runtime.js      镜头状态、点选、四时与名胜步道交互、景物细节切换和渲染循环
  06-audio.js        背景音乐：Web Audio 合成的古琴、水声与江风
assets/              网站图标、街巷水墨材质、窗景、樟叶和江天薄雾
  fonts/             随源码分发的离线 WOFF2 字体子集
tools/fonts/         从页面和源码提取字符，生成字体子集并保存许可证。glyphs.py 生成地标和桥名题字 tools/blender/glyphs.gen.py
tools/blender/       地标、街屋与树木建模，全城工程组装和渲染
  neighborhood.py    七类街屋的 17 个屋型
  trees.py           五类树木的 15 个树型和三级细节
  build.py           烘焙网页模型数据与地标图录
  atlas.py           模型目录和按地点更新的图录索引
  tower_park.py      园区构件注册，park_*.py 分别构建园内单体
  park_yuefei_sculpture.npz  从 Tripo 原模整修的铜像顶点与面，供 Blender 离线重建
  crossings.py, river_bridges.py, han_bridges.py   长江和汉江跨江结构
  original_studies.py, study_export.py   独立米制模型、对照图层和 GLB 导出回读
  handoff.py, study-gallery.js  完整离线展厅、高校专包、分层模型、原尺寸视图和城市工程打包
  architecture_codec.py  仅用 Python 标准库编码建筑几何
  streetgeo.py       街道网络与街块切分的纯几何：中线、街块、屋基与院墙
  streets.py         读 output/osm/ 的采集与街道数据，在 Blender 中烘焙核心区街块并写 src/streets.gen.js
  capture-core.cjs   从网页采集核心区的陆地格网、手绘街道、楼群与保护圈，写 output/osm/core-context.json
tests/               单文件构建、浏览器交互回归与取景截图
  affected.cjs       L2 分级：按改动文件挑选浏览器用例（affected.test.cjs 校验规则与用例清单）
  architecture-codec.test.cjs  Python 编码与网页解码的往返对照
  terrain-membership.test.cjs  陆地与湖泊判定、东湖航线、坡度、建筑地基、三镇路网与市域沙盘校验
  python/            建筑编码、桥梁比例、题字轮廓、交付包和街区数据的单元测试（npm run test:python）
  browser/gallery.spec.cjs  进入和返回地图、124 件展品轮换、缩放复位与空闲旋转回归
  browser/street-blocks.spec.cjs  核心区真实街块的浏览器回归
  browser/art-direction.spec.cjs  主镜头的画面经营回归：纸色占比、画心细节集中度、彩度上限与浅绛色谱（度量在 art-metrics.cjs）
  browser/seasons-walks.spec.cjs  五卷四时设色、零重编译、URL 往返与五处外围名胜步道的桌面/窄屏回归
docs/                设计资料、视觉对照、验收记录与字体许可证
output/              本地模型工程、渲染、地形工作数据与测试证据
tools/geodata/       地理数据离线生成与校验
  download.py        下载原始地形瓦片，由 prepare.py 拼接裁剪
  extract.py         提取河网、湖面、山体与市界，由 check_geodata.py 校验
  countryside.py     按沙盘外框比例生成市域山水、林地与农田
  osm.py             下载核心区街道与建筑轮廓，提供 Overpass 请求工具
  urban.py           按三镇比例生成道路、地表明暗、绿地、街坊与水岸数据
build.sh             拼接脚本（<script> 与 IIFE 的包裹在此，不在源码里）
dist/index.html      构建产物（不入库）
```

## Blender 建模与渲染

日常构建使用已提交的网页数据。修改模型后可只重建相关地点。下面的命令在项目根目录执行，使用 macOS 上的 Blender 5.2 独立进程启动器，保留当前打开的场景。

```bash
BLENDER="$HOME/.local/bin/blender"
"$BLENDER" -b --factory-startup --python-exit-code 1 -P tools/blender/build.py -- --only gude,changfeng
"$BLENDER" -b --factory-startup --python-exit-code 1 -P tools/blender/study_export.py -- gude changfeng
npm run build
```

`build.py` 不传 `--only` 时会重建完整的网页资产和渲染。新增地点清单见 `tools/blender/atlas.py` 的 `KEYS`。这 96 处各有全貌、至少两张细部图和独立的网页压缩数据。六件山脊展品也分别解码。旧景点的米制合成另用 `original_studies.py`，单独重建可在脚本后追加 `-- tower qc`。原始参考 `<键>-multiview.glb` 如存在，会以隐藏集合装入分层工程，缺少时仍能用脚本生成精修几何。

在所有地点已烘焙的本地目录中，按下列步骤生成完整交付包。首次准备全套资料时需先运行不带筛选的 `build.py`。交换文件导出后会在空场景逐件回读，核对构件数、三角面数和包围盒。打包时还会验证 GLB 自包含和 ZIP 校验值。

```bash
sites=$(python3 -c 'from tools.blender.handoff import catalogue, ORIGINAL; print(*(k for k in catalogue() if k not in ORIGINAL))') || exit 1
printf '%s\n' "$sites" | xargs -n 8 "$BLENDER" -b --factory-startup --python-exit-code 1 -P tools/blender/study_export.py -- || exit 1
"$BLENDER" -b --factory-startup --python-exit-code 1 -P tools/blender/original_studies.py
npm run build
python3 tools/blender/handoff.py --plates
```

只取高校模型时，运行 `python3 tools/blender/handoff.py --campus-only`。这一步只读取专题内的精修 GLB 和说明材料，不依赖其余单体、网页构建或分层工程。生成的 `wuhan-campus.zip` 内有 30 件模型，目录按专题顺序列出，各文件保留全册编号。若同目录已有 `wuhan-campus.png`，校验后连同选集图打包。需要从目录跳到地图或展厅时，在选项后加上可公开访问的地图首页地址，不带查询或锚点。

网页几何按材质分块，重复梁段、栏杆和窗格采用实例。桥梁在地图中接入两岸，展厅保留真实主跨。可编辑工程、原始照片、Tripo 对照模型和打包产物保留在 `output/architecture/`，版本库保留生成脚本、网页数据、字体、文档和复建铜像所需的数值网格。详见[建筑图录](docs/landmark-atlas.md)。

黄鹤楼每层四面的凸廊各有抬高的独立檐口和正脊，正脊两端立鱼尾脊饰；六十个翘角都换成琉璃鱼尾翅角并钉两枚金帽钉，檐口下挂滴水。第五层屋顶之上另有方形鼓座、小四角攒尖顶和多节葫芦宝顶，轮廓对照[维基共享资源实拍](https://commons.wikimedia.org/wiki/Category:Yellow_Crane_Tower_(1985))。四面凸廊、五层金瓦和六十翘角参考[武昌区主楼介绍](https://www.wuchang.gov.cn/sghjjrfwz/bjww/202307/t20230704_2226374.html)。武汉长江大桥按实拍改为灰色钢桁梁与灰色花岗岩：桁梁每个节间立竖杆，斜杆跨两个节间，在竖杆中点交叉成菱形格；八个圆端形桥墩加高，使桁梁离水面约一个桁高，引桥坡度随之加陡，落地点不变；主桥栏杆为葫芦立柱，两岸桥头立五头灯。武昌桥头堡朝岸一面嵌竖排石刻「長江大橋」，落款一九五七年十月，字形用霞鹜文楷 TC 重绘，并非原刻。桥头堡的通高拱窗、低重檐与红珠顶饰参考[武汉市修缮实景](https://www.wuhan.gov.cn/sy/whyw/202212/t20221212_2114209.shtml)。建筑沿用地图的夸张比例。

里分、洋行和公寓各有三种屋型，仓房、高层、退台塔楼和错高板楼各有两种。里分在封火墙连排、双山墙与高低侧屋之间变化。洋行保留有进深的拱券柱廊，用双角亭、阶梯女儿墙或单侧山墙区分。仓房有双坡双棚和宽山墙带侧棚两种。公寓用错位阳台、退台和坡顶楼梯间变化轮廓，高楼则用楼梯芯位置、退台节奏和错高屋肩分出差异。地块按坐标哈希选择变体，并尽量错开相邻的同类屋舍。与手工瓦面、门廊贴合的街巷屋舍沿用原屋型。

鹦鹉洲长江大桥的三座橘红门式塔向上收分，横梁两端加腋，主缆穿过独立鞍座罩，双吊杆接入带斜面风嘴的边梁。洪山宝塔七级八角塔身逐级收分，每级三道深色叠涩腰檐托起石平座。宝通禅寺的山门、大雄宝殿与祖师殿沿坡分台，石阶相连。

归元禅寺罗汉堂的四翼以坡屋顶相接，纵横正脊相贯，垂脊沿外角下落。四座露天天井的内檐下有木廊柱，外墙的门窗凹入墙面，墙基与墙帽分色。大雄宝殿前有月台和香炉，翠微古池后是两层藏经阁。

### 编辑全城场景

先执行 `npm run build`，在 ego lite 打开 `dist/index.html?debug`，等待 `window.__ready` 和 `window.__dbg` 就绪。用当前任务页调用 `tools/blender/capture-city.cjs` 已导出的采集函数，获取三镇地形、桥岸、树木、街屋、地标和六个步行镜头。下面的 `page` 是 ego lite 当前页，`root` 为项目的绝对路径。

```js
const { pathToFileURL } = await import('node:url');
const { default: city } = await import(pathToFileURL(root + '/tools/blender/capture-city.cjs'));
const snapshot = await page.evaluate(city.capture);
snapshot.walkViews = await page.evaluate(city.walkViews);
city.writeCapture(snapshot);
```

```bash
"$HOME/.local/bin/blender" -b --factory-startup --python-exit-code 1 -P tools/blender/city.py
python3 tools/blender/handoff.py --city-only
```

脚本生成 `output/architecture/city.blend`、两江近景 `city.png`、全城鸟瞰 `city-wide.png` 和蛇山街景 `city-hillside.png`。从工程的「武汉街坊」集合选择一栋屋舍即可独立移动或旋转，同一变体的屋舍共享网格。111 处地标按景点分集合，山林、船只和灯光也可分别编辑。网页版使用实时水墨渲染。全城工程的「镜头与光」集合中有二十二台相机。沿江鸟瞰图 `bridge-river.png` 从鹦鹉洲长江大桥上游望向武汉长江大桥，同一画面可见两座桥、两岸路网与黄鹤楼。「长江货船 · 船艉与舱盖」近景输出为 `river-freighter.png`，可核对船身吃水、舱盖和尾迹的位置。四台桥头相机分别面向两座大桥的武昌、汉阳落地点，同时输出 `bridge-wuhan-{wuchang,hanyang}.png` 和 `bridge-yingwuzhou-{wuchang,hanyang}.png`，画面从钢桁梁或橘红桥塔延伸到岸上路口，可沿着引桥检查坡道、步道和横街的衔接。双桥之间另设四台岸边透视相机，两岸各有一台望向武汉长江大桥、一台望向鹦鹉洲长江大桥，输出为 `waterfront-{hanyang,wuchang}-{wuhan,yingwuzhou}.png`。镜头在原站位垂直移轴，取景覆盖电视塔天线或三座红色桥塔。

另两台低机位分别从江边望向汉阳旧码头和武昌观景石凳，细部图为 `waterfront-hanyang-mooring.png` 和 `waterfront-wuchang-bench.png`。从江边看进街巷的两幅为 `waterfront-hanyang-tea-lane.png` 和 `waterfront-wuchang-courtyard-lane.png`，从巷口回望桥与江面的两幅为 `waterfront-{hanyang,wuchang}-lane-to-bridge.png`。

同一次运行还会输出黄鹤楼公园独立工程 `output/architecture/tower-park.blend` 和三个视角的渲染图。`tower-park.png` 俯瞰全园，`tower-west.png` 从胜像宝塔望向主楼，`tower-ridge.png` 从钟台沿山脊望向岳飞广场。院落、建筑、铜像、踏步和山肩均可在工程中检查。这些模型与网页共用 `tools/blender/tower_park.py` 的构件以及网页采集的场地坐标。

`--city-only` 单独打包全城和公园，保留现有的单体展厅与模型包。`output/architecture/wuhan-city.zip` 汇总两份工程、28 张渲染图和文件校验值。场景采用地图的地形和配景比例。检查单栋建筑的米制尺寸时，使用独立工程或 GLB。

### 重新生成核心街区

汉口、武昌、汉阳三处核心区的街道和街块来自 [OpenStreetMap](https://www.openstreetmap.org/copyright)，由下面四步烘焙进 `src/streets.gen.js`。日常构建不需要执行。

汉口地标挤占原屋位时，优先保留周围未受影响的街屋，再从临街候选中按路缘、朝向和占地选取替补。若已有 `output/osm/` 数据，只需更新候选时可运行 `python3 tools/blender/streets.py --reserves-only`。永清街、长丰桥、四新国博、光谷广场和沌口体育中心周边按道路走向组织街屋。外围五片区新增 145 栋概括性配景，未逐户测绘。

```bash
python3 tools/geodata/osm.py                       # 1. 下载街道与建筑轮廓
npm run build && node tools/blender/capture-core.cjs   # 2. 采集网页中的陆地、手绘街道与保护圈
```

Homebrew 的 Python 若提示 TLS 证书校验失败，先设置 `SSL_CERT_FILE=/etc/ssl/cert.pem`。

3. 在 Blender 里通过 MCP 的 `execute_blender_code` 运行 `tools/blender/streets.py`（路径换成项目的绝对路径）：

```python
import runpy
runpy.run_path("/path/to/shuimo-jiangcheng/tools/blender/streets.py", run_name="__main__")
```

不开 Blender 时也可以直接运行 `python3 tools/blender/streets.py`：同样写出 `src/streets.gen.js`，只是不渲染审阅图。

4. 再运行 `npm run build`，让新街块进入单文件地图。

纯几何部分有单元测试：`npm run test:python`。

## 坐标系统

以黄鹤楼为原点的等距圆柱投影，`+x` 正东、`−z` 正北，1 单位 = 13 米。

| 地标 | 经度 | 纬度 | 坐标来源 |
|---|---|---|---|
| 黄鹤楼 | 114.29694 | 30.54694 | 维基百科，与 OSM 相符 |
| 武汉长江大桥（正桥中点） | 114.28282 | 30.55208 | OSM 桥梁节点沿桥轴移到江心（约 85 米）；原手工值偏东南约 600 米 |
| 龟山电视塔 | 114.27508 | 30.55802 | OSM；与 DEM 实测龟山峰顶相距约 45 米 |
| 晴川阁 · 禹稷行宫 | 114.27980 | 30.55867 | OSM |
| 江汉关 | 114.29208 | 30.57874 | OSM |
| 汉口水塔 | 114.28471 | 30.58153 | OSM |
| 红楼 · 辛亥革命博物院北区 | 114.30084 | 30.54445 | Nominatim |
| 归元禅寺 | 114.25369 | 30.54784 | Nominatim |
| 古琴台 | 114.25833 | 30.55667 | 景区示意中心，龟山以西、月湖东南岸。[公开坐标](https://zh.wikipedia.org/wiki/古琴臺) · [汉阳区景区资料](https://www.hanyang.gov.cn/mlhy/fjms/202509/t20250923_2651436.shtml) |
| 鹦鹉洲长江大桥（桥心） | 114.27612 | 30.53310 | 沿 OSM 桥向，取水体掩膜上两岸之间的中点 |
| 宝通禅寺 · 洪山宝塔 | 114.33497 | 30.53454 | Nominatim |
| 武大老斋舍 | 114.36250 | 30.53950 | 维基百科 |
| 湖北省博物馆 | 114.35973 | 30.56374 | OSM |
| 东湖听涛 · 行吟阁 | 114.37112 | 30.56733 | OSM 建筑轮廓中心 |
| 东湖磨山 · 楚天台 | 114.40500 | 30.55450 | 原纬度 30.5445 为笔误；与 DEM 实测磨山峰顶相距约 45 米 |

**立体沙盘**　点「沙盘」或按 B 后切到「全城」即可看到武汉市域外形，也可直接打开 `#view=home&base=pedestal`。外框采用 [DataV.GeoAtlas 武汉市边界](https://geo.datav.aliyun.com/areas_v3/bound/420100.json) 的主外环，按弧长圆滑后等比缩放以容纳中心城区。两块分离小面省略。框内沿用原有地标、水系和地形坐标，外框和河床深度仅作艺术示意。

沙盘外围按市界比例取样，每公里 26.5 个场景单位。Copernicus GLO-30 的地表高程驱动山岭起伏，水体掩膜提供湖群和河港。林木疏密与田块范围取自 [ESA WorldCover 2021](https://esa-worldcover.org/en/data-access) 的树木和耕地分类。四个波段重采样至约 226 米一格，压缩后随页面离线分发。山高作了夸张，林丛和田埂为示意。三镇保留放大的 13 米一单位的精细模型，交界处剔除重复的江湖并淡出外围细节，支流不保证贯通。该图用于赏景，不适合量距或判读水文。

长江与汉水的中泓线、半宽和湖岸线取自 Copernicus GLO-30 水体掩膜。沿连续水域找中泓线，按中泓到岸边的距离估计半宽。东湖按 85 米高斯半径平滑后提取 0.5 等值线，保留磨山周围的狭湾和半岛。行吟阁附近沿用 300 米平滑的听涛段，让两座步桥继续连接绿道。其他湖泊采用 32、45 或 60 米平滑，并为陆上通道留出间隙。湖湾、沙洲和码头都经过取舍。

## 渲染要点

**墨色与远近。** 网页用四阶光照把不同材质归入同一幅画。金瓦留亮，背光檐底、木廊和钢桁借模型烘焙的天空可见度积墨；街坊退远时，窗列与瓦面随距离收淡。近山短皴顺坡聚散，树冠分冷暖。街屋与树脚按实际落点在地表铺一层淡墨，湖心留下连续的空水。大桥的桌面横幅从黄鹤楼一侧看向两岸，钢桁与远处的鹦鹉洲悬索桥分出两层。手机竖幅从西岸向东看完整东湖，优先题写楚天台与行吟阁。

**江水与湖水。** 以 720×688 为基础分辨率的水纹图记录距中泓的距离、沿程、岸带和水域类型。长江用淡赭灰，汉江用冷灰青，中流的成组墨纹随河道下行，近看可见更细的断笔，两种水色在交汇处逐渐混合。东湖用较慢的横纹表现湖风，岸线留浅。色调参考武汉两江交汇的水色差异。[武汉市发改委的两江交汇影像](https://fgw.wuhan.gov.cn/xwzx/fgyw/202001/t20200116_864116.html)

**江船与湖船。** 舱盖货船和载箱货船沿两座跨江桥的桥孔往返。两艘客渡分别在汉江和交汇区航行，东湖保留有篷、敞篷各一条游船。每艘船按自身吃水落位，尾流在船艉展开并随船速、船型取不同长度。航线和船速均按游览画面编排。Blender 工程保留同一时刻的船位和尾迹。选择船名可整船移动，展开后可单独编辑船壳、舱盖、舷窗和载荷。客渡的双层布局参考武汉普客轮渡。[武汉市交通运输局关于客渡尾部甲板的答复](https://jtj.wuhan.gov.cn/hdjl/lxxd/202602/t20260214_2730558.shtml)

**山势。** 每座山取 Copernicus GLO-30 相对周围平原的起伏，滤去楼顶和林冠造成的孤立尖峰，再用 Catmull-Rom 插值加密。三镇平原微地形采用 0.82 倍竖向比例，多数山体采用 1.36 倍。蛇山为桥头和西园台地保留 2.7 倍净高比例。所有山网在地基回填、道路切坡和岸边退让之后再从低处限制相邻顶点的高度差。沙盘外围以更粗的网格单独整坡，水面始终保持平坦。远山按方位环形平滑，保留山脊方向和山间的留白。

**从建筑走到街上。** 听涛两桥的桥台接入同一段湖岸游径，省博北区沿主阶布置前庭和两翼步道，黄鹤楼两侧的登楼石阶顺山肩下降。行吟阁、晴川阁和江汉关在地理锚点附近按地图岸线调整了模型落位。北馆门前铺装、寺前街面和三镇街道均按游览视角概括。网页和全城 Blender 工程共享场地网格、街屋和树木的实际位置。[湖北省博物馆北馆介绍](https://hbww.org.cn/xwdt/p/10501.html)

**江岸与山脚**沿既有水线向陆侧收出驳岸、近水步道和草坡。晴川阁石台下的禹功矶沿驳岸露出近水平的叠石层理，岩缘倒圆，岸脚有三处石舌伸入江水。台地边缘渐降到实测山坡，长江大桥两侧留出引道。树根落点与镜头离地高度都取自画面中实际绘制的地形三角面。

**植被**包含松、阔叶、柳、樱和水杉五类树。东湖听涛沿堤种植水杉，针叶春绿秋赭。武大老斋舍前的樱树在石阶两侧错落布置，留出中券门的视线。树型按落点选择，同种近邻优先错开。山林成簇，滨水和街旁的树列留出开口。阵风依次掠过树冠，柳梢的回摆比松枝明显。近岸阔叶树的纸花小枝跟随各树型的枝梢锚点。东湖听涛的草叶和岸脚疏芦沿同一风向从根部向梢端逐渐弯起。树根取实际地表高度，树冠避让景点、建筑、车道和桥轴。全城 Blender 工程与网页共用树型、叶色和位置，每株树都可独立选择。

**街区**从沿江商埠的低层屋脊，经公寓和裙房过渡到三个内陆楼群。武昌的两条街廊沿中北路至东湖路、武珞路至珞喻路的大致方向展开，沿路布置时聚时散的街屋与小树，分别接向省博和珞珈山。道路走向和楼群高度按地图尺度概括。[武汉市政府关于东湖路走向的答复](https://www.wuhan.gov.cn/hdjl/lxgs/202004/t20200416_1019850.shtml)

三镇的底图采用 OpenStreetMap 主次干道、支路与公园边界。道路折线经简化后与地形共用黄鹤楼原点。路网同时控制道路墨迹、沿街房屋朝向和林带退距。WorldCover 分类、GLO-30 坡向和水体掩膜重采样到 52 米一格，决定地表明暗、林带和屋群疏密。保留三处核心街区的精细建筑。新增的沿街房屋、路宽与树丛均为写意布置，不能用于核对单栋建筑或导航。

网页按镜头视野筛选树木和街屋实例。近、中景的阔叶和樱用带湿边和飞白的点叶，松和水杉以三笔攒针。柳冠由交错下垂的笔触撑起，少量扁墨底托住垂丝。各树种的近、中景墨底用错开的缺口和世界坐标噪声打散边缘。贴近树冠时，可见叶面的深度描线减弱，外缘留淡墨，枝干仍用原有描线。步道附近的树影沿用叶片遮罩。远景按树种共用简化的树冠与主干，维持林带的墨色和密度。Blender 全城导出保存可编辑的叶片方片，笔触在网页渲染时绘制。

**背景音乐** —— 不带音频文件，全由 Web Audio 现场合成：D 调五声，疏落的拨弦
（三角波加泛音，音头带一点吟猱式的下滑，低通滤波由亮扫暗），随机漫步成句，句间留白，
底下是极轻的水声与江风，整体过一层噪声生成的混响。浏览器禁止自动播放，
所以默认静音，点右上角朱印「乐」才开。

## 两个踩过的坑

1. **`patch` 是 GLSL ES 3.0 的保留字。** 拿它当变量名会导致江面 shader 在所有
   WebGL2 浏览器上静默编译失败，画面只是「水没画出来」，不报错到眼前。

2. **GSAP 的时间轴走 rAF。** 弱显卡上渲染帧率掉到个位数时，`lagSmoothing`
   会把动画拖得极慢，UI 可能长时间卡在不可见状态。因此入场的题名与导览
   改用 CSS 动画驱动（走合成器时钟，不受渲染帧率影响），GSAP 只留给镜头。

## 数据与许可

林地与耕地改编自 Zanaga et al. (2022), [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.

地形与水系：Copernicus DEM GLO-30。衍生品按许可须附以下措辞（页面右下角署名可展开查看）：

> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space
> GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
>
> The organisations in charge of the Copernicus programme by law or by delegation do not incur
> any liability for any use of the Copernicus WorldDEM-30.

地名与景点坐标来自 OpenStreetMap 与 Nominatim。三镇道路、公园、林地边界及核心街块数据来自 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供，页面的资料说明中也有署名。

重新生成数据（原始瓦片约 430 MB，拼接后整个目录约 560 MB，放在不入库的 `output/dem-wuhan/`）：

```bash
python3 -m venv .venv-geo && .venv-geo/bin/pip install -r tools/geodata/requirements.txt
.venv-geo/bin/python tools/geodata/download.py      # → output/dem-wuhan/ 九个格位，DEM 与水体掩膜各一份，共 18 个 GeoTIFF
.venv-geo/bin/python tools/geodata/prepare.py       # → 拼接裁剪成两张 GeoTIFF
mkdir -p output/wuhan-outline
curl -fL https://geo.datav.aliyun.com/areas_v3/bound/420100.json -o output/wuhan-outline/420100.json
.venv-geo/bin/python tools/geodata/extract.py       # → src/geodata.gen.js
.venv-geo/bin/python tools/geodata/check_geodata.py # → 校验
.venv-geo/bin/python tools/geodata/countryside.py --fetch-cover  # → src/countryside.gen.js
.venv-geo/bin/python tools/geodata/urban.py --fetch              # → src/urban.gen.js
```

首次运行 `--fetch-cover` 时，脚本按武汉范围读取 WorldCover 的四幅概览，缓存在 `output/wuhan-countryside/`。`urban.py --fetch` 会补齐需要的 WorldCover 分幅和两份 Overpass 查询结果 `output/urban-osm/{roads,lanes}.json`。原始缓存不入库。保留同一份缓存即可省略下载参数离线重建，再次从网络采集会反映新版本的道路数据。修改市界或主城区水系后依次重建 `geodata.gen.js` 和 `countryside.gen.js`。更换路网、土地覆盖或原始地形时还要重建 `urban.gen.js`。三个生成文件均随源码分发，重建后运行 `npm run test:quick`。

## 资料来源

坐标与建筑数据取自维基百科、武汉市人民政府门户网站、武汉市民政局、
东湖生态旅游风景区管理委员会、武汉大学新闻网、OpenStreetMap 与 Nominatim 等公开资料。
