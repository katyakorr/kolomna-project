"""Постер и обзор вращения из собственных рендеров готового GLB."""
from pathlib import Path
from PIL import Image
OUT=Path(__file__).resolve().parent
with Image.open(OUT/'preview.png') as source:
 poster=source.convert('RGB');poster.thumbnail((720,720),Image.Resampling.LANCZOS)
 poster.save(OUT/'poster.webp',quality=84,method=6)
paths=sorted((OUT/'turntable-frames').glob('*.png'))
assert len(paths)==16, 'Нужны все 16 кадров обратного импорта GLB'
frames=[]
for path in paths:
 with Image.open(path) as source:
  frames.append(source.convert('RGB').quantize(colors=192))
frames[0].save(OUT/'turntable.gif',save_all=True,append_images=frames[1:],duration=160,loop=0,optimize=False,disposal=2)
# A compact review sheet helps inspect the full rotation without playing the GIF.
sheet=Image.new('RGB',(1200,1200),'white')
for index,path in enumerate(paths):
 with Image.open(path) as source:
  source=source.convert('RGB');source.thumbnail((300,300),Image.Resampling.LANCZOS)
  sheet.paste(source,((index%4)*300,(index//4)*300))
sheet.save(OUT/'rotation-check.jpg',quality=90)
print('Poster, 16-frame rotation and review sheet created')
