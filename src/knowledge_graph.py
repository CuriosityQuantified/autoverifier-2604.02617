"""
Knowledge Graph construction for structured reasoning.
§1 "Constructing knowledge graphs that enable structured reasoning"
"""

import networkx as nx
from typing import List, Dict, Set, Tuple, Optional, Any
from dataclasses import dataclass, field

from .claim_extraction import ClaimTriple
from .entity_extraction import Entity as ExtractedEntity


@dataclass
class KnowledgeGraph:
    """
    Knowledge graph for structured reasoning about claims.
    
    §1 "Constructing knowledge graphs that enable structured reasoning"
    [SPECIFIED] Core paper concept - knowledge graphs for claim reasoning.
    """
    
    # [UNSPECIFIED] Using NetworkX; paper doesn't specify implementation
    graph: nx.DiGraph = field(default_factory=nx.DiGraph)
    
    # [SPECIFIED] §1, §2.2 Claim triples as nodes
    claims: Dict[str, ClaimTriple] = field(default_factory=dict)
    
    # [SPECIFIED] §2.2 Entity nodes
    entities: Dict[str, ExtractedEntity] = field(default_factory=dict)
    
    def add_claim(self, claim: ClaimTriple, claim_id: str) -> None:
        """Add a claim triple as a node in the graph."""
        self.claims[claim_id] = claim
        self.graph.add_node(
            claim_id,
            node_type="claim",
            subject=claim.subject,
            predicate=claim.predicate,
            object=claim.obj,
            provenance=claim.provenance.name if claim.provenance else None,
            confidence=claim.extraction_confidence
        )
        
        # [ASSUMPTION] Link to entity nodes
        self._link_to_entities(claim_id, claim)
    
    def add_entity(self, entity: ExtractedEntity, entity_id: str) -> None:
        """Add an entity as a node."""
        self.entities[entity_id] = entity
        self.graph.add_node(
            entity_id,
            node_type="entity",
            name=entity.name,
            entity_type=entity.entity_type,
            normalized_name=entity.normalized_name
        )
    
    def _link_to_entities(self, claim_id: str, claim: ClaimTriple) -> None:
        """
        [UNSPECIFIED] Create edges between claims and their subject/object entities.
        
        Paper doesn't specify graph structure; this is a reasonable
        implementation for traversal and reasoning.
        """
        # Link subject
        for entity_id, entity in self.entities.items():
            if entity.normalized_name in claim.subject.lower():
                self.graph.add_edge(entity_id, claim_id, relation="subject_of")
        
        # Link object
        for entity_id, entity in self.entities.items():
            if entity.normalized_name in claim.obj.lower():
                self.graph.add_edge(claim_id, entity_id, relation="has_object")
    
    def get_related_claims(self, claim_id: str, max_hops: int = 2) -> List[ClaimTriple]:
        """
        Get claims related to a given claim via graph traversal.
        
        [ASSUMPTION] Relationship traversal for cross-claim reasoning.
        """
        if claim_id not in self.graph:
            return []
        
        related_ids = set()
        for node in nx.single_source_shortest_path_length(
            self.graph, claim_id, cutoff=max_hops
        ):
            if node != claim_id and node in self.claims:
                related_ids.add(node)
        
        return [self.claims[cid] for cid in related_ids]
    
    def find_contradictory_pairs(self) -> List[Tuple[str, str]]:
        """
        Find pairs of claims that may contradict each other.
        
        [ASSUMPTION] Simple heuristic: same subject, different objects
        for same predicate indicates potential contradiction.
        """
        contradictions = []
        claim_list = list(self.claims.items())
        
        for i, (id1, c1) in enumerate(claim_list):
            for id2, c2 in claim_list[i+1:]:
                # Same subject, same predicate, different object = potential contradiction
                if (c1.subject == c2.subject and 
                    c1.predicate == c2.predicate and 
                    c1.obj != c2.obj):
                    contradictions.append((id1, id2))
        
        return contradictions


class KnowledgeGraphBuilder:
    """
    Builds knowledge graphs from extracted entities and claims.
    
    §1 "Constructing knowledge graphs that enable structured reasoning"
    [SPECIFIED] Core paper component.
    """
    
    def __init__(self, config: Any):
        self.config = config
    
    def build(self, entities: List[ExtractedEntity], 
              claims: List[ClaimTriple],
              corpus: Any) -> KnowledgeGraph:
        """
        Build knowledge graph from entities and claims.
        
        §1 "Constructing knowledge graphs that enable structured reasoning
             rather than free-text inference"
        
        Args:
            entities: Extracted entities
            claims: Extracted claim triples
            corpus: Source corpus with documents
        
        Returns:
            KnowledgeGraph with nodes and edges
        """
        kg = KnowledgeGraph()
        
        # Add entity nodes
        for i, entity in enumerate(entities):
            entity_id = f"entity_{i}_{entity.normalized_name[:20]}"
            kg.add_entity(entity, entity_id)
        
        # Add claim nodes
        for i, claim in enumerate(claims):
            claim_id = f"claim_{i}_{hash(claim.to_string()) % 10000}"
            kg.add_claim(claim, claim_id)
        
        return kg


# Import at bottom to avoid circular imports
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .corpus_ingestion import Corpus 