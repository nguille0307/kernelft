"""Install only the bundled, hash-validated model; never depend on a lab folder."""
from dataclasses import replace
from pathlib import Path

from .neural_edge import NeuralEdgeModelContract

# Absent after an installation without the Neural Edge component.
BUNDLED_DIR = Path(__file__).parents[1] / 'bundled_model'

# Bundled models shipped by earlier releases.
PREVIOUS_BUNDLED = frozenset({
    'cd1bad739aab75393745b928e4d2cb648961d58b7f184dc5d43d7c8b25ad0722',  # 1.4-1.5: ResU-Net v1
    'd2e5ec50d2d79ecfecf8efd4c83bb84791e76a0b24139d58641dfc8397efda26',  # 1.6: ResU-Net Union 512
})


def seed_model(manager, repository, *, first_launch: bool) -> None:
    bundled = BUNDLED_DIR
    contract_path = bundled / 'contract.json'
    if not contract_path.is_file():
        return  # Source-only developer checkout without an optional artifact.
    contract = NeuralEdgeModelContract.read(contract_path)
    installed = manager.root / contract.model_sha256
    if not (installed / 'model.onnx').is_file() or not (installed / 'contract.json').is_file():
        manager.install(bundled / 'model.onnx', contract_path)
    manager.set_managed_default(contract.model_sha256)
    settings = repository.load()
    previous = settings.ai.model_sha256
    if not first_launch and settings.ai.model_source == 'managed' and previous in PREVIOUS_BUNDLED:
        # Upgrade users who were on an older *bundled* model. A model the user installed
        # stays selected. The old artifact is kept, so history entries pinned to it replay.
        repository.save(replace(settings, ai=replace(
            settings.ai, model_sha256=contract.model_sha256, preferred_model_id=contract.model_id)))
        return
    if first_launch:
        settings = repository.load()
        repository.save(replace(settings, ai=replace(
            settings.ai, inference_enabled=True, model_source='managed',
            model_sha256=contract.model_sha256, preferred_model_id=contract.model_id,
        )))
