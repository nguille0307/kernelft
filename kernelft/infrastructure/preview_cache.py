"""Worker-side gallery thumbnails with a byte-bounded LRU cache."""

from collections import OrderedDict
from threading import Lock

import cv2


class PreviewCache:
    def __init__(self, max_bytes=64 * 1024 * 1024, max_side=1024, max_entries=128):
        self.max_bytes = max(0, int(max_bytes))
        self.max_side = max(1, int(max_side))
        self.max_entries = max(1, int(max_entries))
        self.bytes_used = 0
        self._entries = OrderedDict()
        self._lock = Lock()
        self._closed = False

    def read(self, path, reader):
        try:
            stat = path.stat()
            key = (str(path.resolve()), stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
        except OSError:
            key = None
        with self._lock:
            if key is not None and key in self._entries:
                self._entries.move_to_end(key)
                return self._entries[key]
        image = reader(path)
        height, width = image.shape[:2]
        if max(height, width) > self.max_side:
            scale = self.max_side / max(height, width)
            image = cv2.resize(image, (max(1, round(width * scale)), max(1, round(height * scale))), interpolation=cv2.INTER_AREA)
        image.setflags(write=False)
        # A file replaced during decoding must not populate the old key.
        try:
            current = path.stat()
            unchanged = key is not None and key[1:] == (current.st_size, current.st_mtime_ns, current.st_ctime_ns)
        except OSError:
            unchanged = False
        with self._lock:
            if unchanged and not self._closed and image.nbytes <= self.max_bytes:
                for old in list(self._entries):
                    if old[0] == key[0]:
                        self.bytes_used -= self._entries.pop(old).nbytes
                while self._entries and (self.bytes_used + image.nbytes > self.max_bytes or len(self._entries) >= self.max_entries):
                    self.bytes_used -= self._entries.popitem(last=False)[1].nbytes
                self._entries[key] = image
                self.bytes_used += image.nbytes
        return image

    def clear(self):
        with self._lock:
            self._entries.clear()
            self.bytes_used = 0

    def close(self):
        with self._lock:
            self._closed = True
            self._entries.clear()
            self.bytes_used = 0
