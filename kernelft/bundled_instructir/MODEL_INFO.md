# Bundled InstructIR-7D model

This folder contains one four-artifact model set for local CPU inference. The files are inseparable at inference time; the UI selects the model set, not an individual weight file.

- `instructir-dynamic.onnx`: batch-1, dynamic-height/width FP32 export of the original InstructIR-7D image checkpoint (`im_instructir-7d.pt`, SHA-256 `f28d8f0f66ff57449ebe2be52241dfdd53a3dfab1003d63e65493f96ea152fd0`). Source: [marcosv/InstructIR](https://huggingface.co/marcosv/InstructIR), revision `faa7dcfaa04721d7e0e52d4dbef2abb5f5b5d07a`.
- `bge-micro.onnx` and `bge-tokenizer.json`: FP32 encoder export and tokenizer from [TaylorAI/bge-micro-v2](https://huggingface.co/TaylorAI/bge-micro-v2), revision `3edf6d7de0faa426b09780416fe61009f26ae589`.
- `instructir-7d-lm-head.npz`: `fc1` weight and bias extracted with `torch.load(..., weights_only=True)` from the original language checkpoint (`lm_instructir-7d.pt`, SHA-256 `b239e5d5dbc811813a90e709f9647dead0e35a96a294a7d6c5263da549016fe6`). No task-classifier output is used.

The InstructIR code and published model card designate MIT; its original license and attribution are in `LICENSE-InstructIR.txt`. BGE-micro-v2's model card and license designate MIT; its original license is in `LICENSE-BGE-micro-v2.txt`. No PyTorch checkpoint, training image or dataset is included. Both ONNX exports and the projection are used solely for inference.

The app checks the four artifact hashes before constructing ONNX sessions. The current research validation establishes local numerical parity with the original implementation; it does not establish better restoration quality than InstructIR or reliable response to arbitrary text.
