"""A toolbar layout that wraps controls using their current size hints."""

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtWidgets import QLayout


class WrappingLayout(QLayout):
    def __init__(self, parent=None, *, centered=False):
        super().__init__(parent)
        self._items = []
        self._stretch = {}
        self._centered = centered
        self.setSpacing(5)

    def addItem(self, item):
        self._items.append(item)

    def addWidget(self, widget, stretch=0):
        self._stretch[widget] = stretch
        super().addWidget(widget)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index):
        if 0 <= index < len(self._items):
            item = self._items.pop(index)
            self._stretch.pop(item.widget(), None)
            return item
        return None

    def expandingDirections(self):
        return Qt.Orientation.Horizontal

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._arrange(QRect(0, 0, width, 0), False)

    def minimumSize(self):
        size = QSize()
        for item in self._items:
            if not item.isEmpty():
                size = size.expandedTo(item.minimumSize())
        margins = self.contentsMargins()
        return size + QSize(margins.left() + margins.right(), margins.top() + margins.bottom())

    def sizeHint(self):
        return self.minimumSize()

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._arrange(rect, True)

    def _arrange(self, rect, apply):
        margins = self.contentsMargins()
        available = max(1, rect.width() - margins.left() - margins.right())
        gap = max(0, self.spacing())
        rows, row, used = [], [], 0
        for item in self._items:
            if item.isEmpty():
                continue
            size = item.sizeHint().expandedTo(item.minimumSize())
            if self._stretch.get(item.widget(), 0):
                size.setWidth(item.minimumSize().width())
            width = min(available, size.width())
            if row and used + gap + width > available:
                rows.append(row)
                row, used = [], 0
            used += (gap if row else 0) + width
            row.append((item, width, size.height()))
        if row:
            rows.append(row)
        y = rect.y() + margins.top()
        for row in rows:
            height = max(entry[2] for entry in row)
            spare = max(0, available - sum(entry[1] for entry in row) - gap * (len(row) - 1))
            weight = sum(self._stretch.get(entry[0].widget(), 0) for entry in row)
            x = rect.x() + margins.left()
            if self._centered and not weight:
                x += spare // 2
            for item, width, item_height in row:
                if weight:
                    width += spare * self._stretch.get(item.widget(), 0) // weight
                if apply:
                    item.setGeometry(QRect(x, y + (height - item_height) // 2, width, item_height))
                x += width + gap
            y += height + gap
        return y - rect.y() - (gap if rows else 0) + margins.bottom()
