from motor import *
im=Image.new("RGB",(1920,1080),(18,22,48)); d=ImageDraw.Draw(im)
for i in range(18): a=i*math.pi/9; d.polygon([(1450,560),(1450+2200*math.cos(a),560+2200*math.sin(a)),(1450+2200*math.cos(a+.17),560+2200*math.sin(a+.17))],fill=(32,40,86))
R0=random.Random(3)
for c in range(7):
    h=[260,430,600,760,640,450,280][c]; x=1090+c*108
    for y in range(1010-h,1010,26): d.rectangle((x,y,x+100,y+22),fill=(105,195,125)); d.rectangle((x+38,y,x+62,y+22),fill=(225,240,215))
persona(d,1200,1010,1.9)
d.text((70,250),"1.000",font=ft(330),fill=Y,anchor="lm"); d.text((70,500),"MILLONES",font=ft(185),fill=Y,anchor="lm")
d.rounded_rectangle((70,680,960,850),24,fill=R); d.text((515,765),"IMPOSIBLE GASTAR",font=ft(88),fill=WH,anchor="mm")
im.resize((1280,720),Image.LANCZOS).save("miniatura.png")
