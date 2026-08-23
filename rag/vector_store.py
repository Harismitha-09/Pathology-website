"""
ApexPath Diagnostics - Vector Database & Embedding Store (FAISS + NumPy)
Stores chunk embeddings and provides low-latency cosine similarity vector retrieval.
"""

import os
import json
import math
import re
from typing import List, Dict, Any, Tuple
import numpy as np

# Try importing faiss, fallback gracefully if any platform issue
try:
    import faiss
    HAS_FAISS = True
except ImportError:
    HAS_FAISS = False

class DenseEmbeddingVectorizer:
    """
    High-dimensional subword & term-frequency embedding engine with L2 normalization.
    Produces robust dense vectors (dimension = 512) for semantic retrieval.
    """
    def __init__(self, dimension: int = 512):
        self.dim = dimension
        self.idf_cache = {}
        self.total_docs = 0

    def fit_idf(self, corpus: List[str]):
        """Compute Inverse Document Frequency across corpus."""
        self.total_docs = len(corpus)
        df_counts = {}
        for doc in corpus:
            tokens = set(self._tokenize(doc))
            for t in tokens:
                df_counts[t] = df_counts.get(t, 0) + 1

        self.idf_cache = {
            t: math.log((self.total_docs + 1.0) / (count + 1.0)) + 1.0
            for t, count in df_counts.items()
        }

    def _tokenize(self, text: str) -> List[str]:
        cleaned = text.lower()
        words = re.findall(r'\b[a-z0-9\-\+\%\/]{2,}\b', cleaned)
        # Add character 3-grams for biological terms and abbreviations (e.g. cbc, wbc, alt, sgot)
        ngrams = []
        for w in words:
            if len(w) >= 3:
                for i in range(len(w) - 2):
                    ngrams.append(w[i:i+3])
        return words + ngrams

    def _hash_token(self, token: str) -> int:
        h = 2166136261
        for char in token:
            h = (h ^ ord(char)) * 16777619
        return abs(h) % self.dim

    def encode(self, text: str) -> np.ndarray:
        """Generate L2 normalized 512-dim embedding vector for text."""
        vec = np.zeros(self.dim, dtype=np.float32)
        tokens = self._tokenize(text)
        if not tokens:
            return vec

        for t in tokens:
            idx = self._hash_token(t)
            weight = self.idf_cache.get(t, 1.0)
            vec[idx] += weight

        # L2 normalization so dot product = cosine similarity
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec

    def encode_batch(self, texts: List[str]) -> np.ndarray:
        matrix = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            matrix[i] = self.encode(t)
        return matrix


class VectorStore:
    def __init__(self, cache_dir: str):
        self.cache_dir = cache_dir
        os.makedirs(self.cache_dir, exist_ok=True)
        self.index_file = os.path.join(self.cache_dir, "faiss_index.bin")
        self.meta_file = os.path.join(self.cache_dir, "chunks_metadata.json")

        self.dimension = 512
        self.vectorizer = DenseEmbeddingVectorizer(dimension=self.dimension)
        self.chunks: List[Dict[str, Any]] = []
        self.embeddings: np.ndarray = np.empty((0, self.dimension), dtype=np.float32)
        self.faiss_index = None

        self._initialize_index()
        self.load_from_disk()

    def _initialize_index(self):
        if HAS_FAISS:
            # Inner Product on L2 normalized vectors = Cosine Similarity
            self.faiss_index = faiss.IndexFlatIP(self.dimension)
        else:
            self.faiss_index = None

    def build_index(self, chunks: List[Dict[str, Any]]):
        """Index a collection of text chunks into FAISS vector store."""
        if not chunks:
            self.chunks = []
            self.embeddings = np.empty((0, self.dimension), dtype=np.float32)
            self._initialize_index()
            self.save_to_disk()
            return

        self.chunks = chunks
        corpus_texts = [c["text"] for c in chunks]

        # Fit IDF weights on corpus
        self.vectorizer.fit_idf(corpus_texts)

        # Generate dense embeddings
        self.embeddings = self.vectorizer.encode_batch(corpus_texts)

        # Build FAISS index
        self._initialize_index()
        if HAS_FAISS and self.faiss_index is not None:
            self.faiss_index.add(self.embeddings)

        self.save_to_disk()

    def add_chunks(self, new_chunks: List[Dict[str, Any]]):
        """Add new chunks to the vector database."""
        if not new_chunks:
            return
        all_chunks = self.chunks + new_chunks
        self.build_index(all_chunks)

    def search(self, query: str, top_k: int = 3, threshold: float = 0.05) -> List[Dict[str, Any]]:
        """
        Search for top_k most relevant chunks using vector cosine similarity.
        Returns list of matching chunks with similarity scores.
        """
        if not self.chunks or len(self.chunks) == 0:
            return []

        query_vec = self.vectorizer.encode(query).reshape(1, -1)

        results = []

        if HAS_FAISS and self.faiss_index is not None and self.faiss_index.ntotal > 0:
            k = min(top_k, len(self.chunks))
            distances, indices = self.faiss_index.search(query_vec, k)

            for score, idx in zip(distances[0], indices[0]):
                if idx >= 0 and idx < len(self.chunks):
                    # For L2 normalized vectors with Inner Product, score is cosine similarity
                    sim_score = float(score)
                    if sim_score >= threshold:
                        chunk = dict(self.chunks[idx])
                        chunk["similarity"] = round(sim_score, 4)
                        results.append(chunk)
        else:
            # Fallback to NumPy matrix multiplication for cosine similarity
            scores = np.dot(self.embeddings, query_vec.T).flatten()
            top_indices = np.argsort(scores)[::-1][:top_k]

            for idx in top_indices:
                sim_score = float(scores[idx])
                if sim_score >= threshold:
                    chunk = dict(self.chunks[idx])
                    chunk["similarity"] = round(sim_score, 4)
                    results.append(chunk)

        return results

    def save_to_disk(self):
        """Persist chunks and index to disk."""
        try:
            with open(self.meta_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "chunks": self.chunks,
                    "idf_cache": self.vectorizer.idf_cache,
                    "total_docs": self.vectorizer.total_docs
                }, f, indent=2)

            if HAS_FAISS and self.faiss_index is not None and self.faiss_index.ntotal > 0:
                faiss.write_index(self.faiss_index, self.index_file)
        except Exception as e:
            print(f"Warning: Failed to persist vector store: {e}")

    def load_from_disk(self) -> bool:
        """Load chunks and index from disk if available."""
        if not os.path.exists(self.meta_file):
            return False

        try:
            with open(self.meta_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.chunks = data.get("chunks", [])
                self.vectorizer.idf_cache = data.get("idf_cache", {})
                self.vectorizer.total_docs = data.get("total_docs", 0)

            if HAS_FAISS and os.path.exists(self.index_file):
                self.faiss_index = faiss.read_index(self.index_file)
            elif len(self.chunks) > 0:
                # Rebuild embeddings in memory
                corpus_texts = [c["text"] for c in self.chunks]
                self.embeddings = self.vectorizer.encode_batch(corpus_texts)
            return True
        except Exception as e:
            print(f"Warning: Could not load vector cache from disk: {e}")
            return False

    def get_stats(self) -> Dict[str, Any]:
        """Return vector store statistics."""
        doc_names = list(set(c["filename"] for c in self.chunks))
        return {
            "total_chunks": len(self.chunks),
            "total_documents": len(doc_names),
            "documents": doc_names,
            "backend": "FAISS (IndexFlatIP)" if HAS_FAISS else "NumPy Cosine Engine"
        }
