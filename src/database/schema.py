from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class ArticleSchema(BaseModel):
    id: Optional[int] = None
    title: str
    content: str
    url: Optional[str] = None # Optional because OCR might not have a URL
    source_name: str
    source_type: str = "web" # "web" or "ocr"
    
    # OCR Specific
    image_path: Optional[str] = None # Path to the original scan in data/ocr-uploads
    
    # Intelligence Metadata
    category: str = "General"
    bias_label: str = "Center"
    sentiment_label: str = "Neutral"
    summary: str = ""
    
    # Vector ID for FAISS
    vector_id: Optional[int] = None