import pypdfium2 as pdfium
from pypdf import PdfReader
from PIL import Image,ImageOps,ImageDraw
p='output/pdf/Smart_Sight_updated.pdf';d=pdfium.PdfDocument(p)
ns=[3,14,15,17,21,22,31,32,33,38,39,40,41,42]
thumbs=[]
for n in ns:
 im=d[n-1].render(scale=1.3).to_pil();im.save(f'tmp/thesis-update/final-{n}.png')
 im.thumbnail((298,422));tile=Image.new('RGB',(318,452),'#ddd');tile.paste(im,(10,20));ImageDraw.Draw(tile).text((10,4),str(n),fill='black');thumbs.append(tile)
contact=Image.new('RGB',(318*4,452*4),'white')
for i,im in enumerate(thumbs):contact.paste(im,((i%4)*318,(i//4)*452))
contact.save('tmp/thesis-update/contact.jpg')
r=PdfReader(p)
for n in [21,22,32,33,40,42]:
 text=r.pages[n-1].extract_text();open(f'tmp/thesis-update/final-{n}.txt','w').write(text)
 print(n,text[:160].replace('\n',' '))
