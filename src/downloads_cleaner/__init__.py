"""
Folder Cleaner - Sensitive File Detection and Cleanup

A Python package to monitor and clean sensitive files from multiple folders.
"""

from .cleaner import FolderCleaner
from .config import Config
from .scanner import FileScanner
from .ui import UI
from .colors import Colors
from .interactive_selector import InteractiveSelector
from .cross_platform_selector import CrossPlatformSelector, SimpleSelector
from .setup import Setup

__version__ = "0.2.0"
__author__ = "aragaoi"

__all__ = [
    "FolderCleaner",
    "Config", 
    "FileScanner",
    "UI",
    "Colors",
    "InteractiveSelector",
    "CrossPlatformSelector",
    "SimpleSelector",
    "Setup"
]
