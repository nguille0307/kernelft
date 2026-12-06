"""Responsibilities of the main window, split into one object per concern."""

from .documents import DocumentLifecycle
from .editor import EditorWorkflow
from .export import ExportFlow
from .navigation import PageNavigator
from .neural import NeuralEdgePresenter, ReconstructionPresenter
from .settings import SettingsBridge
from .shortcuts import ShellShortcuts
from .status import StatusReporter
from .zone import ZoneInteraction

__all__ = [
    "DocumentLifecycle", "EditorWorkflow", "ExportFlow", "NeuralEdgePresenter", "PageNavigator",
    "ReconstructionPresenter", "SettingsBridge", "ShellShortcuts", "StatusReporter", "ZoneInteraction",
]
