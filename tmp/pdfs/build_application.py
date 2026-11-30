from pathlib import Path
import json,re
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
B=Path(__file__).parent
D=json.loads((B/'details.json').read_text()) if (B/'details.json').exists() else {}
blank='________________________________'
def val(k): return D.get(k) or blank
th=(B/'thesis.txt').read_text()
def clean(s): return re.sub(r'\s+',' ',s).strip()
purpose=clean(th.split('Աշխատանքի նպատակը։',1)[1].split('Աշխատանքի  խնդիրները։',1)[0])
tasks=clean(th.split('Աշխատանքի  խնդիրները։',1)[1].split('--- PAGE 6 ---',1)[0])
relevance=clean(th.split('Թեմայի  արդիականությունը։',1)[1].split('Աշխատանքի նպատակը։',1)[0]);relevance=re.sub(r'--- PAGE 5 ---\s*5','',relevance);relevance=clean(relevance)
title='Իրական ժամանակում օբյեկտների ճանաչման և նույնականացման ինտելեկտուալ բջջային համակարգի մշակում'
doc=Document(); sec=doc.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Cm(2.5)
for name in ['Normal','Title','Heading 1','Heading 2']:
 s=doc.styles[name];s.font.name='Sylfaen';s.font.size=Pt(12);s.font.color.rgb=RGBColor(0,0,0)
 s._element.get_or_add_rPr().rFonts.set(qn('w:hAnsi'),'Sylfaen');s._element.rPr.rFonts.set(qn('w:ascii'),'Sylfaen')
 s.paragraph_format.line_spacing=1.5;s.paragraph_format.space_after=Pt(6)
s=doc.styles['Normal'];s.paragraph_format.alignment=A.JUSTIFY
f=sec.footer.paragraphs[0];f.alignment=A.CENTER
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld)
def p(t='',bold=False,align=None,after=6):
 x=doc.add_paragraph();x.paragraph_format.space_after=Pt(after)
 if align is not None:x.alignment=align
 r=x.add_run(t);r.bold=bold;return x
def h(t):
 x=p(t,True);x.paragraph_format.keep_with_next=True;return x
def page(form=None,heading=None):
 doc.add_page_break()
 if form:p(form,align=A.RIGHT)
 if heading:p(heading,True,A.CENTER,14)
def table(headers,rows,widths):
 t=doc.add_table(rows=1,cols=len(headers));t.autofit=False
 for c,w in zip(t.columns,widths):c.width=Cm(w)
 for c,s in zip(t.rows[0].cells,headers):c.text=s
 for row in rows:
  for c,s in zip(t.add_row().cells,row):c.text=str(s)
 for row in t.rows:
  pr=row._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  for c,w in zip(row.cells,widths):
   c.width=Cm(w)
   for pp in c.paragraphs:
    pp.alignment=A.LEFT;pp.paragraph_format.space_after=Pt(3)
   tcp=c._tc.get_or_add_tcPr(); borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'808080');borders.append(e)
   tcp.append(borders)
 for c in t.rows[0].cells:
  for r in c.paragraphs[0].runs:r.bold=True
 return t
p('«ՇԻՐԱԿԻ Մ. ՆԱԼԲԱՆԴՅԱՆԻ ԱՆՎԱՆ ՊԵՏԱԿԱՆ ՀԱՄԱԼՍԱՐԱՆ» ՀԻՄՆԱԴՐԱՄՈՒՄ ԳԻՏԱՀԵՏԱԶՈՏԱԿԱՆ ՄԵԿՆԱՐԿԱՅԻՆ (START UP) ՆԱԽԱԳԾԵՐԻ ԻՐԱԿԱՆԱՑՄԱՆ ՄՐՑՈՒՅԹԻՆ ՄԱՍՆԱԿՑՈՒԹՅԱՆ',True,A.CENTER)
for _ in range(5):p()
x=doc.add_paragraph('ՀԱՅՏ','Title');x.alignment=A.CENTER
for st in doc.styles:
 if st.type == 1:
  pp=st.element.find(qn('w:pPr'))
  if pp is not None:
   for bb in list(pp.findall(qn('w:pBdr'))):pp.remove(bb)
for _ in range(6):p()
p('Հայտը հանձնված է '+D.get('date','«27» նոյեմբերի 2026 թ.')+'    Ծածկագիր՝ __________')
p('(լրացվում է ՇՊՀ-ի Գիտական քաղաքականության և նորարարության կենտրոնում)',align=A.CENTER)
page('Ձև 1','ՏԻՏՂՈՍԱԹԵՐԹ')
p('1. Հայտի վերնագիրը՝ '+title)
p('Բնագավառը՝ '+val('field'))
p('2. Բանալի բառեր՝ տեսահոսք, դասակարգում, բազմալեզվություն, ձայնարձագանք, պատմություն, տեսախցիկ, նույնականացում։')
p('3. Խմբի ղեկավար՝ հետազոտող-մենթորի')
for label,key in [('Ազգանունը, անունը, հայրանունը','mentor_name'),('Ծննդյան թիվը','mentor_birth'),('Գիտական աստիճանը, կոչումը','mentor_degree'),('Պաշտոնը','mentor_position'),('Հեռախոսահամարը','mentor_phone'),('Էլեկտրոնային հասցեն','mentor_email')]:p(label+'՝ '+val(key))
p('4. Ֆակուլտետը՝ Բնագիտամաթեմատիկական')
p('5. Ամբիոնը՝ Մաթեմատիկայի, ֆիզիկայի և ՏՏ')
p('6. Խմբի ղեկավար՝ հետազոտող-մենթորի ստորագրությունը՝ __________')
p(D.get('date','«27» նոյեմբերի 2026 թ.'))
page('Ձև 2','ՀԱՅՏԻ ՀԱԿԻՐՃ ՆԿԱՐԱԳՐՈՒԹՅՈՒՆ')
summary='''Նախագծի նպատակն է մշակել «Smart Sight» բջջային հավելված, որը տեսախցիկի միջոցով իրական ժամանակում կճանաչի շրջապատող օբյեկտները, կներկայացնի դրանց հայերեն, ռուսերեն և անգլերեն անվանումները և կապահովի ձայնային արձագանք։ Լուծումը հիմնվում է React Native և Expo միջավայրի ու սարքի վրա աշխատող TensorFlow Lite մոդելի համատեղ կիրառման վրա։ Հետազոտությունը ներառում է տեսահոսքի կենտրոնական հատվածի նախամշակումը, օբյեկտի դասի ընտրությունը, արդյունքի հաստատումը, լուսանկարի պահպանումը, բազմալեզու միջերեսը և օգտատիրոջ ճանաչումների պատմության կազմակերպումը։ Հայերեն անվանումները հնչեցվում են տեղային ձայնագրություններով, իսկ ռուսերենն ու անգլերենը՝ սարքի խոսքային ծառայությամբ։ Նախատեսվում է ստուգել մոդելի և լեզվական ռեսուրսների համապատասխանությունը, իրականացնել գործառույթների փորձարկումներ և սարքային չափումներ՝ տարբերակելով ճանաչման ճշտությունը, մոդելի ուշացումը և ամբողջ սցենարի տևողությունը։ Ակնկալվում է ստանալ գործածելի նախատիպ և դրա գնահատման արդյունքներ՝ կրթական ու տեղեկատվական կիրառությունների համար։'''
p(summary);print('summary words',len(summary.split()))
page('Ձև 3','ՆԱԽԱԳԻԾ')
h('Նախագծի նպատակը և խնդիրները')
p(purpose);p(tasks)
page(heading='Նախագծի արդիականությունը և նորույթը')
p(relevance)
h('Նախագծի նորույթը')
p('Նախագծի կիրառական նորույթը տեղային ճանաչումը, հայերեն, ռուսերեն և անգլերեն անվանումները, ձայնային արձագանքը և անհատական պատմությունը մեկ բջջային միջավայրում համատեղելն է։ Հայերենի համար կիրառվում են հավելվածում ներառված ձայնագրություններ, իսկ ռուսերենի և անգլերենի համար՝ սարքի խոսքային ծառայությունը։ Մոդելի 631 դասերը կապակցվում են երեք լեզուների համապատասխան անվանումների և հայերեն ձայնային ռեսուրսների հետ։')
p('Երրորդ գլխում ներկայացված լուծման հիման վրա հետագա հետազոտությունն ուղղված է ճանաչման արդյունքի և սերվերային պահպանման տարանջատմանը, թեկնածուի կայունացման կանոնի ճշգրտմանը, վստահության գնահատականի միատեսակ հաշվարկին և տվյալների պաշտպանության կատարելագործմանը։ Նոր մոդելի ուսուցման կամ նոր ճանաչման ալգորիթմի ստեղծման հավակնություն չի առաջադրվում։')
page(heading='Հետազոտության ծրագիրը՝ ըստ եռամսյակների')
rows=[['1','Նախնական փուլ','Ալգորիթմների ուսումնասիրություն, պահանջներ, մոդելի և ռեսուրսների ստուգում։','Պահանջներ և համակարգի սխեմա։','I'],['2','Ճանաչում','Միջերես, տեսահոսքի նախամշակում, մոդելի կապակցում և դասի ընտրություն։','Ճանաչման աշխատող նախատիպ։','II'],['3','Լեզու և ձայն','Անվանումներ, ձայն, հաշիվներ, լուսանկարների և պատմության պահպանում։','Երեք լեզվով աշխատող ամբողջական նախատիպ։','III'],['4','Որակի ստուգում','Սարքային չափումներ, գործառույթների ստուգում, բարելավում, հոդված և զեկուցումներ։','Գնահատման արդյունքներ և ամփոփ հաշվետվություն։','IV']]
table(['N','Անվանումը','Համառոտ բովանդակությունը','Ակնկալվող արդյունքները','Փուլը'],rows,[.6,3.1,5,4.6,2.7])
p('Տևողությունը՝ 12 ամիս։ Եռամսյակները հաշվարկվում են նախագծի մեկնարկից։')
page(heading='Ակնկալվող արդյունքները')
for s in ['React Native և Expo հիմքով «Smart Sight» բջջային հավելվածի նախատիպ՝ սարքի վրա կատարվող դասակարգմամբ։','Հայերեն, ռուսերեն և անգլերեն անվանումների և ձայնային արձագանքի միասնական միջավայր՝ 631 դասի ռեսուրսների համապատասխանության ստուգմամբ։','Օգտատերերի հաշիվներ, լուսանկարների պահպանում և անհատական ճանաչումների պատմություն՝ սերվերային ենթահամակարգի միջոցով։','Գործառութային փորձարկումների և սարքային չափումների արդյունքներ՝ ճանաչման ճշտության, ընդունված պատասխանների բաժնի և ուշացման գնահատմամբ։','Առնվազն մեկ գիտական/գիտամեթոդական հոդվածի հրատարակում՝ կարգով նախատեսված ամսագրում, խմբի բոլոր անդամների համահեղինակությամբ և ՇՊՀ ֆինանսավորման նշումով։','Արդյունքների ներկայացում առնվազն մեկ գիտաժողովում և մասնագիտական ամբիոնի գիտական սեմինարում, ինչպես նաև առնվազն մեկ կուրսային աշխատանքում՝ կարգով պահանջվող նշումներով։','Նախագծի ամփոփիչ հաշվետվություն։']:p('• '+s)
page(heading='Օգտագործված գրականության ցանկը')
bib=th.split('ՕԳՏԱԳՈՐԾՎԱԾ ԳՐԱԿԱՆՈՒԹՅԱՆ ՑԱՆԿ\n',1)[1].split('--- PAGE 40 ---',1)[0]
for s in re.split(r'\n(?=\d+\.)',bib.strip()):p(clean(s))
members=D.get('members',[{}, {}, {}])
for member in members:
 page('Ձև 4','ՏԵՂԵԿՈՒԹՅՈՒՆ ԽՄԲԻ ԱՆԴԱՄԻ ՄԱՍԻՆ')
 p('(ՂԵԿԱՎԱՐ-ՀԵՏԱԶՈՏՈՂ ՄԵՆԹՈՐ, ԿԱՏԱՐՈՂ-ՄԵՆԹԻ)',align=A.CENTER)
 labels=[('Ազգանուն, անուն, հայրանուն (հայերեն)','name'),('Ծննդյան տարեթիվն ու ծննդավայրը','birth'),('Կրթությունը (բուհ, մասնագիտություն)','education'),('Գիտական աստիճանը, կոչումը','degree'),('Պաշտոնը (առկայության դեպքում)','position'),('Հեռախոսահամարը','phone'),('Էլեկտրոնային հասցեն','email'),('Հրատարակված գիտական հոդվածների թիվը','articles'),('Ուսումնամեթոդական/ուսումնագիտական/գիտամեթոդական աշխատանքների, մենագրությունների թիվը','books')]
 table(['Տվյալը','Տեղեկությունը'],[[s,member.get(k,blank)] for s,k in labels],[8,8])
 p('Նախագծի բնագավառի ուղղությամբ վերջին 5 տարում կարգով սահմանված ամսագրերում հրատարակված գիտական հոդվածները, ուսումնամեթոդական/ուսումնագիտական/գիտամեթոդական աշխատանքները, մենագրությունները՝ նշելով հեղինակներին, վերնագիրը, հրատարակությունը, տարին, հատորը և էջերը։')
 for s in member.get('publications',[blank]):p(s)
page('Ձև 5','ՆԱԽԱԳԾԻ ՖԻՆԱՆՍԱԿԱՆ ՆԱԽԱՀԱՇԻՎ')
p('Նախագծի ծածկագիրը՝ ____________________')
p('(լրացվում է ՇՊՀ-ի Գիտական քաղաքականության և նորարարության կենտրոնում)')
rows=[[str(i+1),m.get('name',blank),m.get('amount',blank)] for i,m in enumerate(members)]
rows.append(['','Ընդհանուր պահանջվող գումարը','150 000 ՀՀ դրամ'])
table(['N','Ազգանուն, անուն, հայրանուն','Ծառայության վճարի չափը (ներառյալ հարկերն ու պարտադիր վճարները)'],rows,[.7,8.1,7.2])
p();p('Խմբի ղեկավար՝ հետազոտող-մենթոր');p(val('mentor_name')+'    __________________\nազգանուն, անուն, հայրանուն                         ստորագրություն')
p();p('Ֆինանսական ռեսուրսների կառավարման և հաշվառման բաժնի պետ-գլխավոր հաշվապահ՝')
p('________________________    __________________\nազգանուն, անուն, հայրանուն               ստորագրություն')
page('Հավելված 2')
p('Շիրակի Մ. Նալբանդյանի անվան պետական համալսարանի\nռեկտոր '+val('rector')+'ին',align=A.RIGHT)
p(val('mentor_name')+'ից\nԽմբի ղեկավար՝ հետազոտող-մենթոր',align=A.RIGHT)
p(val('mentor_address')+'\nՀասցե',align=A.RIGHT)
p(val('mentor_phone')+'\nՀեռախոս',align=A.RIGHT)
p(val('mentor_email')+'\nԷլ. հասցե',align=A.RIGHT)
p('Դիմում',True,A.CENTER,18)
p('Խնդրում եմ ընդունել «Շիրակի Մ. Նալբանդյանի անվան պետական համալսարան» հիմնադրամում գիտահետազոտական մեկնարկային (Start up) նախագծերի մրցույթին մասնակցության «'+title+'» վերնագրով հայտը։')
p();p('Դիմող՝ __________________    '+val('mentor_name'));p('                  ստորագրություն                ազգանուն, անուն, հայրանուն')
p(D.get('date','«27» նոյեմբերի 2026 թ.'))
for st in doc.styles:
 if st.type in [1,2]:
  rf=st.element.get_or_add_rPr().get_or_add_rFonts()
  for a in list(rf.attrib): del rf.attrib[a]
  for a in ['ascii','hAnsi','cs','eastAsia']:rf.set(qn('w:'+a),'Sylfaen')
out=Path('output/pdf/Հայտ_լրացված.docx');doc.save(out);print(out)
