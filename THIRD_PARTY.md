# Distribution notices

Windows beta for x64. See Notices/versions.txt for the exact build and upstream source directories. The accompanying notices include the wheel licenses.

- Python is distributed under the PSF license and accompanying notices.
- Pillow uses the MIT-CMU license and its bundled third-party notices.
- PySide6 Essentials, Shiboken and Qt Core, Gui and Widgets are used as separate, unmodified dynamic libraries under LGPL v3. Users may replace these with compatible modified builds and reverse engineer to debug those changes. Keep the _internal layout and replace matching DLLs and bindings together. Source archives are linked in versions.txt. LGPL terms https://www.gnu.org/licenses/lgpl-3.0.html
- PyInstaller includes a GPL bootloader exception for distribution of bundled programs. Inno Setup builds the installer under its distribution license. https://jrsoftware.org/files/is/license.txt
- DXcam is an optional MIT source dependency, omitted from the packaged build. The Windows beta uses native GDI and Pillow.
- Ollama (MIT) and Qwen3 1.7B and 4B (Apache 2.0) are separate, optional downloads, not redistributed here. https://github.com/ollama/ollama/blob/main/LICENSE and https://huggingface.co/Qwen/Qwen3-1.7B and https://huggingface.co/Qwen/Qwen3-4B

No game files or game dialogue corpus are included.

TranslateGemma 4B is an optional, separately downloaded experiment. No Google weights are included in the installer or portable archive. Review the [model card](https://huggingface.co/google/translategemma-4b-it) and [Gemma terms](https://gemma.ai/resources/terms/) before selecting it. Gemma 3 was evaluated on a temporary runner only.

## Beta 12

The private Windows runtime is a subset of upstream Ollama v0.40.23 (MIT). The engine folder includes its license and the upstream llama.cpp, vendor and Go notices. CPU and CUDA 13 inference libraries are included. The NVIDIA toolkit components are subject to the [CUDA license and redistribution terms](https://docs.nvidia.com/cuda/eula/index.html), provided with the engine. No NVIDIA driver is installed. A compatible driver is required for GPU operation.

The optional full offline build includes Qwen3 1.7B quantized weights in Ollama format, with the original embedded Apache 2.0 license layer and Qwen-LICENSE.txt. Model attribution and use: [Qwen Team](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF). No Google model weights are redistributed.
