from pypdf import PdfReader
from pypdf._cmap import get_encoding

def records(page):
 maps={}
 for name,ref in page['/Resources']['/Font'].items():
  enc,cm=get_encoding(ref.get_object()); table={}
  for b in range(256):
   first=enc.get(b,chr(b)) if isinstance(enc,dict) else bytes([b]).decode(enc,errors='replace')
   table[b]=''.join(cm.get(c,c) for c in first)
  maps[name]=table
 font=None;x=y=0;out=[]
 for i,(args,op) in enumerate(page.get_contents().operations):
  if op==b'BT':x=y=0
  elif op==b'Tf':font=args[0]
  elif op in [b'Td',b'TD']:x+=float(args[0]);y+=float(args[1])
  elif op==b'Tm':x=float(args[4]);y=float(args[5])
  elif op in [b'Tj',b'TJ']:
   values=args[0] if op==b'TJ' else args
   txt=''
   for v in values:
    if isinstance(v,(str,bytes)):
     data=v.original_bytes if hasattr(v,'original_bytes') else v
     if isinstance(data,str):data=data.encode('latin1')
     txt+=''.join(maps[font].get(b,chr(b)) for b in data)
   out.append(dict(i=i,x=x,y=y,font=font,text=txt))
 return out,maps
if __name__=='__main__':
 r=PdfReader('/Users/datiko/Downloads/Smart_Sight.pdf')
 for n in [14,15,17,31,32,37,38,41]:
  print('\nPAGE',n)
  rec,_=records(r.pages[n-1])
  for a in rec:
   if a['text'].strip():print(round(a['x'],1),round(a['y'],1),a['font'],repr(a['text']))
