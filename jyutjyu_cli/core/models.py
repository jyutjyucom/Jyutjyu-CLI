"""
Data models for Jyutjyu dictionary entries.

Python dataclasses mirroring TypeScript types from types/dictionary.ts
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any, Union
from enum import Enum


DIALECT_NAME_MAP = {
    "GZ": "廣州",
    "HK": "香港",
    "QZ": "欽州",
    "KP": "開平",
    "TS": "台山",
    "YUE": "粵語",
}

DICT_ID_TO_REGION_CODE = {
    "gz-practical-classified": "GZ",
    "gz-colloquialisms": "GZ",
    "gz-word-origins": "GZ",
    "gz-dialect": "GZ",
    "gz-modern": "GZ",
    "gz-dict": "GZ",
    "hk-cantowords": "HK",
    "wiktionary-cantonese": "YUE",
    "qz-jyutping": "QZ",
    "kp-dialect": "KP",
    "ts-english-dict": "TS",
}

DICT_NAME_TO_REGION_CODE = {
    "實用廣州話分類詞典": "GZ",
    "实用广州话分类词典": "GZ",
    "广州话俗语词典": "GZ",
    "廣州話俗語詞典": "GZ",
    "粵典 (words.hk)": "HK",
    "粤典 (words.hk)": "HK",
    "維基辭典": "YUE",
    "维基词典": "YUE",
    "粵語辭源": "GZ",
    "粤语辞源": "GZ",
    "廣州方言詞典": "GZ",
    "广州方言词典": "GZ",
    "現代粵語詞典": "GZ",
    "现代粤语词典": "GZ",
    "廣州話詞典（第2版）": "GZ",
    "广州话词典（第2版）": "GZ",
    "欽州粵拼": "QZ",
    "钦州粤拼": "QZ",
    "開平方言": "KP",
    "开平方言": "KP",
    "台山話英文字典": "TS",
    "台山话英文字典": "TS",
}


def get_dialect_name_for_dictionary(dict_id: str = None, dict_name: str = None, dialect_str: str = None) -> str:
    """
    Get dialect display name for a dictionary using region_code mapping.
    
    Args:
        dict_id: Dictionary ID (e.g., "gz-practical-classified")
        dict_name: Dictionary name (e.g., "實用廣州話分類詞典")
        dialect_str: Dialect string from API (fallback)
    
    Returns:
        Localized dialect display name
    """
    if dict_id and dict_id in DICT_ID_TO_REGION_CODE:
        region_code = DICT_ID_TO_REGION_CODE[dict_id]
        return DIALECT_NAME_MAP.get(region_code, region_code)
    if dict_name and dict_name in DICT_NAME_TO_REGION_CODE:
        region_code = DICT_NAME_TO_REGION_CODE[dict_name]
        return DIALECT_NAME_MAP.get(region_code, region_code)
    return dialect_str or ""


class EntryType(Enum):
    """詞條類型"""
    CHARACTER = "character"
    WORD = "word"
    PHRASE = "phrase"


class RefType(Enum):
    """參見類型"""
    WORD = "word"
    SECTION = "section"


class RegisterType(Enum):
    """語域類型"""
    COLLOQUIAL = "口語"
    WRITTEN = "書面"
    VULGAR = "粗俗"
    FORMAL = "文雅"
    NEUTRAL = "中性"


class PosLabel(Enum):
    """詞性標籤"""
    NOUN = "名词"
    VERB = "動詞"
    ADJECTIVE = "形容詞"
    ADVERB = "副詞"
    PRONOUN = "代詞"
    CLASSIFIER = "量詞"
    PREPOSITION = "介詞"
    CONJUNCTION = "連詞"
    PARTICLE = "助詞"
    INTERJECTION = "嘆詞"
    ONOMATOPOEIA = "象聲詞"
    MORPHEME = "語素"
    ABBREVIATION = "縮略語"


class SourceType(Enum):
    """資料來源類型"""
    PUBLISHED_BOOK = "published_book"
    COMMUNITY_CONTRIBUTED = "community_contributed"
    PUBLIC_DOMAIN = "public_domain"
    SCANNED_FROM_INTERNET = "scanned_from_internet"


@dataclass
class Dialect:
    """方言資料"""
    name: str
    region_code: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Dialect":
        return cls(
            name=data.get("name", ""),
            region_code=data.get("region_code")
        )


@dataclass
class Headword:
    """詞頭資料（處理異形詞、括號、推薦寫法）"""
    display: str
    search: str
    normalized: str
    is_placeholder: bool = False

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Headword":
        return cls(
            display=data.get("display", ""),
            search=data.get("search", ""),
            normalized=data.get("normalized", ""),
            is_placeholder=data.get("is_placeholder", False)
        )


@dataclass
class Phonetic:
    """標音資料"""
    original: Union[str, List[str]]
    jyutping: List[str]
    tone_sandhi: Optional[List[str]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Phonetic":
        return cls(
            original=data.get("original", ""),
            jyutping=data.get("jyutping", []),
            tone_sandhi=data.get("tone_sandhi")
        )


@dataclass
class Example:
    """例句/組詞"""
    text: str
    jyutping: Optional[str] = None
    translation: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Example":
        return cls(
            text=data.get("text", ""),
            jyutping=data.get("jyutping"),
            translation=data.get("translation")
        )


@dataclass
class SubSense:
    """子義項（用於 A) B) C) 等分類）"""
    label: str
    definition: str
    examples: Optional[List[Example]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SubSense":
        return cls(
            label=data.get("label", ""),
            definition=data.get("definition", ""),
            examples=[Example.from_dict(e) for e in data.get("examples", [])] if data.get("examples") else None
        )


@dataclass
class Sense:
    """釋義單元（支援多義項）"""
    definition: str
    label: Optional[str] = None
    examples: Optional[List[Example]] = None
    sub_senses: Optional[List[SubSense]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Sense":
        return cls(
            definition=data.get("definition", ""),
            label=data.get("label"),
            examples=[Example.from_dict(e) for e in data.get("examples", [])] if data.get("examples") else None,
            sub_senses=[SubSense.from_dict(s) for s in data.get("sub_senses", [])] if data.get("sub_senses") else None
        )


@dataclass
class Reference:
    """參見引用"""
    type: RefType
    target: str
    url: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Reference":
        return cls(
            type=RefType(data.get("type", "word")),
            target=data.get("target", ""),
            url=data.get("url")
        )


@dataclass
class LiteraryReference:
    """文獻引用（結構化）"""
    author: Optional[str] = None
    work: Optional[str] = None
    quote: Optional[str] = None
    source: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LiteraryReference":
        return cls(
            author=data.get("author"),
            work=data.get("work"),
            quote=data.get("quote"),
            source=data.get("source")
        )


@dataclass
class DictionaryMeta:
    """詞典特有資料"""
    category: Optional[str] = None
    subcategories: Optional[List[str]] = None
    pos: Optional[PosLabel] = None
    etymology: Optional[str] = None
    references: Optional[List[LiteraryReference]] = None
    first_recorded: Optional[str] = None
    usage: Optional[str] = None
    region: Optional[str] = None
    register: Optional[RegisterType] = None
    notes: Optional[str] = None
    # Allow extra fields
    extra: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DictionaryMeta":
        known_keys = {
            "category", "subcategories", "pos", "etymology", "references",
            "first_recorded", "usage", "region", "register", "notes"
        }
        extra = {k: v for k, v in data.items() if k not in known_keys}
        
        pos = None
        if data.get("pos"):
            try:
                pos = PosLabel(data["pos"])
            except ValueError:
                pass
        
        register = None
        if data.get("register"):
            try:
                register = RegisterType(data["register"])
            except ValueError:
                pass
        
        return cls(
            category=data.get("category"),
            subcategories=data.get("subcategories"),
            pos=pos,
            etymology=data.get("etymology"),
            references=[LiteraryReference.from_dict(r) for r in data.get("references", [])] if data.get("references") else None,
            first_recorded=data.get("first_recorded"),
            usage=data.get("usage"),
            region=data.get("region"),
            register=register,
            notes=data.get("notes"),
            extra=extra
        )


@dataclass
class DictionaryEntry:
    """詞典條目（核心資料結構）"""
    id: str
    source_book: str
    dialect: Dialect
    headword: Headword
    phonetic: Phonetic
    entry_type: EntryType
    senses: List[Sense]
    keywords: List[str]
    meta: DictionaryMeta
    source_id: Optional[str] = None
    refs: Optional[List[Reference]] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DictionaryEntry":
        entry_type = EntryType.CHARACTER  # default
        if data.get("entry_type"):
            try:
                entry_type = EntryType(data["entry_type"])
            except ValueError:
                pass
        
        return cls(
            id=data.get("id", ""),
            source_book=data.get("source_book", ""),
            source_id=data.get("source_id"),
            dialect=Dialect.from_dict(data.get("dialect", {})),
            headword=Headword.from_dict(data.get("headword", {})),
            phonetic=Phonetic.from_dict(data.get("phonetic", {})),
            entry_type=entry_type,
            senses=[Sense.from_dict(s) for s in data.get("senses", [])],
            refs=[Reference.from_dict(r) for r in data.get("refs", [])] if data.get("refs") else None,
            keywords=data.get("keywords", []),
            meta=DictionaryMeta.from_dict(data.get("meta", {})),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

    def to_dict(self) -> Dict[str, Any]:
        """轉換為字典格式，用於 JSON 序列化"""
        result = {
            "id": self.id,
            "source_book": self.source_book,
            "dialect": {"name": self.dialect.name},
            "headword": {
                "display": self.headword.display,
                "search": self.headword.search,
                "normalized": self.headword.normalized,
                "is_placeholder": self.headword.is_placeholder
            },
            "phonetic": {
                "original": self.phonetic.original,
                "jyutping": self.phonetic.jyutping
            },
            "entry_type": self.entry_type.value,
            "senses": [
                {
                    "definition": s.definition,
                    "label": s.label,
                    "examples": [{"text": e.text, "jyutping": e.jyutping, "translation": e.translation} for e in (s.examples or [])]
                }
                for s in self.senses
            ],
            "keywords": self.keywords,
            "meta": {}
        }
        if self.source_id:
            result["source_id"] = self.source_id
        if self.created_at:
            result["created_at"] = self.created_at
        if self.updated_at:
            result["updated_at"] = self.updated_at
        return result


@dataclass
class DictionaryInfo:
    """詞典資料（索引文件）"""
    name: Union[str, Dict[str, str]]
    dialect: str
    entries_count: int
    id: str = ""
    file: str = ""
    author: Optional[Union[str, Dict[str, str]]] = None
    publisher: Optional[Union[str, Dict[str, str]]] = None
    year: Optional[int] = None
    version: Optional[str] = None
    description: Optional[Union[str, Dict[str, str]]] = None
    source: Optional[SourceType] = None
    license: Optional[Union[str, Dict[str, str]]] = None
    license_url: Optional[str] = None
    usage_restriction: Optional[Union[str, Dict[str, str]]] = None
    attribution: Optional[Union[str, Dict[str, str]]] = None
    cover: Optional[str] = None
    chunked: Optional[bool] = None
    chunk_dir: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DictionaryInfo":
        source = None
        if data.get("source"):
            try:
                source = SourceType(data["source"])
            except ValueError:
                pass
        
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            dialect=data.get("dialect", ""),
            entries_count=data.get("entries_count", 0),
            file=data.get("file", ""),
            author=data.get("author"),
            publisher=data.get("publisher"),
            year=data.get("year"),
            version=data.get("version"),
            description=data.get("description"),
            source=source,
            license=data.get("license"),
            license_url=data.get("license_url"),
            usage_restriction=data.get("usage_restriction"),
            attribution=data.get("attribution"),
            cover=data.get("cover"),
            chunked=data.get("chunked"),
            chunk_dir=data.get("chunk_dir")
        )

    def get_localized_name(self, lang: str = "zh-Hans") -> str:
        """獲取指定語言的名稱"""
        if isinstance(self.name, dict):
            return self.name.get(lang, self.name.get("zh-Hans", self.id))
        return self.name

    def get_localized_description(self, lang: str = "zh-Hans") -> Optional[str]:
        """獲取指定語言的描述"""
        if self.description is None:
            return None
        if isinstance(self.description, dict):
            return self.description.get(lang, self.description.get("zh-Hans"))
        return self.description


@dataclass
class DictionaryIndex:
    """詞典索引"""
    dictionaries: List[DictionaryInfo]
    last_updated: str
    schema_version: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DictionaryIndex":
        return cls(
            dictionaries=[DictionaryInfo.from_dict(d) for d in data.get("dictionaries", [])],
            last_updated=data.get("last_updated", ""),
            schema_version=data.get("schema_version", "")
        )


@dataclass
class SearchResult:
    """搜索結果"""
    entry: DictionaryEntry
    score: float
    match_fields: Optional[List[str]] = None
    highlights: Optional[Dict[str, List[str]]] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SearchResult":
        return cls(
            entry=DictionaryEntry.from_dict(data.get("entry", data)),
            score=data.get("score", 0.0),
            match_fields=data.get("match_fields"),
            highlights=data.get("highlights")
        )


@dataclass
class SearchResponse:
    """搜索響應"""
    results: List[SearchResult]
    total: int
    query: str
    took: float  # milliseconds

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SearchResponse":
        return cls(
            results=[SearchResult.from_dict(r) for r in data.get("results", [])],
            total=data.get("total", 0),
            query=data.get("query", ""),
            took=data.get("took", 0.0)
        )
