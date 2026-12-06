"""Prepare only approved model files and required third-party notices."""
from pathlib import Path
import importlib.metadata as metadata
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def prepare(model_folder: Path):
    from kernelft.infrastructure.neural_edge import NeuralEdgeModelContract, NeuralEdgeModelManager, sha256_file
    model = model_folder / 'model.onnx'
    contract_path = model_folder / 'contract.json'
    contract = NeuralEdgeModelContract.read(contract_path)
    if sha256_file(model) != contract.model_sha256:  # explicit: asserts vanish under -O
        raise SystemExit('Model checksum mismatch')
    NeuralEdgeModelManager._validate_onnx_graph(model, contract)
    # Keep the complete contract, including its license_scope and provenance hash.
    payload = json.loads(contract_path.read_text(encoding='utf-8'))
    for value in payload.values():
        if isinstance(value, str) and ('C:\\' in value or '/Users/' in value):
            raise ValueError('Local path in model metadata')
    target = ROOT / 'kernelft' / 'bundled_model'
    target.mkdir(exist_ok=True)
    shutil.copyfile(model, target / 'model.onnx')
    shutil.copyfile(contract_path, target / 'contract.json')
    (target / 'MODEL_INFO.md').write_text(
        '# Bundled Neural Edge model\n\n'
        f'Model: {contract.model_id}, version {contract.version}.\n\n'
        f'SHA-256: {contract.model_sha256}\n\n'
        f'Artifact license scope: {payload.get("license_scope", "unspecified")}\n\n'
        'Experimental colored-edge processing. Not a clinical or general-domain '
        'quality guarantee. The package contains only ONNX inference weights and '
        'their contract; no datasets, images, training checkpoints or manifests.\n', encoding='utf-8')
    notices = ROOT / 'packaging' / 'THIRD_PARTY'
    notices.mkdir(exist_ok=True)
    inventory = []
    runtime = ['PySide6_Essentials','shiboken6','numpy','opencv-python-headless',
               'platformdirs','SQLAlchemy','greenlet','cachetools','onnx','onnxruntime',
               'protobuf','ml_dtypes','flatbuffers','typing_extensions','packaging']
    for name in runtime:
        dist = metadata.distribution(name)
        copied = []
        for relative in dist.files or ():
            parts = str(relative).replace('\\', '/').split('/')
            if any(part.lower().startswith(('license', 'copying', 'notice', 'copyright')) for part in parts):
                source = Path(dist.locate_file(relative))
                if source.is_file() and source.suffix.lower() not in {'.py', '.pyc', '.dll', '.pyd'}:
                    safe = '__'.join(parts).replace('..', '_')
                    destination = notices / name / safe
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, destination)
                    copied.append(safe)
        inventory.append({'package':name, 'version':dist.version, 'notices':copied})
    (notices / 'inventory.json').write_text(json.dumps(inventory, indent=2), encoding='utf-8')
    print(f'Prepared validated model and notices for {len(inventory)} runtime packages.')


if __name__ == '__main__':
    prepare(Path(sys.argv[1]))
