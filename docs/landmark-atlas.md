# 水墨武汉建筑图录

地图标出 87 处地点，含 13 座桥。展厅还可单独查看 13 件配景，共 100 件模型、311 张精修图。展厅按汉口、武昌、汉阳、东湖和桥梁分组。点击「全部建筑」筛选，拖动模型查看背面，打开「精修图」对照全貌和细部。独立展厅 `wuhan-models.html` 直接读取内嵌的 GLB，右上角可下载当前模型。展厅左下角的序号对应压缩包内的文件编号。地图版 `dist/index.html` 使用轻量网格，地点和镜头名与展厅相同。

## 如何看比例

新增 72 处选用 177 张不同的实拍，黄鹤楼公园东区另用 7 张。共以 184 张实拍完成 75 组 Tripo Studio 多视图生成。先以公开图纸、剖面或跨度校准，核对正面、侧面和屋面轮廓，再在 Blender 中修整墙体和构件。对透空塔冠、廊下空间、桥索及花窗，逐根或逐段重建遮挡关系。材质以实拍的固有色为起点，略加明暗分层。地图里的细索、窗棂和金属构件加粗或简化，便于远眺。

- 每处在 `output/architecture/` 使用景点键命名。精修网格为 `<键>-refined.glb`，分层工程为 `<键>-study.blend`，图录为 `<键>.png` 及带镜头后缀的 PNG。工程中的 Tripo 对照集合默认隐藏，单独显示后可以检查原始体量。
- 建筑以米定标，主视图按各自尺寸取景。不可从两张等大的画面直接推算楼高。无公开标注的背立面、附属墙体、局部高程、植栽和陈设含估计，适合外观展示。桥梁水位为展示基准，两岸互通和部分远端引道省略。
- 地图保留经纬度锚点。为处理简化岸线、夸张地势和近邻遮挡，地图另设等比倍率、方位和少量平面偏移。听涛长天楼所在小半岛采用 [OpenStreetMap 岸线](https://www.openstreetmap.org/way/122750318) 补足。国博和会议中心按 290 米轴距共用标高。五重塔向东让出登台石阶，中华路趸船向江心退让，岸上走道接到堤顶。武大老理学院与行政楼之间的[九一二操场](https://www.openstreetmap.org/way/1382740445)依据[俯视影像](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)保留南北向椭圆跑道和中间的草坪。场地按沙盘两楼的间距缩放，跑道刻线与树列为简化表现。
- 题字参考实物与[霞鹜文楷](wenkai-license.txt)字形。位置及轮廓资料部分来自 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 ODbL 授权。表中链接给出校形依据和图像出处，参考照片用于多视角建模和本地校形，交付包中不含原始照片。

## 新增的 72 处

### 汉口 · 22 处

| 景点 | 景点键 | 复原重点与估算范围 | 依据 |
| --- | --- | --- | --- |
| 古德寺 · 圆通宝殿 | `gude` | 以 35 米见方的台基和 25 米总高校正外廊与内殿。九座塔、莲座、圆窗和转角小尖顶分别建模。风向标和廊下构件据照片估高。 | [武汉市政府](https://www.wuhan.gov.cn/zjwh/whly/202506/t20250628_2602209.shtml) · [武汉市档案馆](https://www.whda.org.cn/dawh/whjy/202512/t20251223_2699330.shtml) · [实拍](https://commons.wikimedia.org/wiki/File:%E5%8F%A4%E5%BE%B7%E5%AF%BA%E5%9C%86%E9%80%9A%E6%AE%BF2023.4_%281%29.jpg) · [地物轮廓](https://www.openstreetmap.org/way/1031544927) |
| 巴公房子 | `bagong` | 以地上四层、16.8 米的主体高度和大小巴公两栋建筑为准。转角穹顶、斜弄及两个天井按实拍和平面估算，穹顶与屋面突出物另计。 | [《建筑实践》修缮资料](https://www.archipractice.cn/news?id=1414)、[2024 年街角照片](https://commons.wikimedia.org/wiki/File:20240622_Banov_Mansion_02.jpg) |
| 大智门火车站旧址 | `dazhimen` | 保留四座绿顶角塔、中央站钟和两侧低翼。按正背面与俯视图估算约 54 米的站房面宽、屋脊和端墙开窗。 | [武汉文史资料](https://www.whzx.gov.cn/zxzl/wsl/whwszl/202301/P020240129741540350213.pdf#page=54) · [Saigyouji-Noriko 俯瞰](https://commons.wikimedia.org/wiki/File:20240512-汉口大智门站-全览俯瞰.png) |
| 汉口汇丰银行大楼旧址 | `hsbc` | 依据约 20 米主体、五段立面、十根爱奥尼式圆柱和三处十五级石阶。侧翼进深依街区轮廓，双厅天窗与檐饰按照片简化。 | [武汉市档案馆](https://www.whda.org.cn/dawh/whjy/202512/t20251223_2699300.shtml)、[沿江正面](https://commons.wikimedia.org/wiki/File:HSBC_building_in_Hankou_2.jpg) |
| 汉口横滨正金银行大楼旧址 | `yokohama` | 采用 1921 年重建行舍的形制，保留沿江及南京路两面柱廊、切角门厅和独立石阶。天窗跨度、背街窗格和石狮据实拍估算。 | [中信设计修缮项目](https://design.citic/portal/article/index/id/766.html)、[南京路转角](https://commons.wikimedia.org/wiki/File:Yokohama_Specie_Bank_in_Hankou_3.jpg) |
| 平和打包厂 | `pinghe` | 依据改造后的青岛路沿街长厂房、弧角、独立后排车间和露天天井。折面连廊、采光顶及内院屋面高度按照片估算。 | [中信设计](https://design.citic/portal/article/index/id/2820.html)、[UAO 瑞拓街区平面与航照](https://www.archiposition.com/items/20210729095753) |
| 江汉饭店 | `jianghanhotel` | 依据 2012 年实拍还原 2019 年火灾前的外观，保留老德明饭店券廊、覆斗顶与后建圆角翼楼。背院进深按建筑轮廓，屋脊和装饰按旧照推断。 | [2012 年正面实拍](https://commons.wikimedia.org/wiki/File:Jiang_Han_Hotel_6.jpg)、[2019 年火灾记录](https://www.jiemian.com/article/3308750.html) |
| 武汉美术馆汉口馆 | `hankouart` | 依据金城银行旧址的三角形街区、七开间八柱和坡形山花。北馆、中央天窗及展旗按不同时期照片复原，展旗参考 2024 年。 | [湖北省文化和旅游厅](https://wlt.hubei.gov.cn/bmdt/xydt/202010/t20201030_2987398.shtml)、[2024 年保华街立面](https://commons.wikimedia.org/wiki/File:20240622_Former_Site_of_Kincheng_Banking_Corporation,_Hankow_Branch_02.jpg) |
| 圣亚历山大东正教堂 | `alexander` | 依修缮后的入口双拱窗、八边形主堂和两处十字架复原。含门阶约 14.2×23.5 米，鼓座和金顶比例据照片校正，十字架顶约 20 米为推算。 | [中新网修缮记录](https://www.chinanews.com/sh/2015/08-06/7452533.shtml)、[西北门实拍](https://commons.wikimedia.org/wiki/File:Церковь_в_честь_святого_князя_Александра_Невского.jpg)、[建筑轮廓](https://www.openstreetmap.org/way/1031631415) |
| 上海路天主堂（圣若瑟堂） | `shanghaichurch` | 采用 26×40 米主体、14 米中堂和 22 米十字架顶。保留后方单座钟楼，山花题字与双龛按照片布置，后堂开窗、壁龛雕像和塔帽细节简化。 | [武汉出版社](https://www.whcbs.com/Upload/BookReadFile/202002/75e6b24bcfed406eba0fc6c90d41a0d2.pdf#page=86)、[钟塔沿革](https://m.fx361.com/news/2011/1231/29340654.html)、[2024 年实拍](https://commons.wikimedia.org/wiki/File:20240526-汉口上海路天主堂-正面.png) |
| 汉口站南站房 | `hankoustation` | 采用 47.6 米双钟塔、31 米中央拱顶，保留「汉口」两字和两翼列柱。依据地物轮廓估算南站房约 188×110 米，后厅窗列及屋面分缝简化，范围止于站台前。 | [湖北日报](https://news.hubeidaily.net/pc/c_2609379.html)、[2016 年南广场](https://commons.wikimedia.org/wiki/File:Hankou_Railway_Station_2016.jpg)、[2026 年钟盘近景](https://commons.wikimedia.org/wiki/File:Hankou_Railway_Station_%28southern_gate%29_20260113-130624.jpg) |
| 武汉博物馆 | `whmuseum` | 采用建筑高 36.33 米和中厅 26.5 米网架跨度，避雷针另计。按入口平台、两翼及前阶轮廓校正两段大阶与金字塔顶。台阶级数、后院开窗、屋面设备按照片推定，馆名用繁体，省去小字落款。 | [施工资料](https://www.fanpusoft.com/project/jh/52787.html)、[武汉市政府航拍](https://www.wuhan.gov.cn/ztzl/25zt/zjwhxq/202505/t20250521_2584427.shtml)、[2024 年前庭](https://commons.wikimedia.org/wiki/File:武汉博物馆_20240731.jpg) |
| 武汉科学技术馆新馆 | `whscience` | 沿用原武汉港客运站约 324 米长的轮廓，按两面实景恢复偏心拱厅、甲板、信号塔和风斗。信号塔一端沿圆角延续上下两道白色舷板，其间留一带窄窗。塔高、外廊分层与端部弧度按照片估算。 | [馆方资料](https://www.whstm.org.cn/shownews/detail/138) · [武汉市政府沿江大道实景](https://www.wuhan.gov.cn/whyw/bmdt/202602/t20260209_2727010.shtml) · [武汉市财政局临江面](https://czj.wuhan.gov.cn/BMDT/TPYW/202408/t20240828_2446809.html) |
| 武汉中心大厦 | `wuhancenter` | 按地上 88 层、438 米高度及四处设备避难带分层，保留东北、西南凹槽与北侧裙房。双帆塔冠的高差、错列玻璃出挑和椭圆顶窗分格按图纸与照片估算。 | [《建筑学报》平剖面](https://jzgc.cug.edu.cn/__local/0/F0/D2/5FE1ABFF170CA2984C59FF51A06_4356B5B1_4D90FB.pdf?e=.pdf#page=4) · [中建封顶记录](https://cwcg.cscec.com/xwzx/jcsd/201504/2655985.html) · [中央广场实景](https://commons.wikimedia.org/wiki/File:Wuhan_Center_Tower_201901_%EF%BC%88view_from_the_Central_Square_of_Wuhan_CBD%EF%BC%89.jpg) |
| 武汉防汛纪念碑 | `floodmonument` | 取 37 米为含 4.9 米台基的总高，红星直径按 1.8 米。依据正面图校正碑身收分、纪念章和顶部旗饰。题词笔势、两侧浮雕作概括，背面和台阶落差按照片与地形估算。 | [湖北日报视界网](https://pic.hubeidaily.net/post.jsp?id=53281)、[武汉市水务局正面及题词照片](https://swj.wuhan.gov.cn/tzdt/gzdt/202506/t20250620_2598501.html)、[侧面](https://commons.wikimedia.org/wiki/File:Wuhan-Flood-Memorial-0230.jpg) |
| 武汉民生银行大厦 | `minsheng` | 主楼平面 43 米见方，地上 68 层，楼层总标高 249.3 米，建筑高度 331.3 米。六级钢架塔冠、尖顶分段和裙楼檐口依照片估算，电子屏留作中性面板。 | [《工程力学》风洞研究](https://pubs.cstam.org.cn/data/article/em/preview/pdf/em_2026.pdf#page=1)、[湖侧实拍](https://commons.wikimedia.org/wiki/File:Minsheng_Bank_Building.jpg)、[西北侧实拍](https://commons.wikimedia.org/wiki/File:Wuhan_Minsheng_Bank_Building_in_2024.jpg) |
| 武汉企业天地 1 号 | `corporateavenue` | 以 A1 主塔 376 米及剖面楼层标高为准，从北立面拟合两侧弧线与相反的斜顶，按十层和四十一层平面还原相错的两段塔身。壹方南馆仅取相接转角，V 形柱、悬挑屏幕和入口细部依照片估算。 | [PC&P 项目介绍](https://pcparch.com/work/wuhan-tiandi-riverview-plaza)、[有方收录的立面、平面、剖面及实景](https://www.archiposition.com/items/20240126015521) |
| 汉口邮政大楼 · 上海路支局 | `hankoupost` | 按 1953 年重建后的现状恢复两翼、敞院及约 71° 的转角。两张街角实拍先用 ImageGen 去除电线、路杆等遮挡，再给 Tripo 作辅助输入。以未修原片和调研平面复核三开间门厅、壁柱、檐线。楼高约 16.3 米，后勤面依照片推估。 | [华科现状调研与平面](https://aup.hust.edu.cn/info/1073/4329.htm) · [建筑沿革](https://m.cnhubei.com/content/2021-10/03/content_14146860.html) · [街角实拍](https://www.thepaper.cn/newsDetail_forward_22043086) · [临街面](https://www.ctdsb.net/c1664_202402/2057532.html) |
| 武汉剧院 | `wuhantheatre` | 以约 60.5 × 87.6 米的轮廓、六柱五间门廊和约 22 米高的舞台部分校形。补齐屋顶圆章、旗饰和舞台后墙。屋面总高与后场门窗按照片估算。 | [省文旅厅](https://wlt.hubei.gov.cn/bsfw/bmcxfw/jcjyxx/201911/t20191121_1359998.shtml) · [建筑轮廓](https://www.openstreetmap.org/way/770782887) |
| 知音号 | `zhiyinhao` | 采用长 120 米、宽 22 米、高约 15 米的船体与四层甲板。另建双烟囱、信号桅、船名与起锚机，最高点约 23.6 米。吃水和船尾登船桥按江滩展示水位估计，登船桥仅在地图中使用。 | [设计指标](https://news.cjn.cn/sywh/201604/t2804876.htm) · [建成实景](https://www.cnhubei.com/xw/wuhan/201610/t3726860.shtml) · [泊位](https://www.openstreetmap.org/way/1215198151) |
| 园博园 · 长江文明馆 | `yangtzeculture` | 按首层及屋面图恢复三排阶梯式展厅、玻璃入口、种植屋面、膜棚和采光天窗。馆体东西向约 242 米，膜面起伏、背墙门洞及天窗明框为近似。 | [天窗设计与图纸](https://www.velux.com.cn/content/details108_30920.html) · [场馆实拍](https://you.ctrip.com/sight/wuhan145/4730362.html) · [建筑轮廓](https://www.openstreetmap.org/way/582502277) |
| 中山公园 · 受降堂 | `shoujiang` | 按约 34 × 12 米的主体尺寸，重建灰瓦屋脊、菱形题匾、正门石阶和窗格。屋脊高约 7.9 米，背面和廊下净高依照片估算。 | [纪念网](https://m.krzzjn.com/show-1042-74998.html) · [建筑轮廓](https://www.openstreetmap.org/way/1043453817) |

### 武昌 · 22 处

| 景点 | 景点键 | 复原重点与估算范围 | 依据 |
| --- | --- | --- | --- |
| 武汉大学老图书馆 | `whulib` | 以历史图纸校正南门并柱、八角重檐和书库屋脊，按建筑轮廓推算后翼宽度，窗格与瓦饰按实拍简化。 | [湖北省档案馆馆藏图纸](https://www.hbda.gov.cn/info/3540.jspx)、[南立面和剖面图](https://yjsb.hifa.edu.cn/ls/huanyixi/14zhanxujun.pdf#page=5) |
| 武汉大学行政楼 | `whuadmin` | 据地物轮廓和正面比例复原削角方楼、双穹门房、四角配楼及玻璃攒尖顶。后廊开窗推断，范围止于北侧道路。 | [武汉大学档案](https://news.whu.edu.cn/info/1007/68903.htm)、[东北侧俯视实拍](https://commons.wikimedia.org/wiki/File:Wuhan_University_Administration_Building.jpg) |
| 武汉大学老牌坊 | `whugate` | 据新坊为老坊的 1.12 倍反推原坊约宽 13.13 米、高 7.5 米。按原址照片校准八棱柱、双层云纹与抱鼓石，背面六院小篆为手描近似。 | [新旧牌坊沿革，第 38 页](https://www.dxh.gov.cn/YXLKG_16692/wszl/202401/P020250501656198080394.pdf#page=38)、[街道口原址实拍](https://commons.wikimedia.org/wiki/File:老牌坊正面_20240422.jpg) |
| 起义门 | `qiyimen` | 以门宽 5 米、城楼高 11.3 米作约束，按航拍还原贯通拱券、天井和南侧瓮城遗址，登城道简化，范围限于城台附近。 | [武昌区政府](https://www.wuchang.gov.cn/zjwc/wcly/you/zmjd/202005/t20200507_1241553.html)、[正反向航拍](https://www.sohu.com/picture/363775464) |
| 辛亥革命博物院南区 | `xinhaisouth` | 依图纸处理约 129 米的 V 形正立面、34 米悬挑与下穿通道，保留实拍中的原馆名。红色浮雕墙板的纹理与拼缝按照片简化。 | [中信设计实景](https://design.citic/portal/article/index/id/755.html) · [立剖面](https://www.gooood.cn/1911-revolution-museum-by-cadi.htm) |
| 湖北省博物馆南馆 | `hubeisouth` | 按平立面比例尺恢复约 146 米宽的倒梯形体量、采光顶和北侧连廊。以立面纹样控制石板分格，夔纹与饕餮纹浮雕厚度按照片估算。 | [中信设计图纸与直译建筑摄影](https://www.archiposition.com/items/20220411015538) |
| 武汉站 | `wuhanstation` | 按 116 米主拱、站桥分层和 11 座站台重建。九道波浪屋面的翼尖曲线、檐下桁架分格与广场接驳按平面和照片估算。 | [中建钢构](https://ccsic.cscec.com/zjgg/xwzx31/gskx31/201305/2712099.html) · [Windmemories 西立面](https://commons.wikimedia.org/wiki/File:20240621_West_facade_of_Wuhan_Railway_Station.jpg) · [站前广场规划](https://news.sohu.com/20071224/n254253932.shtml) |
| 武汉绿地中心 | `greenland` | 采用建成的约 475 米高度和 78 × 70 米三叶形标准层。三段风槽的具体标高、塔冠收分与机坪边缘按实景估算。 | [标准层与风槽](https://bbs.co188.com/thread-10323161-1-1.html) · [S5A-0043 建成实景](https://commons.wikimedia.org/wiki/File:%28CHN-Hubei%29_Wuhan_Greenland_Center_2024-12-01_%28cropped%29.jpg) |
| 昙华林历史建筑群 | `tanhualin` | 以瑞典教区旧址五栋建筑代表街区。按街屋檐口、院内双层券廊和外梯估算尺度，院落进深、坡地高差与背面开窗为推断。 | [武昌区修缮记述](https://www.wuchang.gov.cn/xwzx_37/bz/202507/t20250722_2623447.html) · [Augustokremo 街屋](https://commons.wikimedia.org/wiki/File:昙华林57号.jpg) · [附五号券廊](https://commons.wikimedia.org/wiki/File:昙华林57号-附5.jpg) |
| 白云阁 | `baiyun` | 按一层面阔 34 米和剖面标高 +6.24、+12、+17.76、+25.2 米建模，复原白色叠涩台、回廊、重檐十字脊。屋脊端饰和宝顶按实拍推算，仅表现首层以上。 | [《黄鹤楼设计纪事》图 4-3-10 至 4-3-14](https://hhl.cnkgraph.com/Picture/黄鹤楼设计纪事) |
| 落梅轩 | `luomei` | 按长约 50 米、宽 15.5 米、高 17 米延展原模截断的两翼，依实拍校正偏轴门庭、吊楼与槅扇。东翼后段及背窗按轮廓推断。 | [《天下绝景黄鹤楼》](https://c.sou-yun.com/eBooks/今著/天下绝景黄鹤楼%20吴克坚，李安健，余楚民编著/正文.pdf#page=182)、[西侧廊檐](https://bbs.zol.com.cn/dcbbs/d33991_31152.html) |
| 长春观 | `changchun` | 以山门实拍、灵官殿至三皇殿轮廓为据，复原中路重檐、会仙桥折返踏道及钟鼓楼、元辰殿和吕祖殿。层高和护坡推算，省略外院。 | [武昌区政府](https://www.wuchang.gov.cn/zjwc/wcly/you/zmjd/202005/t20200507_1241517.html)、[各殿及会仙桥图录](https://www.meipian.cn/5l8dak8h) |
| 宝通禅寺大雄宝殿 | `baotong` | 原模仅可校正阶梯。按约 34 × 27 米主殿轮廓和正背实拍复原黄瓦重檐、龙陛和六角漏窗，标高推算，两处行草题额简描。 | [正面实拍](https://commons.wikimedia.org/wiki/File:20240622_Baotong_Temple.jpg)、[洪山宝塔俯拍](https://commons.wikimedia.org/wiki/File:Wuhan_Baotong_Si_2012.11.21_11-44-23.jpg)、[北门实拍](https://commons.wikimedia.org/wiki/File:Wuhan_-_Baotong_Temple_-_DSCF1265.JPG) |
| 武昌站西站房 | `wuchangstation` | 以西站房约 239 米面宽、两侧七列斜窗和四座汉阙式雨棚为准。高架落客层坡度、屋顶坡角与后方通廊的首跨按照片估算，站房单体未延伸到东广场。 | [湖北省住建厅](https://zjt.hubei.gov.cn/bmdt/ztzl/hbcjda/gzdt_7471/201910/t20191028_79950.shtml) · [Baycrest 西立面](https://commons.wikimedia.org/wiki/File:Wuchang_Railway_Station.jpg) · [Augustokremo 俯瞰](https://commons.wikimedia.org/wiki/File:武昌站-俯瞰.jpg) |
| 汉秀剧场 | `hanshow` | 以 121 × 110 米的八道斜椭圆钢环控制 56 块鞍形索网。精模中 18,400 枚红色碟片分别接到灯座，支索随钢环张开，地图合并为色点。索网挠度、碟片行列和西门弧形雨棚按实景估算。 | [STUFISH 图纸与实景](https://stufish.com/project/the-han-show-theatre/) · [中建二局施工资料](https://2bur.cscec.com/zgjzdej/xwzx6/qykw6/201403/P020171223018732716607.pdf#page=2) · [SCA 外立面](https://www.sca.design/projects/han-show-theatre-the-red-lantern) |
| 光谷广场「星河」 | `opticsvalley` | 以中心直径 90 米、最高 40 米、七道弯扭钢龙骨为准。比对三组斜视和俯拍，去除原模多出的南侧高拱。各拱曲线、落点、采光窗和草坪布置按照片估计，网壳用分段三角网近似。 | [中央美院](https://www.cafa.edu.cn/st/2025/90132974.htm)、[武汉市政府](https://www.wuhan.gov.cn/sy/whyw/202305/t20230516_2200771.shtml)、[结构与实拍](https://www.sohu.com/a/430033069_178230)、[建成实景](https://awards.mediaarchitecture.org/mab/project/275) |
| 湖北美术馆 | `hubeiart` | 以 10 米公共大厅、弧形轮廓和实拍视角校核石屏开洞、柱廊与圆厅，按近年照片还原墙上馆名和雕塑。后勤翼、石缝和屋面天窗依影像推估。 | [本馆概况](https://wlt.hubei.gov.cn/hbmoa/bggk/cgjs/202006/t20200616_2392486.shtml)、[正面](https://commons.wikimedia.org/wiki/File:HUBEI_MUSEUME_OF_ART.JPG)、[近年入口](https://commons.wikimedia.org/wiki/File:20230208_Hubei_Museum_of_Art.jpg)、[航拍](https://feng.ifeng.com/c/8wpEeouiXfC) |
| 中华路码头 · 中华路趸1 | `zhonghua` | 取 2023 年启用的三层趸船，长 90 米、宽 16 米、高 9.9 米。四组绞关、三角支撑和七处天窗可从上方查看。登船廊桥的坡度按地图水位调整。 | [武汉市政府](https://www.wuhan.gov.cn/sy/whyw/202309/t20230912_2262183.shtml) · [新船航拍](https://m.cnhubei.com/content/2023-09/11/content_16596956.html) · [实拍](https://www.sohu.com/a/719948180_121284943) · [地物轮廓](https://www.openstreetmap.org/way/733293313) |
| 湖北省图书馆 · 沙湖新馆 | `hblibrary` | 三层平面为 19 × 10 跨，柱距 9 米。复原公正路一侧的内凹入口、两翼遮阳片和临湖侧逐级退台。天窗坡度及背面局部为估计。 | [三层平面](https://www.lsc.org.cn/d/2014-10/21/201410211052549.pdf#page=20) · [建筑师访谈](https://m.thepaper.cn/newsDetail_forward_29304726) |
| 武汉大学 · 万林艺术博物馆 | `wanlin` | 以馆长 78 米、高 28 米为尺度，按航拍重建屋顶露台、折板和两段登顶木阶，去除原模粘连的树木。悬挑下缘和局部台地高程为估计。 | [校方介绍](https://en.whu.edu.cn/info/3981/37361.htm) · [设计资料](https://www.bjucd.com/plus/list.php?PageNo=2&TotalResult=51&tid=2067) · [平面轮廓](https://www.openstreetmap.org/way/1488871589) |
| 武汉大学 · 老理学院 | `whuscience` | 按主穹直径 20 米和五栋总平面校正。科学会堂为十字形，半圆梯间接两座庑殿顶配楼，北排实验楼有琉璃眉檐。层高、背面与「理學院」字形为近似。 | [武大建筑介绍](https://news.whu.edu.cn/info/1017/46878.htm) · [校方修缮照片](https://news.whu.edu.cn/info/1002/49917.htm) · [门额与实物碑文](https://www.sina.cn/news/detail/5206057559261870.html) |
| 洪山礼堂 | `hongshanhall` | 按约 95 × 105 米的主体与一号厅 2,526 平方米屋盖校形。恢复九孔编钟窗、反曲檐和双鸟鼓浮雕，补齐原模截掉的主厅。后部与屋面标高按实拍估计。 | [省文旅厅](https://wlt.hubei.gov.cn/bsfw/bmcxfw/jcjyxx/201911/t20191121_1360004.shtml) · [湖北日报实拍](https://news.hubeidaily.net/pc/c_3552929.html) |

### 汉阳 · 12 处

| 景点 | 景点键 | 复原重点与估算范围 | 依据 |
| --- | --- | --- | --- |
| 武汉美术馆琴台馆 | `qinart` | 以 23.55 米总高、临湖外缘和四处开口为约束。按剖面插值生成阶梯屋面，栈道标高、草坡边界及开口内壁据航拍推断。 | [大舍平面、立面和剖面](https://www.archcollege.com/50832.html)、[武汉市发改委](https://fgw.wuhan.gov.cn/xwzx/mtgz/202101/t20210120_1603708.html) |
| 琴台大剧院 | `qinopera` | 以 40.3 米总高、东西轴线和伸臂外轮廓为准。双肢斜墩、铜板琴键与售票厅按实拍校正，舞台塔坡度及背侧开窗据侧照估计。 | [武汉城建集团](https://www.whucg.cn/construction-installation/12801.html)、[湖北省文旅厅东立面](https://wlt.hubei.gov.cn/bsfw/bmcxfw/jcjyxx/201911/t20191121_1359995.shtml)、[平面与构架照片](https://bbs.co188.com/thread-9396093-1-1.html) |
| 琴台音乐厅 | `qinmusic` | 以 37.2 米总高、八片连续曲板、七道玻璃天窗和八组双片斜柱为准。两翼幕墙的分格、屋顶曲率和北侧车道坡度由实拍与平面推断。 | [武汉城建集团](https://whucg.cn/national-customer-satisfaction-project/12805.html)、[湖北省文旅厅多角度实拍](https://wlt.hubei.gov.cn/bsfw/bmcxfw/jcjyxx/201911/t20191121_1359991.shtml)、[东北侧航照](https://www.sohu.com/a/345091250_355693) |
| 张之洞与武汉博物馆 | `zhangmuseum` | 按图纸比例尺恢复约 90 米长的双曲钢壳、架空玻璃支座及阶梯剧场。折面分块和狭长窗缝宽度按照片估算。 | [Studio Libeskind 与 Hufton+Crow 实景](https://libeskind.com/work/zhang-zhidong-and-modern-industrial-museum/) · [立剖面](https://www.gooood.cn/en/museum-of-zhang-zhidong-in-wuhan-china-by-studio-libeskind.htm) |
| 汉阳铁厂旧址 | `ironworks` | 选取改造先导区的两代制氧厂房、连桥、水院和烟囱。依总图定位南北厂房，砖屏漏孔、烟囱高度和内院高差按实景估算。 | [日清设计图纸与山间影像实景](https://www.archiposition.com/items/20210425032200) |
| 汉阳造工业建筑群 | `hanyangworks` | 取 17 号厂房与相邻巷道，以约 700 平方米的厂房平面、20 米抬升步道和钢梁控制尺度。Tripo 主要识别出马头与钢梁，马头砖片分割和邻房开间按实拍估算。 | [青微舍与赵奕龙实景](https://www.lingganlb.com/index/index/detail.html?code=A8307968223154667960) · [园区平面](https://hanyang.hmltec.com/index.php?c=show&id=9) |
| 禹稷行宫 | `yuji` | 按前殿、天井、两廊和后殿布局恢复院落，依实拍校正三门石券、题额及卷棚，内院檐高和背墙细部为推断。 | [武汉市晴川阁管理处](https://www.qcgmuseum.com/list/32.html)、[正门实拍](https://commons.wikimedia.org/wiki/File:禹稷行宫_20260920.jpg) |
| 禹碑亭 | `yubei` | 柱距按 3.6 米，十六攒斗栱，实拍校正四角攒尖与双面碑。古篆按拓片构形简绘，两面共用字形。 | [晴川阁管理处](https://www.qcgmuseum.com/view/118.html)、[形制与尺寸](https://www.iwenbo.fun/heritage/3769.html) |
| 武汉体育中心主体育场 | `whsports` | 取军运会后六万人田径场。以 280.414 × 248.01 米轴距、54.681 米顶点、四筒和 56 个立柱单元校核 68 榀悬挑桁架与八道跑道。局部膜面、塔身钢网与看台通道按实拍简化。 | [中信设计](https://design.citic/portal/article/index/id/618.html)、[索膜施工方](https://www.taiyokogyo.com.cn/index.php/2024/07/10/wuhan-stadium/)、[火炬塔高度](https://www.mod.gov.cn/gfbw/qwfb/yw_214049/4853451.html)、[主体实拍](https://commons.wikimedia.org/wiki/File:Wuhan_Sport_Centre_01.jpg) |
| 武汉国际博览中心 | `whiec` | 按两列各六座、单馆约 140 × 72 米、净高 17.5 米恢复编钟式展馆。在环形展馆内保留高 51 米的汉厅、下沉花园与八条连桥。通过俯拍估算弧顶坡度、光伏排布与入口高差，剔除 Tripo 原模中混入的背景墙和相邻酒店。 | [中信设计·编钟式展馆](https://design.citic/portal/article/project_detail/id/756/cid/22.html) · [中信设计·汉厅](https://design.citic/portal/article/project_detail/id/3419/cid/22.html) · [长江网航拍](https://news.cjn.cn/whpd/yw_19947/202601/t5255589.htm) · [OpenStreetMap 展馆轮廓](https://www.openstreetmap.org/way/404526056) |
| 武汉洲际酒店与武汉国际会议中心 | `whicc` | 采用酒店高 101 米及悬空椭圆会所 45 × 40 米、最高点 96 米的设计数据。保留会议中心两翼各三瓣的重叠屋面和 23～29 米长的斜柱，结合正面实拍和航拍补齐 Tripo 截短的酒店两翼。会议中心曲率、客房分格、台地下方车道与两栋交接处按照片估算。 | [酒店工程参数](https://www.mepm.com.cn/CaseDetail/1177.html) · [中信设计·星空会所](https://design.citic/portal/article/index/id/2618.html) · [中信设计·会议中心](https://design.citic/portal/article/index/id/621.html) · [武汉市商务局航拍](https://sw.wuhan.gov.cn/xwdt/gzdt/202307/t20230731_2239717.shtml) · [OpenStreetMap 会议中心轮廓](https://www.openstreetmap.org/way/404526059) |
| 晴川饭店 · 晴川假日酒店 | `qingchuanhotel` | 主楼采用 86.6 米的高度口径，按实景修整楼角折窗、屋顶观景餐厅和低层裙房。楼顶设备、屋顶花园与连廊尺度取近似。地图为避开晴川桥引道和禹功矶，单独缩放并移位。 | [建筑回顾](https://www.sohu.com/a/963494403_121124716) · [高度资料](https://wh.cnhubei.com/gygs/201410/t3069534.shtml) · [主楼轮廓](https://www.openstreetmap.org/way/132727666) |

### 东湖 · 5 处

| 景点 | 景点键 | 复原重点与估算范围 | 依据 |
| --- | --- | --- | --- |
| 东湖 · 楚城 | `chugate` | 约 117 米长的折线城垣沿湖展开，主体墙高约 11 米，门楼通高 23.4 米。重做门券、狭缝、水门、城垛和楚城匾。 | [楚城考察](https://www.sohu.com/a/672410275_121687424) · [实拍](https://commons.wikimedia.org/wiki/File:Wuhan_Chu_town.jpg) · [地物轮廓](https://www.openstreetmap.org/way/1051081715) |
| 东湖 · 楚市 | `chumarket` | 沿街长约 200 米，两侧 29 间店铺。入口石阙、临街挑檐和巷口按实拍布置。近景可看「今楚日月城」市招的凤鸟挑杆和钟形挂件，也可从街心看双层铺面的挑檐、山墙、木格窗与柱脚。铺面顺序及后场进深为推定。 | [楚市街景](https://www.sohu.com/a/672410275_121687424) · [极目新闻](https://www.ctdsb.net/c1722_202610/2870827.html) · [位置锚点](https://www.openstreetmap.org/node/2442852558) |
| 东湖之眼 | `eastlakeeye` | 按 49.9 米轮径、55 米最高点校正 28 个铅垂轿舱，补出湖侧门厅、双倒 Y 形支臂和传动桥。站内动线及机件依照片简化，按日景表现轮辐。 | [东湖风景区管委会](https://www.whdonghu.gov.cn/xwzx_6309/dhyw/202008/t20200812_1419758.shtml)、[实拍与尺寸](https://www.sohu.com/a/413676297_120207620) |
| 东湖樱花园五重塔 | `sakurapagoda` | 锁定 31 米总高，以正视、斜俯视和仰视校正原模纵向拉伸与五层收分。四面踏步、青金分色屋面、檐铃和九轮相轮据实拍重建。各层跨度、白栅和檐下构件为估值。 | [设计单位](https://www.eadwh.com/public/cultural/103.html)、[武汉市政府](https://www.wuhan.gov.cn/sy/whyw/202503/t20250313_2551041.shtml)、[武汉地方志航拍](https://dfz.wuhan.gov.cn/szdt/tpxw/202110/t20211011_1792616.shtml)、[檐下近景](https://hb.ifeng.com/a/20190315/7277867_0.shtml) |
| 东湖听涛长天楼 | `changtian` | 主楼取两层、正面七间，两侧各接一座方亭。按三机位照片校正模型的前坪高度、窗墙比例，补直廊、花栏和八角窗。主楼进深、附房、檐下构件据影像估算，后部简化。 | [省发改委](https://fgw.hubei.gov.cn/fbjd/xxgkml/xkfw/xzxkjg/xmspqk/202003/t20200312_3757924.shtml)、[正面与方亭](https://you.ctrip.com/photos/sight/shanghai2/r1489032.html)、[长天楼实拍](https://www.sohu.com/a/541548614_100157697)、[20 世纪 80 年代旧影](https://k.sina.cn/article_6448285125_p1805905c500100t1ro.html) |

### 桥梁 · 11 处

| 景点 | 景点键 | 复原重点与估算范围 | 依据 |
| --- | --- | --- | --- |
| 武汉长江二桥 | `second` | 两座 H 形主塔之间 400 米，边跨各 180 米。保留两侧引桥至桥台的 1,856 米桥面、横梁题名和分开的双索面。 | [桥梁史料](https://www.sohu.com/a/905307243_121284943) · [桥跨资料](https://bkso.baidu.com/item/武汉长江二桥/4561388) · [实拍](https://commons.wikimedia.org/wiki/File:Yangzi_Wuhan_Second_Bridge-edit.jpg) · [地物轮廓](https://www.openstreetmap.org/way/1092815743) |
| 二七长江大桥 | `erqi` | 主桥长 1,732 米。三座瓶形塔高约 209 米，两个主跨各 616 米。注意中塔下部的交叉和两边索面在桥轴方向的开合。 | [中交二航局](https://www.sneb.com.cn/col24/3762) · [桥梁实景与参数](https://www.china-qiao.com/ql10/whql/whql007.htm) · [实拍](https://commons.wikimedia.org/wiki/File:Wuhan_Erqi_Yangtze_River_Bridge.jpg) · [地物轮廓](https://www.openstreetmap.org/way/1279847058) |
| 杨泗港长江大桥 | `yangsigang` | 主跨 1,700 米，两边各 465 米。保留 231.9 米主塔、双层桥面、约 10 米高的钢桁架和成对吊杆。 | [施工技术资料](https://jcgcw.com/index/news/detail?id=96696) · [武汉市政府](https://www.wuhan.gov.cn/zwgk/xxgk/zdjsxm/ssqk/202011/t20201102_1489857.shtml) · [实拍](https://commons.wikimedia.org/wiki/File:Yangsigang_Bridge1.JPG) · [地物轮廓](https://www.openstreetmap.org/way/1060275316) |
| 晴川桥 | `qingchuanbridge` | 红色系杆拱主跨 280 米，矢高 56 米。按 5.5 米桁高、四根直径 1 米弦管和九道横撑重建拱肋。 | [福州大学桥梁论文](https://arch-bridges.fzu.edu.cn/__local/4/DE/63/19C8211809B631430A66DBCA654_0746BF19_93F8A.pdf?e=.pdf#page=2) · [武汉市交通运输局](https://www.wuhan.gov.cn/gwfbpt/sbm/sjtysj_79502/202311/t20231129_2309645.shtml) · [实拍](https://commons.wikimedia.org/wiki/File:Qingchuan_Bridge_-_panoramio_%281%29.jpg) · [地物轮廓](https://www.openstreetmap.org/way/1062136961) |
| 江汉一桥 | `jianghanbridge` | 七孔共 322.37 米。中央孔 87.37 米，相邻两孔各 54.3 米。主桥宽 21.5 米，两侧慢行桥各约 7.5 米。 | [汉阳区政府](https://www.hanyang.gov.cn/xwdt_38/hyyw/202207/t20220729_2014817.shtml) · [汉江桥梁组图](https://www.thepaper.cn/newsDetail_forward_16839733) · [地物轮廓](https://www.openstreetmap.org/way/1062136960) |
| 白沙洲长江大桥 | `baishazhou` | 主跨 618 米，塔高 174.75 米，桥面宽 26.5 米。两座 A 形主塔、192 根拉索、桥名和内收的塔脚共同确定正面轮廓。 | [武汉市政府](https://www.wuhan.gov.cn/ztzl/25zt/qiao/whbszdq/index.shtml) · [《人民长江》](https://www.rmcjzz.cjw.cn/cn/article/pdf/preview/rmcj_3816.pdf#page=1) · [实拍](https://commons.wikimedia.org/wiki/File:Baishazhou_Yangtze_River_Bridge1.JPG) · [地物轮廓](https://www.openstreetmap.org/way/1279847064) |
| 天兴洲长江大桥 | `tianxingzhou` | 选南汊主桥 1,092 米，主跨 504 米。三片钢桁按 78 个 14 米节间布置，四线铁路在公路下方，三索面共 192 根斜拉索。 | [工程力学论文](https://pubs.cstam.org.cn/data/article/em/preview/pdf/em_2304.pdf#page=1) · [南汊主桥构造](https://pubs.cstam.org.cn/data/article/em/preview/pdf/1000-4750%282008%29Sup.II-0099-07.pdf#page=2) · [实拍](https://commons.wikimedia.org/wiki/File:Tianxingzhou_Yangtze_River_Bridge1.JPG) · [地物轮廓](https://www.openstreetmap.org/way/79581703) |
| 古田桥 · 江汉六桥 | `gutian` | 七跨合计 682 米，主桥为 110、252、110 米。保留蓝色格构塔、拱形门架、自锚主缆和间隔 7 米的吊杆。 | [大桥资料](https://www.china-qiao.com/ql10/whql/whql014.htm) · [湖北日报](https://news.cnhubei.com/xw/wuhan/201408/t3023312.shtml) · [实拍](https://commons.wikimedia.org/wiki/File:Wuhan_Gutian_Bridge_a.k.a._Jianghan_6th_Bridge.jpg) · [地物轮廓](https://www.openstreetmap.org/way/1150164224) |
| 月湖桥 · 江汉四桥 | `yuehu` | 新旧双桥分设两幅路面，主跨均 232 米。旧桥塔在汉阳岸，新桥塔在汉口岸。引道和两桥间净距据航拍调整，旧桥部分索距按新桥估计。 | [桥型资料](https://www.china-qiao.com/ql10/whql/whql012.htm) · [双桥合龙](https://news.cnhubei.com/xw/wuhan/201804/t4097139.shtml) · [通车实景](https://hb.cri.cn/2018-08-31/a102eb60-2455-2689-73e4-546c4a6f1b48.html) · [实拍](https://www.sohu.com/a/251385595_100199096) · [地物轮廓](https://www.openstreetmap.org/way/1062136952) |
| 知音桥 · 江汉二桥 | `zhiyinspan` | 两座 T 形刚构主墩相距 135 米。各向两侧挑出 51.5 米，在跨中留 32 米挂梁。边跨各 83.95 米，按照片恢复变截面梁底和检修梯。 | [桥梁尺寸](https://bkso.baidu.com/item/知音桥/9136446) · [汉江桥梁组图](https://www.thepaper.cn/newsDetail_forward_16839733) · [实拍](https://commons.wikimedia.org/wiki/File:Wuhan_Zhiyin_Bridge.jpg) · [地物轮廓](https://www.openstreetmap.org/way/773089356) |
| 长丰桥 | `changfeng` | 中承式钢管混凝土系杆拱，跨径为 60.5、251、60.5 米。桥宽 31.9 米，主拱肋高 4.5 米。拱轴曲线、风撑和吊杆间距根据立面图及桥上照片推定。 | [改造技术与设计图](https://csdqyfh.ijournals.cn/csdqyfh/article/html/241039) · [武汉市交通报道](https://news.cjn.cn/zjzycsqpd/wh_20023/202309/t4699802.htm) · [实拍](https://news.cnhubei.com/content/2023-09/18/content_16644299.html) · [地物轮廓](https://www.openstreetmap.org/way/1150164225) |

## 原有 15 景的独立版

**鹦鹉洲长江大桥（米制独立版）**　三塔四跨，主梁 200 + 850 + 850 + 200 米，主缆两端的边跨各 225 米，主跨矢跨比 1/9。按中塔 152 米、边塔 126.2 米、桥面宽 38 米及成对吊索重建，桥面纵坡、塔脚开口、索夹和锚室按图估算。 [桥塔设计摘要](https://eurekamag.com/research/097/973/097973505.php) · [主梁吊装参数](https://ptmc.tongji.edu.cn/yyljsen/article/pdf/201405002#page=1) · [桥型立面图 1c](https://hit.ijournals.cn/hitxb_en/article/pdf/20120816#page=2) · [江中塔实拍](https://k.sina.cn/article_1976476374_75cea2d6040018hdn.html)。

| 景点 | 景点键 | 建模依据与可看的构件 |
| --- | --- | --- |
| 黄鹤楼 | tower | 五层主体、飞檐，四面凸廊各有抬高的檐口和带鱼尾脊饰的正脊，六十翘角立琉璃鱼尾翅角，檐下挂滴水，顶上为方形鼓座、小攒尖顶与葫芦宝顶；上下两层四面共八块黑漆金字匾：顶层西「黃鶴樓」、东「楚天極目」、南「南維高拱」、北「北斗平臨」，底层西「氣吞雲夢」、东「簾捲乾坤」、南「勢連衡嶽」、北「雲橫九派」。匾文由右向左读，顶层匾带双金线边框、款识、朱印和两侧雕花撑拱，底层入口两柱挂楹联（以金色字块表现）。字形用霞鹜文楷 TC 转为有厚度的网格，不摹写原匾书法。北面匾另有「斗極平臨」的记载，此处取多数资料的写法。[武昌区主楼介绍](https://www.wuchang.gov.cn/sghjjrfwz/bjww/202307/t20230704_2226374.html)、[黄鹤楼设计者访谈](https://www.thepaper.cn/newsDetail_forward_15258519)、[匾额实景照片](https://p5.itc.cn/q_70/images03/20220519/e7990fd583d543d0af516484e2458d81.jpeg)、[维基共享资源实拍](https://commons.wikimedia.org/wiki/Category:Yellow_Crane_Tower_(1985))、[四面匾额](https://www.meipian.cn/4in4w8e9)、[字形许可](wenkai-license.txt) |
| 武汉长江大桥 | bridge | 九孔八墩、上下层公铁桥面、灰色菱格钢桁梁（竖杆加跨两节间的斜杆）及横撑、圆端形花岗岩桥墩与墩帽、墩顶支座、灰石桥头堡的铜窗和莲瓣窗台。桥面按实拍抬高到桁梁离水约一个桁高。主桥栏杆为葫芦立柱，铸铁栏花取鱼戏莲荷、喜鹊登枝、鹿与梅花三种题材，按沙盘尺度重绘；两岸桥头立五头灯。桥头堡朝岸一面嵌竖排石刻「長江大橋」及落款「一九五七年十月」，按实物排布，字形以开源字体重绘。[维基共享资源实拍](https://commons.wikimedia.org/wiki/File:Wuhan_Yangtze_River_Bridge_Inscription.JPG)、[武汉市修缮实景](https://www.wuhan.gov.cn/sy/whyw/202212/t20221212_2114209.shtml)、[中国中铁桥梁史料](https://www.crecg.com/web/qywh90/10196760/2025032717322687127/index.html)、[武汉市政府栏花图文](https://www.wuhan.gov.cn/sy/tswh/202412/t20241211_2496369.shtml) |
| 鹦鹉洲长江大桥 | yingwuzhou | 三塔四跨悬索桥，橘红主塔、纵向人字中塔、桥面下钢混交界与塔冠索鞍，开口 Π 形钢-混结合梁与外侧斜面风嘴。索夹下的双吊杆经锚套和耳板接入风嘴。上横梁六面（网页端四面）以暖白浮字还原实拍繁体「鸚鵡洲長江大橋」。经 Tripo H3.5 三组多视图重建并在 Blender 5.2 中实例化精修。[桥名与桥塔实景](https://hanyang.hmltec.com/index.php?c=show&id=227)、[中国中铁中塔结构资料](https://www.crecg.com/web/xwzx61/zfgsdt39/2025021110084953628/index.html)、[湖北日报实景](https://hbrbapp.hubeidaily.net/rmtShare/appPhoto/2021-11/33e415ee-4d4f-46fb-9154-b5e471e5f5f3.jpg) |
| 龟山电视塔 | tv | 混凝土塔筒、环状塔楼、天线与发射设备。[武汉生态环境局实景](https://hbj.wuhan.gov.cn/hjsj/ztzl/mryt/2025mryt/202503/t20250328_2558830.html) |
| 江汉关 | customs | 临江石柱廊、四向钟面、敞开的钟亭和浅顶。[武汉市政府建筑实景与博物馆访谈](https://3g.wuhan.gov.cn/sy/kwh/202401/t20240122_2347703.shtml) |
| 武汉大学老斋舍 | wuda | 四栋斋舍、三座券门、八处天井、红色窗扇和绿琉璃瓦亭楼。[武汉大学建筑史料](https://news.whu.edu.cn/info/1002/46686.htm)、[长江日报实景](https://news.cjn.cn/whpd/ttxw_19945/202408/t4968226.htm) |
| 汉口水塔 | watertower | 八角砖体、雉堞、偏置的高出屋面的楼梯塔。[武汉市水务局史料](https://swj.wuhan.gov.cn/tzdt/gzdt/202609/t20260902_2842003.html)、[湖北日报实景](https://m.cnhubei.com/content/2021-12/03/content_14295613.html) |
| 湖北省博物馆 | museum | 北馆呈品字形，综合陈列馆三重蓝灰屋面向上收分，左右四组屋面在内院相对。[武汉文明网航拍](https://hbwh.wenming.cn/zt2025/wcnrxwhdcs/sxdd/202509/t20250924_9034770.html)、[湖北省住建厅建筑档案](https://zjt.hubei.gov.cn/bmdt/ztzl/hbcjda/gzdt_7471/201910/t20191028_80086.shtml) |
| 红楼 | honglou | 湖北谘议局旧址主楼面阔 73 米，进深 42 米。每层中廊两侧各有七开间，三角山花下悬「鄂軍都督府」，后方两院敞开。图录可切换门廊和背面俯视。[荆楚网建筑尺度](https://www.cnhubei.com/xwzt/2012/hbwh/whhbzs/jcls/201209/t2220417.shtml)、[辛亥革命博物院](https://www.1911museum.cn/view_2910.html) |
| 东湖行吟阁 | lake | 从岛上步道到四角攒尖的宝顶高 22.5 米，前后穿堂通透。屈原像高 3.6 米，连基座高 6.8 米。图录可近看竖匾、门联与雕像。地图保留东湖全景，并可定位到行吟阁。[东湖风景区管委会](https://www.whdonghu.gov.cn/xwzx_6309/dhyw/202006/t20200629_1386587.shtml)、[OSM 建筑轮廓](https://www.openstreetmap.org/way/126869184) |
| 晴川阁 | qc | 江岸石台、双重灰瓦飞檐。铁门关以独立模型 `tiemen` 随晴川阁展示。[汉阳区政府实景](https://www.hanyang.gov.cn/xwdt_38/hyyw/202309/t20230914_2263603.shtml) |
| 磨山楚天台 | chutian | 层台、橙色山花和屋顶铜凤，另建山下双凤标。按正面照片把五层匾额宽度控制在顶檐的四分之一左右，挂耳扣住两侧柱头，避开铺作。[湖北日报实拍](https://news.hubeidaily.net/pc/707930.html)、[武汉市政府](https://www.wuhan.gov.cn/sy/whyw/202308/t20230814_2246453.shtml) |
| 洪山宝塔与宝通禅寺 | hongshan | 七级八角砖石塔，石檐、铁栏及铜刹。寺院黄墙青额，山门中高侧低。[武汉市文旅局实景](https://m.thepaper.cn/newsDetail_forward_25571447)、[历史照片](https://www.hpcbristol.sjtu.edu.cn/visual/GJ01-056) |
| 归元禅寺 | guiyuan | 山门内分三院。中院放生池两侧立钟鼓楼，北院为藏经阁与翠微古池，南院是田字形罗汉堂。[湖北省佛教协会](https://www.hbsfjxh.cn/article.html?id=6964742653959213056)、[武汉政协文史资料](https://www.whzx.gov.cn/zxzl/wsl/whwszl/202508/P020250801384624511936.pdf) |
| 古琴台 | qintai | 汉白玉方台、带抱厦的歇山主殿、石框方门与碑廊。重绘「高山流水」「古琴臺」「琴臺」和「印心石屋」。[汉阳区政府建筑介绍](https://www.hanyang.gov.cn/mlhy/fjms/202509/t20250923_2651436.shtml)、[汉阳区政府实景](https://www.hanyang.gov.cn/xwdt_38/hyyw/202304/t20230423_2190289.shtml) |

## 另外可拆看的 13 件

这些单体随主景放进地图。按下表的编号可直接在独立展厅和两个模型包中查找。在地图里，先进入所属主景，再用细部镜头切换。分离出来的关城、亭、坊等仍保留自己的比例。

| 编号 | 模型 | 文件键 | 所属主景 | 识别处 |
|---|---|---|---|---|
| 88 | 铁门关 | `tiemen` | 晴川阁 | 三道券门、城台及门额 |
| 89 | 磨山双凤标 | `moshan_gate` | 楚天台 | 两侧相对的凤形立标 |
| 90 | 胜像宝塔 | `park_stupa` | 黄鹤楼 | 覆钵与三层折角座 |
| 91 | 三楚一楼牌坊 | `park_paifang` | 黄鹤楼 | 正背题额、彩画 |
| 92 | 瞰川亭 | `park_pavilion` | 黄鹤楼 | 池南八角重檐 |
| 93 | 揽虹亭 | `park_pavilion_north` | 黄鹤楼 | 池北八角重檐 |
| 94 | 黄鹤归来铜雕 | `park_cranes` | 黄鹤楼 | 龟蛇、双鹤、归鹤池 |
| 95 | 千禧吉祥钟 | `park_bell` | 白云阁 | 四柱、三层梁架与钟体 |
| 96 | 春坊 | `park_spring` | 白云阁 | 煙繞鶴樓、綠滿高觀 |
| 97 | 夏坊 | `park_summer` | 白云阁 | 荷風送香、竹露滴清 |
| 98 | 秋坊 | `park_autumn` | 白云阁 | 白花浪濺、紅葉林籠 |
| 99 | 冬坊 | `park_winter` | 白云阁 | 玉樹參差、銀洲浩蕩 |
| 100 | 岳飞广场 | `park_yuefei` | 白云阁 | 人马铜像、骑兵浮雕与词碑 |

原有主景和前七件配景沿用已有的 Tripo 参考。磨山双凤标用楚天台旧版的单图凤标原模作对照。归鹤池双亭共用同一组照片生成的参考，另做各自题额。东区六件使用三组新原模，四季牌坊共用春坊的两面实拍体块，四座分开精修。故模型件数与生成次数不同。

## 九处地标的比例复核

单位为米。从独立 GLB 中读取各构件的位置，以楼板、柱轴、墙面、桥台或桥塔支承面为基准取值。这里只核对选定的外形尺寸，照片推定的细部、内部净空和地图上的显示倍率另计。

| 地标 | 公开资料与建模取值 | 在独立 GLB 上量到的尺寸 |
| --- | --- | --- |
| 黄鹤楼 | [湖北省住建厅](https://zjt.hubei.gov.cn/bmdt/ztzl/hbcjda/gzdt_7471/201910/t20191028_79891.shtml)记总高 51.4、五层。模型中各层楼板边长 30、22、22、22、18。 | 一层铺面至宝顶航标灯 55.363 − 3.963 = **51.400**。五层边长逐一相符，四角与凸廊每层合计 12 个翘角。含台基与石阶平面约 40.97 × 48.25。 |
| 江汉关大楼 | [武汉市政府](https://3g.wuhan.gov.cn/sy/kwh/202401/t20240122_2347703.shtml)记总高 45.85。模型四向钟面直径取 4。 | 地坪至旗杆饰顶 **45.85**，不含旗杆时钟亭顶栏至 40.60。四面青玻璃直径均 4.00，钟心标高 27.90。 |
| 古德寺圆通宝殿 | [武汉市政府](https://www.wuhan.gov.cn/zjwh/whly/202506/t20250628_2602209.shtml)记殿基边长 35、外高 25。[武汉市档案馆](https://www.whda.org.cn/dawh/whjy/202512/t20251223_2699330.shtml)记九塔、96 莲花墩、24 诸天。 | 方座 **35 × 35**，地坪至中塔刹杆 25.00。中塔、内塔、角塔为 1 + 4 + 4，莲花墩与诸天数相符。连门廊纵深 39.81，室内净高未建模核验。 |
| 磨山楚天台 | [武汉市政府](https://www.wuhan.gov.cn/sy/whyw/202308/t20230814_2246453.shtml)记台高 35.26、铜凤高 1.2。模型将铜凤计入总高。 | 入口平台至凤顶 38.94 − 3.68 = **35.26**，铜凤 38.94 − 37.74 = 1.20。独立件含上段 22 级踏步，不含整条登山道。 |
| 晴川阁 | [武汉市民政局](https://mzj.wuhan.gov.cn/mzdt_912/mzyw/202612/t20261214_2893717.shtml)记高 17.5。[阁楼形制](https://travel.sina.com.cn/china/p/2008-10-15/094930216.shtml)记五间 20.8、四间 16。 | 禹功矶石台上沿至鱼龙吻 18.652 − 1.152 = **17.50**。18 个底层柱础的外轴距 20.80 × 16.00。组合模型最高点 26.00 属铁门关。 |
| 汉口水塔 | [市水务局转述 1982 年实测](https://swj.wuhan.gov.cn/tzdt/gzdt/202609/t20260902_2842003.html)高 41.32。[荆楚网](https://news.cnhubei.com/xw/wuhan/201303/t2496689_1.shtml)记八角墙每边 8.2。 | 地坪到西南楼梯间顶 **41.32**，主体雉堞金属压顶 36.385。八角墙外平边宽 8.20，楼梯塔砖墙起脚截面 4 × 4。 |
| 龟山电视塔 | [武汉市政府](https://www.wuhan.gov.cn/zjwh/whly/202609/t20260930_2856282.shtml)记塔高 221.2、塔尖海拔 311.4。模型筒高取 183。 | 按山顶广场地坪，塔筒 183.00 加顶部天线 38.20，合计 **221.20**。首道塔楼环窗下缘 111.50。未把山高或地基裙边计入。 |
| 武汉长江大桥 | [湖北省委外办](https://webadmin.fohb.gov.cn/info/2024-07/20240710210900_5260.html)记全长 1670.4、主桥 1155.5。[长安大学](https://zzq.chd.edu.cn/info/1012/1501.htm)记 8 墩 9 孔、计算跨 128、车道 18、两侧人行道各 2.25。 | 上层沿桥轴 303.45 + 1155.50 + 211.45 = **1670.40**，桥面宽 22.50，八墩、三联各 384、桁高 16。下层两股道的轨头内侧净距均为 1.435。主桥含端部及联间余量 3.50。上层路面标高 39.20 采用展示水线，不作通航净高。 |
| 鹦鹉洲长江大桥 | [主桥长度](https://news.cjn.cn/sywh/201211/t2159150.htm)为 2100。[中国中铁通车资料](https://www.crecg.com/web/xwzx61/zfgsdt39/2025021110090719095/index.html)记主跨 850、线路全长 3420、桥面宽 38。[塔柱设计](https://eurekamag.com/research/097/973/097973505.php)取中塔 152、边塔 126.2。 | 主梁 200 + 850 + 850 + 200 = **2100**，风嘴外缘宽 38。按各自承台顶至塔柱顶，中塔 156 − 4 = 152，边塔 138 − 11.8 = 126.2。两散索点间 2150，含两岸锚碇外包 2216，不含全线引桥。 |

## 多视角校形

对下列建筑，用不同方位的实拍生成 Tripo 体块，在 Blender 中按同一方向、基面和尺度叠合。对照照片重做可编辑的构件，优先保留开间、通透空间和檐线。公开尺寸用于定标，未标尺寸由照片估计。地图及其内置展厅使用简化网格，建筑图录展示细部。题字采用[霞鹜文楷](wenkai-license.txt)重绘。

`output/architecture/` 在本机保留参考照片裁片、`*-multiview.glb` 原模、`*-study.blend` 分层工程和 `*-refined.glb` 精修模型。原模在隐藏的参考集合里。建筑与桥梁在 Blender 中分件重建。岳飞人马铜像保留了 Tripo 的立体造型，修整后的网格存入 `tools/blender/park_yuefei_sculpture.npz` 供离线重建。重建以红楼为例，在项目根目录执行以下命令。没有本地原模时仍能重建建筑。

```sh
"$HOME/.local/bin/blender" -b --factory-startup --python-exit-code 1 --python tools/blender/build.py -- --only honglou
"$HOME/.local/bin/blender" -b --factory-startup --python-exit-code 1 --python tools/blender/original_studies.py -- honglou
npm run build
```

- **红楼**　[正面](https://commons.wikimedia.org/wiki/File:%E6%AD%A6%E6%98%8C%E8%B5%B7%E4%B9%89%E5%86%9B%E6%94%BF%E5%BA%9C%E6%97%A7%E5%9D%80%E6%AD%A3%E9%9D%A22019_%282%29.jpg)（ScareCriterion12，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[斜侧](https://commons.wikimedia.org/wiki/File:20240621_Site_of_the_Wuchang_Uprising_Military_Government_05.jpg)（Windmemories，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[另一翼](https://commons.wikimedia.org/wiki/File:20240621_Site_of_the_Wuchang_Uprising_Military_Government_10.jpg)（Windmemories，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[屋顶](https://www.iwenbo.fun/museum/3300.html)。门廊凸出量和顶亭高度由立面估计，方顶与背面翼楼取航拍的相对位置。
- **行吟阁**　[湖北日报雪景](https://news.cnhubei.com/content/2026-01/21/content_19786282.html)、[沈哲916 航拍](https://shenzhe.tuchong.com/128157795/)、[携程门廊及屈原像组照](https://you.ctrip.com/sight/wuhan145/1489076.html)。[底边 12 米](https://www.pinshiwen.com/gsdq/yongshanshui/20201028300759.html)取底层墙体尺度。Tripo 原模上层不全，三重檐的宽度由雪景和俯拍估算。两侧门联只在精修版刻字。
- **胜像宝塔**　[正面](https://commons.wikimedia.org/wiki/File:2020-01-02.China.Wuhan.Yellow-Crane-Tower.%E9%BB%84%E9%B9%A4%E6%A5%BC.P1720810.jpg)（Josep Panadero，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[侧面](https://commons.wikimedia.org/wiki/File:61492-Wuhan_%2849149964043%29.jpg)（xiquinhosilva，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)）、[仰视](https://commons.wikimedia.org/wiki/File:Yellow_Crane_Tower_%2810160488263%29.jpg)（Gary Todd from Xinzheng, China）、[背面](https://commons.wikimedia.org/wiki/File:%E8%83%9C%E5%83%8F%E5%AE%9D%E5%A1%94.jpg)（霧島聖，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）。按实拍补全半圈缺失的石栏。塔座和十三层相轮参考[佛塔与塔身图录](https://www.zgs.org.tw/ebook/book21/book21.pdf#page=108)，石雕以浅浮雕概括。
- **三楚一楼牌坊**　[正面](https://www.jiangyu.org/huang-he-lou/)、[西面斜视](https://wapbaike.baidu.com/tashuo/browse/content?id=3751d6bc3c8c5563b8d1cab6)、[东面俯视](https://commons.wikimedia.org/wiki/File:GrueJaune_03.JPG)（BluesyPete，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）、[匾额近照](https://commons.wikimedia.org/wiki/File:61490-Wuhan_%2849149977808%29.jpg)（xiquinhosilva，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)）。四柱三间，前额「三楚一樓」，后额「江山入畫」。用背面俯拍校对三开间，通宽与高度比约 1.83，绝对尺度取地图现有街坪并参考游客身高。石狮和描金纹饰按体块与线条概括。
- **瞰川亭、揽虹亭**　[门额](https://commons.wikimedia.org/wiki/File:61478-Wuhan_%2849150453716%29.jpg)（xiquinhosilva，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)）、[侧面](https://commons.wikimedia.org/wiki/File:Yellow_Crane_Tower_61416-Wuhan_%2849150676682%29.jpg)（xiquinhosilva，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)）、[俯视](https://commons.wikimedia.org/wiki/File:Wuhan_%2842339%29.jpg)（Rc1959，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[双亭与归鹤池](https://commons.wikimedia.org/wiki/File:61418-Wuhan_%2849149958468%29.jpg)（xiquinhosilva，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)）。[两亭方位](https://www.0270.cn/?id=3)。以同一组 Tripo 多视角模型校形，按正面与侧面实拍定两道檐的高差。南亭 `park_pavilion` 和北亭 `park_pavilion_north` 共用八角柱网，各有独立匾额。两亭的绝对高度和柱距为估算。
- **洪山宝塔与宝通禅寺**　[正面](https://commons.wikimedia.org/wiki/File:Wuhan_-_Hongshan_Pagoda_-_DSCF1400.JPG)（User:Vmenkov，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）、[雨中](https://commons.wikimedia.org/wiki/File:20240622_Hongshan_Pagoda_01.jpg)（Windmemories，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[侧面](https://commons.wikimedia.org/wiki/File:%E6%B4%AA%E5%B1%B1%E5%AE%9D%E5%A1%94_20260610_143652.jpg)（Auongkinghe，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[塔门](https://commons.wikimedia.org/wiki/File:Wuhan_-_Hongshan_Pagoda_-_DSCF1376.JPG)（User:Vmenkov，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）、[塔刹](https://commons.wikimedia.org/wiki/File:Wuhan_-_Hongshan_Pagoda_-_DSCF1406.JPG)（User:Vmenkov，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）、[出挑](https://commons.wikimedia.org/wiki/File:Wuhan_Hongshan_Baota_2012.11.21_11-36-21.jpg)（Zhangzhugang，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）。对照[七级八方和 44.1 米通高](https://hb.cri.cn/chinanews/20181212/f1a6d72d-a616-2525-83e6-b02628ddeef8.html)与[石檐、铁栏及塔基记录](https://blog.sina.com.cn/s/blog_62d7f2f20100kko4.html)。37.3 米一说为基宽，取周长解释与照片较合，估计对边 11.26 米。以台地为基面，校直倾斜原模，二层起四门逐层错位，分做腰檐和平座，补铸铜塔刹。寺院进深按沙盘压缩，随坡分三级。对照[山门](https://commons.wikimedia.org/wiki/File:Wuhan_Baotong_Si_2012.11.21_11-20-00.jpg)和[前殿](https://commons.wikimedia.org/wiki/File:Wuhan_Baotong_Si_2012.11.21_11-29-10.jpg)调整黄墙、蓝匾和两翼屋面。
- **古琴台**　[正面](https://commons.wikimedia.org/wiki/File:%E9%AB%98%E5%B1%B1%E6%B5%81%E6%B0%B4%E5%8E%85_20260521_133526.jpg)（Auongkinghe，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[廊柱与航拍](https://hanyang.hmltec.com/index.php?c=show&id=8)、[侧面](https://commons.wikimedia.org/wiki/File:Guqin_Platform,_Hubei,_China8.jpg)（Sherbet，[CC BY 2.5](https://creativecommons.org/licenses/by/2.5/)）、[抱厦匾联](https://commons.wikimedia.org/wiki/File:%E9%AB%98%E5%B1%B1%E6%B5%81%E6%B0%B4%E5%8E%85_20260521_13362.jpg)（Auongkinghe，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）。按[汉阳区资料](https://www.hanyang.gov.cn/mlhy/fjms/)重建单檐歇山顶与靠前独立起脊的抱厦。补全初模悬空的外柱和缺失的后坡，柱高、檐宽和进深由人物和屋面透视估计。[古琴台入口](https://commons.wikimedia.org/wiki/File:%E7%90%B4%E5%8F%B0%E5%85%A5%E5%8F%A3_20260521_135226.jpg)采用灰石方门、粉墙漏窗及两侧石狮。[琴台石栏](https://commons.wikimedia.org/wiki/File:%E7%90%B4%E5%8F%B0_20260521_13231.jpg)每边三格，按[约 20 平方米](https://zh.wikipedia.org/wiki/%E5%8F%A4%E7%90%B4%E8%87%BA)估为边长 4.5 米，浮雕仅作图案提示。庭院、碑廊和照壁位置适配月湖步道，未按整个园区测绘。
- **武大老斋舍**　[正面券门](https://commons.wikimedia.org/wiki/File:Wuhan_University_Dormitory_Gate.jpg)（谢宇杰，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[侧面](https://commons.wikimedia.org/wiki/File:Sakura_Area_in_Wuhan_University.jpg)（Doraemon.tvb，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）、[阶道反看](https://commons.wikimedia.org/wiki/File:Whu_old_dorm.JPG)（Howchou，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）、[山花](https://commons.wikimedia.org/wiki/File:Cherry_Blossom_in_Wuhan_University.jpg)（Zhangmoon618，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）、[窗扇与门框](https://news.whu.edu.cn/info/1002/46686.htm)、[换瓦现场](https://whwb.cjn.cn/html/2024-08/14/content_152973_1165318.htm)。对照[湖北省文旅厅的五十间、长近二百米及三排同顶记录](https://wlt.hubei.gov.cn/bmdt/ztzl/zshb/201912/t20191226_1799441.shtml)、[武汉大学建筑说明](https://news.whu.edu.cn/info/1002/46686.htm)。Tripo 只覆盖单一门楼和相邻墙体，用于对齐入口轴线和亭楼。按 198.4 米估算台基，在四栋斋舍间留三道百步梯，八处天井随坡错层。屋顶共用同一标高，楼层、门窗节距和踏步数量按照片估算。网页统一缩为工程尺寸的四分之一再作场景定位，保留樱道接点。
- **湖北省博物馆北馆**　[中轴](https://commons.wikimedia.org/wiki/File:Hubei_Provincial_Museum,_Wuhan_%2810154894416%29.jpg)（Gary Todd from Xinzheng, China）、[左侧](https://commons.wikimedia.org/wiki/File:Hubei_Provincial_Museum,_Wuhan_%2810154725164%29.jpg)（Gary Todd from Xinzheng, China）、[右侧](https://commons.wikimedia.org/wiki/File:Hubei_Provincial_Museum,_Wuhan_%2810154940553%29.jpg)（Gary Todd from Xinzheng, China）、[航拍与总平面图](https://www.sohu.com/a/196314876_656721)。前三张照片使用 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)。按[中南建筑设计院介绍](https://www.archcollege.com/37368.html)取综合陈列馆总高 39.87 米。Tripo 参考覆盖主馆和相接的侧楼。以两道高窗划开三层蓝灰琉璃瓦屋面，逐层重做石撑和檐口。两翼四座屋顶、连廊和内向门厅依据航拍重建。开间、进深、台阶数量及庭院铺装为估计，网页按 1/3 等比放置。
- **归元禅寺**　将[藏经阁正面](https://commons.wikimedia.org/wiki/File:%E5%BD%92%E5%85%83%E5%AF%BA%E8%97%8F%E7%BB%8F%E9%98%81.JPG)（Gisling，[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)）、[侧仰照](https://commons.wikimedia.org/wiki/File:%E6%AD%B8%E5%85%83%E7%A6%AA%E5%AF%BA%E8%97%8F%E7%B6%93%E9%96%A3_Library_of_Guiyuan_Chan_Temple_-_panoramio.jpg)（lienyuan lee，[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)）送入 Tripo，按[正面近观](https://commons.wikimedia.org/wiki/File:Guiyuan_Temple,_Wuhan_%2810160061506%29.jpg)（Gary Todd from Xinzheng, China）、[山门背面](https://commons.wikimedia.org/wiki/File:Guiyuan_temple_Wuhan1.jpg)（gugganij，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）、[韦驮殿](https://commons.wikimedia.org/wiki/File:%E6%AD%A6%E6%B1%89%E5%BD%92%E5%85%83%E7%A6%85%E5%AF%BA.JPG)（Gisling，[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)）、[罗汉堂](https://commons.wikimedia.org/wiki/File:BudHall-wide-sight.jpg)（王悠，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）与[正面山门及殿前实拍](https://www.hichinaguide.com/zh/wuhan/guiyuan-temple/)复核。原模两侧残缺，依据[藏经阁正面](https://www.fjdh.cn/ffzt/fjhy/ahsy2012/10/093444187436.html)重建两层五开间、层叠金瓦与蓝底竖匾。约 20 米取自[历史记载](https://www.fjdh.cn/ffzt/fjhy/ahsy2013/11/075529311023.html)，现阁高度为估计。其余殿堂在 Blender 中按[省志布局](https://www.fjdh.cn/wumin/2010/09/094710127885.html)校形，保留[罗汉堂田字形四口天井](https://www.guiyuanchansi.com.cn/bencandy.php?fid=88&id=957)，区分中院[放生池](https://www.qlqljtm.com/news_7/15713.html)与北院翠微古池。网页取 1/2 等比，院间距、园林与配殿简化，范围为前区三院。
- **铁门关**　取[多方向关体与关楼实拍](https://you.ctrip.com/sight/wuhan145/89908.html)及[晴川阁管理处的形制和高度记录](https://www.qcgmuseum.com/view/124.html)，通高 26 米，[城台约 15 米，关楼约 11 米](https://www.renwenyishu.com/node/3432)。原模两侧券洞粘连，右侧混入树影。按主券和城楼中线套合，重建三条贯通的券道、前凸城台、两翼四扇拱窗、八角窗和重檐歇山。门额题「鐵門關」，上层木匾仅按笔画摹形。宽度、进深与券洞净高取实拍比例。管理处另记主拱高 15 米，未区分关体与拱洞净空。模型依正面照片把中券净空估为约 10.5 米，此处有不确定性。地图沿用驳岸位置，按单体等比抵消石台的非均匀缩放，真实洗马长街在此缩绘为沿台石径。展厅以[武汉市民政局记录的晴川阁高度](https://mzj.wuhan.gov.cn/mzdt_912/mzyw/202612/t20261214_2893717.shtml)为参照，将石台面以上 17.5 米的主阁与 26 米的铁门关按同一缩尺并排陈列，间距仅为观览留白。图录从晴川阁点「看铁门关」进入。重建时用 `--only qc,tiemen` 更新两张全貌和铁门关细节，导出分层工程时传 `tiemen`。
- **鹦鹉洲长江大桥**　以 Tripo Studio H3.5 无贴图多视图分「主塔」「缆索与风嘴边梁」「三塔四跨全桥」三组生成参考体块，并在 Blender 5.2 中按实拍与公开跨径重建（`tools/blender/suspension.py`、`yingwuzhou_study.py`）。参考包括[汉阳文旅正轴实拍](https://hanyang.hmltec.com/index.php?c=show&id=227)、[中塔纵向人字腿侧视](https://commons.wikimedia.org/wiki/File:Yellow_Crane_Tower,_Wuhan,_China1.jpg)（Meraj Chhaya，[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)）、[上横梁浮字与梁底斜拍](https://commons.wikimedia.org/wiki/File:Yingwuzhou_Bridge.JPG)（Howchou，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）、[全景与斜面风嘴](https://commons.wikimedia.org/wiki/File:Yingwuzhou_Yangtze_River_Bridge1.JPG)（Glabb，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）、[两江夜色剪影](https://commons.wikimedia.org/wiki/File:%E6%B1%89%E9%98%B3%E4%B8%8E%E6%AD%A6%E6%98%8C_%E9%81%A5%E6%9C%9B%E6%AD%A6%E6%B1%89%E9%95%BF%E6%B1%9F%E5%A4%A7%E6%A1%A5%E4%B8%8E%E9%B9%A6%E9%B9%89%E6%B4%B2%E9%95%BF%E6%B1%9F%E5%A4%A7%E6%A1%A5_01.jpg)（Liuxingy，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）、[航拍轴向俯视](https://hbj.wuhan.gov.cn/hjsj/ztzl/mryt/2026mryt/202601/t20260112_2709617.html)及[索夹双吊杆特写](https://news.cjn.cn/hbpd_19912/wh_19927/202307/t4636080.htm)。校正两项关键形制：上横梁改为实拍繁体「鸚鵡洲長江大橋」，主梁改为开口 Π 形钢-混结合梁加外侧斜面风嘴；网页端启用共享网格实例化与近景分级，并保持地图岸线引道锚点不变。局部杆件截面、钢混交界绝对标高与施工塔吊以外的细部由透视估计，不能替代测绘。
- **黄鹤归来铜雕**　黄鹤楼西区归鹤池雕塑（刘政德、李正文 1982 年创作，1985 年落成，通高 5.1 米）。以[正面实拍](https://commons.wikimedia.org/wiki/File:Yellow_Crane_Tower_Park_-_crane,_snake,_and_tortoise_-_P1040890.JPG)与[湖北省博物馆同构藏品斜视](https://commons.wikimedia.org/wiki/File:VM_4743_Hubei_Provincial_Museum_-_turtle,_snake,_and_cranes.jpg)（User:Vmenkov，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）及[《黄鹤楼设计纪事》图 4-1-17、4-1-18](https://hhl.cnkgraph.com/Picture/%E9%BB%84%E9%B9%A4%E6%A5%BC%E8%AE%BE%E8%AE%A1%E7%BA%AA%E4%BA%8B)作为 Tripo Studio H3.5 四向多视图输入，在 Blender 5.2 中重建为闭合流形网格（`tools/blender/park_cranes.py`）。对照实拍修正原代码双鹤镜像，还原高鹤居南右足前屈踏于昂首蛇首、伏蛇于龟背呈 S 形交叉盘环，以及矩形铜座嵌入湖石的层次。

## 武汉长江大桥与鹦鹉洲长江大桥细部

武汉长江大桥下层有两线铁路，线路中心相距 4.10 米。两根钢轨之间按内侧工作边留足 1.435 米。精模将轨头宽度简化为 83 毫米，地图远景为便于辨识加宽到 140 毫米，两者均按轨头宽度反推各自的钢轨中心位置。[国家铁路局《铁路技术管理规程》第 40 条](https://www.nra.gov.cn/xxgk/gkml/ztjg/gfzd/bmgz/202206/t20220624_327439.shtml) · [《中华人民共和国铁路法》第 38 条](https://www.nra.gov.cn/jglz/ysjg/fgys/202105/t20210519_198790.shtml)

选中这两座桥中的一座，在「建筑图录」点「看桥名」可看 Blender 细部渲染。「在地图中看桥名」会将镜头带到三维模型的题字前。再次点底栏的桥名可回到全桥视角。「看铸铁栏花」和「看主缆与吊杆」分别对准桥面栏板和索梁接头，点「在地图中看构件」可在实景模型上转动视角。两桥题字取霞鹜文楷简体字形转成立体网格。[字体与许可](wenkai-license.txt)

近景细部依照各处的使用方式处理。江汉关柱廊前的台阶有短翼墙，汉口水塔的花岗岩塔基保留分块石缝，宝通寺门前是一对石狮，古琴台院门以内可辨券石、门槛与石界。鹦鹉洲桥的扶索安装在两段主跨主缆上。小构件的断面随地图缩放作了简化。[武汉出版社水塔史料](https://www.whcbs.com/Upload/BookReadFile/202002/815f04fc613b45f399c1d43f7777afc5/ops/chapter071.html) · [宝通寺石狮](https://www.whcbs.com/Upload/BookReadFile/202004/374488c7148346979e2dc3d58c563eb5/ops/chapter007.html) · [鹦鹉洲大桥巡检实景](https://news.cjn.cn/hbpd_19912/wh_19927/202307/t4636080.htm)

## 黄鹤楼公园西区

西侧镜头沿上山顺序收入胜像宝塔、三楚一楼牌坊、归鹤池和黄鹤楼。下院接山脚街道，穿过牌坊后拾级至池院，绕过池岸，从上院北口接入登楼石阶。南侧瞰川亭与北侧揽虹亭隔池相望，均为八角重檐、朱柱黄瓦，树丛和山坡延续到园外。院落顺序、牌坊正背题字和龟蛇托双鹤的组合取自园史照片与西区平面图。种植按照片概括，院落间距按地图地形调整。[《黄鹤楼设计纪事》西区平面与实景照片](https://hhl.cnkgraph.com/Picture/%E9%BB%84%E9%B9%A4%E6%A5%BC%E8%AE%BE%E8%AE%A1%E7%BA%AA%E4%BA%8B) · [武汉市园林和林业局公园资料](https://ylj.wuhan.gov.cn/zwgk/zwxxgkzl_12298/jggk_12304/xsdwszjzz_12308/202001/t20200110_726398.shtml)

胜像宝塔按圆台、三层十字折角须弥座、覆钵塔身和塔刹分件，取座宽 5.68 米、通高 9.36 米。外围石栏按照片另计。铜鹤、龟蛇、牌坊题字、池岸和水面在 Blender 中均可分别选择。网页「黄鹤楼」保留整个片区的镜头，「建筑图录」可轮看主楼四面匾额。点「看胜像宝塔」可接着查看牌坊、双亭、归鹤池铜鹤及龟蛇底座。[武汉出版社胜像宝塔资料](https://www.whcbs.com/Upload/BookReadFile/202004/6b12d252be024801b0a9a083ae91f393.pdf)

西门石坪向北接山脚土径，土径通向武昌街区。池院下方以两组低灌丛承接台缘和山坡，西门的一株乔木收小树冠，让出入口。网页和两份 Blender 工程共用场地坐标。红楼位于画面东南侧，本片区游线从北侧石阶抵达黄鹤楼。

## 黄鹤楼公园东区

[武汉市公布的游线](https://3g.wuhan.gov.cn/sy/whyw/202501/t20250125_2526131.shtml)由岳飞广场经四季牌坊、白云阁和千禧吉祥钟，通往黄鹤楼。山脊东端和西区在同一套 Blender 坐标中衔接。地图放大了地形和园内景物，调整石阶、亭台之间的距离以保留游路和视线。场景中的朝向、相对位置与米制单体模型的几何尺寸应分别看待。

- **千禧吉祥钟**　用[主楼俯视](https://commons.wikimedia.org/wiki/File:Yellow_Crane_Tower_Bell_Wuhan.JPG)（gugganij，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）和[东侧斜视](https://commons.wikimedia.org/wiki/File:Yellow_Crane_Tower_%2810160077894%29.jpg)（Gary Todd，CC0）核对梁架，按[钟架高 11 米的记载](https://www.nbdnews.cn/08/10/54/29518.html)控制总高，台阶另计。柱距估为 8 米。根据[钟身照片](https://commons.wikimedia.org/wiki/File:千禧钟_20240608.jpg)重做双龙钮、十块铸饰区和波纹裙边，细字用铸纹提示。
- **四季牌坊**　[公园形制与实拍](https://www.sohu.com/a/743943348_100097375)、[四坊正反面](https://www.meipian.cn/3uhvj84l)、[《武汉文史资料》题额辨析](https://www.whzx.gov.cn/zxzl/wsl/whwszl/202407/P020240712324504922948.pdf#page=53)、[春坊位置](https://www.openstreetmap.org/way/1490035665)。自西向东分设春、夏、秋、冬。按宽约 7 米、高约 8 米校形，分别做鹤舞、鹤翔、鹤鸣、鹤栖画壁。夏坊西面采用「荷風送香」，冬坊还原柱脚直收。斗栱排布、出挑和雕刻取实拍近似。
- **岳飞广场**　依[长江日报](https://news.cjn.cn/whpd/yw_19947/202301/t4440692.htm)、[正面](https://commons.wikimedia.org/wiki/File:2020-01-02.China.Wuhan.P1720628.Yuefei_Statue_in_Yellow_Crane_Park.黃鶴樓公園岳飛像.jpg)、[背侧航拍](https://hb.ifeng.com/c/8N2vD9HKRfj)和[刻字与骑兵浮雕](https://m.zol.com.cn/dcbbs/d34050_15749.html)核对。人马连同 2 米石座通高 8 米。青石墙以 25.6 米为弧长，曲率、骑兵层次、背面和末段分栏依图估计。用霞鹜文楷直排[《满江红·登黄鹤楼有感》](https://zh.wikisource.org/w/index.php?title=滿江紅_%28登黃鶴樓有感%29&oldid=2554879)的 93 字正文，精修版将每笔嵌进弧形石墙。原碑书法与局部刀刻从简。

## 桥身与匾额检查

旧版武汉长江大桥工程里有八对沿桥向重合的分段端盖，桥头窗框留下 240 条开放边，70 段车道线脱离路面，两端桥台与下部钢件之间也有可量出的间隙。重建了连续的坡道、带厚度的窗框和端部支承。为适配地图上的龟山坡脚，汉阳引桥在桥头堡外以弯道绕山，桥面、步道、护栏和钢轨沿同一走向。独立模型和地图沿用各自的尺度与细节层次。两座桥均检查了构件边界、壳体方向，以及网页 1/128 单位坐标网格上的重合三角形和零面积三角形。回归测试直接读取交付给网页的索引与坐标。

黄鹤楼的黑漆匾板、金线边框、浮雕字、款识、朱印和撑拱按顶层与底层分件，均可在 Blender 中选取。四面顶层匾各有一台近景相机，图录里的「细部」从西面开始依次翻到东、南、北面。顶层位置与传统读序按实景处理，笔画采用开源字形重绘，并在 `tools/fonts/glyphs.py` 中抽稀，再检查轮廓是否相交。对「鐵」「鶴」等字的相接笔端作微调，「攬」「寶」「煙」的内孔保留原轮廓，改从相邻点起笔，避免挤出时孔壁朝反方向。共核对 326 个字形。

## 两桥之间的街道

从武汉长江大桥出发，可沿汉阳街道到鹦鹉洲长江大桥，再从武昌街区回到蛇山脚。武汉长江大桥的机动车道在两岸展平后接入城市道路，汉阳一侧绕过归元寺。鹦鹉洲两岸的人行道伴随引道落地，斑马线位于街口，桥头的小巷绕过沿街房舍接回内街。

武汉长江大桥按武珞路、龟山南路的方向衔接，鹦鹉洲大桥参考汉阳马鹦路至武昌复兴路的线路关系。桥间街道的转弯、里巷和屋舍间距按这张水墨地图的比例取舍。[武汉市公安局交通通告](https://gaj.wuhan.gov.cn/zwgk_12/zcfg/tzgg/202601/t20260115_2712143.html) · [武汉市发改委鹦鹉洲长江大桥工程介绍](https://fgw.wuhan.gov.cn/xwzx/fgyw/202001/t20200115_858366.html)

## 初版画面审查记录（2026-12-25）

GPT-6.2 Astra 核对了游览入口、资产边界和验收视角。GPT-6.2 Sol 依据实景分组制作单体，并在 Blender 中检查构件。Gemini 4 Neon High 先看了旧版截图，再实际查看十五景总览、两张建筑特写、桌面入口与黄鹤楼视角，以及手机匾额图录。它从右向左读出了「黃鶴樓」，在所审画面中未提出必须修复的视觉问题。

根据审查意见，手机的横幅特写随原图比例收紧，桌面导航与题诗增加了局部宣纸底衬。Neon 复看了修改后的手机与桌面截图，确认匾额上下留白已经解决，主导航与正文对比度足够。分区小字与题诗末行遇到深色背景时仍偏淡。

本轮地形复审对照了网页和 Blender 的蛇山近景。武昌高层向内陆退让后，黄鹤楼的宝顶与楼群轮廓分开。按 Neon 对手机入口的复审意见，竖屏总览中的次级标牌避让黄鹤楼，横向景点栏在可继续滑动的一侧显示渐隐。终稿同时复查了武大三拱的入口视线和两岸引桥的接坡关系。

听涛景区的两座小桥经石质登陆台接入同一条岸侧步道，步道两端汇入东湖绿道。复查使用网页和 Blender 工程里的实际几何，沿两个桥台的中心与两侧共采样 457 点，最小净空为 0.015 个场景单位。省博北馆前庭按入口中轴和左右两条线检查，黄鹤楼沿两侧山肩设置 73 级与 69 级石阶。

手机大桥以斜侧面同时收入两岸桥头，上层公路与下方桁架可辨。Neon 复审时，竖屏远景里的铁路桥面仍容易与桁架下弦重合。桥上钢轨、轨枕和下层道床可以在独立模型中近看。晴川阁与铁门关现在落在同一段石驳岸上，门前十级石阶下接江岸。晴川阁近景避开重叠在立面上的河名，手机电视塔近景也让出基座上的标牌。武昌街区边缘以低层房舍、曲线街道和树列接向省博与珞珈山，东湖外围保留较大的画面留白。
