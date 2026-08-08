from sentence_transformers import SentenceTransformer
import torch

class NewsEmbedder:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = SentenceTransformer("all-MiniLM-L6-v2", device=self.device)

    def encode(self, texts):
        # We return tensors directly for the Vector DB to handle
        # This is 10x faster than converting to lists back and forth
        return self.model.encode(texts, convert_to_tensor=True)