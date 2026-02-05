"""
Arabic text normalization utilities.
NO LLM CALLS - Pure deterministic logic.

Handles normalization of Arabic text including:
- Alef variants (أ/إ/آ → ا)
- Taa marbuta (ة → ه)
- Alef maksura (ى → ي)
- Tashkeel (diacritics) removal
- Arabic-Indic to Western digit conversion
- Punctuation and whitespace normalization
"""
import re
import unicodedata
from typing import List, Dict, Tuple
from difflib import SequenceMatcher


class ArabicNormalizer:
    """Normalize Arabic text for matching."""
    
    # Tashkeel (diacritics) to remove
    TASHKEEL = [
        '\u064B',  # Fathatan
        '\u064C',  # Dammatan
        '\u064D',  # Kasratan
        '\u064E',  # Fatha
        '\u064F',  # Damma
        '\u0650',  # Kasra
        '\u0651',  # Shadda
        '\u0652',  # Sukun
        '\u0653',  # Maddah
    ]
    
    # Character normalization map
    NORMALIZE_MAP = {
        'أ': 'ا', 'إ': 'ا', 'آ': 'ا',  # Alef variants
        'ة': 'ه',                        # Taa marbuta -> Ha
        'ى': 'ي',                        # Alef maksura -> Ya
    }
    
    # Arabic-Indic digits to Western digits
    ARABIC_DIGITS = '٠١٢٣٤٥٦٧٨٩'
    WESTERN_DIGITS = '0123456789'
    
    @staticmethod
    def normalize(text: str) -> str:
        """
        Normalize Arabic text: remove tashkeel, normalize characters,
        convert digits, remove extra spaces/punctuation.
        
        Args:
            text: Arabic text to normalize
            
        Returns:
            Normalized text
        """
        if not text:
            return ""
        
        # Remove tashkeel
        for mark in ArabicNormalizer.TASHKEEL:
            text = text.replace(mark, '')
        
        # Normalize characters
        for old_char, new_char in ArabicNormalizer.NORMALIZE_MAP.items():
            text = text.replace(old_char, new_char)
        
        # Convert Arabic-Indic digits to Western
        trans_table = str.maketrans(ArabicNormalizer.ARABIC_DIGITS, 
                                     ArabicNormalizer.WESTERN_DIGITS)
        text = text.translate(trans_table)
        
        # Remove extra whitespace and punctuation
        text = re.sub(r'[^\w\s]', '', text, flags=re.UNICODE)
        text = ' '.join(text.split())
        
        return text.strip()
    
    @staticmethod
    def fuzzy_match(query: str, candidates: List[str], threshold: float = 0.6) -> List[Tuple[str, float]]:
        """
        Fuzzy match query against candidates using SequenceMatcher.
        
        Args:
            query: Normalized query string
            candidates: List of normalized candidate strings
            threshold: Minimum similarity score (0.0 to 1.0)
            
        Returns:
            List of (candidate, score) tuples, sorted by score descending
        """
        results = []
        query_norm = ArabicNormalizer.normalize(query)
        
        for candidate in candidates:
            candidate_norm = ArabicNormalizer.normalize(candidate)
            similarity = SequenceMatcher(None, query_norm, candidate_norm).ratio()
            if similarity >= threshold:
                results.append((candidate, similarity))
        
        # Sort by score descending
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:5]  # Top 5 matches


# Convenience functions for direct use
def normalize_arabic(text: str) -> str:
    """Convenience function for normalizing Arabic text."""
    return ArabicNormalizer.normalize(text)


def fuzzy_match_arabic(query: str, candidates: List[str], threshold: float = 0.6) -> List[Tuple[str, float]]:
    """Convenience function for fuzzy matching Arabic text."""
    return ArabicNormalizer.fuzzy_match(query, candidates, threshold)
