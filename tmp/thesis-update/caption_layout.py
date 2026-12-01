import re
from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph
from docx.shared import Pt
from docx.oxml.ns import qn
p=Document('/Users/datiko/Datiko/Smart_Sight.docx')
for t in [p.tables[3],p.tables[4]]:
 for row in t.rows:
  row.height=None
  for cell in row.cells:
   for par in cell.paragraphs:
    par.paragraph_format.space_before=Pt(0)
    par.paragraph_format.space_after=Pt(0)
    par.paragraph_format.line_spacing=1
    par.paragraph_format.keep_with_next=True
    for drawing in par._p.xpath('.//w:drawing'):
     ext=drawing.xpath('.//wp:extent')[0]
     scale=int(Pt(270))/int(ext.get('cy'))
     for el in drawing.xpath('.//wp:extent | .//a:xfrm/a:ext'):
      el.set('cx',str(round(int(el.get('cx'))*scale)))
      el.set('cy',str(round(int(el.get('cy'))*scale)))
counts={'Նկար':0,'Աղյուսակ':0}
for el in p.element.body.iter(qn('w:p')):
 par=Paragraph(el,p._body)
 m=re.match(r'^(Նկար|Աղյուսակ)[`՝.:։]?\s*(\d+)\.?\s+(.+)$',par.text)
 if not m:continue
 name,num,title=m.groups();counts[name]+=1
 assert int(num)==counts[name],(name,num,counts[name])
 text=f'{name}` {num}. {title}'
 if par.runs:
  par.runs[0].text=text
  for run in par.runs[1:]:run.text=''
 else:par.add_run(text)
# Keep the two screenshot groups close together on the same page.
cap4=next(x for x in p.paragraphs if x.text.startswith('Նկար` 4.'))
cap4.paragraph_format.space_before=Pt(5)
cap4.paragraph_format.space_after=Pt(14)
cap4.paragraph_format.line_spacing=1
cap5=next(x for x in p.paragraphs if x.text.startswith('Նկար` 5.'))
cap5.paragraph_format.space_before=Pt(5)
cap5.paragraph_format.space_after=Pt(6)
cap5.paragraph_format.line_spacing=1
out=Path('output/doc/Smart_Sight.docx');p.save(out)
print(counts)
