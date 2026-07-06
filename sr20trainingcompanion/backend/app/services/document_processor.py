import hashlib
from typing import List, Dict, Any
from pathlib import Path
import pypdf
from docx import Document as DocxDocument


class DocumentProcessor:
    """Service for processing various document types and extracting text."""

    def __init__(self, upload_dir: str):
        self.upload_dir = Path(upload_dir)

    def process_document(self, file_path: str) -> Dict[str, Any]:
        """
        Process a document and extract text content.

        Args:
            file_path: Path to the document file

        Returns:
            Dictionary containing extracted text and metadata
        """
        file_path = Path(file_path)
        extension = file_path.suffix.lower()

        try:
            if extension == '.pdf':
                return self._process_pdf(file_path)
            elif extension == '.docx':
                return self._process_docx(file_path)
            elif extension in ['.txt', '.md']:
                return self._process_text(file_path)
            else:
                return {
                    'text': '',
                    'pages': 0,
                    'error': f'Unsupported file type: {extension}'
                }
        except Exception as e:
            return {
                'text': '',
                'pages': 0,
                'error': str(e)
            }

    def _process_pdf(self, file_path: Path) -> Dict[str, Any]:
        """Extract text from PDF files."""
        text_content = []
        metadata = {}

        try:
            with open(file_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                metadata['pages'] = len(pdf_reader.pages)

                for page_num, page in enumerate(pdf_reader.pages, 1):
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_content.append(f"--- Page {page_num} ---\n{page_text}")

                # Try to extract metadata
                if pdf_reader.metadata:
                    metadata['title'] = pdf_reader.metadata.get('/Title', '')
                    metadata['author'] = pdf_reader.metadata.get('/Author', '')

        except Exception as e:
            return {'text': '', 'pages': 0, 'error': f'PDF processing error: {str(e)}'}

        return {
            'text': '\n\n'.join(text_content),
            'pages': metadata.get('pages', 0),
            'metadata': metadata
        }

    def _process_docx(self, file_path: Path) -> Dict[str, Any]:
        """Extract text from DOCX files."""
        try:
            doc = DocxDocument(file_path)
            text_content = []

            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text)

            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join(cell.text for cell in row.cells)
                    if row_text.strip():
                        text_content.append(row_text)

            return {
                'text': '\n\n'.join(text_content),
                'pages': len(doc.sections),
                'metadata': {'paragraphs': len(doc.paragraphs), 'tables': len(doc.tables)}
            }
        except Exception as e:
            return {'text': '', 'pages': 0, 'error': f'DOCX processing error: {str(e)}'}

    def _process_text(self, file_path: Path) -> Dict[str, Any]:
        """Process plain text and markdown files."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()

            return {
                'text': text,
                'pages': 1,
                'metadata': {'lines': len(text.split('\n'))}
            }
        except Exception as e:
            return {'text': '', 'pages': 0, 'error': f'Text processing error: {str(e)}'}

    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into overlapping chunks for better context preservation.

        Args:
            text: The text to chunk
            chunk_size: Maximum size of each chunk in characters
            overlap: Number of characters to overlap between chunks

        Returns:
            List of text chunks
        """
        if not text or len(text) <= chunk_size:
            return [text] if text else []

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size

            # Try to break at a sentence or paragraph boundary
            if end < len(text):
                # Look for paragraph break first
                last_para = text[start:end].rfind('\n\n')
                if last_para > chunk_size // 2:
                    end = start + last_para
                else:
                    # Look for sentence break
                    last_period = text[start:end].rfind('. ')
                    if last_period > chunk_size // 2:
                        end = start + last_period + 1

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Move start position with overlap
            start = end - overlap if end < len(text) else len(text)

        return chunks

    @staticmethod
    def generate_file_hash(file_path: str) -> str:
        """Generate SHA256 hash of a file for deduplication."""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
