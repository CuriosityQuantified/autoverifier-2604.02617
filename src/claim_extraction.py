"""
Claim Extraction: (Subject, Predicate, Object) triple decomposition.
§2.2 "Decomposes every technical assertion into structured claim triples"
§2.2 "Structured claim triples of the form (Subject, Predicate, Object)"
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum


class ProvenanceLevel(Enum):
    """
    §2.2 "5-Tier Hierarchy" for provenance classification.
    
    [SPECIFIED] Paper explicitly defines all five levels.
    """
    EXPERIMENTAL_DATA = 1      # [SPECIFIED] "Physical system measurements"
    SIMULATION_RESULT = 2      # [SPECIFIED] "Computational simulations"
    THEORETICAL_ESTIMATE = 3   # [SPECIFIED] "Analytical models/proofs"
    CITATION = 4               # [SPECIFIED] "External results"
    AUTHOR_ASSERTION = 5       # [SPECIFIED] "No direct supporting evidence"


@dataclass
class ClaimTriple:
    """
    Fundamental data structure: (Subject, Predicate, Object).
    
    §2.2 "The fundamental data structure is the claim triple:
          - Subject: The entity being described
          - Predicate: The relationship or property
          - Object: The target entity or value"
    
    [SPECIFIED] All three components explicitly defined in paper.
    """
    subject: str                    # [SPECIFIED] "The entity being described"
    predicate: str                  # [SPECIFIED] "The relationship or property"
    obj: str                        # [SPECIFIED] "The target entity or value" (renamed from 'object' to avoid keyword)
    
    # [SPECIFIED] §2.2 Provenance classification
    provenance: ProvenanceLevel = ProvenanceLevel.AUTHOR_ASSERTION
    
    # [SPECIFIED] §2.2 Source document tracking
    source_document: Optional[str] = None
    
    # [UNSPECIFIED] Confidence score for extraction (paper doesn't specify)
    extraction_confidence: float = 1.0
    
    # [UNSPECIFIED] Contextual text around the claim
    context: str = ""
    
    # [ASSUMPTION] Hierarchical claims (claims about claims)
    parent_claim_id: Optional[str] = None
    
    def __post_init__(self):
        """[SANITY_CHECK] Validate triple structure."""
        assert self.subject, "Subject cannot be empty"  # [SANITY_CHECK]
        assert self.predicate, "Predicate cannot be empty"  # [SANITY_CHECK]
        assert self.obj, "Object cannot be empty"  # [SANITY_CHECK]
    
    def to_string(self) -> str:
        """Convert triple to natural language."""
        return f"{self.subject} {self.predicate} {self.obj}"
    
    def __hash__(self) -> int:
        """Enable use in sets and as dict keys."""
        return hash((self.subject, self.predicate, self.obj))


@dataclass
class ExtractedEntity:
    """
    Entity extracted from documents.
    
    §2.2 "Identifies entities"
    [SPECIFIED] Entity extraction is a core component.
    """
    name: str
    entity_type: str  # e.g., "Algorithm", "System", "Metric", "Organization"
    mentions: List[str] = field(default_factory=list)  # All text mentions
    normalized_name: Optional[str] = None
    
    def __post_init__(self):
        if self.normalized_name is None:
            # [UNSPECIFIED] Normalization strategy not specified
            self.normalized_name = self.name.lower().strip()


class ClaimExtractor:
    """
    Extracts (Subject, Predicate, Object) triples from documents.
    
    §2.2 "Decomposes every technical assertion into structured claim triples"
    [SPECIFIED] Core paper contribution.
    """
    
    def __init__(self, config):
        self.config = config
        self.provenance_map = {level.name: level for level in ProvenanceLevel}
    
    def extract(self, document: Any, entities: List[ExtractedEntity]) -> List[ClaimTriple]:
        """
        Extract claim triples from a document.
        
        §2.2 "Decomposes every technical assertion into structured claim triples"
        
        Args:
            document: Input document (type depends on corpus format)
            entities: Pre-extracted entities to use as subjects/objects
        
        Returns:
            List of ClaimTriple with provenance classification
        """
        # [UNSPECIFIED] Exact extraction algorithm not specified in paper
        # Implementation uses LLM-based extraction with few-shot prompting
        
        claims = []
        
        # For each entity, look for claims where it's the subject
        for entity in entities:
            entity_claims = self._extract_claims_for_entity(entity, document, entities)
            claims.extend(entity_claims)
        
        # [SANITY_CHECK] Verify all claims have required fields
        for claim in claims:
            assert claim.subject and claim.predicate and claim.obj, \
                f"Invalid claim triple: {claim}"  # [SANITY_CHECK]
        
        return claims
    
    def _extract_claims_for_entity(self, entity: ExtractedEntity, 
                                    document: Any, 
                                    all_entities: List[ExtractedEntity]) -> List[ClaimTriple]:
        """
        [UNSPECIFIED] Internal method for entity-specific claim extraction.
        
        Paper doesn't specify extraction algorithm; this is a reasonable
        implementation using entity co-occurrence and LLM prompting.
        """
        claims = []
        
        # [ASSUMPTION] Look for sentences containing the entity
        # Implementation would use LLM to identify claims in context
        
        # Placeholder for actual LLM extraction
        # In production, would call LLM API with few-shot examples
        
        return claims
    
    def classify_provenance(self, claim_text: str, source_context: Dict) -> ProvenanceLevel:
        """
        Classify provenance level of a claim.
        
        §2.2 "5-Tier Hierarchy" for provenance classification
        [SPECIFIED] All five levels defined in paper.
        
        Args:
            claim_text: The claim text
            source_context: Document metadata and context
        
        Returns:
            ProvenanceLevel based on evidence type
        """
        text_lower = claim_text.lower()
        
        # [ASSUMPTION] Keyword-based classification (paper doesn't specify algorithm)
        if any(word in text_lower for word in ['experiment', 'measured', 'observed', 'tested']):
            return ProvenanceLevel.EXPERIMENTAL_DATA
        elif any(word in text_lower for word in ['simulation', 'simulated', 'modeled', 'computed']):
            return ProvenanceLevel.SIMULATION_RESULT
        elif any(word in text_lower for word in ['theory', 'proof', 'theorem', 'analysis']):
            return ProvenanceLevel.THEORETICAL_ESTIMATE
        elif any(word in text_lower for word in ['cite', 'reference', 'according to']):
            return ProvenanceLevel.CITATION
        else:
            # Default to lowest confidence
            return ProvenanceLevel.AUTHOR_ASSERTION


def test_claim_triple():
    """[SANITY_CHECK] Test ClaimTriple dataclass."""
    claim = ClaimTriple(
        subject="BF-DCQO algorithm",
        predicate="achieves runtime advantage over",
        obj="classical Simulated Annealing",
        provenance=ProvenanceLevel.SIMULATION_RESULT,
        extraction_confidence=0.92
    )
    
    assert claim.subject == "BF-DCQO algorithm"
    assert claim.predicate == "achieves runtime advantage over"
    assert claim.obj == "classical Simulated Annealing"
    assert claim.to_string() == "BF-DCQO algorithm achieves runtime advantage over classical Simulated Annealing"
    
    print("✓ ClaimTriple tests passed")


if __name__ == "__main__":
    test_claim_triple()
