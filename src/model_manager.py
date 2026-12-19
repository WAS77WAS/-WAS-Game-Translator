MODELS = {True: ("qwen3:1.7b", "1.4 GB"), False: ("qwen3:4b-instruct", "2.5 GB")}


def options(cpu, length):
    result = {"temperature":0, "num_ctx":2048, "num_predict":min(384,max(96,length*2))}
    if cpu:
        result["num_gpu"] = 0
    return result

DIRECT = "translategemma:4b"
CATALOG = {name:size for name,size in MODELS.values()} | {DIRECT:"3.3 GB"}


def direct_messages(line):
    return [{"role":"user","content":
        "You are a professional English (en) to Arabic (ar) translator. "
        "Accurately convey meaning, idioms and tone in natural Arabic. "
        "Provide only the translation. Translate from English to Arabic:\n\n\n"+line}]
