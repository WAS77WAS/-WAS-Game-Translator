# Isolated model comparison

[Run 49743335901](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49743335901) used eight synthetic English lines per model in a network-disabled container after downloading weights. Separate Linux hosts, CPU inference requested, no RTX GPU. Timings include local HTTP, inference, and output checks. All models had a 160-token output cap. The challenge was run before the final routing change.

| Model | Median seconds | Slowest seconds | Memory snapshot GiB | Keyword probes passed |
|---|---:|---:|---:|---:|
| Qwen3 1.7B | 0.735 | 1.36 | 1.664 | 3/8 |
| Qwen3 4B Instruct | 1.985 | 5.60 | 2.798 | 4/8 |
| Qwen3 4B | 17.11 | 20.47 | 3.05 | 0/8 |

Memory is a post-run Docker container reading, not peak RAM. VRAM reported zero. A probe can pass on a flawed translation or fail on a valid synonym. Both smaller-latency runs mishandled a plea addressed to Ellie, a fear statement, and a key under stairs. The instruction model did better on a notebook objective and sarcasm, but mistranslated fear as being frightening. The original 4B returned no usable output. No claim of official quality.

Use 1.7B for CPU speed. Prefer 4B Instruct for the automatic route with sufficient available VRAM, pending comparison on target hardware. The beta checks free VRAM again at start and offers CPU mode. Users of the original 4B will be asked before downloading the separate Instruct weights. Original weights are not deleted.
