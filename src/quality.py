"""Translation Quality Monitor. Signals are review leads, never an accuracy score."""
from collections import Counter
from statistics import mean, median
import math
import re
import unicodedata

CATEGORIES = set("meaning polarity tense pronoun gender number name context emotion sarcasm idiom literal omission untranslated addition language grammar spelling quantity terminology consistency ocr timing stale missing duplicate".split())
NAMES = {"ellie":"إيلي","joel":"جويل","abby":"آبي","dina":"دينا","boston":"بوسطن","seattle":"سياتل"}
TERMS = {"rifle":("بندقي","بندقة"),"pistol":("مسدس",),"ammo":("ذخير","طلقات"),"knife":("سكين",)}
CRITICAL = {"polarity","quantity","stale","missing"}
MINOR = {"spelling","grammar","timing","duplicate","literal"}


def numbers(text):
    return sorted(re.findall(r"\d+", "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)))


def signals(source, result):
    if not result:
        return ["missing"]
    if not source or "[redacted]" in (source,result):
        return []
    s = source.lower().replace("’","'")
    a = re.sub("[ً-ْـ]","",result)
    flags = []
    def check(key, condition):
        if condition:
            flags.append(key)
    check("quantity", numbers(s)!=numbers(a))
    check("polarity",re.search(r"\b(?:never|cannot|nothing|not|nobody|no one)\b|n't\b",s)
          and not re.search(r"\b(?:و?لا|و?لم|لن|ما|بلا|دون|غير|ليس\w*|مستحيل|أبد[ًا]?)\b",a))
    check("tense",re.search(r"\bwill\b|'ll\b",s) and not re.search(r"\b(?:سوف|لن|س[أنتي]\w+)",a))
    check("pronoun",re.match(r"i (?:was|am|have)\b",s) and re.match(r"(هو|هي|هم) ",a))
    check("gender",re.match(r"she\b",s) and a.startswith("هو ") or re.match(r"he\b",s) and a.startswith("هي "))
    check("number",s.startswith(("we ","they ")) and a.startswith(("أنا ","هو ","هي ")))
    check("name",any(re.search(r"\b"+k+r"\b",s) and v.replace("إ","ا").replace("آ","ا") not in a.replace("إ","ا").replace("آ","ا") for k,v in NAMES.items()))
    check("emotion",re.search(r"\b(?:terrified|afraid|scared)\b",s) and re.search("سعيد|فرح|مسرور",a))
    check("sarcasm","just what we needed" in s and "بالضبط" in a)
    check("idiom","break a leg" in s and "كسر" in a)
    check("literal","hold your horses" in s and re.search("خيول|حصان",a))
    check("omission",len(s.split())>=6 and len(a.split())<=1)
    check("addition",len(a.split())>3*len(s.split())+6)
    check("untranslated",any(w not in source.split() or not w.isupper() for w in re.findall("[A-Za-z]+",a)))
    check("language",any(c.isalpha() and not c.isascii() and "ARABIC" not in unicodedata.name(c,"") for c in a))
    check("grammar",re.search(r"\bأن (أنا|أنت|هو|هي|نحن|هم)\b",a))
    check("spelling",re.search(r"(.)\1{3}",a))
    check("terminology",("magazine" in s and "المجلة" in a and re.search(r"\b(rounds|reload|ammo|rifle|pistol)\b",s)) or any(re.search(r"\b"+k+r"\b",s) and not any(x in a for x in words) for k,words in TERMS.items()))
    check("ocr","�" in s or re.search(r"[a-z][01][a-z]",s))
    check("meaning",any(x in flags for x in ("polarity","quantity","emotion","idiom")))
    return flags


def analyze(events, header, marks, reviews=None):
    history, active, seen = {}, set(), {}
    resource = None
    for row in events:
        channel, event, ts = row["channel"], row["event"], row["ts"]
        if channel=="performance" and event!="queue":
            resource = ts
        if channel=="translation" and row.get("id"):
            history[row["id"]] = dict(row,game=header["profile"],version=header["version"],
                english_reference=None,performance_ts=resource,paint=None,hidden=None,submitted=None)
        if channel!="overlay":
            continue
        ids=set(row.get("ids",[])) & history.keys()
        if event=="submitted":
            for key in ids:
                history[key]["submitted"]=ts
        if event in ("paint","cleared","session_end") or event=="visibility" and not row.get("visible"):
            for key in active-ids:
                history[key]["hidden"]=ts
            active=ids
            for key in ids:
                item=history[key]
                if item["paint"] is None:
                    item["paint"]=ts
        if event=="stale_result_discarded":
            for key in ids:
                history[key]["discarded"]=True
    issues=[]
    latency=[]
    for key,item in history.items():
        flags=set(item.get("signals",[]))
        if item["event"]=="missing":
            flags.discard("missing")
        if item.get("discarded"):
            item["reason"]="stale_discarded"
        if item["paint"] is not None and item.get("detected") is not None:
            elapsed=round(1000*(item["paint"]-item["detected"]),2)
            if elapsed>=0:
                latency.append(elapsed)
                item["end_to_paint_ms"]=elapsed
                if elapsed>1500:
                    flags.add("timing")
        elif item.get("submitted") and not item["paint"]:
            flags.add("missing")
        if "late" in item.get("flags",[]):
            flags.add("timing")
        source=item.get("source","").casefold()
        target=item.get("arabic","")
        if source and source!="[redacted]" and target and target!="[redacted]":
            identity=(source,str(item.get("context")))
            if identity in seen:
                old=seen[identity]
                if old["arabic"]!=target:
                    flags.add("consistency" if source in TERMS else "context")
                elif item["paint"] and old["paint"] and item["paint"]-old["paint"]<1:
                    flags.add("duplicate")
            seen[identity]=item
        if item.get("raw") and not target:
            flags.update(set(signals(item.get("source",""),item["raw"]))-{"missing"})
        for cat in sorted(flags):
            issues.append(dict(id=key,category=cat,status="suspected",
                severity="Critical" if cat in CRITICAL else "Minor" if cat in MINOR else "Major",origin="rule"))
        for cat in (reviews or {}).get(key,[]):
            if cat in CATEGORIES and cat not in flags:
                issues.append(dict(id=key,category=cat,status="suspected",severity="Major",origin="local_model"))
    items=list(history.values())
    stats=dict(attempts=len(items),translated=sum(r["event"]!="missing" for r in items),
               failed=sum(r["event"]=="missing" for r in items),paint_events=sum(r["paint"] is not None for r in items),
               detected_frames=sum(e["channel"]=="ocr" and e["event"]=="read" for e in events),
               marked=len(marks),suspected=len(issues),by_type=Counter(i["category"] for i in issues),
               end_to_paint_ms=dict(samples=len(latency),mean=round(mean(latency),2),median=median(latency),
               p95=sorted(latency)[math.ceil(.95*len(latency))-1]) if latency else None)
    return items,issues,stats
