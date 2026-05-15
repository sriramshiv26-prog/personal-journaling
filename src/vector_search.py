"""Phase 3A: Vector Search & Semantic Query

Local semantic search using sentence-transformers + FAISS.
Enables "find journal entries about X topic" across entire vault.
Zero cloud costs, runs on CPU.
"""

import logging
from pathlib import Path
from datetime import date, timedelta
from typing import List, Dict, Tuple, Optional
import json

logger = logging.getLogger(__name__)


class VectorSearchEngine:
    """Local semantic search using embeddings and FAISS vector index"""

    def __init__(self, vault_path: Path, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize vector search engine

        Args:
            vault_path: Path to Obsidian vault
            model_name: Sentence-transformers model to use
        """
        self.vault_path = Path(vault_path)
        self.model_name = model_name
        self.model = None
        self.index = None
        self.documents = []
        self.document_metadata = []
        self.index_path = vault_path / ".vector_index"

        logger.info(f"Initialized VectorSearchEngine with model: {model_name}")

    def _load_model(self):
        """Lazy-load sentence-transformers model"""
        if self.model is not None:
            return

        try:
            from sentence_transformers import SentenceTransformer

            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Model loaded successfully")
        except ImportError:
            raise ImportError(
                "sentence-transformers required for vector search. "
                "Install with: pip install sentence-transformers"
            )

    def _load_faiss(self):
        """Lazy-load FAISS"""
        if self.index is not None:
            return

        try:
            import faiss

            return faiss
        except ImportError:
            raise ImportError(
                "faiss-cpu required for vector search. "
                "Install with: pip install faiss-cpu"
            )

    def index_vault(self, days: int = None, rebuild: bool = False) -> int:
        """
        Index all vault entries with embeddings

        Args:
            days: Optional limit to last N days (None = all entries)
            rebuild: Force rebuild index even if cached

        Returns:
            Number of documents indexed
        """
        # Check for cached index
        if not rebuild and self._load_cached_index():
            logger.info(f"Loaded cached index with {len(self.documents)} documents")
            return len(self.documents)

        self._load_model()
        faiss = self._load_faiss()

        # Collect all journal entries
        self.documents = []
        self.document_metadata = []

        cutoff_date = None
        if days:
            cutoff_date = date.today() - timedelta(days=days)

        # Index daily notes
        daily_folder = self.vault_path / "00-Daily Notes"
        if daily_folder.exists():
            for note_file in sorted(daily_folder.glob("*.md"), reverse=True):
                try:
                    file_date = date.fromisoformat(note_file.stem)
                    if cutoff_date and file_date < cutoff_date:
                        continue

                    content = note_file.read_text(encoding='utf-8')
                    # Extract main content (skip YAML frontmatter)
                    if "---" in content:
                        _, content = content.split("---", 2)[1:] if content.count("---") >= 2 else ("", content)

                    if content.strip():
                        self.documents.append(content[:1000])  # Limit to 1000 chars per doc
                        self.document_metadata.append({
                            "type": "daily_note",
                            "date": file_date.isoformat(),
                            "file": note_file.name,
                        })
                except Exception as e:
                    logger.warning(f"Error indexing {note_file}: {e}")

        # Index weekly reviews
        weekly_folder = self.vault_path / "03-Planning" / "Weekly"
        if weekly_folder.exists():
            for review_file in sorted(weekly_folder.glob("*.md"), reverse=True):
                try:
                    content = review_file.read_text(encoding='utf-8')
                    if "---" in content:
                        _, content = content.split("---", 2)[1:] if content.count("---") >= 2 else ("", content)

                    if content.strip():
                        self.documents.append(content[:1000])
                        self.document_metadata.append({
                            "type": "weekly_review",
                            "file": review_file.name,
                        })
                except Exception as e:
                    logger.warning(f"Error indexing {review_file}: {e}")

        if not self.documents:
            logger.warning("No documents found to index")
            return 0

        # Generate embeddings
        logger.info(f"Generating embeddings for {len(self.documents)} documents...")
        embeddings = self.model.encode(self.documents, show_progress_bar=False)

        # Build FAISS index
        import numpy as np

        embeddings_array = np.array(embeddings).astype("float32")
        self.index = faiss.IndexFlatL2(embeddings_array.shape[1])
        self.index.add(embeddings_array)

        logger.info(f"Indexed {len(self.documents)} documents")

        # Cache index
        self._save_cached_index()

        return len(self.documents)

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search vault for documents similar to query

        Args:
            query: Search query (natural language)
            top_k: Number of results to return

        Returns:
            List of {file, type, date, similarity_score, preview}
        """
        if self.model is None or self.index is None:
            raise ValueError("Index not initialized. Call index_vault() first.")

        self._load_model()

        # Embed query
        query_embedding = self.model.encode([query], show_progress_bar=False)[0]

        # Search index
        import numpy as np

        query_array = np.array([query_embedding]).astype("float32")
        distances, indices = self.index.search(query_array, top_k)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                metadata = self.document_metadata[idx].copy()
                metadata["similarity_score"] = 1 / (1 + float(dist))  # Convert distance to similarity
                metadata["preview"] = self.documents[idx][:200] + "..."
                results.append(metadata)

        logger.info(f"Search for '{query}' returned {len(results)} results")
        return results

    def semantic_search_by_topic(self, topic: str, top_k: int = 10) -> List[Dict]:
        """
        Find all entries about a specific topic

        Args:
            topic: Topic to search for (e.g., "productivity", "health", "meetings")
            top_k: Number of results

        Returns:
            List of matching documents with scores
        """
        return self.search(topic, top_k=top_k)

    def find_entries_by_date_range(self, start_date: date, end_date: date) -> List[Dict]:
        """
        Find entries within date range (used after semantic search for filtering)

        Args:
            start_date: Start date
            end_date: End date

        Returns:
            List of documents in range
        """
        results = []
        for doc, metadata in zip(self.documents, self.document_metadata):
            if "date" in metadata:
                try:
                    doc_date = date.fromisoformat(metadata["date"])
                    if start_date <= doc_date <= end_date:
                        results.append(metadata)
                except ValueError:
                    continue

        return results

    def get_related_entries(self, entry_file: str, top_k: int = 5) -> List[Dict]:
        """
        Find entries related to a specific entry

        Args:
            entry_file: Filename of reference entry
            top_k: Number of related entries to return

        Returns:
            List of related documents
        """
        # Find the reference entry
        reference_idx = None
        for idx, metadata in enumerate(self.document_metadata):
            if metadata.get("file") == entry_file:
                reference_idx = idx
                break

        if reference_idx is None:
            logger.warning(f"Entry {entry_file} not found in index")
            return []

        # Search using the reference document
        reference_content = self.documents[reference_idx]
        results = self.search(reference_content, top_k=top_k + 1)

        # Filter out the reference entry itself
        results = [r for r in results if r.get("file") != entry_file][:top_k]

        logger.info(f"Found {len(results)} entries related to {entry_file}")
        return results

    def _save_cached_index(self) -> None:
        """Cache index to disk for faster loading"""
        try:
            cache_dir = self.index_path
            cache_dir.mkdir(parents=True, exist_ok=True)

            # Save FAISS index
            import faiss

            faiss.write_index(self.index, str(cache_dir / "index.faiss"))

            # Save metadata and documents as JSON
            with open(cache_dir / "cache.json", "w") as f:
                json.dump({
                    "documents": self.documents,
                    "metadata": self.document_metadata,
                }, f)

            logger.info(f"Cached index to {cache_dir}")
        except Exception as e:
            logger.warning(f"Failed to cache index: {e}")

    def _load_cached_index(self) -> bool:
        """Load cached index from disk"""
        try:
            cache_dir = self.index_path
            if not (cache_dir / "index.faiss").exists():
                return False

            import faiss

            self._load_model()

            # Load FAISS index
            self.index = faiss.read_index(str(cache_dir / "index.faiss"))

            # Load metadata and documents from JSON
            with open(cache_dir / "cache.json") as f:
                cache_data = json.load(f)
                self.documents = cache_data.get("documents", [])
                self.document_metadata = cache_data.get("metadata", [])

            logger.info(f"Loaded cached index with {len(self.documents)} documents")
            return True
        except Exception as e:
            logger.warning(f"Failed to load cached index: {e}")
            return False

    def clear_cache(self) -> None:
        """Clear cached index"""
        import shutil

        try:
            cache_dir = self.index_path
            if cache_dir.exists():
                shutil.rmtree(cache_dir)
                logger.info("Cleared vector index cache")
        except Exception as e:
            logger.warning(f"Failed to clear cache: {e}")
