"""
API/JSON Client for Jyutjyu dictionary data.
"""

import json
import time
from pathlib import Path
from typing import Optional, List, Dict, Any, Generator
from dataclasses import dataclass

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

from .models import (
    DictionaryEntry,
    DictionaryInfo,
    DictionaryIndex,
    SearchResult,
    SearchResponse,
)


@dataclass
class ClientConfig:
    """Client configuration"""
    site_url: str = "https://www.jyutjyu.com"
    data_dir: Optional[str] = None
    default_limit: int = 50
    timeout: float = 30.0


class JyutjyuClient:
    """
    Client for accessing Jyutjyu dictionary data.
    
    Supports two modes:
    1. Static JSON mode (local files) - default
    2. API mode (HTTP requests to server)
    """
    
    def __init__(self, config: Optional[ClientConfig] = None):
        self.config = config or ClientConfig()
        self._index: Optional[DictionaryIndex] = None
        self._entries_cache: Dict[str, List[DictionaryEntry]] = {}
        self._use_api = self.config.data_dir is None
    
    @property
    def is_api_mode(self) -> bool:
        return self._use_api
    
    @property
    def is_local_mode(self) -> bool:
        return not self._use_api
    
    # --- Dictionary Index ---
    
    def get_dictionaries(self) -> List[DictionaryInfo]:
        """Get list of all available dictionaries"""
        if self._use_api:
            return self._api_get_dictionaries()
        return self._local_get_dictionaries()
    
    def get_dictionary_info(self, dict_id: str) -> Optional[DictionaryInfo]:
        """Get info for a specific dictionary"""
        dicts = self.get_dictionaries()
        for d in dicts:
            if d.id == dict_id:
                return d
        return None
    
    # --- Entry Retrieval ---
    
    def get_entry(self, entry_id: str) -> Optional[DictionaryEntry]:
        """Get a single entry by ID"""
        if self._use_api:
            return self._api_get_entry(entry_id)
        return self._local_get_entry(entry_id)
    
    def get_word(self, headword: str, dict_id: Optional[str] = None) -> List[DictionaryEntry]:
        """Get all entries for a headword"""
        if self._use_api:
            return self._api_get_word(headword, dict_id)
        return self._local_get_word(headword, dict_id)
    
    # --- Search ---
    
    def search(
        self,
        query: str,
        mode: str = "normal",
        dict_id: Optional[str] = None,
        limit: int = 50,
    ) -> SearchResponse:
        """
        Search for entries.
        
        Args:
            query: Search query string
            mode: 'normal' (headword/jyutping) or 'reverse' (definition)
            dict_id: Optional dictionary filter
            limit: Maximum number of results
        
        Returns:
            SearchResponse with results
        """
        if self._use_api:
            return self._api_search(query, mode, dict_id, limit)
        return self._local_search(query, mode, dict_id, limit)
    
    def get_suggestions(self, query: str, limit: int = 10) -> List[str]:
        """Get headword suggestions for autocomplete"""
        if self._use_api:
            return self._api_get_suggestions(query, limit)
        return self._local_get_suggestions(query, limit)
    
    def get_random(self, count: int = 5, dict_id: Optional[str] = None) -> List[DictionaryEntry]:
        """Get random entries"""
        if self._use_api:
            return self._api_get_random(count, dict_id)
        return self._local_get_random(count, dict_id)
    
    def browse(
        self,
        scope: str = "all",
        page: int = 1,
        limit: int = 50,
        dict_id: Optional[str] = None,
        initial: Optional[str] = None,
    ) -> SearchResponse:
        """
        Browse entries by various scopes.
        
        Args:
            scope: 'all', 'jyutping_initial', 'category'
            page: Page number (1-indexed)
            limit: Results per page
            dict_id: Optional dictionary filter
            initial: Jyutping initial letter (a-z) for 'jyutping_initial' scope
        """
        if self._use_api:
            return self._api_browse(scope, page, limit, dict_id, initial)
        return self._local_browse(scope, page, limit, dict_id, initial)
    
    # --- Local Mode Implementation ---
    
    def _get_data_path(self) -> Path:
        if self.config.data_dir:
            return Path(self.config.data_dir)
        raise ValueError("data_dir not configured for local mode")
    
    def _load_index(self) -> DictionaryIndex:
        if self._index is not None:
            return self._index
        
        index_path = self._get_data_path() / "index.json"
        with open(index_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._index = DictionaryIndex.from_dict(data)
        return self._index
    
    def _local_get_dictionaries(self) -> List[DictionaryInfo]:
        index = self._load_index()
        return index.dictionaries
    
    def _load_dictionary_entries(self, dict_id: str) -> List[DictionaryEntry]:
        if dict_id in self._entries_cache:
            return self._entries_cache[dict_id]
        
        dict_info = self.get_dictionary_info(dict_id)
        if not dict_info:
            return []
        
        data_path = self._get_data_path()
        
        if dict_info.chunked and dict_info.chunk_dir:
            entries = []
            chunk_dir = data_path / dict_info.chunk_dir
            for chunk_file in sorted(chunk_dir.glob("*.json")):
                if chunk_file.name == "manifest.json":
                    continue
                with open(chunk_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                entries.extend(DictionaryEntry.from_dict(e) for e in data)
        else:
            file_path = data_path / dict_info.file
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            entries = [DictionaryEntry.from_dict(e) for e in data]
        
        self._entries_cache[dict_id] = entries
        return entries
    
    def _load_all_entries(self, dict_id: Optional[str] = None) -> List[DictionaryEntry]:
        if dict_id:
            return self._load_dictionary_entries(dict_id)
        
        all_entries = []
        for d in self.get_dictionaries():
            all_entries.extend(self._load_dictionary_entries(d.id))
        return all_entries
    
    def _local_get_entry(self, entry_id: str) -> Optional[DictionaryEntry]:
        dict_id = self._extract_dict_id(entry_id)
        if not dict_id:
            return None
        
        entries = self._load_dictionary_entries(dict_id)
        for entry in entries:
            if entry.id == entry_id:
                return entry
        return None
    
    def _extract_dict_id(self, entry_id: str) -> Optional[str]:
        if "_" in entry_id:
            return entry_id.split("_")[0]
        return None
    
    def _local_get_word(self, headword: str, dict_id: Optional[str] = None) -> List[DictionaryEntry]:
        entries = self._load_all_entries(dict_id)
        results = []
        headword_lower = headword.lower()
        
        for entry in entries:
            if dict_id and entry.source_book != dict_id:
                continue
            if (entry.headword.display == headword or 
                entry.headword.normalized == headword or
                entry.headword.display.lower() == headword_lower or
                entry.headword.normalized.lower() == headword_lower):
                results.append(entry)
        
        return results
    
    def _local_search(
        self,
        query: str,
        mode: str,
        dict_id: Optional[str],
        limit: int,
    ) -> SearchResponse:
        from .search import SearchEngine
        
        entries = self._load_all_entries(dict_id)
        engine = SearchEngine()
        
        start_time = time.time()
        results = engine.search(entries, query, mode, dict_id, limit)
        elapsed = (time.time() - start_time) * 1000
        
        return SearchResponse(
            results=results,
            total=len(results),
            query=query,
            took=elapsed,
        )
    
    def _local_get_suggestions(self, query: str, limit: int) -> List[str]:
        seen = set()
        suggestions = []
        query_lower = query.lower()
        
        for d in self.get_dictionaries():
            entries = self._load_dictionary_entries(d.id)
            for entry in entries:
                hw = entry.headword.display
                if hw.lower().startswith(query_lower) and hw not in seen:
                    suggestions.append(hw)
                    seen.add(hw)
                    if len(suggestions) >= limit:
                        return suggestions
        
        return suggestions
    
    def _local_get_random(self, count: int, dict_id: Optional[str]) -> List[DictionaryEntry]:
        import random
        
        entries = self._load_all_entries(dict_id)
        if len(entries) <= count:
            return entries
        return random.sample(entries, count)
    
    def _local_browse(
        self,
        scope: str,
        page: int,
        limit: int,
        dict_id: Optional[str],
        initial: Optional[str],
    ) -> SearchResponse:
        entries = self._load_all_entries(dict_id)
        
        if scope == "jyutping_initial" and initial:
            initial_lower = initial.lower()
            entries = [
                e for e in entries
                if e.phonetic.jyutping and
                any(jp.lower().startswith(initial_lower) for jp in e.phonetic.jyutping)
            ]
        
        entries.sort(key=lambda e: e.headword.display)
        
        total = len(entries)
        start = (page - 1) * limit
        end = start + limit
        page_entries = entries[start:end]
        
        results = [SearchResult(entry=e, score=1.0) for e in page_entries]
        
        return SearchResponse(
            results=results,
            total=total,
            query=f"browse:{scope}",
            took=0,
        )
    
    # --- API Mode Implementation ---
    
    def _api_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        if not HAS_REQUESTS:
            raise RuntimeError("requests library required for API mode")
        
        url = f"{self.config.site_url}/api/{endpoint}"
        response = requests.get(url, params=params, timeout=self.config.timeout)
        response.raise_for_status()
        return response.json()
    
    def _api_get_dictionaries(self) -> List[DictionaryInfo]:
        data = self._api_request("dictionaries")
        return [DictionaryInfo.from_dict(d) for d in data.get("dictionaries", [])]
    
    def _api_get_entry(self, entry_id: str) -> Optional[DictionaryEntry]:
        # API uses path parameter: /api/entry/[id]
        data = self._api_request(f"entry/{entry_id}")
        if data.get("entry"):
            return DictionaryEntry.from_dict(data["entry"])
        return None
    
    def _api_get_word(self, headword: str, dict_id: Optional[str]) -> List[DictionaryEntry]:
        # API uses path parameter: /api/word/[headword]
        data = self._api_request(f"word/{headword}")
        return [DictionaryEntry.from_dict(e) for e in data.get("entries", [])]
    
    def _api_search(
        self,
        query: str,
        mode: str,
        dict_id: Optional[str],
        limit: int,
    ) -> SearchResponse:
        params = {"q": query, "limit": limit, "mode": mode}
        if dict_id:
            params["dict"] = dict_id
        data = self._api_request("search", params)
        return SearchResponse.from_dict(data)
    
    def _api_get_suggestions(self, query: str, limit: int) -> List[str]:
        data = self._api_request("suggest", {"q": query, "limit": limit})
        return data.get("suggestions", [])
    
    def _api_get_random(self, count: int, dict_id: Optional[str]) -> List[DictionaryEntry]:
        params = {"count": count}
        if dict_id:
            params["dict"] = dict_id
        data = self._api_request("random", params)
        # API returns 'results' key, not 'entries'
        return [DictionaryEntry.from_dict(e) for e in data.get("results", [])]
    
    def _api_browse(
        self,
        scope: str,
        page: int,
        limit: int,
        dict_id: Optional[str],
        initial: Optional[str],
    ) -> SearchResponse:
        params = {"scope": scope, "page": page, "limit": limit}
        if dict_id:
            params["dict"] = dict_id
        if initial:
            params["initial"] = initial
        data = self._api_request("browse", params)
        return SearchResponse.from_dict(data)
    
    # --- Streaming / Iteration ---
    
    def iter_entries(self, dict_id: Optional[str] = None) -> Generator[DictionaryEntry, None, None]:
        """Iterate over all entries (memory-efficient for local mode)"""
        if self._use_api:
            raise NotImplementedError("iter_entries not supported in API mode")
        
        dicts = self.get_dictionaries() if not dict_id else [self.get_dictionary_info(dict_id)]
        
        for d in dicts:
            if d is None:
                continue
            entries = self._load_dictionary_entries(d.id)
            for entry in entries:
                yield entry
    
    def clear_cache(self):
        """Clear the entries cache"""
        self._entries_cache.clear()
        self._index = None
