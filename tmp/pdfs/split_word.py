from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.oxml.ns import qn
src=Document('output/pdf/Հայտ_լրացված.docx')
body=list(src.element.body)
idx=next(i for i,e in enumerate(body) if ''.join(e.itertext()) and e.tag==qn('w:p') and ''.join(e.xpath('.//w:t/text()'))=='Հավելված 2')
for name,els in [('Հայտ_լրացված.docx',body[:idx]),('Դիմում_լրացված.docx',body[idx+1:])]:
 d=deepcopy(src)
 for e in list(d.element.body):d.element.body.remove(e)
 els=[e for e in els if e.tag!=qn('w:sectPr')]
 while els and els[-1].xpath('.//w:br[@w:type="page"]'):els.pop()
 for e in els:d.element.body.append(deepcopy(e))
 d.element.body.append(deepcopy(src.element.body.sectPr))
 for t in d.tables:
  for r in t.rows:
   for c in r.cells:
    for p in c.paragraphs:
     for run in p.runs:
      run.text=run.text.replace('ուսումնամեթոդական/ուսումնագիտական/գիտամեթոդական','ուսումնամեթոդական/\nուսումնագիտական/\nգիտամեթոդական')
 d.save('output/pdf/'+name)
 print(name,len(d.tables))
