# Optional local Reconstruction planner

Stage the verified Qwen3-8B Q4_K_M GGUF and llama.cpp b11216 Windows CPU runtime
with `tools/stage_reconstruction_planner.py` before building the desktop package.
The application never downloads these assets. The selector reports an unavailable
model if they are absent. Qwen3-8B produces a reviewed action plan; the existing
BGE-micro-v2 and InstructIR-7D remain the text/image path for each visual pass.

Qwen model: https://huggingface.co/Qwen/Qwen3-8B-GGUF
llama.cpp runtime: https://github.com/ggml-org/llama.cpp/releases/tag/b11216
The Qwen model card declares Apache-2.0. The llama.cpp source repository
declares MIT. Their official license texts are stored as LICENSE-Qwen3-8B and
LICENSE-llama.cpp; the CPU archive's LLVM OpenMP notice is staged beside its DLL.

The GGUF is 5,027,783,488 bytes and its SHA-256 is
`d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785`.
The source runtime ZIP SHA-256 is
`8f0c6ab2a97542fafb85622fba27782d9663f6729c61fedefd45ef7dc8188a20`.
Binary assets are kept out of ordinary Git commits; a desktop build made from a
staged checkout includes them in the app folder.
