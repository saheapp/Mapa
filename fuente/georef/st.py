src=open('georef/fit.py').read()
exec(src[:src.index("g=json.load")])
from PIL import ImageDraw
im=Image.fromarray(np.array(bg.convert('RGB'))).convert('RGB')
px=np.array(im);px[st]=(px[st]*[.75,.85,1]).astype(np.uint8);px[dm]=(px[dm]*[1,.75,.55]).astype(np.uint8)
im=Image.fromarray(px);d=ImageDraw.Draw(im)
ys,xs=np.where(st);print(xs.min(),xs.max(),ys.min(),ys.max())
for x in range(700,1020,20):
    d.line([(x,540),(x,548)],fill=(0,0,0));d.text((x-8,528),str(x),fill=(0,0,0))
for y in range(580,1060,20):
    d.line([(690,y),(698,y)],fill=(0,0,0));d.text((668,y-5),str(y),fill=(0,0,0))
im.crop((660,515,1040,1060)).resize((1140,1635),Image.LANCZOS).save('georef/st.png')
