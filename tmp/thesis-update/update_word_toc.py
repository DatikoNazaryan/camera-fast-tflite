import re
from docx import Document
from pypdf import PdfReader
p='output/doc/Smart_Sight.docx';d=Document(p);r=PdfReader('tmp/thesis-word-final2/Smart_Sight.pdf')
def norm(s):return re.sub(r'[\s:։]+','',s)
pages=[norm(x.extract_text()) for x in r.pages]
for q in d.paragraphs:
 if q.style.name!='Thesis TOC':continue
 label=q.text.rsplit('\t',1)[0]
 found=next((i+1 for i,t in enumerate(pages) if i>=3 and norm(label) in t),None)
 if found:
  for run in q.runs[1:]:run.text=''
  if q.runs:q.runs[0].text=label+'\t'+str(found)
  else:q.add_run(label+'\t'+str(found))
  print(label[:30],found)
d.save(p)
