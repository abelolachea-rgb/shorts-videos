import sys, wave, subprocess, math, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
import short1 as s
P=lambda *q:q
# nombre: (tono, [(pregunta3, nota, valor, decimales, unidad, remate) x3])
D={
"2_papel":(.89,[(P("Si doblas un papel","10 VECES","¿cuánto mide?"),"(papel de 0,1 mm)",10.2,1,"cm","Como una taza de café"),
 (P("¿Y si lo doblas","27 VECES","?"),"(en teoría)",13.4,1,"km","Más alto que el Everest"),
 (P("¿Y si lo doblas","42 VECES","?"),"(en teoría)",439805,0,"km","¡Más lejos que la Luna!")]),
"3_centimo":(1.12,[(P("1 céntimo que se dobla","CADA DÍA","¿Cuánto hay el día 10?"),None,5.12,2,"dólares","Parece poca cosa..."),
 (P("¿Y cuánto hay","EL DÍA 20","?"),None,5243,0,"dólares","Empieza a ponerse serio"),
 (P("¿Y cuánto hay","EL DÍA 30","?"),None,5368709,0,"dólares","Así crece lo que se duplica")]),
"4_luz":(.94,[(P("¿Cuánto tarda la luz","DE LA LUNA","en llegar a ti?"),None,1.3,1,"segundos","Un parpadeo largo"),
 (P("¿Y la luz","DEL SOL","?"),None,8.3,1,"minutos","Ves el Sol del pasado"),
 (P("¿Y la de la estrella","MÁS CERCANA","después del Sol?"),"(Próxima Centauri)",4.2,1,"años","Y es la que está más cerca")]),
"5_cumple":(1.06,[(P("¿Dos con el mismo cumpleaños","ENTRE 23","personas?"),"(probabilidad)",50.7,1,"%","¡Más de la mitad!"),
 (P("¿Y","ENTRE 50","personas?"),None,97,0,"%","Casi seguro"),
 (P("¿Y","ENTRE 70","personas?"),None,99.9,1,"%","Pruébalo en tu clase")]),
"6_cartas":(.84,[(P("¿De cuántas formas ordenas","3 CARTAS","?"),None,6,0,"formas","Fácil, ¿no?"),
 (P("¿Y","10 CARTAS","?"),None,3628800,0,"formas","Más de tres millones"),
 (P("¿Y una baraja de","52 CARTAS","?"),None,68,0,"cifras","Así de largo es el número")]),
"7_corazon":(1,[(P("¿Cuánto late tu corazón","EN UN DÍA","?"),"(a 70 latidos por minuto)",100800,0,"latidos","Sin descansar ni un segundo"),
 (P("¿Y","EN UN AÑO","?"),None,36.8,1,"millones","de latidos"),
 (P("¿Y","EN 80 AÑOS","?"),None,2943,0,"millones","Casi 3.000 millones")]),
}
def scenes(q):
    T=[(0,2.8),(2.8,7.3),(7.3,10),(10,14.7),(14.7,17.6),(17.6,23)]; out=[]
    for i,(l,note,v,d,u,sub) in enumerate(q):
        # la interrogación suelta se une a la línea destacada
        l=list(l)
        if l[2]=="?": l[1]+="?"; l[2]=""
        if i==0 and not l[0].startswith(("¿","Si","1")): l[0]="¿"+l[0]
        out+= [(*T[2*i],"q",l,note),(*T[2*i+1],"n",(v,d,u),sub)]
    return out
def render(n):
    pitch,q=D[n]; s.S[:]=scenes(q); sr=44100; T=np.arange(23*sr)/sr; A=np.zeros_like(T)
    def tone(at,f,l,g):
        m=(T>=at)&(T<at+l); x=T[m]-at; A[m]+=g*np.sin(2*np.pi*f*pitch*x)*np.exp(-5*x/l)*np.minimum(1,x*200)
    for k in range(46): tone(k*.5,[110,110,131,98][(k//4)%4],.4,.25)
    for a,b,k,_,_ in s.S:
        if k=="q": tone(a,440,.4,.3)
        else:
            for j in range(12): tone(a+j*.13,500+40*j,.1,.15)
            for f in (523,659,784): tone(a+1.7,f,1.2,.18)
    wf=f"semana1/{n}.wav"; w=wave.open(wf,"wb"); w.setparams((1,2,sr,0,"NONE","")); w.writeframes((np.clip(A,-1,1)*30000).astype("<i2").tobytes()); w.close()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-i",wf,"-c:v","libx264","-preset","veryfast","-crf","20","-threads","2","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",f"semana1/{n}.mp4"],stdin=subprocess.PIPE)
    for k in range(690): p.stdin.write(s.frame(k/30).tobytes())
    p.stdin.close(); assert p.wait()==0
    subprocess.run(["rm",wf])
    row=Image.new("RGB",(1080,320))
    for j,t in enumerate((2,6.5,9.3,13.5,17,22)): row.paste(s.frame(t).resize((180,320)),(j*180,0))
    return row
if __name__=="__main__":
    print(.1*2**10/10,.1*2**27/1e6,.1*2**42/1e6,2**9/100,2**19/100,2**29/100,384400/299792.458,149597870.7/299792.458/60)
    b=lambda n:1-math.prod((365-i)/365 for i in range(n))
    print(b(23),b(50),b(70),math.factorial(10),len(str(math.factorial(52))),70*1440,70*1440*365,70*1440*365*80)
    with ProcessPoolExecutor(3) as ex: rows=list(ex.map(render,D))
    sh=Image.new("RGB",(2160,960))
    for i,r in enumerate(rows): sh.paste(r,((i%2)*1080,(i//2)*320))
    sh.save(sys.argv[1])
