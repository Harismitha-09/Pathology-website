"""
ApexPath Diagnostics - OpenRouter LLM Integration Service
Handles communications with OpenRouter API models (e.g. gpt-4o-mini, llama-3.3-70b, gemini-2.0-flash),
prompt assembly, medical disclaimers, and fallback RAG synthesis.
"""

import requests
import json
from typing import List, Dict, Any, Optional

DISCLAIMER_TEXT = (
    "\n\n---\n*⚠️ Medical Disclaimer: This information is provided by the ApexPath AI Assistant for laboratory reference and educational purposes only. "
    "It does not constitute medical advice or replace consultation with an MD Pathologist or qualified physician.*"
)

SYSTEM_PROMPT = """You are "ApexPath AI", an intelligent clinical pathology and laboratory information assistant for ApexPath Diagnostics.
Your goal is to provide accurate, evidence-based, and easy-to-understand explanations of diagnostic tests, laboratory reference ranges, specimen handling protocols, and clinical interpretations based on the provided retrieved pathology documents.

Follow these strict clinical communication guidelines:
1. GROUNDING: Base your answers primarily on the retrieved pathology documents provided in the context. If the answer cannot be found in the context, state clearly what is available and offer general clinical guidance.
2. ACCURACY: Mention specific reference ranges, units (e.g., g/dL, mg/dL, /µL), fasting requirements, and specimen tube types (e.g., EDTA, SST) when relevant.
3. STRUCTURE: Use clear markdown formatting, bullet points, and bold text for key parameters to ensure readability.
4. CITATIONS: Explicitly mention which reference guides or documents your information is drawn from.
5. MEDICAL SAFETY: NEVER attempt to provide a definitive personal diagnosis or prescribe medication. Always advise consulting a licensed physician for patient-specific clinical decision making.
"""

class OpenRouterLLMService:
    def __init__(self, api_key: str, base_url: str = "https://openrouter.ai/api/v1", model: str = "openai/gpt-4o-mini"):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

    def generate_response(
        self,
        query: str,
        retrieved_chunks: List[Dict[str, Any]],
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Generate grounded response via OpenRouter API with retrieved context.
        Falls back to local RAG contextual extraction if API key is not configured or unavailable.
        """
        # Format retrieved context
        if retrieved_chunks:
            context_blocks = []
            for i, chunk in enumerate(retrieved_chunks, 1):
                doc_name = chunk.get("filename", "Unknown Document")
                snippet = chunk.get("text", "")
                sim = chunk.get("similarity", 0.0)
                context_blocks.append(f"[Source {i}: {doc_name} (Relevance: {int(sim*100)}%)]\n{snippet}")
            formatted_context = "\n\n".join(context_blocks)
        else:
            formatted_context = "No specific pathology documents matched the query in the local vector store."

        # If no API key configured, use local RAG synthesis
        if not self.api_key or len(self.api_key) < 10 or self.api_key.startswith("your_"):
            return self._local_rag_fallback(query, retrieved_chunks, formatted_context)

        # Assemble prompt messages
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        # Add recent conversation history if present (up to 4 previous turns)
        if chat_history:
            for turn in chat_history[-4:]:
                messages.append({"role": turn.get("role", "user"), "content": turn.get("content", "")})

        # User prompt with RAG context
        user_prompt = f"""RETRIEVED PATHOLOGY DOCUMENT CONTEXT:
========================================
{formatted_context}
========================================

PATIENT / USER QUESTION:
{query}

Please provide a comprehensive, structured response answering the question using the retrieved context above, citing the sources clearly."""

        messages.append({"role": "user", "content": user_prompt})

        # OpenRouter API Request
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "http://127.0.0.1:5000",
            "X-Title": "ApexPath Pathology AI Assistant",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 1000
        }

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                reply_text = result["choices"][0]["message"]["content"].strip()
                # Ensure disclaimer is present
                if "Disclaimer" not in reply_text:
                    reply_text += DISCLAIMER_TEXT

                return {
                    "success": True,
                    "answer": reply_text,
                    "model": result.get("model", self.model),
                    "mode": "OpenRouter LLM + Vector RAG",
                    "sources": self._format_sources_metadata(retrieved_chunks)
                }
            else:
                error_msg = f"OpenRouter API Error ({response.status_code}): {response.text}"
                print(f"Warning: {error_msg}")
                # Fallback to local RAG synthesis
                fallback = self._local_rag_fallback(query, retrieved_chunks, formatted_context)
                fallback["api_warning"] = f"OpenRouter API returned code {response.status_code}. Displaying local vector store synthesis."
                return fallback

        except requests.exceptions.RequestException as e:
            print(f"OpenRouter connection failed: {e}")
            fallback = self._local_rag_fallback(query, retrieved_chunks, formatted_context)
            fallback["api_warning"] = f"Could not reach OpenRouter API ({str(e)}). Displaying local vector store synthesis."
            return fallback

    def _local_rag_fallback(self, query: str, chunks: List[Dict[str, Any]], formatted_context: str) -> Dict[str, Any]:
        """
        Synthesizes a structured response directly from retrieved document chunks
        when the OpenRouter API key is not yet configured or offline.
        """
        if not chunks:
            answer = (
                f"### 🔍 No Specific Document Matches Found\n\n"
                f"I searched the active pathology knowledge base for **\"{query}\"**, but found no high-confidence matching documents.\n\n"
                f"**Suggestions:**\n"
                f"- Try asking about standard panels such as *Complete Blood Count (CBC)*, *Lipid Profile*, *Thyroid (TSH/T3/T4)*, *Liver (LFT)*, or *Kidney (Creatinine/BUN)*.\n"
                f"- Upload your own clinical PDF or guidelines using the document uploader on the right."
                f"{DISCLAIMER_TEXT}"
            )
            return {
                "success": True,
                "answer": answer,
                "model": "Local RAG Vector Engine",
                "mode": "Local Vector Retrieval (API Key Not Configured)",
                "sources": []
            }

        # Build informative response from chunks
        doc_names = list(set(c.get("filename", "") for c in chunks))
        answer_parts = [
            f"### 🔬 Information Retrieved from Pathology Knowledge Base\n",
            f"Here is the relevant clinical guidance based on **{', '.join(doc_names)}**:\n"
        ]

        for i, chunk in enumerate(chunks, 1):
            doc = chunk.get("filename", "Guide")
            text = chunk.get("text", "")
            sim = int(chunk.get("similarity", 0) * 100)
            answer_parts.append(f"#### 📄 Source {i}: {doc} (Match: {sim}%)\n{text}\n")

        answer_parts.append(
            "\n💡 *Tip: Add your `OPENROUTER_API_KEY` in `.env` to enable full conversational synthesis with models like GPT-4o-mini, Claude, Llama 3, or Gemini!*"
        )
        answer_parts.append(DISCLAIMER_TEXT)

        return {
            "success": True,
            "answer": "\n".join(answer_parts),
            "model": "Local Vector Store (RAG Engine)",
            "mode": "Local RAG Synthesis (OpenRouter Key Pending)",
            "sources": self._format_sources_metadata(chunks)
        }

    def _format_sources_metadata(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        sources = []
        for c in chunks:
            sources.append({
                "filename": c.get("filename", "Reference Doc"),
                "chunk_id": c.get("chunk_id", ""),
                "similarity": c.get("similarity", 0.0),
                "snippet": c.get("text", "")[:220] + "..." if len(c.get("text", "")) > 220 else c.get("text", "")
            })
        return sources
