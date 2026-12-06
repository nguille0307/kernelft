
import numpy as np
import pytest

from kernelft.infrastructure.preview_cache import PreviewCache
from kernelft.infrastructure.resource_budget import inference_threads, configure_native_cpu


def test_preview_cache_hits_and_file_replacement(tmp_path):
    path = tmp_path / "image"
    path.write_bytes(b"a")
    calls = []
    def read(path):
        calls.append(path)
        return np.full((20, 30, 3), len(path.read_bytes()), np.uint8)
    cache = PreviewCache()
    first = cache.read(path, read)
    assert cache.read(path, read) is first
    assert len(calls) == 1
    path.write_bytes(b"changed")
    second = cache.read(path, read)
    assert len(calls) == 2 and np.all(second == 7)
    assert not second.flags.writeable
    assert cache.bytes_used == second.nbytes
    cache.close()
    assert cache.bytes_used == 0
    cache.read(path, read)
    assert cache.bytes_used == 0


def test_preview_lru_byte_limit_and_resize(tmp_path):
    cache = PreviewCache(max_bytes=600, max_side=10)
    calls = []
    def read(path):
        calls.append(path)
        return np.zeros((20, 20, 3), np.uint8)
    paths = [tmp_path / str(i) for i in range(3)]
    for path in paths:
        path.touch()
    assert cache.read(paths[0], read).shape == (10, 10, 3)
    cache.read(paths[1], read)
    cache.read(paths[0], read)
    cache.read(paths[2], read)
    assert cache.bytes_used == 600
    cache.read(paths[1], read)
    assert len(calls) == 4
    assert cache.bytes_used <= 600
    tiny = PreviewCache(max_bytes=1)
    tiny.read(paths[0], read)
    assert tiny.bytes_used == 0
    single = PreviewCache(max_entries=1)
    single.read(paths[0], read)
    single.read(paths[1], read)
    assert len(single._entries) == 1


def test_changed_during_decode_is_not_cached(tmp_path):
    path = tmp_path / "image"
    path.write_bytes(b"a")
    def read(path):
        path.write_bytes(b"different")
        return np.zeros((3, 3, 3), np.uint8)
    cache = PreviewCache()
    cache.read(path, read)
    assert cache.bytes_used == 0


def test_optional_native_cpu_budget(monkeypatch):
    import cv2
    monkeypatch.delenv("KERNELFT_CPU_THREADS", raising=False)
    assert inference_threads(0) == 0
    assert inference_threads(8) == 8
    monkeypatch.setattr("os.cpu_count", lambda: 8)
    monkeypatch.setenv("KERNELFT_CPU_THREADS", "4")
    assert inference_threads(0) == 4
    assert inference_threads(8) == 4
    assert inference_threads(2) == 2
    calls = []
    monkeypatch.setattr(cv2, "setNumThreads", calls.append)
    configure_native_cpu()
    assert calls == [4]
    monkeypatch.setenv("KERNELFT_CPU_THREADS", "0")
    with pytest.raises(ValueError):
        configure_native_cpu()
