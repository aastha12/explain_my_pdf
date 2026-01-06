from llama_parse import LlamaParse
import os
from dotenv import load_dotenv

load_dotenv()


class LlamaPDFParser:
    """Client wrapper for LlamaParse API"""
    
    def __init__(self):
        self.parser = LlamaParse(
            api_key=os.getenv("LLAMA_CLOUD_API_KEY"),
            result_type="text",
            verbose=False
        )
    
    def parse(self, pdf_path: str) -> str:
        """
        Parse PDF and return text content
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            dict with extracted text
        """
        # Synchronous parsing
        result = self.parser.parse(pdf_path)
        
        # Get text documents (combined, not split by page)
        text_documents = result.get_text_documents(split_by_page=False)
        
        # Combine all documents into one string
        full_text = "\n\n".join([doc.text for doc in text_documents])
        
        return full_text