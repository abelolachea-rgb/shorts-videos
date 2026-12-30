import sys,re,math,random,subprocess,os,json,wave,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,"/home/user/voz")
from guion import G
W,H,F,SR=1920,1080,30,24000
FP="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
ft=functools.lru_cache(None)(lambda s:ImageFont.truetype(FP,s))
WH=(255,255,255);Y=(255,214,64);GR=(170,180,205);R=(255,110,100);V=(110,225,150)
CAPS=list(dict.fromkeys(g[0] for g in G)); PAL=[((30,52,96),(44,74,130)),((22,92,100),(32,116,124)),((38,84,60),(52,110,80)),((92,44,40),(122,60,52)),((70,48,110),(94,66,146)),((120,52,24),(150,70,34)),((24,70,120),(34,92,152)),((36,36,52),(56,56,80)),((104,34,58),(134,48,76)),((20,88,74),(30,112,94)),((30,52,96),(44,74,130))]
def es(v,d=0): return f"{v:,.{d}f}".replace(",","_").replace(".",",").replace("_",".")
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def T(d,x,y,s,z,c=WH,mw=1700,a="mm"):
    while ft(z).getlength(s)>mw: z-=4
    d.text((x,y),s,font=ft(z),fill=c,anchor=a)
# --- dibujos (centro x, base y, escala)
def persona(d,x,y,k=1,c=WH,feliz=True):
    d.ellipse((x-38*k,y-250*k,x+38*k,y-174*k),fill=c); d.rounded_rectangle((x-48*k,y-165*k,x+48*k,y-65*k),int(24*k),fill=c)
    d.rectangle((x-36*k,y-70*k,x-8*k,y),fill=c); d.rectangle((x+8*k,y-70*k,x+36*k,y),fill=c)
def casa(d,x,y,k=1,c=WH):
    d.polygon([(x-120*k,y-120*k),(x,y-220*k),(x+120*k,y-120*k)],fill=R); d.rectangle((x-95*k,y-120*k,x+95*k,y),fill=c); d.rectangle((x-22*k,y-70*k,x+22*k,y),fill=(90,60,50)); d.rectangle((x+42*k,y-90*k,x+76*k,y-56*k),fill=(120,190,240)); d.rectangle((x-76*k,y-90*k,x-42*k,y-56*k),fill=(120,190,240))
def coche(d,x,y,k=1,c=Y):
    d.polygon([(x-70*k,y-70*k),(x-42*k,y-118*k),(x+42*k,y-118*k),(x+78*k,y-70*k)],fill=(150,205,240)); d.rounded_rectangle((x-130*k,y-75*k,x+130*k,y-22*k),int(20*k),fill=c)
    for o in(-75,75): d.ellipse((x+(o-26)*k,y-48*k,x+(o+26)*k,y+4*k),fill=(25,25,30)); d.ellipse((x+(o-11)*k,y-33*k,x+(o+11)*k,y-11*k),fill=GR)
def regalo(d,x,y,k=1): d.rectangle((x-90*k,y-150*k,x+90*k,y),fill=R); d.rectangle((x-14*k,y-150*k,x+14*k,y),fill=Y); d.rectangle((x-105*k,y-185*k,x+105*k,y-145*k),fill=(255,140,130)); d.ellipse((x-60*k,y-235*k,x,y-183*k),outline=Y,width=int(12*k)); d.ellipse((x,y-235*k,x+60*k,y-183*k),outline=Y,width=int(12*k))
def alerta(d,x,y,k=1): d.polygon([(x-190*k,y),(x,y-330*k),(x+190*k,y)],fill=Y); d.text((x,y-118*k),"!",font=ft(int(210*k)),fill=(40,30,20),anchor="mm")
IC={"casa":lambda d,x,y,k:casa(d,x,y,k*1.5),"coche":lambda d,x,y,k:coche(d,x,y,k*1.5),"gente":lambda d,x,y,k:[persona(d,x+o*95*k,y-(0 if o else 0),k*(1.35 if o==0 else 1.1),WH if o==0 else GR) for o in(-1,1,0)],"regalo":lambda d,x,y,k:regalo(d,x,y,k*1.4),"alerta":lambda d,x,y,k:alerta(d,x,y,k*1.5)}
S0=790 # suelo
def suelo(d,c): d.rectangle((0,S0,W,H),fill=c)
PELO={"ana":(250,190,80),"leo":(35,30,40),"senor":(200,200,210),"rey":(230,230,235),"x":(90,70,60)}
ROPA={"ana":(240,95,120),"leo":(70,170,235),"senor":(40,40,50),"rey":(150,50,170),"x":(170,180,205)}
PIEL=(245,200,165); N=(35,30,40)
def pj(d,x,y,k,q,g="feliz",t=0):
    """personaje: x centro, y suelo; mide ~420*k"""
    def e(a,b,c,f,col): d.ellipse((x+a*k,y+b*k,x+c*k,y+f*k),fill=col)
    b=math.sin(t*3)*4; R_=ROPA[q]
    for o in(-1,1): d.rounded_rectangle((x+o*32*k-20*k,y-120*k,x+o*32*k+20*k,y),int(8*k),fill=(50,55,85) if q!="rey" else R_)
    d.rounded_rectangle((x-78*k,y-(255+b)*k,x+78*k,y-90*k),int(38*k),fill=R_)
    for o in(-1,1):
        sube=70 if g=="feliz" and q!="senor" else -50
        d.line((x+o*68*k,y-(225+b)*k,x+o*112*k,y-(225+b+sube)*k),fill=R_,width=max(1,int(34*k))); e(o*112-20,-(225+b+sube)-20,o*112+20,-(225+b+sube)+20,PIEL)
    B=-b
    if q=="ana": [d.rounded_rectangle((x+o*76*k-24*k,y+(-385+B)*k,x+o*76*k+24*k,y+(-215+B)*k),int(22*k),fill=PELO[q]) for o in(-1,1)]
    e(-78,-420+B,78,-258+B,PIEL)
    if q!="senor": d.pieslice((x-82*k,y+(-440+B)*k,x+82*k,y+(-300+B)*k),180,360,fill=PELO[q])
    else: d.rectangle((x-105*k,y+(-405+B)*k,x+105*k,y+(-388+B)*k),fill=N); d.rectangle((x-62*k,y+(-490+B)*k,x+62*k,y+(-400+B)*k),fill=N); d.rectangle((x-62*k,y+(-425+B)*k,x+62*k,y+(-408+B)*k),fill=R)
    if q=="rey": d.polygon([(x-72*k,y+(-400+B)*k),(x-80*k,y+(-490+B)*k),(x-38*k,y+(-440+B)*k),(x,y+(-505+B)*k),(x+38*k,y+(-440+B)*k),(x+80*k,y+(-490+B)*k),(x+72*k,y+(-400+B)*k)],fill=Y); d.pieslice((x-66*k,y+(-350+B)*k,x+66*k,y+(-215+B)*k),0,180,fill=PELO[q])
    ce=(t%3.1)<.12
    for o in(-1,1):
        if ce: d.line((x+(o*30-11)*k,y+(-345+B)*k,x+(o*30+11)*k,y+(-345+B)*k),fill=N,width=max(1,int(5*k)))
        else: e(o*30-10,-358+B,o*30+10,-332+B,N)
        if g=="duda": d.line((x+(o*30-16)*k,y+(-378+B-o*7)*k,x+(o*30+16)*k,y+(-378+B-o*7)*k),fill=N,width=max(1,int(7*k)))
    c=(x-28*k,y+(-326+B)*k,x+28*k,y+(-286+B)*k)
    if g=="duda": d.line((x-20*k,y+(-298+B)*k,x+22*k,y+(-303+B)*k),fill=N,width=max(1,int(7*k)))
    elif g=="triste": d.arc((c[0],c[1]+20*k,c[2],c[3]+20*k),190,350,fill=N,width=max(1,int(7*k)))
    elif g=="risa": d.pieslice(c,0,180,fill=(150,40,50))
    else: d.arc(c,15,165,fill=N,width=max(1,int(7*k)))
def moneda(d,x,y,r,s="1¢"): d.ellipse((x-r,y-r,x+r,y+r),fill=(150,85,40)); d.ellipse((x-r*.86,y-r*.86,x+r*.86,y+r*.86),fill=(205,125,65)); r>14 and d.text((x,y),s,font=ft(int(r*.8)),fill=(110,55,25),anchor="mm")
def maletin(d,x,y,k,s="1 M $"): d.arc((x-45*k,y-175*k,x+45*k,y-95*k),180,360,fill=N,width=int(14*k)); d.rounded_rectangle((x-130*k,y-135*k,x+130*k,y+20*k),int(16*k),fill=(120,75,45)); d.rectangle((x-130*k,y-70*k,x+130*k,y-58*k),fill=(80,50,30)); d.text((x,y-20*k),s,font=ft(int(52*k)),fill=Y,anchor="mm")
def cent(n): return .01*2**(n-1)
def din(v): return es(math.floor(v)) +" $" if v>=1000 else (es(v,2)+" $" if v>=1 else f"{round(v*100)} ¢")
def visual(d,v,t,D,c2):
    k=v[0]; e=ease(t/.5); p=min(1,t/max(.1,D*.55)); q=ease(p)
    if k=="puerta":
        suelo(d,c2); d.rectangle((1130,150,1480,S0),fill=(95,60,40)); a=ease((t-.8)/.7); d.rectangle((1155,175,1455,S0),fill=(255,232,170)); 
        if a>.3: pj(d,1305,S0,1.15,"senor","feliz",t)
        d.polygon([(1155,175),(1155+300*(1-a)+30*a,175-0),(1155+300*(1-a)+30*a,S0),(1155,S0)],fill=(150,95,60))
        pj(d,420,S0,1.15,"ana","feliz" if a>.5 else "duda",t); pj(d,740,S0,1.15,"leo","duda",t+1)
        if t<1: T(d,1300,95,"¡TOC, TOC!",80,Y)
    elif k=="dial":
        suelo(d,c2); q=v[1]; pj(d,480,S0+40,1.5,q,"feliz" if int(t*6)%2 else "risa",t); z=ease(t/.35); bx=(800,190,1800,560)
        if z>.3:
            d.polygon([(815,390),(700,420),(815,460)],fill=WH); d.rounded_rectangle(bx,50,fill=WH); L=[];l=""
            for w in v[2].split():
                if ft(72).getlength(l+" "+w)>900: L.append(l); l=w
                else: l=(l+" "+w).strip()
            L.append(l)
            for i,x in enumerate(L): T(d,1300,375+(i-(len(L)-1)/2)*88,x,72,N)
    elif k=="corre":
        suelo(d,c2); x=300+1500*max(0,(t-.6)/2.2)**1.6; pj(d,1000,S0,1.3,"leo","duda",t)
        for i in range(4): d.line((x-170-i*30,S0-300+i*70,x-330-i*30,S0-300+i*70),fill=WH,width=8)
        pj(d,x,S0-abs(math.sin(t*12))*30,1.3,"ana","risa",t); maletin(d,x+150,S0-120-abs(math.sin(t*12))*30,.9)
    elif k=="cara":
        z=1.9+.12*min(1,t/3); pj(d,W/2,S0+330,z*1.1,v[1],v[2],t)
        if v[2]=="duda":
            for i in range(3): T(d,1360+i*130,300-i*50+10*math.sin(t*3+i),"?",150+i*30,Y)
        if v[1]=="leo" and v[2]=="feliz":
            for i in range(14): moneda(d,(i*397)%1900,(i*173+t*260)%1000-60,38)
    elif k=="elige":
        d.rectangle((W/2,0,W,H),fill=(150,80,40)); maletin(d,480,560,2.1); moneda(d,1440,430,210); T(d,480,730,"1 MILLÓN HOY",80,Y,mw=800); T(d,1440,730,"1 CENTAVO x2 AL DÍA",72,Y,mw=860); r_=95+8*math.sin(t*5); d.ellipse((W/2-r_,430-r_,W/2+r_,430+r_),fill=WH); T(d,W/2,430,"VS",90,N)
    elif k=="elige2":
        d.rectangle((W/2,0,W,H),fill=(150,80,40)); T(d,480,330,"50.000 $",150,Y,mw=800); T(d,480,490,"ahora mismo",76); T(d,1440,330,"5.242 $",150,Y,mw=800); T(d,1440,490,"y esperar 10 días",76); T(d,W/2,720,"¿TÚ QUÉ HARÍAS?",100)
    elif k=="duelo":
        n=v[1]; c=cent(n); gana=c>1e6; suelo(d,c2); d.rounded_rectangle((W/2-190,50,W/2+190,190),30,fill=WH); T(d,W/2,122,f"DÍA {n}",96,N)
        pj(d,430,S0,1.05,"ana","triste" if gana else ("duda" if n>=25 else "risa"),t); pj(d,1490,S0,1.05,"leo","feliz" if n>=18 or n<5 else "duda",t+1)
        T(d,430,270,"1.000.000 $",96,WH if gana else Y,mw=700); val=cent(n)*(.5+.5*ease((t-.2)/1.1)) if n>1 else c; T(d,1490,270,din(val),110+(20 if gana else 0),Y if gana else WH,mw=760)
        h=430*min(1,c/6e6); H1=430/6; d.rectangle((760,S0-H1,900,S0),fill=(110,200,130)); d.rectangle((1020,S0-max(3,h*ease((t-.2)/1.1)),1160,S0),fill=(205,125,65))
    elif k=="cal":
        a,b=v[1],v[2]; n=min(b,a+int((b-a+1)*min(.999,t/max(.1,D*.8)))); L=35 if b<=35 else 42
        for i in range(L):
            x=140+(i%7)*128; y=90+(i//7)*(118 if L==35 else 104); h=100 if L==35 else 90; dd=i+1; d.rounded_rectangle((x,y,x+112,y+h),14,fill=Y if dd==n else ((205,125,65) if dd<n else c2)); T(d,x+56,y+h/2,str(dd),48,N if dd==n else WH)
        T(d,1450,270,f"DÍA {n}",110); T(d,1450,430,din(cent(n)),140,Y,mw=760)
    elif k=="fotos":
        for x,a,q in((560,-1,"ana"),(1360,1,"leo")):
            z=ease((t-(0 if a<0 else D*.45))/.5)
            if z<.05: continue
            y=60+500*(1-z); d.rectangle((x-330,y,x+330,y+700),fill=WH); d.rectangle((x-300,y+30,x+300,y+570),fill=(120,205,240) if a<0 else (170,160,150))
            if a<0: d.ellipse((x+140,y+60,x+250,y+170),fill=Y); d.rectangle((x-300,y+440,x+300,y+570),fill=(60,150,210)); pj(d,x-40,y+565,.95,"ana","risa",t)
            else:
                pj(d,x-110,y+565,.95,"leo","feliz",t)
                for i in range(16): moneda(d,x+70+(i%4)*56,y+360+(i//4)*56,25)
            T(d,x,y+635,"Hotel 5 estrellas" if a<0 else "Mis 16 centavos",56,N)
    elif k=="recta":
        x0,y0,x1,y1=300,720,1600,180; d.line((x0,y1,x0,y0,x1,y0),fill=GR,width=6); xx=x0+(x1-x0)*q; d.line((x0,y0,xx,y0-160*q),fill=V,width=14); T(d,x1,y0-215,"¿unos 200 $?",70,V) if q>.9 else 0; T(d,x0+(x1-x0)*14/30,y0-150,"Día 14",50); T(d,x1,y0+42,"Día 30",42,GR); T(d,W/2,110,"Lo que nos imaginamos",72)
    elif k=="expo":
        x0,y0,x1,y1=300,740,1600,130; d.line((x0,y1,x0,y0,x1,y0),fill=GR,width=6); n=1+29*min(1,t/(D*.8)); pts=[(x0+(x1-x0)*(i-1)/29,y0-(y0-y1)*cent(i)/cent(30)*1.1) for i in np.arange(1,n+.05,.1)]
        y=y0-(y0-y1)*1e6/cent(30)*1.1; d.line((x0,y,x1,y),fill=ROPA["ana"],width=8); T(d,x0+30,y-42,"Ana: 1.000.000 $",46,(255,170,185),a="lm")
        if len(pts)>1: d.line(pts,fill=Y,width=16,joint="curve")
        a=pts[-1]; moneda(d,a[0],a[1],34); T(d,W/2-150,190,f"Día {int(n)}: "+din(cent(int(n))),84,Y,mw=950); T(d,x1,y0+42,"Día 30",42,GR); T(d,x0,y0+42,"Día 1",42,GR)
    elif k=="rey":
        suelo(d,c2); d.rectangle((420,170,900,S0),fill=(130,40,60)); d.polygon([(420,170),(660,70),(900,170)],fill=Y); pj(d,660,S0-60,1.3,"rey","feliz",t); d.rectangle((420,S0-70,900,S0),fill=(90,25,40)); pj(d,1330,S0,1.15,"senor","feliz",t)
        for i in range(16): d.rectangle((1530+(i%4)*60,S0-240+(i//4)*60,1590+(i%4)*60,S0-180+(i//4)*60),fill=WH if (i+i//4)%2 else N)
    elif k=="tablero":
        n=max(1,int(v[1]*q)); s=88; x0,y0=130,84
        for i in range(64):
            x=x0+(i%8)*s; y=y0+(i//8)*s; d.rectangle((x,y,x+s,y+s),fill=(235,215,180) if (i+i//8)%2 else (150,105,75))
            if i<n:
                RR=random.Random(i); m_=min(26,2**i)
                for _ in range(m_): a,b=x+12+RR.random()*60,y+12+RR.random()*62; d.ellipse((a,b,a+12,b+7),fill=WH,outline=(120,110,90))
                if i==n-1: d.rectangle((x,y,x+s,y+s),outline=Y,width=9)
        a,b=v[2].split(": "); T(d,1370,310,a,84,mw=940); T(d,1370,460,b,110,Y,mw=960)
    elif k=="oferta":
        suelo(d,c2); pj(d,480,S0,1.3,"ana","feliz",t); pj(d,1440,S0,1.3,"leo","duda",t); z=ease((t-1.5)/.6)
        if z>.05: maletin(d,W/2,600,1.5*z,"50.000 $"); T(d,W/2,270,"50.000 $",int(150*z)+4,Y)
        moneda(d,1240,S0-130,55)
    elif k=="lago":
        n=v[1]; f=2.0**(n-30); d.ellipse((160,130,1160,760),fill=(60,150,215)); g=f if n<30 else 2.0**(min(0,-5+6*min(1,t/(D*.5)))); y=760-630*g if g>=.03 else 745
        im_=d._image; mk=Image.new("L",(W,H),0); md=ImageDraw.Draw(mk); md.ellipse((160,130,1160,760),fill=255)
        ly=Image.new("RGB",(W,H),(60,150,215)); ld=ImageDraw.Draw(ly); RR=random.Random(7); cel=[(a,b) for a in range(26) for b in range(17)]; cel.sort(key=lambda c:(c[0]-6)**2+(c[1]-11)**2)
        cel=[c for c in cel if ((160+c[0]*40-640)/500)**2+((110+c[1]*40-445)/315)**2<=1.12]
        for a,b in cel[:max(1,round(len(cel)*g))]: X,YY=140+a*40,90+b*40; ld.ellipse((X-4,YY-4,X+44,YY+44),fill=(70,170,90)); ld.ellipse((X+8,YY+8,X+22,YY+20),fill=(110,205,120))
        im_.paste(ly,(0,0),mk); T(d,1540,330,"DÍA "+(str(n) if n<30 else "30"),120,mw=640); T(d,1540,490,{30:"lago lleno",29:"la mitad",25:"solo el 3 %"}[n],92,Y,mw=640)
    elif k=="cafe":
        suelo(d,c2); pj(d,420,S0,1.3,"leo","feliz" if t<D*.55 else "triste",t); d.rounded_rectangle((760,S0-210,960,S0),24,fill=WH); d.arc((930,S0-170,1040,S0-50),-90,90,fill=WH,width=22); d.rectangle((785,S0-190,935,S0-160),fill=(110,65,40))
        for i in range(3): X=810+i*50; d.line([(X+12*math.sin(t*3+j*.8+i),S0-235-j*14) for j in range(7)],fill=GR,width=7)
        T(d,1430,270,"Café: 2,56 $",100,WH,mw=800)
        if t>D*.55: T(d,1430,430,"Precio real:",64,GR); T(d,1430,550,"2.684.354 $",140,Y,mw=800)
    elif k=="mundo":
        d.ellipse((330,150,930,750),fill=(50,120,210)); RR=random.Random(5)
        for i in range(9):
            a=RR.random()*6.28; r=RR.random()*170; s=RR.randint(40,95); x=630+r*math.cos(a); y=450+r*math.sin(a); d.ellipse((x-s,y-s*.7,x+s,y+s*.7),fill=(90,185,110))
        T(d,1430,300,"DÍA 55",120); T(d,1430,450,"180 billones $",110,Y,mw=860); T(d,1430,570,"(billones: millones de millones)",50,mw=860)
    elif k=="piramide":
        n=v[1]
        for l in range(n):
            if t<l*min(.9,D/n*.6): break
            m_=6**l; y=130+l*600/n; w=min(1560,250+l*1500/max(1,n-1)); c=min(m_,90); rr=max(7,min(48,w/c*.42)); col=[Y,WH,V,(255,160,120),R][l]
            for i in range(c): x=W/2+(0 if c==1 else -w/2+w*i/(c-1)); d.ellipse((x-rr*.55,y-rr*1.1,x+rr*.55,y),fill=col); d.pieslice((x-rr,y,x+rr,y+rr*2),180,360,fill=col)
            T(d,W-70,y,es(m_),44,col,a="rm")
    elif k=="dos":
        suelo(d,c2); pj(d,700,S0,1.45,"ana","duda",t); pj(d,1220,S0,1.45,"leo","feliz",t+1)
    elif k=="titulo":
        T(d,W/2,430+40*(1-e),v[1],int(90+90*e),Y); 
        if t>.4: T(d,W/2,610,v[2],72)
    elif k=="num":
        T(d,W/2,420,es(v[1]*ease(t/1.3),v[2]),250,Y); T(d,W/2,640,v[3],80)
    elif k=="tel":
        s=math.sin(t*38)*10 if (t%1.6)<.9 else 0; x=W/2+s
        d.rounded_rectangle((x-150,170,x+150,760),44,fill=(20,20,26)); d.rounded_rectangle((x-132,200,x+132,730),26,fill=(60,130,220)); d.ellipse((x-45,290,x+45,380),fill=WH); d.pieslice((x-80,390,x+80,540),180,360,fill=WH)
        d.ellipse((x-100,600,x-30,670),fill=R); d.ellipse((x+30,600,x+100,670),fill=V)
        if s: 
            for r in(230,300,370): d.arc((W/2-r,465-r,W/2+r,465+r),-35,35,fill=Y,width=10); d.arc((W/2-r,465-r,W/2+r,465+r),145,215,fill=Y,width=10)
    elif k=="iconos":
        suelo(d,c2); n=len(v[1])
        for i,o in enumerate(v[1]):
            z=ease((t-i*min(1.2,D/n*.7))/.4)
            if z>.05: IC[o](d,W*(i+1)/(n+1),S0,z)
    elif k=="regla":
        n=v[1]; suelo(d,c2); T(d,W/2,110,"ESCALA: 1.000 $ = 1 milímetro",52,GR)
        if n==0:
            d.rounded_rectangle((W/2-330,S0-330,W/2+330,S0-300),6,fill=GR); d.rectangle((W/2-330,S0-300,W/2+330,S0-300+int(40*q)),fill=Y); T(d,W/2,S0-190,"1.000 $",120,Y); T(d,W/2,S0-80,"1 mm (dibujo ampliado)",50)
        elif n==1:
            h=330*q; d.rounded_rectangle((760,S0-420,880,S0),58,fill=(240,190,160)); d.rounded_rectangle((785,S0-410,855,S0-330),30,fill=(255,225,210)); d.rectangle((1000,S0-h,1070,S0),fill=Y); T(d,1130,S0-200,"50.000 $",96,Y,a="lm"); T(d,1130,S0-100,"5 cm (dibujo ampliado)",50,a="lm")
        elif n==2:
            persona(d,720,S0,2.1); d.rectangle((960,S0-310*q,1040,S0),fill=Y); T(d,1100,S0-220,"1 millón",110,Y,a="lm"); T(d,1100,S0-110,"1 metro",70,a="lm")
        else:
            z=ease(p); top=S0-620*z; d.rectangle((940,top,980,S0),fill=Y); persona(d,870,S0,.05+.3*(1-z)**2)
            T(d,1040,360,"1.000 millones",110,Y,a="lm"); T(d,1040,470,"1 kilómetro",80,a="lm")
            if z>.8: d.rectangle((560,S0-200,640,S0),fill=GR); d.polygon([(560,S0-200),(600,S0-240),(640,S0-200)],fill=GR); T(d,600,S0-275,"Torre Eiffel, 330 m",38,GR)
    elif k=="barras":
        B=v[1]; m=max(abs(b[1]) for b in B); n=len(B); suelo(d,c2); w=min(300,1200/n)
        for i,b in enumerate(B):
            x=W*(i+1)/(n+1); z=ease((t-i*.35)/1.1); h=max(3,520*b[1]/m*z); d.rectangle((x-w/2,S0-h,x+w/2,S0),fill=Y if i==n-1 or n==2 and b[1]==m else GR); T(d,x,S0-h-45,b[2],64,mw=1500/n); T(d,x,S0+45,b[0],46,mw=1500/n)
    elif k=="torre":
        suelo(d,c2); z=.56
        h=828*z; d.polygon([(620,S0),(655,S0-h*.6),(672,S0-h),(689,S0-h*.6),(724,S0)],fill=GR); T(d,672,S0+45,"Burj Khalifa: 828 m",46)
        h2=1090*z*q
        d.rectangle((1190,S0-h2,1290,S0),fill=(120,190,130))
        for y in range(int(S0-h2),S0,16): d.line((1190,y,1290,y),fill=(80,140,95),width=3)
        T(d,1240,S0+45,"Tus billetes: 1.090 m",46,Y)
    elif k=="camion":
        suelo(d,c2); x=-500+(W/2+500)*ease(t/2.2)
        d.rectangle((x-420,S0-360,x+130,S0-60),fill=(90,170,110)); T(d,x-145,S0-215,"10.000 kg",92,WH); d.rounded_rectangle((x+145,S0-270,x+350,S0-60),24,fill=Y); d.rectangle((x+240,S0-245,x+330,S0-160),fill=(150,205,240)); d.rectangle((x-420,S0-70,x+350,S0-46),fill=(30,30,36))
        for o in(-320,-190,250): d.ellipse((x+o-52,S0-100,x+o+52,S0+4),fill=(20,20,24)); d.ellipse((x+o-20,S0-68,x+o+20,S0-28),fill=GR)
    elif k=="reloj":
        cx,cy=620,460; d.ellipse((cx-280,cy-280,cx+280,cy+280),fill=WH); d.ellipse((cx-250,cy-250,cx+250,cy+250),fill=(28,32,60))
        for i in range(12): a=i*math.pi/6; d.line((cx+215*math.cos(a),cy+215*math.sin(a),cx+240*math.cos(a),cy+240*math.sin(a)),fill=WH,width=8)
        for l,w,s in((200,8,5),(130,14,.42)): a=t*s-1.57; d.line((cx,cy,cx+l*math.cos(a),cy+l*math.sin(a)),fill=Y,width=w)
        T(d,1000,cy,v[1],150,Y,mw=850,a="lm")
    elif k=="linea":
        E=v[1]; n=len(E); y=480; x0,x1=230,W-230; d.line((x0,y,x0+(x1-x0)*q,y),fill=Y,width=10)
        for i,(a,s) in enumerate(E):
            x=x0+(x1-x0)*i/(n-1)
            if q>=i/(n-1)-.001:
                d.ellipse((x-22,y-22,x+22,y+22),fill=WH); T(d,x,y-85,(es(-a) if abs(a)>=10000 else str(-a))+" a. C." if a<0 else str(a),66,Y,mw=400)
                w=s.split(); m=(len(w)+1)//2; T(d,x,y+75,"  ".join(w[:m]) if 0 else " ".join(w[:m]),44,mw=420); T(d,x,y+130," ".join(w[m:]),44,mw=420)
        T(d,W/2,S0+30,"No está a escala",34,GR)
    elif k=="fila":
        suelo(d,c2); o=(t*330)%360
        for i in range(-1,7): (coche if v[1]=="coche" else casa)(d,i*360-o+180,S0,1.25,*( [[Y,R,V,GR][int(i+(t*330)//360)%4]] if v[1]=="coche" else []))
        T(d,W/2,250,"Un coche nuevo cada día" if v[1]=="coche" else "Una casa cada semana",100,Y); T(d,W/2,370,"50.000 $" if v[1]=="coche" else "500.000 $",80)
    elif k=="puntos":
        n=v[1]; cols=int(math.sqrt(n*2.5)); rows=math.ceil(n/cols); s=min(1640/cols,600/rows); m=int(n*q); x0=(W-cols*s)/2; full=m//cols
        g=max(1,s*.28)
        for r in range(full+1):
            for c in range(cols if r<full else m%cols): X=x0+c*s; YY=90+r*s; d.rectangle((X,YY,X+s-g-1,YY+s-g-1),fill=Y)
        T(d,W/2,770,v[2],72)
    elif k=="curva":
        r,n=v[1],v[2]; x0,y0,x1,y1=330,720,1650,290; d.line((x0,y1,x0,y0,x1,y0),fill=GR,width=6); f=[(1.04**i-.00365*(1.04**i-1)/.04) if r==.036 else (1+r)**i for i in np.linspace(0,n,120)]; m=max(f); pts=[(x0+(x1-x0)*i/119,y0-(y0-y1)*a/m) for i,a in enumerate(f)][:max(2,int(120*q))]
        d.line(pts,fill=V if r>0 else R,width=14,joint="curve"); a=pts[-1]; d.ellipse((a[0]-18,a[1]-18,a[0]+18,a[1]+18),fill=WH); T(d,a[0]-20 if r>0 else a[0],a[1]-60,es(1000*f[len(pts)-1])+" M",64,Y,a="rm" if r>0 and q>.2 else "mm")
        T(d,x0,y0+40,"Hoy",40,GR); T(d,x1,y0+40,"30 años",40,GR); T(d,W/2,100,v[3],54)
    elif k=="dormir":
        suelo(d,c2); d.ellipse((1430,110,1590,270),fill=(255,240,190)); d.ellipse((1475,95,1625,245),fill=c2 if 0 else CUR[0])
        d.rounded_rectangle((420,S0-150,1240,S0-40),30,fill=WH); d.rectangle((400,S0-300,440,S0),fill=(130,90,60)); d.rectangle((1220,S0-200,1260,S0),fill=(130,90,60)); d.ellipse((470,S0-240,570,S0-140),fill=(240,190,160)); d.rounded_rectangle((570,S0-215,1220,S0-100),40,fill=(80,120,210))
        for i in range(3): z=(t*.5+i/3)%1; d.text((590+z*170,S0-260-z*230),"Z",font=ft(int(40+50*z)),fill=WH,anchor="mm")
        T(d,1300,430,"+"+es(36530*ease(t/max(.1,D*.8)))+" $",110,Y,mw=560)
    elif k=="cama":
        suelo(d,c2)
        for i in range(12): d.rectangle((590+i*62,S0-115+(i%2)*8,645+i*62,S0-60),fill=(120,190,130))
        d.rounded_rectangle((540,S0-230,1380,S0-115),34,fill=WH); d.rectangle((510,S0-380,550,S0),fill=(130,90,60)); d.rectangle((1370,S0-260,1410,S0),fill=(130,90,60)); d.rounded_rectangle((570,S0-280,760,S0-210),26,fill=(200,215,240)); T(d,W/2,260,"1.000 millones... debajo del colchón",80,Y)
    elif k=="compra":
        suelo(d,(24,84,130) if v[1]!="avion" else c2); x=620+(1-ease(t/1.2))*-900; b=math.sin(t*2)*10
        if v[1]=="avion":
            y=470+b; d.rounded_rectangle((x-300,y-50,x+260,y+50),50,fill=WH); d.polygon([(x-290,y-20),(x-370,y-170),(x-290,y-170),(x-190,y-40)],fill=R); d.polygon([(x-60,y+10),(x-190,y+190),(x-110,y+190),(x+90,y+10)],fill=GR)
            for i in range(6): d.ellipse((x-150+i*60,y-24,x-122+i*60,y+4),fill=(120,190,240))
        elif v[1]=="yate":
            y=S0+20+b; d.polygon([(x-360,y-120),(x+400,y-120),(x+290,y),(x-300,y)],fill=WH); d.rounded_rectangle((x-240,y-210,x+190,y-120),18,fill=(225,232,245)); d.rounded_rectangle((x-160,y-285,x+90,y-210),18,fill=WH); d.rectangle((x-210,y-185,x+160,y-150),fill=(60,110,160)); d.rectangle((x-130,y-262,x+60,y-232),fill=(60,110,160)); d.rectangle((x-40,y-370,x-30,y-285),fill=GR)
        else:
            x=620; d.pieslice((x-380,S0-130,x+380,S0+130),180,360,fill=(240,215,150)); d.line((x+20,S0-120,x+60,S0-280,x+50,S0-400),fill=(130,90,60),width=30,joint="curve")
            for a in (-2.9,-2.3,-1.6,-.8,-.2): d.polygon([(x+50,S0-400),(x+50+190*math.cos(a),S0-400+150*math.sin(a)+70),(x+50+90*math.cos(a),S0-430+110*math.sin(a))],fill=(80,190,110))
        T(d,1420,300,"- "+v[2],84,R,mw=780)
        if t>D*.55: T(d,1420,440,"Te quedan",56,GR); T(d,1420,540,v[3]+" M",150,Y)
    elif k=="planeta":
        cx,cy=620,440; d.ellipse((cx-290,cy-290,cx+290,cy+290),fill=(50,120,210)); RR=random.Random(5)
        for i in range(9):
            a=RR.random()*6.28; r=RR.random()*170; s=RR.randint(40,95); x=cx+r*math.cos(a); y=cy+r*math.sin(a); d.ellipse((x-s,y-s*.7,x+s,y+s*.7),fill=(90,185,110))
        z=ease((t-D*.6)/.5)
        if z>.05: T(d,1380,cy-40,v[1],int(150*z)+4,Y,mw=780); T(d,1380,cy+90,"por persona",64)
        else: T(d,1380,cy,"8.200 millones",110,mw=780); T(d,1380,cy+110,"de personas",64)
    elif k=="mapa":
        a,b=(520,650),(1400,240); d.ellipse((a[0]-26,a[1]-26,a[0]+26,a[1]+26),fill=R); d.ellipse((b[0]-26,b[1]-26,b[0]+26,b[1]+26),fill=R); T(d,a[0],a[1]+75,"Madrid",70); T(d,b[0],b[1]-75,"París",70)
        d.line((*a,a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q),fill=Y,width=12); T(d,1220,600,"≈ "+v[1],120,Y)
CUR=[None]
def trozos(s,mw=1560):
    out=[];l=""
    for w in s.split():
        if ft(46).getlength(l+" "+w)>mw/1.35 or (l and l[-1] in ".?!" and len(l)>28): out.append(l);l=w
        else: l=(l+" "+w).strip()
    return out+[l]
def cuadro(i,t,D,glob,tot):
    cap,txt,v=G[i][:3]; c1,c2=PAL[CAPS.index(cap)]; CUR[0]=c1; im=Image.new("RGB",(W,H),c1); d=ImageDraw.Draw(im)
    for j in range(5): x=(j*460+glob*14)%2300-190; d.ellipse((x-170,120+j%2*330,x+170,460+j%2*330),fill=tuple(int(a*.7+b*.3) for a,b in zip(c1,c2)))
    visual(d,v,t,D,c2)
    tr=trozos(txt); L=[len(x) for x in tr]; ac=0
    for x,l in zip(tr,L):
        ac+=l
        if t/max(.1,D-.45)<=ac/sum(L): break
    w=ft(46).getlength(x); d.rounded_rectangle((W/2-w/2-30,H-150,W/2+w/2+30,H-72),18,fill=(8,10,20)); d.text((W/2,H-111),x,font=ft(46),fill=WH,anchor="mm")
    if i>=6 and cap!="El final": d.text((40,34),cap,font=ft(32),fill=GR,anchor="la")
    d.rectangle((0,H-10,W*glob/tot,H),fill=Y); return im
def voz():
    from num2words import num2words; from kokoro_onnx import Kokoro; import soundfile as sf
    k=Kokoro("/home/user/voz/k.onnx","/home/user/voz/voices.bin"); os.makedirs("a",exist_ok=True); D=[]
    for i,g_ in enumerate(G):
        c,s,v=g_[:3]; vz={'alex':'em_alex','santa':'em_santa'}.get(g_[3] if len(g_)>3 else '','ef_dora')
        x=re.sub(r"\d+(?:\.\d{3})*",lambda m:num2words(int(m[0].replace(".","")),lang="es"),s).replace("veintiuno mil","veintiún mil").replace("uno mil","un mil")
        a,_=k.create(x,voice=vz,speed=.97,lang="es-419"); g=.95 if i+1<len(G) and G[i+1][0]!=c else .62
        a=np.concatenate([a,np.zeros(int(SR*g))]); n=round(len(a)/SR*F); a=np.resize(np.concatenate([a,np.zeros(SR)]),int(n*SR/F)); sf.write(f"a/{i:02}.wav",a,SR); D.append(n)
    json.dump(D,open("dur.json","w")); print("minutos",sum(D)/F/60)
def video(m,n):
    D=json.load(open("dur.json")); tot=sum(D)/F
    for i in range(m,len(G),n):
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(F),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-threads","1","-pix_fmt","yuv420p",f"a/{i:02}.mp4"],stdin=subprocess.PIPE); g=sum(D[:i])/F
        for k in range(D[i]): p.stdin.write(cuadro(i,k/F,D[i]/F,g+k/F,tot).tobytes())
        p.stdin.close(); assert p.wait()==0
if __name__=="__main__":
    if sys.argv[1]=="voz": voz()
    elif sys.argv[1]=="video": video(int(sys.argv[2]),int(sys.argv[3]))
    else:
        D=json.load(open("dur.json")); tot=sum(D)/F; n=len(G); sh=Image.new("RGB",(5*400,math.ceil(n/5)*225))
        for i in range(n): sh.paste(cuadro(i,D[i]/F*.85,D[i]/F,sum(D[:i])/F,tot).resize((400,225)),((i%5)*400,i//5*225))
        sh.save(sys.argv[2])
