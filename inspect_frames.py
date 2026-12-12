from src.movie import Movie
from PIL import Image
from pathlib import Path
Path('checks').mkdir(exist_ok=True)
m=Movie(480,270)
images=[r['end']-.11 for r in m.rows]
images+=[2.3,4.95,7.7,11.6,51.72,75.1,80.5,84.21,89.75,93,165,170.28,175,180.1,184.1,189.25]
for j in range(0,len(images),16):
    sheet=Image.new('RGB',(1920,1080))
    for k,t in enumerate(images[j:j+16]):
        sheet.paste(Image.frombytes('RGBA',(480,270),m.frame(t)),(k%4*480,k//4*270))
    sheet.save('checks/board%d.jpg'%(j//16),quality=94)
print(m.iy,len(m.cache))
