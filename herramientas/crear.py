import sys, re, math, random, subprocess, os, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from num2words import num2words
from guiones import V
W,H,F,SR=1080,1920,30,24000
FP="/usr/share/fonts/opentype/inter/Inter-Bold.otf"; _c={}
def ft(s): return _c.setdefault(s,ImageFont.truetype(FP,s))
def fit(t,s,mw=920):
    while ft(s).getlength(t)>mw: s-=4
    return ft(s)
PAL=[((18,22,48),(20,60,90),(255,214,64)),((38,18,66),(92,34,92),(255,190,92)),((8,48,46),(12,88,78),(190,255,130)),
     ((60,20,30),(130,50,20),(255,226,120)),((16,30,70),(38,66,150),(120,235,255)),((34,34,38),(74,62,52),(255,160,90))]
FEM={"veces","combinaciones","formas","cifras","vueltas","lunas","tierras","piscinas","personas","tiradas","bacterias","semanas","horas","palabras","páginas","fotos","posiciones","gigas"}-{"gigas"}
def num(v,d,unit=""):
    r=f"{v:.{d}f}"; a,_,b=r.partition("."); t=num2words(int(a),lang="es").replace("veintiuno mil","veintiún mil").replace("y uno mil","y un mil"); first=unit.split()[0] if unit else ""
    if b and int(b): 
        return t+" coma "+("cero " if b[0]=="0" else "")+num2words(int(b),lang="es")
    if first in FEM: t=t.replace("cientos","cientas").replace("quinientos","quinientas"); t=re.sub(r"uno$","una",t)
    elif unit: t=re.sub(r"veintiuno$","veintiún",t); t=re.sub(r"uno$","un",t)
    return t
def habla(t):
    t=t.lower().replace("%"," por ciento").replace("+"," más ")
    t=re.sub(r"\d[\d.]*",lambda m:num2words(int(m[0].replace(".","")),lang="es"),t)
    return t.replace("cientos personas","cientas personas").replace("uno por ciento","uno por ciento").replace("uno millón","un millón").replace("uno hora","una hora").replace("uno segundo","un segundo")
UN={"cm":"centímetros","km":"kilómetros","kg":"kilos","%":"por ciento","km por hora":"kilómetros por hora","gigas":"gigas"}
def es(v,d): return f"{v:,.{d}f}".replace(",","_").replace(".",",").replace("_",".")
FIJO={"te dan un céntimo y si son mil personas?":"si mil personas te dan un céntimo, ¿cuánto tienes?",
"repartes mil millones entre, ¿mil personas?":"si repartes mil millones entre mil personas, ¿cuánto toca?",
"eso equivale, ¿a cuántos libros?":"¿y a cuántos libros equivale?",
"sería como sacar cara, ¿cuántas veces seguidas?":"¿a cuántas caras seguidas equivale?",
"con inflación del tres por ciento, cien dólares, ¿qué compran en diez años?":"con inflación del tres por ciento, ¿cuánto valdrán cien dólares en diez años?",
"sacar cinco caras seguidas es una entre, ¿cuántas?":"¿cuántos intentos cuesta sacar cinco caras seguidas?"}
def guion(B):
    out=[]
    for l,g,v,d,u,r in B:
        q=habla(l+" "+g); q=q.replace("¿y si son","y si son")
        if "¿" in q: i=q.rfind("¿"); q=(q[:i].replace("¿","").strip(" ,")+", ¿"+q[i+1:]) if i>0 and not q.startswith("¿") else q
        q=FIJO.get(q,q)
        out.append((q, num(v,d,u)+" "+("kilómetro" if u=="km" and round(v,d)==1 else UN.get(u,u))+".", r if r[-1] in "!?" else r+"."))
    return out
def fondo(d,st,t,c,k,e):
    hi=tuple(min(255,x+18) for x in c)
    if st==0: r=300+40*math.sin(t*2)+500*k*e; d.ellipse((W/2-r,820-r,W/2+r,820+r),fill=hi)
    elif st==1:
        for i in range(12):
            a=t*.15+i*math.pi/6; d.polygon([(W/2,820),(W/2+2200*math.cos(a),820+2200*math.sin(a)),(W/2+2200*math.cos(a+.26),820+2200*math.sin(a+.26))],fill=hi)
    elif st==2:
        R=random.Random(4)
        for i in range(34):
            x=R.random()*W; r=R.randint(12,70); y=(R.random()*(H+200)-t*(30+r))%(H+200)-100; d.ellipse((x-r,y-r,x+r,y+r),fill=hi)
    elif st==3:
        o=(t*60)%240
        for i in range(-10,14): x=i*240+o; d.polygon([(x,H),(x+120,H),(x+120+900,0),(x+900,0)],fill=hi)
    else:
        for i in range(8,0,-1):
            r=((i*170+t*70)%1360)+20; d.ellipse((W/2-r,820-r,W/2+r,820+r),outline=hi,width=26)
def crear(ix,out,K):
    i,tit,nota,B=V[ix]; t0=time.time(); pal=PAL[(ix*5)%6]; st=(ix*3+ix//5)%5
    aud=[]; sc=[]; T=.15
    def tts(x): 
        a,_=K.create(x,voice="ef_dora",speed=1.06,lang="es-419"); return a
    for (l,g,v,d,u,r),(q,a,c) in zip(B,guion(B)):
        A=[tts(x) for x in (q,a,c)]; L=[len(x)/SR for x in A]
        qe=T+L[0]+.25; aud.append((T,A[0])); sc.append((T,qe,"q",l,g))
        aud.append((qe+.1,A[1])); ct=qe+.1+L[1]+.12; aud.append((ct,A[2])); fin=ct+L[2]+.4
        sc.append((qe,fin,"n",(v,d,u,r),(L[1]+.1,ct-qe))); T=fin
    D=T+.5; n=int(D*F); N=int(n/F*SR); mix=np.zeros(N); tt=np.arange(N)/SR
    def tone(at,f,l,g):
        a=int(at*SR); b=min(N,a+int(l*SR)); q=np.arange(b-a)/SR; mix[a:b]+=g*np.sin(2*np.pi*f*q)*np.exp(-5*q/l)*np.minimum(1,q*200)
    base=[(110,110,131,98),(98,123,147,110),(131,98,110,87)][ix%3]; step=[.5,.4,.6][ix%3]
    for k in range(int(D/step)): tone(k*step,base[(k//4)%4]*2,step*.9,.045); 
    for a,b,k,_,_ in sc:
        if k=="n":
            for f in (523,659,784): tone(a,f,.7,.05)
    for at,x in aud: a=int(at*SR); x=x[:N-a]; mix[a:a+len(x)]+=x*.95
    mix*=.89/abs(mix).max()
    import soundfile as sf; wf=out+".wav"; sf.write(wf,mix,SR)
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(F),"-i","-","-i",wf,"-c:v","libx264","-preset","veryfast","-crf","21","-threads","1","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-b:a","128k","-movflags","+faststart",out],stdin=subprocess.PIPE)
    cuadros=[]
    def frame(t):
        j=next((q for q,x in enumerate(sc) if x[0]<=t<x[1]),0 if t<1 else 5); a,b,k,x,y=sc[j]; u=max(0,t-a); e=1-(1-min(1,u/.3))**3
        c=pal[1] if k=="n" else pal[0]; im=Image.new("RGB",(W,H),c); d=ImageDraw.Draw(im); fondo(d,st,t,c,k=="n",e); off=int((1-e)*90); Yc=pal[2]
        tx=lambda s,yy,z,col:d.text((W/2,yy),s,font=fit(s,z),fill=col,anchor="mm")
        def bloque(s,yy,z,col):
            w=s.split(); best=[s]
            if ft(z).getlength(s)>920 and len(w)>1:
                best=min(([" ".join(w[:q])," ".join(w[q:])] for q in range(1,len(w))),key=lambda p:max(ft(z).getlength(o) for o in p))
            for q,o in enumerate(best): tx(o,yy+(q-(len(best)-1)/2)*z*1.15,z,col)
        if k=="q": bloque(x,(600 if ft(84).getlength(x)<=920 else 545)+off,84,(255,255,255)); bloque(y,850+off,140,Yc)
        else:
            v,dd,un,r=x; pr=min(1,u/min(1.4,y[0])); vv=v*(1-(1-pr)**3)
            tx(es(vv,dd),720,300,Yc)
            if un: tx(un,970,120,(255,255,255))
            if u>=y[1]: bloque(r,1200,66,(255,255,255))
        tx(nota,1390,34,(205,210,225))
        d.rectangle((90,1440,990,1450),fill=(90,95,115)); d.rectangle((90,1440,90+900*min(1,t/D),1450),fill=Yc)
        return im
    for q in range(n): p.stdin.write(frame(q/F).tobytes())
    p.stdin.close(); assert p.wait()==0; os.remove(wf)
    ims=[frame((x[0]*.1+x[1]*.9)).resize((180,320)) for x in sc]
    sh=Image.new("RGB",(1080,320)); [sh.paste(o,(q*180,0)) for q,o in enumerate(ims)]; sh.save(out+".png")
    print(i,round(D,1),"s;",round(time.time()-t0,1),"s cálculo",flush=True)
if __name__=="__main__":
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    o=ort.SessionOptions(); o.intra_op_num_threads=1; o.inter_op_num_threads=1
    K=Kokoro.from_session(ort.InferenceSession("k.onnx",o,providers=["CPUExecutionProvider"]),"voices.bin")
    os.makedirs("mes",exist_ok=True)
    for ix in map(int,sys.argv[1:]):
        o=f"mes/{V[ix][0]}.mp4"
        try: crear(ix,o,K)
        except Exception as e: print("FALLO",V[ix][0],repr(e),flush=True)
