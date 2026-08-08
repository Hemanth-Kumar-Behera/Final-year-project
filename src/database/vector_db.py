import faiss
import numpy as np
import os
import pickle
from sentence_transformers import SentenceTransformer

class VectorStore:
    def __init__(self, dimension=384, storage_path="data/vector-storage/"):
        self.dimension = dimension
        self.storage_path = storage_path
        self.index_file = os.path.join(storage_path, "news_index.faiss")
        self.metadata_file = os.path.join(storage_path, "metadata.pkl")
        
        # --- THE ENGINE: Load the model inside the DB class ---
        # This uses 384 dimensions, matching your default
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Ensure the storage directory exists
        os.makedirs(storage_path, exist_ok=True)

        # Load existing index if it exists, otherwise create new
        if os.path.exists(self.index_file) and os.path.exists(self.metadata_file):
            self.index = faiss.read_index(self.index_file)
            with open(self.metadata_file, "rb") as f:
                self.metadata = pickle.load(f)
            print(f"--- Beast Mode: Loaded {self.index.ntotal} articles from Vector DB ---")
        else:
            # Using Inner Product (IP) + Normalization = Cosine Similarity
            self.index = faiss.IndexFlatIP(dimension)
            self.metadata = {}

    def exists(self, url):
        """Checks if a URL is already in our metadata to avoid duplicates."""
        return any(data.get('url') == url for data in self.metadata.values())

    def encode(self, text):
        """Helper to convert text to the math vectors FAISS needs."""
        if isinstance(text, str):
            text = [text]
        return self.model.encode(text)

    def add_to_db(self, embeddings, articles):
        # 1. Convert to Numpy and Normalize
        if hasattr(embeddings, 'detach'):
            vectors = embeddings.detach().cpu().numpy().astype('float32')
        else:
            vectors = np.array(embeddings).astype('float32')
        
        # Ensure 2D array for FAISS
        if len(vectors.shape) == 1:
            vectors = vectors.reshape(1, -1)
            
        faiss.normalize_L2(vectors)
        
        # 2. Add to Index
        start_id = self.index.ntotal
        self.index.add(vectors)
        
        # 3. Store Metadata
        for i, article in enumerate(articles):
            self.metadata[start_id + i] = {
                "title": article.get("title"),
                "url": article.get("url"),
                "source": article.get("source_name"), # Matched to your scraper key
                "summary": article.get("summary"),
                "bias_label": article.get("bias_label"),
                "bias_score": article.get("bias_score")
            }
        
        # 4. Persistence
        faiss.write_index(self.index, self.index_file)
        with open(self.metadata_file, "wb") as f:
            pickle.dump(self.metadata, f)

    def search_similar(self, query_text, k=5):
        """Finds the top K most similar articles based on text input."""
        query_vector = self.encode(query_text)
        faiss.normalize_L2(query_vector)
        
        distances, indices = self.index.search(query_vector, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx in self.metadata:
                res = self.metadata[idx].copy()
                res["score"] = float(distances[0][i])
                results.append(res)
        return results
    # src/database/vector_db.py

def add_article(self, article_data):
    """
    Manually injects an article into the FAISS index and metadata.
    """
    # 1. Create a vector from the summary text
    # Ensure 'self.model' is your SentenceTransformer instance
    embedding = self.model.encode([article_data['summary']]).astype('float32')

    # 2. Add to FAISS index
    self.index.add(embedding)

    # 3. Store metadata so the clusterer can find it later
    # The ID is the current total before adding (0-indexed)
    new_id = len(self.metadata)
    self.metadata[new_id] = article_data
    
    # 4. Optional: Save to disk if you want the scan to persist after restart
    # self.save()