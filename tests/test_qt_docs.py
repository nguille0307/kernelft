import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from kernelft.ui.documentation import DOCUMENT_TOPICS
from kernelft.ui.qt.app import create_application
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QLabel

from kernelft.ui.qt.main_window import MainWindow


def test_docs_page_reuses_topics_and_navigation_contract():
    application = create_application(["qt-docs-test"])
    window = MainWindow()
    window.show()
    window._show_page("docs")
    application.processEvents()

    assert window.page_stack.currentIndex() == 2
    assert window._current_page == "docs"
    assert tuple(window.docs_view._topic_buttons) == tuple(topic.key for topic in DOCUMENT_TOPICS)
    assert window.docs_view.active_topic == DOCUMENT_TOPICS[0].key
    assert window.navigation_buttons["docs"].property("active") is True
    body = window.docs_view.findChild(QLabel, "docs-block-quick-start-0")
    assert body is not None
    assert body.text() == DOCUMENT_TOPICS[0].blocks[0].text
    window.close()


def test_docs_topic_selection_updates_scroll_target_and_footer():
    application = create_application(["qt-docs-topic-test"])
    window = MainWindow()
    window.show()
    window._show_page("docs")
    window.docs_view._topic_buttons["sharpen"].click()
    application.processEvents()

    assert window.docs_view.active_topic == "sharpen"
    assert window.docs_view._topic_buttons["sharpen"].property("active") is True
    assert "TOPIC SHARPEN" in window.status_context_label.text()
    window.close()


def test_docs_back_returns_to_editor_without_touching_document():
    application = create_application(["qt-docs-back-test"])
    window = MainWindow()
    window.show()
    window._show_page("docs")
    window.docs_view.back_button.click()
    application.processEvents()

    assert window._current_page == "editor"
    assert window.page_stack.currentIndex() == 0
    window.close()


def test_docs_tab_order_and_minimum_viewport_stay_usable():
    application = create_application(["qt-docs-focus-test"])
    window = MainWindow()
    window.resize(900, 600)
    window.show()
    window._show_page("docs")
    application.processEvents()

    topics = list(window.docs_view._topic_buttons.values())
    topics[0].setFocus()
    QTest.keyClick(topics[0], Qt.Key.Key_Tab)
    application.processEvents()
    assert application.focusWidget() is topics[1]
    QTest.keyClick(
        topics[1], Qt.Key.Key_Tab, Qt.KeyboardModifier.ShiftModifier
    )
    application.processEvents()
    assert application.focusWidget() is topics[0]

    topics[-1].setFocus()
    QTest.keyClick(topics[-1], Qt.Key.Key_Tab)
    application.processEvents()
    assert application.focusWidget() is window.docs_view.back_button
    QTest.keyClick(window.docs_view.back_button, Qt.Key.Key_Tab)
    application.processEvents()
    assert application.focusWidget() is window.docs_view.content_scroll

    assert window.docs_view.content_scroll.horizontalScrollBar().maximum() == 0
    window.close()


def test_docs_builds_one_page_at_a_time_and_reuses_it():
    """1.6: pages are built on first visit (startup no longer decodes every example image)."""
    from kernelft.ui.qt.views.docs_view import DocsView
    application = create_application(["qt-docs-lazy-test"])
    view = DocsView()
    view.show()
    application.processEvents()
    assert set(view._pages) == {DOCUMENT_TOPICS[0].key}
    assert view.findChild(QLabel, "docs-block-blur-0") is None
    view.set_topic("blur")
    first = view._pages["blur"]
    view.set_topic("sharpen")
    view.set_topic("blur")
    assert view._pages["blur"] is first and view.content_scroll.widget() is first
    view.close()


def test_docs_previous_next_and_chapters_follow_reading_order():
    from kernelft.ui.documentation import CHAPTERS
    from kernelft.ui.qt.views.docs_view import DocsView
    application = create_application(["qt-docs-pager-test"])
    view = DocsView()
    view.show()
    application.processEvents()
    assert not view.previous_button.isEnabled()
    view.next_button.click()
    assert view.active_topic == DOCUMENT_TOPICS[1].key
    view.set_topic(DOCUMENT_TOPICS[-1].key)
    assert not view.next_button.isEnabled()
    assert [key for _chapter, keys in CHAPTERS for key in keys] == [t.key for t in DOCUMENT_TOPICS]
    assert {"neural-reconstruction", "privacy"} <= {t.key for t in DOCUMENT_TOPICS}
    view.close()


def test_docs_reference_is_collapsed_and_topics_open_in_windows():
    from PySide6.QtWidgets import QToolButton, QWidget
    from kernelft.ui.qt.views.docs_view import DocsView
    application = create_application(["qt-docs-window-test"])
    view = DocsView()
    view.show()
    view.set_topic("blur")
    application.processEvents()
    toggle = view.findChild(QToolButton, "docs-reference-toggle-blur")
    body = view.findChild(QWidget, "docs-reference-blur")
    assert toggle is not None and not body.isVisible()
    toggle.click()
    application.processEvents()
    assert body.isVisible()
    first = view.open_window("neural-edge")
    second = view.open_window("privacy")
    application.processEvents()
    assert first.isVisible() and second.isVisible() and not first.isModal()
    assert first.findChild(QLabel, "docs-block-neural-edge-0") is not None
    assert "Union 512" in " ".join(label.text() for label in first.findChildren(QLabel))
    first.close()
    second.close()
    view.close()
