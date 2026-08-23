"""
ApexPath Diagnostics - End-to-End RAG Pipeline Orchestrator
Coordinates document ingestion, chunking, vector indexing, retrieval, and LLM generation.
"""

import os
from typing import List, Dict, Any, Optional
from .config import RAGConfig
from .document_processor import DocumentProcessor
from .vector_store import VectorStore
from .llm_service import OpenRouterLLMService

class RAGPipeline:
    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        RAGConfig.ensure_directories()
        self.processor = DocumentProcessor(
            chunk_size=RAGConfig.CHUNK_SIZE,
            chunk_overlap=RAGConfig.CHUNK_OVERLAP
        )
        self.vector_store = VectorStore(cache_dir=RAGConfig.CACHE_DIR)
        self.llm_service = OpenRouterLLMService(
            api_key=RAGConfig.OPENROUTER_API_KEY,
            base_url=RAGConfig.OPENROUTER_BASE_URL,
            model=RAGConfig.OPENROUTER_MODEL
        )

        # Index all documents on first launch if store is empty
        if not self.vector_store.chunks:
            self.reindex_all_documents()

    def reindex_all_documents(self) -> Dict[str, Any]:
        """Scan documents/ and uploads/ folders, extract, chunk, and index into FAISS."""
        all_chunks = []
        indexed_files = []

        scan_dirs = [RAGConfig.DOCUMENTS_DIR, RAGConfig.UPLOADS_DIR]

        for folder in scan_dirs:
            if not os.path.exists(folder):
                continue
            for fname in os.listdir(folder):
                ext = os.path.splitext(fname)[1].lower()
                if ext in RAGConfig.ALLOWED_EXTENSIONS:
                    fpath = os.path.join(folder, fname)
                    try:
                        text = self.processor.extract_text_from_file(fpath)
                        chunks = self.processor.split_into_chunks(text, filename=fname)
                        all_chunks.extend(chunks)
                        indexed_files.append({"filename": fname, "chunks": len(chunks), "path": fpath})
                    except Exception as e:
                        print(f"Error processing {fname}: {e}")

        self.vector_store.build_index(all_chunks)

        return {
            "status": "success",
            "total_files": len(indexed_files),
            "total_chunks": len(all_chunks),
            "files": indexed_files
        }

    def add_document(self, filepath: str) -> Dict[str, Any]:
        """Process and index a newly uploaded pathology document."""
        fname = os.path.basename(filepath)
        text = self.processor.extract_text_from_file(filepath)
        new_chunks = self.processor.split_into_chunks(text, filename=fname)

        if not new_chunks:
            return {"status": "error", "message": "No indexable text content could be extracted from document."}

        # Filter out previous chunks of the same file if re-uploaded
        existing_chunks = [c for c in self.vector_store.chunks if c.get("filename") != fname]
        updated_chunks = existing_chunks + new_chunks

        self.vector_store.build_index(updated_chunks)

        return {
            "status": "success",
            "filename": fname,
            "chunks_created": len(new_chunks),
            "total_chunks": len(updated_chunks)
        }

    def query(self, user_question: str, chat_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """
        Execute RAG query pipeline:
        1. Retrieve top-K most similar chunks from vector store.
        2. Assemble prompt context and generate response via OpenRouter LLM.
        """
        user_question = user_question.strip()
        if not user_question:
            return {"status": "error", "message": "Query cannot be empty."}

        # Step 1: Semantic Vector Retrieval
        retrieved_chunks = self.vector_store.search(
            query=user_question,
            top_k=RAGConfig.TOP_K,
            threshold=RAGConfig.SIMILARITY_THRESHOLD
        )

        # Step 2: LLM Generation
        response = self.llm_service.generate_response(
            query=user_question,
            retrieved_chunks=retrieved_chunks,
            chat_history=chat_history
        )

        return response

    def get_status(self) -> Dict[str, Any]:
        """Get RAG pipeline status, model info, and document statistics."""
        stats = self.vector_store.get_stats()
        return {
            "api_key_configured": RAGConfig.is_api_key_configured(),
            "model": RAGConfig.OPENROUTER_MODEL,
            "base_url": RAGConfig.OPENROUTER_BASE_URL,
            "vector_backend": stats["backend"],
            "total_documents": stats["total_documents"],
            "total_chunks": stats["total_chunks"],
            "documents": stats["documents"]
        }
