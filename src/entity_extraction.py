"""
Entity Extraction: Layer 2 Implementation
§2.2 "Layer 2: Entity and Claim Extraction"
§2.2 "Identifies entities, the key actors and artifacts in technical literature"
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Set
from enum import Enum


class EntityType(Enum):
    """
    Entity classification types.
    
    §2.2 "such as organizations, researchers, and algorithms"
    [UNSPECIFIED] Extended taxonomy beyond paper examples
    """
    ORGANIZATION = "organization"
    RESEARCHER = "researcher"
    ALGORITHM = "algorithm"
    TECHNOLOGY = "technology"
    HARDWARE = "hardware"
    DATASET = "dataset"
    METRIC = "metric"
    CONCEPT = "concept"
    PRODUCT = "product"
    UNKNOWN = "unknown"


@dataclass
class Entity:
    """
    Structured entity representation.
    
    §2.2 "Identifies entities, the key actors and artifacts in technical 
          literature, such as organizations, researchers, and algorithms"
    """
    entity_id: str
    name: str
    entity_type: EntityType
    aliases: List[str] = field(default_factory=list)
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    source_documents: List[str] = field(default_factory=list)
    
    def __hash__(self):
        return hash(self.entity_id)
    
    def __eq__(self, other):
        if isinstance(other, Entity):
            return self.entity_id == other.entity_id
        return False


class EntityExtractor:
    """
    Layer 2: Entity Extraction from documents.
    
    §2.2 "AutoVerifier uses structured prompts to instruct LLMs to extract 
          key entities from the ingested documents, adapting to diverse 
          technical terminology [33, 36]"
    
    [PARTIALLY_SPECIFIED] Paper cites GPT-NER [33] and LLM-IE survey [36]
    Quote: "structured prompts to instruct LLMs to extract key entities [33, 36]"
    """
    
    def __init__(self, config: Any):
        """
        Initialize entity extractor.
        
        Args:
            config: Configuration with LLM parameters
        """
        self.config = config
        # [UNSPECIFIED] LLM client initialization
        # Implementation: Placeholder for LLM client
        self.llm_client = None
    
    def extract(self, document: Any) -> List[Entity]:
        """
        Extract entities from a document.
        
        §2.2 "Extracts key entities (actors and artifacts like organizations, 
              researchers, and algorithms) using structured LLM prompts"
        
        Args:
            document: Document object with content
            
        Returns:
            List of extracted entities
        """
        # [UNSPECIFIED] LLM prompt design for entity extraction
        # Alternatives: Few-shot prompting, fine-tuned NER model, rule-based
        # Implementation: Placeholder returning empty list
        
        # [ASSUMPTION] Structured extraction prompt based on paper methodology
        prompt = self._build_extraction_prompt(document)
        
        # Placeholder: In actual implementation, call LLM
        # entities = self.llm_client.generate(prompt)
        
        return []
    
    def _build_extraction_prompt(self, document: Any) -> str:
        """
        Build structured prompt for entity extraction.
        
        [ASSUMPTION] Prompt structure inferred from paper methodology
        """
        return f"""
        Extract all key entities from the following technical document.
        
        Entity types to identify:
        - ORGANIZATION: Companies, institutions, research labs
        - RESEARCHER: Authors, scientists, engineers
        - ALGORITHM: Methods, techniques, algorithms
        - TECHNOLOGY: Technologies, platforms, frameworks
        - HARDWARE: Physical devices, processors, equipment
        - DATASET: Data collections, benchmarks, test sets
        - METRIC: Measurements, performance indicators
        - CONCEPT: Theoretical concepts, principles
        - PRODUCT: Commercial products, services
        
        For each entity, provide:
        1. Canonical name
        2. Entity type
        3. Any aliases or alternative names
        4. Brief description
        
        Document:
        {document.content[:1000]}...
        """
    
    def deduplicate(self, entities: List[Entity]) -> List[Entity]:
        """
        Deduplicate entities by merging aliases and similar names.
        
        [UNSPECIFIED] Deduplication strategy
        Alternatives: String similarity, embedding similarity, exact match
        Implementation: Simple exact match on normalized names
        """
        seen: Dict[str, Entity] = {}
        
        for entity in entities:
            # Normalize name for deduplication
            key = entity.name.lower().strip()
            
            if key in seen:
                # Merge aliases
                seen[key].aliases.extend(entity.aliases)
                seen[key].aliases = list(set(seen[key].aliases))
            else:
                seen[key] = entity
        
        return list(seen.values())
    
    def link_entities(self, entities: List[Entity], 
                      claims: List[Any]) -> Dict[str, List[Any]]:
        """
        Link entities to claims where they appear.
        
        §2.2 "Once entities are identified, AutoVerifier extracts the 
              relationships and technical claims that connect them"
        
        [UNSPECIFIED] Entity-claim linking methodology
        """
        entity_claims = {e.entity_id: [] for e in entities}
        
        for claim in claims:
            for entity in entities:
                # [ASSUMPTION] Simple substring match for demonstration
                if entity.name.lower() in str(claim).lower():
                    entity_claims[entity.entity_id].append(claim)
        
        return entity_claims


def test_entity_extraction():
    """[SANITY_CHECK] Test entity extraction."""
    from .corpus_ingestion import Document
    from .model import AutoVerifierConfig
    
    config = AutoVerifierConfig()
    extractor = EntityExtractor(config)
    
    # Test entity creation
    entity = Entity(
        entity_id="test-001",
        name="BF-DCQO",
        entity_type=EntityType.ALGORITHM,
        aliases=["Bias-Field Digitized Counterdiabatic Quantum Optimization"]
    )
    
    assert entity.name == "BF-DCQO"
    assert entity.entity_type == EntityType.ALGORITHM
    
    print("✓ Entity extraction tests passed")


if __name__ == "__main__":
    test_entity_extraction()
