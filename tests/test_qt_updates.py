import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.views.updates_dialog import UpdatesDialog


def test_changelog_below_neural_and_no_automatic_network(monkeypatch):
    app = create_application(['updates-test'])
    def forbidden(*args, **kwargs):
        raise AssertionError('Opening a changelog must not send any network request')
    monkeypatch.setattr('urllib.request.urlopen', forbidden)
    monkeypatch.setattr('urllib.request.OpenerDirector.open', forbidden)
    window = MainWindow()
    window.show()
    app.processEvents()
    assert window.changelog_button.mapTo(window, window.changelog_button.rect().topLeft()).y() > window.neural_edge_navigation_button.mapTo(window, window.neural_edge_navigation_button.rect().bottomLeft()).y()
    dialog = UpdatesDialog(window)
    assert not hasattr(dialog, 'request_button')
    assert not hasattr(dialog, 'token')
    assert not hasattr(dialog, 'check')
    assert 'published as GitHub Releases' in dialog.status.text()
    assert 'private' not in dialog.status.text()
    assert dialog.check_updates.text() == '[ CHECK FOR UPDATES ]'
    assert list(dialog.version_buttons) == ['1.7.0', '1.6.0', '1.5.0', '1.4.0', '1.3.0', '1.2.0', '1.1.0']
    assert dialog.version_buttons['1.7.0'].property('active') is True
    assert 'PiDi-Edge' in dialog.notes.toPlainText()
    dialog.version_buttons['1.5.0'].click()
    app.processEvents()
    assert 'InstructIR-7D' in dialog.notes.toPlainText()
    dialog.version_buttons['1.4.0'].click()
    app.processEvents()
    dialog.version_buttons['1.3.0'].click()
    app.processEvents()
    assert 'Structural' in dialog.notes.toPlainText()
    dialog.version_buttons['1.2.0'].click()
    app.processEvents()
    assert dialog.version_buttons['1.2.0'].property('active') is True
    assert 'PNG, JPEG and WebP export' in dialog.notes.toPlainText()
    dialog.version_buttons['1.1.0'].click()
    app.processEvents()
    assert 'First Windows x64 release' in dialog.notes.toPlainText()
    dialog.reject()
    window.close()


def test_check_updates_hands_authentication_to_the_browser(monkeypatch):
    app = create_application(['updates-browser-test'])
    opened = []
    monkeypatch.setattr(
        'kernelft.ui.qt.views.updates_dialog.QDesktopServices.openUrl',
        lambda url: opened.append(url.toString()) or True,
    )
    dialog = UpdatesDialog()
    dialog.check_updates.click()
    app.processEvents()
    assert opened == ['https://github.com/nguille0307/kernelft/releases/latest']
    assert 'GitHub Releases opened' in dialog.status.text()
    assert 'remain in AppData' in dialog.status.text()
    dialog.reject()
