from motor import *
im=Image.new("RGB",(1920,1080),(30,60,130)); d=ImageDraw.Draw(im); d.rectangle((960,0,1920,1080),fill=(190,80,30))
pj(d,300,1130,1.75,"ana","risa",1); maletin(d,700,900,1.5); pj(d,1610,1130,1.75,"leo","duda",1); moneda(d,1210,850,130)
d.text((480,150),"1 MILLÓN",font=ft(180),fill=Y,anchor="mm",stroke_width=8,stroke_fill=N); d.text((1440,150),"1 CENTAVO",font=ft(160),fill=WH,anchor="mm",stroke_width=8,stroke_fill=N)
d.ellipse((830,300,1090,560),fill=WH); d.text((960,430),"¿?",font=ft(160),fill=N,anchor="mm")
im.resize((1280,720),Image.LANCZOS).save("miniatura.png")
