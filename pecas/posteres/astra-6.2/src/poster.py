"""Desenha o cartaz vetorial, com geometria de revolução e gravura procedural."""
import math
import random
from html import escape
from pathlib import Path

rng = random.Random(207)
PI = math.pi
out = []
add = out.append
DARK = "#281c2a"
INK = "#30212b"
FAINT = "#89716f"
CREAM = "#fff0cc"
PAPER = "#f2e6cd"
GOLD = "#ffc365"
RED = "#ad402c"
TEAL = "#205c57"

# Flight reconstruction at the reference docking level, in SI units.
pressure, air_temperature, gravity = 50000, 300.0, 8.71
helium_mass, helium_molar_mass, air_molar_mass = 600, .0040026, .04345
ship_mass, bell_mass, maximum_thrust = 5850, 400, 2000
release_temperature = 306
gas_constant = 8.314462618
mass_before = ship_mass + helium_mass + bell_mass
mass_after = mass_before - bell_mass
lift_slope = helium_mass * air_molar_mass / helium_molar_mass / air_temperature
trim_limit = maximum_thrust / gravity
window_open = (mass_after + trim_limit) / lift_slope
window_close = (mass_before - trim_limit) / lift_slope

def volume(temperature):
    return helium_mass / helium_molar_mass * gas_constant * temperature / pressure

def margin(temperature, bell_on=True):
    return lift_slope * temperature - (mass_before if bell_on else mass_after)

def signed(value):
    return f"{value:+.0f}".replace("-", "−")

def n(x):
    return f"{x:.2f}".rstrip("0").rstrip(".") if not isinstance(x, str) else x

def attrs(args):
    return " ".join(f'{key.replace("_","-")}="{escape(str(value), quote=True)}"' for key, value in args.items())

def elem(tag, **kw):
    add(f'<{tag} {attrs(kw)}/>')

def rect(x,y,w,h,fill,**kw):
    elem("rect",x=n(x),y=n(y),width=n(w),height=n(h),fill=fill,**kw)

def line(x,y,xx,yy,col,w=1,**kw):
    elem("line",x1=n(x),y1=n(y),x2=n(xx),y2=n(yy),stroke=col,stroke_width=n(w),**kw)

def path(d,fill="none",stroke="none",w=1,**kw):
    elem("path",d=d,fill=fill,stroke=stroke,stroke_width=n(w),**kw)

def pts(coords):
    return "M"+" ".join(f"{n(x)},{n(y)}" for x,y in coords)

def curve(coords,stroke,w=1,**kw):
    path(pts(coords),stroke=stroke,w=w,**kw)

def poly(coords,fill,**kw):
    path(pts(coords)+"Z",fill,**kw)

def ellipse(x,y,rx,ry,fill,stroke="none",w=1,**kw):
    elem("ellipse",cx=n(x),cy=n(y),rx=n(rx),ry=n(ry),fill=fill,stroke=stroke,stroke_width=n(w),**kw)

def circle(x,y,r,fill,**kw):
    elem("circle",cx=n(x),cy=n(y),r=n(r),fill=fill,**kw)

def txt(x,y,s,size,f="sans",c=INK,space=0,anchor="start",**kw):
    add(f'<text x="{n(x)}" y="{n(y)}" font-family="{f}" font-size="{n(size)}" fill="{c}" letter-spacing="{n(space)}" text-anchor="{anchor}" {attrs(kw)}>{escape(s)}</text>')

def mono(x,y,s,size=13,c=INK,space=1.2,**kw):
    txt(x,y,s,size,"mono",c,space,**kw)

def lines(x,y,ss,size=23,lead=30,f="sans",c=INK):
    for i,s in enumerate(ss):
        txt(x,y+i*lead,s,size,f,c)

def mix(a,b,v):
    v=max(0,min(1,v))
    aa,bb=[tuple(int(s[i:i+2],16) for i in (1,3,5)) for s in (a,b)]
    return "#"+"".join(f"{round(i*(1-v)+j*v):02x}" for i,j in zip(aa,bb))

def g(attr):
    add("<g "+attr+">")

def end():
    add("</g>")

add('''<svg xmlns="http://www.w3.org/2000/svg" width="4950" height="7000" viewBox="0 0 1650 2333.333333" role="img" aria-labelledby="titulo descricao" lang="pt-BR">
<title id="titulo">O peso do sino</title>
<desc id="descricao">Na última travessia da estação flutuante Véspera, o hélio do aeróstato esfria. Um sino de bronze decide a chegada de seis pessoas. Ilustração, relato da travessia e balanço de sustentação.</desc>
<defs><style>''')
for fam,dr,file in [
    ("serifdisplay","DMSerifDisplay","DMSerifDisplay-Regular"),
    ("italic","DMSerifDisplay","DMSerifDisplay-Italic"),
    ("mono","IBMPlexMono","IBMPlexMono-Regular"),
    ("sans","IBMPlexSans","IBMPlexSans-Variable"),
    ("cond","BarlowCondensed","BarlowCondensed-SemiBold")]:
    axes='font-weight:100 700;font-stretch:75% 100%;' if fam=="sans" else ""
    add(f'@font-face{{font-family:{fam};src:url("../fontes/{dr}/{file}.ttf") format("truetype");{axes}}}')
add('''</style>
<linearGradient id="sky" x2="0.23" y2="1"><stop stop-color="#291d2c"/><stop offset=".42" stop-color="#372434"/><stop offset=".74" stop-color="#78413e"/><stop offset="1" stop-color="#dc7c4e"/></linearGradient>
<linearGradient id="brass"><stop stop-color="#7e412b"/><stop offset=".22" stop-color="#f1ae57"/><stop offset=".38" stop-color="#ffe08f"/><stop offset=".62" stop-color="#c88043"/><stop offset=".9" stop-color="#64392e"/><stop offset="1" stop-color="#ae6b40"/></linearGradient>
<linearGradient id="hull" x2=".15" y2="1"><stop stop-color="#9c6a50"/><stop offset=".5" stop-color="#47343a"/><stop offset="1" stop-color="#291e2a"/></linearGradient>
<radialGradient id="poente"><stop stop-color="#f9c17c" stop-opacity=".93"/><stop offset=".23" stop-color="#f8ad6b" stop-opacity=".77"/><stop offset=".55" stop-color="#e79560" stop-opacity=".48"/><stop offset="1" stop-color="#cd765a" stop-opacity="0"/></radialGradient>
<clipPath id="skycut"><rect width="1650" height="1100"/></clipPath>
</defs>''')

rect(0,0,1650,2334,PAPER)
g('clip-path="url(#skycut)"')
rect(0,0,1650,1100,"url(#sky)")
# Light scattered in the cloud deck. Sheared haze is strongest near the horizon.
ellipse(706,825,677,250,"url(#poente)")
sky_rng=random.Random(55)
for i in range(175):
    x=sky_rng.uniform(-210,1720)
    y=sky_rng.uniform(750 if x<615 else 697,884)
    span=sky_rng.triangular(30,285,70)
    rise=sky_rng.uniform(-7,4)
    d=f"M{n(x)} {n(y)}q{n(span*.47)} {n(rise-2)} {n(span)} {n(rise)}"
    path(d,stroke=sky_rng.choice(["#ffd392","#a35e54","#b97159"]),w=sky_rng.uniform(.4,1.3),opacity=sky_rng.uniform(.14,.43))

def ridge(x,base,a,seed):
    return base + a*(math.sin(x*.005+seed)*.7+math.sin(x*.015+seed*3)*.31+math.sin(x*.034-seed)*.14+math.sin(x*.071+seed)*.065)+.038*(800-x)
# Successive cloud banks carry fine engraved isobars.
# A smooth vortex deformation winds the cloud sheets into shear billows.
def advect(x,y):
    for xx,yy,rx,ry,turn in [
        (108,852,184,36,2.8),(516,888,151,39,-3.2),(796,919,192,41,3.65),
        (1363,802,194,34,-2.65),(1593,963,183,42,3.3),(279,1033,182,50,-3.8),
        (1117,1048,243,46,3.7),(687,1088,161,32,-2.4)]:
        u,v=(x-xx)/rx,(y-yy)/ry
        r=u*u+v*v
        if r<4:
            theta=turn*(1-r/4)**4
            c,s=math.cos(theta),math.sin(theta)
            x,y=xx+rx*(u*c-v*s),yy+ry*(u*s+v*c)
    return x,y
for j,(base,a,top,bottom) in enumerate([
    (753,16,"#aa6050","#a75d50"),(801,27,"#cc7958","#d1865a"),
    (867,38,"#d49a69","#c57b57"),(919,42,"#a26353","#95534e"),
    (977,50,"#84504c","#78444a"),(1023,29,"#65404a","#5b3542"),
    (1081,39,"#422a38","#3c2836")]):
    seq=list(range(-600,2251,3))
    def cloud(x):
        return ridge(x,base,a,j*.78)+a*.19*math.sin(.021*x+1.5*math.sin(x*.012+j))
    poly([advect(x,cloud(x)) for x in seq]+[(2252,1350),(-600,1350)],top)
    for k in range(1,42):
        x0=-601; x1=2253
        c=mix(bottom,"#ffd18c" if j<4 else "#c08168",rng.uniform(.12,.5))
        coords=[advect(x,cloud(x)+k*2.8+k*.46*math.sin(x*.009+k*.023)+.7*math.sin(.031*x+k*.1)) for x in seq if x0<x<x1]
        curve(coords,c,rng.uniform(.43,1.25),opacity=.72)
    curve([advect(x,cloud(x)) for x in seq],mix(top,"#ffda9c",.58),1.5)
# A distant platform: three lifting cells, gantry, docking boom, fine rigging.
def station(x,y):
    g(f'transform="translate({x},{y})"')
    shadow="#714447"; edge="#cb8f64"
    for cx,cy,r in [(-43,-35,27),(49,-29,28),(0,-52,42)]:
        ellipse(cx,cy,r,r*.58,shadow,edge,1.1)
        for factor in (.32,.63,.88):
            ellipse(cx,cy,r*factor,r*.57,"none",edge,.7)
        line(cx-r,cy,cx+r,cy,edge,.8)
        for dx in (-.81,-.42,.42,.81):
            line(cx+r*dx,cy+r*.35,cx+r*dx*.28,5,shadow,.9)
    poly([(-65,4),(60,4),(49,12),(-50,12)],shadow)
    # Occupied deck and open truss, silhouetted at the edge of the cloud bank.
    path("M-44 3L-38 -6H-12V-12H8V-5H37L44 3Z",shadow,edge,.7)
    for i in range(11):
        rect(-35+i*6.7,-3,3.3,2.7,edge)
    for i in range(12):
        xx=-49+i*8
        path(f"M{xx} 5l4 5l4 -5",stroke=edge,w=.65)
    line(5,-10,5,-29,shadow,1.3)
    circle(5,-29,1.3,"#ffd58b")
    line(-76,3,87,3,shadow,2);line(50,4,79,-6,shadow,1)
    line(76,3,76,-13,shadow,.9);end()
station(350,928)

# Hull of the main aerostat. Front hemisphere divided into inflated fabric gores.
cx,cy,rad,height=1121,127,376,574
N=13
def envelope(v,u):
    t=(u+.5)*PI
    # u in [-.5,.5]; offset allows the middle of a gore to face the observer.
    a=t-PI/2
    profile=(max(0,math.sin(PI*v))**.68)*(1.18-.37*v)
    bulge=1+.033*(math.sin((u+.5)*N*PI)**2)*max(0,math.sin(PI*v))**.35
    rr=rad*profile*bulge
    return (cx+rr*math.sin(a),cy+height*v-.105*rr*math.cos(a))
def surface(u0,u1,v0,v1,nu,nv):
    return ([envelope(v0,u0+(u1-u0)*i/nu) for i in range(nu)]+
            [envelope(v0+(v1-v0)*i/nv,u1) for i in range(nv)]+
            [envelope(v1,u1-(u1-u0)*i/nu) for i in range(nu)]+
            [envelope(v1-(v1-v0)*i/nv,u0) for i in range(nv)])
def color_surface(v,u,local):
    # Curvature across the cloth and a warm slant of afternoon light.
    bend=u*PI+(.22*math.cos(local*2*PI+.5))
    normal_y=.81*math.cos(PI*v)
    light=.55*math.cos(bend+.96)+.30*normal_y+.22*(1-v)-.19
    light+=.092*math.sin(local*PI)-.075*abs(2*local-1)**5
    light+=.035*math.sin((u+.5)*N*16)
    colors=[(-.78,"#362737"),(-.45,"#75413e"),(-.12,"#b55e42"),(.18,"#da854d"),(.44,"#f3ac5e"),(.67,"#ffd186"),(.97,"#ffe5a8")]
    for (z,c),(zz,cc) in zip(colors,colors[1:]):
        if light<zz:return mix(c,cc,(light-z)/(zz-z))
    return colors[-1][1]

# Broad tonal meshes. Hairline strokes on tiles close antialias cracks.
for j in range(N):
    for k in range(6):
        u0=-.5+(j+k/6)/N; u1=u0+1/(6*N)
        for i in range(28):
            v0=i/28;v1=(i+1)/28
            col=color_surface((v0+v1)/2,(u0+u1)/2,(k+.5)/6)
            poly(surface(u0,u1,v0,v1,2,3),col,stroke=col,w=.68)
# Copper underside and crown bands, using bands wrapped around the fabric.
def wrap(v0,v1,color,opacity=1):
    poly(surface(-.5,.5,v0,v1,220,10),color,opacity=opacity)
for v0,v1,col,opacity in [(0,.035,"#814d3e",.79),(.033,.039,"#f4bb74",1),(.805,.808,"#fbc982",.92),(.817,.822,"#633b38",.82),(.824,.838,"#794339",.59),(.84,.844,"#f7c380",.92),(.935,.941,"#f7c380",.84),(.954,1,"#50343a",.82)]:
    wrap(v0,v1,col,opacity)
# Thread laid down as individually curved strokes, with different hatch densities.
for j in range(N):
    u0=-.5+j/N
    for i in range(108):
        v=.044+i*.0084+rng.uniform(-.001,.001)
        fraction=rng.uniform(.19,.97)
        ustart=u0+rng.uniform(.01,1-fraction)/N
        coords=[envelope(v+(q/13)*.009,ustart+fraction*(q/13)/N) for q in range(14)]
        curve(coords,"#57363b",rng.uniform(.36,.78),opacity=.26 if j<8 else .43)
    for k in range(1,6):
        u=u0+k/(6*N)
        curve([envelope(v/100,u) for v in range(4,96)],"#fff0b7",.6,opacity=.26)
    # structural seams, golden piping and short stitches
    curve([envelope(i/120,u0) for i in range(1,120)],"#77443b",2.1)
    curve([envelope(i/120,u0+.0015) for i in range(1,120)],"#ffe39b",1.15,opacity=.9)
    curve([envelope(i/120,u0+.0037) for i in range(3,118)],"#794b3f",.65,stroke_dasharray="3 3")
for v in [.17,.32,.5,.675,.93]:
    for delta,co,ww in [(0,"#70443c",.95),(.0029,"#ffdb93",.62)]:
        curve([envelope(v+delta,-.5+i/230) for i in range(231)],co,ww,opacity=.68)
# Painted emblem of the Véspera fleet: a disc rising behind a stack of cloud bars.
def inkmark(coords,fill):
    poly([envelope(.425+y*.00109,-.047+x*.00059) for x,y in coords],fill)
mark="#663a33"
inkmark([(42*math.cos(a*PI/120),42*math.sin(a*PI/120)) for a in range(121,241)] + [(42,0),(-42,0)],mark)
for y,l in [(7,64),(16,53),(25,40),(34,24)]:
    inkmark([(-l,y),(l,y),(l-5,y+4),(-l+5,y+4)],mark)
# Pearl-sized highlights on the edge and lift-line attachment toggles.
for j in range(1,N):
    u=-.5+j/N
    x,y=envelope(.844,u)
    circle(x,y,2.3,"#563737");circle(x-.4,y-.75,1.1,"#ffe1a0")

# Ropes extend from separate reinforced tabs around the lower hemisphere.
gy=825
for j in range(1,14):
    u=-.5+(j-.5)/13
    sx,sy=envelope(.907,u)
    ax=cx+(.5+u)*112-56
    path(f"M{n(sx)},{n(sy)}Q{n((sx+ax)*.5)},{n((sy+gy)*.5+6)} {n(ax)},{gy}",stroke="#422f35",w=2.45)
    line(sx+.6,sy,ax+.6,gy,"#e7b57c",.87)
    ellipse(sx,sy,2.5,4,"#5e3c37","#dc9c63",.8)
# Collar, load ring, ladder and control gondola.
ellipse(cx,cy+height-2,16,4.6,"#553739",GOLD,1.4)
path(f"M{cx-11} {cy+height} l5 18 h12 l5 -18",fill="#583b3c",stroke="#cb935e",w=1)
line(cx-5,718,cx-9,821,"#a57c61",1.7);line(cx+4,718,cx+1,821,"#a57c61",1.7)
for i in range(19):
    yy=721+i*5.2; line(cx-5-i*.2,yy,cx+4-i*.15,yy,"#c18d65",1)
g(f'transform="translate({cx} {gy})"')
for dx in [-123,124]:
    # Ducted, reversible drive and struts.
    line(dx*.47,27,dx,18,"#412c32",5)
    line(dx*.63,36,dx,18,"#7c5042",2.7)
    ellipse(dx,18,26,7,"#453239","#f4bd77",2)
    ellipse(dx,17,20,4,"#211f29","#ae7354",1)
    path(f"M{dx-17} 16q12 -3 18 0q14 3 16 2q-15 2 -20 0Z",fill="#d6a575")
    rect(dx-4,16,8,10,"#76503d");circle(dx,16,2,"#ffe3a3")
path("M-91 12 Q-80 0 -60 -2 L48 -2 Q72 -1 89 16 L100 21 Q93 33 67 43 Q18 54 -43 46 Q-82 40 -96 24 Z","url(#hull)","#efbd7c",2)
path("M-97 23 Q-12 37 98 21 M-91 30 Q-2 45 92 26",stroke="#dea46d",w=1.2)
path("M-66 9 L-53 -17 L40 -17 L62 8Z","#654e48","#f3c88c",1.8)
for j in range(8):
    xx=-53+j*12.3
    path(f"M{xx} 5l3 -17h8l-1 18Z",fill=mix("#e9b879","#7d9b96",j/9),stroke="#46383c",w=1)
# Six small silhouettes behind the cabin glazing.
for j in (0,1,2,4,5,7):
    xx=-48+j*12.3
    head_y=-4.5+(j%3)*.7
    circle(xx,head_y,1.85,"#51413b")
    path(f"M{n(xx-3.7)} 4Q{n(xx-3.5)} {n(head_y+1.7)} {n(xx)} {n(head_y+1.7)}Q{n(xx+3)} {n(head_y+1.7)} {n(xx+3.9)} 4Z","#574439")
for i in range(31):
    circle(-80+i*5.4,29+6*math.sin(i/30*PI),.82,"#f6c88c")
for t in [-66,-38,34,65]:
    path(f"M{t} 26l7 15",stroke="#af7d59",w=1.1)
path("M-45 -18l5 -7h44l9 7Z","#42333a","#ce9c6d",1.2)
line(-16,-21,-16,-48,"#6e514a",1.4)
line(-16,-46,16,-18,"#d4a77b",.8)
path("M-4 49v9h9v-9","#7a523f","#ffcd85",1.4)
end()

# The bell is drawn with additional magnification in the manifest.
def bell(x,y,scale,section=False):
    g(f'transform="translate({x},{y}) scale({scale})"')
    path("M-7 2 q-2 -12 2 -15 q4 -3 7 2 l4 13 M-1 2q-1 -12 1 -13",stroke="#694433",w=3)
    ellipse(0,65,32,6,"#4b302e","#f5bd6f",1.25)
    path("M-31 63 Q-32 59 -27 55 C-17 48 -18 27 -14 17 Q-10 8 -6 7 L-6 3 Q0 0 7 3 L8 7 Q16 12 17 21 C20 33 17 46 29 55 L32 61 Q6 68 -31 63Z","url(#brass)","#55372e",1.35)
    for yy,ww in [(11,11),(15,13),(19,14),(46,21),(50,23),(56,28),(60,31)]:
        path(f"M{-ww} {yy} Q0 {yy+5} {ww} {yy}",stroke="#714b36",w=.9)
        path(f"M{-ww} {yy-1.3} Q0 {yy+3.5} {ww} {yy-1.3}",stroke="#ffd88c",w=.8)
    for i in range(21):
        a=i/20*PI
        path(f"M{n(15*math.cos(a))} 20 Q{n(14*math.cos(a))} 37 {n(21*math.cos(a))} 45",stroke="#724330",w=.42,opacity=.62)
    ellipse(0,64,31.8,4.4,"#573529","#e6a55c",1.1)
    if section:
        # Cut wall, cavity and striker are exposed on the right half of the elevation.
        path("M0 7Q11 8 14 20C18 37 16 49 29 58L31 64Q18 66 0 67Z","#8f624c","#52362f",.85)
        path("M0 13Q8 13 10 23C13 39 13 52 23 60Q10 61 0 62Z","#462f33")
        for i in range(8):
            yy=20+i*4.5
            xedge=12+max(0,(yy-34)*.31)
            line(xedge-1,yy+2,xedge+2,yy-1,"#f9cb85",.9)
        path("M2 19L9 48",stroke="#e1ad71",w=2.5)
        ellipse(10,53,3.8,5.1,"#d2a06a","#362932",.9)
        rect(0,12,7,7,"#d4a675",stroke="#4e3333",stroke_width=.8)
    if not section:
        path("M-1 62l.6 8",stroke="#97623c",w=2.4)
        ellipse(0,70,3,3.4,"#b8874d","#56382e",.85)
    end()
line(cx,gy+58,cx,920,CREAM,1.35)
bell(cx,924,.57)
end()

# Titling and the editorial navigation are overprinted on the landscape.
def fleetmark(x,y,col,s=1):
    g(f'transform="translate({x},{y}) scale({s})"')
    path("M-9 -1 A9 9 0 0 1 9 -1Z",col)
    for yy,ww in [(2,14),(5,11),(8,7)]:line(-ww,yy,ww,yy,col,1.4)
    end()
fleetmark(85,53,CREAM,1.05)
mono(119,59,"ANAIS DA ATMOSFERA",16,CREAM,2.3)
mono(1579,59,"VÊNUS   /   CADERNO DE VOO   /   LÂMINA 07",14,CREAM,1.5,anchor="end")
line(69,82,1581,82,"#a78178",1)
mono(72,144,"RELATO DE UMA EVACUAÇÃO",14,GOLD,2.1)
txt(61,296,"O peso",167,"serifdisplay",CREAM,-5.8)
txt(65,447,"do sino",172,"italic",GOLD,-5.8)
lines(74,513,["A névoa ácida corroeu as bolsas de gás","da estação Véspera. Seus seis moradores","embarcam com o sino que, há quarenta","anos, chama a tripulação para a mesa."],27.1,35,"sans",CREAM)
line(75,663,587,663,"#ca9a84",1)
for x,stat,label in [(75,"55 km","ALTITUDE"),(253,"50 kPa","PRESSÃO"),(449,"300 K","AR EXTERNO")]:
    txt(x,710,stat,39,"cond",CREAM,-.5)
    mono(x+1,736,label,11.7,CREAM,1.35)
for x in (227,421):line(x,680,x,731,"#be8979",.9)
# Leaders stay outside the airframe. The shoulder diameter is scaled from the
# volume of revolution, using the mean squared radius of the billowing fabric.
curve([(1442,278),(1484,244),(1580,244)],GOLD,1.3)
circle(1442,278,3,GOLD)
txt(1579,204,"≈ 29 m",33,"cond",CREAM,-.35,anchor="end")
mono(1579,232,"LARGURA MÁXIMA",12.6,CREAM,.7,anchor="end")
def plate(x,y,label,coords):
    width=len(label)*9.3+24
    curve(coords,CREAM,1.45)
    circle(*coords[0],2.8,CREAM)
    rect(x,y-20,width,28,DARK,opacity=.94)
    mono(x+12,y,label,14,CREAM,.8)
plate(1301,790,"HÉLICES REVERSÍVEIS",[(1248,840),(1285,784),(1302,784)])
plate(1191,984,"SINO  /  400 kg",[(1139,953),(1170,978),(1192,978)])
plate(87,985,"ESTAÇÃO VÉSPERA",[(296,931),(267,979),(235,979)])
# Three stages are positioned between the plate illustration and its reduction to data.
rect(0,1100,1650,262,DARK)
line(70,1101,1580,1101,"#d8996c",1.2)
for x in (570,1081):line(x,1134,x,1329,"#7f5f60",.9)
for x,no,label,title,body in [
    (71,"01","320 K   /   PARTIDA","O último turno",["A nave desatraca com o hélio aquecido","pela luz do dia. O sino vai sob a cabine,","preso a um gancho com microfone","de contato. Lia leva o gravador."]),
    (600,"02","306 K   /   SOLTURA","Um golpe no bronze",["Lia alinha a cabine à doca de Aurora.","As hélices já dão 90% da força máxima.","Ela liga o gravador, aciona o badalo","elétrico e abre o gancho."]),
    (1110,"03","300 K   /   CHEGADA","A voz que ficou",["O sino afunda. As hélices invertem o fluxo","e a cabine encosta no cais. Às seis horas,","o refeitório de Aurora ouve o bronze bater","e, logo depois, o estalo do gancho."])]:
    mono(x,1152,no,15,GOLD,.7)
    line(x+33,1146,x+69,1146,"#ba8c76",1.1)
    mono(x+83,1152,label,12.8,GOLD,1.15)
    txt(x,1210,title,42,"serifdisplay",CREAM,-1.25)
    lines(x,1250,body,21,27,"sans",CREAM)

# The thermal interval uses both signs of the reversible thrusters' static limit.
mono(72,1408,"MECÂNICA DA TRAVESSIA",14,RED,1.6)
txt(67,1480,"Uma janela de 2,7 K",75,"serifdisplay",INK,-2.6)
lines(73,1522,["O hélio esfria e encolhe. Soltar o sino cedo faria a nave subir acima da doca.",
                 "Esperar demais a faria cair. A faixa de soltura vai de 307,66 a 304,93 K."],
      23.1,29,"sans",INK)
line(1046,1395,1046,1558,"#b6a38b",1)
mono(1082,1408,"CONTRAÇÃO DO HÉLIO  /  50 kPa",13.6,INK,1)
for row,t in enumerate((320,300)):
    y=1458+row*66
    mono(1082,y,f"{t} K",16,INK,.3)
    quantity=f"{volume(t):,.0f}".replace(","," ")
    txt(1579,y,quantity+" m³",27,"cond",INK,0,anchor="end")
    line(1082,y+15,1579,y+15,"#a48b78",1.8,stroke_dasharray="2 3")
    rect(1082,y+10,497*volume(t)/volume(320),9,"#b77245" if row==0 else "#876759")
line(71,1579,1579,1579,"#ad9884",1.2)
line(1046,1599,1046,2012,"#b6a38b",1)
mono(73,1614,"FIG. 1   /   MARGEM ESTÁTICA (kg)",15,INK,.95)
# Both mass branches span the entire temperature range. Only the logged portions are solid.
for x,style,lab in [(615,"none","VOO DE LIA"),(805,"6 4","PROJEÇÃO")]:
    line(x,1609,x+33,1609,INK,2.7,stroke_dasharray=style)
    mono(x+43,1614,lab,12.8,INK,.8)
xL,xR=151,994
yT,yB=1660,1952
def gx(t):
    return xL+(320-t)/20*(xR-xL)
def gyplot(m):
    return yT+(550-m)/930*(yB-yT)
def point(t,loaded):
    return gx(t),gyplot(margin(t,loaded))
def graphlabel(x,y,s,color,anchor="start",size=15.1):
    mono(x,y,s,size,color,.16,anchor=anchor,style=f"paint-order:stroke;stroke:{PAPER};stroke-width:3;stroke-linejoin:round")
left,right=gx(window_open),gx(window_close)
y_hi,y_lo=gyplot(trim_limit),gyplot(-trim_limit)
rect(xL,yT,xR-xL,yB-yT,"#eddec5")
rect(xL,y_hi,xR-xL,y_lo-y_hi,"#f8eedb")
rect(left,yT,right-left,yB-yT,"#bdd3bf",opacity=.58)
for x in [left,right]:
    line(x,yT-3,x,yB,TEAL,.85,stroke_dasharray="2 4",opacity=.8)
curve([(left,yT-5),(left,yT-11),(right,yT-11),(right,yT-5)],TEAL,1.2)
mono((left+right)/2,yT-18,"JANELA DE SOLTURA",13,TEAL,.65,anchor="middle")
for m in [500,trim_limit,0,-trim_limit,-350]:
    y=gyplot(m)
    is_limit=abs(m)==trim_limit
    col="#8b6659" if is_limit else "#b6a18b"
    line(xL,y,xR,y,col,1.4 if is_limit or m==0 else .7,stroke_dasharray="7 4" if is_limit else ("none" if m==0 else "2 4"))
    mono(xL-13,y+5,signed(m) if m else "0",15.3,INK,0,anchor="end")
# Labels identify the direction of the force corresponding to each boundary.
graphlabel(xL+12,y_hi-6,"LIMITE PARA CONTER A SUBIDA",INK,size=12.6)
graphlabel(xL+12,y_lo+17,"LIMITE PARA CONTER A DESCIDA",INK,size=12.6)
q1=point(320,True)
q2=point(release_temperature,True)
q3=point(release_temperature,False)
q4=point(300,False)
q5=point(300,True)
q0=point(320,False)
curve([q0,q3],TEAL,2.5,stroke_dasharray="7 6",opacity=.85)
curve([q2,q5],INK,2.5,stroke_dasharray="7 6",opacity=.85)
curve([q1,q2],INK,4.7)
curve([q2,q3,q4],TEAL,4.7)
x,y=q3
poly([(x,gyplot(-3)-2),(x-7,gyplot(-3)+9),(x+7,gyplot(-3)+9)],TEAL)
for i,(pt,col) in enumerate([(q0,TEAL),(q1,INK),(q2,INK),(q3,TEAL),(q4,TEAL),(q5,INK)]):
    circle(*pt,4.2 if i in (0,5) else 5.1,PAPER,stroke=col,stroke_width=2.2)
graphlabel(q0[0]+13,q0[1]-6,"+497  SEM O SINO",TEAL)
graphlabel(q1[0]+12,q1[1]-11,"+97  COM O SINO",INK)
graphlabel(q2[0]-10,q2[1]-12,signed(margin(release_temperature)),INK,"end",17.5)
graphlabel(q3[0]+12,q3[1]-12,signed(margin(release_temperature,False)),TEAL,size=17.5)
graphlabel(q4[0]-1,q4[1]-11,signed(margin(300,False)),TEAL,"end",17.5)
graphlabel(q5[0]-1,q5[1]-11,signed(margin(300)),INK,"end",16.5)
graphlabel(x+15,gyplot(-76),"+400 kg",TEAL,size=17)
line(xL,yB,xR,yB,"#937d70",1.2)
for t in (320,315,310,306,300):
    x=gx(t)
    line(x,yB,x,yB+6,INK,1)
    mono(x,yB+25,str(t),16,TEAL if t==306 else INK,.1,anchor="middle")
mono((xL+xR)/2,2008,"TEMPERATURA DO HÉLIO (K)",13.5,INK,.9,anchor="middle")

# Manifest and sectional drawing of the object that changes the mass balance.
mono(1082,1614,"FIG. 2   /   MANIFESTO DE MASSA",15,INK,1)
txt(1078,1715,"400",86,"serifdisplay",RED,-2.7)
txt(1231,1715,"kg",43,"italic",RED,-1.1)
mono(1084,1745,"SINO DE VÉSPERA",14.3,INK,.9)
bell(1500,1658,1.45,section=True)
curve([(1515,1735),(1487,1761),(1421,1761)],"#795a48",1.05)
mono(1416,1766,"BADALO",12.4,INK,.55,anchor="end")
for i,(label,amount) in enumerate([
    ("Nave, tripulação e provisões",ship_mass),("Hélio",helium_mass),("Sino",bell_mass),
    ("Total ao partir",mass_before),("Total depois da soltura",mass_after)]):
    y=1815+i*42
    line(1082,y-28,1579,y-28,"#ae9d88",1.5 if i==3 else .75)
    txt(1082,y,label,21.2,"sans",INK)
    mono(1578,y,f"{amount:,d}".replace(","," ")+" kg",18.6,TEAL if i==4 else INK,.1,anchor="end")
line(71,2030,1579,2030,"#a7937f",1.2)
mono(73,2063,"MODELO À ALTURA DA DOCA",13.3,RED,.95)
lines(73,2090,["O envelope flexível encolhe 499 m³ e passa a deslocar 434 kg a menos de ar. A margem",
    "estática é a massa de ar deslocada menos a massa total a bordo. O cálculo usa gases ideais",
    "a 50 kPa, ar a 300 K e massas molares de 43,45 g/mol (ar local) e 4,0026 g/mol (hélio)."],18.7,26,"sans",INK)
line(1046,2052,1046,2145,"#b6a38b",1)
mono(1082,2063,"CONTROLE VERTICAL",13.3,RED,.95)
lines(1082,2095,["A 55 km, g ≈ 8,71 m/s². As hélices dão até 2,00 kN",
    "em cada sentido. Na soltura, o esforço passa de",
    "1,80 kN para cima a 1,69 kN para baixo."],18.6,24,"sans",INK)

# The pickup is attached to the hook: the bell resonance is physically disconnected
# 2.4 seconds after the strike. Columns show the peak magnitude within each bin.
rect(0,2168,1650,166,DARK)
fleetmark(87,2207,GOLD)
mono(121,2213,"ACERVO SONORO DE AURORA",13.5,GOLD,1.12)
txt(70,2278,"A chamada das seis.",53,"italic",CREAM,-1.25)
mono(74,2311,"GRAVADA EM VOO  /  REPRODUZIDA NO REFEITÓRIO",12.1,CREAM,.64)
x0,x1,baseline=710,1577,2254
t0,t1,release=-.15,3.0,2.4
def sound_x(t):
    return x0+(t-t0)/(t1-t0)*(x1-x0)
def pickup_signal(t):
    if t<0:
        return 0
    if t<release:
        return (math.sin(2*PI*195*t)*math.exp(-t/1.9)+.54*math.sin(2*PI*400*t)*math.exp(-t/.9)
                +.36*math.sin(2*PI*514*t)*math.exp(-t/.65)+.2*math.sin(2*PI*1071*t)*math.exp(-t/.23))
    dt=t-release
    return .88*math.exp(-dt/.032)*(math.sin(2*PI*770*dt)+.4*math.sin(2*PI*1702*dt))
line(x0,baseline,x1,baseline,"#96736e",1)
count=458
for i in range(count):
    dt=(t1-t0)/count
    t=t0+dt*i
    peak=max(abs(pickup_signal(t+dt*j/48)) for j in range(48))
    amp=peak*18.7
    if amp>.09:
        line(sound_x(t),baseline-amp,sound_x(t),baseline+amp,GOLD if t<release else "#f2c5a4",1.45)
for t,label in [(0,"0,0 s  /  BADALADA"),(release,"2,4 s  /  GANCHO ABERTO")]:
    x=sound_x(t)
    mono(x,2200,label,13,CREAM,.7)
    line(x,2208,x,2218,"#daaa7c",1.1)
for i in range(13):
    x=sound_x(i/4)
    line(x,2291,x,2298 if i%4==0 else 2295,"#b68978",1)
mono(x1,2313,"SINAL NO GANCHO   /   AMPLITUDE RELATIVA",12.3,CREAM,.7,anchor="end")
add("</svg>")
destination=Path(__file__).resolve().parent.parent/"poster.svg"
destination.write_text("\n".join(out), encoding="utf-8")
