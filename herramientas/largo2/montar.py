import json,subprocess,numpy as np,soundfile as sf
from motor import *
D=json.load(open("dur.json")); n=len(G); ini=[sum(D[:i])/F for i in range(n)]
v=np.concatenate([sf.read(f"a/{i:02}.wav")[0] for i in range(n)]); N=len(v); t=np.arange(N)/SR; m=np.zeros(N)
AC=[(261.6,329.6,392),(196,246.9,293.7),(220,261.6,329.6),(174.6,220,261.6)]
for b in range(int(N/SR/4)+1):
    a=int(b*4*SR); e=min(N,a+int(4.4*SR)); q=np.arange(e-a)/SR; env=np.minimum(1,q/.8)*np.minimum(1,(4.4-q)/.8)
    for f in AC[b%4]: m[a:e]+=.022*env*(np.sin(2*np.pi*f*q)+.3*np.sin(4*np.pi*f*q))
    for k in range(8):
        s=a+int(k*.5*SR); z=min(N,s+int(.45*SR)); 
        if s<N: q=np.arange(z-s)/SR; m[s:z]+=.022*np.sin(2*np.pi*AC[b%4][[0,2,1,2][k%4]]*2*q)*np.exp(-7*q)*np.minimum(1,q*200)
x=v*.95+m; x*=.89/abs(x).max(); sf.write("audio.wav",x,SR)
open("l.txt","w").write("".join(f"file 'a/{i:02}.mp4'\n" for i in range(n)))
subprocess.run("ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -i audio.wav -c:v copy -c:a aac -ar 48000 -b:a 160k -movflags +faststart -shortest centavo.mp4",shell=True,check=True)
caps=[]
for i,g in enumerate(G):
    if not caps or caps[-1][1]!=g[0]: caps.append((ini[i],g[0]))
open("descripcion.txt","w").write("¿Un millón de dólares hoy, o un centavo que se duplica cada día durante 30 días? Ana agarra el millón. Leo se queda con el centavo. Uno de los dos acaba de cometer un error enorme.\n\n"+"\n".join(f"{int(a//60)}:{int(a%60):02} {c}" for a,c in caps)+"\n\nEl nuevo trato: el centavo se duplica solo 20 días. ¿Millón o centavo? Escríbelo en los comentarios 👇\n\nHistoria ficticia. Los cálculos son aproximados y los porcentajes son ejemplos. No es un consejo de inversión. Voces generadas con inteligencia artificial.\n\n#curiosidades #matematicas #dinero\n"); print(open("descripcion.txt").read())
