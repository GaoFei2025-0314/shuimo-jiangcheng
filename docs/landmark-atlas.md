# 水墨武汉建筑图录

地图中十五个景点各有一份可编辑的 Blender 工程、一个实时网格和一张相机渲染。「建筑图录」可切换景点、查看细部并返回对应地图位置。源文件在 `tools/blender/`，工程和原尺寸 PNG 在 `output/architecture/`，文件名使用下表的景点键。

模型根据实景照片概括外观。地图保持原有的水平地理投影，并放大竖向尺度。园林庭院和附属设备为阅读取舍了间距，钟面、窗格、甲板和陈设表达的是可识别的构造特征。

| 景点 | 景点键 | 建模依据与可看的构件 |
| --- | --- | --- |
| 黄鹤楼 | tower | 五层主体、飞檐，四面凸廊各有抬高的檐口和带鱼尾脊饰的正脊，六十翘角立琉璃鱼尾翅角，檐下挂滴水，顶上为方形鼓座、小攒尖顶与葫芦宝顶；上下两层四面共八块黑漆金字匾：顶层西「黃鶴樓」、东「楚天極目」、南「南維高拱」、北「北斗平臨」，底层西「氣吞雲夢」、东「簾捲乾坤」、南「勢連衡嶽」、北「雲橫九派」。匾文由右向左读，顶层匾带双金线边框、款识、朱印和两侧雕花撑拱，底层入口两柱挂楹联（以金色字块表现）。字形用霞鹜文楷 TC 转为有厚度的网格，不摹写原匾书法。北面匾另有「斗極平臨」的记载，此处取多数资料的写法。[武昌区主楼介绍](https://www.wuchang.gov.cn/sghjjrfwz/bjww/202307/t20230704_2226374.html)、[黄鹤楼设计者访谈](https://www.thepaper.cn/newsDetail_forward_15258519)、[匾额实景照片](https://p5.itc.cn/q_70/images03/20220519/e7990fd583d543d0af516484e2458d81.jpeg)、[维基共享资源实拍](https://commons.wikimedia.org/wiki/Category:Yellow_Crane_Tower_(1985))、[四面匾额](https://www.meipian.cn/4in4w8e9)、[字形许可](wenkai-license.txt) |
| 武汉长江大桥 | bridge | 九孔八墩、上下层公铁桥面、灰色菱格钢桁梁（竖杆加跨两节间的斜杆）及横撑、圆端形花岗岩桥墩与墩帽、墩顶支座、灰石桥头堡的铜窗和莲瓣窗台。桥面按实拍抬高到桁梁离水约一个桁高。主桥栏杆为葫芦立柱，铸铁栏花取鱼戏莲荷、喜鹊登枝、鹿与梅花三种题材，按沙盘尺度重绘；两岸桥头立五头灯。桥头堡朝岸一面嵌竖排石刻「長江大橋」及落款「一九五七年十月」，按实物排布，字形以开源字体重绘。[维基共享资源实拍](https://commons.wikimedia.org/wiki/File:Wuhan_Yangtze_River_Bridge_Inscription.JPG)、[武汉市修缮实景](https://www.wuhan.gov.cn/sy/whyw/202212/t20221212_2114209.shtml)、[中国中铁桥梁史料](https://www.crecg.com/web/qywh90/10196760/2025032717322687127/index.html)、[武汉市政府栏花图文](https://www.wuhan.gov.cn/sy/tswh/202412/t20241211_2496369.shtml) |
| 鹦鹉洲长江大桥 | yingwuzhou | 三塔四跨悬索桥，橙色主塔、纵向人字中塔、中塔钢混交界与塔冠索鞍。索夹下的双吊杆经锚套和耳板接入边梁。上横梁以暖白浮字表现「鹦鹉洲长江大桥」。[桥名与桥塔实景](https://hanyang.hmltec.com/index.php?c=show&id=227)、[中国中铁中塔结构资料](https://www.crecg.com/web/xwzx61/zfgsdt39/2025021110084953628/index.html)、[湖北日报实景](https://hbrbapp.hubeidaily.net/rmtShare/appPhoto/2021-11/33e415ee-4d4f-46fb-9154-b5e471e5f5f3.jpg) |
| 龟山电视塔 | tv | 混凝土塔筒、环状塔楼、天线与发射设备。[武汉生态环境局实景](https://hbj.wuhan.gov.cn/hjsj/ztzl/mryt/2025mryt/202503/t20250328_2558830.html) |
| 江汉关 | customs | 临江石柱廊、四向钟面、敞开的钟亭和浅顶。[武汉市政府建筑实景与博物馆访谈](https://3g.wuhan.gov.cn/sy/kwh/202401/t20240122_2347703.shtml) |
| 武汉大学老斋舍 | wuda | 四栋斋舍、三座券门、八处天井、红色窗扇和绿琉璃瓦亭楼。[武汉大学建筑史料](https://news.whu.edu.cn/info/1002/46686.htm)、[长江日报实景](https://news.cjn.cn/whpd/ttxw_19945/202408/t4968226.htm) |
| 汉口水塔 | watertower | 八角砖体、雉堞、偏置的高出屋面的楼梯塔。[武汉市水务局史料](https://swj.wuhan.gov.cn/tzdt/gzdt/202609/t20260902_2842003.html)、[湖北日报实景](https://m.cnhubei.com/content/2021-12/03/content_14295613.html) |
| 湖北省博物馆 | museum | 北馆呈品字形，综合陈列馆三重蓝灰屋面向上收分，左右四组屋面在内院相对。[武汉文明网航拍](https://hbwh.wenming.cn/zt2025/wcnrxwhdcs/sxdd/202509/t20250924_9034770.html)、[湖北省住建厅建筑档案](https://zjt.hubei.gov.cn/bmdt/ztzl/hbcjda/gzdt_7471/201910/t20191028_80086.shtml) |
| 红楼 | honglou | 湖北谘议局旧址主楼面阔 73 米，进深 42 米。每层中廊两侧各有七开间，三角山花下悬「鄂軍都督府」，后方两院敞开。图录可切换门廊和背面俯视。[荆楚网建筑尺度](https://www.cnhubei.com/xwzt/2012/hbwh/whhbzs/jcls/201209/t2220417.shtml)、[辛亥革命博物院](https://www.1911museum.cn/view_2910.html) |
| 东湖行吟阁 | lake | 从岛上步道到四角攒尖的宝顶高 22.5 米，前后穿堂通透。屈原像高 3.6 米，连基座高 6.8 米。图录可近看竖匾、门联与雕像。地图保留东湖全景，并可定位到行吟阁。[东湖风景区管委会](https://www.whdonghu.gov.cn/xwzx_6309/dhyw/202006/t20200629_1386587.shtml)、[OSM 建筑轮廓](https://www.openstreetmap.org/way/126869184) |
| 晴川阁 | qc | 江岸石台、双重灰瓦飞檐。铁门关以独立模型 `tiemen` 随晴川阁展示。[汉阳区政府实景](https://www.hanyang.gov.cn/xwdt_38/hyyw/202309/t20230914_2263603.shtml) |
| 磨山楚天台 | chutian | 层台、橙色山花和屋顶铜凤，另建山下双凤标。[湖北日报实拍](https://news.hubeidaily.net/pc/707930.html)、[武汉市政府](https://www.wuhan.gov.cn/sy/whyw/202308/t20230814_2246453.shtml) |
| 洪山宝塔与宝通禅寺 | hongshan | 七级八角砖石塔，石檐、铁栏及铜刹。寺院黄墙青额，山门中高侧低。[武汉市文旅局实景](https://m.thepaper.cn/newsDetail_forward_25571447)、[历史照片](https://www.hpcbristol.sjtu.edu.cn/visual/GJ01-056) |
| 归元禅寺 | guiyuan | 山门内分三院。中院放生池两侧立钟鼓楼，北院为藏经阁与翠微古池，南院是田字形罗汉堂。[湖北省佛教协会](https://www.hbsfjxh.cn/article.html?id=6964742653959213056)、[武汉政协文史资料](https://www.whzx.gov.cn/zxzl/wsl/whwszl/202508/P020250801384624511936.pdf) |
| 古琴台 | qintai | 汉白玉方台、带抱厦的歇山主殿、石框方门与碑廊。重绘「高山流水」「古琴臺」「琴臺」和「印心石屋」。[汉阳区政府建筑介绍](https://www.hanyang.gov.cn/mlhy/fjms/202509/t20250923_2651436.shtml)、[汉阳区政府实景](https://www.hanyang.gov.cn/xwdt_38/hyyw/202304/t20230423_2190289.shtml) |

## 多视角校形

对下列建筑，用不同方位的实拍生成 Tripo 体块，在 Blender 中按同一方向、基面和尺度叠合。对照照片重做可编辑的构件，优先保留开间、通透空间和檐线。公开尺寸用于定标，未标尺寸由照片估计。三维展厅和地图使用简化网格，建筑图录展示细部。题字采用[霞鹜文楷](wenkai-license.txt)重绘。

`output/architecture/` 在本机保留参考照片裁片、`*-multiview.glb` 原模、`*-study.blend` 分层工程和 `*-refined.glb` 精修模型。原模在隐藏的参考集合里。发布文件仅使用自建几何和渲染。重建以红楼为例，在项目根目录执行以下命令。没有本地原模时仍能重建建筑。

```sh
blender -b --factory-startup --python-exit-code 1 --python tools/blender/build.py -- --only honglou
blender -b --factory-startup --python-exit-code 1 --python tools/blender/study_export.py -- honglou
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

## 桥梁细部

选中任一座桥，在「建筑图录」点「看桥名」可看 Blender 细部渲染。「在地图中看桥名」会将镜头带到实际三维模型的题字前；再次点底栏的桥名可回到全桥视角。「看铸铁栏花」和「看主缆与吊杆」分别对准桥面栏板和索梁接头，点「在地图中看构件」可在实景模型上转动视角。两桥题字取霞鹜文楷简体字形转成立体网格。[字体与许可](wenkai-license.txt)

近景细部依照各处的使用方式处理。江汉关柱廊前的台阶有短翼墙，汉口水塔的花岗岩塔基保留分块石缝，宝通寺门前是一对石狮，古琴台院门以内可辨券石、门槛与石界。鹦鹉洲桥的扶索安装在两段主跨主缆上。小构件的断面随地图缩放作了简化。[武汉出版社水塔史料](https://www.whcbs.com/Upload/BookReadFile/202002/815f04fc613b45f399c1d43f7777afc5/ops/chapter071.html) · [宝通寺石狮](https://www.whcbs.com/Upload/BookReadFile/202004/374488c7148346979e2dc3d58c563eb5/ops/chapter007.html) · [鹦鹉洲大桥巡检实景](https://news.cjn.cn/hbpd_19912/wh_19927/202307/t4636080.htm)

## 黄鹤楼公园西区

西侧镜头沿上山顺序收入胜像宝塔、三楚一楼牌坊、归鹤池和黄鹤楼。下院接山脚街道，穿过牌坊后拾级至池院，绕过池岸，从上院北口接入登楼石阶。南侧瞰川亭与北侧揽虹亭隔池相望，均为八角重檐、朱柱黄瓦，树丛和山坡延续到园外。院落顺序、牌坊正背题字和龟蛇托双鹤的组合取自园史照片与西区平面图。种植按照片概括，院落间距按地图地形调整。[《黄鹤楼设计纪事》西区平面与实景照片](https://hhl.cnkgraph.com/Picture/%E9%BB%84%E9%B9%A4%E6%A5%BC%E8%AE%BE%E8%AE%A1%E7%BA%AA%E4%BA%8B) · [武汉市园林和林业局公园资料](https://ylj.wuhan.gov.cn/zwgk/zwxxgkzl_12298/jggk_12304/xsdwszjzz_12308/202001/t20200110_726398.shtml)

胜像宝塔按圆台、三层十字折角须弥座、覆钵塔身和塔刹分件，取座宽 5.68 米、通高 9.36 米。外围石栏按照片另计。铜鹤、龟蛇、牌坊题字、池岸和水面在 Blender 中均可分别选择。网页「黄鹤楼」保留整个片区的镜头，「建筑图录」可轮看主楼四面匾额，也可以点「看胜像宝塔」翻看西区建筑。[武汉出版社胜像宝塔资料](https://www.whcbs.com/Upload/BookReadFile/202004/6b12d252be024801b0a9a083ae91f393.pdf)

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
