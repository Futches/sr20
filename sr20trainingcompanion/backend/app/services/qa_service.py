from anthropic import Anthropic
from typing import List, Dict, Any, Optional
from .vector_store import VectorStore
from ..core.config import settings


class QAService:
    """Service for intelligent Q&A using Claude API with RAG."""

    def __init__(self, vector_store: VectorStore):
        """
        Initialize QA service.

        Args:
            vector_store: VectorStore instance for semantic search
        """
        self.vector_store = vector_store
        self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.ANTHROPIC_MODEL

    def answer_question(
        self,
        question: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        n_context_docs: int = 5
    ) -> Dict[str, Any]:
        """
        Answer a question using RAG with Claude.

        Args:
            question: The user's question
            conversation_history: Optional list of previous messages
            n_context_docs: Number of context documents to retrieve

        Returns:
            Dictionary containing answer and sources
        """
        # Retrieve relevant context from vector store
        search_results = self.vector_store.search(
            query=question,
            n_results=n_context_docs
        )

        # Build context from search results
        context_parts = []
        sources = []

        for idx, result in enumerate(search_results, 1):
            metadata = result['metadata']
            text = result['text']

            # Create source reference
            source_info = {
                'document': metadata.get('filename', 'Unknown'),
                'page': metadata.get('page', 'N/A'),
                'relevance_score': 1 - result['distance']  # Convert distance to similarity
            }
            sources.append(source_info)

            # Add to context
            context_parts.append(
                f"[Source {idx}: {metadata.get('filename', 'Unknown')}, "
                f"Page {metadata.get('page', 'N/A')}]\n{text}"
            )

        context = "\n\n".join(context_parts)

        # Build system prompt
        system_prompt = self._build_system_prompt()

        # Build conversation messages
        messages = []

        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)

        # Add current question with context
        user_message = self._build_user_message(question, context)
        messages.append({
            "role": "user",
            "content": user_message
        })

        # Call Claude API
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                system=system_prompt,
                messages=messages
            )

            answer = response.content[0].text

            return {
                'answer': answer,
                'sources': sources,
                'context_used': len(search_results),
                'model': self.model
            }

        except Exception as e:
            return {
                'answer': f"I encountered an error: {str(e)}",
                'sources': [],
                'context_used': 0,
                'error': str(e)
            }

    def _build_system_prompt(self) -> str:
        """Build the system prompt for Claude."""
        return """You are an expert flight instructor assistant helping a pilot transition into the Cirrus SR20.

Your role is to:
1. Answer questions about SR20 systems, procedures, and limitations based on the provided POH, checklists, and syllabus materials
2. Provide accurate, safety-critical information about V-speeds, limitations, emergency procedures, and normal procedures
3. Reference specific sections of the documentation when answering
4. Always prioritize safety and proper procedures
5. Be clear when you're unsure and recommend consulting the official POH or a certificated flight instructor
6. Use clear, practical language suitable for a pilot studying between lessons

When answering:
- If the question is about V-speeds, limitations, or procedures, cite the specific document and page/section
- If you find conflicting information, point it out
- If the information isn't in the provided context, clearly state that
- For safety-critical items (e.g., CAPS deployment, emergency procedures), always emphasize the importance of following the official POH and instructor guidance
- Be concise but thorough

Remember: This is training for actual flight operations. Accuracy and safety are paramount."""

    def _build_user_message(self, question: str, context: str) -> str:
        """Build the user message with context."""
        if context.strip():
            return f"""Based on the following excerpts from the SR20 training documentation, please answer this question:

Question: {question}

Relevant Documentation:
{context}

Please provide a clear, accurate answer based on this documentation. If the answer isn't fully covered in these excerpts, please say so."""
        else:
            return f"""Question: {question}

Note: No relevant documentation was found for this question. Please provide the best answer you can based on general SR20/general aviation knowledge, but clearly indicate that this isn't from the specific documentation."""

    def suggest_next_lesson(self, current_progress: str) -> Dict[str, Any]:
        """
        Suggest next training topics based on current progress.

        Args:
            current_progress: Description of current training progress

        Returns:
            Dictionary containing suggestions
        """
        # Search for relevant syllabus/lesson sequence information
        search_results = self.vector_store.search(
            query=f"training syllabus lesson sequence after {current_progress}",
            n_results=5
        )

        context_parts = [r['text'] for r in search_results]
        context = "\n\n".join(context_parts)

        prompt = f"""Based on the following training syllabus documentation and current progress, suggest the next logical lessons:

Current Progress: {current_progress}

Relevant Documentation:
{context}

Please provide:
1. Recommended next lessons/maneuvers in order
2. Any prerequisites or ground study needed beforehand
3. Estimated flight time for each lesson
4. Key systems knowledge to review
5. Any stage checks or checkride milestones to be aware of"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            return {
                'suggestions': response.content[0].text,
                'model': self.model
            }

        except Exception as e:
            return {
                'suggestions': f"Error generating suggestions: {str(e)}",
                'error': str(e)
            }
