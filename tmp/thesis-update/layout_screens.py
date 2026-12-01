import copy,io,re
from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT,WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
root=Path('/Users/datiko/Developer/camera-fast-tflite')
d=Document('/Users/datiko/Datiko/Smart_Sight.docx')
ps=list(d.paragraphs)
cap6=next(p for p in ps if p.text.startswith('Նկար 6 '))
idx=ps.index(cap6);photo_p=ps[idx-1]
logo_p=ps[idx+1];oldcap7=ps[idx+2]
oldcap8=next(p for p in ps if p.text.startswith('Նկար 8 '))
oldtable=next(t for t in d.tables if t.rows[0].cells[0].text=='Պատմություն')

def blob(el):
 rid=el.xpath('.//a:blip')[0].get(qn('r:embed'))
 return d.part.related_parts[rid].blob
photo=blob(photo_p._p);logo=blob(logo_p._p)
history=blob(oldtable.cell(1,0)._tc);settings=blob(oldtable.cell(1,1)._tc)
# Existing captions at and after the central-crop diagram shift by one.
def settext(p,t):
 if p.runs:
  p.runs[0].text=t
  for r in p.runs[1:]:r.text=''
 else:p.add_run(t)
for p in ps:
 if p.text.startswith('Նկար '):
  m=re.match(r'Նկար (\d+)',p.text)
  if m and int(m[1])>=9:settext(p,re.sub(r'^Նկար \d+','Նկար '+str(int(m[1])+1),p.text))
for t in d.tables:
 if t.rows[0].cells[0].text.strip()=='Նկար':
  for row in t.rows[1:]:
   p=row.cells[0].paragraphs[0]
   if p.text.isdigit():settext(p,str(int(p.text)+1))

anchor=photo_p._p

def newpara(style='Thesis Figure',text=''):
 p=d.add_paragraph(text,style)
 anchor.addprevious(p._p)
 return p

def fit_picture(p,data,height,max_width=210):
 im=Image.open(io.BytesIO(data));w,h=im.size
 width=height*w/h
 if width>max_width:height=height*max_width/width;width=max_width
 p.add_run().add_picture(io.BytesIO(data),width=Pt(width),height=Pt(height))
 p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 p.paragraph_format.first_line_indent=Pt(0)
 p.paragraph_format.line_spacing=1
 p.paragraph_format.space_before=Pt(0)
 p.paragraph_format.space_after=Pt(0)
 return p

def table(rows):
 t=d.add_table(rows=rows,cols=2);anchor.addprevious(t._tbl)
 t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for col in t.columns:col.width=Pt(233.8)
 pr=t._tbl.tblPr
 borders=OxmlElement('w:tblBorders')
 for side in ['top','left','bottom','right','insideH','insideV']:
  x=OxmlElement('w:'+side);x.set(qn('w:val'),'nil');borders.append(x)
 pr.append(borders)
 for row in t.rows:
  row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
  for cell in row.cells:
   cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   for p in cell.paragraphs:
    p.paragraph_format.first_line_indent=Pt(0)
    p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0)
    p.paragraph_format.line_spacing=1
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 return t

def caption(p,text):
 p.style=d.styles['Thesis Caption'];p.add_run(text)
 p.paragraph_format.space_before=Pt(6);p.paragraph_format.space_after=Pt(6)
 p.paragraph_format.keep_with_next=False
 p.paragraph_format.line_spacing=1.2

start=newpara('Normal');start.paragraph_format.page_break_before=True
start.paragraph_format.space_before=Pt(0);start.paragraph_format.space_after=Pt(0);start.paragraph_format.line_spacing=Pt(1)
start.add_run().font.size=Pt(1)
top=table(2)
fit_picture(top.cell(0,0).paragraphs[0],photo,180)
fit_picture(top.cell(0,1).paragraphs[0],logo,180)
caption(top.cell(1,0).paragraphs[0],'Նկար 6. Ճանաչված օբյեկտի լուսանկարը և արդյունքը')
caption(top.cell(1,1).paragraphs[0],'Նկար 7. «Smart Sight» հավելվածի SS տարբերանշանը')
sp=newpara('Normal');sp.paragraph_format.space_after=Pt(0);sp.paragraph_format.space_before=Pt(0);sp.paragraph_format.line_spacing=Pt(16);sp.add_run().font.size=Pt(1)
bottom=table(2)
for i,label in enumerate(['Պատմություն','Առանձին ճանաչում (Single history)']):
 p=bottom.cell(0,i).paragraphs[0];p.add_run(label);p.style=d.styles['Thesis Caption'];p.paragraph_format.space_after=Pt(6)
fit_picture(bottom.cell(1,0).paragraphs[0],history,280)
fit_picture(bottom.cell(1,1).paragraphs[0],Path('/Users/datiko/Downloads/5219933136953745591.jpg').read_bytes(),280)
cap=newpara('Thesis Caption');caption(cap,'Նկար 8. Պատմության և առանձին ճանաչման միջերեսները')
# Separate settings page, continuing with the next section beneath it.
p=newpara();p.paragraph_format.page_break_before=True
fit_picture(p,settings,320);p.paragraph_format.keep_with_next=True
cap=newpara('Thesis Caption');caption(cap,'Նկար 9. Կարգավորումների միջերեսը')
head=next(p for p in ps if p.style.name=='Thesis Subchapter' and p.text.startswith('3.2 Տեսահոսքի'))
head.paragraph_format.page_break_before=False
for p in [photo_p,cap6,logo_p,oldcap7,oldcap8]:p._p.getparent().remove(p._p)
oldtable._tbl.getparent().remove(oldtable._tbl)
# Use unique drawing IDs, including the newly inserted pictures.
for i,e in enumerate(d.element.xpath('.//wp:docPr'),1):e.set('id',str(i));e.set('name',f'Picture {i}')
out=root/'output/doc/Smart_Sight.docx';d.save(out)
print(out)
