"""
Verification Pipeline: Six-Layer Orchestration
Coordinates execution of the six-layer verification pipeline.
§2 "Six progressively enriching layers"
"""

from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum


class PipelineStage(Enum):
    """Pipeline execution stages."""
    LAYER_1_CORPUS = "layer_1_corpus"
    LAYER_2_EXTRACTION = "layer_2_extraction"
    LAYER_3_INTRA_DOC = "layer_3_intra_doc"
    LAYER_4_CROSS_SOURCE = "layer_4_cross_source"
    LAYER_5_EXTERNAL = "layer_5_external"
    LAYER_6_HYPOTHESIS = "layer_6_hypothesis"
    COMPLETE = "complete"


@dataclass
class PipelineState:
    """Current state of pipeline execution."""
    current_stage: PipelineStage
    completed_stages: List[PipelineStage]
    results: Dict[str, Any]
    errors: List[str]


class VerificationPipeline:
    """
    Orchestrates the six-layer verification pipeline.
    
    §2 "AutoVerifier implements this approach through a six-layer pipeline 
        that progressively enriches entities and claim triples"
    
    §2 "each layer operates as an LLM-based agentic module, receiving structured 
        outputs from preceding layers and passing enriched results to the next"
    
    §3 "Two approaches... multi-LLM sequential pipeline... single-agent framework"
    """
    
    def __init__(self, config: Any, orchestration_mode: str = "single_agent"):
        """
        Initialize verification pipeline.
        
        Args:
            config: Configuration for all layers
            orchestration_mode: "single_agent" or "multi_llm"
                §3 "The first is a multi-LLM sequential pipeline... 
                    The second is a single-agent framework"
                [UNSPECIFIED] Default mode not specified in paper
        """
        self.config = config
        self.orchestration_mode = orchestration_mode
        self.state = PipelineState(
            current_stage=PipelineStage.LAYER_1_CORPUS,
            completed_stages=[],
            results={},
            errors=[]
        )
    
    def execute(self, target_query: str, 
                documents: List[Any],
                **kwargs) -> Dict[str, Any]:
        """
        Execute complete six-layer pipeline.
        
        §2 "Six progressively enriching layers: corpus construction and 
            ingestion, entity and claim extraction, intra-document verification, 
            cross-source verification, external signal corroboration, and final 
            hypothesis matrix generation"
        
        Args:
            target_query: The technical claim to verify
            documents: Input documents for verification
            
        Returns:
            Dict with all layer outputs and final result
        """
        results = {}
        
        # Layer 1: Corpus Construction & Ingestion
        # §2.1 "Assembles a comprehensive, bias-aware corpus"
        self._transition_to(PipelineStage.LAYER_1_CORPUS)
        corpus = self._execute_layer_1(documents)
        results["corpus"] = corpus
        
        # Layer 2: Entity & Claim Extraction
        # §2.2 "Identifies entities and decomposes claims into structured triples"
        self._transition_to(PipelineStage.LAYER_2_EXTRACTION)
        entities, claims = self._execute_layer_2(corpus)
        results["entities"] = entities
        results["claims"] = claims
        
        # Build knowledge graph
        # §1 "constructing knowledge graphs that enable structured reasoning"
        kg = self._build_knowledge_graph(entities, claims, corpus)
        results["knowledge_graph"] = kg
        
        # Layer 3: Intra-Document Verification
        # §2.3 "Audits documents for internal consistency"
        self._transition_to(PipelineStage.LAYER_3_INTRA_DOC)
        intra_doc_results = self._execute_layer_3(claims, kg)
        results["intra_doc_results"] = intra_doc_results
        
        # Layer 4: Cross-Source Verification
        # §2.4 "Triangulates claims across independent sources"
        self._transition_to(PipelineStage.LAYER_4_CROSS_SOURCE)
        cross_source_results = self._execute_layer_4(
            claims, kg, intra_doc_results
        )
        results["cross_source_results"] = cross_source_results
        
        # Layer 5: External Signal Corroboration
        # §2.5 "Contextualizes technical claims against non-academic signals"
        self._transition_to(PipelineStage.LAYER_5_EXTERNAL)
        external_signals = self._execute_layer_5(target_query, claims)
        results["external_signals"] = external_signals
        
        # Layer 6: Hypothesis Matrix & Reporting
        # §2.6 "Produces the intelligence assessment"
        self._transition_to(PipelineStage.LAYER_6_HYPOTHESIS)
        final_result = self._execute_layer_6(
            target_query=target_query,
            claims=claims,
            knowledge_graph=kg,
            intra_doc_results=intra_doc_results,
            cross_source_results=cross_source_results,
            external_signals=external_signals
        )
        results["final_result"] = final_result
        
        self._transition_to(PipelineStage.COMPLETE)
        
        return results
    
    def _transition_to(self, stage: PipelineStage):
        """Transition pipeline to new stage."""
        if self.state.current_stage != stage:
            self.state.completed_stages.append(self.state.current_stage)
            self.state.current_stage = stage
    
    def _execute_layer_1(self, documents: List[Any]) -> Any:
        """Execute Layer 1: Corpus Construction & Ingestion."""
        from .corpus_ingestion import CorpusIngester
        ingester = CorpusIngester(self.config)
        return ingester.ingest(documents)
    
    def _execute_layer_2(self, corpus: Any) -> Tuple[List[Any], List[Any]]:
        """Execute Layer 2: Entity & Claim Extraction."""
        from .entity_extraction import EntityExtractor
        from .claim_extraction import ClaimExtractor
        
        entity_extractor = EntityExtractor(self.config)
        claim_extractor = ClaimExtractor(self.config)
        
        entities = []
        claims = []
        
        for doc in corpus.documents:
            doc_entities = entity_extractor.extract(doc)
            doc_claims = claim_extractor.extract(doc, doc_entities)
            entities.extend(doc_entities)
            claims.extend(doc_claims)
        
        # Deduplicate entities
        entities = entity_extractor.deduplicate(entities)
        
        return entities, claims
    
    def _build_knowledge_graph(self, entities: List[Any], 
                               claims: List[Any],
                               corpus: Any) -> Any:
        """Build knowledge graph from entities and claims."""
        from .knowledge_graph import KnowledgeGraphBuilder
        builder = KnowledgeGraphBuilder(self.config)
        return builder.build(entities, claims, corpus)
    
    def _execute_layer_3(self, claims: List[Any], 
                         knowledge_graph: Any) -> List[Any]:
        """Execute Layer 3: Intra-Document Verification."""
        from .intra_doc_verify import IntraDocumentVerifier
        verifier = IntraDocumentVerifier(self.config)
        return verifier.verify(claims, knowledge_graph)
    
    def _execute_layer_4(self, claims: List[Any],
                         knowledge_graph: Any,
                         intra_doc_results: List[Any]) -> List[Any]:
        """Execute Layer 4: Cross-Source Verification."""
        from .cross_source_verify import CrossSourceVerifier
        verifier = CrossSourceVerifier(self.config)
        return verifier.verify(claims, knowledge_graph, intra_doc_results)
    
    def _execute_layer_5(self, target_query: str,
                         claims: List[Any]) -> Dict[str, Any]:
        """Execute Layer 5: External Signal Corroboration."""
        from .external_signals import ExternalSignalCorroborator
        corroborator = ExternalSignalCorroborator(self.config)
        return corroborator.corroborate(target_query, claims)
    
    def _execute_layer_6(self, target_query: str,
                         claims: List[Any],
                         knowledge_graph: Any,
                         intra_doc_results: List[Any],
                         cross_source_results: List[Any],
                         external_signals: Dict[str, Any]) -> Any:
        """Execute Layer 6: Hypothesis Matrix Generation."""
        from .hypothesis_matrix import HypothesisMatrixGenerator
        generator = HypothesisMatrixGenerator(self.config)
        return generator.generate(
            target_query=target_query,
            claims=claims,
            knowledge_graph=knowledge_graph,
            intra_doc_results=intra_doc_results,
            cross_source_results=cross_source_results,
            external_signals=external_signals
        )
    
    def get_progress(self) -> Dict[str, Any]:
        """Get current pipeline progress."""
        return {
            "current_stage": self.state.current_stage.value,
            "completed_stages": [s.value for s in self.state.completed_stages],
            "progress_percentage": len(self.state.completed_stages) / 6 * 100,
            "errors": self.state.errors
        }


def test_pipeline():
    """[SANITY_CHECK] Test pipeline orchestration."""
    from .model import AutoVerifierConfig
    
    config = AutoVerifierConfig()
    pipeline = VerificationPipeline(config)
    
    # Test state initialization
    assert pipeline.state.current_stage == PipelineStage.LAYER_1_CORPUS
    
    # Test progress tracking
    progress = pipeline.get_progress()
    assert "current_stage" in progress
    assert "progress_percentage" in progress
    
    print("✓ Verification pipeline tests passed")


if __name__ == "__main__":
    test_pipeline()
