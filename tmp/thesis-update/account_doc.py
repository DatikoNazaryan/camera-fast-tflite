from docx import Document
from pathlib import Path
p=Document('/Users/datiko/Datiko/Smart_Sight.docx')
updates=[
('Recognition-ի դաշտերն են', 'Recognition-ի դաշտերն են id, userId, name, confidence, imageUrl և createdAt։ userId-ն արտաքին բանալի է դեպի User.id։ onDelete: Cascade հատկությամբ օգտատիրոջ ջնջումը հեռացնում է կապված ճանաչումները։ StoredImage-ն այդ կապի մաս չի կազմում։ Հաշվի ջնջման ծառայությունը համապատասխան պատկերներն ու հաշիվը հեռացնում է մեկ բազային գործարքով։'),
('Պատկերների նոր բովանդակությունը', 'Պատկերների բովանդակությունը պահվում է PostgreSQL-ի StoredImage աղյուսակում։ /uploads/recognitions և /uploads/avatars հասցեները մատնանշում են այդ պատկերները։ Հաշիվը ջնջելիս ծառայությունը հավաքում է ավատարի և ճանաչումների պատկերների ուղիները, ապա մեկ գործարքով հեռացնում է պատկերներն ու օգտատիրոջը։ Ճանաչումները ջնջվում են կասկադային կապով։ Հին տեղային ֆայլերը մաքրվում են գործարքից հետո։'),
('Սերվերային մասը իրականացնում է հաշվի', 'Սերվերային մասը իրականացնում է հաշվի և ճանաչումների կառավարումը։ Render-ում աշխատող API-ն կապվում է Neon-ի PostgreSQL բազային։ Prisma-ի User և Recognition մոդելները կապում են հաշիվն ու պատմությունը, իսկ StoredImage-ը պահում է պատկերները։ Հաշվի ջնջումը մեկ բազային գործարքով հեռացնում է նաև պատմությունն ու պատկերները։ Կատարելագործման կետերն են պատկերների հրապարակային ուղին, օգտատերերի ցանկի հասանելիությունը և confidence-ի միջակայքը։')]
for prefix,text in updates:
 q=next(x for x in p.paragraphs if x.text.startswith(prefix))
 q.runs[0].text=text
 for r in q.runs[1:]:r.text=''
out=Path('output/doc/Smart_Sight.docx');p.save(out)
print('Updated',len(updates),'paragraphs')
