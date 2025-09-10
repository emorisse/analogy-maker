"""
Interface for working with real embedding models (OpenAI, Cohere, etc.)
to generate embeddings for the surprise topology framework.
"""

import numpy as np
from typing import List, Optional, Dict, Any
from surprise_topology import NoveltyItem, NoveltySpace, SurpriseCalculator, AnalogyEngine
import warnings

# Optional imports - these would need to be installed separately
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

class EmbeddingProvider:
    """Base class for embedding providers."""
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for a list of texts."""
        raise NotImplementedError
    
    def embed_single(self, text: str) -> np.ndarray:
        """Generate embedding for a single text."""
        return self.embed_texts([text])[0]

class OpenAIEmbeddingProvider(EmbeddingProvider):
    """Embedding provider using OpenAI's API."""
    
    def __init__(self, model: str = "text-embedding-3-small", api_key: Optional[str] = None):
        if not OPENAI_AVAILABLE:
            raise ImportError("OpenAI library not available. Install with: pip install openai")
        
        self.model = model
        if api_key:
            openai.api_key = api_key
        self.client = openai.OpenAI()
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings using OpenAI API."""
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.model
            )
            
            embeddings = [np.array(embedding.embedding, dtype=np.float32) 
                         for embedding in response.data]
            return np.array(embeddings)
            
        except Exception as e:
            raise RuntimeError(f"Failed to generate embeddings: {e}")

class SentenceTransformerProvider(EmbeddingProvider):
    """Embedding provider using sentence-transformers (local models)."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError("sentence-transformers not available. Install with: pip install sentence-transformers")
        
        self.model = SentenceTransformer(model_name)
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings using sentence transformers."""
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.astype(np.float32)

class MockEmbeddingProvider(EmbeddingProvider):
    """Mock embedding provider for testing (generates random embeddings)."""
    
    def __init__(self, dimensions: int = 384, seed: int = 42):
        self.dimensions = dimensions
        self.rng = np.random.RandomState(seed)
        self.embedding_cache = {}
    
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """Generate consistent mock embeddings based on text hash."""
        embeddings = []
        for text in texts:
            if text in self.embedding_cache:
                embeddings.append(self.embedding_cache[text])
            else:
                # Generate consistent embedding based on text hash
                text_hash = hash(text) % (2**32)
                self.rng.seed(text_hash)
                embedding = self.rng.normal(0, 1, self.dimensions)
                embedding = embedding / np.linalg.norm(embedding)  # Normalize
                self.embedding_cache[text] = embedding
                embeddings.append(embedding)
        
        return np.array(embeddings, dtype=np.float32)

class SurpriseTopologySystem:
    """
    Main interface for the surprise topology system with embedding integration.
    """
    
    def __init__(self, embedding_provider: EmbeddingProvider, 
                 distance_metric: str = 'cosine'):
        self.embedding_provider = embedding_provider
        self.surprise_calc = SurpriseCalculator(distance_metric)
        self.novelty_space = NoveltySpace(self.surprise_calc)
        self.analogy_engine = AnalogyEngine(self.novelty_space)
    
    def add_concepts(self, concepts: List[str], metadata: Optional[List[Dict]] = None) -> List[NoveltyItem]:
        """
        Add concepts to the novelty space by generating their embeddings.
        
        Args:
            concepts: List of text concepts to add
            metadata: Optional metadata for each concept
            
        Returns:
            List of created NoveltyItem objects
        """
        # Generate embeddings
        embeddings = self.embedding_provider.embed_texts(concepts)
        
        # Create NoveltyItems
        items = []
        for i, (concept, embedding) in enumerate(zip(concepts, embeddings)):
            item_metadata = metadata[i] if metadata and i < len(metadata) else None
            item = NoveltyItem(
                content=concept,
                embedding=embedding,
                metadata=item_metadata
            )
            items.append(item)
        
        # Add to novelty space
        self.novelty_space.add_items(items)
        return items
    
    def calculate_surprise_matrix(self, concepts: List[str] = None) -> np.ndarray:
        """
        Calculate surprise distance matrix between concepts.
        
        Args:
            concepts: If None, uses all concepts in space
            
        Returns:
            Symmetric matrix of surprise distances
        """
        if concepts is not None:
            # Generate embeddings for new concepts
            embeddings = self.embedding_provider.embed_texts(concepts)
            items = [NoveltyItem(concept, embedding) 
                    for concept, embedding in zip(concepts, embeddings)]
        else:
            items = self.novelty_space.items
        
        n = len(items)
        surprise_matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(i+1, n):
                surprise = self.surprise_calc.surprise_distance(items[i], items[j])
                surprise_matrix[i, j] = surprise
                surprise_matrix[j, i] = surprise  # Symmetric
        
        return surprise_matrix
    
    def discover_clusters(self, n_clusters: int = None) -> List[Dict]:
        """
        Discover conceptual clusters in the space.
        
        Returns:
            List of cluster information dictionaries
        """
        clusters = self.novelty_space.cluster_items(n_clusters)
        
        cluster_info = []
        for cluster in clusters:
            info = {
                'name': cluster.name,
                'size': len(cluster.items),
                'concepts': [item.content for item in cluster.items],
                'centroid': cluster.centroid,
                'cluster_object': cluster
            }
            cluster_info.append(info)
        
        return cluster_info
    
    def find_creative_analogies(self, num_analogies: int = 5) -> List[Dict]:
        """
        Find the most instructive analogies between concept clusters.
        """
        if not self.novelty_space.clusters:
            self.discover_clusters()
        
        analogies = self.analogy_engine.generate_creative_analogies(
            self.novelty_space.clusters, 
            num_analogies=num_analogies
        )
        
        # Add more user-friendly information
        for analogy in analogies:
            cluster1 = next(c for c in self.novelty_space.clusters 
                           if c.name == analogy['source_cluster'])
            cluster2 = next(c for c in self.novelty_space.clusters 
                           if c.name == analogy['target_cluster'])
            
            analogy['source_concepts'] = [item.content for item in cluster1.items]
            analogy['target_concepts'] = [item.content for item in cluster2.items]
        
        return analogies
    
    def create_conceptual_blend(self, concept_group1: List[str], 
                               concept_group2: List[str],
                               blend_name: str = None) -> Dict:
        """
        Create a conceptual blend between two groups of concepts.
        
        Args:
            concept_group1: First group of concepts
            concept_group2: Second group of concepts  
            blend_name: Name for the blended concept
            
        Returns:
            Information about the created blend
        """
        # Add concepts if not already in space
        all_concepts = list(set(concept_group1 + concept_group2))
        existing_concepts = {item.content for item in self.novelty_space.items}
        new_concepts = [c for c in all_concepts if c not in existing_concepts]
        
        if new_concepts:
            self.add_concepts(new_concepts)
        
        # Create temporary clusters for the concept groups
        items1 = [item for item in self.novelty_space.items if item.content in concept_group1]
        items2 = [item for item in self.novelty_space.items if item.content in concept_group2]
        
        if not items1 or not items2:
            raise ValueError("Could not find items for one or both concept groups")
        
        # Create embeddings for centroids
        embeddings1 = np.array([item.embedding for item in items1])
        embeddings2 = np.array([item.embedding for item in items2])
        centroid1 = np.mean(embeddings1, axis=0)
        centroid2 = np.mean(embeddings2, axis=0)
        
        from surprise_topology import NoveltyCluster
        temp_cluster1 = NoveltyCluster(items1, centroid1, "Group1", 0)
        temp_cluster2 = NoveltyCluster(items2, centroid2, "Group2", 1)
        
        # Create blend
        blend = self.analogy_engine.conceptual_blend(
            temp_cluster1, temp_cluster2, blend_name
        )
        
        return {
            'blend_name': blend.name,
            'source_concepts': concept_group1,
            'target_concepts': concept_group2,
            'blend_size': len(blend.items),
            'blend_concepts': [item.content for item in blend.items],
            'blend_cluster': blend
        }
    
    def find_most_novel_concepts(self, k: int = 5) -> List[Dict]:
        """Find the k most novel concepts in the space."""
        novel_items = self.novelty_space.get_most_novel_items(k)
        
        return [
            {
                'concept': item.content,
                'novelty_score': novelty,
                'metadata': item.metadata
            }
            for item, novelty in novel_items
        ]
    
    def suggest_next_explorations(self, threshold: float = 0.5) -> List[Dict]:
        """
        Suggest next concepts to explore based on adjacent possible.
        """
        adjacent = self.novelty_space.find_adjacent_possible(threshold)
        
        suggestions = []
        for item, novelty in adjacent:
            suggestion = {
                'concept': item.content,
                'novelty_score': novelty,
                'exploration_priority': 1.0 / (1.0 + novelty),  # Higher for lower novelty
                'metadata': item.metadata
            }
            suggestions.append(suggestion)
        
        return sorted(suggestions, key=lambda x: x['exploration_priority'], reverse=True)