"""Generate original channel artwork at YouTube dimensions. Run from repo root."""
from PIL import Image,ImageDraw,ImageFont,features
import subprocess,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
def ft(n,tamil=False):
    family='Noto Sans Tamil:style=Bold' if tamil else 'DejaVu Sans:style=Bold'
    p=subprocess.check_output(['fc-match','-f','%{file}',family],text=True)
    if tamil and ('Tamil' not in p or not features.check_feature('raqm')):raise RuntimeError('Install Noto Sans Tamil and RAQM-enabled Pillow.')
    return ImageFont.truetype(p,n,layout_engine=ImageFont.Layout.RAQM)
def sprout(img,cx,cy,r):
    d=ImageDraw.Draw(img);w=int(r*.1)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill='#FFE08F')
    # Warm smiling seed + leaves, original vector motif
    d.ellipse((cx-r*.57,cy-r*.02,cx+r*.57,cy+r*.82),fill='#F9AF78',outline='#29475F',width=w)
    d.line((cx,cy+r*.08,cx,cy-r*.47),fill='#2C8969',width=w)
    d.ellipse((cx-r*.55,cy-r*.68,cx-r*.02,cy-r*.24),fill='#64BD87',outline='#2C8969',width=max(3,w//2))
    d.ellipse((cx+r*.02,cy-r*.77,cx+r*.6,cy-r*.30),fill='#83C99B',outline='#2C8969',width=max(3,w//2))
    for x in (cx-r*.20,cx+r*.20):d.ellipse((x-r*.055,cy+r*.24,x+r*.055,cy+r*.35),fill='#29475F')
    d.arc((cx-r*.13,cy+r*.28,cx+r*.13,cy+r*.48),0,180,fill='#29475F',width=max(3,w//2))
def draw_text(d,xy,text,size,color,tamil=False):
    d.text(xy,text,font=ft(size,tamil),anchor='mm',fill=color)
logo=Image.new('RGB',(800,800),'#E2F4ED');d=ImageDraw.Draw(logo)
d.ellipse((42,42,758,758),fill='#FFF7DD')
sprout(logo,400,326,260)
draw_text(d,(400,642),'KuttySprout',76,'#29475F')
draw_text(d,(400,715),'KIDS',40,'#2C8969')
logo.save(HERE/'KuttySprout_Logo_800x800.png')
banner=Image.new('RGB',(2560,1440),'#E2F4ED');d=ImageDraw.Draw(banner)
d.ellipse((-520,530,980,1920),fill='#B7E4D2');d.ellipse((1520,-430,3090,1080),fill='#CDE9F8')
for x,y,r,col in [(350,270,62,'#FFE08F'),(2240,370,80,'#F9BFCC'),(250,1130,73,'#C6BCE9'),(2140,1180,78,'#FFE08F')]:
    d.ellipse((x-r,y-r,x+r,y+r),fill=col)
# Essential banner text stays in 1546x423 centered safe area (x 507–2053, y 508–930)
d.rounded_rectangle((515,524,2045,916),radius=76,fill='#FFF7DD')
sprout(banner,725,719,150)
draw_text(d,(1370,619),'KuttySprout Kids',103,'#29475F')
draw_text(d,(1370,737),'குட்டி ஸ்ப்ரவுட்',62,'#2C8969',True)
draw_text(d,(1370,829),'Rhymes • Learning • Drawing  |  Tamil + English',38,'#29475F')
banner.save(HERE/'KuttySprout_Banner_2560x1440.png')
print('Created logo and banner:',HERE)
