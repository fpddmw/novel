"""World v3: authored geography and political overlap, using the v2 SVG/PIL pen.

The exported SVGs are self-contained. The spatial layout was approved on
2026-09-29; exact legal borders and working names remain open. Curves retain
authored anchor points. Wiki pages maintain the adopted geographic relations.
"""
from pathlib import Path
import importlib.util
import json, math
from copy import deepcopy
import numpy as np
from PIL import Image, ImageDraw, ImageChops

OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('map_pen',OUT.parent/'世界地图_受控底稿_v2/build_map.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
p.OUT=OUT

class Canvas(p.Canvas):
    def __init__(self,name,title):
        super().__init__(name,title)
        self.svg=['<desc>2026-09-29采用的已知世界空间底稿。总体海陆、国家相对位置与通道已确认；精确封界及工作标签正式命名待细化。</desc>' if x.startswith('<desc>') else x for x in self.svg]

    def line(self,points,color,width=2,dash=None,pixels=False):
        if not dash:
            return super().line(points,color,width,pixels=pixels)
        pts=points if pixels else list(map(p.xy,points))
        phase=0
        remaining=float(dash[0])
        for a,b in zip(pts,pts[1:]):
            length=math.dist(a,b)
            if not length:continue
            at=0.0
            while at<length-1e-9:
                step=min(remaining,length-at)
                if phase==0:
                    start=(a[0]+(b[0]-a[0])*at/length,a[1]+(b[1]-a[1])*at/length)
                    end=(a[0]+(b[0]-a[0])*(at+step)/length,a[1]+(b[1]-a[1])*(at+step)/length)
                    self.d.line([start,end],fill=color,width=round(width))
                at+=step
                remaining-=step
                if remaining<1e-9:
                    phase=1-phase
                    remaining=float(dash[phase])
        coordinates=' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
        self.svg.append(f'<polyline points="{coordinates}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{dash[0]} {dash[1]}"/>')


def curve(points,closed=False,tension=.24,step=14):
    q=[tuple(a) for a in points];result=[];n=len(q)
    for i in range(n if closed else n-1):
        a=q[(i-1)%n] if closed or i else q[0]
        b=q[i];c=q[(i+1)%n];d=q[(i+2)%n] if closed or i+2<n else q[-1]
        m1=((c[0]-a[0])*tension,(c[1]-a[1])*tension)
        m2=((d[0]-b[0])*tension,(d[1]-b[1])*tension)
        for t in np.linspace(0,1,max(3,math.ceil(math.dist(b,c)/step)),endpoint=False):
            h00=2*t**3-3*t*t+1;h10=t**3-2*t*t+t;h01=-2*t**3+3*t*t;h11=t**3-t*t
            result.append((h00*b[0]+h10*m1[0]+h01*c[0]+h11*m2[0],h00*b[1]+h10*m1[1]+h01*c[1]+h11*m2[1]))
    if not closed:result.append(q[-1])
    return result

MAIN=[(700,830),(740,700),(860,665),(915,580),(1010,600),(1085,530),(1110,400),(1190,360),(1250,460),(1350,485),(1440,550),(1510,485),(1540,400),(1650,370),(1760,410),(1830,540),(1950,590),(2070,545),(2120,445),(2240,500),(2390,475),(2460,610),(2600,650),(2730,580),(2870,530),(3000,560),(3110,650),(3200,630),(3370,650),(3500,680),(3570,660),(3680,695),(3880,720),(4000,665),(4090,530),(4210,500),(4320,555),(4440,500),(4540,390),(4680,430),(4770,560),(4890,585),(5030,540),(5160,490),(5320,555),(5450,735),(5580,780),(5630,620),(5790,560),(5930,665),(6060,620),(6170,490),(6350,480),(6480,590),(6600,580),(6600,3320),(6430,3260),(6350,3070),(6210,3030),(6150,3160),(6030,3250),(5920,3200),(5890,3010),(5820,3040),(5770,3160),(5620,3230),(5520,3140),(5410,3160),(5290,3040),(5210,2890),(5110,2930),(5090,3010),(4980,3020),(4900,2930),(4730,2910),(4630,2820),(4600,2680),(4470,2710),(4340,2640),(4270,2610),(4190,2650),(4140,2540),(4220,2440),(4310,2400),(4280,2300),(4180,2260),(4120,2340),(4000,2430),(3890,2390),(3810,2280),(3890,2170),(3800,2060),(3670,2090),(3590,2180),(3510,2250),(3400,2280),(3330,2240),(3230,2280),(3150,2270),(3090,2350),(3180,2420),(3200,2520),(3130,2690),(3100,2820),(3130,2920),(3070,3020),(2950,3050),(2890,2950),(2800,2930),(2750,2780),(2650,2740),(2670,2610),(2630,2510),(2630,2440),(2510,2390),(2470,2310),(2280,2320),(2180,2250),(2070,2320),(1960,2270),(1900,2360),(1770,2420),(1650,2360),(1570,2220),(1510,2250),(1470,2350),(1360,2380),(1260,2320),(1190,2240),(1080,2270),(1040,2390),(920,2330),(850,2200),(910,2050),(870,1940),(820,1850),(700,1750),(720,1630),(750,1560),(870,1550),(920,1490),(800,1430),(710,1450),(650,1350),(720,1250),(840,1170),(850,1060),(780,1020)]
SOUTH=[(460,3570),(750,3440),(890,3370),(1030,3500),(1150,3550),(1320,3370),(1460,3270),(1620,3310),(1690,3440),(1840,3480),(2010,3410),(2130,3240),(2310,3220),(2450,3270),(2550,3440),(2720,3480),(2880,3350),(3080,3390),(3190,3530),(3320,3480),(3440,3300),(3550,3200),(3670,3190),(3790,3250),(3930,3150),(4080,3120),(4210,3230),(4310,3360),(4470,3330),(4590,3200),(4760,3290),(4880,3440),(5050,3500),(5230,3470),(5370,3550),(5520,3620),(5650,3540),(5810,3500),(5960,3660),(6140,3700),(6290,3610),(6450,3490),(6600,3550),(6600,4100),(460,4100)]
ISLANDS=[[(3260,2820),(3330,2770),(3400,2790),(3405,2840),(3355,2880),(3300,2895),(3250,2870)],[(3580,2690),(3640,2630),(3700,2620),(3730,2680),(3690,2700),(3700,2760),(3620,2770)],[(3660,2930),(3700,2890),(3770,2930),(3755,2980),(3790,3030),(3700,3050),(3650,3000)],[(1940,2730),(2010,2730),(2035,2790),(2000,2820),(2015,2890),(1960,2930),(1900,2870),(1915,2790)],[(3040,3200),(3100,3180),(3135,3220),(3100,3280),(3040,3260)],[(535,360),(570,270),(630,245),(680,285),(655,360),(590,400)],[(1430,245),(1500,200),(1550,250),(1520,315),(1460,310)],[(4380,379),(4420,340),(4470,355),(4460,408),(4410,427)]]

EMPIRE=[(1670,620),(1830,650),(1910,715),(2050,710),(2130,645),(2230,645),(2390,695),(2490,750),(2620,750),(2740,680),(2860,625),(3010,655),(3200,715),(3370,650),(3500,680),(3570,660),(3680,695),(3770,708),(3790,965),(3740,1160),(3610,1250),(3520,1400),(3570,1510),(3520,1640),(3360,1740),(3320,1880),(3180,1970),(3030,2010),(2880,1920),(2760,1950),(2630,1920),(2500,1930),(2340,2070),(2150,2090),(2080,1980),(2030,1850),(1940,1870),(1810,1780),(1760,1650),(1610,1580),(1550,1440),(1490,1350),(1530,1230),(1550,1050),(1620,970),(1640,820)]
DWARF_MEMBER=[(2030,1720),(2140,1660),(2310,1660),(2440,1690),(2490,1730),(2410,1810),(2440,1850),(2320,1860),(2250,1880),(2200,1950),(2240,1990),(2140,2050),(2080,1980),(2130,1870),(1990,1800)]
WOOD=[(2320,1860),(2440,1850),(2480,1820),(2550,1770),(2590,1710),(2640,1730),(2650,1840),(2710,1900),(2750,1990),(2700,2030),(2820,2170),(2790,2250),(2730,2290),(2750,2410),(2630,2370),(2540,2330),(2490,2230),(2320,2240),(2240,2160),(2190,2170),(2140,2050),(2240,1990),(2200,1950),(2250,1880)]
WOOD_NORTH=[(1010,595),(1150,650),(1220,610),(1370,680),(1390,790),(1470,890),(1370,970),(1320,1100),(1200,1080),(1120,970),(1000,940),(1005,800),(920,740)]
DWARF_WEST=[(1270,1240),(1400,1200),(1480,1320),(1480,1450),(1580,1500),(1690,1630),(1650,1740),(1530,1690),(1430,1560),(1390,1420),(1300,1380)]
DWARF_EAST=[(5330,1890),(5410,1810),(5540,1850),(5630,1770),(5760,1810),(5790,1950),(5880,1990),(5820,2110),(5680,2080),(5600,2170),(5440,2130),(5480,2040),(5360,2000)]
ELF_TOP=[(3860,2120),(4030,2110),(4090,2020),(4190,2090),(4310,1970),(4470,2100),(4660,2110),(4740,2200),(4890,2060),(5050,2070),(5170,2190),(5200,2310),(5340,2350),(5530,2280),(5640,2310),(5780,2270),(5880,2340),(6030,2280),(6120,2340),(6230,2250),(6380,2400),(6600,2380)]
ELF=ELF_TOP+MAIN[MAIN.index((6600,3320)):MAIN.index((3810,2280))+1]
CITY_REGION=[(1840,2000),(2030,1920),(2210,2020),(2410,1930),(2630,1900),(2820,1820),(2930,1820),(3060,1940),(3220,1880),(3460,2020),(3600,2170),(3450,2680),(3120,3160),(2710,3070),(2470,2550),(2180,2470),(1810,2450)]

def z(id,name,key,points,relation='independent'):
    return {'id':id,'name':name,'key':key,'points':points,'relation':relation,'status':'map_proposal'}
ZONES=[
 z('north','北方诸邦','other',[(690,320),(3210,300),(3370,680),(3100,1000),(1800,1150),(980,1250),(670,1100)],'multiple'),
 z('west','西部诸王国','west',[(640,990),(1300,1090),(1590,1400),(1810,1730),(2140,1920),(2450,2110),(2410,2460),(1560,2570),(700,2490),(590,1680)],'multiple'),
 z('steppe','草原诸部','steppe',[(3770,680),(6600,470),(6600,2040),(6290,1830),(6020,1940),(5850,1760),(5590,1700),(5370,1840),(5020,1800),(4790,1880),(4510,1690),(4380,1780),(4130,1630),(3920,1670),(3730,1440)],'multiple'),
 z('cities','南方城市国家','south',CITY_REGION,'multiple'),
 z('empire','人类帝国','human',EMPIRE,'empire'),
 z('east_march','东境地区','human',p.EAST,'imperial_region'),
 z('dwarf_member','矮人王国（帝国成员）','human',DWARF_MEMBER,'imperial_member'),
 z('elven_empire','高等精灵帝国','elf',ELF,'empire'),
 z('elf_island_a','精灵海上领地','elf',ISLANDS[0],'elven_empire'),
 z('elf_island_b','精灵海上领地','elf',ISLANDS[1],'elven_empire'),
 z('elf_island_c','精灵海上领地','elf',ISLANDS[2],'elven_empire'),
 z('city_island','南方城市海外属地','south',ISLANDS[3],'southern_state'),
 z('wood_north','北方木精灵诸国','wood',WOOD_NORTH,'multiple'),
 z('dwarf_west','西部独立矮人山国','dwarf',DWARF_WEST),
 z('dwarf_east','东部独立矮人山国','dwarf',DWARF_EAST),
 z('wood_south','维利亚西南木精灵王国','wood',WOOD),
]
COL={**p.COL,'human':'#e1d6b7','west':'#e4dfcf','wood':'#bdd4bd','elf':'#c5d5df','south':'#e8cfc0','dwarf':'#d3c9d7','other':'#e8e6da','steppe':'#e9e1c8'}

RIDGES=[
 ('西部主脉',[(1090,980),(1220,1110),(1370,1140),(1420,1340),(1580,1510),(1650,1750),(1800,1850),(1850,1980)],44),
 ('西部支脉',[(1400,1330),(1280,1470),(1320,1610),(1420,1680)],29),
 ('中部弧形山系',[(1920,1950),(2050,1830),(2140,1660),(2300,1670),(2410,1700),(2470,1800)],40),
 ('中部南支',[(2150,1800),(2200,1950),(2250,2080),(2260,2200)],26),
 ('林地南缘丘陵',[(2340,2190),(2490,2260),(2620,2280),(2710,2200)],20),
 ('东侧分水岭',[(2980,1370),(3090,1520),(3160,1780),(3080,1910),(3180,2040)],36),
 ('半岛东岭',[(3040,2480),(2960,2620),(3010,2830)],26),
 ('哈尔登山脉',[(3310,740),(3300,850),(3315,960),(3340,1040),(3360,1150)],27),
 ('东境南部高地',[(3310,1160),(3490,1180),(3620,1200),(3750,1120),(3830,1080)],23),
 ('东部西山系',[(4050,1680),(4200,1760),(4260,1920),(4400,2070),(4520,2170)],45),
 ('东部中山系',[(4680,1970),(4820,1870),(5010,1870),(5140,2010),(5210,2160)],46),
 ('东部北岭',[(5420,1880),(5580,1790),(5740,1850),(5790,2030)],43),
 ('东部远山',[(5970,1840),(6130,1640),(6300,1610),(6410,1740)],40),
 ('南岸西山',[(1120,3630),(1420,3530),(1570,3710),(1790,3770)],39),
 ('南岸中山',[(2310,3710),(2540,3770),(2700,3650),(2930,3700),(3160,3890)],41),
]
FORESTS=[[(930,655),(1170,605),(1320,790),(1310,1060),(1140,1160),(1030,950)],[(1560,735),(1730,720),(1940,840),(2000,1000),(1760,1080),(1650,975)],[(1080,1900),(1230,1740),(1470,1870),(1450,2130),(1250,2260)],[(2390,1790),(2470,1740),(2590,1740),(2620,1840),(2510,1970),(2350,2040),(2210,1970)],[(2180,2110),(2250,2000),(2440,2110),(2440,2240),(2330,2310)],[(2630,1990),(2740,2000),(2850,2150),(2790,2310),(2690,2300),(2640,2160)],[(3580,710),(3740,740),(3745,830),(3630,880),(3570,800)],[(4510,2240),(4700,2240),(4790,2460),(4610,2560),(4470,2460)],[(5840,2110),(6030,2070),(6200,2250),(6110,2440),(5900,2340)]]
RIVERS=deepcopy(p.RIVERS)
replacement={
 'north_main':[(2970,1370),(2810,1310),(2640,1360),(2490,1260),(2410,1150),(2300,1000),(2350,820),(2260,690),(2240,500)],
 'north_west':[(2140,1660),(2050,1540),(2090,1430),(2230,1320),(2410,1150)],
 'north_east':[(3100,1510),(2980,1450),(2800,1490),(2640,1360)],
 'west':[(1370,1280),(1220,1350),(1160,1450),(990,1510),(870,1550)],
 'southwest':[(1840,1940),(1760,2050),(1620,2140),(1550,2250),(1470,2350)],
 'peninsula_west':[(2470,1740),(2440,1830),(2540,1980),(2500,2130),(2590,2260),(2670,2320),(2630,2420),(2630,2440)],
 'peninsula_east':[(3060,1710),(2960,1730),(2860,1770),(2780,1770),(2730,1850),(2760,1950),(2870,2110),(3020,2240),(3150,2270)],
 'elf_west':[(4800,1890),(4740,2080),(4670,2230),(4450,2360),(4410,2490),(4270,2610)],
 'steppe':[(5120,1830),(5270,1550),(5170,1330),(5250,990),(5160,490)],
}
for r in RIVERS:
    if r['id'] in replacement:r['points']=replacement[r['id']]
RIVERS.append({'id':'wood_west_tributary','points':[(2240,2070),(2350,2160),(2500,2130)],'outlet':'peninsula_west'})
EAST=deepcopy(p.EAST);LOCAL_ROUTES=deepcopy(p.LOCAL_ROUTES)
ROADS={
 '帝国腹地道路':[(2300,1530),(2480,1510),(2640,1540),(2730,1650),(2780,1770)],
 '穿过木精灵王国的道路':[(2780,1770),(2680,1800),(2600,1900),(2530,2000),(2500,2130),(2580,2250),(2630,2360),(2630,2440)],
 '东侧绕行通道':[(2780,1770),(2860,1850),(2920,1960),(2930,2050),(2980,2150),(3080,2230),(3150,2270)],
}
SEA_ROUTE=[(3500,680),(3430,500),(2900,350),(2200,300),(1900,250),(1680,170),(1550,140),(1330,200),(1100,180),(520,530),(450,1120),(490,1810),(680,2460),(1280,2630),(1700,2600),(2120,2710),(2400,2600),(2520,2500),(2630,2440)]
SITES=[('十字堡',(3500,875),'imperial'),('诺尔哈芬',(3500,680),'imperial'),('晨星堡',(3555,938),'imperial'),('醇谷',(3685,1000),'imperial'),('圣座',(2300,1530),'imperial'),('维利亚',(2780,1770),'imperial'),('精灵帝都',(4300,2570),'elf'),('木精灵王庭',(2530,2000),'wood'),('矮人王都',(2210,1800),'member'),('西岸港市',(2630,2440),'city'),('东岸港市',(3150,2270),'city'),('',(2980,2800),'city'),('',(2110,2250),'city'),('',(5790,2790),'elf'),('',(4930,2850),'elf')]

GEOM={z['id']:curve(z['points'],True,.18) for z in ZONES}
GEOM['east_march']=deepcopy(EAST)
LANDS=[curve(MAIN,True),curve(SOUTH,True)]+[curve(x,True,.27,8) for x in ISLANDS]

def setup(detail=False):
    if detail:p.S,p.OX,p.OY,p.W,p.H=.9,-1950*.9+64,-1310*.9+145,1420,1490
    else:p.S,p.OX,p.OY,p.W,p.H=.32,74,145,2260,1630
    p.LANDS=LANDS;p.LAND='#f4f2e9';p.SEA='#e8f0f2'
    p.land_mask=Image.new('L',(p.W,p.H),0)
    for polygon in LANDS:p.land_mask=ImageChops.lighter(p.land_mask,p.mask(polygon))
    return p.land_mask

def clipped_polygon(c,points,fill,exclude=()):
    area=ImageChops.multiply(p.mask(points),p.land_mask)
    for ex in exclude:area=ImageChops.subtract(area,p.mask(ex))
    c.im.paste(fill,(0,0,p.W,p.H),area)
    if exclude:
        uid='cut-'+str(len(c.svg))
        c.svg.append(f'<defs><mask id="{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="{p.W}" height="{p.H}"><rect width="{p.W}" height="{p.H}" fill="white"/>'+''.join(f'<polygon points="{p.ps(e)}" fill="black"/>' for e in exclude)+'</mask></defs>')
        c.svg.append(f'<polygon points="{p.ps(points)}" fill="{fill}" clip-path="url(#land-clip)" mask="url(#{uid})"/>')
    else:c.svg.append(f'<polygon points="{p.ps(points)}" fill="{fill}" clip-path="url(#land-clip)"/>')

def clipped_line(c,points,color,width=1.5,dash=None,exclude=(),land_only=False):
    base=c.im.copy();before=len(c.svg);c.line(points,color,width,dash)
    drawn=c.im.copy();allow=p.land_mask.copy() if land_only else Image.new('L',(p.W,p.H),255)
    for ex in exclude:allow=ImageChops.subtract(allow,p.mask(ex))
    c.im.paste(base);c.im.paste(drawn,(0,0,p.W,p.H),allow)
    commands=c.svg[before:];del c.svg[before:]
    uid='linecut-'+str(before)
    c.svg.append(f'<defs><mask id="{uid}"><rect width="{p.W}" height="{p.H}" fill="white"/>'+''.join(f'<polygon points="{p.ps(e)}" fill="black"/>' for e in exclude)+'</mask></defs>')
    cp=' clip-path="url(#land-clip)"' if land_only else ''
    c.svg.append(f'<g mask="url(#{uid})"{cp}>'+''.join(commands)+'</g>')

def member_hatching(c):
    g=GEOM['dwarf_member'];m=ImageChops.multiply(p.mask(g),p.land_mask);m=ImageChops.subtract(m,p.mask(GEOM['wood_south']))
    overlay=Image.new('RGB',(p.W,p.H),COL['human']);d=ImageDraw.Draw(overlay)
    gap=12 if p.S<.5 else 18
    for t in range(-p.H,p.W,gap):d.line([(t,0),(t+p.H,p.H)],fill='#bca978',width=1)
    c.im.paste(overlay,(0,0,p.W,p.H),m)
    c.svg.append(f'<defs><pattern id="member-hatch" patternUnits="userSpaceOnUse" width="{gap}" height="{gap}"><rect width="{gap}" height="{gap}" fill="{COL["human"]}"/><path d="M 0 0 L {gap} {gap} M {-gap} 0 L 0 {gap} M {gap} 0 L {gap*2} {gap}" stroke="#bca978" stroke-width="1"/></pattern><clipPath id="member-area"><polygon points="{p.ps(g)}"/></clipPath></defs>')
    c.svg.append(f'<g clip-path="url(#member-area)"><g clip-path="url(#land-clip)"><rect width="{p.W}" height="{p.H}" fill="url(#member-hatch)"/></g></g>')
    # The woodland sovereign territory is painted afterwards, including its edge.

def terrain(c,political):
    for poly in FORESTS:
        g=curve(poly,True,.23);m=ImageChops.multiply(p.mask(g),p.land_mask)
        if not political:clipped_polygon(c,g,'#dce5d7')
        for x in range(900,6250,75):
            for y in range(580,2500,75):
                px,py=map(round,p.xy((x,y)))
                if 0<=px<p.W and 0<=py<p.H and m.getpixel((px,py)):
                    c.line([(x-7,y+5),(x,y-10),(x+7,y+5)],'#85967e',1.2)
    for name,pts,size in RIDGES:
        ridge=curve(pts,False,.25)
        c.line(ridge,'#b1a993',1.2)
        accum=0
        for a,b in zip(ridge,ridge[1:]):
            accum+=math.dist(a,b)
            if accum>(60 if p.S<.5 else 36):
                accum=0;x,y=b;h=size*(.83+.17*math.sin(x/51+y/79))
                c.line([(x-h/2,y+h/3),(x,y-h/2),(x+h/2,y+h/3)],'#8f8775',1.6)
    for r in RIVERS:
        pts=r['points'] if r['id'] in {'ellen','sern','saint_amand'} else curve(r['points'],False,.25)
        c.line(pts,'#598598',2.4 if p.S<.5 else 3.1)
    c.poly(curve(p.LAKE,True,.2),p.SEA,'#598598',1.4)

def world_labels(c,political):
    for txt,pt,sz in [('北海',(3260,190),34),('西洋',(350,2080),30),('内海',(2000,2970),34),('向东延伸',(6390,1210),21),('更远南方仍在图外',(5510,3890),22)]:c.text(pt,txt,sz,'#64808b')
    entries=[('人类帝国',(2660,1100),42),('诸侯、教会领地与成员王国',(2700,1230),22),('高等精灵帝国',(5360,2670),39),('西部诸王国',(1080,1290),28),('北方诸邦',(2430,520),24),('维萨兰草原诸部',(4510,1140),33),('其他草原诸部',(5880,1150),29),('木精灵诸国',(1210,855),24),('独立山国',(1470,1490),22),('独立矮人山国',(5560,1980),24),('南方城市国家',(3000,2700),25),('南岸诸国',(1800,3550),31),('内陆诸国与更远文明',(5230,3770),28)] if political else [('北方大河流域',(2660,1100),32),('西部山系',(1380,1370),24),('中部山地与盆地',(2580,1800),24),('东部草原',(4530,1200),34),('东部农业平原',(5370,2680),31),('南岸河谷',(1900,3500),27)]
    for txt,pt,sz in entries:c.text(pt,txt,sz,halo=True)
    for name,pt,role in SITES:c.dot(pt,4.4 if name else 3)
    c.text((3410,760),'东境',24,anchor='rm',halo=True)
    c.text((3470,870),'十字堡',21,anchor='rm',halo=True)
    c.line([(3500,680),(3560,545),(3700,545)],p.INK,1.2);c.text((3720,545),'诺尔哈芬',21,anchor='lm')
    c.line([(3685,1000),(3870,1040)],p.INK,1.2);c.text((3890,1040),'醇谷',21,anchor='lm',halo=True)
    c.text((2300,1450),'圣座',22,halo=True)
    c.text((2900,1750),'维利亚',23,anchor='lm',halo=True);c.line([(2780,1770),(2860,1750)],p.INK,1)
    c.text((4210,2490),'精灵帝都',23,halo=True)
    if political:
        c.text((2160,1810),'矮人王国',22,halo=True);c.text((2140,1900),'帝国成员',17,halo=True)
        c.text((2510,2090),'木精灵王国',23,halo=True)
        c.text((3420,2810),'精灵海上领地',20,anchor='lm')
        c.text((4040,1720),'山前诸邦',22,halo=True)

def detail_labels(c):
    for name,pt,role in SITES:
        x,y=pt
        if 1970<x<3310 and 1330<y<2510:c.dot(pt,5)
    for txt,pt,sz in [('帝国腹地',(2560,1395),32),('蒙费兰大公领',(3000,1510),28),('圣座',(2300,1490),25),('维利亚',(2835,1740),31),('矮人王国',(2185,1745),27),('帝国成员',(2185,1780),20),('矮人王都',(2180,1830),20),('木精灵王国',(2450,2110),32),('木精灵王庭',(2550,2025),21),('南方城市国家',(2980,2360),28),('西岸港市',(2650,2460),22),('东岸港市',(3190,2280),22),('北向通路',(2660,1560),19),('林地大道',(2540,2210),20),('东侧通道',(2990,2030),20)]:c.text(pt,txt,sz,halo=True)
    c.text((2850,1570),'帝国内部领地',18,'#6f756f',halo=True)
    # Show ordinary settlements on both sides of political boundaries.
    for pt in [(2380,1960),(2330,2150),(2630,2190),(2560,2290),(2890,1960),(2850,2200),(3010,2160),(2470,1600),(2660,1620)]:c.dot(pt,2.5,'#676d60')

def draw(political=True,detail=False):
    setup(detail)
    name='维利亚与南方通道_v3' if detail else ('世界政治底稿_v3' if political else '世界地形底稿_v3')
    c=Canvas(name,'已知世界·受控底稿 v3')
    frame=(40,126,p.W-40,p.H-175) if detail else (74,145,74+6600*.32,145+4000*.32)
    fx,fy,fr,fb=frame
    c.svg.append(f'<defs><clipPath id="map-frame"><rect x="{fx}" y="{fy}" width="{fr-fx}" height="{fb-fy}"/></clipPath></defs><g clip-path="url(#map-frame)">')
    c.group('land','01 海岸与陆地')
    for land in LANDS:c.poly(land,p.LAND)
    c.end()
    c.group('politics','02 国家与帝国归属')
    if political:
        for item in ZONES:
            clipped_polygon(c,GEOM[item['id']],COL[item['key']])
        member_hatching(c)
        clipped_polygon(c,GEOM['wood_south'],COL['wood'])
        excluded=[GEOM['wood_south'],GEOM['dwarf_west'],GEOM['dwarf_member']]
        clipped_line(c,GEOM['empire']+[GEOM['empire'][0]],'#746c55',2.5,exclude=excluded,land_only=True)
        clipped_line(c,GEOM['dwarf_member']+[GEOM['dwarf_member'][0]],'#9c895b',1.5,dash=(5,4),exclude=[GEOM['wood_south']],land_only=True)
        clipped_line(c,GEOM['dwarf_member']+[GEOM['dwarf_member'][0]],'#746c55',2.5,exclude=[GEOM['empire'],GEOM['wood_south']],land_only=True)
        for key in ['wood_south','wood_north','dwarf_west','dwarf_east']:
            clipped_line(c,GEOM[key]+[GEOM[key][0]],'#7f8273',1.8,land_only=True)
        clipped_line(c,curve(ELF_TOP,False,.18),'#87999b',1.8,land_only=True)
        # The city-state hinterlands divide along valleys and old conquests.
        for line in [[(2470,2310),(2540,2330),(2630,2370),(2750,2410),(2880,2400),(3020,2440),(3200,2520)],[(2650,2740),(2790,2690),(2820,2570),(2900,2480),(2880,2400)],[(2750,2780),(2910,2790),(3010,2820),(3100,2820)],[(2180,2250),(2220,2160),(2240,2160)]]:
            clipped_line(c,curve(line),'#ad9181',1.5,dash=(6,4),exclude=[GEOM['wood_south'],GEOM['empire']],land_only=True)
    c.end()
    c.group('terrain','03 山地林地与水系');terrain(c,political);c.end()
    c.group('coasts','04 海岸线')
    for land in LANDS:c.line(land+[land[0]],'#7b8d87',1.8)
    c.end()
    c.group('roads','05 通道与东境范围')
    if not detail:c.line(curve(SEA_ROUTE,False,.12),'#86a5ad',1.5,dash=(8,7))
    for name,line in ROADS.items():c.line(line,'#9d7250',2.4 if detail else 1.5,dash=(7,5))
    c.line(EAST+[EAST[0]],'#885941',2.4,dash=(8,5))
    for pts in LOCAL_ROUTES.values():c.line(pts,'#885941',1.3)
    c.end()
    c.group('labels','06 地点与区域标签')
    if detail:detail_labels(c)
    else:world_labels(c,political)
    c.end()
    c.svg.append('</g>')
    # Keep cartographic matter behind a separate, editable page furniture layer.
    c.group('legend','07 标题与图例')
    c.rect((0,0,p.W,fy),'#ffffff');c.rect((0,fb,p.W,p.H),'#ffffff')
    c.rect((0,fy,fx,p.H),'#ffffff');c.rect((fr,fy,p.W,p.H),'#ffffff')
    c.text((64,51),'维利亚、木精灵王国与南方通道' if detail else '已知世界 / '+('政治与地形' if political else '海陆与水系'),34 if detail else 38,anchor='lm',pixels=True)
    c.text((64,99),'受控底稿 v3 · 已采用的空间格局 · 正式地名与精确封界另行细化',21,'#697671',anchor='lm',pixels=True)
    c.text((p.W-100,fy+48) if detail else (115,210),'北 ↑',21,pixels=True)
    sy=p.H-124;length=200 if detail else 1000;unit=length*p.S
    c.line([(64,sy),(64+unit,sy)],p.INK,2.5,pixels=True)
    for k in range(3):
        x=64+unit*k/2;c.line([(x,sy-6),(x,sy+6)],p.INK,2,pixels=True);c.text((x,sy+24),str(int(length*k/2)),19,pixels=True)
    c.text((64+unit+30,sy),'公里',20,anchor='lm',pixels=True)
    legend=('斜纹：帝国成员王国    ' if political else '')+'棕色虚线：陆路    '+('精确封界待细化' if detail else '蓝色虚线：海路')
    c.text((64+unit+150,sy),legend,20,anchor='lm',pixels=True)
    if not detail:c.text((64, p.H-35),'局部关系另见维利亚详图；城镇、河流与林地跨越政治边界。东境既有行程保持同一尺度。',21,anchor='lm',pixels=True)
    else:c.text((64,p.H-35),'木精灵王国位于维利亚西南；北向道路通往帝国腹地，两条南行通路分别穿境与绕行东侧。',19,anchor='lm',pixels=True)
    c.end();c.save()

def sample_route(points):
    for a,b in zip(points,points[1:]):
        for t in np.linspace(0,1,max(3,math.ceil(math.dist(a,b)/4))):yield (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]))

def checks():
    setup()
    land=np.array(p.land_mask)>0
    empire=(np.array(p.mask(GEOM['empire']))>0)|(np.array(p.mask(GEOM['dwarf_member']))>0)|(np.array(p.mask(EAST))>0)
    wood=np.array(p.mask(GEOM['wood_south']))>0
    empire &= land & ~wood & ~(np.array(p.mask(GEOM['dwarf_west']))>0)
    member=(np.array(p.mask(GEOM['dwarf_member']))>0)&land&~wood
    def hit(mask,point):
        x,y=map(round,p.xy(point));return bool(mask[y,x])
    for name,point,role in SITES:
        if role in {'imperial','member'}:assert hit(empire,point),(name,'outside empire')
        if role=='wood':assert hit(wood,point),(name,'outside wood realm')
    assert not (member&~empire).any()
    for name in ['帝国腹地道路','东侧绕行通道']:
        bad=[pt for pt in sample_route(ROADS[name]) if hit(wood,pt)]
        assert not bad,(name,bad[:2])
    assert any(hit(wood,pt) for pt in sample_route(ROADS['穿过木精灵王国的道路']))
    for name,road in ROADS.items():
        bad=[pt for pt in list(sample_route(road))[3:-3] if not hit(land,pt)]
        assert not bad,(name,'road crosses sea',bad[:2])
    sea_bad=[pt for pt in list(sample_route(curve(SEA_ROUTE,False,.12)))[4:-4] if hit(land,pt)]
    assert not sea_bad,('sea route crosses land',sea_bad[:3])
    by_id={r['id']:r for r in RIVERS}
    for r in RIVERS:
        if r['outlet'] in by_id:assert r['points'][-1] in by_id[r['outlet']]['points'],r['id']
        if r['outlet']=='sea':assert r['points'][-1] in MAIN+SOUTH,r['id']
    east=(np.array(p.mask(EAST))>0)&land
    assert not (east&~empire).any()
    lengths={k:round(p.path_length(v),1) for k,v in LOCAL_ROUTES.items()}
    result={'status':'checked_approved_spatial_reference','imperial_member_kingdom_inside_empire':True,'holy_see_and_vilia_inside_empire':True,'north_access_avoids_woodland_state':True,'east_bypass_avoids_woodland_state':True,'woodland_road_crosses_woodland_state':True,'roads_cross_water':False,'sea_route_crosses_land':False,'local_route_km':lengths,'east_march_share_percent':round(east.sum()/empire.sum()*100,1),'not_checked':['Elevation gradients, climate simulation, and precise legal borders.']}
    (OUT/'geometry_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');return result

def main():
    data={'version':'v3','status':'approved_spatial_reference','units':'km','extent':[0,0,6600,4000],'coast_anchors':[MAIN,SOUTH]+ISLANDS,'coast_rendered':LANDS,'zones':ZONES,'zone_rendered':GEOM,'imperial_member':'dwarf_member','independent_woodland_state':'wood_south','forests':FORESTS,'ridges':[{'name':n,'points':pts,'symbol_size':s} for n,pts,s in RIDGES],'rivers':RIVERS,'sites':[{'name':n,'point':pt,'affiliation':a} for n,pt,a in SITES],'roads':ROADS,'east_march':EAST,'local_routes':LOCAL_ROUTES,'sea_route':SEA_ROUTE}
    (OUT/'map_data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result=checks();draw(True);draw(False);draw(True,True)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
