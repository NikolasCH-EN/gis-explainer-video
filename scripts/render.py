#!/usr/bin/env python3
"""Reference renderer for the MAP LIES style (episode 01: Greenland vs Africa).

Programmatic vector animation: real Natural Earth outlines as flat stickers,
kinetic type, stamps, and captions synced to measured narration durations.
Landmass shapes only translate/scale/rotate, so coastlines never morph.

Expects a project directory containing:
  audio/timing.json       per-sentence narration timings (start/end/text)
  audio/*.mp3             narration segments referenced by timing.json
  data/countries-110m.json  world-atlas TopoJSON outlines

Usage: python3 render.py [project_dir]   (default: current directory)
Requires: Pillow, ffmpeg, a heavy sans font (set FONT below).
Adapt the scene functions per episode; the style system is reusable.
"""

import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
os.chdir(ROOT)
W, H, FPS = 1080, 1920, 24
timing = json.load(open('audio/timing.json'))
TOTAL = timing[-1]['end'] + 0.9

BLACK=(17,17,17); WHITE=(255,255,255); YELLOW=(255,212,0); BLUE=(36,56,255)
PINK=(255,45,120); CYAN=(0,200,255); GREEN=(0,200,110); RED=(230,25,25)
ORANGE=(255,122,0); NAVY=(10,16,60); CREAM=(255,246,220)
FONT='/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf'
_fonts={}
def font(s):
    if s not in _fonts: _fonts[s]=ImageFont.truetype(FONT,s)
    return _fonts[s]
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def bounce(x):
    x=clamp(x)
    if x<0.6: return ease(x/0.6)*1.12
    return 1.12-0.12*ease((x-0.6)/0.4)
def lerp(a,b,x): return a+(b-a)*x

# ---------- geography: real outlines from Natural Earth via world-atlas ----------
topo=json.load(open('data/countries-110m.json'))
tr=topo['transform']; sx,sy=tr['scale']; tx,ty=tr['translate']
arcs=[]
for arc in topo['arcs']:
    x=y=0; pts=[]
    for dx,dy in arc:
        x+=dx; y+=dy; pts.append((x*sx+tx, y*sy+ty))
    arcs.append(pts)
def ring(ids):
    pts=[]
    for i in ids:
        seg=arcs[i] if i>=0 else list(reversed(arcs[~i]))
        pts+=seg[1:] if pts else seg
    return pts
def polys(geom):
    if geom['type']=='Polygon': return [ring(r) for r in geom['arcs']]
    return [ring(r) for poly in geom['arcs'] for r in poly]
AFRICA_NAMES=set("""Algeria Angola Benin Botswana Burkina Faso Burundi Cameroon Central African Rep. Chad Comoros Congo Côte d'Ivoire Dem. Rep. Congo Djibouti Egypt Eq. Guinea Eritrea Ethiopia Gabon Gambia Ghana Guinea Guinea-Bissau Kenya Lesotho Liberia Libya Madagascar Malawi Mali Mauritania Morocco Mozambique Namibia Niger Nigeria Rwanda S. Sudan Senegal Sierra Leone Somalia Somaliland South Africa Sudan Swaziland Tanzania Togo Tunisia Uganda W. Sahara Zambia Zimbabwe""".split('|')) if False else {
'Algeria','Angola','Benin','Botswana','Burkina Faso','Burundi','Cameroon','Central African Rep.','Chad','Comoros','Congo',"Côte d'Ivoire",'Dem. Rep. Congo','Djibouti','Egypt','Eq. Guinea','Eritrea','Ethiopia','Gabon','Gambia','Ghana','Guinea','Guinea-Bissau','Kenya','Lesotho','Liberia','Libya','Madagascar','Malawi','Mali','Mauritania','Morocco','Mozambique','Namibia','Niger','Nigeria','Rwanda','S. Sudan','Senegal','Sierra Leone','Somalia','Somaliland','South Africa','Sudan','Swaziland','Tanzania','Togo','Tunisia','Uganda','W. Sahara','Zambia','Zimbabwe'}
shapes={}
for g in topo['objects']['countries']['geometries']:
    name=g['properties']['name']
    if name=='Greenland': shapes['greenland']=polys(g)
    if name in AFRICA_NAMES: shapes.setdefault('africa',[]).extend(polys(g))
print('greenland rings',len(shapes['greenland']),'africa rings',len(shapes['africa']))

_sticker_cache={}
def sticker(name, width, fill):
    key=(name,width,fill)
    if key in _sticker_cache: return _sticker_cache[key]
    ps=shapes[name]
    xs=[p[0] for r in ps for p in r]; ys=[p[1] for r in ps for p in r]
    minx,maxx,miny,maxy=min(xs),max(xs),min(ys),max(ys)
    # equirectangular with latitude squeeze so shapes look like familiar map
    kx=math.cos(math.radians((miny+maxy)/2))
    w=width; h=int(width*(maxy-miny)/((maxx-minx)*kx))
    pad=42
    mask=Image.new('L',(w+pad*2,h+pad*2),0); md=ImageDraw.Draw(mask)
    for r in ps:
        pts=[(pad+(x-minx)*kx/( (maxx-minx)*kx)*w, pad+(maxy-y)/(maxy-miny)*h) for x,y in r]
        if len(pts)>2: md.polygon(pts,fill=255)
    img=Image.new('RGBA',mask.size,(0,0,0,0))
    white=mask.filter(ImageFilter.MaxFilter(31))
    black=mask.filter(ImageFilter.MaxFilter(17))
    img.paste(WHITE+(255,),(0,0),white)
    img.paste(BLACK+(255,),(0,0),black)
    img.paste(fill+(255,),(0,0),mask)
    _sticker_cache[key]=img
    return img

def paste_c(base, layer, cx, cy, scale=1.0, rot=0):
    if scale!=1.0 or rot:
        nw=max(1,int(layer.width*scale)); nh=max(1,int(layer.height*scale))
        layer=layer.resize((nw,nh),Image.LANCZOS)
        if rot: layer=layer.rotate(rot,expand=True,resample=Image.BICUBIC)
    base.alpha_composite(layer,(int(cx-layer.width/2),int(cy-layer.height/2)))

# ---------- backgrounds ----------
_bg={}
def bg(color, pattern='dots'):
    key=(color,pattern)
    if key in _bg: return _bg[key].copy()
    img=Image.new('RGBA',(W,H),color+(255,)); d=ImageDraw.Draw(img)
    if pattern=='dots':
        dot=tuple(min(255,c+28) for c in color) if sum(color)<500 else tuple(max(0,c-26) for c in color)
        for yy in range(40,H,92):
            for xx in range(40+((yy//92)%2)*46,W,92):
                d.ellipse([xx-11,yy-11,xx+11,yy+11],fill=dot+(255,))
    elif pattern=='stripes':
        stripe=tuple(min(255,c+24) for c in color) if sum(color)<500 else tuple(max(0,c-22) for c in color)
        for i in range(-H,W,150):
            d.polygon([(i,H),(i+70,H),(i+70+H,0),(i+H,0)],fill=stripe+(255,))
    d.rectangle([14,14,W-14,H-14],outline=BLACK+(255,),width=10)
    _bg[key]=img
    return img.copy()

# ---------- text ----------
_text_cache={}
def text_layer(text,size,fill=BLACK,stroke=0,stroke_fill=WHITE,spacing=6):
    key=(text,size,fill,stroke,stroke_fill,spacing)
    if key in _text_cache: return _text_cache[key]
    f=font(size); tmp=Image.new('RGBA',(10,10)); d=ImageDraw.Draw(tmp)
    bb=d.multiline_textbbox((0,0),text,font=f,stroke_width=stroke,spacing=spacing,align='center')
    img=Image.new('RGBA',(int(bb[2]-bb[0])+40,int(bb[3]-bb[1])+40),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.multiline_text((20-bb[0],20-bb[1]),text,font=f,fill=fill+(255,),stroke_width=stroke,
                     stroke_fill=stroke_fill+(255,),spacing=spacing,align='center')
    _text_cache[key]=img
    return img
def slam(base,text,cx,cy,size,t0,t,fill=BLACK,stroke=0,stroke_fill=WHITE,rot=0):
    p=(t-t0)/0.28
    if p<0: return
    layer=text_layer(text,size,fill,stroke,stroke_fill)
    paste_c(base,layer,cx,cy,scale=lerp(1.7,1.0,ease(p)),rot=rot)
def chip(base,text,cx,cy,size=54,fill=BLACK,txt=WHITE,rot=0,scale=1.0):
    layer=text_layer(text,size,txt)
    pad=30
    box=Image.new('RGBA',(layer.width+pad*2,layer.height+pad),(0,0,0,0)); d=ImageDraw.Draw(box)
    d.rounded_rectangle([6,6,box.width-6,box.height-6],radius=26,fill=fill+(255,),outline=BLACK+(255,),width=7)
    box.alpha_composite(layer,(pad,pad//2))
    paste_c(base,box,cx,cy,scale=scale,rot=rot)
def stamp(base,text,cx,cy,t0,t,color=RED,size=170,rot=-12):
    p=(t-t0)/0.3
    if p<0: return
    layer=text_layer(text,size,color)
    box=Image.new('RGBA',(layer.width+90,layer.height+70),(0,0,0,0)); d=ImageDraw.Draw(box)
    d.rounded_rectangle([14,14,box.width-14,box.height-14],radius=30,outline=color+(255,),width=16)
    box.alpha_composite(layer,(45,35))
    paste_c(base,box,cx,cy,scale=lerp(2.2,1.0,ease(p)),rot=rot)

KEYS={'greenland','africa','lying','14','fourteen','mercator','equal-area','utm','gis','sacrifice','sacrifices','sphere','flat','poles','angles','projection'}
def subtitle(base,t):
    cur=None
    for s in timing:
        if s['start']-0.05<=t<=s['end']+0.1: cur=s; break
    if not cur: return
    words=cur['sub'].split(); lines=[]; line=[]
    f=font(58); tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    for w in words:
        trial=' '.join(line+[w])
        if tmp.textlength(trial,font=f)>880 and line:
            lines.append(line); line=[w]
        else: line.append(w)
    if line: lines.append(line)
    lh=74; bh=lh*len(lines)+44; y0=H-150-bh
    d=ImageDraw.Draw(base)
    d.rounded_rectangle([46,y0,W-46,y0+bh],radius=34,fill=BLACK+(238,))
    for li,line in enumerate(lines):
        widths=[tmp.textlength(w,font=f) for w in line]; sp=tmp.textlength(' ',font=f)
        x=(W-(sum(widths)+sp*(len(line)-1)))/2; y=y0+22+li*lh
        for w,wd in zip(line,widths):
            col=YELLOW if w.strip('.,!?').lower() in KEYS else WHITE
            d.text((x,y),w,font=f,fill=col+(255,))
            x+=wd+sp

def series_chip(base):
    chip(base,'MAP LIES',150,86,size=40,fill=BLACK,txt=YELLOW,rot=-3)

def graticule_rect(d,x0,y0,x1,y1,stretch=False,color=WHITE):
    d.rounded_rectangle([x0,y0,x1,y1],radius=26,fill=(90,180,255,255),outline=BLACK+(255,),width=10)
    for i in range(1,6):
        x=lerp(x0,x1,i/6); d.line([x,y0+8,x,y1-8],fill=color+(160,),width=5)
    for i in range(1,8):
        f=i/8
        if stretch: f=0.5+math.copysign(abs(f-0.5)**0.55/2,f-0.5) if f!=0.5 else 0.5
        y=lerp(y0,y1,f); d.line([x0+8,y,x1-8,y],fill=color+(160,),width=5)

def frame(t):
    S=[s['start'] for s in timing]  # sentence starts
    # ---------- SCENE 1 hook ----------
    if t<S[2]:
        img=bg(YELLOW,'dots')
        slam(img,'GREENLAND',W//2,215,138,-0.05,t,BLACK)
        slam(img,'IS LYING',W//2,375,150,0.16,t,RED,stroke=6,stroke_fill=WHITE)
        slam(img,'TO YOU',W//2,535,150,0.34,t,BLACK)
        bob=math.sin(t*3)*8
        paste_c(img,sticker('greenland',430,CYAN),285,1080+bob)
        paste_c(img,sticker('africa',430,PINK),790,1080-bob)
        chip(img,'GREENLAND',285,1470,46,BLACK,WHITE,rot=-2)
        chip(img,'AFRICA',790,1470,46,BLACK,WHITE,rot=2)
        stamp(img,'LIE',W//2,1080,S[1],t)
        return img
    # ---------- SCENE 2 twins ----------
    if t<S[3]:
        img=bg(BLUE,'stripes'); series_chip(img)
        p=ease((t-S[2])/0.35); sc=lerp(0.86,1.0,p)
        slam(img,'TWINS?',W//2,300,190,S[2],t,WHITE,stroke=8,stroke_fill=BLACK)
        paste_c(img,sticker('greenland',470,CYAN),275,1010,scale=sc)
        paste_c(img,sticker('africa',470,PINK),800,1010,scale=sc)
        slam(img,'=',W//2,1010,230,S[2]+0.5,t,YELLOW,stroke=10,stroke_fill=BLACK)
        for i,(x,y) in enumerate([(140,560),(940,540),(120,1420),(950,1440)]):
            slam(img,'?',x,y,150,S[2]+0.7+i*0.18,t,YELLOW,stroke=7,stroke_fill=BLACK,rot=(-14 if i%2 else 12))
        chip(img,'SAME SIZE??',W//2,1500,62,RED,WHITE,rot=-2)
        return img
    # ---------- SCENE 3 drag & shrink ----------
    if t<S[8]:
        img=bg(CREAM,'dots'); series_chip(img); d=ImageDraw.Draw(img)
        # latitude bands
        d.rectangle([24,180,W-24,560],fill=(190,225,255,255))
        d.rectangle([24,1120,W-24,1560],fill=(255,226,170,255))
        chip(img,'NORTH',135,215,40,NAVY,WHITE)
        for x in range(60,W-60,54):
            d.line([x,1240,x+30,1240],fill=RED+(255,),width=9)
        chip(img,'EQUATOR',W-190,1170,44,RED,WHITE)
        paste_c(img,sticker('africa',500,PINK),775,1010)
        chip(img,'AFRICA',775,1485,46,BLACK,WHITE) if t<S[5] or t>=S[7] else None
        drag=ease((t-S[3])/(S[5]-S[3]-0.2))
        gx=lerp(300,300,drag); gy=lerp(560,1240,drag); gw=lerp(440,150,drag)
        # trail
        for i in range(6):
            f=i/6
            if f<drag:
                yy=lerp(560,1240,f); d.ellipse([gx-13,yy-13,gx+13,yy+13],fill=BLACK+(120,))
        paste_c(img,sticker('greenland',int(gw//10*10),CYAN),gx,gy)
        if t<S[5]:
            slam(img,'DRAG IT DOWN',W//2,330,104,S[3],t,BLACK)
            if t>=S[4]: slam(img,'SHRINK!',300,880,96,S[4],t,RED,stroke=6,stroke_fill=WHITE,rot=-6)
        elif t<S[6]:
            slam(img,'14x BIGGER',W//2,330,150,S[5],t,RED,stroke=7,stroke_fill=WHITE)
            chip(img,'2.16M km²',300,1435,48,CYAN,BLACK)
            chip(img,'30.3M km²',775,1435,48,PINK,WHITE)
        elif t<S[7]:
            img=bg(PINK,'stripes'); series_chip(img)
            slam(img,'14x',W//2,760,430,S[6],t,WHITE,stroke=14,stroke_fill=BLACK)
            slam(img,'NOT A ROUNDING ERROR',W//2,1180,86,S[6]+0.55,t,YELLOW,stroke=6,stroke_fill=BLACK)
            paste_c(img,sticker('greenland',150,CYAN),300,1450)
            paste_c(img,sticker('africa',330,PINK),790,1400)
        else:
            slam(img,'SAME GREENLAND.',W//2,330,104,S[7],t,BLACK)
            slam(img,'DIFFERENT SIZE.',W//2,455,104,S[7]+0.8,t,RED,stroke=6,stroke_fill=WHITE)
            # ghost of the inflated size
            ghost=sticker('greenland',440,CYAN)
            alpha=ghost.split()[3].point(lambda a:int(a*0.5)); ghost.putalpha(alpha)
            paste_c(img,ghost,300,950)
            paste_c(img,sticker('greenland',150,CYAN),300,1240)
            chip(img,'MAP SAYS',300,700,42,BLACK,YELLOW,rot=-3)
            chip(img,'REALITY',300,1410,42,GREEN,WHITE,rot=2)
        return img
    # ---------- SCENE 4 flattening ----------
    if t<S[14]:
        if t<S[9]:  # blame
            img=bg(BLUE,'dots'); series_chip(img); d=ImageDraw.Draw(img)
            slam(img,'BLAME THE',W//2,300,140,S[8],t,WHITE,stroke=8,stroke_fill=BLACK)
            slam(img,'FLATTENING',W//2,460,140,S[8]+0.35,t,YELLOW,stroke=8,stroke_fill=BLACK)
            cx,cy,r=W//2,1080,380
            d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(70,170,255,255),outline=BLACK+(255,),width=12)
            for f in (0.35,0.65,1.0):
                d.ellipse([cx-r*f,cy-r,cx+r*f,cy+r],outline=WHITE+(170,),width=6)
            for f in (-0.55,0,0.55):
                yy=cy+f*r; half=r*math.sqrt(1-f*f)
                d.line([cx-half,yy,cx+half,yy],fill=WHITE+(170,),width=6)
            paste_c(img,sticker('africa',330,PINK),cx+60,cy+90)
            paste_c(img,sticker('greenland',210,CYAN),cx-190,cy-240)
            return img
        if t<S[10]:  # sphere vs flat
            img=bg(YELLOW,'stripes'); series_chip(img); d=ImageDraw.Draw(img)
            d.ellipse([90,560,490,960],fill=(70,170,255,255),outline=BLACK+(255,),width=12)
            for f in (0.4,0.75):
                d.ellipse([290-200*f,560,290+200*f,960],outline=WHITE+(180,),width=6)
            d.line([90,760,490,760],fill=WHITE+(180,),width=6)
            paste_c(img,sticker('africa',210,PINK),300,800)
            chip(img,'SPHERE',290,1080,58,BLACK,WHITE)
            d.rounded_rectangle([620,520,970,1180],radius=44,fill=WHITE+(255,),outline=BLACK+(255,),width=12)
            graticule_rect(d,650,600,940,1020)
            paste_c(img,sticker('africa',190,PINK),795,820)
            chip(img,'FLAT SCREEN',795,1280,52,BLACK,YELLOW)
            slam(img,'VS',W//2,830,130,S[9]+0.4,t,RED,stroke=8,stroke_fill=WHITE)
            slam(img,'ONE OF THESE IS LYING',W//2,1430,72,S[9]+1.1,t,BLACK)
            return img
        if t<S[11]:  # flatten animation
            img=bg(CREAM,'dots'); series_chip(img); d=ImageDraw.Draw(img)
            p=ease((t-S[10])/(S[11]-S[10]-0.15))
            slam(img,'SOMETHING HAS TO GIVE',W//2,300,74,S[10],t,BLACK)
            # peel strips: circle -> rectangle
            cx,cy=W//2,980
            for i in range(9):
                f=(i-4)/4
                gx=cx+f*330; gw=64
                gh=640*math.sqrt(max(0.08,1-f*f*0.92))
                rx=cx+f*430; rh=760
                x=lerp(gx,rx,p); h=lerp(gh,rh,p); w=lerp(gw,104,p)
                col=(70,170,255) if i%2==0 else (40,140,240)
                d.rounded_rectangle([x-w/2,cy-h/2,x+w/2,cy+h/2],radius=26,fill=col+(255,),outline=BLACK+(255,),width=6)
            paste_c(img,sticker('greenland',int(lerp(230,360,p)//10*10),CYAN),cx-250,cy-230)
            paste_c(img,sticker('africa',300,PINK),cx+90,cy+130)
            if p>0.75: chip(img,'STRETCHED!',cx-250,cy-520,58,RED,WHITE,rot=-5)
            return img
        if t<S[12]:  # mercator angles
            img=bg(GREEN,'dots'); series_chip(img); d=ImageDraw.Draw(img)
            slam(img,'MERCATOR',W//2,290,160,S[11],t,WHITE,stroke=9,stroke_fill=BLACK)
            graticule_rect(d,110,560,970,1300)
            paste_c(img,sticker('africa',330,PINK),640,980)
            paste_c(img,sticker('greenland',300,CYAN),320,760)
            d.line([180,1240,900,640],fill=RED+(255,),width=16)
            d.polygon([(900,640),(838,650),(872,706)],fill=RED+(255,),outline=BLACK+(255,))
            chip(img,'ANGLES: TRUE!',W//2,1440,64,BLACK,YELLOW,rot=-2)
            return img
        if t<S[13]:  # inflates poles
            img=bg(PINK,'stripes'); series_chip(img); d=ImageDraw.Draw(img)
            slam(img,'BUT NEAR THE POLES...',W//2,290,96,S[12],t,WHITE,stroke=7,stroke_fill=BLACK)
            graticule_rect(d,110,520,970,1330,stretch=True)
            big=sticker('greenland',430,CYAN).resize((640,430),Image.LANCZOS)
            paste_c(img,big,430,800)
            paste_c(img,sticker('africa',300,PINK),720,1120)
            for x0,x1 in [(150,60),(710,830)]:
                d.line([x0,800,x1,800],fill=YELLOW+(255,),width=18)
                d.polygon([(x1,800),(x1+(40 if x1>x0 else -40),768),(x1+(40 if x1>x0 else -40),832)],fill=YELLOW+(255,))
            chip(img,'INFLATED!',W//2,1470,76,RED,WHITE,rot=-3)
            return img
        # super-sized
        img=bg(YELLOW,'dots'); series_chip(img)
        slam(img,'WAY UP NORTH',W//2,300,118,S[13],t,BLACK)
        p=bounce((t-S[13]-0.9)/0.5)
        paste_c(img,sticker('greenland',620,CYAN),W//2,980,scale=max(0.01,p))
        chip(img,'SUPER-SIZED',W//2,1470,84,RED,WHITE,rot=-3)
        return img
    # ---------- SCENE 5 the trade ----------
    if t<S[16]:
        if t<S[15]:
            img=bg(NAVY,'dots'); series_chip(img)
            slam(img,'THE TRADE',W//2,300,150,S[14],t,WHITE,stroke=8,stroke_fill=BLACK)
            items=[('AREA',CYAN),('ANGLES',YELLOW),('DISTANCE',PINK)]
            for i,(label,col) in enumerate(items):
                y=640+i*300
                chip(img,label,W//2,y,96,col,BLACK,rot=(-2 if i%2 else 2))
                slam(img,'X',W//2+330,y,150,S[14]+0.6+i*0.55,t,RED,stroke=8,stroke_fill=WHITE)
            slam(img,'NOBODY KEEPS EVERYTHING',W//2,1500,70,S[14]+2.2,t,YELLOW,stroke=5,stroke_fill=BLACK)
            return img
        img=bg(CREAM,'stripes'); series_chip(img)
        slam(img,'IN GIS,',W//2,320,150,S[15],t,BLACK)
        slam(img,'PICK YOUR',W//2,600,150,S[15]+0.8,t,BLUE,stroke=7,stroke_fill=WHITE)
        slam(img,'SACRIFICE',W//2,880,170,S[15]+1.3,t,RED,stroke=8,stroke_fill=WHITE)
        paste_c(img,sticker('greenland',230,CYAN),300,1280)
        paste_c(img,sticker('africa',300,PINK),770,1260)
        chip(img,'NOT THE PRETTIEST',W//2,1520,56,BLACK,YELLOW,rot=-2)
        return img
    # ---------- SCENE 6 three hard cuts ----------
    if t<S[19]:
        if t<S[17]:
            img=bg(PINK,'dots'); series_chip(img); d=ImageDraw.Draw(img)
            slam(img,'MEASURING AREA?',W//2,300,104,S[16],t,WHITE,stroke=8,stroke_fill=BLACK)
            slam(img,'EQUAL-AREA',W//2,470,140,S[16]+1.2,t,YELLOW,stroke=9,stroke_fill=BLACK)
            paste_c(img,sticker('africa',520,PINK),700,1080)
            paste_c(img,sticker('greenland',170,CYAN),250,1240)
            for x in range(120,980,86):
                d.line([x,1500,x,1546],fill=BLACK+(255,),width=8)
            d.line([100,1500,990,1500],fill=BLACK+(255,),width=8)
            return img
        if t<S[18]:
            img=bg(BLUE,'stripes'); series_chip(img); d=ImageDraw.Draw(img)
            slam(img,'NAVIGATING?',W//2,300,140,S[17],t,WHITE,stroke=8,stroke_fill=BLACK)
            slam(img,'MERCATOR',W//2,470,150,S[17]+0.9,t,YELLOW,stroke=9,stroke_fill=BLACK)
            cx,cy,r=W//2,1080,330
            d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=WHITE+(255,),outline=BLACK+(255,),width=12)
            for ang in range(0,360,45):
                a=math.radians(ang); d.line([cx,cy,cx+r*0.88*math.cos(a),cy+r*0.88*math.sin(a)],fill=BLACK+(255,),width=7)
            d.polygon([(cx,cy-r*0.8),(cx-52,cy),(cx+52,cy)],fill=RED+(255,),outline=BLACK+(255,))
            d.polygon([(cx,cy+r*0.8),(cx-52,cy),(cx+52,cy)],fill=NAVY+(255,),outline=BLACK+(255,))
            chip(img,'N',cx,cy-r-10,64,RED,WHITE)
            return img
        img=bg(GREEN,'dots'); series_chip(img); d=ImageDraw.Draw(img)
        slam(img,'BUILDING LOCALLY?',W//2,300,100,S[18],t,WHITE,stroke=8,stroke_fill=BLACK)
        slam(img,'UTM',W//2,480,200,S[18]+1.1,t,YELLOW,stroke=10,stroke_fill=BLACK)
        # city grid
        for r in range(4):
            for c in range(4):
                x0=150+c*200; y0=760+r*180
                col=[CREAM,YELLOW,CYAN,WHITE][(r+c)%4]
                d.rounded_rectangle([x0,y0,x0+168,y0+148],radius=18,fill=col+(255,),outline=BLACK+(255,),width=8)
        px,py=640,1010
        d.ellipse([px-46,py-110,px+46,py-18],fill=RED+(255,),outline=BLACK+(255,),width=8)
        d.polygon([(px-34,py-40),(px+34,py-40),(px,py+44)],fill=RED+(255,))
        d.ellipse([px-17,py-81,px+17,py-47],fill=WHITE+(255,))
        return img
    # ---------- SCENE 7 ending ----------
    img=bg(YELLOW,'dots'); series_chip(img)
    if t<S[20]:
        paste_c(img,sticker('africa',460,PINK),720,760)
        paste_c(img,sticker('greenland',160,CYAN),255,880)
        # LIE flips to BUSTED
        p=clamp((t-S[19]-0.4)/0.7)
        if p<0.5:
            layer=text_layer('LIE',170,RED)
            box=Image.new('RGBA',(layer.width+90,layer.height+70),(0,0,0,0)); d=ImageDraw.Draw(box)
            d.rounded_rectangle([14,14,box.width-14,box.height-14],radius=30,outline=RED+(255,),width=16)
            box.alpha_composite(layer,(45,35))
            paste_c(img,box,W//2,760,scale=1.0,rot=-12)
            # squash horizontally to fake flip
            # (drawn full; flip handled by BUSTED slam below)
        stamp(img,'BUSTED',W//2,760,S[19]+0.75,t,color=GREEN,size=150,rot=-8)
        slam(img,'EVERY MAP SACRIFICES SOMETHING',W//2,1240,54,S[19]+0.2,t,BLACK)
        return img
    if t<S[21]:
        slam(img,'NEXT TIME A MAP',W//2,560,110,S[20],t,BLACK)
        slam(img,'LOOKS TOO NEAT...',W//2,720,110,S[20]+0.7,t,RED,stroke=6,stroke_fill=WHITE)
        paste_c(img,sticker('greenland',380,CYAN),300,1260)
        paste_c(img,sticker('africa',380,PINK),790,1260)
        return img
    slam(img,'WHAT DID',W//2,420,160,S[21],t,BLACK)
    slam(img,'YOUR MAP',W//2,610,160,S[21]+0.35,t,BLUE,stroke=7,stroke_fill=WHITE)
    slam(img,'SACRIFICE?',W//2,820,170,S[21]+0.7,t,RED,stroke=8,stroke_fill=WHITE)
    paste_c(img,sticker('greenland',150,CYAN),260,1300)
    paste_c(img,sticker('africa',320,PINK),770,1260)
    chip(img,'MAP LIES',W//2,1520,64,BLACK,YELLOW,rot=-2)
    return img

# ---------- narration + music ----------
inputs=[]; filt=[]
for i,s in enumerate(timing,1):
    inputs+=['-i',f'audio/s{i:02d}.mp3']
    delay=int(s['start']*1000)
    filt.append(f"[{i-1}:a]adelay={delay}|{delay}[a{i}]")
filt.append(''.join(f'[a{i}]' for i in range(1,len(timing)+1))+f'amix=inputs={len(timing)}:normalize=0,apad=whole_dur={TOTAL:.2f}[narr]')
subprocess.run(['ffmpeg','-v','error','-y']+inputs+['-filter_complex',';'.join(filt),'-map','[narr]','audio/narration_en.wav'],check=True)

out='map-lies-ep1-en.mp4'
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
     '-i','audio/narration_en.wav','-i','../audio/music.mp3',
     '-filter_complex','[2:a]volume=0.07,afade=t=out:st=%.2f:d=1.5[mus];[1:a][mus]amix=inputs=2:normalize=0[aout]'%(TOTAL-1.6),
     '-map','0:v','-map','[aout]','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','fast',
     '-c:a','aac','-b:a','160k','-t',f'{TOTAL:.2f}',out]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
n=int(TOTAL*FPS)
for i in range(n):
    t=i/FPS
    img=frame(t)
    subtitle(img,t)
    proc.stdin.write(img.convert('RGB').tobytes())
    if i%240==0: print(i,'/',n,flush=True)
proc.stdin.close(); proc.wait()
print('done',out,TOTAL)
