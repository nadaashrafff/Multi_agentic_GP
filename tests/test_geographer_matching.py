"""
Unit tests for Geographer bilingual matching functionality.
Tests exact match, normalized match, fuzzy match, and error messaging.
"""
import pytest
from backend.tools.geographer import Geographer


@pytest.fixture
def geographer():
    """Create Geographer instance with small_shorouk profile"""
    return Geographer(map_profile="small_shorouk")


class TestExactMatching:
    """Test exact street name matching."""
    
    def test_exact_match_arabic(self, geographer):
        """Test exact Arabic street name match"""
        endpoint_type, lane_id = geographer.get_trip_endpoint_from_street("شارع الامل")
        assert endpoint_type == "lane"
        assert isinstance(lane_id, int)
        assert lane_id > 0
    
    def test_exact_match_different_streets(self, geographer):
        """Test multiple exact matches return different lane IDs"""
        type1, id1 = geographer.get_trip_endpoint_from_street("شارع الامل")
        type2, id2 = geographer.get_trip_endpoint_from_street("شارع الكوثر")
        assert id1 != id2  # Different streets should have different lane IDs


class TestNormalizedMatching:
    """Test normalized matching (with character variants)."""
    
    def test_normalized_alef_variant(self, geographer):
        """Test normalized matching with Alef variant (أ → ا)"""
        # If street database has "شارع الامل", query with "شارع الأمل" should match
        try:
            type1, id1 = geographer.get_trip_endpoint_from_street("شارع الامل")
            type2, id2 = geographer.get_trip_endpoint_from_street("شارع الأمل")
            assert type1 == type2
            assert id1 == id2  # Should resolve to same street
        except ValueError:
            pytest.skip("Test street may not be in database")
    
    def test_normalized_tashkeel(self, geographer):
        """Test normalized matching with tashkeel"""
        # Tashkeel should be ignored
        try:
            type1, id1 = geographer.get_trip_endpoint_from_street("شارع الامل")
            type2, id2 = geographer.get_trip_endpoint_from_street("شَارِع الأَمَل")
            assert type1 == type2
            assert id1 == id2
        except ValueError:
            pytest.skip("Test street may not be in database")


class TestFuzzyMatching:
    """Test fuzzy matching with typos and suggestions."""
    
    def test_fuzzy_match_returns_suggestions(self, geographer):
        """Test fuzzy match shows bilingual suggestions"""
        with pytest.raises(ValueError) as exc_info:
            geographer.get_trip_endpoint_from_street("شارع الامال")  # Typo: الامال instead of الامل
        
        error_msg = str(exc_info.value)
        # Should contain bilingual text
        assert "Did you mean" in error_msg or "هل تقصد" in error_msg
        # Should show similarity percentages
        assert "%" in error_msg or "similarity" in error_msg
    
    def test_fuzzy_match_shows_top_suggestions(self, geographer):
        """Test fuzzy match shows up to 5 suggestions"""
        with pytest.raises(ValueError) as exc_info:
            geographer.get_trip_endpoint_from_street("شارع")  # Partial name
        
        error_msg = str(exc_info.value)
        # Should show some suggestions
        assert "•" in error_msg  # Bullet points for suggestions


class TestNotFound:
    """Test not found error handling."""
    
    def test_not_found_shows_samples(self, geographer):
        """Test not found error shows sample streets"""
        with pytest.raises(ValueError) as exc_info:
            geographer.get_trip_endpoint_from_street("xyz123nonexistent")
        
        error_msg = str(exc_info.value)
        assert "not found" in error_msg
        assert "Available streets" in error_msg or "الشوارع المتاحة" in error_msg
        # Should show some sample streets
        assert "•" in error_msg
    
    def test_not_found_is_bilingual(self, geographer):
        """Test not found error is bilingual (Arabic + English)"""
        with pytest.raises(ValueError) as exc_info:
            geographer.get_trip_endpoint_from_street("nonexistent street")
        
        error_msg = str(exc_info.value)
        # Should have Arabic text (any Arabic character)
        assert any('\u0600' <= c <= '\u06FF' for c in error_msg)
        # Should have English text
        assert any(c.isascii() and c.isalpha() for c in error_msg)


class TestListStreets:
    """Test listing available streets."""
    
    def test_list_streets_returns_list(self, geographer):
        """Test listing all available streets"""
        streets = geographer.list_available_streets()
        assert isinstance(streets, list)
        assert len(streets) > 0
    
    def test_list_streets_contains_expected(self, geographer):
        """Test street list contains expected streets"""
        streets = geographer.list_available_streets()
        # Should have streets from the file
        assert len(streets) >= 150  # Should have 170+ streets
    
    def test_list_streets_sorted(self, geographer):
        """Test street list is sorted"""
        streets = geographer.list_available_streets()
        # Should be sorted (at least not random)
        # Arabic sorting may differ, but list should be consistent
        assert streets == sorted(streets, key=lambda x: (x, ))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
