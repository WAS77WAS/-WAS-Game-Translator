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
    # Direct address identifies the listener, never the speaker's gender.
    m = re.fullmatch(r"(\w+), i (was|wasn't|was not|am|am not) (really |so )?worried about (you|him|her|them)([.!]?)",phrase)
    if m and m[1] in terms and (not genders or m[1] in genders):
        verb = {"was":"ساورني","wasn't":"لم يساورني","was not":"لم يساورني",
                "am":"يساورني","am not":"لا يساورني"}[m[2]]
        noun = "قلق شديد" if m[3] else "القلق"
        suffix = {"you":"ك","him":"ه","her":"ها","them":"هم"}[m[4]]
        return f"{terms[m[1]]}، {verb} {noun} علي{suffix}{m[5]}"
    m = re.fullmatch(r"the (\w+) is (.+?) the (\w+)\.?",phrase)
    if m and m[1] in OBJECTS and m[2] in RELATIONS and m[3] in SPOTS:
        item = OBJECTS[m[1]]
        place = terms.get(m[3],SPOTS[m[3]])
        return f"{item} {RELATIONS[m[2]]} {place}."
    m = re.fullmatch(r"(hold|press) (\[?[a-z0-9]{1,8}\]?) to ([a-z ]+)\.?",phrase)
    if m and m[3] in ACTIONS:
        verb = "اضغط باستمرار على" if m[1]=="hold" else "اضغط على"
        return f"{verb} \u2066{m[2].upper()}\u2069 من أجل {ACTIONS[m[3]]}"
    m = re.fullmatch(r"(\w+), (please )?(don't let go|stay with me|wait|come back|don't leave me)([.!?]?)",phrase)
    if m and m[1] in genders and m[1] in terms:
        female = genders[m[1]]=="female"
        verb = {"don't let go":("تمسّك جيدًا","تمسّكي جيدًا"),"stay with me":("ابقَ معي","ابقي معي"),"wait":("انتظر","انتظري"),
                "come back":("عُد","عودي"),"don't leave me":("لا تتركني","لا تتركيني")}[m[3]][female]
        please = "أرجوك، " if m[2] else ""
        return f"{terms[m[1]]}، {please}{verb}{m[4]}"
    m = re.fullmatch(r"i was (terrified|scared|worried|furious), (\w+)([.!]?)",phrase)
    if m and m[2] in genders and m[2] in terms:
        emotion = {"terrified":"شعرت برعب شديد","scared":"شعرت بالخوف",
                   "worried":"ساورني القلق","furious":"استبدّ بي الغضب"}[m[1]]
        return f"{emotion} يا {terms[m[2]]}{m[3]}"
    return None



def contextual(phrase, previous, gender):
    """Resolve only explicit antecedents and complete clauses."""
    suffixes = {"you":"ك","him":"ه","her":"ها","them":"هم"}
    intent = re.fullmatch(r"i ((?:didn't|did not) mean|never meant) to (scare|hurt|worry|upset|wake) (you|him|her|them)([.!]?)",phrase)
    if intent:
        verb = {"scare":"أخيف","hurt":"أؤذي","worry":"أقلق","upset":"أزعج","wake":"أوقظ"}[intent[2]]
        emphasis = " قط" if intent[1]=="never meant" else ""
        return f"لم أقصد{emphasis} أن {verb}{suffixes[intent[3]]}{intent[4]}"
    regret = re.fullmatch(r"(i|we) should(?:'ve| have) listened to (you|him|her|them)([.!]?)",phrase)
    if regret:
        subject = "عليّ أن أصغي" if regret[1]=="i" else "علينا أن نصغي"
        return f"كان {subject} إلي{suffixes[regret[2]]}{regret[3]}"
    garment = re.fullmatch(r"try (?:on )?(?:this|the) (coat|shirt|dress|jacket|hat)[.!]?",previous.casefold())
    if garment and phrase in {"it won't fit.","it won't fit","it won't fit!"}:
        verb = "تناسب" if garment[1] in {"jacket","hat"} else "يناسب"
        return "لن "+verb+"ني"+("!" if phrase.endswith("!") else ".")
    question = re.fullmatch(r"where(?:'s| is) the (\w+)\?", previous.casefold().replace("’","'"))
    if question and question[1] in OBJECTS:
        suffix = "ه" if question[1] in {"key","notebook","flashlight"} else "ها"
        move = re.fullmatch(r"i (left|put|found|hid) it (.+?) the (\w+)([.!]?)",phrase)
        if move and move[3] in SPOTS and move[2] in RELATIONS.keys() | {"by"}:
            verb = {"left":"تركت","put":"وضعت","found":"وجدت","hid":"أخفيت"}[move[1]]
            return f"{verb}{suffix} {RELATIONS.get(move[2],'بجانب')} {SPOTS[move[3]]}{move[4]}"
    feeling = re.fullmatch(r"i (was|wasn't|was not) (mad at|angry with|worried about|afraid of) (you|him|her|them)([.!]?)",phrase)
    if feeling and gender:
        emotion,prep = {"mad at":("غاضب","من"),"angry with":("غاضب","من"),
                        "worried about":("قلق","علي"),"afraid of":("خائف","من")}[feeling[2]]
        suffix = {"you":"ك","him":"ه","her":"ها","them":"هم"}[feeling[3]]
        verb = "كنت" if feeling[1]=="was" else "لم أكن"
        return f"{verb} {emotion}{'ة' if gender=='female' else 'ًا'} {prep}{suffix}{feeling[4]}"
    m = re.fullmatch(r"i (thought|was afraid) (i'd|i had|we'd|we had) lost (you|him|her|them)([.!]?)",phrase)
    if m:
        plural = m[2].startswith("we")
        tail = {"you":"ك","him":"ه","her":"ها","them":"هم"}[m[3]]
        if m[1]=="thought":
            return ("ظننت أننا فقدنا" if plural else "ظننت أنني فقدت")+tail+m[4]
        return ("خشيت أن نكون قد فقدنا" if plural else "خشيت أن أكون قد فقدت")+tail+m[4]
    m = re.fullmatch(r"i(?:'m| am) not leaving without (you|him|her|them)([.!]?)",phrase)
    if m:
        return "لن أغادر من دون"+{"you":"ك","him":"ه","her":"ها","them":"هم"}[m[1]]+m[2]
    if re.fullmatch(r"you (?:nearly|almost) gave me a heart attack[.!]?",phrase):
        return "كدت أموت من الخوف!"


def expressive(phrase, previous):
    """Whole clauses only. Leave unexpected modifiers for inference."""
    line = phrase.rstrip(".!")
    end = "!" if phrase.endswith("!") else "."
    people = {"you":"ك","him":"ه","her":"ها","them":"هم"}
    m = re.fullmatch(r"i wish (i|we)('d| had| hadn't| had not) (.+)",line)
    if m:
        forms = {"said goodbye":("ودّعت","ودّعنا"),"stayed":("بقيت","بقينا"),
                 "waited":("انتظرت","انتظرنا"),"left":("رحلت","رحلنا"),
                 "told the truth":("قلت الحقيقة","قلنا الحقيقة"),
                 "kept quiet":("لزمت الصمت","لزمنا الصمت")}
        plural = m[1]=="we"
        if m[3] in forms:
            verb = forms[m[3]][plural]
            if "n't" in m[2] or "not" in m[2]:
                negative = {"said goodbye":"ودّع","stayed":"بق","waited":"نتظر",
                            "left":"رحل","told the truth":"قل الحقيقة","kept quiet":"لزم الصمت"}
                verb = "لم "+("ن" if plural else "أ")+negative[m[3]]
            return ("ليتنا " if plural else "ليتني ")+verb+end
    m = re.fullmatch(r"(i|we) (couldn't|could not|didn't|did not) (hear|see|find|recognize|save) (you|him|her|them)",line)
    if m:
        plural = m[1]=="we"
        verb = {"hear":"سمع","see":"ر","find":"جد","recognize":"تعرّف علي","save":"نقذ"}[m[3]]
        prefix = "ن" if plural else "أ"
        modal = m[2].startswith("could")
        if m[3]=="see":
            verb = "را" if modal else "رَ"
        return "لم "+(("نستطع أن " if plural else "أستطع أن ") if modal else "")+prefix+verb+people[m[4]]+end
    m = re.fullmatch(r"i('m| am| was) (scared|afraid|terrified) (of|for) (you|him|her|them)",line)
    if m:
        fear = ("كنت أخاف" if m[1]==" was" else "أخاف")
        if m[2]=="terrified":
            fear += " بشدة"
        return fear+(" من" if m[3]=="of" else " علي")+people[m[4]]+end
    if line=="neither did i":
        reply = {"i didn't hear anything.":"وأنا أيضًا لم أسمع شيئًا.",
                 "i didn't see anything.":"وأنا أيضًا لم أرَ شيئًا.",
                 "i didn't know.":"وأنا أيضًا لم أكن أعلم."}
        return reply.get(previous.casefold())
    if line=="not anymore" and re.fullmatch(r"are you (?:still )?(?:afraid|scared)(?: of .+)?\?",previous,re.I):
        return "لم أعد أخاف."
    m = re.fullmatch(r"(?:right|yeah|sure), because (that|this|it) worked (so well|great|like a charm) (?:last time|before)",line)
    if m:
        return "أجل، وكأنّ الأمر نجح في المرة الماضية!"
    m = re.fullmatch(r"just my luck[.!] (.+)",line)
    if m:
        misfortune = {"it's raining again":"ها هو المطر يعود","we're late":"تأخرنا",
                       "it's locked":"إنه مقفل","it's broken":"إنه معطّل"}
        if m[1] in misfortune:
            return "يا لسوء حظي! "+misfortune[m[1]]+end
    idioms = {"my heart sank":"انقبض قلبي","i froze up":"تجمّدت في مكاني",
              "i was scared stiff":"شلّني الخوف","i was scared to death":"كدت أموت رعبًا",
              "i'm on edge":"أعصابي مشدودة","i'm falling apart":"أشعر بأنني أنهار",
              "i blew it":"أفسدت كل شيء","i lost my temper":"فقدت أعصابي",
              "you scared the hell out of me":"أفزعتني بشدة",
              "i can't believe you came back for me":"لا أصدّق أنك عدت من أجلي",
              "if i stop talking, i'll start crying":"إن توقفت عن الكلام فسأبكي",
              "don't tell me to calm down":"لا تقل لي أن أهدأ",
              "i hate being alone":"أكره أن أبقى وحدي","we can't go back yet":"لا يمكننا العودة بعد"}
    if line in idioms:
        return idioms[line]+end
