"""Draw the original pixel landscape for the bridge game, at its native resolution."""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageColor

SIZE = (480, 240)
DEST = Path(__file__).resolve().parents[1] / 'dist' / 'art' / 'ledang.png'
rng = random.Random(1901)
scene = Image.new('RGB', SIZE)
pen = ImageDraw.Draw(scene)


def shape(points, ink):
    pen.polygon(points, fill=ink)


def disc(x, y, rx, ry, ink):
    pen.ellipse((x-rx, y-ry, x+rx, y+ry), fill=ink)


def points_along(nodes, jitter):
    pts = []
    for a, b in zip(nodes, nodes[1:]):
        count = max(1, int(math.dist(a, b) / 4))
        for i in range(count):
            t = i/count
            pts.append((round(a[0]+(b[0]-a[0])*t), round(a[1]+(b[1]-a[1])*t+rng.uniform(-jitter,jitter))))
    return pts + [nodes[-1]]


def ridge(nodes, color, jitter=2):
    shape(points_along(nodes,jitter)+[(490,245),(-10,245)],color)


def cloud(x, y, w, hue):
    # Stacked, tapered sunlit cloud bands.
    for dx, dy, rx, ry in [(0,0,.50,.035),(-.12,-.028,.19,.042),(.07,-.018,.27,.038)]:
        disc(round(x+dx*w),round(y+dy*w),int(rx*w),max(1,int(ry*w)),hue)
    pen.line((x-w*.61,y+2,x+w*.37,y+2),fill=hue)


def draw_sky():
    colors = [(0,'#a986a8'),(27,'#d599aa'),(59,'#f0ad9f'),
              (93,'#ffca9c'),(122,'#ffe8b6'),(240,'#eed4af')]
    dither = ((0,8,2,10),(12,4,14,6),(3,11,1,9),(15,7,13,5))
    pix = scene.load()
    for (a,lo),(b,hi) in zip(colors,colors[1:]):
        start, stop = ImageColor.getrgb(lo), ImageColor.getrgb(hi)
        for y in range(a,b):
            for x in range(480):
                fraction=(y-a)/(b-a)+(.5-dither[y%4][x%4]/15)*.055
                pix[x,y]=tuple(round(l+(h-l)*fraction) for l,h in zip(start,stop))
    disc(125,71,27,27,'#ffe8ad')
    disc(125,71,24,24,'#fff0c5')
    for c in [(41,36,65,'#e0a3ac'),(171,21,63,'#c999ad'),(119,80,117,'#f8bf99'),
              (60,85,58,'#fed2a5'),(302,42,89,'#e9a6a2'),(424,19,88,'#c894a8')]:
        cloud(*c)
    for x,y in [(184,55),(192,51),(201,54),(147,35)]:
        pen.line([(x-3,y-1),(x,y+1),(x+2,y-2),(x+4,y-2)],fill='#816e81')


def mountains():
    ridge([(-3,68),(15,75),(40,84),(70,81),(95,89),(119,86),(153,103),(178,107),
           (204,100),(246,91),(272,76),(307,83),(338,70),(351,60),(373,61),(414,74),(455,51),(482,45)],'#b3a9a5',1)
    ridge([(-3,81),(21,84),(55,102),(82,97),(110,111),(141,116),(173,103),(212,92),
           (246,73),(266,63),(283,52),(299,47),(314,34),(324,30),(336,37),(349,49),
           (361,58),(383,65),(400,72),(427,68),(461,87),(482,91)],'#6e9290',1.4)
    # Nested ravines and facets along the main massif.
    faces=[([(320,32),(307,49),(290,58),(280,75),(260,80),(241,94),(267,86),(299,77),(310,57)],'#96a69b'),
           ([(325,33),(325,48),(336,56),(330,62),(345,66),(355,79),(383,85),(362,67),(340,48)],'#608685'),
           ([(310,54),(301,68),(301,79),(289,94),(321,82),(333,71),(317,70)],'#608685'),
           ([(269,65),(247,80),(224,94),(202,102),(239,94),(254,86)],'#91a39a')]
    for nodes,hue in faces:
        shape(points_along(nodes+[nodes[0]],.9),hue)
    ridge([(-4,84),(17,81),(43,94),(59,94),(75,105),(108,112),(129,120),(150,118),
           (184,130),(218,125),(250,126),(278,109),(299,101),(320,100),(352,89),
           (367,84),(393,90),(413,80),(437,74),(459,76),(485,70)],'#548780',1.7)
    for x,y,w in [(130,125,95),(241,119,105),(335,96,62),(204,108,57)]:
        cloud(x,y,w,'#aec0a6')
    ridge([(-3,93),(22,98),(44,101),(62,109),(92,113),(119,128),(135,136),(161,139),
           (181,149),(213,154),(249,145),(268,143),(290,128),(309,126),(345,117),
           (360,101),(385,101),(405,91),(424,91),(445,80),(465,75),(485,72)],'#37736e',1.7)
    for x,y,w in [(191,146,87),(261,139,60),(299,123,45)]:
        cloud(x,y,w,'#86aaa0')


def canopy(x,y,r,shades):
    for _ in range(max(6,r)):
        x1=x+rng.uniform(-r,r)
        y1=y+rng.uniform(-.4,.25)*r
        radius=rng.uniform(.22,.52)*r
        disc(int(x1),int(y1),max(1,int(radius)),max(1,int(radius*.77)),shades[0])
        if rng.random()<.82:
            disc(int(x1-1),int(y1-radius*.28),max(1,int(radius*.76)),max(1,int(radius*.42)),shades[1])
        if radius>3 and rng.random()<.42:
            pen.line((int(x1-radius*.6),int(y1-radius*.6),int(x1-radius*.05),int(y1-radius*.6)),
                     fill=shades[-1])


def valley():
    ridge([(-4,116),(41,129),(64,129),(88,139),(115,148),(137,148),(165,157),
           (189,161),(220,172),(249,167),(265,160),(286,162),(313,148),(339,141),
           (357,130),(396,125),(415,115),(444,115),(468,103),(485,99)],'#24645f')
    for x in range(-4,482,4):
        y=int(173-.0011*(x-234)**2+3*math.sin(x*.08))
        canopy(x,y,rng.randint(2,5),('#296c64','#387971','#4f8677'))
    shape([(248,157),(253,157),(246,161),(244,165),(248,167),(236,172),(225,175),(215,178),
           (222,181),(237,184),(235,188),(204,194),(202,199),(235,206),(261,211),(257,216),
           (213,225),(203,232),(229,240),(195,240),(175,231),(184,224),(235,213),
           (229,211),(190,204),(183,198),(189,191),(220,185),(206,180),(207,176),(230,170),
           (243,167),(241,164)],'#81a59a')
    for x,y in [(221,185),(193,197),(219,207),(225,217),(246,166),(212,177),(185,232)]:
        pen.line((x-3,y,x+4,y),fill='#c3c6a2')
    for x in range(-10,492,8):
        height=int(187-.0019*(x-236)**2+3*math.cos(x*.09))
        if x<175 or x>295:
            canopy(x,height,rng.randint(5,11),('#185950','#23665d','#3f7966'))


def ledge(mirror=False):
    convert = lambda x,y:(479-x if mirror else x,y)
    nodes=[(-8,138),(34,145),(79,151),(100,156),(126,157),(138,160),(167,161),
           (168,165),(160,168),(160,174),(154,176),(156,182),(147,188),(144,200),
           (137,202),(137,211),(128,217),(122,237),(120,246),(-8,246)]
    if mirror:
        nodes=[(x,y+2 if x>100 else y) for x,y in nodes]
    convert_all=lambda points:[convert(x,y) for x,y in points]
    shape(convert_all(nodes),'#584c50')
    top=nodes[:7]
    for yoff,length,hue in [(4,5,'#b48769'),(10,7,'#77616a'),(19,12,'#443f4a')]:
        cliff=[(x,y+yoff) for x,y in top[:-1]]
        maxx=164-int(yoff*.8)
        cliff+= [(maxx,160+yoff),(maxx-4,160+yoff+2)]
        cliff+= [(x,y+yoff+length+rng.randint(-2,2)) for x,y in reversed(top[:-1])]
        shape(convert_all(cliff),hue)
    shape(convert_all(top+[(167,164),(140,164),(125,163),(110,161),(80,160),(27,155),(-8,150)]),'#759267')
    pen.line(convert_all(top),fill='#d3b47e',width=1)
    for x in range(10,158,4):
        y=int(143+math.sin(x*.02)*2+x*.115)+(2 if mirror else 0)
        if rng.random()<.7:
            pen.line(convert_all([(x,y+4),(x,y+7),(x-1,y+9)]),fill='#496f59')
    for x in range(-8,136,8):
        y=int(145+.1*x)
        canopy(*convert(x,y),rng.randint(4,8),('#214f48','#326451','#729063'))


def palm(x,y,h,lean):
    tip=(x+lean,y-h)
    pen.line([(x,y),(x+lean*.42,y-h*.59),tip],fill='#253f3d',width=max(2,h//16))
    tx,ty=tip
    for direction in (-1,1):
        for i in range(3):
            reach=h*(.21+.13*i)
            rise=h*(.29-.075*i)
            end=(tx+direction*reach,ty-rise*.25+4*i)
            spine=[tip,(tx+direction*reach*.43,ty-rise*.66),(tx+direction*reach*.74,ty-rise*.59),end]
            pen.line(spine,fill='#1c473e',width=2)
            for j in range(2,12):
                t=j/12
                lx=tx+direction*reach*t
                ly=(ty - rise*math.sin(t*math.pi*.95)*.72+t*(end[1]-ty))
                length=h*(.12+.07*math.sin(t*math.pi))*(1-t*.55)
                shape([(lx,ly),(lx+direction*1.5,ly),(lx+direction*length*.62,ly+length)],
                      '#315b46' if i==0 and j%3==0 else '#1c473e')


def surface_detail():
    # Break dark cliffs into little broken strata. Exact colour masks keep
    # the highlights away from the playable ledge lip and from the stream.
    base = scene.copy()
    cliff = ImageColor.getrgb('#584c50')
    bank = ImageColor.getrgb('#24645f')
    mountain = {ImageColor.getrgb(h) for h in ('#6e9290','#608685','#96a69b')}
    for _ in range(1550):
        x,y=rng.randrange(480),rng.randrange(240)
        ink=base.getpixel((x,y))
        if ink==cliff:
            for j in range(rng.randint(4,18)):
                xx,yy=x+j//5,y+j
                if xx<480 and yy<240 and base.getpixel((xx,yy))==cliff:
                    pen.line((xx,yy,xx+1,yy),fill='#4b444b')
            pen.line((x,y,x+3,y),fill='#72605d')
        elif ink==bank:
            disc(x,y,2,1,'#275e59')
            pen.line((x-1,y-1,x+1,y-1),fill='#347066')
        elif ink in mountain:
            pen.line((x,y,x+2,y-1),fill=tuple(min(255,n+6) for n in ink))


def foreground():
    for x,y,h,lean in [(37,155,47,6),(14,151,38,-3),(436,149,41,-7),(462,158,61,-9)]:
        palm(x,y,h,lean)
    for x in list(range(-9,96,7))+list(range(391,489,7)):
        y=int(196-33*abs(240-x)/240)
        canopy(x,y,rng.randint(7,13),('#153e3d','#295448','#51745a'))
    for x in range(-8,490,4):
        y=int(251-36*(abs(228-x)/245)**1.35+3*math.sin(x*.1))
        canopy(x,y,rng.randint(4,12),('#122e35','#1b4140','#376455'))
    for x,y,direction in [(13,219,1),(23,229,-1),(46,236,1),(416,223,-1),(460,217,-1),(474,232,1)]:
        for j in range(5):
            a=math.radians(-151+j*31)
            length=rng.randint(16,26)
            dx,dy=math.cos(a)*length*direction,math.sin(a)*length
            shape([(x,y),(x+dx*.4-dy*.1,y+dy*.4+dx*.1),(x+dx,y+dy),
                   (x+dx*.52+dy*.09,y+dy*.52-dx*.09)],'#255149')
            pen.line((x,y,x+dx*.84,y+dy*.84),fill='#41674f')


draw_sky()
mountains()
valley()
ledge()
ledge(True)
surface_detail()
foreground()
DEST.parent.mkdir(parents=True,exist_ok=True)
scene.save(DEST,optimize=True)
