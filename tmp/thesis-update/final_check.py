import re
import pypdfium2 as pdfium
from pypdf import PdfReader
from PIL import Image,ImageDraw
p='output/pdf/Smart_Sight_updated.pdf';d=pdfium.PdfDocument(p);r=PdfReader(p);orig=PdfReader('/Users/datiko/Downloads/Smart_Sight.pdf')
ns=list(range(23,31))+list(range(34,38));contact=Image.new('RGB',(1200,1260),'white')
for i,n in enumerate(ns):
 im=d[n-1].render(scale=.7).to_pil();im.thumbnail((280,390));contact.paste(im,((i%4)*300,(i//4)*420+20));ImageDraw.Draw(contact).text(((i%4)*300+10,(i//4)*420+3),str(n),fill='black')
contact.save('tmp/thesis-update/remaining.jpg')
assert len(r.pages)==42
text='\n'.join(p.extract_text() for p in r.pages)
for i in range(4,15):assert re.search('Նկար '+str(i)+r'\b',text),i
for phrase in ['բովանդակությունը բազա չի տեղադրվում','ապա գրում է պատկերը ֆայլային համակարգում','PostgreSQL-ի և սկավառակի միասնական']:assert phrase not in text,phrase
for n in [1,2,4,5,6,7,8,9,10,11,12,13,16,18,19,20]:assert r.pages[n-1].extract_text()==orig.pages[n-1].extract_text(),n
print('Verified 42 pages, figure numbers 4–14, preserved unaffected text, removed outdated storage descriptions.')
