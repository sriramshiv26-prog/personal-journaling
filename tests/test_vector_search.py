"""Unit tests for Phase 3A: Vector Search & Semantic Query

Tests for VectorSearchEngine with local embeddings and FAISS index.
"""

import pytest
from pathlib import Path
from datetime import date, timedelta
import tempfile
import shutil

from src.vector_search import VectorSearchEngine


@pytest.fixture
def vault_with_documents():
    """Create vault with sample documents for testing"""
    tmpdir = tempfile.mkdtemp()
    vault_path = Path(tmpdir)

    # Create vault structure
    (vault_path / "00-Daily Notes").mkdir(parents=True, exist_ok=True)
    (vault_path / "03-Planning" / "Weekly").mkdir(parents=True, exist_ok=True)

    # Create daily notes with varied topics
    today = date.today()
    topics = [
        ("Productivity", "Today I focused on deep work and blocked out time for important tasks. Made great progress on the project."),
        ("Health", "Had a good workout this morning. Feeling energized. Need to improve sleep schedule."),
        ("Meetings", "Too many interruptions from meetings. Had 5 scheduled meetings today. Hard to focus on deep work."),
        ("Learning", "Started learning a new programming language. Found an excellent tutorial. Making good progress."),
        ("Relationships", "Had a great conversation with my team. Good collaboration on the upcoming feature."),
    ]

    for i, (theme, content) in enumerate(topics):
        note_date = today - timedelta(days=i)
        doc_content = f"""---
type: daily_note
date: {note_date}
tags:
  - {theme}
---

# Daily Note

{content}

## Reflection
Reflecting on today's activities.

## Next Steps
Planning for tomorrow.
"""
        filepath = vault_path / "00-Daily Notes" / f"{note_date}.md"
        filepath.write_text(doc_content)

    # Create weekly review
    weekly_content = """---
type: weekly_note
---

# Weekly Review

## What went well
- Made progress on learning goals
- Good team collaboration
- Productive deep work sessions

## Blockers
- Meeting overload interrupting flow
- Sleep schedule needs improvement

## Next week
Focus on protecting deep work time and improving sleep.
"""
    (vault_path / "03-Planning" / "Weekly" / "W21-2026 - Review.md").write_text(weekly_content)

    yield vault_path

    # Cleanup
    shutil.rmtree(tmpdir)


class TestVectorSearchEngineBasics:
    """Tests for basic vector search functionality"""

    def test_init(self, vault_with_documents):
        """Test VectorSearchEngine initialization"""
        engine = VectorSearchEngine(vault_with_documents)
        assert engine.vault_path == vault_with_documents
        assert engine.model is None  # Lazy-loaded
        assert engine.index is None

    def test_index_vault(self, vault_with_documents):
        """Test vault indexing"""
        engine = VectorSearchEngine(vault_with_documents)
        doc_count = engine.index_vault()

        assert doc_count > 0
        assert len(engine.documents) == doc_count
        assert len(engine.document_metadata) == doc_count
        assert engine.index is not None

    def test_index_vault_with_days_limit(self, vault_with_documents):
        """Test indexing with day limit"""
        engine = VectorSearchEngine(vault_with_documents)
        doc_count = engine.index_vault(days=2)

        # Should only index recent documents (+ weekly review has no date, so always included)
        assert doc_count > 0
        assert doc_count <= 4  # At most 3 days + 1 weekly review

    def test_search_returns_results(self, vault_with_documents):
        """Test that search returns relevant results"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        results = engine.search("productivity and deep work", top_k=3)

        assert len(results) > 0
        assert all("file" in r for r in results)
        assert all("similarity_score" in r for r in results)
        assert all(0 <= r["similarity_score"] <= 1 for r in results)

    def test_search_results_ranked(self, vault_with_documents):
        """Verify search results are ranked by similarity"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        results = engine.search("productivity", top_k=5)

        # Results should be ordered by similarity (descending)
        similarities = [r["similarity_score"] for r in results]
        assert similarities == sorted(similarities, reverse=True)

    def test_semantic_search_by_topic(self, vault_with_documents):
        """Test topic-based semantic search"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        health_results = engine.semantic_search_by_topic("health and exercise", top_k=3)
        meeting_results = engine.semantic_search_by_topic("meetings and interruptions", top_k=3)

        assert len(health_results) > 0
        assert len(meeting_results) > 0


class TestVectorSearchDocumentMetadata:
    """Tests for document metadata handling"""

    def test_metadata_extraction(self, vault_with_documents):
        """Verify document metadata is correctly extracted"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        # Check that metadata contains expected fields
        for meta in engine.document_metadata:
            assert "type" in meta
            assert "file" in meta
            assert meta["type"] in ["daily_note", "weekly_review"]

    def test_date_parsing(self, vault_with_documents):
        """Verify dates are correctly parsed in metadata"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        daily_note_metas = [m for m in engine.document_metadata if m["type"] == "daily_note"]
        for meta in daily_note_metas:
            assert "date" in meta
            # Should be valid ISO format date
            date.fromisoformat(meta["date"])

    def test_find_entries_by_date_range(self, vault_with_documents):
        """Test filtering documents by date range"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        today = date.today()
        start_date = today - timedelta(days=2)
        end_date = today

        results = engine.find_entries_by_date_range(start_date, end_date)

        assert len(results) >= 0
        # All results should be within date range
        for result in results:
            if "date" in result:
                entry_date = date.fromisoformat(result["date"])
                assert start_date <= entry_date <= end_date


class TestVectorSearchRelatedEntries:
    """Tests for finding related entries"""

    def test_get_related_entries(self, vault_with_documents):
        """Test finding entries related to a specific entry"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        today = date.today()
        reference_file = f"{today}.md"

        if reference_file in [m.get("file") for m in engine.document_metadata]:
            related = engine.get_related_entries(reference_file, top_k=3)

            # Should return related entries (not including the reference)
            assert isinstance(related, list)
            # Related entries should not include reference
            assert not any(r.get("file") == reference_file for r in related)

    def test_related_entries_empty_for_missing_file(self, vault_with_documents):
        """Test handling of missing reference entry"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        related = engine.get_related_entries("nonexistent.md")

        assert related == []


class TestVectorSearchCaching:
    """Tests for index caching"""

    def test_cache_save_and_load(self, vault_with_documents):
        """Test that index is cached and can be loaded"""
        engine = VectorSearchEngine(vault_with_documents)
        doc_count_1 = engine.index_vault()

        # Create new engine and load from cache
        engine2 = VectorSearchEngine(vault_with_documents)
        doc_count_2 = engine2.index_vault()  # Should load from cache

        assert doc_count_1 == doc_count_2
        assert len(engine2.documents) == doc_count_1

    def test_cache_invalidation(self, vault_with_documents):
        """Test that cache can be cleared"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        cache_dir = vault_with_documents / ".vector_index"
        assert cache_dir.exists()

        engine.clear_cache()
        assert not cache_dir.exists()

    def test_rebuild_index(self, vault_with_documents):
        """Test rebuilding index ignores cache"""
        engine = VectorSearchEngine(vault_with_documents)
        count1 = engine.index_vault()

        # Add new document
        today = date.today()
        new_date = today - timedelta(days=10)
        new_content = f"""---
type: daily_note
date: {new_date}
---

New document with different content about testing.
"""
        (vault_with_documents / "00-Daily Notes" / f"{new_date}.md").write_text(new_content)

        # Rebuild should pick up new document
        engine2 = VectorSearchEngine(vault_with_documents)
        count2 = engine2.index_vault(rebuild=True)

        assert count2 > count1


class TestVectorSearchPerformance:
    """Tests for search performance"""

    def test_search_speed(self, vault_with_documents):
        """Verify search completes quickly"""
        import time

        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        start = time.time()
        results = engine.search("productivity", top_k=5)
        elapsed = time.time() - start

        # Search should complete in under 1 second
        assert elapsed < 1.0
        assert len(results) > 0

    def test_indexing_speed(self, vault_with_documents):
        """Verify indexing completes reasonably"""
        import time

        engine = VectorSearchEngine(vault_with_documents)

        start = time.time()
        doc_count = engine.index_vault(rebuild=True)
        elapsed = time.time() - start

        # Indexing should complete in under 10 seconds
        assert elapsed < 10.0
        assert doc_count > 0


class TestVectorSearchEdgeCases:
    """Tests for edge cases and error handling"""

    def test_empty_vault(self):
        """Test handling of empty vault"""
        tmpdir = tempfile.mkdtemp()
        vault_path = Path(tmpdir)
        (vault_path / "00-Daily Notes").mkdir(parents=True, exist_ok=True)

        engine = VectorSearchEngine(vault_path)
        doc_count = engine.index_vault()

        assert doc_count == 0

        shutil.rmtree(tmpdir)

    def test_search_before_index(self, vault_with_documents):
        """Test that search fails gracefully before indexing"""
        engine = VectorSearchEngine(vault_with_documents)

        with pytest.raises(ValueError):
            engine.search("test query")

    def test_top_k_limit(self, vault_with_documents):
        """Test top_k parameter limits results"""
        engine = VectorSearchEngine(vault_with_documents)
        engine.index_vault()

        results_3 = engine.search("work", top_k=3)
        results_1 = engine.search("work", top_k=1)

        assert len(results_3) <= 3
        assert len(results_1) <= 1
