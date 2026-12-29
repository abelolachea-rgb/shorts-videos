import subprocess, math, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,F=1080,1920,30
path=subprocess.check_output(["fc-match","-f","%{file}","sans:bold"],text=True)
print(path)
ft=lambda s: ImageFont.truetype(path,s)
Y,WH,G=(255,214,64),(255,255,255),(170,180,205)
# inicio, fin, tipo, datos
S=[(0,2.8,"q",["¿Cuánto dura","UN MILLÓN","de segundos?"],None),
(2.8,7.3,"n",(11.6,1,"días"),"Menos de dos semanas"),
(7.3,10,"q",["¿Y","MIL MILLONES","de segundos?"],None),
(10,14.7,"n",(31.7,1,"años"),"Media vida laboral... y más"),
(14.7,17.6,"q",["¿Y","UN BILLÓN","de segundos?"],"(un millón de millones)"),
(17.6,23,"n",(31700,0,"años"),"Entonces aún había mamuts")]
S[3]=(10,14.7,"n",(31.7,1,"años"),"De bebé a adulto")
BG=[(18,22,48),(20,60,90),(40,20,70),(95,35,75),(60,20,30),(130,50,20)]
def es(v,d):
    return f"{v:,.{d}f}".replace(",","_").replace(".",",").replace("_",".")
def fit(t,s,mw=900):
    while ft(s).getlength(t)>mw: s-=4
    return ft(s)
def text(d,t,y,s,c): d.text((W/2,y),t,font=fit(t,s),fill=c,anchor="mm")
def frame(t):
    i=next((k for k,x in enumerate(S) if x[0]<=t<x[1]),len(S)-1)
    a,b,k,x,sub=S[i]; u=t-a; e=1-(1-min(1,u/.35))**3
    im=Image.new("RGB",(W,H),BG[i]); d=ImageDraw.Draw(im)
    r=300+40*math.sin(t*2)+ (500 if k=="n" else 0)*e
    d.ellipse((W/2-r,820-r,W/2+r,820+r),fill=tuple(min(255,c+16) for c in BG[i]))
    off=int((1-e)*120)
    if k=="q":
        text(d,x[0],620+off,90,WH); text(d,x[1],800+off,150,Y); text(d,x[2],980+off,90,WH)
        if sub: text(d,sub,1120+off,54,G)
    else:
        p=min(1,u/1.6); v=x[0]*(1-(1-p)**3)
        text(d,es(v,x[1]),760,300,Y); text(d,x[2],1030,130,WH)
        if u>1.8: text(d,sub,1220,68,WH)
    d.rectangle((90,1420,990,1432),fill=(70,75,100)); d.rectangle((90,1420,90+900*min(1,t/23),1432),fill=Y)
    return im
if __name__=="__main__":
    sr=44100; T=np.arange(23*sr)/sr; A=np.zeros_like(T)
    def tone(at,f,l,g):
        m=(T>=at)&(T<at+l); q=T[m]-at; A[m]+=g*np.sin(2*np.pi*f*q)*np.exp(-5*q/l)*np.minimum(1,q*200)
    for n in range(46): tone(n*.5,[110,110,131,98][(n//4)%4],.4,.25)
    for a,b,k,_,_ in S:
        if k=="q": tone(a,440,.4,.3)
        else:
            for j in range(12): tone(a+j*.13,500+40*j,.1,.15)
            for f in (523,659,784): tone(a+1.7,f,1.2,.18)
    w=wave.open("a.wav","wb"); w.setparams((1,2,sr,0,"NONE","")); w.writeframes((np.clip(A,-1,1)*30000).astype("<i2").tobytes()); w.close()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(F),"-i","-","-i","a.wav","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart","short_muestra.mp4"],stdin=subprocess.PIPE)
    for n in range(23*F): p.stdin.write(frame(n/F).tobytes())
    p.stdin.close(); assert p.wait()==0
    sh=Image.new("RGB",(1620,960))
    for j,t in enumerate((2,6.5,9.3,13.5,17,22)): sh.paste(frame(t).resize((270,480)),(j*270,0))
    sh.crop((0,0,1620,480)).save("/tmp/claude-0/s/463111126854/scratchpad/hoja.png")
