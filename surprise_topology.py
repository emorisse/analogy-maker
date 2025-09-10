"""
Surprise Topology: Implementation of the mathematical framework for creative emergence
using embedding spaces to quantify surprise and discover analogies.

Based on "Topology of Novelty: Toward a Mathematical Framework for Creative Emergence"
"""

import numpy as np
from typing import List, Dict, Tuple, Union, Optional
from dataclasses import dataclass
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_distances, euclidean_distances
from scipy.spatial.distance import jensenshannon
from scipy.stats import entropy
import warnings

@dataclass
class NoveltyItem:
    """Represents an item in novelty space with its embedding and metadata."""
    content: str
    embedding: np.ndarray
    metadata: Optional[Dict] = None
    
    def __post_init__(self):
        self.embedding = np.array(self.embedding, dtype=np.float32)

@dataclass
class NoveltyCluster:
    """Represents a cluster of related items in novelty space."""
    items: List[NoveltyItem]
    centroid: np.ndarray
    name: str
    cluster_id: int
    
    def __post_init__(self):
        if len(self.items) == 0:
            raise ValueError("Cluster cannot be empty")
        self.centroid = np.array(self.centroid, dtype=np.float32)

class SurpriseCalculator:
    """
    Implements surprise distance calculations between items and clusters
    in embedding space, following the paper's framework.
    """
    
    def __init__(self, distance_metric: str = 'cosine'):
        """
        Initialize the surprise calculator.
        
        Args:
            distance_metric: 'cosine', 'euclidean', or 'information'
        """
        self.distance_metric = distance_metric
        
    def _compute_base_distance(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """Compute base distance between two embeddings."""
        if self.distance_metric == 'cosine':
            return cosine_distances([emb1], [emb2])[0, 0]
        elif self.distance_metric == 'euclidean':
            return euclidean_distances([emb1], [emb2])[0, 0]
        elif self.distance_metric == 'information':
            # Convert embeddings to probability distributions
            p1 = np.abs(emb1) / np.sum(np.abs(emb1))
            p2 = np.abs(emb2) / np.sum(np.abs(emb2))
            return jensenshannon(p1, p2)
        else:
            raise ValueError(f"Unknown distance metric: {self.distance_metric}")
    
    def surprise_distance(self, item1: NoveltyItem, item2: NoveltyItem) -> float:
        """
        Calculate surprise distance between two items.
        
        This implements Σ(x,y) from Definition 1 in the paper.
        """
        return self._compute_base_distance(item1.embedding, item2.embedding)
    
    def surprise_to_cluster(self, item: NoveltyItem, cluster: NoveltyCluster) -> float:
        """
        Calculate surprise of an item relative to a cluster.
        
        Returns the minimum distance to any item in the cluster.
        """
        distances = [self.surprise_distance(item, cluster_item) 
                    for cluster_item in cluster.items]
        return min(distances)
    
    def surprise_between_clusters(self, cluster1: NoveltyCluster, cluster2: NoveltyCluster) -> float:
        """
        Calculate surprise distance between two clusters using centroid distance.
        """
        return self._compute_base_distance(cluster1.centroid, cluster2.centroid)
    
    def novelty_value(self, item: NoveltyItem, known_items: List[NoveltyItem]) -> float:
        """
        Calculate novelty value N(x) as defined in the paper.
        
        Returns the minimum surprise distance to any known item.
        """
        if not known_items:
            return float('inf')
        
        distances = [self.surprise_distance(item, known_item) 
                    for known_item in known_items]
        return min(distances)

class NoveltySpace:
    """
    Represents the topological space of novelty with surprise-based metrics.
    Implements the formal model from the paper.
    """
    
    def __init__(self, surprise_calculator: SurpriseCalculator):
        self.surprise_calc = surprise_calculator
        self.items: List[NoveltyItem] = []
        self.clusters: List[NoveltyCluster] = []
        
    def add_item(self, item: NoveltyItem):
        """Add an item to the novelty space."""
        self.items.append(item)
    
    def add_items(self, items: List[NoveltyItem]):
        """Add multiple items to the novelty space."""
        self.items.extend(items)
    
    def cluster_items(self, n_clusters: int = None, cluster_method: str = 'kmeans') -> List[NoveltyCluster]:
        """
        Cluster items in the novelty space.
        
        Args:
            n_clusters: Number of clusters. If None, uses heuristic.
            cluster_method: Clustering method ('kmeans' supported)
        """
        if not self.items:
            return []
        
        # Prepare embeddings matrix
        embeddings = np.stack([item.embedding for item in self.items])
        
        # Determine number of clusters if not specified
        if n_clusters is None:
            n_clusters = min(len(self.items) // 3 + 1, 8)  # Heuristic
        
        if cluster_method == 'kmeans':
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            labels = kmeans.fit_predict(embeddings)
            centroids = kmeans.cluster_centers_
        else:
            raise ValueError(f"Unknown clustering method: {cluster_method}")
        
        # Create NoveltyCluster objects
        clusters = []
        for i in range(n_clusters):
            cluster_items = [self.items[j] for j in range(len(self.items)) if labels[j] == i]
            if cluster_items:  # Only create non-empty clusters
                cluster = NoveltyCluster(
                    items=cluster_items,
                    centroid=centroids[i],
                    name=f"Cluster_{i}",
                    cluster_id=i
                )
                clusters.append(cluster)
        
        self.clusters = clusters
        return clusters
    
    def find_adjacent_possible(self, epsilon: float = 0.5) -> List[Tuple[NoveltyItem, float]]:
        """
        Find items in the adjacent possible - boundary of known space.
        
        Returns items with novelty values close to but not zero.
        """
        adjacent = []
        for item in self.items:
            novelty = self.surprise_calc.novelty_value(item, self.items)
            if 0 < novelty <= epsilon:
                adjacent.append((item, novelty))
        
        return sorted(adjacent, key=lambda x: x[1])
    
    def get_most_novel_items(self, k: int = 5) -> List[Tuple[NoveltyItem, float]]:
        """Get the k most novel items in the space."""
        novelties = []
        for item in self.items:
            other_items = [i for i in self.items if i != item]
            novelty = self.surprise_calc.novelty_value(item, other_items)
            novelties.append((item, novelty))
        
        return sorted(novelties, key=lambda x: x[1], reverse=True)[:k]

class AnalogyEngine:
    """
    Implements analogical reasoning using surprise and categorical constructions
    as described in the paper's framework.
    """
    
    def __init__(self, novelty_space: NoveltySpace):
        self.novelty_space = novelty_space
        self.surprise_calc = novelty_space.surprise_calc
    
    def find_analogical_mappings(self, source_cluster: NoveltyCluster, 
                                target_cluster: NoveltyCluster,
                                top_k: int = 3) -> List[Tuple[NoveltyItem, NoveltyItem, float]]:
        """
        Find analogical mappings between items in two clusters.
        
        Returns pairs of items (one from each cluster) that are closest
        in the embedding space, representing potential analogical mappings.
        """
        mappings = []
        
        for source_item in source_cluster.items:
            similarities = []
            for target_item in target_cluster.items:
                distance = self.surprise_calc.surprise_distance(source_item, target_item)
                similarity = 1.0 / (1.0 + distance)  # Convert distance to similarity
                similarities.append((target_item, similarity, distance))
            
            # Get top matches for this source item
            similarities.sort(key=lambda x: x[1], reverse=True)
            for target_item, similarity, distance in similarities[:top_k]:
                mappings.append((source_item, target_item, similarity))
        
        return sorted(mappings, key=lambda x: x[2], reverse=True)[:top_k]
    
    def conceptual_blend(self, cluster1: NoveltyCluster, cluster2: NoveltyCluster,
                        blend_name: str = None) -> NoveltyCluster:
        """
        Create a conceptual blend (pushout) of two clusters.
        
        This implements the category-theoretic pushout construction
        described in the paper.
        """
        if blend_name is None:
            blend_name = f"Blend_{cluster1.name}_{cluster2.name}"
        
        # Find shared concepts (intersection)
        mappings = self.find_analogical_mappings(cluster1, cluster2, top_k=len(cluster1.items))
        
        # Create blend embedding as weighted average
        all_embeddings = []
        blend_items = []
        
        # Include items from both clusters
        for item in cluster1.items:
            all_embeddings.append(item.embedding)
            # Create blended item description
            blend_item = NoveltyItem(
                content=f"{item.content} (from {cluster1.name})",
                embedding=item.embedding,
                metadata={'source_cluster': cluster1.name, 'original_item': item}
            )
            blend_items.append(blend_item)
            
        for item in cluster2.items:
            all_embeddings.append(item.embedding)
            blend_item = NoveltyItem(
                content=f"{item.content} (from {cluster2.name})",
                embedding=item.embedding,
                metadata={'source_cluster': cluster2.name, 'original_item': item}
            )
            blend_items.append(blend_item)
        
        # Create blended concepts from top analogical mappings
        for source_item, target_item, similarity in mappings[:3]:  # Top 3 mappings
            if similarity > 0.5:  # Only blend similar items
                blend_embedding = (source_item.embedding + target_item.embedding) / 2
                blend_item = NoveltyItem(
                    content=f"Blend: {source_item.content} + {target_item.content}",
                    embedding=blend_embedding,
                    metadata={
                        'blend_similarity': similarity,
                        'source_items': [source_item, target_item]
                    }
                )
                blend_items.append(blend_item)
        
        # Compute centroid
        if all_embeddings:
            blend_centroid = np.mean(all_embeddings, axis=0)
        else:
            blend_centroid = (cluster1.centroid + cluster2.centroid) / 2
        
        blend_cluster = NoveltyCluster(
            items=blend_items,
            centroid=blend_centroid,
            name=blend_name,
            cluster_id=-1  # Special ID for blended clusters
        )
        
        return blend_cluster
    
    def find_bridging_concepts(self, cluster1: NoveltyCluster, cluster2: NoveltyCluster,
                              threshold: float = 0.7) -> List[NoveltyItem]:
        """
        Find concepts that could bridge two clusters (fill gaps in knowledge space).
        
        This identifies potential novel concepts in the space between clusters.
        """
        bridging_concepts = []
        
        # Generate intermediate points in embedding space
        for i in range(5):  # Generate 5 intermediate points
            alpha = (i + 1) / 6  # Interpolation weights
            intermediate_embedding = (1 - alpha) * cluster1.centroid + alpha * cluster2.centroid
            
            # Check if this intermediate point represents a novel concept
            temp_item = NoveltyItem(
                content=f"Bridge_{cluster1.name}_{cluster2.name}_{i}",
                embedding=intermediate_embedding
            )
            
            # Calculate surprise to both clusters
            surprise1 = self.surprise_calc.surprise_to_cluster(temp_item, cluster1)
            surprise2 = self.surprise_calc.surprise_to_cluster(temp_item, cluster2)
            
            # If moderately surprising to both, it might be a bridging concept
            if threshold/2 < surprise1 < threshold and threshold/2 < surprise2 < threshold:
                temp_item.metadata = {
                    'surprise_to_cluster1': surprise1,
                    'surprise_to_cluster2': surprise2,
                    'bridge_potential': min(surprise1, surprise2)
                }
                bridging_concepts.append(temp_item)
        
        return bridging_concepts
    
    def generate_creative_analogies(self, clusters: List[NoveltyCluster], 
                                   num_analogies: int = 5) -> List[Dict]:
        """
        Generate instructive analogies between clusters using surprise metrics.
        
        Returns analogies that maximize instructive potential based on
        optimal surprise levels.
        """
        analogies = []
        
        for i, cluster1 in enumerate(clusters):
            for cluster2 in clusters[i+1:]:
                # Calculate inter-cluster surprise
                surprise = self.surprise_calc.surprise_between_clusters(cluster1, cluster2)
                
                # Find analogical mappings
                mappings = self.find_analogical_mappings(cluster1, cluster2)
                
                # Find bridging concepts
                bridges = self.find_bridging_concepts(cluster1, cluster2)
                
                analogy = {
                    'source_cluster': cluster1.name,
                    'target_cluster': cluster2.name,
                    'inter_cluster_surprise': surprise,
                    'analogical_mappings': mappings[:3],  # Top 3 mappings
                    'bridging_concepts': bridges,
                    'instructive_potential': self._calculate_instructive_potential(surprise, mappings)
                }
                analogies.append(analogy)
        
        # Sort by instructive potential
        analogies.sort(key=lambda x: x['instructive_potential'], reverse=True)
        return analogies[:num_analogies]
    
    def _calculate_instructive_potential(self, surprise: float, mappings: List) -> float:
        """
        Calculate how instructive an analogy might be.
        
        Optimal analogies have moderate surprise (not too familiar, not too foreign)
        and strong structural mappings.
        """
        # Optimal surprise is in the middle range
        surprise_score = 1.0 - abs(surprise - 0.5) * 2
        
        # Strong mappings increase instructive potential
        if mappings:
            avg_mapping_strength = np.mean([mapping[2] for mapping in mappings])
            mapping_score = avg_mapping_strength
        else:
            mapping_score = 0.0
        
        return (surprise_score * 0.7) + (mapping_score * 0.3)