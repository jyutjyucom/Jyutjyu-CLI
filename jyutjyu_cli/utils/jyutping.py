"""
Jyutping (Cantonese Romanization) utilities.
"""

import re
from typing import List, Tuple, Optional


JYUTPING_INITIALS = set('bcdfghjklmnpqrstvwxyz')
JYUTPING_FINALS = set('aa aai aau aam aan aang aap aat aak ai au am an ang ap at ak e ei eu em eng ep ek i iu im in ing ip it ik o oi ou on ong ot ok u ui un ung ut uk yu yun yut oe oet oeng oek'.split())
JYUTPING_TONES = set('123456')

JYUTPING_PATTERN = re.compile(
    r'([bcdfghjklmnpqrstvwxyz]*)([aeiouy]+[aeiouymngptk]*)([1-6]?)',
    re.IGNORECASE
)


def normalize_jyutping(jp: str) -> str:
    """
    Normalize jyutping string.
    
    - Lowercase
    - Remove extra spaces
    - Ensure tone numbers are present
    
    Args:
        jp: Jyutping string
    
    Returns:
        Normalized jyutping
    """
    jp = jp.lower().strip()
    jp = re.sub(r'\s+', ' ', jp)
    return jp


def parse_jyutping(jp: str) -> List[Tuple[str, str, str]]:
    """
    Parse jyutping string into (initial, final, tone) tuples.
    
    Args:
        jp: Jyutping string
    
    Returns:
        List of (initial, final, tone) tuples
    """
    jp = normalize_jyutping(jp)
    syllables = jp.split()
    
    results = []
    for syllable in syllables:
        match = JYUTPING_PATTERN.fullmatch(syllable)
        if match:
            initial = match.group(1)
            final = match.group(2)
            tone = match.group(3) or ''
            results.append((initial, final, tone))
    
    return results


def compare_jyutping(jp1: str, jp2: str, ignore_tone: bool = True) -> bool:
    """
    Compare two jyutping strings.
    
    Args:
        jp1: First jyutping
        jp2: Second jyutping
        ignore_tone: Whether to ignore tone numbers
    
    Returns:
        True if they match
    """
    jp1 = normalize_jyutping(jp1)
    jp2 = normalize_jyutping(jp2)
    
    if ignore_tone:
        jp1 = re.sub(r'[1-6]', '', jp1)
        jp2 = re.sub(r'[1-6]', '', jp2)
    
    return jp1 == jp2


def get_jyutping_initial(jp: str) -> str:
    """
    Get the initial letter of jyutping syllable.
    
    Args:
        jp: Jyutping string
    
    Returns:
        Initial letter (a-z) or empty string
    """
    jp = normalize_jyutping(jp)
    if not jp:
        return ''
    
    first_char = jp[0]
    if first_char in JYUTPING_INITIALS:
        return first_char
    
    return ''


def is_valid_jyutping(jp: str) -> bool:
    """
    Check if string looks like valid jyutping.
    
    Args:
        jp: String to check
    
    Returns:
        True if it looks like jyutping
    """
    jp = normalize_jyutping(jp)
    
    if not jp:
        return False
    
    for char in jp.replace(' ', ''):
        if char not in JYUTPING_INITIALS and char not in 'aeiouy123456mngptk':
            return False
    
    return bool(re.match(r'^[a-z]+[1-6]?(\s+[a-z]+[1-6]?)*$', jp))


def strip_tones(jp: str) -> str:
    """Remove tone numbers from jyutping."""
    return re.sub(r'[1-6]', '', normalize_jyutping(jp))


def get_tone(jp: str) -> Optional[int]:
    """
    Extract tone number from a single jyutping syllable.
    
    Args:
        jp: Single jyutping syllable
    
    Returns:
        Tone number (1-6) or None
    """
    jp = normalize_jyutping(jp)
    match = re.search(r'([1-6])$', jp)
    if match:
        return int(match.group(1))
    return None
