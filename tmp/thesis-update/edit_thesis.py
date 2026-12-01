import io,re,html
from pathlib import Path
from pypdf import PdfReader,PdfWriter
from pypdf.generic import ByteStringObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY,TA_CENTER
from inspect_ops import records
BASE=Path('/Users/datiko/Developer/camera-fast-tflite')
pdfmetrics.registerFont(TTFont('Sylfaen','/Library/Fonts/sylfaen.ttf'))
W,H=595.303937,841.889764
r=PdfReader('/Users/datiko/Downloads/Smart_Sight.pdf')

def para(c,text,y,size=12,leading=23.75,indent=28.35,align=TA_JUSTIFY,width=467.75,x=85.15):
 s=ParagraphStyle('p',fontName='Sylfaen',fontSize=size,leading=leading,firstLineIndent=indent,alignment=align,splitLongWords=True)
 p=Paragraph(text,s); aw,ah=p.wrap(width,1000)
 # Paragraph first baseline lies leading-fontSize below its top.
 p.drawOn(c,x,y+leading-size-ah)
 return y-ah

def overlay(page,draw):
 b=io.BytesIO();c=canvas.Canvas(b,pagesize=(W,H));draw(c);c.save();b.seek(0)
 page.merge_page(PdfReader(b).pages[0])

def newpage(draw):
 b=io.BytesIO();c=canvas.Canvas(b,pagesize=(W,H));draw(c);c.save();b.seek(0)
 return PdfReader(b).pages[0]

def footer(c,n):
 c.setFont('Sylfaen',9);c.drawString(314.45,40.24,str(n))

def rewrite_ops(page,removals=(),renumber=False,foot=None,appendix=False):
 rec,maps=records(page);ops=page.get_contents();replace={}
 for a in rec:
  text=a['text'];new=text
  if any(lo<=a['y']<=hi for lo,hi in removals):
   replace[a['i']]=([],b'Tj');continue
  if renumber and re.search(r'Նկար\s+(\d+)',text):
   new=re.sub(r'Նկար\s+(\d+)',lambda m:'Նկար '+str(int(m[1])+1) if int(m[1])>=7 else m[0],text)
  if foot is not None and a['y']<60 and text.strip().isdigit():new=str(foot)
  if appendix and 84<a['x']<87 and 560<a['y']<690 and text.strip().isdigit():new=str(int(text)+1)
  if new!=text:
   inv={v:k for k,v in maps[a['font']].items() if v}
   data=[];pos=0
   while pos<len(new):
    key=next((key for key in sorted(inv,key=len,reverse=True) if new.startswith(key,pos)),None)
    if key is None:raise ValueError((new,new[pos:]))
    data.append(inv[key]);pos+=len(key)
   replace[a['i']]=([ByteStringObject(bytes(data))],b'Tj')
 for i,v in replace.items():ops.operations[i]=v
 page.replace_contents(ops)

patches={
14:[(516,637,'Սերվերային նախագծի Prisma սխեման ներառում է User, Recognition և StoredImage մոդելները։ User-ը ներկայացնում է հաշիվը, իսկ Recognition-ը՝ պահպանված ճանաչումը։ Դրանց միջև «մեկից շատ» կապ է։ PostgreSQL բազայում StoredImage-ը պահում է պատկերի ուղին, MIME տեսակը և բայթերը, իսկ Recognition.imageUrl-ը՝ պատկերի հասցեն։'),(231,352,'Recognition-ի դաշտերն են id, userId, name, confidence, imageUrl և createdAt։ userId-ն արտաքին բանալի է դեպի User.id։ onDelete: Cascade հատկությամբ օգտատիրոջ ջնջումը հեռացնում է կապված ճանաչումները։ StoredImage-ն առանձին մոդել է և այդ կապի մաս չի կազմում։ Ուստի պատկերների մաքրումը պահանջում է ծառայության մակարդակում առանձին գործողություն։')],
15:[(378,523,'Պատկերների նոր բովանդակությունը պահվում է PostgreSQL-ի StoredImage աղյուսակում։ /uploads/recognitions և /uploads/avatars հասցեները մատնանշում են այդ պատկերները։ Հին ֆայլերի համար պահպանված է տեղային սկավառակից ընթերցման տարբերակը։ User և Recognition կապի կասկադային ջնջումը չի տարածվում StoredImage-ի վրա։ Առանձին ճանաչման ջնջումը նախատեսում է նաև պատկերի մաքրում, իսկ հաշվի ամբողջական մաքրումը պահանջում է լրացուցիչ ստուգում։')],
17:[(443,564,'Ընթացիկ սերվերի /uploads/:category/:filename ուղին պատկերը կարդում է StoredImage աղյուսակից, իսկ հին ֆայլերի համար ունի ստատիկ մատուցման տարբերակ։ Նույնականացման շերտն այդ ուղուն չի կիրառվում։ /api/auth/users երթուղին նույնպես սահմանված է առանց նույնականացման։ Ուստի պատկերների և օգտատերերի տվյալների հասանելիությունը դեռ պահանջում է սահմանափակումների կատարելագործում։')],
31:[(110,232,'Պահպանման ծառայությունը նախ ստուգում է օգտատիրոջ գոյությունը, ապա StoredImage-ում պահում է պատկերը և ստեղծում Recognition գրառումը։ Երկրորդ գործողության ձախողման դեպքում կատարվում է պատկերի փոխհատուցող հեռացում։ Գործողությունները հաջորդական են և միասնական ատոմային գործարք չեն կազմում։ Ուստի մասնակի ձախողումների մշակումը մնում է անհրաժեշտ։')],
32:[(480,602,'Առանձին գրառման ջնջման ժամանակ նախ ստուգվում է id և userId զույգը։ Այնուհետև հեռացվում է Recognition գրառումը և կատարվում է պատկերի ջնջում StoredImage-ից։ Վերջին քայլի սխալը գրանցվում է, սակայն ճանաչումն արդեն ջնջված է լինում։ Հետևաբար հնարավոր են չկապակցված պատկերներ, որոնց հայտնաբերումն ու պարբերական մաքրումը զարգացման ուղղություններ են։')],
37:[(252,326,'Տվյալների պաշտպանությունը պետք է ընդգրկի API-ն և պատկերները։ Render-ի HTTPS-ը պաշտպանում է ցանցային հաղորդակցությունը։ Հետագա կետերն են /uploads-ի փակ մատուցումը, /api/auth/users-ի դերային սահմանափակումը և միջավայրերի տարանջատված կազմաձևումը։')],
38:[(114,259,'Սերվերային մասը իրականացնում է հաշվի և ճանաչումների կառավարումը։ Render-ում աշխատող API-ն կապվում է Neon-ի PostgreSQL բազային։ Prisma-ի User և Recognition մոդելները կապում են հաշիվն ու պատմությունը, իսկ StoredImage-ը պահում է պատկերները։ Հիմնական հարցումները սահմանափակվում են օգտատիրոջ նույնացուցիչով։ Կատարելագործման կետերն են պատկերների հրապարակային ուղին, օգտատերերի ցանկի հասանելիությունը, confidence-ի միջակայքը և պատկերների ամբողջական մաքրումը։')]
}
for n,page in enumerate(r.pages,1):
 rewrite_ops(page,[(lo,hi) for lo,hi,t in patches.get(n,[])],True,n+1 if n>=32 else None,n==41)
 if n in patches:
  def draw(c,n=n):
   for lo,hi,t in patches[n]:
    rec,_=records(r.pages[n-1])
    # original top baselines are listed explicitly after original text removal
    top={14:{637:635.7,352:350.7},15:{523:521.9},17:{564:562.6},31:{232:230.1},32:{602:600.0},37:{326:324.9},38:{259:257.7}}[n][hi]
    bottom=para(c,html.escape(t),top)
    assert bottom+23.75>=lo-3,(n,bottom,lo)
  overlay(page,draw)

def logo(c):
 c.drawImage(str(BASE/'assets/branding/smart-sight-wordmark.png'),234,165,width=170,height=170,mask='auto')
 para(c,'Նկար 7. «Smart Sight» հավելվածի SS տարբերանշանը',145,10,14,0,TA_CENTER)
overlay(r.pages[20],logo)

section=[
'Հավելվածի սերվերային մասը կազմաձևված է Render-ում որպես Node.js վեբ ծառայություն, իսկ PostgreSQL տվյալների բազան՝ Neon հարթակում։ Այս բաժանումը թույլ է տալիս բջջային հաճախորդից հասանելի դարձնել API-ն և տվյալները պահել հաշվարկային ծառայությունից անկախ միջավայրում։ Render-ը ծառայությանը տրամադրում է հանրային հասցե և HTTPS կապ [9]։',
'Տեղակայման կարգավորումները նկարագրված են render.yaml ֆայլում։ Կառուցման փուլում npm ci --include=dev հրամանը տեղադրում է կախվածությունները, իսկ npm run build-ը ստեղծում է Prisma հաճախորդը և TypeScript կոդը փոխարկում JavaScript-ի։ Գործարկման npm run start:render հրամանը նախ կիրառում է Prisma միգրացիաները, ապա մեկնարկում Node.js սերվերը։ Ծառայությունը լսում է 0.0.0.0 հասցեով և միջավայրից ստացված PORT պորտով։',
'Neon-ի կապը փոխանցվում է DATABASE_URL միջավայրային փոփոխականով՝ TLS պաշտպանությամբ (sslmode=require) [11]։ JWT_SECRET-ը սահմանվում է սերվերի միջավայրում։ Գաղտնի արժեքները չեն տեղադրվում բջջային ծրագրում։ Հաճախորդի EXPO_PUBLIC_API_URL փոփոխականը պարունակում է միայն API-ի հանրային HTTPS հասցեն։ /health ուղին կատարում է SELECT 1 հարցում և ստուգում նաև բազայի հասանելիությունը։',
'Render-ի անվճար ծառայության տեղային սկավառակը մշտական պահոց չէ․ վերագործարկման կամ նոր տեղակայման ժամանակ այնտեղ գրված ֆայլերը կարող են կորչել [10]։ Այդ պատճառով ճանաչումների լուսանկարներն ու ավատարները պահվում են Neon-ի StoredImage աղյուսակում՝ ուղու, MIME տեսակի և բայթերի տեսքով։ /uploads/:category/:filename հարցմանը սերվերը վերադարձնում է բազայից ստացված պատկերը։',
'Անվճար ծառայությունը անգործությունից հետո կարող է քնեցնել գործընթացը, ուստի առաջին հարցումը կարող է ուշանալ [10]։ Ներկայացումից առաջ նպատակահարմար է ստուգել /health պատասխանը, մուտքը և պատմության ստացումը։ Առկա HTTPS կապը չի փոխարինում երթուղիների նույնականացմանը։ Գրառման սեփականատիրության ստուգումը հաջորդ նկարում ներկայացված է id և userId համատեղ պայմանով։'
]
def deployment(c):
 para(c,'3.5.1 Սերվերի տեղակայումը Render և Neon հարթակներում',775,14,20,0)
 y=734
 for t in section:y=para(c,html.escape(t),y,leading=21.5)-5
 assert y>65,y
 footer(c,32)
new=newpage(deployment)

# Rebuild contents with matching typography and updated pagination.
entries=[('ՆԵՐԱԾՈՒԹՅՈՒՆ',4),('ԳԼՈՒԽ 1 ՏԵՍԱՊԱՏԿԵՐԻՑ ԴԵՊԻ ԲԱԶՄԱԼԵԶՈՒ ԱՐԴՅՈՒՆՔ',6),('1.1 Ճանաչման խնդրի սահմանումը և կիրառման սահմանները',6),('1.2 Բջջային հաշվարկի կազմակերպումը և թեթև մոդելները',6),('1.3 React Native միջավայրի ընտրությունը',7),('1.4 Բազմալեզու անվանումների և ձայնի ներկայացումը',8),('ԳԼՈՒԽ 2 ՀԱՄԱԿԱՐԳԻ ՃԱՐՏԱՐԱՊԵՏՈՒԹՅՈՒՆԸ<br/>ԵՎ ՏՎՅԱԼՆԵՐԻ ԿՅԱՆՔԸ',10),('2.1 Պահանջների ձևակերպումը և դերերի բաժանումը',10),('2.2 Տվյալների հոսքը և ճանաչման վիճակները',11),('2.3 Մոդելի և լեզվական ռեսուրսների պայմանագիրը',13),('2.4 Տվյալների բազայի նախագծումը',14),('2.5 API պայմանագիրը և հասանելիության սահմանները',15),('ԳԼՈՒԽ 3 ՀԱՎԵԼՎԱԾԻ ԻՐԱԿԱՆԱՑՈՒՄԸ<br/>ԵՎ ԱՐԴՅՈՒՆՔՆԵՐԻ ԳՆԱՀԱՏՈՒՄԸ',18),('3.1 Էկրանների կառուցվածքը և աշխատանքի մեկնարկը',18),('3.2 Տեսահոսքի մշակումը և մոդելի որոշման կանոնը',23),('3.3 Թեկնածուի սպասումը և լուսանկարի պահպանումը',27),('3.4 Լեզվի ընտրությունը և ձայնային արձագանքը',28),('3.5 Հաշվի և սերվերային պահպանման իրականացումը',30),('3.5.1 Սերվերի տեղակայումը Render և Neon հարթակներում',32),('3.6 Պատմության էջավորումը և տեղային վիճակը',33),('3.7 Կառուցվածքային ստուգումը և հաստատված արդյունքները',34),('3.8 Որակի և գործառույթների փորձարկման ծրագիրը',35),('3.9 Սահմանափակումները և բարելավման ուղղությունները',38),('ԵԶՐԱԿԱՑՈՒԹՅՈՒՆ',39),('ՕԳՏԱԳՈՐԾՎԱԾ ԳՐԱԿԱՆՈՒԹՅԱՆ ՑԱՆԿ',40),('ՀԱՎԵԼՎԱԾՆԵՐ',41)]
def toc(c):
 para(c,'ԲՈՎԱՆԴԱԿՈՒԹՅՈՒՆ',776,16,22,0,TA_CENTER)
 y=738
 for text,n in entries:
  yy=para(c,text,y,11,20,0,0,width=435)
  c.setFont('Sylfaen',11);c.drawRightString(552.9,yy+20,str(n))
  y=yy-3
 assert y>60,y
 footer(c,3)
contents=newpage(toc)

refs=[
'Liu W., Anguelov D., Erhan D. et al. SSD: Single Shot MultiBox Detector. ECCV, 2016. https://arxiv.org/abs/1512.02325',
'Howard A. G., Zhu M., Chen B. et al. MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications. 2017. https://arxiv.org/abs/1704.04861',
'Google AI Edge. LiteRT 8-bit quantization specification. https://developers.google.com/edge/litert/conversion/tensorflow/quantization/quantization_spec',
'React Native. About the New Architecture. https://reactnative.dev/architecture/landing-page',
'Margelo. react-native-fast-tflite. https://github.com/margelo/react-native-fast-tflite',
'Jones M., Bradley J., Sakimura N. JSON Web Token (JWT). RFC 7519, 2015. https://www.rfc-editor.org/rfc/rfc7519',
'Expo. SecureStore. https://docs.expo.dev/versions/latest/sdk/securestore/',
'Express. Using middleware. https://expressjs.com/en/guide/using-middleware/',
'Render. Web Services. https://render.com/docs/web-services',
'Render. Deploy for Free. https://render.com/docs/free',
'Neon. Connect from any application. https://neon.com/docs/connect/connect-from-any-app'
]
def bibliography(c):
 para(c,'ՕԳՏԱԳՈՐԾՎԱԾ ԳՐԱԿԱՆՈՒԹՅԱՆ ՑԱՆԿ',775,16,22,0,TA_CENTER)
 y=735
 for i,t in enumerate(refs,1):
  t+= ' (դիտվել է՝ '+('21.11.2026' if i<=8 else '01.12.2026')+')։'
  y=para(c,str(i)+'. '+html.escape(t),y,11,17,0,0)-9
 assert y>60,y
 footer(c,40)
bib=newpage(bibliography)
w=PdfWriter()
for n,p in enumerate(r.pages,1):
 if n==32:w.add_page(new)
 w.add_page(contents if n==3 else bib if n==39 else p)
w.add_metadata({'/Title':'Smart Sight — ավարտական աշխատանք','/Subject':'SS տարբերանշան, Render և Neon տեղակայում'})
out=BASE/'output/pdf/Smart_Sight_updated.pdf'
with out.open('wb') as f:w.write(f)
print(out)
print('pages',len(w.pages))
