# Beta 12 private engine decision

[Windows CPU comparison](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49965458904) on one hosted runner. Same Qwen3 1.7B GGUF (SHA-256 3d0b790534fe4b79525fc3692950408dca41171676ed7e21db57af5c65ef6ab6), eight original prompts in the same order, 4 CPU threads, 2048 context, temperature 0 and 80 output tokens. Timing is request wall time. Memory is the largest sampled process-tree working set after each response, with potential shared-page double counting.

|Engine|Median excluding first request|Largest sample|
|---|---:|---:|
|Ollama v0.40.23|465 ms|1659 MiB|
|llama.cpp b13404|437 ms|2093 MiB|

Outputs matched in all eight trials. Both confused who was seen, mishandled regret and irony, and mixed Chinese into two outputs. Raw prompts bypassed application safeguards. No language advantage from switching. Preserve the existing Ollama interface behind an app-owned, private server. Direct llama.cpp CUDA integration remains unproven on the target GPU. Loading behavior differs so cold times are not compared. No FPS evidence.
