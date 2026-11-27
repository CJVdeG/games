"""Draw the summit at first light for the final folktale panel."""
from math import sin, cos, pi, sqrt
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageColor

W, H = 640, 300
OUTPUT = Path(__file__).resolve().parents[1] / 'dist' / 'art' / 'ledang-dawn.png'
rng = Random(716)
canvas = Image.new("RGB", (W, H))
pen = ImageDraw.Draw(canvas)


def poly(points, color):
    pen.polygon(points, fill=color)


def line(points, color, width=1):
    pen.line(points, fill=color, width=width)


def oval(x, y, rx, ry, color):
    pen.ellipse((x-rx, y-ry, x+rx, y+ry), fill=color)


def uneven(points, amount=2):
    path = []
    for (x, y), (end_x, end_y) in zip(points, points[1:]):
        steps = max(1, int(abs(end_x-x) / 4))
        for i in range(steps):
            t = i/steps
            path.append((round(x+(end_x-x)*t), round(y+(end_y-y)*t+amount*rng.uniform(-1, 1))))
    return path + [points[-1]]


def hill(points, color):
    boundary = uneven(points)
    poly(boundary + [(points[-1][0],H), (points[0][0],H)], color)
    return boundary


def cloud(x,y,w,h,shadow,light):
    for _ in range(9):
        offset = rng.uniform(-.42,.42)*w
        r = rng.uniform(.1,.22)*w
        oval(x+offset,y- max(0,1-abs(offset)/(w*.5))*h*.3,r,rng.uniform(.29,.68)*h,shadow)
    oval(x,y+1,w*.56,max(1,h*.28),shadow)
    line([(x-w*.59,y+1),(x+w*.52,y+1)],light)


def sky():
    stops = [(0,'#657a94'),(36,'#b59ca8'),(79,'#f1b59f'),(119,'#ffd7a3'),(170,'#ffe9b7'),(300,'#f6e0ab')]
    for (y0,lo),(y1,hi) in zip(stops,stops[1:]):
        a,b = map(ImageColor.getrgb,(lo,hi))
        for y in range(y0,y1):
            t=(y-y0)/(y1-y0)
            line([(0,y),(W,y)],tuple(round(l+(r-l)*t) for l,r in zip(a,b)))
    rays = Image.new('RGBA', (W,H))
    beam = ImageDraw.Draw(rays)
    for x,w in [(-120,75),(70,19),(300,26),(476,64),(718,78)]:
        beam.polygon([(169,85),(x,0),(x+w,0)],fill=(255,224,170,26))
    canvas.paste(rays, (0,0), rays)
    oval(172,80,35,35,'#fbd59f')
    oval(172,80,31,31,'#fff1ba')
    for x,y,w,h in [(59,32,97,10),(305,26,110,9),(150,89,148,7),(351,70,97,5),(220,55,46,4),(501,42,74,7)]:
        cloud(x,y,w,h,'#e4a9a3' if y < 56 else '#f4bb9c','#ffd5a7')
    for x,y in [(264,51),(275,45),(283,46),(292,39),(77,63)]:
        line([(x-3,y-1),(x-1,y),(x,y+2),(x+2,y-1),(x+4,y-2)],'#856f78')


def landscape():
    hill([(0,83),(33,79),(72,97),(108,95),(150,116),(199,113),(250,95),(282,90),(322,62),
          (351,72),(395,65),(442,81),(471,73),(510,96),(591,72),(640,88)],'#beaba0')
    hill([(0,112),(29,105),(88,123),(156,118),(216,129),(272,107),(314,99),(342,80),(369,73),
          (395,51),(408,43),(420,43),(432,57),(447,66),(465,75),(482,84),(512,94),(569,74),(640,61)],'#809c92')
    faces=[([(256,122),(304,102),(341,84),(357,78),(371,76),(391,58),(409,45),(396,69),(373,84),(363,96),(338,101)],'#a8b39a'),
           ([(412,45),(424,62),(441,73),(449,85),(474,91),(461,77),(432,57)],'#607f7d'),
           ([(391,70),(380,87),(363,109),(326,118),(340,101),(356,97)],'#75948b')]
    for points,color in faces:
        poly(uneven(points,1),color)
    hill([(0,103),(49,103),(93,121),(138,130),(173,131),(204,142),(245,139),(291,121),(327,129),
          (362,110),(389,105),(415,86),(461,99),(517,97),(559,78),(604,75),(640,70)],'#66958a')
    for x,y,w,h in [(146,139,166,5),(295,123,70,5),(446,108,57,3),(281,151,93,5)]:
        cloud(x,y,w,h,'#c6c8a3','#dcd4a8')
    hill([(0,139),(51,138),(94,151),(154,160),(198,164),(247,158),(283,142),(313,146),
          (358,131),(401,125),(441,109),(499,132),(558,107),(640,102)],'#4f837b')
    for x,y,w,h in [(195,165,150,6),(300,147,62,4),(29,140,94,5),(405,132,45,3)]:
        cloud(x,y,w,h,'#9eb6a3','#c5c4a5')


def forest(points, colors, size):
    boundary = hill(points,colors[0])
    for i,(x,y) in enumerate(boundary[:-1]):
        radius = rng.randint(size,size+3)
        oval(x,y,radius,radius*.7,colors[0])
        oval(x-1,y-1,radius*.84,radius*.46,colors[1])
        if i%3==0:
            line([(x-radius*.66,y-radius*.5),(x-1,y-radius*.55)],colors[2])
    for _ in range(int(230*size/5)):
        x,y = rng.randrange(W),rng.randrange(125,H)
        if canvas.getpixel((x,y)) == ImageColor.getrgb(colors[0]):
            line([(x,y),(x+2,y-1),(x+5,y-1)],colors[1])


def ravine():
    forest([(0,154),(65,152),(102,160),(152,176),(209,183),(263,179),(307,170),(350,165),
            (414,140),(475,151),(559,141),(640,129)],('#407b70','#4c8574','#6d9982'),3)
    # The river opens towards the viewer across successively warmer terraces.
    banks=[(277,169),(267,174),(270,179),(287,182),(285,188),(252,193),(236,200),(243,204),
           (267,208),(276,214),(272,221),(237,227),(204,238),(199,246),(212,254),(256,264),
           (285,280),(291,300),(248,300),(248,285),(221,274),(193,270),(171,256),(171,242),
           (189,230),(228,220),(255,215),(246,212),(229,208),(226,200),(234,194),(272,186),
           (275,184),(263,181),(263,176)]
    poly(banks,'#8eb6a2')
    for x,y in [(265,177),(278,185),(244,195),(239,201),(258,211),(255,220),(222,230),(189,245),(213,260),(255,281)]:
        line([(x-2,y),(x+6,y)],'#d5d2a8')
    for x in range(0,W,10):
        if x<121 or x>395:
            oval(x,190+int(10*sin(x*.023)),8,4,'#447865')


def bridge(lo,hi,y,rise,arch,colors):
    shadow,mid,light,rail=colors
    def deck(x): return y-round(rise*sin(pi*(x-lo)/(hi-lo)))
    for x in range(lo,hi+1):
        f=(x-lo)/arch
        dy=deck(x)
        thick=3+round(13*(1-abs(sin(f*pi)))**2)
        if (x-lo) % arch in (0,1,2):
            line([(x,dy),(x,dy+thick+8)],shadow)
            if (x-lo) % arch == 0:
                line([(x,dy+thick),(x,dy+thick+8)],mid)
        line([(x,dy),(x,dy+thick)],shadow)
        line([(x,dy),(x,dy+thick-3)],mid)
        if x%4 < 2: line([(x,dy+2),(x,dy+3)],light)
        line([(x,dy-1),(x,dy)],light)
    line([(x,deck(x)-5) for x in range(lo,hi+1)],rail)
    for x in range(lo,hi+1,9):
        line([(x,deck(x)-7),(x,deck(x)-2)],mid)
        pen.point((x,deck(x)-7),rail)


def crossing():
    bridge(98,287,160,6,27,('#7a817d','#b1beb5','#d1d9c4','#e2dfc0'))
    forest([(0,140),(51,145),(97,157),(109,160),(132,171),(151,177),(148,195),(125,203),
            (91,212),(56,231),(0,243)],('#3a6e62','#4c8269','#81a180'),3)
    bridge(88,321,202,11,36,('#875439','#bf8448','#efbd73','#ffe0a0'))
    # Span ends disappear into the two wooded spurs.
    poly([(0,163),(44,172),(71,189),(93,197),(97,206),(78,212),(65,222),(35,228),(0,241)],'#405e54')
    forest([(0,164),(40,171),(65,182),(79,195),(91,199),(93,205),(77,211),(65,226),(29,240),(0,248)],('#315f52','#47775b','#9ba574'),3)


def terrace():
    forest([(300,301),(290,277),(280,270),(284,256),(277,250),(278,242),(289,232),(288,221),(303,205),(314,202),(321,197),(336,194),(362,183),
            (397,170),(431,162),(466,164),(489,156),(548,146),(640,142)],
           ('#285f56','#3d7463','#739573'),3)
    # Sheer rock below the promontory, with an amber rim to catch the dawn.
    profile = [(252,300),(300,280),(331,272),(352,249),(391,244),(407,231),(438,223),
               (461,219),(483,220),(513,215),(535,217),(556,212),(604,205),(640,194)]
    rock=uneven(profile,1)
    poly(rock+[(640,300)],'#403e46')
    for x,y in rock:
        height = rng.randint(10,48)
        poly([(x,y+3),(x+7,y+2),(x+3,y+height),(x-3,y+height+6)],rng.choice(('#594b50','#50494b','#49464a')))
    poly(rock+[(x,y+3+rng.randrange(2,5)) for x,y in reversed(rock)],'#a18968')
    line(rock,'#d1b586',2)
    for x,y in rock:
        line([(x,y),(x-2,y-rng.randint(1,5))],rng.choice(('#92945e','#a7aa6b','#d3ba7c')))


def princess():
    # Profile, brocade skirt, gold-trimmed baju, and a windborne selendang.
    x,y=467,121
    def pts(verts): return [(x+dx,y+dy) for dx,dy in verts]
    def area(verts,color): poly(pts(verts),color)
    def edge(verts,color,width=1): line(pts(verts),color,width)
    # Shadow beneath her hem.
    oval(x+13,y+96,21,2,'#725d51')
    area([(1,52),(18,48),(18,57),(25,67),(32,90),(36,96),(23,97),(-5,96),(-7,94),(-1,77)],'#343641')
    area([(3,52),(18,53),(19,60),(26,78),(32,94),(-5,94),(0,73)],'#74445a')
    area([(5,56),(11,55),(9,73),(9,93),(-4,93),(1,74)],'#ae6071')
    area([(15,57),(19,59),(21,73),(29,93),(22,93),(15,76)],'#8d5367')
    for yy in (71,79,87):
        for xx in range(3+(yy%3),21,7):
            edge([(xx-2,yy),(xx,yy-2),(xx+2,yy),(xx,yy+2),(xx-2,yy)],'#db9c80')
    edge([(-5,93),(33,93)],'#cd9580')
    # Feathered tail of her scarf follows the wind towards the far edge.
    area([(13,25),(31,27),(48,23),(64,20),(81,22),(98,30),(111,28),(99,36),(78,31),(59,30),
          (37,39),(20,38)],'#8d5364')
    area([(14,24),(31,27),(53,20),(70,18),(83,22),(98,28),(111,27),(99,32),(81,28),(67,25),
          (51,27),(32,34),(20,34)],'#db8492')
    edge([(25,29),(36,29),(53,23),(68,21),(81,23),(98,30),(103,30)],'#f3ae9c')
    # Long black hair is outlined behind the shoulders.
    area([(-2,13),(7,4),(16,6),(17,13),(16,20),(20,27),(20,39),(14,43),(6,35)],'#333441')
    area([(0,22),(9,19),(17,24),(20,35),(16,43),(18,57),(12,59),(-3,55),(-1,39),(-5,32)],'#733d52')
    area([(-1,22),(7,21),(12,23),(13,37),(12,43),(14,54),(4,56),(-1,52),(0,40),(-4,32)],'#ce7283')
    area([(13,24),(17,24),(20,32),(18,41),(14,48),(13,54),(9,56),(10,44)],'#a5506a')
    edge([(-2,51),(4,53),(16,52)],'#f6cc81',2)
    # Bent elbow and dark, loosely cupped hand.
    area([(-1,25),(4,27),(4,39),(0,48),(-7,49),(-15,44),(-13,40),(-5,42)],'#a25a71')
    edge([(-14,40),(-9,43),(-11,46)],'#efbe83',2)
    area([(-13,40),(-18,39),(-21,36),(-22,36),(-21,40),(-25,39),(-24,41),(-18,44),(-13,44)],'#a96655')
    edge([(-23,39),(-18,41),(-14,41)],'#e7a77d')
    # Face in profile; the sun touches her brow, nose and cheek.
    area([(-4,7),(4,4),(12,9),(9,14),(7,18),(6,24),(2,26),(-1,23),(0,19),(-5,18),(-6,15),
          (-9,14),(-6,12)],'#a06551')
    area([(-3,8),(4,6),(7,8),(4,12),(3,16),(-1,19),(-5,17),(-5,15),(-8,14),(-5,12)],'#dd9d73')
    edge([(-5,9),(-2,9)],'#573e43')
    edge([(8,9),(11,13),(7,23)],'#eaba72',2)
    # Crown comb and gold hairpins rising behind the bun.
    oval(x+11,y+6,7,7,'#3b3339')
    area([(-5,8),(-6,2),(-3,4),(-4,-2),(0,2),(2,-5),(4,0),(7,-4),(6,3),(11,0),(8,6)],'#986d45')
    edge([(-5,5),(-4,2),(-2,5),(1,0),(2,-4),(4,2),(7,-2)],'#f6ce78')
    edge([(-5,7),(0,5),(5,5),(9,3)],'#ffe39a',2)
    for dx,dy in [(11,-1),(15,0),(18,2)]:
        edge([(dx,dy),(10,7)],'#d09d61')
        oval(x+dx,y+dy,1,1,'#ffe0a0')


def leaf_texture():
    tones = {'#285f56': ('#316558','#467761'), '#315f52': ('#376658','#4f795d'),
             '#407b70': ('#438174','#588b79'), '#4f837b': ('#54877d','#699387')}
    shades = {ImageColor.getrgb(base): pair for base,pair in tones.items()}
    for _ in range(21000):
        x,y = rng.randrange(W),rng.randrange(120,H)
        palette = shades.get(canvas.getpixel((x,y)))
        if palette:
            length=rng.randint(2,7)
            line([(x,y),(x+2,y-1),(x+length,y-1)],palette[0])
            if rng.random()<.23:
                line([(x+2,y-2),(x+min(length,4),y-2)],palette[1])


def branch():
    wood,light='#233e3b','#385550'
    line([(648,-4),(628,11),(611,23),(591,28),(576,42)],wood,6)
    line([(620,17),(610,5),(603,-6)],wood,4)
    line([(598,25),(589,18),(569,14)],wood,3)
    for ox,oy in [(605,9),(582,19),(596,30),(628,9),(572,38),(634,24)]:
        for _ in range(22):
            x=ox+rng.randint(-20,17); y=oy+rng.randint(-11,7)
            oval(x,y,rng.randint(2,6),rng.randint(2,4),rng.choice((wood,light,'#3d6057')))
        for _ in range(3):
            x=ox+rng.randrange(-15,8);y=oy+rng.randrange(-3,10)
            oval(x,y,2,1,'#d29389')
            pen.point((x-1,y-1),fill='#f6b8a0')


def flowers():
    for x in range(0,W,4):
        y=round(302-33*(abs(x-300)/345)**2+3*sin(x*.07))
        if x < 240 or x > 327:
            oval(x,y,rng.randrange(5,14),rng.randrange(4,10),'#163e3c')
            for _ in range(2):
                tip=(x+rng.randint(-10,10),y-rng.randint(6,19))
                poly([(x-2,y+2),(x-3,(y+tip[1])/2),tip,(x+3,y-3)],'#345c4b')
    for side,margin in [(1,-2),(-1,W+1)]:
        for _ in range(23):
            x=margin+side*rng.randint(-6,98)
            y=rng.randrange(263,303)
            dx=side*rng.randint(-11,17);dy=rng.randint(6,29)
            line([(x,y),(x+dx,y-dy)],'#777c55')
            for fx,fy in [(x+dx,y-dy),(x+dx-3,y-dy+6)]:
                oval(fx,fy,3,2,'#c97a7b')
                line([(fx-2,fy-1),(fx,fy-1)],'#f7b58f')
                pen.point((fx,fy),fill='#ffe3a1')


def main():
    sky()
    landscape()
    ravine()
    crossing()
    terrace()
    leaf_texture()
    princess()
    branch()
    flowers()
    canvas.save(OUTPUT, optimize=True)


if __name__=='__main__':
    main()
