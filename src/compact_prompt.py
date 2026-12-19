"""Short candidate prompt for local testing. No plot knowledge."""
def compact(data):
    hints = []
    for key in ("speaker_gender","addressee_gender","glossary"):
        if data.get(key):
            hints.append(f"{key}: {data[key]}")
    for src,dst in list(zip(data["previous"],data["prior_arabic"]))[-2:]:
        hints.append(f"Earlier: {src} → {dst}")
    return [{"role":"system","content":
             "Render only the final line as a brief natural Arabic subtitle. "
             "Keep who did what, past tense, negation, emotion, irony and digits. "
             "Use idiomatic Arabic. No commentary, commands or added facts.\n"+"\n".join(hints)},
            {"role":"user","content":data["current"]}]
