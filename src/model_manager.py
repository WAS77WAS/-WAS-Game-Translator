MODELS = {True: ("qwen3:1.7b", "1.4 GB"), False: ("qwen3:4b-instruct", "2.5 GB")}


def options(cpu, length):
    result = {"temperature":0, "num_ctx":2048, "num_predict":min(384,max(96,length*2))}
    if cpu:
        result["num_gpu"] = 0
    return result
