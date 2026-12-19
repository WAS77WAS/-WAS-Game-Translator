"""Only report observed stages. A paint is not proof of visibility."""
from collections import Counter
import shutil
from pathlib import Path
from datetime import datetime

MESSAGES={
 "waiting":"بانتظار تشغيل اللعبة",
 "unfocused":"الالتقاط متوقف مؤقتًا. عد إلى نافذة اللعبة للاستئناف تلقائيًا.",
 "resumed":"استؤنف الالتقاط. تأكد من تفعيل النص الإنجليزي.",
 "capture":"تعذّر التقاط اللعبة. جرّب نافذة بلا حدود.",
 "blank":"الصورة سوداء. انتظر انتهاء التحميل أو استخدم نافذة بلا حدود.",
 "no_text":"لم يظهر نص مقروء. فعّل النص الإنجليزي أو اضغط F7 لفحص القائمة.",
 "ocr":"تعثرت قراءة النص. تحقق من وجود حزمة الإنجليزية في Windows.",
 "menu":"جارٍ ترجمة القائمة داخل نافذة اللعبة.",
 "model":"تعذّر تشغيل النموذج. استخدم فحص البرنامج من الإعدادات.",
 "connection":"انقطع الاتصال بالمحرك المحلي. ستُعاد المحاولة تلقائيًا.",
 "memory":"الذاكرة غير كافية للمحرك. أغلق التطبيقات الثقيلة أو جهّز النموذج الأصغر.",
 "timeout":"تأخّر رد المحرك. انتظر انتهاء تحميل اللعبة ثم أعد الفحص.",
 "late":"تأخرت الترجمة. قد يفيد انتظار اكتمال تجهيز المظللات.",
 "rejected":"لم تنتج ترجمة صالحة. افحص النموذج وجودة النص الإنجليزي.",
 "overlay":"تعذّر رسم الترجمة. جرّب وضع النافذة بلا حدود وافحص البرنامج.",
 "hidden":"الترجمة مخفية. اضغط زر إظهار الترجمة.",
 "ready":"الترجمة نشطة",
 "pipeline":"توقفت المعالجة مؤقتًا. جارٍ الاستعادة.",
 "low_vram":"ذاكرة البطاقة المتاحة منخفضة. يُستخدم المعالج لتخفيف الضغط."
}


def diagnosis(events):
    counts=Counter(r["event"] for r in events)
    causes=[]
    for row in events:
        event=row["event"]
        if event in MESSAGES and event not in ("ready","menu","resumed"):
            causes.append(event)
        if event=="game_window_changed_or_unfocused":
            causes.append("unfocused")
        if event=="visibility" and row.get("visible") is False:
            causes.append("hidden")
        if event in ("no_paint","overlay_setup") or row.get("not_painted"):
            causes.append("overlay")
        if "late" in row.get("flags",[]):
            causes.append("late")
        error=row.get("exception")
        if error in ("ConnectionResetError","ConnectionRefusedError","RemoteDisconnected"):
            causes.append("connection")
        if error=="TimeoutError":
            causes.append("timeout")
        if error=="MemoryError":
            causes.append("memory")
    if counts["missing"] and not set(causes)&{"connection","timeout","model","memory"}:
        causes.append("rejected")
    if counts["submitted"] and not counts["paint"]:
        causes.append("overlay")
    if counts["no_text"] and not counts["read"]:
        causes.append("no_text")
    return dict(stages={k:counts[k] for k in ("read","translated","fast_path","missing","submitted","paint")},
                evidence=[dict(code=k,action=MESSAGES[k]) for k in dict.fromkeys(causes)])


def deliver(folder,destination):
    import json,zipfile
    from live_log import collect
    archive=collect(folder)
    header=json.loads((folder/"header.json").read_text(encoding="utf8"))
    game="Part-II" if "Part II" in header["profile"] else "Part-I"
    from version import VERSION
    stamp=datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
    destination=Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    path=destination/f"WAS-TLOU-{game}_{stamp}_v{VERSION}.zip"
    tmp=path.with_suffix(".partial")
    try:
        shutil.copyfile(archive,tmp)
        with zipfile.ZipFile(tmp) as f:
            if f.testzip():
                raise ValueError("ZIP verification failed")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    return str(path)
