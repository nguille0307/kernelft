"""Native Qt documentation: one topic per page, built on demand, detachable into windows."""

from __future__ import annotations

from importlib import resources

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QPixmap, QResizeEvent
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLayout,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from kernelft.ui.documentation import DOC_TOPIC_BY_KEY, DOCUMENT_TOPICS, DocBlock, DocTopic

from ..visual_system import AsciiPanel
from ..widgets import AsciiActionButton

_ORDER = [topic.key for topic in DOCUMENT_TOPICS]


def _text_label(name: str, text: str, role: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName(name)
    label.setProperty("role", role)
    label.setWordWrap(True)
    label.setMinimumWidth(0)
    label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return label


def build_topic_page(topic: DocTopic) -> QWidget:
    """Render one topic. Reading blocks first; control-by-control reference collapsed."""
    page = QWidget()
    page.setObjectName(f"docs-section-{topic.key}")
    page.setProperty("role", "docs-section")
    page.setMinimumWidth(0)
    layout = QVBoxLayout(page)
    layout.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
    layout.setContentsMargins(5, 3, 9, 8)
    layout.setSpacing(10)
    position = _ORDER.index(topic.key) + 1
    crumb = QLabel(f"{topic.chapter.upper()}  ·  {position}/{len(_ORDER)}")
    crumb.setObjectName(f"docs-crumb-{topic.key}")
    crumb.setProperty("role", "docs-subtitle")
    layout.addWidget(crumb)
    heading = QLabel(topic.title.upper())
    heading.setObjectName(f"docs-heading-{topic.key}")
    heading.setProperty("role", "docs-heading")
    layout.addWidget(heading)
    reference = [(i, b) for i, b in enumerate(topic.blocks) if b.kind == "reference"]
    for index, block in enumerate(topic.blocks):
        if block.kind != "reference":
            layout.addWidget(_block_widget(topic.key, index, block))
    if reference:
        toggle = QToolButton()
        toggle.setObjectName(f"docs-reference-toggle-{topic.key}")
        toggle.setProperty("role", "docs-topic")
        toggle.setCheckable(True)
        toggle.setText(f"▸ CONTROL REFERENCE ({len(reference)})")
        toggle.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        body = QWidget()
        body.setObjectName(f"docs-reference-{topic.key}")
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(8)
        for index, block in reference:
            body_layout.addWidget(_text_label(f"docs-block-{topic.key}-{index}", block.text, "docs-body"))
        body.setVisible(False)

        def flip(open_: bool, toggle=toggle, body=body, count=len(reference)) -> None:
            body.setVisible(open_)
            toggle.setText(f"{'▾' if open_ else '▸'} CONTROL REFERENCE ({count})")
        toggle.toggled.connect(flip)
        layout.addWidget(toggle)
        layout.addWidget(body)
    layout.addStretch(1)
    return page


def _block_widget(topic: str, index: int, block: DocBlock) -> QWidget:
    if block.kind == "comparison":
        return _comparison_widget(topic, index, block)
    name = f"docs-block-{topic}-{index}"
    if block.kind == "steps":
        text = "\n".join(f"{n}. {item}" for n, item in enumerate(block.items, start=1))
        return _text_label(name, text, "docs-steps")
    if block.kind == "matrix":
        rows = ["  ".join(f"{value:g}" for value in row) for row in block.matrix]
        return _text_label(name, "\n".join(rows) + "\n\n" + block.text, "docs-matrix")
    return _text_label(name, block.text, "docs-note" if block.kind == "note" else "docs-body")


def _comparison_widget(topic: str, index: int, block: DocBlock) -> QWidget:
    host = QWidget()
    host.setObjectName(f"docs-block-{topic}-{index}")
    host.setProperty("role", "docs-comparison")
    host.setMinimumWidth(0)
    host.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    layout = QVBoxLayout(host)
    layout.setContentsMargins(0, 2, 0, 2)
    layout.setSpacing(8)
    for image in block.images:
        preview = QLabel()
        preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        preview.setProperty("role", "docs-image")
        preview.setMinimumWidth(0)
        preview.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        pixmap = QPixmap()
        try:
            pixmap.loadFromData(resources.files("kernelft.ui").joinpath("assets", "docs", image.filename).read_bytes())
        except (FileNotFoundError, OSError):
            pass
        if pixmap.isNull():
            preview.setText(f"[ MISSING EXAMPLE: {image.filename} ]")
        else:
            preview.setPixmap(pixmap.scaled(260, 163, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation))
        caption = QLabel(image.caption)
        caption.setAlignment(Qt.AlignmentFlag.AlignCenter)
        caption.setWordWrap(True)
        caption.setProperty("role", "docs-caption")
        layout.addWidget(preview)
        layout.addWidget(caption)
    return host


class _FittedScroll(QScrollArea):
    """Vertical-only scroll whose page always matches the viewport width."""

    def __init__(self, name: str) -> None:
        super().__init__()
        self.setObjectName(name)
        self.setWidgetResizable(True)
        self.setFrameStyle(0)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

    def fit(self) -> None:
        widget = self.widget()
        if widget is not None:
            width = max(1, self.viewport().width())
            widget.setMinimumWidth(width)
            widget.setMaximumWidth(width)

    def resizeEvent(self, event: QResizeEvent) -> None:  # noqa: N802
        super().resizeEvent(event)
        self.fit()


class TopicWindow(QDialog):
    """A topic kept open beside the work area. Non-modal; any number can be open."""

    def __init__(self, topic: DocTopic, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName(f"docs-window-{topic.key}")
        self.setWindowTitle(f"KernelFT guide — {topic.title}")
        self.setModal(False)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.resize(560, 640)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        self.scroll = _FittedScroll(f"docs-window-scroll-{topic.key}")
        self.scroll.setWidget(build_topic_page(topic))
        layout.addWidget(self.scroll)


class DocsView(QWidget):
    """Indexed guide: one topic page at a time, built the first time it is opened."""

    back_requested = Signal()
    topic_changed = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("docs-page")
        self.setProperty("role", "docs-page")
        self.active_topic = DOCUMENT_TOPICS[0].key
        self._pages: dict[str, QWidget] = {}            # built pages, kept for instant return
        self._topic_buttons: dict[str, QPushButton] = {}
        self._windows: list[TopicWindow] = []
        self._build_ui()
        self._connect_ui()
        self.set_topic(self.active_topic, emit=False)

    # Kept for callers that validated keys through the old eager section map.
    @property
    def _sections(self) -> dict[str, DocTopic]:
        return DOC_TOPIC_BY_KEY

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(5, 4, 5, 4)
        root.setSpacing(5)

        toc_panel = AsciiPanel("DOCUMENTATION", object_name="docs-toc-panel", body_name="docs-toc-body")
        toc_panel.setMinimumWidth(218)
        toc_panel.setMaximumWidth(250)
        toc_panel.body_layout.setContentsMargins(3, 1, 3, 3)
        toc_scroll = QScrollArea()
        toc_scroll.setObjectName("docs-toc-scroll")
        toc_scroll.setWidgetResizable(True)
        toc_scroll.setFrameStyle(0)
        toc_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        toc_body = QWidget()
        toc_layout = QVBoxLayout(toc_body)
        toc_layout.setContentsMargins(0, 0, 0, 0)
        toc_layout.setSpacing(1)
        chapter = None
        for topic in DOCUMENT_TOPICS:
            if topic.chapter != chapter:
                chapter = topic.chapter
                header = QLabel(chapter.upper())
                header.setObjectName(f"docs-chapter-{toc_layout.count()}")
                header.setProperty("role", "docs-subtitle")
                header.setContentsMargins(0, 0 if chapter == DOCUMENT_TOPICS[0].chapter else 8, 0, 0)
                toc_layout.addWidget(header)
            button = AsciiActionButton(topic.title.upper(), object_name=f"docs-topic-{topic.key}")
            button.setProperty("role", "docs-topic")
            button.setProperty("topic", topic.key)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            self._topic_buttons[topic.key] = button
            toc_layout.addWidget(button)
        toc_layout.addStretch(1)
        self.back_button = AsciiActionButton("← BACK TO EDITOR", object_name="docs-back")
        self.back_button.setProperty("role", "docs-back")
        toc_layout.addWidget(self.back_button)
        toc_scroll.setWidget(toc_body)
        toc_panel.body_layout.addWidget(toc_scroll)
        root.addWidget(toc_panel)

        content_panel = AsciiPanel("KERNELFT GUIDE", object_name="docs-content-panel",
                                   body_name="docs-content-body")
        content_panel.body_layout.setContentsMargins(5, 2, 5, 3)
        self.content_scroll = _FittedScroll("docs-content-scroll")
        self.content_scroll.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        content_panel.body_layout.addWidget(self.content_scroll, 1)
        pager = QHBoxLayout()
        self.previous_button = AsciiActionButton("← PREVIOUS", object_name="docs-previous")
        self.next_button = AsciiActionButton("NEXT →", object_name="docs-next")
        self.window_button = AsciiActionButton("OPEN IN WINDOW", object_name="docs-open-window")
        self.window_button.setToolTip("Keep this topic open in its own window while you work")
        for button in (self.previous_button, self.window_button, self.next_button):
            pager.addWidget(button)
        content_panel.body_layout.addLayout(pager)
        root.addWidget(content_panel, 1)

    def _connect_ui(self) -> None:
        for key, button in self._topic_buttons.items():
            button.clicked.connect(lambda _checked=False, topic=key: self.set_topic(topic))
        self.back_button.clicked.connect(self.back_requested)
        self.previous_button.clicked.connect(lambda: self._step(-1))
        self.next_button.clicked.connect(lambda: self._step(1))
        self.window_button.clicked.connect(lambda: self.open_window(self.active_topic))

    def _step(self, offset: int) -> None:
        index = _ORDER.index(self.active_topic) + offset
        if 0 <= index < len(_ORDER):
            self.set_topic(_ORDER[index])

    def _page(self, key: str) -> QWidget:
        page = self._pages.get(key)
        if page is None:
            page = build_topic_page(DOC_TOPIC_BY_KEY[key])
            self._pages[key] = page
        return page

    def set_topic(self, key: str, *, emit: bool = True) -> None:
        if key not in DOC_TOPIC_BY_KEY:
            raise ValueError(f"Unknown documentation topic: {key}")
        self.active_topic = key
        for topic, button in self._topic_buttons.items():
            button.setProperty("active", topic == key)
            button.style().unpolish(button)
            button.style().polish(button)
        current = self.content_scroll.widget()
        page = self._page(key)
        if current is not page:
            if current is not None:
                self.content_scroll.takeWidget()     # keep the built page for later reuse
                current.setParent(self)
                current.hide()
            self.content_scroll.setWidget(page)
            page.show()
            self.content_scroll.fit()
        self.content_scroll.verticalScrollBar().setValue(0)
        index = _ORDER.index(key)
        self.previous_button.setEnabled(index > 0)
        self.next_button.setEnabled(index < len(_ORDER) - 1)
        QTimer.singleShot(0, self.content_scroll.fit)
        if emit:
            self.topic_changed.emit(key)

    def open_window(self, key: str) -> TopicWindow:
        window = TopicWindow(DOC_TOPIC_BY_KEY[key], self)
        self._windows.append(window)
        window.destroyed.connect(lambda *_: self._windows.remove(window) if window in self._windows else None)
        window.show()
        return window

    def focus_first_topic(self) -> None:
        self._topic_buttons[self.active_topic].setFocus(Qt.FocusReason.ShortcutFocusReason)


__all__ = ["DocsView", "TopicWindow", "build_topic_page"]
