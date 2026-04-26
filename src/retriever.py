from typing import List, Dict

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class SongRetriever:
    """Semantic retriever: embeds song descriptions and retrieves top-N matches for a query.

    This is the RAG retrieval step — it narrows the full catalog to semantically
    relevant candidates before the weighted scorer ranks them.
    """

    def __init__(self, songs: List[Dict], model_name: str = "all-MiniLM-L6-v2"):
        self.songs = songs
        self.model = SentenceTransformer(model_name)
        descriptions = [
            s.get("description", f"A {s.get('mood', '')} {s.get('genre', '')} song")
            for s in songs
        ]
        self.embeddings: np.ndarray = self.model.encode(
            descriptions, convert_to_numpy=True, show_progress_bar=False
        )

    def retrieve(self, query: str, top_n: int = 15) -> List[Dict]:
        """Return the top_n songs most semantically similar to the query string."""
        if not query.strip():
            return self.songs[:top_n]

        query_embedding = self.model.encode([query], convert_to_numpy=True)
        similarities = cosine_similarity(query_embedding, self.embeddings)[0]
        top_n = min(top_n, len(self.songs))
        top_indices = np.argsort(similarities)[::-1][:top_n]
        return [self.songs[i] for i in top_indices]
