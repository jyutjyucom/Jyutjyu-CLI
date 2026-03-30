"""
Search engine for Jyutjyu dictionary entries.

Implements the same priority logic as the web app:
1. Exact headword match (100)
2. Prefix match (90)
3. Contains match (80)
4. Exact Jyutping match (70)
5. Jyutping contains (60)
6. Keyword match (50)
"""

from typing import List, Optional, Set, Tuple
from .models import DictionaryEntry, SearchResult


class SearchEngine:
    """
    Search engine implementing Jyutjyu search priorities.
    
    Priority levels (higher is better):
    - 100: Exact headword match
    - 90: Headword prefix match  
    - 80: Headword contains match
    - 70: Exact Jyutping match
    - 60: Jyutping contains match
    - 50: Keyword match
    
    Reverse mode:
    - 100: Exact definition match
    - 80: Definition contains match
    """
    
    SOURCE_WEIGHTS = {
        "实用广州话分类词典": 10,
        "广州话俗语词典": 8,
        "粵典": 4,
        "粤典": 4,
    }
    
    def search(
        self,
        entries: List[DictionaryEntry],
        query: str,
        mode: str = "normal",
        dict_filter: Optional[str] = None,
        limit: int = 50,
    ) -> List[SearchResult]:
        """
        Search entries with the given query.
        
        Args:
            entries: List of entries to search
            query: Search query string
            mode: 'normal' or 'reverse'
            dict_filter: Optional dictionary ID filter
            limit: Maximum results to return
        
        Returns:
            List of SearchResult objects, sorted by score
        """
        query_variants = self._get_query_variants(query)
        query_lower = query.lower()
        
        results: List[Tuple[DictionaryEntry, int, int]] = []
        seen_ids: Set[str] = set()
        
        for entry in entries:
            if dict_filter and entry.source_book != dict_filter:
                continue
            
            if entry.id in seen_ids:
                continue
            
            priority = 0
            
            if mode == "reverse":
                priority = self._score_reverse(entry, query_variants)
            else:
                priority = self._score_normal(entry, query_variants, query_lower)
            
            if priority > 0:
                secondary = self._calculate_secondary_score(entry, query_lower)
                results.append((entry, priority, secondary))
                seen_ids.add(entry.id)
        
        results.sort(key=lambda x: (-x[1], -x[2], x[0].id))
        
        return [
            SearchResult(entry=e, score=float(p))
            for e, p, _ in results[:limit]
        ]
    
    def _get_query_variants(self, query: str) -> List[str]:
        """Get query variants (simplified/traditional)"""
        from ..utils.opencc import to_simplified, to_traditional
        
        variants = set()
        variants.add(query.lower())
        variants.add(to_simplified(query).lower())
        variants.add(to_traditional(query).lower())
        return list(variants)
    
    def _score_normal(
        self,
        entry: DictionaryEntry,
        query_variants: List[str],
        query_lower: str,
    ) -> int:
        """Score entry in normal mode."""
        from ..utils.opencc import to_simplified, to_traditional
        
        hw_normalized = entry.headword.normalized.lower()
        hw_display = entry.headword.display.lower()
        
        hw_variants = {
            hw_normalized,
            hw_display,
            to_simplified(hw_normalized).lower(),
            to_simplified(hw_display).lower(),
            to_traditional(hw_normalized).lower(),
            to_traditional(hw_display).lower(),
        }
        
        if self._any_in_set(query_variants, hw_variants):
            return 100
        
        if self._any_starts_with(query_variants, hw_variants):
            return 90
        
        if self._any_contains(query_variants, hw_variants):
            return 80
        
        if entry.phonetic.jyutping:
            jyutpings = [jp.lower() for jp in entry.phonetic.jyutping]
            
            if query_lower in jyutpings:
                return 70
            
            if any(query_lower in jp for jp in jyutpings):
                return 60
        
        if entry.keywords:
            if self._keywords_match(entry.keywords, query_variants):
                return 50
        
        return 0
    
    def _score_reverse(
        self,
        entry: DictionaryEntry,
        query_variants: List[str],
    ) -> int:
        """Score entry in reverse mode (search definitions)."""
        from ..utils.opencc import to_simplified, to_traditional
        
        if not entry.senses:
            return 0
        
        for sense in entry.senses:
            if not sense.definition:
                continue
            
            def_lower = sense.definition.lower()
            def_simplified = to_simplified(def_lower).lower()
            def_traditional = to_traditional(def_lower).lower()
            
            for qv in query_variants:
                if def_lower == qv or def_simplified == qv or def_traditional == qv:
                    return 100
            
            for qv in query_variants:
                if qv in def_lower or qv in def_simplified or qv in def_traditional:
                    return 80
        
        return 0
    
    def _calculate_secondary_score(
        self,
        entry: DictionaryEntry,
        query_lower: str,
    ) -> int:
        """Calculate secondary sorting score."""
        score = 0
        
        hw_len = len(entry.headword.display)
        query_len = len(query_lower)
        
        if hw_len == query_len:
            score += 30
        else:
            diff = abs(hw_len - query_len)
            score += max(0, 30 - diff * 3)
        
        if entry.senses:
            first = entry.senses[0]
            def_len = len(first.definition) if first.definition else 0
            
            if def_len > 50:
                score += 20
            elif def_len > 20:
                score += 15
            elif def_len > 0:
                score += 10
            
            if first.examples and len(first.examples) > 0:
                score += 5
        
        for source, weight in self.SOURCE_WEIGHTS.items():
            if source in entry.source_book:
                score += weight
                break
        
        return score
    
    def _any_in_set(self, queries: List[str], targets: Set[str]) -> bool:
        return any(q in targets for q in queries)
    
    def _any_starts_with(self, queries: List[str], targets: Set[str]) -> bool:
        for q in queries:
            for t in targets:
                if t.startswith(q):
                    return True
        return False
    
    def _any_contains(self, queries: List[str], targets: Set[str]) -> bool:
        for q in queries:
            for t in targets:
                if q in t:
                    return True
        return False
    
    def _keywords_match(self, keywords: List[str], query_variants: List[str]) -> bool:
        for kw in keywords:
            if isinstance(kw, str):
                kw_lower = kw.lower()
                if any(qv in kw_lower for qv in query_variants):
                    return True
            elif isinstance(kw, list):
                for sub_kw in kw:
                    if isinstance(sub_kw, str):
                        kw_lower = sub_kw.lower()
                        if any(qv in kw_lower for qv in query_variants):
                            return True
        return False


def search_entries(
    entries: List[DictionaryEntry],
    query: str,
    mode: str = "normal",
    dict_filter: Optional[str] = None,
    limit: int = 50,
) -> List[SearchResult]:
    """Convenience function for searching entries."""
    engine = SearchEngine()
    return engine.search(entries, query, mode, dict_filter, limit)
