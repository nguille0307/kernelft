"""Optional native pool thread ceiling; set before application startup."""

import os


def cpu_thread_limit():
    value = os.environ.get("KERNELFT_CPU_THREADS", "").strip()
    if not value:
        return None
    try:
        limit = int(value)
    except ValueError as exc:
        raise ValueError("KERNELFT_CPU_THREADS must be a positive integer") from exc
    if limit < 1:
        raise ValueError("KERNELFT_CPU_THREADS must be a positive integer")
    return min(limit, os.cpu_count() or 1)


def inference_threads(requested):
    limit = cpu_thread_limit()
    if limit is None:
        return requested
    return min(requested, limit) if requested else limit


def configure_native_cpu():
    limit = cpu_thread_limit()
    if limit is not None:
        import cv2
        cv2.setNumThreads(limit)
