  // 经纬度保留实地锚点。bearing 是模型正面（Blender -Y）自正北顺时针的角度。
  // scale 为每米对应的沙盘单位，shift 仅调整沙盘落位，展厅始终使用米制原模。
  const ATLAS_SITES = {
    gude: {
      title: '古德寺 · 圆通宝殿', mark: '古德寺', region: '汉口',
      point: [114.3026236, 30.6209221], bearing: 273.5, scale: 0.51,
      text: '九座塔从方形屋顶升起，中央一座最高。绕到侧面，能看到尖拱花窗外还有一圈敞廊。'
    },
    bagong: {
      title: '巴公房子', mark: '巴公房子', region: '汉口',
      point: [114.2944556, 30.588652], bearing: 39, scale: 0.162,
      text: '两座红砖楼沿街巷展开，圆弧转角上方是银灰色穹顶。抬高视角，能看见楼后的内院。'
    },
    dazhimen: {
      title: '大智门火车站旧址', mark: '大智门车站', region: '汉口',
      point: [114.291713, 30.596553], bearing: 133, scale: 0.32,
      text: '四座绿顶角塔夹着中央站钟。站钟与鹰饰下方，横匾上写着「京漢火車站」。'
    },
    hsbc: {
      title: '汉口汇丰银行旧址', mark: '汇丰银行', region: '汉口',
      point: [114.2940856, 30.5836341], bearing: 116, scale: 0.184, shift: [-2.7, -0.6],
      text: '十根爱奥尼式圆柱撑起临江长廊。中门和两侧入口，各有十五级石阶。'
    },
    yokohama: {
      title: '横滨正金银行汉口旧址', mark: '正金银行', region: '汉口',
      point: [114.2932256, 30.5821434], bearing: 116, scale: 0.2, shift: [4.9, 1.25],
      text: '临江立面的双柱转向南京路，绕过转角可以看到两侧不同的入口与石阶。'
    },
    pinghe: {
      title: '平和打包厂', mark: '平和打包厂', region: '汉口',
      point: [114.2923075, 30.5851451], bearing: 223, scale: 0.112, shift: [-9, -3],
      text: '从青岛路红砖券窗望向厂区，深处的车间靠天井采光，屋架的山尖沿窄巷排开。'
    },
    jianghanhotel: {
      title: '江汉饭店 · 旧貌', mark: '江汉饭店', region: '汉口',
      point: [114.2958722, 30.5937424], bearing: 125, scale: 0.235,
      text: '这里保留了江汉饭店在二〇一九年火灾前的模样。白色立柱夹着拱窗，深色铁皮屋顶呈覆斗形。'
    },
    hankouart: {
      title: '武汉美术馆 · 汉口馆', mark: '汉口美术馆', region: '汉口',
      point: [114.2875937, 30.5865771], bearing: 180, scale: 0.221, camera: [12, 35],
      text: '保华街的金城银行旧楼如今是美术馆。正面八柱分出七间，抬头还能看见「金城銀行」四字。'
    },
    whulib: {
      campus: true,
      title: '武大 · 老图书馆', mark: '武大老图书馆', region: '武昌',
      point: [114.3581605, 30.5425353], bearing: 167.45, scale: 0.275, shift: [-1, 0], terrace: 0.75,
      text: '登上樱顶，绿瓦大屋顶下是三间门廊。再从上方看，八角天窗落在工字形书库中央。'
    },
    whuadmin: {
      campus: true,
      title: '武大 · 行政楼', mark: '武大行政楼', region: '武昌',
      point: [114.3609161, 30.5397941], bearing: 354, scale: 0.214, shift: [5, -20], terrace: 0.75,
      text: '从操场望去，中央门厅和两翼长廊沿台地铺开，屋脊随楼身层层升高。'
    },
    whugate: {
      campus: true,
      title: '武大 · 老牌坊', mark: '武大老牌坊', region: '武昌',
      point: [114.3444348, 30.5307643], bearing: 232.4, scale: 0.62,
      text: '「國立武漢大學」横书在柱间。绕到背面，额枋上还刻着「文法理工農醫」。'
    },
    qiyimen: {
      title: '起义门', mark: '起义门', region: '武昌',
      point: [114.3019721, 30.5281416], bearing: 21, scale: 0.39,
      text: '老武昌城的中和门如今名叫起义门。砖砌门洞上方是出檐深远的城楼。'
    },
    xinhaisouth: {
      title: '辛亥革命博物院 · 南区', mark: '辛亥南馆', region: '武昌',
      point: [114.300274, 30.539341], bearing: 6, scale: 0.157,
      text: '沿首义广场中轴线从红楼往南，红色的折面悬在入口之上，中央豁口把视线引到馆内。'
    },
    hubeisouth: {
      title: '湖北省博物馆 · 南馆', mark: '省博南馆', region: '武昌',
      point: [114.360372, 30.563022], bearing: 152, scale: 0.172, shift: [0, 25],
      text: '南馆两侧的石墙向上外张，中央玻璃大厅嵌在其间。新老馆一上一下的轮廓，取意于青铜器簠。'
    },
    wuhanstation: {
      title: '武汉站', mark: '武汉站', region: '武昌',
      point: [114.418933, 30.60961], bearing: 254, scale: 0.112,
      text: '八片翼状屋盖围着中央大拱，两边站台沿铁路线伸出屋檐。换到高处，能看清翼端和股道的方向。'
    },
    greenland: {
      title: '武汉绿地中心', mark: '绿地中心', region: '武昌',
      point: [114.317329, 30.585796], bearing: 93, scale: 0.21, camera: [-43, 15],
      text: '三片幕墙沿塔身曲线收拢，在高处留出风槽。模型按建成的约四百七十五米塔高取形。'
    },
    qinart: {
      title: '武汉美术馆 · 琴台馆', mark: '琴台美术馆', region: '汉阳',
      point: [114.2484681, 30.5638618], bearing: 274, scale: 0.145, shift: [-6, -3],
      text: '月湖边的白色屋面像一道道等高线。栈道串起三处弧形露台，最小的圆洞是一方天井。'
    },
    qinopera: {
      title: '琴台大剧院', mark: '琴台大剧院', region: '汉阳',
      point: [114.2540173, 30.5633751], bearing: 100, scale: 0.123, shift: [0, -2],
      text: '月湖边，两翼屋面向外挑出，中间的舞台塔高高隆起。入口上方，一排青铜色的板片像琴键般错落。'
    },
    qinmusic: {
      title: '琴台音乐厅', mark: '琴台音乐厅', region: '汉阳',
      point: [114.2568481, 30.5629892], bearing: 280, scale: 0.124, shift: [9, 0],
      text: '音乐厅与大剧院隔着广场相望。顺着入口向两侧走，檐下的柱列和玻璃幕墙向后展开。'
    },
    zhangmuseum: {
      title: '张之洞与武汉博物馆', mark: '张之洞博物馆', region: '汉阳',
      point: [114.23743, 30.561896], bearing: 115, scale: 0.156, shift: [10, -1],
      text: '钢板包裹的展厅悬在老厂区上方，船首一端嵌着成排窄窗。'
    },
    ironworks: {
      title: '汉阳铁厂旧址 · 先导区', mark: '汉阳铁厂', region: '汉阳',
      point: [114.2367, 30.5623], bearing: 31, scale: 0.137, shift: [-4, -5],
      text: '临街的厂房换上十字花纹陶砖幕墙。玻璃连廊跨过庭院，通往一九六八年建成的制氧车间。'
    },
    hanyangworks: {
      title: '汉阳造 · 十七号厂房', mark: '汉阳造', region: '汉阳',
      point: [114.2642, 30.5581], bearing: 270, scale: 0.22, shift: [-2, -11],
      text: '西山墙门楣上挑出三米长的悬臂，梁头立着红砖和水泥塑成的马首。'
    },
    tanhualin: {
      title: '昙华林 · 瑞典教区旧址', mark: '昙华林', region: '武昌',
      point: [114.30476, 30.5551], bearing: 195, scale: 0.25, camera: [-44, 32],
      text: '穿过临街店屋，巷子顺着坡地抬高。券廊、砖楼和小院沿石阶分开，组成老教区的一角。'
    },
    yuji: {
      title: '禹稷行宫', mark: '禹稷行宫', region: '汉阳',
      point: [114.279696, 30.5586657], bearing: 192.6, scale: 0.385, shift: [-10.5, -27.9], camera: [24, 46],
      text: '宫门与大殿隔着天井相对，两条卷棚廊从旁边绕过去。檐下横匾题着「萬世蒙澤」。'
    },
    yubei: {
      title: '禹碑亭', mark: '禹碑亭', region: '汉阳',
      point: [114.2794141, 30.5586674], bearing: 98, scale: 0.61, shift: [-16.5, -26.7], camera: [122, 44],
      text: '晴川阁旁的方亭只有四根柱。石碑立在正中，绕过两侧石凳可以看到另一面的古篆。'
    },
    baiyun: {
      title: '白云阁', mark: '白云阁', region: '武昌',
      point: [114.2998286, 30.5467486], bearing: 193, scale: 0.37, shift: [30, -6], terrace: 6.35, camera: [-39, 24],
      text: '从黄鹤楼向东，重檐攒聚成另一处高点。站在回廊上，目光越过蛇山伸向江面。'
    },
    luomei: {
      title: '落梅轩', mark: '落梅轩', region: '武昌',
      point: [114.2999535, 30.5460113], bearing: 188.7, scale: 0.32, shift: [46, 14], terrace: 5.25, camera: [-12, 32],
      text: '蛇山上的落梅轩，名字取自李白的诗句「江城五月落梅花」。转到侧面，能看清长廊和主楼屋檐的高低变化。'
    },
    changchun: {
      title: '长春观', mark: '长春观', region: '武昌',
      point: [114.31532665, 30.5425157], bearing: 219.7, scale: 0.156, shift: [0, 3], camera: [-18, 28],
      text: '从山门沿中轴向上，过会仙桥，几进院落依山逐级展开，视线尽头是三皇殿。'
    },
    baotong: {
      title: '宝通禅寺 · 大雄宝殿', mark: '宝通寺', region: '武昌',
      point: [114.3354744, 30.5344468], bearing: 183, scale: 0.2257, camera: [-38, 33],
      text: '洪山南麓，石阶从山门一路升至大雄宝殿。两层黄瓦屋檐之间悬着匾额，绕到殿后可见六角漏窗。'
    },
    chugate: {
      title: '东湖 · 楚城', mark: '楚城', region: '东湖',
      point: [114.406269, 30.556569], bearing: 252, scale: 0.132, shift: [20.3, 12.8], terrace: 1.44, camera: [123, 24],
      text: '两座高阙守在三券陆门两旁。城墙转向湖面，水门上的亭顶比正门低了一层。'
    },
    chumarket: {
      title: '东湖 · 楚市', mark: '楚市', region: '东湖',
      point: [114.4073044, 30.5561], bearing: 291, scale: 0.098, shift: [26, 12], terrace: 1.44, camera: [155, 29],
      text: '走过石阙，约两百米长的街巷两侧排着二十九间店铺。挑廊和木格窗沿街相接。'
    },
    second: {
      title: '武汉长江二桥', mark: '长江二桥', region: '桥梁',
      point: [114.321145, 30.60434], bearing: 127, scale: 0.084,
      text: '两座门形索塔相距四百米，斜拉索从塔柱分向桥面两侧。汉口一侧还有一段较长的连续引桥。'
    },
    erqi: {
      title: '二七长江大桥', mark: '二七大桥', region: '桥梁',
      point: [114.3404759, 30.628702], bearing: 129.7, scale: 0.099, shift: [-4, -3.5],
      text: '三座花瓶形索塔跨过江面，形成两个六百一十六米的主跨。中塔向左右张开两组长索。'
    },
    yangsigang: {
      title: '杨泗港长江大桥', mark: '杨泗港大桥', region: '桥梁',
      point: [114.2563668, 30.5102608], bearing: 129.1, scale: 0.082,
      text: '两座主塔之间一跨一千七百米。主缆下的成对吊索托住金黄色钢桁梁，公路分上下两层。'
    },
    qingchuanbridge: {
      title: '晴川桥', mark: '晴川桥', region: '桥梁',
      point: [114.2789026, 30.5660284], bearing: 136.9, scale: 0.104, shift: [3.4, 3.6],
      text: '两道红色钢管拱跨过汉江，拱间有桁架横撑。桥面由沿拱肋垂下的吊杆悬起。'
    },
    jianghanbridge: {
      title: '江汉一桥', mark: '江汉桥', region: '桥梁',
      point: [114.2618521, 30.5646387], bearing: 191.7, scale: 0.094, shift: [-0.4, -1.7],
      text: '靠近主墩时，钢梁向下渐渐加深。七孔桥梁跨过汉江，两侧可以看见后来扩建的慢车道。'
    },
    alexander: {
      title: '汉口圣亚历山大东正教堂', mark: '东正教堂', region: '汉口',
      point: [114.2925127, 30.5864914], bearing: 317.3, scale: 0.43, camera: [-175, 28],
      text: '在青绿屋顶上方，八角鼓座托起金色洋葱顶。入口雨檐和正殿各有一处十字架。'
    },
    shanghaichurch: {
      title: '上海路天主堂 · 圣若瑟堂', mark: '上海路天主堂', region: '汉口',
      point: [114.2903499, 30.5828209], bearing: 222.8, scale: 0.34, camera: [-50, 18],
      text: '从三个红门向上看，花窗左右各有一座壁龛。绕到后殿，还能看到一座圆形钟楼。'
    },
    hankoustation: {
      title: '汉口站 · 南站房', mark: '汉口站', region: '汉口',
      point: [114.2499756, 30.6202307], bearing: 161.35, scale: 0.162,
      text: '南广场上的双钟塔夹着中央大拱，塔下的窗洞和柱列沿两翼展开。'
    },
    whmuseum: {
      title: '武汉博物馆', mark: '武汉博物馆', region: '汉口',
      point: [114.2509667, 30.6137942], bearing: 59.2, scale: 0.205,
      text: '从汉口站向南，台阶通往博物馆入口。屋顶和沉稳的石墙把几组展厅连在一起。'
    },
    wuchangstation: {
      title: '武昌站 · 西站房', mark: '武昌站', region: '武昌',
      point: [114.31161, 30.53134], bearing: 303, scale: 0.158,
      text: '中央站厅两侧各排着七列斜窗。站前匝道把人引到落客层，四座汉阙式雨棚标出进站口。'
    },
    whscience: {
      title: '武汉科学技术馆 · 武汉港', mark: '科技馆', region: '汉口',
      point: [114.294497, 30.581615], bearing: 298, scale: 0.086, shift: [8.25, -20.5], camera: [-146, 21],
      text: '沿江望去，原武汉港客运站的舷窗和信号塔还在。白色大拱偏向一侧，另一侧伸出两只风斗。'
    },
    wuhancenter: {
      title: '武汉中心大厦', mark: '武汉中心', region: '汉口',
      point: [114.23967, 30.596635], bearing: 24, scale: 0.21, camera: [-45, 26],
      text: '王家墩的玻璃塔楼向上逐渐收拢。从塔顶俯看，幕墙的弧线勾勒出风帆般的轮廓。'
    },
    hanshow: {
      title: '汉秀剧场', mark: '汉秀剧场', region: '武昌',
      point: [114.342524, 30.554166], bearing: 266.5, scale: 0.19, shift: [-7.5, 2], camera: [-73, 26],
      text: '东湖与沙湖之间，一圈圈红色构件围成一盏巨大的灯笼。走近入口能看出剧场外墙和钢环间的空隙。'
    },
    eastlakeeye: {
      title: '东湖之眼', mark: '东湖之眼', region: '东湖',
      point: [114.4004006, 30.5507475], bearing: 276, scale: 0.38,
      text: '磨山脚下，二十八个樱粉色轿舱悬在轮缘上。透过轮辐，能看见背后的湖岸和山林。'
    },
    opticsvalley: {
      title: '光谷广场 · 星河', mark: '光谷广场', region: '武昌',
      point: [114.3936341, 30.5083902], bearing: 180, scale: 0.217,
      text: '七道钢龙骨绕着广场起伏，西南一侧的主峰接近四十米。低处的钢带几乎落到地面，从网格间还能看到地下车站的采光窗。'
    },
    hubeiart: {
      title: '湖北美术馆', mark: '湖北美术馆', region: '武昌',
      point: [114.3601319, 30.5663073], bearing: 288.9, scale: 0.2, shift: [-41, 20.5],
      text: '沿东湖路从省博物馆往北，几组展厅围起入口。绕到建筑侧面，可以看清各层向外伸出的深浅。'
    },
    whsports: {
      title: '武汉体育中心 · 主体育场', mark: '武汉体育中心', region: '汉阳',
      point: [114.166096, 30.5024891], bearing: 90, scale: 0.145,
      text: '四片白色索膜围合成椭圆，东西两片高、南北两片低。越过东北角的火炬塔，能看到内场的八道跑道。'
    },
    baishazhou: {
      title: '白沙洲长江大桥', mark: '白沙洲大桥', region: '桥梁',
      point: [114.2383101, 30.4886768], bearing: 126.94, scale: 0.085, shift: [-11, -8.25],
      text: '两座索塔像一对窄长的字母 A。每座塔向两侧各伸出二十四对斜拉索托起桥面，红色护栏顺着主跨延伸六百一十八米。'
    },
    tianxingzhou: {
      title: '天兴洲长江大桥', mark: '天兴洲大桥', region: '桥梁',
      point: [114.39901, 30.65975], bearing: 155.6, scale: 0.083, shift: [2.87, 6.35],
      text: '天兴洲南汊，上层六车道，下层四线铁路。沿桥面望去，三排斜拉索分别对准三片主桁。'
    },
    gutian: {
      title: '古田桥 · 江汉六桥', mark: '古田桥', region: '桥梁',
      point: [114.1792902, 30.586537], bearing: 214.3, scale: 0.082, shift: [-0.95, 1.4],
      text: '天蓝色的格构塔之间，拱形横梁托起金色桥名。沿主缆向桥头看，两侧的缆索回落到桥面，锚在加劲梁上。'
    },
    yuehu: {
      title: '月湖桥 · 江汉四桥', mark: '月湖桥', region: '桥梁',
      point: [114.2439708, 30.5680133], bearing: 209.8, scale: 0.086, shift: [3.43, -5.9],
      text: '两座独塔斜拉桥并行跨过汉江。旧桥主塔在汉阳，新桥主塔在汉口，隔着主跨相望。'
    },
    floodmonument: {
      title: '武汉防汛纪念碑', mark: '防汛纪念碑', region: '汉口',
      point: [114.3001051, 30.5939443], bearing: 114.85, scale: .36, camera: [43, 24],
      text: '汉口江滩的石阶托起一座方碑。朝江的一面，圆形纪念章下嵌着题词。再往上，红旗和葵花托起一颗红星。'
    },
    minsheng: {
      title: '武汉民生银行大厦', mark: '民生银行大厦', region: '汉口',
      point: [114.267804, 30.5966791], bearing: 70.8, scale: .21, shift: [-6.5, 4],
      text: '从喷泉公园望过去，玻璃幕墙在高处收住，六级钢架向上逐层减小。透过架子，还可以看见塔尖下的天空。'
    },
    corporateavenue: {
      title: '武汉企业天地 1 号', mark: '企业天地', region: '汉口',
      point: [114.3035418, 30.6107701], bearing: 119.9, scale: .21,
      text: '从武汉天地的广场抬头看，两片弧形玻璃在塔顶错开，切出两道方向相反的斜线。从江上看，较高的一端在左边。'
    },
    whiec: {
      title: '武汉国际博览中心 · 展馆', mark: '国博中心', region: '汉阳',
      point: [114.236399, 30.509399], bearing: 300, scale: .09,
      text: '十二座展厅围着汉厅展开，深蓝色屋面像两列编钟。从上方看，环形广场在朝江的一侧留出开口。'
    },
    whicc: {
      title: '武汉洲际酒店与国际会议中心', mark: '国际会议中心', region: '汉阳',
      point: [114.239017, 30.508091], bearing: 120, scale: .09,
      text: '临江的两翼从中央高处向两边舒展，空中会所悬在其间。绕到背面，三层花瓣状屋盖连向国博展馆。'
    },
    sakurapagoda: {
      title: '东湖樱花园 · 五重塔', mark: '五重塔', region: '东湖',
      point: [114.4057272, 30.5460646], bearing: 280, scale: .4, shift: [3.4, 0], camera: [44, 23],
      text: '方坪四面都有石阶。抬头数过四层青色飞檐，第五层换成金顶，每个檐角都悬着风铃。'
    },
    changtian: {
      title: '东湖听涛 · 长天楼', mark: '长天楼', region: '东湖',
      point: [114.374505, 30.574923], bearing: 155, scale: .15,
      text: '听涛景区的湖岸边，长天楼的长廊向两侧展开。站在草坪上看，中央楼阁的屋脊高出两翼。'
    },
    zhonghua: {
      title: '中华路码头 · 中华路趸1', mark: '中华路码头', region: '武昌',
      point: [114.2893195, 30.5540058], bearing: 125, scale: .166, shift: [-3.62, -2.54],
      text: '沿着带顶的廊桥走向江心，脚下是九十米长的浮动码头。顶层观景台四面敞开，白色顶棚上嵌着七扇圆窗。'
    },
    zhiyinspan: {
      title: '知音桥 · 江汉二桥', mark: '知音桥', region: '桥梁',
      point: [114.2132547, 30.5780487], bearing: 217.8, scale: .086, shift: [3.14, -4.04],
      text: '从汉江两岸望去，桥面在一条直线上。两座主墩各向两边挑出五十多米，梁底在墩顶最厚，往跨中逐渐变薄。'
    },
    changfeng: {
      title: '长丰桥', mark: '长丰桥', region: '桥梁',
      point: [114.1605, 30.6038], bearing: 137.5, scale: .088, shift: [3.43, 3.74],
      text: '蓝色主拱从桥面下穿出，在汉江上方合拢。拱脚两侧各有一道短弧向岸上挑起，像飞燕展开的双翼。'
    },
    hblibrary: {
      title: '湖北省图书馆 · 沙湖新馆', mark: '省图书馆', region: '武昌',
      point: [114.32417, 30.558657], bearing: 170.06, scale: 0.164,
      text: '从公正路望去，两片挑檐向中央收拢，露出内凹的门厅。绕到沙湖一侧，能看见逐层后退的书库和中庭天窗。'
    },
    wanlin: {
      title: '武大 · 万林艺术博物馆', mark: '万林艺术博物馆', region: '武昌',
      point: [114.357601, 30.53893], bearing: 0, scale: 0.176, campus: true, terrace: .75,
      text: '展厅向落英湖探出，倾斜的玻璃门厅藏在下方。沿外墙的两段木阶拾级而上，可以走到屋顶露台。'
    },
    whuscience: {
      title: '武大 · 老理学院', mark: '武大老理学院', region: '武昌',
      point: [114.360547, 30.542447], bearing: 172, scale: 0.166, campus: true, shift: [4.7, -27.5], terrace: .75, camera: [-12, 23],
      text: '从九一二操场向北看，科学会堂的穹顶从琉璃瓦屋脊后升起。半圆楼梯间一左一右，连廊通往两侧的实验楼。'
    },
    hankoupost: {
      title: '汉口邮政大楼 · 上海路支局', mark: '汉口邮政大楼', region: '汉口',
      point: [114.291174, 30.5818716], bearing: 169.95, scale: 0.164, shift: [3, 3], camera: [38, 36],
      text: '主门开在街角的斜面上。过了门前的石阶，沿两侧的窗列望去，楼身分别顺着两条街伸展。'
    },
    wuhantheatre: {
      title: '武汉剧院', mark: '武汉剧院', region: '汉口',
      point: [114.2824578, 30.589933], bearing: 308.22, scale: 0.239,
      text: '解放大道旁，六根柱子分出五间门廊。抬头看屋顶的圆章与旗饰，再绕到侧面，舞台上方的高墙就露出来了。'
    },
    hongshanhall: {
      title: '洪山礼堂', mark: '洪山礼堂', region: '武昌',
      point: [114.343233, 30.5488], bearing: 176, scale: 0.227,
      text: '门厅屋檐微微上扬，下面排着九扇编钟形窗。穿过门廊再向里，是大跨度的主厅。'
    },
    qingchuanhotel: {
      title: '晴川饭店 · 晴川假日酒店', mark: '晴川饭店', region: '汉阳',
      point: [114.2801019, 30.5597525], bearing: 114.63, scale: 0.138, shift: [7, -23], terrace: .83,
      text: '从江上看，客房的横窗在楼角折过去。高处是观景餐厅，低处的屋顶花园和连廊顺着江岸展开。'
    },
    zhiyinhao: {
      title: '知音号 · 汉口江滩', mark: '知音号', region: '汉口',
      point: [114.3080116, 30.5980277], bearing: 297.69, scale: 0.174, shift: [-5.55, -2.91],
      text: '船首的缆绳孔下写着「知音號」。沿舷侧长廊走向船尾，两座黄黑相间的烟囱立在露天甲板上。'
    },
    yangtzeculture: {
      title: '园博园 · 长江文明馆', mark: '长江文明馆', region: '汉口',
      point: [114.2162948, 30.6258526], bearing: 177.65, scale: 0.146,
      text: '从湖边的玻璃门厅向北，三排展厅逐渐展开。种植屋面之间架着白色张拉膜，光线从膜下的天窗进入展厅。'
    },
    shoujiang: {
      title: '中山公园 · 受降堂', mark: '受降堂', region: '汉口',
      point: [114.2649507, 30.5875058], bearing: 72.63, scale: 0.396, camera: [131, 27],
      text: '中山公园里，灰瓦白墙的受降堂面向胜利广场。正门木匾上，三个菱格一字排开，写着「受降堂」。'
    },
    cugmuseum: {
      title: '地大 · 逸夫博物馆', mark: '地大逸夫博物馆', region: '武昌',
      point: [114.3948892, 30.5198755], bearing: 89.1, scale: 0.204, campus: true,
      text: '中国地质大学南望山校区，银色球厅与斜切的玻璃大厅隔空相望。沿台阶走上连桥，两道石墙之间露出一线天空。'
    },
    whut: {
      title: '武汉理工大学 · 南湖图书馆', mark: '武理南湖图书馆', region: '武昌',
      point: [114.32792795, 30.5119089], bearing: 192.16, scale: 0.181, campus: true,
      text: '从五级花台上望，白色遮阳板逐层错开。门廊的钢梁挑出墙外，篆纹金属屏后藏着通往中庭的入口。'
    },
    zuel: {
      title: '中南财经政法大学 · 文波楼', mark: '中南财大文波楼', region: '武昌',
      point: [114.388101, 30.478135], bearing: 193.9, scale: 0.185, campus: true,
      text: '南湖校区波澜广场旁，四面钟塔立在门廊一侧。从空中看，院子被连廊分作两半，可以望见北面的教学楼。'
    },
    hzau: {
      title: '华中农业大学 · 主楼', mark: '华农主楼', region: '武昌',
      point: [114.352434, 30.479235], bearing: 179.3, scale: 0.148, campus: true, terrace: .85,
      text: '沿狮子山南麓的台阶向上，门廊正中仍是「华中农学院」旧题。两侧的廊桥架在坡地上，桥下通向院内水池。'
    },
    hust: {
      title: '华中科技大学 · 南一楼', mark: '华科南一楼', region: '武昌',
      point: [114.408054, 30.512015], bearing: 185.8, scale: 0.144, campus: true,
      text: '南一楼沿喻家山中轴线展开，双层门廊上方排列着成对的钢窗。顺着两侧的连楼走，能看到围合庭院的工字形翼楼。'
    },
    hifa: {
      title: '湖北美术学院 · 美术馆', mark: '湖美美术馆', region: '武昌',
      point: [114.311287, 30.550999], bearing: 187.8, scale: 0.192, campus: true,
      text: '昙华林校区北庭，展厅沿着拱廊一间间排开。向西走到连桥，便能看见方塔顶层的三道小券。'
    },
    jhun: {
      title: '江汉大学 · 图书馆', mark: '江大图书馆', region: '汉阳',
      point: [114.1529734, 30.5164893], bearing: 90.3, scale: 0.195, campus: true,
      text: '从三角湖畔的校园广场走上宽阶，阅览室分层退后。四个方形挑檐由斜撑托起，围着书库上方的采光顶。'
    },
    whcm: {
      title: '武汉音乐学院 · 展演楼', mark: '武音展演楼', region: '武昌',
      point: [114.2859583, 30.53993], bearing: 187.45, scale: 0.203, campus: true,
      text: '滨江校区的草坪边，椭圆环廊环抱着一面内凹的玻璃墙。沿台阶转向东侧，三座弧窗塔撑开扇形的遮阳板。'
    },
    hubu: {
      title: '湖北大学 · 图书馆', mark: '湖大图书馆', region: '武昌',
      point: [114.3291703, 30.5812223], bearing: 224, scale: 0.155, campus: true,
      text: '沙湖边的馆舍有高低两片三角形屋顶。站在正门台阶上，左边是书库中间的天桥，右边是沿弧线展开的玻璃幕墙。'
    },
    ccnu: {
      title: '华中师范大学 · 文华公书林', mark: '华师老图书馆', region: '武昌',
      point: [114.355521, 30.521226], bearing: 181, scale: 0.189, campus: true,
      text: '桂子山上，老图书馆五列竖窗之间嵌着金字馆名。碧瓦门廊正对桂中路的升旗台，背后有连楼通往书库。'
    },
    hbut: {
      title: '湖北工业大学 · 图书馆', mark: '湖工大图书馆', region: '武昌',
      point: [114.3014669, 30.4825253], bearing: 172.45, scale: 0.174, campus: true,
      text: '五层横窗在转角处接成一线，白色挑檐夹着蓝灰玻璃。宽阶直达二层门厅，门后两侧各有一座采光庭院。'
    },
    scuec: {
      title: '中南民族大学 · 双子塔', mark: '民大双子塔', region: '武昌',
      point: [114.3866477, 30.4895495], bearing: 90, scale: 0.151, shift: [3, 0], campus: true,
      text: '学校图书馆的双塔并立在南湖岸边。穿过弧形门廊，从东面望去，能看见两塔之间的玻璃连桥和塔顶的小亭。'
    },
    wpu: {
      title: '武汉轻工大学 · 图书馆', mark: '轻工大图书馆', region: '汉口',
      point: [114.2167348, 30.65472], bearing: 180.47, scale: 0.169, campus: true,
      text: '金银湖校区的书库朝水面弯成半圆。沿玻璃廊走到东侧，能看见水上的小楼。主入口藏在另一面的广场旁。'
    },
    hbtcm: {
      title: '湖北中医药大学 · 图书馆', mark: '湖中医图书馆', region: '武昌',
      point: [114.26527, 30.450539], bearing: 270, scale: 0.178, campus: true,
      text: '黄家湖校区知书广场上，三段石阶通向高大的方门。抬头望去，顶板开了一个圆孔，天光落在两侧折起的玻璃上。'
    },
    wsi: {
      title: '武汉体育学院 · 体育馆', mark: '武体体育馆', region: '武昌',
      point: [114.373092, 30.521064], bearing: 284.2, scale: 0.163, campus: true,
      text: '远志路旁，银白色网壳落在四个分叉支座上。斜玻璃幕墙前开了三道拱门，北边较低的小拱通往排球馆。'
    },
    wtu: {
      title: '武汉纺织大学 · 南湖图书馆', mark: '纺大南湖图书馆', region: '武昌',
      point: [114.393472, 30.488536], bearing: 180, scale: 0.205, campus: true,
      text: '南湖校区的弧形横窗嵌在四座角楼之间。从东侧绕过去，能望见「圖書館」竖题，也能看清圆厅最上方的一圈采光窗。'
    },
    wust: {
      title: '武汉科技大学 · 沁湖体育馆', mark: '武科大沁湖体育馆', region: '武昌',
      point: [114.2644218, 30.4375176], bearing: 279.37, scale: 0.166, campus: true,
      text: '黄家湖校区的沁湖畔，银色屋顶向两边舒展。自西侧台阶向上，两列分叉的钢架托住挑檐，天窗沿屋面的凹槽伸向湖边。'
    },
    hue: {
      title: '湖北第二师范学院 · 图书馆', mark: '湖北二师图书馆', region: '武昌',
      point: [114.444652, 30.483206], bearing: 186.46, scale: 0.163, campus: true,
      text: '南广场的题名石后，两段石阶通向二层大厅。玻璃幕墙悬挑在入口上方，转到北面，还能看到折面门厅和开敞的楼梯。'
    },
    hbue: {
      title: '湖北经济学院 · 香帅楼', mark: '湖经香帅楼', region: '武昌',
      point: [114.432084, 30.427224], bearing: 177.5, scale: 0.191, campus: true,
      text: '藏龙岛上，香帅楼高 108 米。银色竖肋从门廊两侧一路向上，到楼顶逐级转折，在校徽上方收出一道弧线。'
    },
    wbu: {
      title: '武汉商学院 · 游泳馆', mark: '武商院游泳馆', region: '汉阳',
      point: [114.079685, 30.465326], bearing: 171.5, scale: 0.19, campus: true,
      text: '游泳馆朝向校园湖的一端留出露台，另一端的屋面上散落着圆形天窗。南侧的遮阳板层层弯起，像水面荡开的涟漪。'
    },
    whxy: {
      title: '武汉学院 · 陈一丹伉俪图书馆', mark: '武汉学院图书馆', region: '武昌',
      point: [114.2888139, 30.4428319], bearing: 90.2, scale: 0.192, campus: true,
      text: '宽阶尽头，四层门框逐级向内收，露出门厅前的玻璃锥。绕到西侧，低柱廊临水展开，屋顶中央嵌着一方菱格天窗。'
    },
    wdu: {
      title: '武汉东湖学院 · 体育馆', mark: '东湖学院体育馆', region: '武昌',
      point: [114.3108666, 30.4223917], bearing: 270, scale: 0.182, campus: true,
      text: '汤逊湖校区的银色屋面在西侧切开，露出弧形玻璃墙。两趟楼梯沿平台向两侧落下，球灯沿入口排成弧线。'
    },
    wids: {
      title: '武汉设计工程学院 · 图书馆', mark: '武设图书馆', region: '武昌',
      point: [114.4026668, 30.4027148], bearing: 312.53, scale: 0.196, campus: true,
      text: '从汤逊湖畔沿宽阶拾级而上，尖券、圆窗和竖排的馆名依次映入眼帘。四面坡屋顶在小方塔下相交，高塔立在后翼。'
    },
    wit: {
      title: '武汉工程大学 · 教育教学综合楼', mark: '武工程综合楼', region: '武昌',
      point: [114.430541, 30.463273], bearing: 173.6, scale: 0.191, campus: true,
      text: '流芳校区的南广场边，遮阳板一层叠着一层，在凹廊处露出空隙。从西侧大台阶上行，玻璃门厅把主楼和低矮的报告厅连在一起。'
    }
  };

  // Keep independent exhibits together on their parent map sheet.
  const RIDGE_STUDIES = {
    park_bell: {
      title: '千禧吉祥钟', caption: '四根石柱承起三重钟架。钟口近三米，铜钟悬在五级方台的正中。',
      details: [['casting','蒲牢与水纹','钟顶的蒲牢和钟裙的水纹，把铸铜材质分出细密的层次。'],
                ['joinery','钟架梁柱','从柱边抬头，可以看见楚式抬梁和深红色漆饰。']]
    },
    park_spring: { title: '四季牌坊 · 春坊', west: '煙繞鶴樓', east: '綠滿高觀' },
    park_summer: { title: '四季牌坊 · 夏坊', west: '荷風送香', east: '竹露滴清' },
    park_autumn: { title: '四季牌坊 · 秋坊', west: '白花浪濺', east: '紅葉林籠' },
    park_winter: { title: '四季牌坊 · 冬坊', west: '玉樹參差', east: '銀洲浩蕩' },
    park_yuefei: {
      title: '岳飞广场', caption: '铜像立在石台上，岳飞扶鞍勒马，背后弧形的青石浮雕围合成广场。',
      details: [['bronze','扶鞍勒马','马首低垂，人物一手扶鞍，一手持卷。'],
                ['relief','青石浮雕','沿着石墙的弧线看去，右侧题石上刻着「還我河山」。']]
    }
  };
  const COMPANION_SITES = {
    tiemen: { title: '铁门关', region: '汉阳', view: 'qc' },
    moshan_gate: { title: '磨山 · 双凤标', region: '东湖', view: 'chutian' },
    park_stupa: { title: '胜像宝塔', region: '武昌', view: 'tower' },
    park_paifang: { title: '三楚一楼牌坊', region: '武昌', view: 'tower' },
    park_pavilion: { title: '瞰川亭', region: '武昌', view: 'tower' },
    park_pavilion_north: { title: '揽虹亭', region: '武昌', view: 'tower' },
    park_cranes: { title: '黄鹤归来铜雕', region: '武昌', view: 'tower' },
    ...Object.fromEntries(Object.entries(RIDGE_STUDIES).map(([key, { title }]) =>
      [key, { title, region: '武昌', view: 'baiyun' }]))
  };
