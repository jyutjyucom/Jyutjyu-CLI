"""
Chinese character conversion utilities.

Uses OpenCC if available, otherwise falls back to simple mappings.
"""

from typing import Optional

_OPENCC_AVAILABLE = False
_CONVERTER_S2T = None
_CONVERTER_T2S = None

try:
    import opencc
    _OPENCC_AVAILABLE = True
except ImportError:
    pass

_SIMPLE_S2T = {
    '们': '們', '语': '語', '话': '話', '词': '詞',
    '书': '書', '时': '時', '国': '國', '学': '學', '发': '發',
    '见': '見', '电': '電', '门': '門', '长': '長', '会': '會',
    '对': '對', '来': '來', '说': '說', '过': '過', '体': '體',
    '开': '開', '头': '頭', '后': '後', '里': '裡',
    '点': '點', '间': '間', '问': '問', '实': '實', '变': '變',
    '经': '經', '样': '樣', '记': '記', '内': '內', '粤': '粵', '广': '廣',
    '东': '東', '范': '範', '云': '雲', '亚': '亞', '欧': '歐',
    '阳': '陽', '无': '無', '饶': '饒', '苏': '蘇',
}

_SIMPLE_T2S = {v: k for k, v in _SIMPLE_S2T.items()}


def _init_converters():
    global _CONVERTER_S2T, _CONVERTER_T2S
    if not _OPENCC_AVAILABLE:
        return
    
    for config in ['s2t', 's2t.json', 's2twp', 's2hk']:
        try:
            _CONVERTER_S2T = opencc.OpenCC(config)
            break
        except Exception:
            pass
    
    for config in ['t2s', 't2s.json', 't2tw', 't2cn']:
        try:
            _CONVERTER_T2S = opencc.OpenCC(config)
            break
        except Exception:
            pass


def to_traditional(text: str) -> str:
    if _CONVERTER_S2T is None:
        _init_converters()
    
    if _CONVERTER_S2T is not None:
        try:
            return _CONVERTER_S2T.convert(text)
        except Exception:
            pass
    
    result = []
    for char in text:
        result.append(_SIMPLE_S2T.get(char, char))
    return ''.join(result)


def to_simplified(text: str) -> str:
    if _CONVERTER_T2S is None:
        _init_converters()
    
    if _CONVERTER_T2S is not None:
        try:
            return _CONVERTER_T2S.convert(text)
        except Exception:
            pass
    
    result = []
    for char in text:
        result.append(_SIMPLE_T2S.get(char, char))
    return ''.join(result)


def get_query_variants(query: str) -> list:
    variants = set()
    variants.add(query.lower())
    variants.add(to_simplified(query).lower())
    variants.add(to_traditional(query).lower())
    return list(variants)
