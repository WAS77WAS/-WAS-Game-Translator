"""Conservative patterns for captions and prompts. Unknown clauses go to the model."""
import re

OBJECTS = {"key":"المفتاح","map":"الخريطة","note":"الملاحظة","letter":"الرسالة",
           "notebook":"الدفتر","bag":"الحقيبة","backpack":"حقيبة الظهر",
           "bottle":"الزجاجة","flashlight":"المصباح اليدوي","card":"البطاقة"}
SPOTS = {"stairs":"الدرج","table":"الطاولة","bed":"السرير","door":"الباب",
         "window":"النافذة","desk":"المكتب","shelf":"الرف","counter":"المنضدة"}
RELATIONS = {"under":"تحت","behind":"خلف","on":"على","beside":"بجانب",
             "next to":"بجوار","in front of":"أمام","near":"قرب"}
ACTIONS = {"jump":"القفز","read":"القراءة","open":"الفتح","close":"الإغلاق",
           "inspect":"الفحص","craft":"التصنيع","upgrade":"الترقية",
           "interact":"التفاعل","pick up":"الالتقاط","listen":"الإنصات",
           "climb":"التسلّق","sprint":"الركض","skip":"التخطّي","swim":"السباحة"}


def reviewed(text, terms, genders):
    phrase = text.casefold().strip().replace("’","'")
    m = re.fullmatch(r"the (\w+) is (.+?) the (\w+)\.?",phrase)
    if m and m[1] in OBJECTS and m[2] in RELATIONS and m[3] in SPOTS:
        item = OBJECTS[m[1]]
        place = terms.get(m[3],SPOTS[m[3]])
        return f"{item} {RELATIONS[m[2]]} {place}."
    m = re.fullmatch(r"(hold|press) (\[?[a-z0-9]{1,8}\]?) to ([a-z ]+)\.?",phrase)
    if m and m[3] in ACTIONS:
        verb = "اضغط باستمرار على" if m[1]=="hold" else "اضغط على"
        return f"{verb} \u2066{m[2].upper()}\u2069 من أجل {ACTIONS[m[3]]}"
    m = re.fullmatch(r"(\w+), (please )?(stay with me|wait|come back|don't leave me)([.!?]?)",phrase)
    if m and m[1] in genders and m[1] in terms:
        female = genders[m[1]]=="female"
        verb = {"stay with me":("ابقَ معي","ابقي معي"),"wait":("انتظر","انتظري"),
                "come back":("عُد","عودي"),"don't leave me":("لا تتركني","لا تتركيني")}[m[3]][female]
        please = "أرجوك، " if m[2] else ""
        return f"{terms[m[1]]}، {please}{verb}{m[4]}"
    m = re.fullmatch(r"i was (terrified|scared|worried|furious), (\w+)([.!]?)",phrase)
    if m and m[2] in genders and m[2] in terms:
        emotion = {"terrified":"شعرت برعب شديد","scared":"شعرت بالخوف",
                   "worried":"ساورني القلق","furious":"استبدّ بي الغضب"}[m[1]]
        return f"{emotion} يا {terms[m[2]]}{m[3]}"
    return None
