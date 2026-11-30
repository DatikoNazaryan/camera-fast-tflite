from pathlib import Path
from xml.sax.saxutils import escape
from docx import Document
from docx.text.paragraph import Paragraph as DP
from docx.table import Table as DT
from docx.oxml.ns import qn
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT,TA_RIGHT,TA_CENTER,TA_JUSTIFY
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,KeepTogether
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
pdfmetrics.registerFont(TTFont('Sylfaen','/Library/Fonts/sylfaen.ttf'))
pdfmetrics.registerFontFamily('Sylfaen',normal='Sylfaen',bold='Sylfaen',italic='Sylfaen',boldItalic='Sylfaen')
styles={k:ParagraphStyle(k,fontName='Sylfaen',fontSize=12,leading=18,alignment=v,spaceAfter=6,splitLongWords=False) for k,v in [('left',TA_LEFT),('right',TA_RIGHT),('center',TA_CENTER),('body',TA_JUSTIFY)]}
cell=ParagraphStyle('cell',parent=styles['left'],spaceAfter=3,leading=18)
d=Document('output/pdf/Հայտ_լրացված.docx')
parts=[[],[]];part=0
for el in d.element.body:
 if el.tag==qn('w:p'):
  p=DP(el,d)
  if p.text=='Հավելված 2':
   if parts[0] and isinstance(parts[0][-1],PageBreak):parts[0].pop()
   part=1
   continue
  if el.xpath('.//w:br[@w:type="page"]'):
   parts[part].append(PageBreak());continue
  if not p.text:
   parts[part].append(Spacer(1,18));continue
  align={0:'left',1:'center',2:'right',3:'body'}.get(p.alignment,'body')
  if p.style.name=='Title':align='center'
  txt=escape(p.text).replace('\n','<br/>')
  if p.text=='Դիմում' or (p.runs and all(r.bold for r in p.runs)) or p.style.name=='Title':txt='<b>'+txt+'</b>'
  pp=Paragraph(txt,styles[align]);parts[part].append(pp)
 elif el.tag==qn('w:tbl'):
  t=DT(el,d)
  widths=[c.width.pt for c in t.columns]
  data=[[Paragraph(escape(c.text).replace('\n','<br/>'),cell) for c in r.cells] for r in t.rows]
  tbl=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
  tbl.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.4,colors.grey),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
  parts[part].append(tbl);parts[part].append(Spacer(1,8))
def footer(c,d):
 c.setFont('Sylfaen',10);c.drawCentredString(A4[0]/2,1.4*cm,str(d.page))
for name,flow in zip(['Հայտ_լրացված.pdf','Դիմում_լրացված.pdf'],parts):
 SimpleDocTemplate('output/pdf/'+name,pagesize=A4,leftMargin=2.5*cm,rightMargin=2.5*cm,topMargin=2.5*cm,bottomMargin=2.5*cm,title=name[:-4],author='').build(flow,onFirstPage=footer,onLaterPages=footer)
 print(name)
