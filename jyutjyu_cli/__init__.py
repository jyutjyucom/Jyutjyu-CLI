"""
粵語辭叢 CLI - CLI for Jyutjyu.com

粵語辭叢嘅命令行工具，等你可以喺終端機度查粵語詞典。
"""

__version__ = "0.1.0"

from .core.client import JyutjyuClient, ClientConfig
from .core.models import DictionaryEntry, DictionaryInfo, SearchResult

__all__ = [
    "JyutjyuClient",
    "ClientConfig",
    "DictionaryEntry",
    "DictionaryInfo",
    "SearchResult",
]
