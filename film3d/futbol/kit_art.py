from PIL import Image,ImageDraw,ImageFont
import glob
f=[x for x in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'CondensedBold' in x or 'Condensed-Bold.' in x or 'NarrowBold' in x or 'Narrow-Bold.' in x]+['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
F=lambda s:ImageFont.truetype(f[0],s)
print(f[:3])
N=2048
def im(): return Image.new('RGBA',(N,N),(0,0,0,0))
def crest(d,x,y,r,a,b,k):
    d.polygon([(x-r,y-r),(x+r,y-r),(x+r,y+r*.3),(x,y+r*1.25),(x-r,y+r*.3)],fill=a); q=r*.82
    d.polygon([(x-q,y-q),(x+q,y-q),(x+q,y+q*.3),(x,y+q*1.2),(x-q,y+q*.3)],fill=b)
    if k: d.polygon([(x,y-q*.7),(x+q*.6,y+q*.5),(x-q*.6,y+q*.5)],fill=a)
    else:
        d.ellipse([x-q*.5,y-q*.6,x+q*.5,y+q*.4],fill=a); d.rectangle([x-q*.12,y-q*.8,x+q*.12,y+q*.9],fill=a)
for k,(num,ink,a,b) in enumerate((("8",(242,239,230,255),(242,239,230,255),(20,20,24,255)),("4",(15,90,107,255),(15,90,107,255),(233,176,60,255)))):
    i=im(); d=ImageDraw.Draw(i)
    if k==0: d.polygon([(0,600),(0,1100),(N,1560),(N,1060)],fill=(20,20,24,255))
    else:
        for y in (840,1000,1160): d.rectangle([0,y,N,y+62],fill=(15,90,107,255))
    d.text((N/2,1060),num,font=F(940),fill=ink,anchor='mm',stroke_width=0 if k==0 else 26,stroke_fill=(233,236,239,255))
    crest(d,1480,430,100,a,b,k); i.save(f'art{k}.png')
    i=im(); d=ImageDraw.Draw(i); w=(242,239,230,255)
    d.text((1500,1024),num,font=F(360),fill=w,anchor='mm'); i.save(f'num{k}.png')
