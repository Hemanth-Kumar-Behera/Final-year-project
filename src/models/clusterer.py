from sklearn.cluster import AgglomerativeClustering
import numpy as np

class NewsClusterer:
    def cluster_articles(self, articles, embeddings, threshold=0.7):
        if not articles: return []
        if len(articles) == 1: return [{"cluster_id": 0, "articles": articles}]

        X = np.array(embeddings)
        # Beast Mode: Using Cosine Similarity for semantic grouping
        clustering = AgglomerativeClustering(
            n_clusters=None,
            metric="cosine",
            linkage="average",
            distance_threshold=1 - threshold
        )
        
        labels = clustering.fit_predict(X)
        clusters = {}
        for label, article in zip(labels, articles):
            clusters.setdefault(int(label), []).append(article)
            
        return [{"cluster_id": k, "articles": v} for k, v in clusters.items()]