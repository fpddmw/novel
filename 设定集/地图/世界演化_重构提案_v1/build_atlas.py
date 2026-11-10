"""Deterministic cartographic working atlas; coordinates are invented, not surveyed.

This is an authored historical scenario on a shared geographic base. It does not
simulate populations, climate, plate tectonics, or inevitable political outcomes.
"""
from pathlib import Path
import json, math, random, html
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(__file__).resolve().parent
W, H, S = 1600, 1120, 2
FONT = 'C:/Windows/Fonts/msyh.ttc'
SERIF = 'C:/Windows/Fonts/simsun.ttc'
RNG = random.Random(290926)

LAND = [
 [(85,160),(160,100),(250,115),(315,75),(405,115),(460,78),(560,115),(660,95),(750,155),(820,196),(900,180),(975,132),(1080,153),(1150,180),(1245,115),(1360,144),(1440,88),(1600,125),(1600,690),(1520,728),(1495,815),(1450,870),(1390,940),(1330,898),(1280,831),(1240,762),(1215,670),(1145,590),(1182,516),(1190,430),(1140,354),(1085,365),(1040,429),(970,433),(911,352),(844,374),(785,465),(758,548),(815,610),(781,680),(849,756),(960,795),(1045,860),(1108,930),(1050,1020),(952,1050),(855,1005),(760,945),(660,843),(553,804),(468,722),(385,707),(306,810),(222,819),(149,754),(99,672),(139,584),(82,522),(103,415),(72,328),(113,245)],
 [(0,968),(103,930),(180,957),(270,917),(332,947),(402,933),(476,973),(525,1042),(571,1120),(0,1120)],
 [(1105,845),(1132,825),(1152,836),(1156,858),(1133,886),(1110,879)],
 [(1168,892),(1187,879),(1201,895),(1196,928),(1181,941),(1166,922)],
 [(1243,974),(1264,961),(1290,983),(1279,1006),(1252,1009),(1239,992)],
 [(91,846),(114,834),(134,851),(126,877),(104,889),(84,868)],
 [(591,907),(614,897),(631,916),(617,942),(595,935)],
]

RIDGES = [
 {'id':'loser','name':'洛瑟山系','points':[(216,236),(270,275),(326,326),(393,362),(463,406),(526,431),(590,457),(666,486),(711,520)],'width':31},
 {'id':'halden','name':'哈尔登支脉','points':[(827,225),(850,265),(868,310),(883,352)],'width':16},
 {'id':'east','name':'东部高地','points':[(1280,453),(1330,492),(1370,551),(1410,613),(1430,683),(1407,737)],'width':34},
 {'id':'north','name':'北方分水岭','points':[(1160,227),(1230,214),(1305,240),(1370,214),(1460,244)],'width':16},
 {'id':'south','name':'南岸山地','points':[(119,1021),(189,1003),(266,1022),(343,1034),(427,1072)],'width':25},
]

RIVERS = [
 {'id':'taren','name':'塔伦河','points':[(590,448),(622,414),(626,378),(594,342),(606,300),(577,269),(589,232),(557,199),(557,160),(558,114)],'join':None},
 {'id':'taren_w','name':'西支流','points':[(403,358),(430,331),(474,319),(509,300),(550,286),(577,269)],'join':'taren'},
 {'id':'taren_e','name':'东支流','points':[(771,344),(748,319),(705,310),(665,291),(606,300)],'join':'taren'},
 {'id':'lake_in','name':'伊瑟湖入流','points':[(290,273),(307,254),(318,232)],'join':'lake'},
 {'id':'lake_out','name':'伊瑟湖出流','points':[(318,191),(335,166),(331,129),(315,75)],'join':None},
 {'id':'baron','name':'西岸大河','points':[(377,380),(355,417),(333,459),(309,483),(265,479),(216,502),(180,499),(120,478),(94,462)],'join':None},
 {'id':'south_coast','name':'南向河谷','points':[(581,470),(627,522),(639,570),(683,607),(732,617),(796,632)],'join':None},
 {'id':'ellen','name':'埃伦河','points':[(931,343),(924,317),(918,288),(918,264),(918,238),(918,226),(918,201),(918,167)],'join':None},
 {'id':'sern','name':'瑟恩河','points':[(971,302),(949,275),(932,255),(918,238)],'join':'ellen'},
 {'id':'steppe','name':'草原河流','points':[(1320,477),(1302,433),(1334,391),(1394,369),(1440,330),(1505,299),(1550,269),(1600,276)],'join':'map_edge'},
 {'id':'elf','name':'东湾河流','points':[(1383,579),(1359,619),(1322,650),(1292,678),(1270,720),(1236,751)],'join':None},
 {'id':'southland','name':'南岸河流','points':[(336,1037),(319,1007),(280,983),(269,917)],'join':None},
]
LAKES = [[(292,202),(310,186),(338,192),(349,212),(338,233),(316,236),(293,225)],[(353,230),(369,222),(382,235),(375,253),(356,248)]]

FORESTS = [
 {'id':'north_lakes','center':(350,214),'rx':135,'ry':74},
 {'id':'west_woods','center':(195,327),'rx':63,'ry':120},
 {'id':'foothill','center':(378,570),'rx':150,'ry':109},
 {'id':'east_relic','center':(1247,533),'rx':62,'ry':104},
 {'id':'northern_shore','center':(1260,170),'rx':164,'ry':28},
]
COLORS={'elf':'#597d74','dwarf':'#9c6356','human':'#b89b57','wood':'#5f8050','steppe':'#b29371','south':'#7a8091','war':'#9b473e','old':'#7e709c','city':'#4c8399'}

def zone(name, key, points, label, note=''):
 return {'name':name,'key':key,'points':points,'label':label,'note':note}
def arrow(points,label=''):
 return {'points':points,'label':label}

EPOCHS=[
 {'id':'00','title':'山川与生境','period':'历史发生以前的地理基础','caption':'连续的山系、流域与内海；后世疆界尚不存在。','zones':[], 'arrows':[], 'sites':[],
  'events':[], 'labels':[('伊瑟湖群',360,158),('洛瑟山系',493,390),('塔伦河流域',638,225),('湿润西岸',162,550),('背风草原',1390,330),('东部高地',1430,556),('南岸干旱腹地',251,1090)]},
 {'id':'01','title':'诸神与早期诸国','period':'飞升以前 · 多个文明中心','caption':'色块表示政治文化活动区；各区均有混居人口，并非种族边界。','zones':[
  zone('湖冠诸国','elf',[(215,143),(405,140),(477,213),(418,278),(278,265),(212,212)],(346,172)),
  zone('塔伦诸城','elf',[(463,156),(676,139),(795,222),(768,337),(622,398),(452,344)],(630,219)),
  zone('洛瑟诸王','dwarf',[(209,241),(290,239),(462,349),(694,433),(742,515),(639,534),(451,447),(307,358)],(468,413)),
  zone('西岸诸邦','human',[(130,412),(312,386),(366,497),(297,635),(163,614),(105,514)],(223,542)),
  zone('东湾诸城','elf',[(1244,620),(1404,642),(1495,737),(1454,850),(1386,912),(1288,819)],(1362,756)),
  zone('东部山国','dwarf',[(1266,440),(1367,436),(1450,549),(1472,664),(1399,745),(1320,648)],(1411,541)),
  zone('南岸诸国','south',[(40,979),(151,950),(248,949),(312,977),(364,1048),(123,1097),(40,1071)],(192,1010))],
  'arrows':[], 'sites':[('河冠城',587,233),('旧山王城',533,426),('湖冠圣所',349,215),('东湾港',1270,720),('西岸集市',216,502)],
  'events':[], 'labels':[('草原河谷与迁牧群体',1390,330),('山麓混居聚落',530,592)]},
 {'id':'02','title':'神战与断裂','period':'飞升前夕 · 征服、拒诏与撤离','caption':'权柄吞并卷入国家战争；低地王权与山地网络相继发生断裂。','zones':[
  zone('河冠神王廷','old',[(424,140),(743,139),(836,217),(835,353),(716,473),(536,480),(374,359),(387,240)],(645,195)),
  zone('拒诏的湖国','elf',[(222,148),(386,145),(416,211),(376,263),(262,248)],(326,171)),
  zone('仍存的山国','dwarf',[(218,248),(289,270),(433,358),(444,421),(332,372),(232,300)],(342,323)),
  zone('东湾海上同盟','elf',[(1236,619),(1386,650),(1461,741),(1435,844),(1376,902),(1280,816)],(1361,756)),
  zone('西岸自由诸邦','human',[(118,417),(292,398),(335,512),(277,615),(148,600)],(223,539))],
  'arrows':[arrow([(589,266),(646,405),(705,583),(830,732),(1115,856),(1291,810)],'向海岸迁徙'),arrow([(533,426),(445,473),(380,558)],'山国撤离'),arrow([(589,266),(490,292),(360,245)],'北上投亲')],
  'sites':[('河冠城废墟',587,233),('被封闭的山门',533,426),('保留下来的港口',1270,720)],
  'events':[('长汛之灾',608,287),('北湖拒诏',342,202),('山门封闭',571,440)], 'labels':[('东部诸王各自封闭通路',1387,491)]},
 {'id':'03','title':'飞升后的重建','period':'飞升后 · 延续与重新立国','caption':'旧神退出直接统治后，幸存居民、迁居者与地方共同体重建秩序。','zones':[
  zone('北湖诸王','wood',[(215,151),(413,148),(452,218),(397,285),(263,263)],(334,170)),
  zone('河谷共同体','human',[(474,155),(737,161),(789,276),(720,362),(579,389),(443,324)],(620,207)),
  zone('西山诸王','dwarf',[(227,253),(310,270),(465,371),(466,444),(349,408),(243,328)],(338,333)),
  zone('山麓新邦','wood',[(282,455),(441,468),(528,542),(489,664),(349,680),(260,582)],(397,572)),
  zone('西岸人类诸邦','human',[(139,410),(250,405),(267,545),(235,666),(160,612)],(196,550)),
  zone('东湾王国','elf',[(1237,625),(1399,641),(1488,744),(1452,847),(1378,916),(1286,824)],(1366,757)),
  zone('东林旧邦','wood',[(1202,469),(1290,448),(1322,550),(1264,641),(1191,578)],(1271,540)),
  zone('东部山国','dwarf',[(1310,452),(1393,457),(1458,570),(1447,648),(1353,611)],(1402,499))],
  'arrows':[arrow([(431,387),(497,361),(576,323)],'矮人迁居'),arrow([(1392,512),(1460,442),(1474,363)],'山地—草原往来')],
  'sites':[('新河城',596,342),('迁居者山城',497,361),('东湾王都',1292,678)],'events':[], 'labels':[('南岸诸国继续兴亡',200,1030)]},
 {'id':'04','title':'诸国扩张的时代','period':'历经多次王朝更替 · 当代格局逐渐成形','caption':'人类扩张改变土地归属；森林诸邦、山地国家与海上精灵分别应对。','zones':[
  zone('塔伦王国及盟邦','human',[(438,146),(734,157),(826,225),(859,340),(771,394),(652,448),(489,363),(415,277)],(630,223)),
  zone('北湖诸邦','wood',[(240,153),(392,151),(436,213),(385,263),(278,254)],(334,175)),
  zone('巴隆诸侯的联盟','human',[(115,434),(263,397),(307,458),(273,594),(358,699),(287,792),(191,765),(127,650)],(218,655)),
  zone('林地盟约诸邦','wood',[(314,472),(469,487),(489,581),(451,664),(345,666),(281,591)],(384,579)),
  zone('西山诸国','dwarf',[(227,253),(307,278),(445,375),(438,424),(356,401),(266,344)],(333,328)),
  zone('自由港市','city',[(573,608),(687,575),(771,587),(793,638),(760,671),(688,729),(585,696)],(672,650)),
  zone('东湾精灵帝国','elf',[(1210,422),(1311,420),(1369,584),(1468,676),(1490,752),(1452,844),(1370,901),(1274,805),(1226,667),(1170,590)],(1370,763)),
  zone('东林诸邦','wood',[(1198,468),(1282,458),(1304,554),(1260,620),(1190,575)],(1263,537)),
  zone('东部山国','dwarf',[(1321,433),(1393,453),(1450,570),(1442,640),(1356,603)],(1407,504))],
  'arrows':[arrow([(723,307),(806,294),(874,286),(951,268)],'向东设边区'),arrow([(587,351),(652,487),(702,603)],'河谷—海岸通道'),arrow([(273,559),(313,576),(340,601)],'林缘开垦与争地')],
  'sites':[('帝国前身的王都',596,342),('早期自由港',762,606),('东湾帝都',1292,678)],'events':[], 'labels':[('多个草原联盟更替',1418,323)]},
 {'id':'05','title':'小说当代','period':'当前政治格局 · 重构提案','caption':'各色表示主要统治范围或诸国分布；混居、飞地与具体封界另行细化。','zones':[
  zone('人类帝国','human',[(432,145),(740,154),(826,202),(845,263),(881,343),(832,413),(771,455),(690,431),(626,494),(542,455),(445,367),(410,284)],(645,225)),
  zone('东境','human',[(875,211),(960,174),(1033,184),(1084,243),(1071,329),(1022,373),(923,360),(885,305)],(987,233)),
  zone('巴隆大公国','human',[(116,434),(261,405),(287,464),(271,591),(318,648),(345,706),(289,788),(198,775),(136,671)],(213,658)),
  zone('北湖木精灵诸邦','wood',[(239,154),(392,148),(434,216),(383,263),(279,253)],(331,170)),
  zone('山麓木精灵诸邦','wood',[(318,487),(451,491),(475,576),(436,651),(348,662),(290,588)],(379,578)),
  zone('西部矮人诸国','dwarf',[(228,254),(314,283),(441,376),(437,426),(354,402),(267,344)],(333,330)),
  zone('南方自由城邦','city',[(573,608),(688,578),(770,587),(793,638),(759,671),(687,728),(586,695)],(672,646)),
  zone('高等精灵帝国','elf',[(1227,417),(1321,423),(1361,573),(1471,675),(1490,751),(1452,844),(1371,900),(1272,805),(1227,666),(1170,590)],(1373,764)),
  zone('东林木精灵诸邦','wood',[(1199,470),(1275,466),(1304,550),(1259,620),(1190,575)],(1259,538)),
  zone('东部矮人诸国','dwarf',[(1324,431),(1397,451),(1452,570),(1440,637),(1355,602)],(1411,500)),
  zone('维萨兰诸部','steppe',[(1100,243),(1230,260),(1371,274),(1529,257),(1576,290),(1551,392),(1464,433),(1340,411),(1242,424),(1156,370)],(1380,324)),
  zone('南岸诸国','south',[(35,980),(154,950),(249,948),(312,978),(364,1048),(128,1097),(35,1074)],(191,1020))],
  'arrows':[],
  'sites':[('帝国腹地',596,342),('十字堡',918,226),('诺尔哈芬',918,174),('醇谷',949,275),('南方商港',762,606),('精灵帝都',1292,678),('矮人迁居山城',497,361),('旧山王城',533,426)],
  'events':[], 'labels':[('东方腹地',1480,181),('群岛海道',1122,960)]}
]

def inside(p, poly):
 x,y=p; c=False
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
 return c
def is_land(p): return any(inside(p,q) for q in LAND)
def point_dist(p,a,b):
 v=np.array(b,dtype=float)-a; t=max(0,min(1,float(np.dot(np.array(p)-a,v)/max(1,np.dot(v,v)))))
 return float(np.linalg.norm(np.array(p)-(np.array(a)+t*v)))
def interpolate(points, spacing=15):
 out=[]
 for a,b in zip(points,points[1:]):
  n=max(1,int(math.dist(a,b)/spacing))
  out.extend([(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)])
 return out+[points[-1]]

def jagged(poly):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  n=max(2,int(math.dist(a,b)/13)); dx=b[0]-a[0];dy=b[1]-a[1]; length=max(1,math.hypot(dx,dy))
  for i in range(n):
   t=i/n; jitter=RNG.uniform(-4,4)*math.sin(math.pi*t)
   out.append((a[0]+dx*t-dy/length*jitter,a[1]+dy*t+dx/length*jitter))
 return out
COASTS=[jagged(poly) for poly in LAND]

def font(sz, serif=False):return ImageFont.truetype(SERIF if serif else FONT,round(sz*S))
def coords(points):return [(round(x*S),round(y*S)) for x,y in points]
def label(draw,text,x,y,size=21,fill='#28332e',anchor='mm',stroke=3):
 draw.text((int(x*S),int(y*S)),text,font=font(size),fill=fill,anchor=anchor,stroke_width=round(stroke*S),stroke_fill='#eee7d2')

def base():
 # A consistent, lightly shaded drafting base; named rivers are explicit networks.
 smallw,smallh=800,560
 yy,xx=np.mgrid[0:smallh,0:smallw]; xx=xx*2;yy=yy*2
 noise=np.sin(xx*.021)*np.cos(yy*.025)*2+np.sin(xx*.066+yy*.083)*.9
 rgb=np.zeros((smallh,smallw,3))+np.array([190,210,211])+noise[:,:,None]
 canvas=Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((W*S,H*S))
 mask=Image.new('L',(W*S,H*S)); md=ImageDraw.Draw(mask)
 for p in COASTS:md.polygon(coords(p),fill=255)
 earth=np.zeros((smallh,smallw,3))+np.array([233,228,207])+noise[:,:,None]
 terrain=Image.fromarray(np.uint8(np.clip(earth,0,255))).resize((W*S,H*S))
 canvas.paste(terrain,(0,0),mask)
 d=ImageDraw.Draw(canvas,'RGBA')
 # Sea parallels and land edging provide a readable coastline without a false surveyed scale.
 for off in [7,13]:
  expanded=mask.filter(ImageFilter.MaxFilter(off))
  ring=Image.fromarray(np.uint8(np.maximum(0,np.array(expanded,dtype=int)-np.array(mask,dtype=int)))).filter(ImageFilter.GaussianBlur(2))
  tint=Image.new('RGB',canvas.size,'#9eb9bb');canvas.paste(tint,(0,0),ring)
 d=ImageDraw.Draw(canvas,'RGBA')
 for p in COASTS:d.line(coords(p+[p[0]]),fill='#617775',width=2*S)
 # Rivers are drawn from highland sources to named confluences, lakes, sea, or map edge.
 for river in RIVERS:d.line(coords(river['points']),fill='#648f9e',width=(3 if river['id'] in ['taren','ellen','elf','baron'] else 2)*S,joint='curve')
 for lake in LAKES:d.polygon(coords(lake),fill='#a7c5c9',outline='#648f9e',width=2*S)
 for f in FORESTS:
  local=random.Random(f['id']);cx,cy=f['center']
  for _ in range(120 if f['id']!='northern_shore' else 70):
   a=local.uniform(0,math.tau);r=math.sqrt(local.random());x=cx+math.cos(a)*r*f['rx'];y=cy+math.sin(a)*r*f['ry']
   if not is_land((x,y)) or any(inside((x,y),l) for l in LAKES):continue
   h=local.uniform(6,10);d.polygon(coords([(x-h*.45,y+h*.35),(x,y-h),(x+h*.5,y+h*.35)]),fill=(91,125,91,70),outline=(78,109,81,115))
 for ridge in RIDGES:
  local=random.Random(ridge['id'])
  for x,y in interpolate(ridge['points'],12):
   for shift in [-1,0,1]:
    px=x+local.uniform(-8,8);py=y+shift*ridge['width']*.47+local.uniform(-5,5)
    if not is_land((px,py)):continue
    h=local.uniform(13,23) if ridge['width']>20 else local.uniform(8,15)
    tri=[(px-h*.65,py+h*.3),(px,py-h),(px+h*.65,py+h*.3)]
    d.polygon(coords(tri),fill=(204,199,177,210),outline=(120,119,106,190),width=S)
    d.polygon(coords([(px,py-h),(px+h*.65,py+h*.3),(px+h*.05,py+h*.1)]),fill=(154,155,143,150))
 return canvas,mask

BASE,MASK=base()
SVGBASE=[]
def poly_svg(points):return ' '.join(f'{x:.1f},{y:.1f}' for x,y in points)
def svg_common():
 parts=[f'<rect width="{W}" height="{H}" fill="#bed2d3"/>']
 for p in COASTS:parts.append(f'<polygon points="{poly_svg(p)}" fill="#e9e4cf" stroke="#617775" stroke-width="1.5"/>')
 for river in RIVERS:parts.append(f'<polyline points="{poly_svg(river["points"])}" fill="none" stroke="#648f9e" stroke-width="2.3"/>')
 for lake in LAKES:parts.append(f'<polygon points="{poly_svg(lake)}" fill="#a7c5c9" stroke="#648f9e"/>')
 for ridge in RIDGES:
  for x,y in interpolate(ridge['points'],17):
   parts.append(f'<path d="M{x-10:.1f},{y+5:.1f} L{x:.1f},{y-18:.1f} L{x+10:.1f},{y+5:.1f}" fill="#ccc7b1" stroke="#78776a"/>')
 return parts

def draw_arrow(draw, points, color='#994d44'):
 p=coords(points);draw.line(p,fill=color,width=3*S,joint='curve');a,b=p[-2:];v=math.atan2(b[1]-a[1],b[0]-a[0]);r=13*S
 draw.polygon([b,(b[0]-r*math.cos(v-.45),b[1]-r*math.sin(v-.45)),(b[0]-r*math.cos(v+.45),b[1]-r*math.sin(v+.45))],fill=color)

def make_map(e):
 im=BASE.copy(); d=ImageDraw.Draw(im,'RGBA');svg=svg_common()
 for z in e['zones']:
  overlay=Image.new('RGBA',im.size); od=ImageDraw.Draw(overlay)
  col=COLORS[z['key']];c=tuple(int(col[i:i+2],16) for i in [1,3,5])
  od.polygon(coords(z['points']),fill=c+(45,),outline=c+(165,),width=2*S)
  overlay.putalpha(Image.fromarray(np.minimum(np.array(overlay.getchannel('A')),np.array(MASK))))
  im=Image.alpha_composite(im.convert('RGBA'),overlay).convert('RGB')
  svg.append(f'<polygon points="{poly_svg(z["points"])}" fill="{col}" fill-opacity=".17" stroke="{col}" stroke-width="1.6"/>')
 d=ImageDraw.Draw(im,'RGBA')
 for a in e['arrows']:draw_arrow(d,a['points'])
 for text,x,y in e['events']:
  d.ellipse([(x-12)*S,(y-12)*S,(x+12)*S,(y+12)*S],fill=(160,54,45,80),outline='#963b34',width=2*S)
  label(d,text,x,y+26,19,'#833b32')
 for name,x,y in e['sites']:
  d.ellipse([(x-4)*S,(y-4)*S,(x+4)*S,(y+4)*S],fill='#493e31',outline='#f4eedb',width=S)
  # Dense eastern sites get short leader lines and individually placed labels.
  if name=='十字堡': tx,ty=x-25,y-3;anchor='rm'
  elif name=='醇谷': tx,ty=x+14,y+14;anchor='lm'
  elif name=='诺尔哈芬':tx,ty=x+16,y-1;anchor='lm'
  elif name=='帝国腹地':tx,ty=x+24,y-12;anchor='lm'
  elif name=='矮人迁居山城':tx,ty=x-16,y+20;anchor='rm'
  else:tx,ty=x+12,y+17;anchor='lm'
  label(d,name,tx,ty,17,anchor=anchor,stroke=2)
  svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#493e31"/><text x="{tx}" y="{ty}" font-size="17" text-anchor="{dict(lm="start",rm="end",mm="middle")[anchor]}">{html.escape(name)}</text>')
 for z in e['zones']:
  size=24 if z['name'] in ['人类帝国','高等精灵帝国'] else 21
  label(d,z['name'],*z['label'],size=size)
  svg.append(f'<text x="{z["label"][0]}" y="{z["label"][1]}" font-size="{size}" text-anchor="middle">{html.escape(z["name"])}</text>')
 for text,x,y in e['labels']:label(d,text,x,y,21,'#53635b')
 for name,x,y,sz in [('北 海',920,65,29),('西 洋',38,675,24),('索 雷 恩 海',991,603,34),('南 洋',1440,1060,28)]:
  label(d,name,x,y,sz,'#527980',stroke=0)
  svg.append(f'<text x="{x}" y="{y}" font-size="{sz}" text-anchor="middle" fill="#527980">{name}</text>')
 # North arrow and draft distance anchor.
 d.line(coords([(1535,910),(1535,843)]),fill='#59655c',width=2*S)
 d.polygon(coords([(1535,833),(1528,852),(1542,852)]),fill='#59655c')
 label(d,'北',1535,818,21,stroke=0)
 d.line(coords([(55,1090),(180,1090)]),fill='#51615c',width=3*S)
 for x in [55,180]:d.line(coords([(x,1084),(x,1097)]),fill='#51615c',width=2*S)
 label(d,'约 500 公里',118,1066,17,stroke=0)
 # Padded title and footer keep labels out of the geographic drawing.
 full=Image.new('RGB',(W*S,(H+150)*S),'#f2ecd9');full.paste(im,(0,100*S));fd=ImageDraw.Draw(full)
 label(fd,e['title'],55,39,34,anchor='lm',stroke=0)
 label(fd,e['period'],W-55,40,20,anchor='rm',stroke=0)
 label(fd,e['caption'],55,H+129,19,anchor='lm',stroke=0)
 path=OUT/f'{e["id"]}_{e["title"]}.png';full.save(path)
 svgtext=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" style="font-family:Microsoft YaHei,sans-serif;color:#28332e"><title>{e["title"]}</title>'+''.join(svg)+'</svg>'
 (OUT/f'{e["id"]}_map.svg').write_text(svgtext,encoding='utf-8')
 return path,full

def validate():
 issues=[]
 for river in RIVERS:
  if not is_land(river['points'][0]):issues.append([river['id'],'source outside land'])
  target=river.get('join')
  if target not in [None,'lake','map_edge']:
   parent=next(r for r in RIVERS if r['id']==target)
   if river['points'][-1] not in parent['points']:issues.append([river['id'],'missing confluence'])
  if target is None:
   end=river['points'][-1]
   dist=min(point_dist(end,a,b) for poly in LAND for a,b in zip(poly,poly[1:]+poly[:1]))
   if dist>14:issues.append([river['id'],'outlet too far from shore',round(dist,1)])
 for e in EPOCHS:
  for name,x,y in e['sites']:
   if not is_land((x,y)):issues.append([e['id'],name,'site at sea'])
 return issues

if __name__=='__main__':
 issues=validate()
 (OUT/'geometry_checks.json').write_text(json.dumps({'status':'pass' if not issues else 'review','issues':issues,'checks':['shared coastline','river sources on land','explicit tributary joins','outlets near coast','settlement positions'],'limitation':'Authored geography; no hydrodynamic or demographic simulation.'},ensure_ascii=False,indent=2),encoding='utf-8')
 maps=[]
 for e in EPOCHS:
  p,im=make_map(e);maps.append((p,im));print(p.name)
 panelw=1280;panelh=round((H+150)*panelw/W)
 contact=Image.new('RGB',(panelw*2+60,panelh*3+80),'#f2ecd9')
 for i,(p,im) in enumerate(maps):contact.paste(im.resize((panelw,panelh),Image.Resampling.LANCZOS),(20+(i%2)*(panelw+20),20+(i//2)*(panelh+20)))
 contact.save(OUT/'世界演化_六期并列.png')
 data={'status':'proposal','coordinate_system':{'width':W,'height':H,'north':'up','km_per_unit':4,'scale_status':'approximate working scale'},'land':LAND,'ridges':RIDGES,'rivers':RIVERS,'lakes':LAKES,'forests':FORESTS,'epochs':EPOCHS}
 (OUT/'atlas_data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
 print('geometry',json.dumps(issues,ensure_ascii=False))
