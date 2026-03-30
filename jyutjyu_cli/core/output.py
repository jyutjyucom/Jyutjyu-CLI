"""
Output formatting for Jyutjyu CLI.
"""

import json
from typing import List, Union
from .models import (
    DictionaryEntry,
    DictionaryInfo,
    SearchResponse,
    Sense,
    get_dialect_name_for_dictionary,
)


def format_entry(entry: DictionaryEntry, show_id: bool = True, show_source: bool = True) -> str:
    """
    Format a single entry for display.
    
    Args:
        entry: Dictionary entry to format
        show_id: Whether to show entry ID
        show_source: Whether to show source dictionary
    
    Returns:
        Formatted string
    """
    lines = []
    
    # Headword line
    hw = entry.headword.display
    jyutping = " ".join(entry.phonetic.jyutping)
    lines.append(f"\033[1;33m{hw}\033[0m  \033[36m[{jyutping}]\033[0m")
    
    # ID and source
    if show_id or show_source:
        meta_parts = []
        if show_id:
            meta_parts.append(f"\033[90mID: {entry.id}\033[0m")
        if show_source:
            meta_parts.append(f"\033[90m来源: {entry.source_book}\033[0m")
        lines.append("  " + " | ".join(meta_parts))
    
    # Entry type
    entry_type_map = {
        "character": "单字",
        "word": "词语",
        "phrase": "短语",
    }
    lines.append(f"  \033[90m类型: {entry_type_map.get(entry.entry_type.value, entry.entry_type.value)}\033[0m")
    
    # Senses
    lines.append("")
    for i, sense in enumerate(entry.senses, 1):
        lines.extend(_format_sense(sense, i))
    
    # Meta notes
    if entry.meta.notes:
        lines.append(f"\n  \033[33m備註: {entry.meta.notes}\033[0m")
    
    if entry.meta.usage:
        lines.append(f"\n  \033[33m用例: {entry.meta.usage}\033[0m")
    
    return "\n".join(lines)


def _format_sense(sense: Sense, index: int, indent: str = "  ") -> List[str]:
    lines = []
    
    label = f"[\033[32m{sense.label}\033[0m] " if sense.label else ""
    lines.append(f"{indent}\033[1m{index}.\033[0m {label}{sense.definition}")
    
    if sense.examples:
        for ex in sense.examples:
            ex_line = f"{indent}    - {ex.text}"
            if ex.jyutping:
                ex_line += f" \033[36m[{ex.jyutping}]\033[0m"
            lines.append(ex_line)
            if ex.translation:
                lines.append(f"{indent}      → {ex.translation}")
    
    if sense.sub_senses:
        for sub in sense.sub_senses:
            sub_label = sub.label
            lines.append(f"{indent}    {sub_label}) {sub.definition}")
            if sub.examples:
                for ex in sub.examples:
                    ex_line = f"{indent}        - {ex.text}"
                    if ex.jyutping:
                        ex_line += f" \033[36m[{ex.jyutping}]\033[0m"
                    lines.append(ex_line)
                    if ex.translation:
                        lines.append(f"{indent}          → {ex.translation}")
    
    return lines


def format_search_results(
    response: SearchResponse,
    show_score: bool = False,
    compact: bool = False,
) -> str:
    """
    Format search results for display.
    
    Args:
        response: Search response
        show_score: Whether to show match scores
        compact: Use compact one-line format
    
    Returns:
        Formatted string
    """
    lines = []
    
    # Header
    lines.append(f"\033[1m搜索: {response.query}\033[0m")
    lines.append(f"搵到 {response.total} 條結果 (耗時 {response.took:.1f}ms)")
    lines.append("─" * 40)
    
    if not response.results:
        lines.append("搵唔到匹配結果")
        return "\n".join(lines)
    
    if compact:
        for result in response.results:
            entry = result.entry
            hw = entry.headword.display
            jp = " ".join(entry.phonetic.jyutping)
            def_text = entry.senses[0].definition if entry.senses else "無釋義"
            def_text = def_text[:40] + "..." if len(def_text) > 40 else def_text
            score_str = f" [{result.score:.0f}]" if show_score else ""
            lines.append(f"  \033[1;33m{hw}\033[0m \033[36m[{jp}]\033[0m{score_str} {def_text}")
    else:
        for result in response.results:
            entry = result.entry
            lines.append(format_entry(entry, show_id=True, show_source=True))
            if show_score:
                lines.append(f"  \033[90m匹配分數: {result.score:.0f}\033[0m")
            lines.append("")
    
    return "\n".join(lines)


def format_dictionary_info(d: DictionaryInfo, lang: str = "zh-Hans") -> str:
    """
    Format dictionary metadata for display.
    
    Args:
        d: Dictionary info
        lang: Language for localized strings
    
    Returns:
        Formatted string
    """
    lines = []
    
    name = d.get_localized_name(lang)
    dialect = get_dialect_name_for_dictionary(dict_id=d.id, dict_name=name, dialect_str=d.dialect)
    lines.append(f"\033[1;33m{name}\033[0m")
    lines.append(f"  ID: {d.id}")
    lines.append(f"  方言: {dialect}")
    lines.append(f"  詞條數: {d.entries_count:,}")
    
    if d.author:
        author_str = d.author if isinstance(d.author, str) else d.author.get(lang, d.author.get("zh-Hans", ""))
        lines.append(f"  作者: {author_str}")
    
    if d.publisher:
        pub_str = d.publisher if isinstance(d.publisher, str) else d.publisher.get(lang, d.publisher.get("zh-Hans", ""))
        lines.append(f"  出版社: {pub_str}")
    
    if d.year:
        lines.append(f"  年份: {d.year}")
    
    if d.version:
        lines.append(f"  版本: {d.version}")
    
    desc = d.get_localized_description(lang)
    if desc:
        lines.append(f"  描述: {desc}")
    
    if d.license:
        lic_str = d.license if isinstance(d.license, str) else d.license.get(lang, d.license.get("zh-Hans", ""))
        lines.append(f"  許可: {lic_str}")
    
    if d.license_url:
        lines.append(f"  許可鏈接: {d.license_url}")
    
    return "\n".join(lines)


def format_dictionary_list(dictionaries: List[DictionaryInfo], lang: str = "zh-Hans") -> str:
    """
    Format list of dictionaries as a table.
    
    Args:
        dictionaries: List of dictionary info
        lang: Language for localized strings
    
    Returns:
        Formatted string
    """
    lines = []
    lines.append("\033[1m可用詞典:\033[0m")
    lines.append("")
    
    for d in dictionaries:
        name = d.get_localized_name(lang)
        dialect = get_dialect_name_for_dictionary(dict_id=d.id, dict_name=name, dialect_str=d.dialect)
        lines.append(f"  \033[1;33m{d.id}\033[0m")
        lines.append(f"    名稱: {name}")
        lines.append(f"    詞條數: {d.entries_count:,}")
        lines.append(f"    方言: {dialect}")
        lines.append("")
    
    return "\n".join(lines)


def format_suggestions(suggestions: List[str], query: str) -> str:
    """Format autocomplete suggestions"""
    if not suggestions:
        return f"冇 '{query}' 開頭嘅詞條"
    
    lines = [f"詞條建議 ({len(suggestions)} 條):"]
    for s in suggestions:
        lines.append(f"  {s}")
    return "\n".join(lines)


def format_browse_results(
    response: SearchResponse,
    page: int,
    total_pages: int,
) -> str:
    """Format browse results with pagination info"""
    lines = []
    
    lines.append(f"\033[1m瀏覽（第 {page}/{total_pages} 頁）\033[0m")
    lines.append(f"共 {response.total} 條詞條")
    lines.append("─" * 40)
    
    for i, result in enumerate(response.results, 1):
        entry = result.entry
        hw = entry.headword.display
        jp = " ".join(entry.phonetic.jyutping)
        lines.append(f"  {i:3}. \033[1;33m{hw}\033[0m \033[36m[{jp}]\033[0m")
        if entry.senses:
            def_text = entry.senses[0].definition[:50]
            if len(entry.senses[0].definition) > 50:
                def_text += "..."
            lines.append(f"       {def_text}")
    
    return "\n".join(lines)


def to_json(data: Union[DictionaryEntry, List[DictionaryEntry], SearchResponse, dict], indent: int = 2) -> str:
    """Convert data to JSON string"""
    if isinstance(data, DictionaryEntry):
        return json.dumps(data.to_dict(), ensure_ascii=False, indent=indent)
    elif isinstance(data, list):
        return json.dumps([e.to_dict() if isinstance(e, DictionaryEntry) else e for e in data], ensure_ascii=False, indent=indent)
    elif isinstance(data, SearchResponse):
        return json.dumps({
            "results": [{"score": r.score, "entry": r.entry.to_dict()} for r in data.results],
            "total": data.total,
            "query": data.query,
            "took": data.took,
        }, ensure_ascii=False, indent=indent)
    else:
        return json.dumps(data, ensure_ascii=False, indent=indent)


def strip_ansi(text: str) -> str:
    """Remove ANSI escape codes from text"""
    import re
    ansi_pattern = re.compile(r'\033\[[0-9;]*m')
    return ansi_pattern.sub('', text)


def format_entry_plain(entry: DictionaryEntry) -> str:
    """Format entry without colors (for pipes/redirection)"""
    return strip_ansi(format_entry(entry))
