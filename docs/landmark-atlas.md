# 水墨武汉建筑图录

地图中十五个景点各有一份可编辑的 Blender 工程、一个实时网格和一张相机渲染。「建筑图录」可切换景点、查看细部并返回对应地图位置。源文件在 `tools/blender/`，工程和原尺寸 PNG 在 `output/architecture/`，文件名使用下表的景点键。

模型根据实景照片概括外观。地图保持原有的水平地理投影，并放大竖向尺度。园林庭院和附属设备为阅读取舍了间距，钟面、窗格、甲板和陈设表达的是可识别的构造特征。

| 景点 | 景点键 | 建模依据与可看的构件 |
| --- | --- | --- |
| 黄鹤楼 | tower | 五层主体、飞檐，四面凸廊各有抬高的檐口和带鱼尾脊饰的正脊，六十翘角立琉璃鱼尾翅角，檐下挂滴水，顶上为方形鼓座、小攒尖顶与葫芦宝顶；上下两层四面共八块黑漆金字匾：顶层西「黃鶴樓」、东「楚天極目」、南「南維高拱」、北「北斗平臨」，底层西「氣吞雲夢」、东「簾捲乾坤」、南「勢連衡嶽」、北「雲橫九派」。匾文由右向左读，顶层匾带双金线边框、款识、朱印和两侧雕花撑拱，底层入口两柱挂楹联（以金色字块表现）。字形用霞鹜文楷 TC 转为有厚度的网格，不摹写原匾书法。北面匾另有「斗極平臨」的记载，此处取多数资料的写法。[武昌区主楼介绍](https://www.wuchang.gov.cn/sghjjrfwz/bjww/202307/t20230704_2226374.html)、[黄鹤楼设计者访谈](https://www.thepaper.cn/newsDetail_forward_15258519)、[匾额实景照片](https://p5.itc.cn/q_70/images03/20220519/e7990fd583d543d0af516484e2458d81.jpeg)、[维基共享资源实拍](https://commons.wikimedia.org/wiki/Category:Yellow_Crane_Tower_(1985))、[四面匾额](https://www.meipian.cn/4in4w8e9)、[字形许可](wenkai-license.txt) |
| 武汉长江大桥 | bridge | 九孔八墩、上下层公铁桥面、灰色菱格钢桁梁（竖杆加跨两节间的斜杆）及横撑、圆端形花岗岩桥墩与墩帽、墩顶支座、灰石桥头堡的铜窗和莲瓣窗台。桥面按实拍抬高到桁梁离水约一个桁高。主桥栏杆为葫芦立柱，铸铁栏花取鱼戏莲荷、喜鹊登枝、鹿与梅花三种题材，按沙盘尺度重绘；两岸桥头立五头灯。桥头堡朝岸一面嵌竖排石刻「長江大橋」及落款「一九五七年十月」，按实物排布，字形以开源字体重绘。[维基共享资源实拍](https://commons.wikimedia.org/wiki/File:Wuhan_Yangtze_River_Bridge_Inscription.JPG)、[武汉市修缮实景](https://www.wuhan.gov.cn/sy/whyw/202212/t20221212_2114209.shtml)、[中国中铁桥梁史料](https://www.crecg.com/web/qywh90/10196760/2025032717322687127/index.html)、[武汉市政府栏花图文](https://www.wuhan.gov.cn/sy/tswh/202412/t20241211_2496369.shtml) |
| 鹦鹉洲长江大桥 | yingwuzhou | 三塔四跨悬索桥，橙色主塔、纵向人字中塔、中塔钢混交界与塔冠索鞍。索夹下的双吊杆经锚套和耳板接入边梁。上横梁以暖白浮字表现「鹦鹉洲长江大桥」。[桥名与桥塔实景](https://hanyang.hmltec.com/index.php?c=show&id=227)、[中国中铁中塔结构资料](https://www.crecg.com/web/xwzx61/zfgsdt39/2025021110084953628/index.html)、[湖北日报实景](https://hbrbapp.hubeidaily.net/rmtShare/appPhoto/2021-11/33e415ee-4d4f-46fb-9154-b5e471e5f5f3.jpg) |
| 龟山电视塔 | tv | 混凝土塔筒、环状塔楼、天线与发射设备。[武汉生态环境局实景](https://hbj.wuhan.gov.cn/hjsj/ztzl/mryt/2025mryt/202503/t20250328_2558830.html) |
| 江汉关 | customs | 八柱正廊、拱门、繁体题额、四面青色表盘与八角钟亭。[武汉市政府建筑实景与博物馆访谈](https://3g.wuhan.gov.cn/sy/kwh/202401/t20240122_2347703.shtml) |
| 武汉大学老斋舍 | wuda | 坡地上的四栋宿舍、三处拱门阶道和可通行的屋顶平台。[武汉大学建筑史料](https://news.whu.edu.cn/info/1002/46686.htm)、[长江日报实景](https://news.cjn.cn/whpd/ttxw_19945/202408/t4968226.htm) |
| 汉口水塔 | watertower | 八角砖体、雉堞、偏置的高出屋面的楼梯塔。[武汉市水务局史料](https://swj.wuhan.gov.cn/tzdt/gzdt/202609/t20260902_2842003.html)、[湖北日报实景](https://m.cnhubei.com/content/2021-12/03/content_14295613.html) |
| 湖北省博物馆 | museum | 北区一主两翼的馆舍，分别处理高台、台阶、深檐和相接的院落。[武汉文明网航拍](https://hbwh.wenming.cn/zt2025/wcnrxwhdcs/sxdd/202509/t20250924_9034770.html)、[湖北省住建厅建筑档案](https://zjt.hubei.gov.cn/bmdt/ztzl/hbcjda/gzdt_7471/201910/t20191028_80086.shtml) |
| 红楼 | honglou | 湖北谘议局旧址的红砖双层拱廊、三角山花和后方方形顶亭。[辛亥革命博物院](https://www.1911museum.cn/view_2910.html) |
| 东湖行吟阁 | lake | 听涛湖畔的三重攒尖顶楼阁、屈原像、荷风桥与临水码头。地图保留东湖全景，并可定位到行吟阁。[东湖风景区管委会](https://www.whdonghu.gov.cn/xwzx_6309/dhyw/202006/t20200629_1386587.shtml)、[OSM 建筑轮廓](https://www.openstreetmap.org/way/126869184) |
| 晴川阁 | qc | 江岸石台、双重灰瓦飞檐和铁门关拱券、关楼。[汉阳区政府实景](https://www.hanyang.gov.cn/xwdt_38/hyyw/202309/t20230914_2263603.shtml) |
| 磨山楚天台 | chutian | 层台、橙色山花和屋顶铜凤，另建山下双凤标。[湖北日报实拍](https://news.hubeidaily.net/pc/707930.html)、[武汉市政府](https://www.wuhan.gov.cn/sy/whyw/202308/t20230814_2246453.shtml) |
| 洪山宝塔与宝通禅寺 | hongshan | 七级八角塔身、逐层收分的砖檐与塔刹；寺院用黄墙朱柱。[武汉市文旅局实景](https://m.thepaper.cn/newsDetail_forward_25571447)、[历史照片](https://www.hpcbristol.sjtu.edu.cn/visual/GJ01-056) |
| 归元禅寺 | guiyuan | 翠微古池、藏经阁、大雄宝殿、钟鼓楼、田字平面的罗汉堂。[湖北省佛教协会](https://www.hbsfjxh.cn/article.html?id=6964742653959213056)、[武汉政协文史资料](https://www.whzx.gov.cn/zxzl/wsl/whwszl/202508/P020250801384624511936.pdf) |
| 古琴台 | qintai | 汉白玉方台、带抱厦的歇山主殿、单孔院门与碑廊。碑刻按石面轮廓表现。[汉阳区政府建筑介绍](https://www.hanyang.gov.cn/mlhy/fjms/202509/t20250923_2651436.shtml)、[汉阳区政府实景](https://www.hanyang.gov.cn/xwdt_38/hyyw/202304/t20230423_2190289.shtml) |

江汉关以[湖北日报记载的总高 45.85 米](https://news.hubeidaily.net/mobile/c_2588651.html)为旗杆顶标高。[地方文史资料](https://www.dxh.gov.cn/YXLKG_16692/wszl/202502/P020250501666807872023.pdf#page=60)另载通高 40.6 米、计入旗杆为 45.83 米。模型将 40.6 米用于钟亭顶栏，采用[荆楚网记载的 4 米钟面](https://www.cnhubei.com/xwzt/2012/hbwh/whhbzs/jcls/201209/t2220417.shtml)，[武汉市文旅局记载的八根大柱](https://wlj.wuhan.gov.cn/zwgk_27/zwdt/xydt/202305/t20230518_2202491.shtml)在入口两侧成对靠拢。题额「江漢關」按右起顺序用霞鹜文楷 TC 代写。楼体进深、钟楼退距、背面与石雕按实拍估算，地图沿用原地标高度，整体等比缩放。

建模时裁去实拍的部分背景，以三幅照片生成 Tripo HD 素模。入口和表盘在初模上有缺损，使用塔身截面作比例参考，在 Blender 中重新建模。重建网页只需运行 `tools/blender/build.py -- --only customs`，不调用 Tripo。本地留存 `customs-multiview.glb` 与 `customs-refined.glb`，本次交付的 `customs.blend` 另含默认隐藏的原模对照集合，脚本重建的工程不含该集合。

- 三向参考为 ScareCriterion12 的[正立面](https://commons.wikimedia.org/wiki/File:江汉关正立面2023.4.jpg)、[右前方斜看](https://commons.wikimedia.org/wiki/File:江汉关正立面侧向2023.4.jpg)（[CC0](https://creativecommons.org/publicdomain/zero/1.0/)），以及 Tigerlihao 的[左前方斜看](https://commons.wikimedia.org/wiki/File:江汉关大楼左侧.jpg)（[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）。
- 细部另参考 Howchou 的[正门柱廊](https://commons.wikimedia.org/wiki/File:The_Front_of_Hankou_Custom_House.jpg)（CC BY-SA 3.0）、DragonSamYU 的[钟楼仰视](https://commons.wikimedia.org/wiki/File:武汉江汉关博物馆_03.jpg)和红渡厨的[夜景灯光](https://commons.wikimedia.org/wiki/File:江汉关大楼夜景20201212.jpg)（[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)），以及长江日报任勇拍摄的[钟面细节](https://hb.ifeng.com/c/8NAwe8WMGIv)。

选中任一座桥，在「建筑图录」点「看桥名」可看 Blender 细部渲染。「在地图中看桥名」会将镜头带到实际三维模型的题字前；再次点底栏的桥名可回到全桥视角。「看铸铁栏花」和「看主缆与吊杆」分别对准桥面栏板和索梁接头，点「在地图中看构件」可在实景模型上转动视角。两桥题字取霞鹜文楷简体字形转成立体网格。[字体与许可](wenkai-license.txt)

近景细部依照各处的使用方式处理。江汉关柱廊前的台阶有短翼墙，汉口水塔的花岗岩塔基保留分块石缝，宝通寺门前是一对石狮，古琴台院门以内可辨券石、门槛与石界。鹦鹉洲桥的扶索安装在两段主跨主缆上。小构件的断面随地图缩放作了简化。[武汉出版社水塔史料](https://www.whcbs.com/Upload/BookReadFile/202002/815f04fc613b45f399c1d43f7777afc5/ops/chapter071.html) · [宝通寺石狮](https://www.whcbs.com/Upload/BookReadFile/202004/374488c7148346979e2dc3d58c563eb5/ops/chapter007.html) · [鹦鹉洲大桥巡检实景](https://news.cjn.cn/hbpd_19912/wh_19927/202307/t4636080.htm)

## 黄鹤楼公园西区

西侧镜头沿上山顺序收入胜像宝塔、三楚一楼牌坊、归鹤池和黄鹤楼。下院接山脚街道，穿过牌坊后拾级至池院，绕过池岸，从上院北口接入登楼石阶。两座低亭分居池院两侧，树丛和山坡延续到园外。院落顺序、牌坊正背题字和龟蛇托双鹤的组合取自园史照片与西区平面图。侧亭和种植按照片概括，院落间距按地图地形调整。[《黄鹤楼设计纪事》西区平面与实景照片](https://hhl.cnkgraph.com/Picture/%E9%BB%84%E9%B9%A4%E6%A5%BC%E8%AE%BE%E8%AE%A1%E7%BA%AA%E4%BA%8B) · [武汉市园林和林业局公园资料](https://ylj.wuhan.gov.cn/zwgk/zwxxgkzl_12298/jggk_12304/xsdwszjzz_12308/202001/t20200110_726398.shtml)

胜像宝塔按方形须弥座、覆钵塔身和塔刹分件，参考记载的底边 5.68 米和通高 9.36 米。铜鹤、龟蛇、牌坊题字、池岸和水面在 Blender 中均可分别选择。网页「黄鹤楼」保留整个片区的镜头，「建筑图录」仍可依次近看主楼顶层四面的匾额。[武汉出版社胜像宝塔资料](https://www.whcbs.com/Upload/BookReadFile/202004/6b12d252be024801b0a9a083ae91f393.pdf)

西门石坪向北接山脚土径，土径通向武昌街区。池院下方以两组低灌丛承接台缘和山坡，西门的一株乔木收小树冠，让出入口。网页和两份 Blender 工程共用场地坐标。红楼位于画面东南侧，本片区游线从北侧石阶抵达黄鹤楼。

## 桥身与匾额检查

旧版武汉长江大桥工程里有八对沿桥向重合的分段端盖，桥头窗框留下 240 条开放边，70 段车道线脱离路面，两端桥台与下部钢件之间也有可量出的间隙。重建了连续的坡道、带厚度的窗框和端部支承。为适配地图上的龟山坡脚，汉阳引桥在桥头堡外以弯道绕山，桥面、步道、护栏和钢轨沿同一走向。首桥现有 100,048 个三角形，鹦鹉洲桥有 72,108 个。两座桥均检查了构件边界、壳体方向，以及网页 1/128 单位坐标网格上的重合三角形和零面积三角形。回归测试直接读取交付给网页的索引与坐标。

黄鹤楼的黑漆匾板、金线边框、浮雕字、款识、朱印和撑拱按顶层与底层分件，均可在 Blender 中选取。四面顶层匾各有一台近景相机，图录里的「细部」从西面开始依次翻到东、南、北面。顶层位置与传统读序按实景处理，笔画采用开源字形重绘，并在 `tools/fonts/glyphs.py` 中抽稀，八块匾共增加约七千个三角形；凸廊屋顶、鱼尾翅角、滴水与顶部攒尖再增加约一万三千个，主楼合计 78,831 个，比改造前多 34.5%。

## 两桥之间的街道

从武汉长江大桥出发，可沿汉阳街道到鹦鹉洲长江大桥，再从武昌街区回到蛇山脚。武汉长江大桥的机动车道在两岸展平后接入城市道路，汉阳一侧绕过归元寺。鹦鹉洲两岸的人行道伴随引道落地，斑马线位于街口，桥头的小巷绕过沿街房舍接回内街。

武汉长江大桥按武珞路、龟山南路的方向衔接，鹦鹉洲大桥参考汉阳马鹦路至武昌复兴路的线路关系。桥间街道的转弯、里巷和屋舍间距按这张水墨地图的比例取舍。[武汉市公安局交通通告](https://gaj.wuhan.gov.cn/zwgk_12/zcfg/tzgg/202601/t20260115_2712143.html) · [武汉市发改委鹦鹉洲长江大桥工程介绍](https://fgw.wuhan.gov.cn/xwzx/fgyw/202001/t20200115_858366.html)

## 画面审查

GPT-6.2 Astra 核对了游览入口、资产边界和验收视角。GPT-6.2 Sol 依据实景分组制作单体，并在 Blender 中检查构件。Gemini 4 Neon High 先看了旧版截图，再实际查看十五景总览、两张建筑特写、桌面入口与黄鹤楼视角，以及手机匾额图录。它从右向左读出了「黃鶴樓」，在所审画面中未提出必须修复的视觉问题。

根据审查意见，手机的横幅特写随原图比例收紧，桌面导航与题诗增加了局部宣纸底衬。Neon 复看了修改后的手机与桌面截图，确认匾额上下留白已经解决，主导航与正文对比度足够。分区小字与题诗末行遇到深色背景时仍偏淡。

本轮地形复审对照了网页和 Blender 的蛇山近景。武昌高层向内陆退让后，黄鹤楼的宝顶与楼群轮廓分开。按 Neon 对手机入口的复审意见，竖屏总览中的次级标牌避让黄鹤楼，横向景点栏在可继续滑动的一侧显示渐隐。终稿同时复查了武大三拱的入口视线和两岸引桥的接坡关系。

听涛景区的两座小桥经石质登陆台接入同一条岸侧步道，步道两端汇入东湖绿道。复查使用网页和 Blender 工程里的实际几何，沿两个桥台的中心与两侧共采样 457 点，最小净空为 0.015 个场景单位。省博北馆前庭按入口中轴和左右两条线检查，黄鹤楼沿两侧山肩设置 73 级与 69 级石阶。

手机大桥以斜侧面同时收入两岸桥头，上层公路与下方桁架可辨。Neon 复审时，竖屏远景里的铁路桥面仍容易与桁架下弦重合。桥上钢轨、轨枕和下层道床可以在独立模型中近看。晴川阁与铁门关现在落在同一段石驳岸上，门前十级石阶下接江岸。晴川阁近景避开重叠在立面上的河名，手机电视塔近景也让出基座上的标牌。武昌街区边缘以低层房舍、曲线街道和树列接向省博与珞珈山，东湖外围保留较大的画面留白。
