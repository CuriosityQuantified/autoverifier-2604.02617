"""
AutoVerifier: Main orchestrator class.
§1 "AutoVerifier decomposes every technical assertion into structured claim triples"
"""

import os
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from pathlib import Path
import yaml

from .claim_extraction import ClaimExtractor, ClaimTriple
from .knowledge_graph import KnowledgeGraphBuilder
from .corpus_ingestion import CorpusIngester
from .entity_extraction import EntityExtractor
from .intra_doc_verify import IntraDocumentVerifier
from .cross_source_verify import CrossSourceVerifier
from .external_signals import ExternalSignalCorroborator
from .hypothesis_matrix import HypothesisMatrixGenerator, VerificationResult


@dataclass
class AutoVerifierConfig:
    """Configuration container with citation-anchored defaults."""
    
    # [SPECIFIED] §1 LLM configuration
    llm_model: str = "gpt-4o"  # [UNSPECIFIED] Paper says "LLM-based" not which one
    llm_temperature: float = 0.0  # [ASSUMPTION] Verification should be deterministic
    
    # [SPECIFIED] §2.2 Five-tier provenance hierarchy
    provenance_levels: List[str] = field(default_factory=lambda: [
        "Experimental Data",
        "Simulation Result", 
        "Theoretical Estimate",
        "Citation of Another Work",
        "Author Assertion"
    ])
    
    # [SPECIFIED] §2.3, §2.4 NLI-style reasoning labels
    nli_labels: List[str] = field(default_factory=lambda: [
        "Supports", "Contradicts", "Neutral"
    ])
    
    # [UNSPECIFIED] Operational parameters
    max_claims_per_doc: int = 100
    confidence_threshold: float = 0.7
    
    @classmethod
    def from_yaml(cls, path: str) -> "AutoVerifierConfig":
        """Load configuration from YAML file."""
        with open(path) as f:
            config_dict = yaml.safe_load(f)
        
        # Flatten nested structure for simplicity
        flat_config = {}
        if 'llm' in config_dict:
            flat_config['llm_model'] = config_dict['llm'].get('model', 'gpt-4o')
            flat_config['llm_temperature'] = config_dict['llm'].get('temperature', 0.0)
        
        return cls(**flat_config)


class AutoVerifier:
    """
    Main AutoVerifier orchestrator implementing the six-layer verification pipeline.
    
    §2 "Six progressively enriching layers: corpus construction, entity and claim 
        extraction, intra-document verification, cross-source verification, 
        external signal corroboration, and final hypothesis matrix generation"
    """
    
    def __init__(self, config: AutoVerifierConfig):
        """
        Initialize AutoVerifier with configuration.
        
        Args:
            config: AutoVerifierConfig with all parameters
        """
        self.config = config
        
        # [SPECIFIED] §2.1 Layer 1: Corpus Construction
        self.corpus_ingester = CorpusIngester(config)
        
        # [SPECIFIED] §2.2 Layer 2: Entity & Claim Extraction
        self.entity_extractor = EntityExtractor(config)
        self.claim_extractor = ClaimExtractor(config)
        
        # [SPECIFIED] §2.3 Layer 3: Intra-Document Verification
        self.intra_doc_verifier = IntraDocumentVerifier(config)
        
        # [SPECIFIED] §2.4 Layer 4: Cross-Source Verification
        self.cross_source_verifier = CrossSourceVerifier(config)
        
        # [SPECIFIED] §2.5 Layer 5: External Signal Corroboration
        self.external_corroborator = ExternalSignalCorroborator(config)
        
        # [SPECIFIED] §2.6 Layer 6: Hypothesis Matrix Generation
        self.hypothesis_generator = HypothesisMatrixGenerator(config)
        
        # [SPECIFIED] §1 Knowledge graph construction
        self.kg_builder = KnowledgeGraphBuilder(config)
    
    def verify(self, target_query: str, target_document: str, 
               supporting_documents: Optional[List[str]] = None) -> VerificationResult:
        """
        Run complete six-layer verification pipeline.
        
        §2 "AutoVerifier decomposes every technical assertion into structured 
            claim triples... enabling structured reasoning across six 
            progressively enriching layers"
        
        Args:
            target_query: The technical claim to verify
            target_document: Path to primary document containing the claim
            supporting_documents: Optional list of paths to supporting documents
        
        Returns:
            VerificationResult with hypothesis matrix and final assessment
        """
        supporting_docs = supporting_documents or []
        all_docs = [target_document] + supporting_docs
        
        # Layer 1: Corpus Construction & Ingestion
        # [SPECIFIED] §2.1 "Assembles comprehensive, bias-aware corpora"
        corpus = self.corpus_ingester.ingest(all_docs)
        
        # Layer 2: Entity & Claim Extraction
        # [SPECIFIED] §2.2 "Identifies entities and decomposes claims into 
        #                  structured triples with provenance classification"
        entities = []
        claims = []
        for doc in corpus.documents:
            doc_entities = self.entity_extractor.extract(doc)
            doc_claims = self.claim_extractor.extract(doc, doc_entities)
            entities.extend(doc_entities)
            claims.extend(doc_claims)
        
        # [SPECIFIED] §1 "Constructing knowledge graphs that enable structured reasoning"
        knowledge_graph = self.kg_builder.build(entities, claims, corpus)
        
        # Layer 3: Intra-Document Verification
        # [SPECIFIED] §2.3 "Audits documents for internal consistency using 
        #                  NLI-style reasoning"
        intra_doc_results = self.intra_doc_verifier.verify(
            claims, knowledge_graph
        )
        
        # Layer 4: Cross-Source Verification
        # [SPECIFIED] §2.4 "Triangulates claims across independent sources, 
        #                  detecting contradictions and citation distortions"
        cross_source_results = self.cross_source_verifier.verify(
            claims, knowledge_graph, intra_doc_results
        )
        
        # Layer 5: External Signal Corroboration
        # [SPECIFIED] §2.5 "Contextualizes technical claims against financial, 
        #                  commercial, and strategic signals"
        external_signals = self.external_corroborator.corroborate(
            target_query, claims
        )
        
        # Layer 6: Hypothesis Matrix & Reporting
        # [SPECIFIED] §2.6 "Produces final intelligence assessment with confidence 
        #                  scoring and maturity ratings"
        result = self.hypothesis_generator.generate(
            target_query=target_query,
            claims=claims,
            knowledge_graph=knowledge_graph,
            intra_doc_results=intra_doc_results,
            cross_source_results=cross_source_results,
            external_signals=external_signals
        )
        
        return result
    
    def verify_batch(self, queries: List[str], documents: List[str]) -> List[VerificationResult]:
        """Batch verification for multiple claims."""
        return [self.verify(q, d) for q, d in zip(queries, documents)]


def test_basic_verification():
    """[SANITY_CHECK] Basic functionality test."""
    config = AutoVerifierConfig()
    verifier = AutoVerifier(config)
    
    # Verify initialization
    assert verifier.corpus_ingester is not None
    assert verifier.claim_extractor is not None
    assert verifier.kg_builder is not None
    
    print("✓ AutoVerifier initialization passed")


if __name__ == "__main__":
    test_basic_verification()
