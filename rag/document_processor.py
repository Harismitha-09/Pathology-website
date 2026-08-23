"""
ApexPath Diagnostics - Document Processor & Text Chunker
Extracts text from PDF, TXT, MD, CSV, and JSON files and splits into overlapping chunks.
"""

import os
import re
from typing import List, Dict, Any

class DocumentProcessor:
    def __init__(self, chunk_size: int = 550, chunk_overlap: int = 80):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def extract_text_from_file(self, filepath: str) -> str:
        """Extract plain text from a given file path based on extension."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        ext = os.path.splitext(filepath)[1].lower()

        if ext in ['.txt', '.md', '.csv', '.json']:
            return self._extract_text_file(filepath)
        elif ext == '.pdf':
            return self._extract_pdf_file(filepath)
        else:
            raise ValueError(f"Unsupported file format '{ext}'. Supported: TXT, MD, PDF, CSV, JSON.")

    def _extract_text_file(self, filepath: str) -> str:
        """Read standard UTF-8 text file."""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read().strip()
        except Exception as e:
            raise RuntimeError(f"Failed to read text file {filepath}: {str(e)}")

    def _extract_pdf_file(self, filepath: str) -> str:
        """Extract text from PDF using pypdf or PyPDF2."""
        text_content = []
        try:
            # Try pypdf first
            import pypdf
            reader = pypdf.PdfReader(filepath)
            for page_num, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text_content.append(f"--- Page {page_num + 1} ---\n{page_text}")
        except ImportError:
            try:
                # Fallback to PyPDF2
                import PyPDF2
                with open(filepath, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    for page_num, page in enumerate(reader.pages):
                        page_text = page.extract_text()
                        if page_text:
                            text_content.append(f"--- Page {page_num + 1} ---\n{page_text}")
            except Exception as e:
                raise RuntimeError(f"Error parsing PDF with PyPDF2: {str(e)}")
        except Exception as e:
            raise RuntimeError(f"Error extracting PDF text: {str(e)}")

        extracted = "\n\n".join(text_content).strip()
        if not extracted:
            raise ValueError("No readable text found in PDF (file might be scanned image or encrypted).")
        return extracted

    def split_into_chunks(self, text: str, filename: str) -> List[Dict[str, Any]]:
        """
        Split raw document text into semantically cohesive overlapping chunks.
        Preserves paragraph and sentence boundaries wherever possible.
        """
        if not text or not text.strip():
            return []

        # Normalize extra whitespace and linebreaks
        normalized = re.sub(r'\r\n', '\n', text)
        paragraphs = [p.strip() for p in re.split(r'\n\s*\n', normalized) if p.strip()]

        chunks = []
        current_chunk_words = []
        current_len = 0
        chunk_index = 0

        for para in paragraphs:
            para_words = para.split()
            para_len = len(para)

            if current_len + para_len <= self.chunk_size:
                current_chunk_words.extend(para_words)
                current_len += para_len
            else:
                # Flush existing chunk if populated
                if current_chunk_words:
                    chunk_text = " ".join(current_chunk_words).strip()
                    if len(chunk_text) > 30:
                        chunks.append({
                            "chunk_id": f"{filename}_{chunk_index}",
                            "filename": filename,
                            "chunk_index": chunk_index,
                            "text": chunk_text,
                            "char_count": len(chunk_text)
                        })
                        chunk_index += 1

                    # Retain overlap words for context continuity
                    overlap_words = current_chunk_words[-int(self.chunk_overlap / 5):] if len(current_chunk_words) > 15 else []
                    current_chunk_words = list(overlap_words)
                    current_len = sum(len(w) for w in current_chunk_words)

                # Process paragraph words if it exceeds chunk_size on its own
                for word in para_words:
                    current_chunk_words.append(word)
                    current_len += len(word) + 1
                    if current_len >= self.chunk_size:
                        chunk_text = " ".join(current_chunk_words).strip()
                        if len(chunk_text) > 30:
                            chunks.append({
                                "chunk_id": f"{filename}_{chunk_index}",
                                "filename": filename,
                                "chunk_index": chunk_index,
                                "text": chunk_text,
                                "char_count": len(chunk_text)
                            })
                            chunk_index += 1
                        overlap_words = current_chunk_words[-int(self.chunk_overlap / 5):]
                        current_chunk_words = list(overlap_words)
                        current_len = sum(len(w) for w in current_chunk_words)

        # Final trailing chunk
        if current_chunk_words:
            chunk_text = " ".join(current_chunk_words).strip()
            if len(chunk_text) > 30:
                chunks.append({
                    "chunk_id": f"{filename}_{chunk_index}",
                    "filename": filename,
                    "chunk_index": chunk_index,
                    "text": chunk_text,
                    "char_count": len(chunk_text)
                })

        return chunks
