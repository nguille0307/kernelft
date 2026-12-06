from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_cache_dir, user_data_dir


@dataclass(frozen=True, slots=True)
class AppPaths:
    data_root: Path
    gallery_dir: Path
    database_dir: Path
    config_dir: Path
    cache_dir: Path
    models_dir: Path

    @classmethod
    def create(cls) -> "AppPaths":
        data_root = Path(user_data_dir("KernelFT", appauthor=False))
        cache_dir = Path(user_cache_dir("KernelFT", appauthor=False))
        paths = cls(
            data_root=data_root,
            gallery_dir=data_root / "gallery",
            database_dir=data_root / "database",
            config_dir=data_root / "config",
            cache_dir=cache_dir,
            models_dir=data_root / "models" / "neural-edge",
        )
        for directory in (
            paths.data_root, paths.gallery_dir, paths.database_dir,
            paths.config_dir, paths.cache_dir, paths.models_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)
        return paths
