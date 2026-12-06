# Qt and Qt for Python

KernelFT uses unmodified PySide6 Essentials, Shiboken6 and their dynamically
linked Qt libraries. These components are provided under their applicable
open-source licenses, including LGPL version 3; LGPL/GPL license texts accompany
this notice. This is not a claim to a commercial Qt license.

Upstream version: 6.11.2. Corresponding source repositories and archives:

- https://code.qt.io/cgit/pyside/pyside-setup.git/tag/?h=v6.11.2
- https://code.qt.io/cgit/qt/qtbase.git/tag/?h=v6.11.2
- https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.11.2-src/
- https://download.qt.io/official_releases/qt/6.11/6.11.2/submodules/

The dynamically linked libraries are in `_internal/PySide6` and
`_internal/shiboken6`. Compatible modified builds can replace these libraries;
KernelFT does not integrity-lock Qt. Nothing in this distribution restricts
reverse engineering for debugging modifications to these LGPL components.
Other bundled third-party notices and their package versions are in this folder.
