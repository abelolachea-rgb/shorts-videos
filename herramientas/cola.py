import json,sys; sys.path.insert(0,"/home/user/voz")
from guiones import V
D={x[0]:x for x in V}; plan=json.load(open("plan.json"))
TE={"d":(["dinero","ahorro","millonario","finanzas"],["¿En qué lo gastarías tú?","¿Lo habrías adivinado?","¿Qué cifra te ha sorprendido más?"]),
"e":(["espacio","universo","planetas","astronomia"],["¿Irías si pudieras?","¿Qué planeta quieres en el próximo vídeo?","¿Lo sabías?"]),
"t":(["tiempo","vida","datos curiosos"],["¿En qué quieres gastar tu tiempo?","¿Te lo imaginabas?","¿Cuál es tu número?"]),
"m":(["matematicas","probabilidad","acertijo","numeros"],["¿Qué número dijiste antes de ver la respuesta?","¿Acertaste alguna?","¿A quién se lo vas a contar?"]),
"v":(["vida diaria","sabias que","datos curiosos"],["¿Cuál es tu caso?","¿Lo habrías adivinado?","¿Qué calculamos ahora?"]),
"c":(["cuerpo humano","ciencia","salud"],["¿Te lo imaginabas?","¿Qué parte del cuerpo calculamos ahora?","¿Lo sabías?"]),
"s":(["matematicas","sabias que","datos curiosos"],["¿Lo habrías adivinado?","¿Acertaste alguna?","¿Qué calculamos ahora?"])}
HT={"d":"#dinero","e":"#espacio","t":"#tiempo","m":"#matematicas","v":"#sabiasque","c":"#cuerpohumano","s":"#sabiasque"}
R="/home/user/shorts-videos/cola.json"; q=json.load(open(R)); hechos={x["archivo"] for x in q}
cnt={}
for p in plan:
    i=p["id"]; k=i[0]; n=cnt[k]=cnt.get(k,-1)+1; tg,pr=TE[k]
    desc=f"{pr[n%3]} Déjalo en los comentarios 👇\n\nCómo lo calculamos: {D[i][2][0].lower()+D[i][2][1:] if not D[i][2].startswith(('Usain','Universo')) else D[i][2]}.\n\nSuscríbete: 2 datos nuevos al día. Voz generada con IA.\n\n#shorts #curiosidades {HT[k]}"
    f=f"mes/{i}.mp4"; e=next((x for x in q if x["archivo"]==f),None)
    if e is None: e=dict(archivo=f,titulo=D[i][1],descripcion="",estado="pendiente",aprobado=True,youtube_id=None); q.append(e)
    if e["estado"]=="pendiente": e.update(descripcion=desc,etiquetas=["curiosidades","datos curiosos en español"]+[t for t in tg if t!="datos curiosos"],hora_utc=p["utc"])
json.dump(q,open(sys.argv[1] if len(sys.argv)>1 else R,"w"),ensure_ascii=False,indent=1)
print(len(q),sum(x["estado"]=="pendiente" for x in q)); print(q[2]["descripcion"],q[7],sep="\n")
