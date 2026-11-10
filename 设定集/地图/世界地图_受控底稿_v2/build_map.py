"""Authored map proposal. One coordinate dataset drives editable SVG and PNG.

Coordinates are a local kilometre construction grid, not a planetary projection.
The geometry is proposed worldbuilding, not a physical or historical simulation.
"""
from pathlib import Path
from html import escape
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops

OUT = Path(__file__).resolve().parent
S, OX, OY = 0.32, 74, 145
W, H = 2260, 1610
FONT = 'C:/Windows/Fonts/msyh.ttc'
INK, SEA, LAND = '#28383e', '#e7f0f3', '#f4f2e9'
COL = {'human':'#ded4b6','elf':'#c8d4e5','south':'#eacbbf','wood':'#c3d9c8','dwarf':'#d3c4df','steppe':'#e6dfc8','other':'#e8e7df'}

MAIN = [(700,830),(780,660),(1040,540),(1190,360),(1480,470),(1680,350),(1990,410),(2240,500),(2430,425),(2670,560),(2960,530),(3200,630),(3370,650),(3500,680),(3570,660),(3680,695),(3880,720),(4020,650),(4170,520),(4400,600),(4700,450),(4890,560),(5160,490),(5390,610),(5660,570),(5910,660),(6120,520),(6600,500),(6600,3350),(6320,3230),(6030,3300),(5770,3160),(5610,3210),(5340,3150),(5090,3010),(4900,3080),(4730,2910),(4550,2850),(4400,2700),(4270,2610),(4150,2480),(3980,2470),(3810,2290),(3930,2140),(3800,2010),(3580,1950),(3340,2030),(3210,2200),(3220,2480),(3080,2760),(3010,2910),(2800,2840),(2670,2630),(2590,2390),(2440,2240),(2220,2220),(2040,2350),(1840,2370),(1660,2270),(1470,2350),(1290,2290),(1080,2430),(910,2260),(800,2180),(870,1980),(720,1820),(750,1560),(650,1350),(800,1080)]
SOUTH = [(500,3550),(850,3390),(1070,3460),(1340,3290),(1610,3390),(1820,3290),(2160,3380),(2450,3270),(2740,3320),(3000,3430),(3300,3380),(3550,3190),(3770,3230),(4080,3110),(4360,3220),(4590,3130),(4760,3290),(5080,3370),(5340,3520),(5660,3450),(6020,3570),(6250,3420),(6600,3520),(6600,4000),(500,4000)]
ISLANDS = [
 [(3280,2790),(3360,2740),(3440,2770),(3410,2890),(3340,2920),(3270,2860)],
 [(3610,2670),(3680,2630),(3740,2690),(3710,2770),(3630,2760)],
 [(3630,2910),(3700,2880),(3780,2940),(3740,3020),(3650,3000)],
 [(1900,2770),(1990,2730),(2030,2820),(1980,2900),(1910,2880)],
 [(3030,3150),(3110,3120),(3170,3170),(3130,3220),(3040,3220)],
 [(550,280),(650,220),(740,260),(700,390),(590,420),(530,350)]
]
LANDS = [MAIN, SOUTH] + ISLANDS
EAST = [(3400,657),(3500,680),(3570,660),(3650,685),(3700,700),(3720,880),(3750,1040),(3650,1120),(3470,1100),(3380,970),(3370,800)]
EMPIRE = [(1670,620),(2100,560),(2470,640),(2700,655),(3020,650),(3240,715),(3370,650),(3500,680),(3570,660),(3680,695),(3770,708),(3790,965),(3740,1160),(3570,1290),(3530,1480),(3600,1650),(3410,1840),(3160,1930),(2890,1840),(2670,1960),(2470,1900),(2250,2010),(2030,1850),(1840,1870),(1750,1700),(1530,1590),(1480,1260),(1560,920)]
ELF = [(3860,2000),(4290,1830),(4630,2010),(4940,1950),(5210,2070),(5360,2300),(5620,2260),(5820,2310),(6160,2230),(6400,2330),(6600,2300)] + MAIN[MAIN.index((6600,3350)):MAIN.index((3810,2290))+1]

def zone(id, name, key, points):
    return {'id':id,'name':name,'key':key,'points':points,'status':'spatial_proposal'}

ZONES = [
 zone('north','北方诸邦','other',[(700,300),(3200,300),(3350,670),(3120,950),(1900,1130),(1120,1400),(650,1250)]),
 zone('west','西部人类诸国','human',[(650,1110),(1330,1110),(1530,1390),(1820,1710),(2350,1880),(2530,2100),(2290,2370),(1720,2530),(840,2490),(600,1990)]),
 zone('steppe','草原诸部活动区','steppe',[(3700,690),(6600,460),(6600,1820),(5820,1800),(5350,1940),(4810,1870),(4320,1780),(3900,1670),(3750,1420),(3770,1120)]),
 zone('empire','人类帝国','human',EMPIRE),
 zone('peninsula','南方城市国家','south',[(2260,2060),(2470,1900),(2670,1960),(2890,1840),(3160,1930),(3430,1990),(3350,2470),(3180,2930),(2730,2970),(2440,2620),(2200,2330)]),
 zone('elven_empire','高等精灵帝国','elf',ELF),
 zone('elven_island_1','精灵帝国岛屿','elf',ISLANDS[0]),
 zone('elven_island_2','精灵帝国岛屿','elf',ISLANDS[1]),
 zone('elven_island_3','精灵帝国岛屿','elf',ISLANDS[2]),
 zone('southern_island','南方海上属地','south',ISLANDS[3]),
 zone('wood_north','北湖木精灵诸国','wood',[(1040,640),(1320,630),(1490,740),(1450,1030),(1280,1110),(1110,970),(1000,800)]),
 zone('wood_west','西麓木精灵诸国','wood',[(1100,1700),(1380,1590),(1560,1730),(1550,2000),(1340,2170),(1160,2040)]),
 zone('dwarf_west','西部矮人山国','dwarf',[(1550,1510),(1730,1570),(1880,1750),(1810,1850),(1640,1740),(1530,1630)]),
 zone('dwarf_central','中部矮人山国','dwarf',[(2180,1720),(2390,1670),(2570,1770),(2470,1900),(2250,2010),(2140,1860)]),
 zone('dwarf_east','东部矮人山国','dwarf',[(5390,1770),(5620,1710),(5850,1890),(5780,2090),(5570,2160),(5430,1990)]),
]
RIDGES = [
 ('西部—中部分水岭',[(1080,1240),(1440,1420),(1590,1550),(1800,1750),(2040,1850),(2290,1780),(2440,1780),(2650,1880),(2900,1830),(3190,1690),(3410,1580)],46),
 ('哈尔登山脉',[(3310,740),(3300,850),(3315,960),(3340,1040),(3360,1150)],27),
 ('东境南部高地',[(3310,1160),(3490,1180),(3620,1200),(3750,1120),(3830,1080)],24),
 ('东部山系',[(3900,1740),(4350,1810),(4700,1790),(5090,1890),(5480,1770),(5810,1900),(6200,1700)],56),
 ('半岛山地',[(2740,2070),(2790,2200),(2890,2370),(2890,2590)],30),
 ('南岸高地',[(1350,3650),(1800,3540),(2200,3650),(2550,3670),(2890,3760)],45),
]
FORESTS = [
 [(990,670),(1290,580),(1470,810),(1370,1150),(1140,1010)],
 [(1000,1690),(1370,1570),(1650,1790),(1470,2160),(1160,2170)],
 [(1560,740),(2060,640),(2200,800),(1950,1000),(1670,940)],
 [(3580,710),(3740,740),(3745,830),(3630,880),(3570,800)],
 [(5260,2060),(5390,2190),(5510,2160),(5450,2040)],
 [(5930,2060),(6340,1930),(6500,2100),(6320,2310),(6100,2230)],
]
LAKE = [(1110,715),(1170,700),(1210,735),(1180,780),(1120,775)]

RIVERS = [
 {'id':'north_main','points':[(2680,1820),(2550,1630),(2580,1460),(2450,1320),(2410,1150),(2300,1000),(2350,820),(2260,690),(2240,500)],'outlet':'sea'},
 {'id':'north_west','points':[(1840,1740),(1900,1500),(2120,1300),(2410,1150)],'outlet':'north_main'},
 {'id':'north_east','points':[(3150,1700),(2970,1490),(2800,1410),(2580,1460)],'outlet':'north_main'},
 {'id':'west','points':[(1550,1500),(1350,1420),(1190,1550),(1000,1640),(750,1560)],'outlet':'sea'},
 {'id':'southwest','points':[(1910,1810),(1870,1990),(1690,2070),(1470,2350)],'outlet':'sea'},
 {'id':'lake_in','points':[(1090,970),(1180,780)],'outlet':'lake'},
 {'id':'lake_out','points':[(1170,700),(1140,570),(1190,360)],'outlet':'sea'},
 {'id':'ellen','points':[(3480,1160),(3470,1080),(3500,1010),(3485,960),(3510,910),(3500,875),(3495,845),(3507,805),(3492,765),(3503,725),(3500,680)],'outlet':'sea'},
 {'id':'sern','points':[(3750,1080),(3710,1035),(3685,1000),(3625,966),(3570,931),(3510,910)],'outlet':'ellen'},
 {'id':'saint_amand','points':[(3330,800),(3400,830),(3450,820),(3507,805)],'outlet':'ellen'},
 {'id':'peninsula_west','points':[(2800,2260),(2700,2360),(2590,2390)],'outlet':'sea'},
 {'id':'peninsula_east','points':[(2910,2420),(3070,2400),(3220,2480)],'outlet':'sea'},
 {'id':'elf_west','points':[(4800,1890),(4740,2080),(4670,2230),(4450,2360),(4410,2490),(4270,2610)],'outlet':'sea'},
 {'id':'elf_east','points':[(5860,1950),(5890,2180),(5750,2390),(5820,2700),(5760,2890),(5770,3160)],'outlet':'sea'},
 {'id':'steppe','points':[(5190,1810),(5300,1510),(5170,1330),(5250,990),(5160,490)],'outlet':'sea'},
 {'id':'south_coast','points':[(2400,3700),(2420,3440),(2450,3270)],'outlet':'sea'},
 {'id':'south_long','points':[(4800,4000),(4680,3800),(4780,3550),(4760,3290)],'outlet':'sea'},
]
LOCAL_ROUTES = {
 '十字堡—诺尔哈芬':[(3500,875),(3495,845),(3507,805),(3492,765),(3503,725),(3500,680)],
 '十字堡—晨星堡':[(3500,875),(3520,895),(3528,920),(3555,938)],
 '晨星堡—醇谷':[(3555,938),(3590,946),(3630,968),(3685,1000)]
}
SEA_ROUTE = [(3500,680),(3430,500),(2900,350),(2200,300),(1680,200),(1120,230),(540,500),(470,1150),(500,1780),(650,2420),(1300,2600),(2080,2680),(2500,2720),(2670,2630)]
SITES = [
 ('十字堡',(3500,875),'confirmed','main'),('诺尔哈芬',(3500,680),'confirmed','local'),
 ('晨星堡',(3555,938),'confirmed','local'),('醇谷',(3685,1000),'confirmed','local'),
 ('圣座',(2300,1530),'proposed','main'),('维利亚',(2660,1810),'proposed','main'),
 ('精灵帝都',(4300,2570),'proposed','main'),
 ('',(2490,2140),'proposed','city'),('',(2770,2080),'proposed','city'),('',(3090,2230),'proposed','city'),
 ('',(2630,2480),'proposed','city'),('',(3120,2620),'proposed','city'),('',(2930,2790),'proposed','city'),
 ('',(4790,2760),'proposed','city'),('',(5780,2790),'proposed','city'),('',(5190,3000),'proposed','city'),
]

def xy(p): return (OX+p[0]*S, OY+p[1]*S)
def ps(points): return ' '.join(f'{x:.1f},{y:.1f}' for x,y in map(xy,points))
def path_length(points): return sum(math.dist(a,b) for a,b in zip(points,points[1:]))
def mask(points):
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon(list(map(xy,points)),fill=255); return im
land_mask=Image.new('L',(W,H),0)
for p in LANDS: land_mask=ImageChops.lighter(land_mask,mask(p))

class Canvas:
    def __init__(self, name, title):
        self.name=name
        self.im=Image.new('RGB',(W,H),'#ffffff'); self.d=ImageDraw.Draw(self.im)
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',f'<title>{escape(title)}</title>', '<desc>已知世界的受控制图提案。政治关系依据设定正本；海岸、疆界与新增地点均待作者审阅。</desc>', '<defs><clipPath id="land-clip">'+''.join(f'<polygon points="{ps(p)}"/>' for p in LANDS)+'</clipPath></defs>']
        self.svg.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
        self.rect((OX,OY,OX+6600*S,OY+4000*S),SEA)
    def group(self,id,label): self.svg.append(f'<g id="{id}" inkscape:groupmode="layer" inkscape:label="{label}">')
    def end(self): self.svg.append('</g>')
    def rect(self,box,fill):
        self.d.rectangle(box,fill=fill)
        x,y,x2,y2=box;self.svg.append(f'<rect x="{x}" y="{y}" width="{x2-x}" height="{y2-y}" fill="{fill}"/>')
    def poly(self,points,fill,stroke=None,width=1,clip=False):
        pts=list(map(xy,points))
        if clip:
            m=ImageChops.multiply(mask(points),land_mask)
            self.im.paste(fill,(0,0,W,H),m)
        else:self.d.polygon(pts,fill=fill)
        attr=' clip-path="url(#land-clip)"' if clip else ''
        self.svg.append(f'<polygon points="{ps(points)}" fill="{fill}" stroke="{stroke or "none"}" stroke-width="{width}"{attr}/>')
        if stroke:self.d.line(pts+[pts[0]],fill=stroke,width=round(width),joint='curve')
    def line(self,points,color,width=2,dash=None,pixels=False):
        pts=points if pixels else list(map(xy,points))
        if dash:
            on,off=dash
            for a,b in zip(pts,pts[1:]):
                length=math.dist(a,b)
                if not length: continue
                for t in np.arange(0,length,on+off):
                    u=min(t+on,length)
                    self.d.line([(a[0]+(b[0]-a[0])*t/length,a[1]+(b[1]-a[1])*t/length),(a[0]+(b[0]-a[0])*u/length,a[1]+(b[1]-a[1])*u/length)],fill=color,width=round(width))
        else:self.d.line(pts,fill=color,width=round(width),joint='curve')
        p=' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
        da=f' stroke-dasharray="{dash[0]} {dash[1]}"' if dash else ''
        self.svg.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{da}/>')
    def text(self,p,text,size=25,color=INK,anchor='mm',pixels=False,halo=False):
        x,y=p if pixels else xy(p);font=ImageFont.truetype(FONT,size)
        self.d.text((x,y),text,font=font,fill=color,anchor=anchor,stroke_width=3 if halo else 0,stroke_fill=LAND)
        ta={'mm':'middle','lm':'start','rm':'end'}[anchor]
        outline=f' stroke="{LAND}" stroke-width="5" paint-order="stroke" stroke-linejoin="round"' if halo else ''
        self.svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Microsoft YaHei,Noto Sans CJK SC,sans-serif" font-size="{size}" font-weight="400" text-anchor="{ta}" dominant-baseline="central" fill="{color}"{outline}>{escape(text)}</text>')
    def dot(self,p,r=4,fill=INK):
        x,y=xy(p);self.d.ellipse((x-r,y-r,x+r,y+r),fill=fill)
        self.svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>')
    def save(self):
        self.im.save(OUT/(self.name+'.png'))
        (OUT/(self.name+'.svg')).write_text('\n'.join(self.svg+['</svg>']),encoding='utf-8')

def mountains(c):
    for name,points,size in RIDGES:
        c.line(points,'#aaa28f',2)
        for a,b in zip(points,points[1:]):
            length=math.dist(a,b)
            for t in np.arange(0,length,75 if size>35 else 50):
                x=a[0]+(b[0]-a[0])*t/length; y=a[1]+(b[1]-a[1])*t/length
                c.line([(x-size/2,y+size/3),(x,y-size/2),(x+size/2,y+size/3)],'#8a8477',1.7)

def labels(c,political):
    c.text((3200,190),'北海',33,'#587888')
    c.text((470,2130),'西洋',31,'#587888')
    c.text((1990,2970),'内海',35,'#587888')
    c.text((5180,3440),'东向海路',22,'#587888')
    c.text((6510,1150),'向东延伸',20,'#626b69','rm')
    c.text((5620,3890),'更远南方仍在图外',22,'#626b69')
    if political:
        for text,pos,size in [
            ('人类帝国',(2620,1120),41),('诸侯、教会领地与皇室领地并存',(2640,1260),21),
            ('高等精灵帝国',(5240,2600),40),('行省、农田与城市构成的帝国',(5240,2730),22),
            ('西部人类诸国',(1190,1330),29),('北方诸邦',(2440,560),24),
            ('维萨兰草原诸部',(4540,1160),34),('分立部众与迁牧范围',(4540,1290),22),
            ('其他草原诸部',(5870,1210),29),
            ('木精灵诸国',(1210,845),24),('木精灵诸国',(1310,1830),24),
            ('矮人山国',(1740,1670),22),('矮人山国',(2340,1840),22),('矮人山国',(5600,1940),25),
            ('南方城市国家',(2890,2360),25),
            ('南岸诸国',(1920,3540),31),('内陆诸国与更远文明',(5190,3690),31)
        ]:c.text(pos,text,size,halo=True)
        c.text((3880,2920),'精灵海上领地',22)
        c.line([(3790,2890),(3700,2940)],'#626b69',1)
    else:
        for text,pos,size in [('北方大河流域',(2650,1080),32),('西部湿润低地',(1170,1310),28),('中部分水岭',(2380,1900),27),('东部草原',(4530,1220),34),('东部山系',(5300,1790),26),('东部农业平原',(5110,2670),33),('南方半岛',(2890,2460),26),('南岸河谷与沿海地带',(2880,3550),28)]:c.text(pos,text,size,halo=True)
    for name,pos,status,kind in SITES:
        c.dot(pos,4.5 if kind=='main' else 3)
    c.text((3410,760),'东境',25,anchor='rm',halo=True)
    c.text((3470,870),'十字堡',21,anchor='rm',halo=True)
    c.line([(3500,680),(3560,545),(3700,545)],INK,1.3)
    c.text((3720,545),'诺尔哈芬',21,anchor='lm')
    c.line([(3685,1000),(3870,1060)],INK,1.3)
    c.text((3890,1060),'醇谷',21,anchor='lm',halo=True)
    c.text((2300,1455),'圣座*',21,halo=True)
    c.text((2690,1720),'维利亚*',21,halo=True)
    c.text((4270,2480),'精灵帝都*',23,halo=True)

def draw(political):
    name='世界政治底稿_v2' if political else '世界地形底稿_v2'
    c=Canvas(name,'已知世界·受控底稿 v2')
    c.text((OX,54),'已知世界  /  '+('政治与地形' if political else '海陆与水系'),38,anchor='lm',pixels=True)
    c.text((OX,105),'空间提案 v2  ·  2026.09.29  ·  统一工作尺度；新增地理尚待审阅',22,'#657174',anchor='lm',pixels=True)
    c.group('land','01 海岸与陆地')
    for p in LANDS:c.poly(p,LAND)
    c.end()
    c.group('political','02 政治归属提案')
    if political:
        for z in ZONES:c.poly(z['points'],COL[z['key']],clip=True)
        # Inland boundaries only: coastal segments are drawn once in the coast layer.
        for line in [EMPIRE[:7],EMPIRE[11:]+EMPIRE[:1],ZONES[1]['points'][1:6],ELF[:11],ZONES[4]['points'][:6]]:
            c.line(line,'#8b8580',1.7,dash=(6,5))
        for z in ZONES:
            if z['key'] in {'wood','dwarf'}:c.line(z['points']+[z['points'][0]],'#837b79',1.5,dash=(5,4))
        # Territorial city states share the whole peninsula; boundaries are provisional.
        for line in [[(2440,2240),(2650,2190),(2800,2220),(3210,2200)],[(2590,2390),(2780,2380),(2940,2400),(3220,2480)],[(2670,2630),(2880,2590),(3160,2650)],[(2800,2220),(2780,2380),(2880,2590),(2930,2880)]]:
            c.line(line,'#a5867b',1.5,dash=(5,4))
        # A buffer of ordinary principalities remains between imperial territories.
        c.text((3980,1660),'山前诸邦',21,halo=True)
    c.end()
    c.group('forests','03 林地与山系')
    for p in FORESTS:
        if not political:c.poly(p,'#dfe8d9',clip=True)
        # Sparse symbols show vegetation without assigning political identity.
        pm=mask(p)
        for x in range(850,6400,95):
            for y in range(590,2320,95):
                px,py=xy((x,y))
                if pm.getpixel((int(px),int(py))) and land_mask.getpixel((int(px),int(py))):
                    c.line([(x-9,y+8),(x,y-12),(x+9,y+8)],'#82917d',1.2)
    mountains(c)
    c.end()
    c.group('rivers','04 水系')
    c.poly(LAKE,SEA,'#598899',1.5)
    for r in RIVERS:c.line(r['points'],'#54859a',2.6 if r['id'] not in {'sern','saint_amand','lake_in'} else 1.8)
    c.end()
    c.group('coasts','05 海岸线')
    for p in LANDS:c.line(p+[p[0]],'#738681',2)
    c.end()
    c.group('routes','06 沿海联系与东境范围')
    c.line(SEA_ROUTE,'#648a97',2,dash=(9,7))
    c.line(EAST+[EAST[0]],'#87553d',3,dash=(8,5))
    for pts in LOCAL_ROUTES.values():c.line(pts,'#87553d',1.5)
    c.end()
    c.group('labels','07 地名与政治标签')
    labels(c,political)
    c.end()
    c.group('legend','08 图例与比例尺')
    c.text((OX+30,OY+125),'北',23,pixels=True)
    c.line([(OX+30,OY+190),(OX+30,OY+145),(OX+21,OY+157)],INK,2,pixels=True)
    c.line([(OX+30,OY+145),(OX+39,OY+157)],INK,2,pixels=True)
    sy=1480
    c.line([(OX,sy),(OX+320,sy)],INK,3,pixels=True)
    for k in range(3):
        x=OX+k*160;c.line([(x,sy-6),(x,sy+7)],INK,2,pixels=True);c.text((x,sy+27),str(k*500),20,pixels=True)
    c.text((OX+365,sy),'公里（底稿工作尺度）',21,anchor='lm',pixels=True)
    c.text((OX+750,sy),'虚线疆界：空间提案    棕色圈线：东境地区范围    蓝色虚线：沿海联系',21,anchor='lm',pixels=True)
    c.text((OX,1551),'* 已有地点的世界地图拟位。圆点为选取的城市示意；色块内可含多个国家。大陆向图外继续延伸。',21,anchor='lm',pixels=True)
    c.end();c.save()

def checks():
    land=np.array(land_mask)>0
    em=np.array(mask(EMPIRE))>0
    for z in ZONES:
        if z['key'] in {'wood','dwarf'}:em &= ~(np.array(mask(z['points']))>0)
    em &= land
    east=(np.array(mask(EAST))>0)&land
    escaped=int((east & ~em).sum())
    assert escaped==0, f'East outside empire: {escaped}'
    imperial_sites=[]
    for name,point,status,kind in SITES:
        if name in {'圣座','维利亚','十字堡','诺尔哈芬','晨星堡','醇谷'}:
            px,py=map(round,xy(point))
            assert em[py,px], f'{name} must be inside the human empire'
            imperial_sites.append(name)
    lengths={k:round(path_length(v),1) for k,v in LOCAL_ROUTES.items()}
    assert 195<=lengths['十字堡—诺尔哈芬']<=210
    assert 80<=lengths['十字堡—晨星堡']<=100
    assert 135<=lengths['晨星堡—醇谷']<=150
    joins=[]
    river_by_id={r['id']:r for r in RIVERS}
    for r in RIVERS:
        outlet=r['outlet']
        if outlet in river_by_id:
            assert r['points'][-1] in river_by_id[outlet]['points'],r['id']
            joins.append(r['id'])
        if outlet=='sea':assert any(r['points'][-1] in p for p in LANDS),r['id']
    # Route stays in water except its two harbour endpoints; sample every ~5 km.
    sea_crossings=[]
    for a,b in zip(SEA_ROUTE,SEA_ROUTE[1:]):
        for t in np.linspace(0,1,max(3,int(math.dist(a,b)/5)))[1:-1]:
            p=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
            px,py=map(round,xy(p))
            if land[py,px]:sea_crossings.append([round(p[0]),round(p[1])])
    assert not sea_crossings, sea_crossings[:5]
    result={'status':'geometry_checked_spatial_proposal_not_canon','route_km':lengths,'eastern_march_share_of_proposed_empire_percent':round(east.sum()/em.sum()*100,1),'approx_proposed_area_km2':{'empire':round(em.sum()/S**2/1000)*1000,'east':round(east.sum()/S**2/1000)*1000},'coastal_route_proposal_km':round(path_length(SEA_ROUTE)),'tributary_joins_checked':joins,'imperial_site_placements_checked':imperial_sites,'sea_route_land_crossings':len(sea_crossings),'limits':['Planar construction grid, not global geodetic scale.','Contours and political boundaries are authored proposals.','No climate, population or tectonic simulation is claimed.']}
    (OUT/'geometry_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return result

def main():
    data={'version':'v2','status':'proposed_not_adopted','coordinate_units':'km','extent':[0,0,6600,4000],'land':LANDS,'political_zones':ZONES,'east_march':EAST,'ridges':[{'name':n,'points':p,'symbol_size':s} for n,p,s in RIDGES],'rivers':RIVERS,'forest_proposals':FORESTS,'lakes':[LAKE],'sites':[{'name':n,'point':p,'placement':s,'type':k} for n,p,s,k in SITES],'local_routes':LOCAL_ROUTES,'coastal_route_proposal':SEA_ROUTE}
    (OUT/'map_data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=checks()
    draw(True);draw(False)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
