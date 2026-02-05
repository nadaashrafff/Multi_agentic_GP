"""
Unit tests for Arabic normalization functionality.
Tests all normalization rules: Alef variants, Taa marbuta, Alef maksura,
tashkeel removal, digit conversion, and punctuation/whitespace normalization.
"""
import pytest
from backend.utils.arabic_normalizer import ArabicNormalizer


class TestArabicNormalization:
    """Test suite for Arabic text normalization."""
    
    def test_normalize_alef_variants(self):
        """Test Alef normalization (أ/إ/آ → ا)"""
        assert ArabicNormalizer.normalize("أحمد") == "احمد"
        assert ArabicNormalizer.normalize("إسلام") == "اسلام"
        assert ArabicNormalizer.normalize("آمال") == "امال"
        assert ArabicNormalizer.normalize("شارع الأمل") == "شارع الامل"
    
    def test_normalize_taa_marbuta(self):
        """Test Taa Marbuta normalization (ة → ه)"""
        assert ArabicNormalizer.normalize("مدرسة") == "مدرسه"
        assert ArabicNormalizer.normalize("جامعة") == "جامعه"
        assert ArabicNormalizer.normalize("شارع الجامعة") == "شارع الجامعه"
    
    def test_normalize_alef_maksura(self):
        """Test Alef Maksura normalization (ى → ي)"""
        assert ArabicNormalizer.normalize("موسى") == "موسي"
        assert ArabicNormalizer.normalize("على") == "علي"
        assert ArabicNormalizer.normalize("مستشفى") == "مستشفي"
    
    def test_remove_tashkeel(self):
        """Test tashkeel (diacritics) removal"""
        assert ArabicNormalizer.normalize("مُحَمَّد") == "محمد"
        assert ArabicNormalizer.normalize("الْقَاهِرَة") == "القاهره"  # Note: also ة→ه
        assert ArabicNormalizer.normalize("شَارِع") == "شارع"
    
    def test_normalize_digits(self):
        """Test Arabic-Indic to Western digit conversion"""
        assert ArabicNormalizer.normalize("شارع ٢٣") == "شارع 23"
        assert ArabicNormalizer.normalize("٠١٢٣٤٥٦٧٨٩") == "0123456789"
        assert ArabicNormalizer.normalize("رقم ١٢٣") == "رقم 123"
    
    def test_remove_punctuation(self):
        """Test punctuation removal"""
        assert ArabicNormalizer.normalize("شارع،الامل") == "شارع الامل"
        assert ArabicNormalizer.normalize("شارع:الكوثر") == "شارع الكوثر"
        assert ArabicNormalizer.normalize("شارع.الرياض") == "شارع الرياض"
    
    def test_normalize_whitespace(self):
        """Test whitespace normalization"""
        assert ArabicNormalizer.normalize("شارع  الامل") == "شارع الامل"
        assert ArabicNormalizer.normalize("  شارع الكوثر  ") == "شارع الكوثر"
        assert ArabicNormalizer.normalize("شارع\\tالامل") == "شارع الامل"
    
    def test_combined_normalization(self):
        """Test combination of multiple normalizations"""
        # Alef variant + Taa marbuta + digits
        assert ArabicNormalizer.normalize("شارع الجامعة رقم ٢٣") == "شارع الجامعه رقم 23"
        
        # Tashkeel + punctuation + whitespace
        assert ArabicNormalizer.normalize("شَارِع  الأَمَل،") == "شارع الامل"
    
    def test_empty_string(self):
        """Test empty string handling"""
        assert ArabicNormalizer.normalize("") == ""
        assert ArabicNormalizer.normalize(None) == ""
    
    def test_english_text_unchanged(self):
        """Test English text remains mostly unchanged"""
        # Punctuation and extra spaces will be removed
        assert ArabicNormalizer.normalize("street 23") == "street 23"


class TestFuzzyMatching:
    """Test suite for fuzzy matching functionality."""
    
    def test_fuzzy_match_exact(self):
        """Test fuzzy match with exact matches"""
        candidates = ["شارع الامل", "شارع الاشجار", "شارع الاكاديميه"]
        results = ArabicNormalizer.fuzzy_match("شارع الامل", candidates, threshold=0.6)
        assert len(results) > 0
        assert results[0][0] == "شارع الامل"
        assert results[0][1] == 1.0  # 100% similarity
    
    def test_fuzzy_match_typo(self):
        """Test fuzzy match with typos"""
        candidates = ["شارع الامل", "شارع الاشجار", "شارع الكوثر"]
        results = ArabicNormalizer.fuzzy_match("شارع الامال", candidates, threshold=0.6)
        assert len(results) > 0
        assert results[0][0] == "شارع الامل"  # Closest match
        assert results[0][1] > 0.8  # High similarity
    
    def test_fuzzy_match_threshold(self):
        """Test fuzzy match threshold filtering"""
        candidates = ["شارع الامل", "street xyz", "طريق"]
        results = ArabicNormalizer.fuzzy_match("شارع الامل", candidates, threshold=0.9)
        # Only exact match should pass high threshold
        assert len(results) <= 2
        assert results[0][1] >= 0.9
    
    def test_fuzzy_match_top_5(self):
        """Test fuzzy match returns max 5 results"""
        candidates = [f"شارع {i}" for i in range(20)]
        candidates.append("شارع الامل")
        results = ArabicNormalizer.fuzzy_match("شارع", candidates, threshold=0.5)
        assert len(results) <= 5
    
    def test_fuzzy_match_sorted(self):
        """Test fuzzy match results are sorted by similarity"""
        candidates = ["street", "شارع الامل", "شارع الام", "xyz"]
        results = ArabicNormalizer.fuzzy_match("شارع الامال", candidates, threshold=0.5)
        # Results should be in descending order of similarity
        for i in range(len(results) - 1):
            assert results[i][1] >= results[i+1][1]
    
    def test_fuzzy_match_no_matches(self):
        """Test fuzzy match with no matches above threshold"""
        candidates = ["طريق السادات", "ميدان رمسيس", "شارع الهرم"]
        results = ArabicNormalizer.fuzzy_match("xyz 123", candidates, threshold=0.8)
        assert len(results) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
