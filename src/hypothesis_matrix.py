"""
Hypothesis Matrix: Layer 6 Implementation
§2.6 "Layer 6: Hypothesis Matrix and Reporting"
§2.6 "Produces the intelligence assessment"
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Tuple
from enum import Enum
from datetime import datetime


class ConfidenceLevel(Enum):
    """
    Qualitative confidence levels.
    
    §2.6 "Confidence is estimated as a qualitative level (Low, Medium, High) 
          based on semantic entropy"
    """
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class HypothesisLabel(Enum):
    """
    Final hypothesis classification labels.
    
    §2.6 "final label of Supported, Needs Review, or Likely Hallucination"
    """
    SUPPORTED = "Supported"
    NEEDS_REVIEW = "Needs Review"
    LIKELY_HALLUCINATION = "Likely Hallucination"


@dataclass
class Hypothesis:
    """
    Individual hypothesis with full evidence profile.
    
    §2.6 "each row contains a hypothesis, supporting evidence, cross-source 
          consistency, confidence level, counter-hypotheses, and a final label"
    """
    hypothesis_id: str
    statement: str
    supporting_evidence: List[str] = field(default_factory=list)
    cross_source_consistency: float = 0.0  # [0, 1]
    confidence_level: ConfidenceLevel = ConfidenceLevel.MEDIUM
    confidence_score: float = 0.0  # Semantic entropy-based
    counter_hypotheses: List[str] = field(default_factory=list)
    final_label: HypothesisLabel = HypothesisLabel.NEEDS_REVIEW
    provenance_level: int = 5  # 1-5 from Layer 2
    technology_readiness_level: Optional[int] = None  # TRL 1-9


@dataclass
class HypothesisMatrix:
    """
    Complete hypothesis matrix with all assessments.
    
    §2.6 "output is a hypothesis matrix where each row contains a hypothesis..."
    """
    target_query: str
    hypotheses: List[Hypothesis] = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.now)
    
    @property
    def supported_count(self) -> int:
        """Count of supported hypotheses."""
        return sum(1 for h in self.hypotheses 
                  if h.final_label == HypothesisLabel.SUPPORTED)
    
    @property
    def hallucination_count(self) -> int:
        """Count of likely hallucinations."""
        return sum(1 for h in self.hypotheses 
                  if h.final_label == HypothesisLabel.LIKELY_HALLUCINATION)
    
    @property
    def alpha_signals_detected(self) -> List[str]:
        """
        Detect alpha signals where all layers converge positively.
        
        §2.6 "technology maturity assessment that flags alpha signals where 
              all layers converge positively"
        
        [UNSPECIFIED] Alpha signal detection criteria
        """
        alpha_signals = []
        for h in self.hypotheses:
            if (h.final_label == HypothesisLabel.SUPPORTED and 
                h.confidence_level == ConfidenceLevel.HIGH and
                h.cross_source_consistency > 0.8 and
                h.provenance_level <= 2):  # Experimental or Simulation
                alpha_signals.append(h.hypothesis_id)
        return alpha_signals


@dataclass
class VerificationResult:
    """
    Complete verification result.
    
    §2.6 "accompanied by a technology maturity assessment"
    """
    target_query: str
    hypothesis_matrix: HypothesisMatrix
    overall_trl: Optional[int] = None  # Technology Readiness Level
    overall_assessment: str = ""
    key_findings: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)


class HypothesisMatrixGenerator:
    """
    Layer 6: Hypothesis Matrix and Reporting.
    
    §2.6 "This final layer produces the intelligence assessment. It aggregates 
          each claim triple's provenance level (Layer 2), consistency verdict 
          (Layer 3), cross-source consensus (Layer 4), and entity-level signals 
          (Layer 5) into a unified evidence profile"
    """
    
    def __init__(self, config: Any):
        """
        Initialize hypothesis matrix generator.
        
        Args:
            config: Configuration with LLM parameters
        """
        self.config = config
        # [UNSPECIFIED] LLM for hypothesis generation
        self.llm_client = None
    
    def generate(self, target_query: str,
                 claims: List[Any],
                 knowledge_graph: Any,
                 intra_doc_results: List[Any],
                 cross_source_results: List[Any],
                 external_signals: Dict[str, Any]) -> VerificationResult:
        """
        Generate final hypothesis matrix and verification result.
        
        §2.6 "aggregates... into a unified evidence profile"
        
        Args:
            target_query: The original verification query
            claims: All extracted claim triples
            knowledge_graph: Built knowledge graph
            intra_doc_results: Results from Layer 3
            cross_source_results: Results from Layer 4
            external_signals: Entity signal profiles from Layer 5
            
        Returns:
            VerificationResult with hypothesis matrix and assessment
        """
        # Generate hypotheses via Chain-of-Thought
        # §2.6 "generates testable hypotheses via Chain-of-Thought prompting [34]"
        hypotheses = self._generate_hypotheses(target_query, claims, knowledge_graph)
        
        # Generate adversarial counter-hypotheses
        # §2.6 "adversarial counter-hypotheses by exploring alternative 
        #       reasoning paths [38]"
        for hypothesis in hypotheses:
            hypothesis.counter_hypotheses = self._generate_counter_hypotheses(
                hypothesis, claims
            )
        
        # Estimate confidence via semantic entropy
        # §2.6 "Confidence is estimated... based on semantic entropy [21]"
        for hypothesis in hypotheses:
            hypothesis.confidence_level, hypothesis.confidence_score = \
                self._estimate_confidence(hypothesis, claims)
        
        # Determine final labels
        for hypothesis in hypotheses:
            hypothesis.final_label = self._determine_final_label(
                hypothesis, intra_doc_results, cross_source_results, external_signals
            )
        
        # Assess technology readiness level
        # §2.6 "technology maturity assessment"
        overall_trl = self._assess_trl(hypotheses, claims)
        
        # Build hypothesis matrix
        matrix = HypothesisMatrix(
            target_query=target_query,
            hypotheses=hypotheses
        )
        
        # Generate overall assessment
        assessment = self._generate_assessment(matrix, external_signals)
        
        return VerificationResult(
            target_query=target_query,
            hypothesis_matrix=matrix,
            overall_trl=overall_trl,
            overall_assessment=assessment,
            key_findings=self._extract_key_findings(matrix),
            limitations=self._identify_limitations(matrix)
        )
    
    def _generate_hypotheses(self, target_query: str,
                            claims: List[Any],
                            knowledge_graph: Any) -> List[Hypothesis]:
        """
        Generate testable hypotheses from claims.
        
        §2.6 "generates testable hypotheses via Chain-of-Thought prompting [34]"
        
        [PARTIALLY_SPECIFIED] Paper cites Chain-of-Thought [34]
        """
        hypotheses = []
        
        # [UNSPECIFIED] Hypothesis generation methodology
        # Alternatives: One per claim, grouped by entity, synthesized across claims
        
        for i, claim in enumerate(claims):
            # [ASSUMPTION] Generate simple hypothesis from each claim
            hypothesis = Hypothesis(
                hypothesis_id=f"h-{i:03d}",
                statement=self._claim_to_hypothesis(claim),
                provenance_level=claim.provenance_level if hasattr(claim, 'provenance_level') else 5
            )
            hypotheses.append(hypothesis)
        
        return hypotheses
    
    def _claim_to_hypothesis(self, claim: Any) -> str:
        """Convert claim triple to hypothesis statement."""
        # [ASSUMPTION] Simple formatting
        if hasattr(claim, 'subject') and hasattr(claim, 'predicate') and hasattr(claim, 'object'):
            return f"{claim.subject} {claim.predicate} {claim.object}"
        return str(claim)
    
    def _generate_counter_hypotheses(self, hypothesis: Hypothesis,
                                     claims: List[Any]) -> List[str]:
        """
        Generate adversarial counter-hypotheses.
        
        §2.6 "adversarial counter-hypotheses by exploring alternative 
              reasoning paths [38]"
        
        [PARTIALLY_SPECIFIED] Paper cites Tree of Thoughts [38]
        Quote: "exploring alternative reasoning paths [38]"
        """
        # [UNSPECIFIED] Counter-hypothesis generation
        # Alternatives: Negation, alternative causal paths, confounding factors
        
        counter = f"It is not the case that {hypothesis.statement}"
        return [counter]
    
    def _estimate_confidence(self, hypothesis: Hypothesis,
                            claims: List[Any]) -> Tuple[ConfidenceLevel, float]:
        """
        Estimate confidence via semantic entropy.
        
        §2.6 "Confidence is estimated as a qualitative level (Low, Medium, High) 
              based on semantic entropy [21] across multiple generations and 
              agreement among independent LLMs"
        
        [PARTIALLY_SPECIFIED] Paper cites Kuhn et al. [21] for semantic entropy
        Quote: "based on semantic entropy [21] across multiple generations"
        """
        # [UNSPECIFIED] Semantic entropy calculation
        # Alternatives: Token-level entropy, sequence-level entropy, embedding entropy
        
        # [ASSUMIFIED] Placeholder - actual implementation would require
        # multiple LLM generations and entropy calculation
        
        # Example from paper §4.5: "Supported findings show low semantic entropy (0.12)"
        entropy = 0.5  # [UNSPECIFIED] Midpoint default
        
        # Map entropy to confidence level
        # [UNSPECIFIED] Thresholds not specified
        if entropy < 0.2:
            return ConfidenceLevel.HIGH, 1.0 - entropy
        elif entropy < 0.5:
            return ConfidenceLevel.MEDIUM, 1.0 - entropy
        else:
            return ConfidenceLevel.LOW, 1.0 - entropy
    
    def _determine_final_label(self, hypothesis: Hypothesis,
                              intra_doc_results: List[Any],
                              cross_source_results: List[Any],
                              external_signals: Dict[str, Any]) -> HypothesisLabel:
        """
        Determine final label for hypothesis.
        
        §2.6 "final label of Supported, Needs Review, or Likely Hallucination"
        """
        # [UNSPECIFIED] Label decision logic
        # Alternatives: Rule-based, classifier, LLM-based
        
        # [ASSUMPTION] Simple heuristic based on available signals
        score = 0.0
        
        # Provenance bonus (lower is better)
        score += (5 - hypothesis.provenance_level) * 0.1
        
        # Cross-source consistency bonus
        score += hypothesis.cross_source_consistency * 0.3
        
        # Confidence bonus
        if hypothesis.confidence_level == ConfidenceLevel.HIGH:
            score += 0.3
        elif hypothesis.confidence_level == ConfidenceLevel.MEDIUM:
            score += 0.15
        
        # Map score to label
        # [UNSPECIFIED] Thresholds not specified
        if score > 0.7:
            return HypothesisLabel.SUPPORTED
        elif score > 0.4:
            return HypothesisLabel.NEEDS_REVIEW
        else:
            return HypothesisLabel.LIKELY_HALLUCINATION
    
    def _assess_trl(self, hypotheses: List[Hypothesis],
                   claims: List[Any]) -> Optional[int]:
        """
        Assess Technology Readiness Level.
        
        §2.6 "technology maturity assessment"
        §4.5 "Overall maturity. TRL 4-5 (Experimental to Early Commercial)"
        
        [PARTIALLY_SPECIFIED] Paper cites Mankins [25] for TRL
        Quote: "Technology Readiness Level (TRL) [25]"
        """
        # [UNSPECIFIED] TRL assessment methodology
        # Alternatives: Rule-based from provenance, LLM assessment, evidence-based
        
        # TRL scale per NASA/Mankins:
        # 1-3: Concept/Proof of concept
        # 4-5: Validation in lab/relevant environment
        # 6-7: Demo in relevant/operational environment
        # 8-9: Qualified/Flight proven
        
        # [ASSUMPTION] Estimate from provenance levels
        provenance_scores = [h.provenance_level for h in hypotheses]
        avg_provenance = sum(provenance_scores) / len(provenance_scores) if provenance_scores else 5
        
        # Map provenance to TRL
        # Level 1 (Experimental) -> TRL 4-5
        # Level 5 (Assertion) -> TRL 1-2
        if avg_provenance <= 2:
            return 5
        elif avg_provenance <= 3:
            return 4
        else:
            return 3
    
    def _generate_assessment(self, matrix: HypothesisMatrix,
                            external_signals: Dict[str, Any]) -> str:
        """Generate overall assessment text."""
        parts = [
            f"Verification of: {matrix.target_query}",
            f"Total hypotheses: {len(matrix.hypotheses)}",
            f"Supported: {matrix.supported_count}",
            f"Likely hallucinations: {matrix.hallucination_count}",
        ]
        
        if matrix.alpha_signals_detected:
            parts.append(f"Alpha signals detected: {len(matrix.alpha_signals_detected)}")
        
        return "\n".join(parts)
    
    def _extract_key_findings(self, matrix: HypothesisMatrix) -> List[str]:
        """Extract key findings from hypothesis matrix."""
        findings = []
        
        for h in matrix.hypotheses:
            if h.final_label == HypothesisLabel.SUPPORTED:
                findings.append(f"Supported: {h.statement}")
            elif h.final_label == HypothesisLabel.LIKELY_HALLUCINATION:
                findings.append(f"Questionable: {h.statement}")
        
        return findings
    
    def _identify_limitations(self, matrix: HypothesisMatrix) -> List[str]:
        """Identify limitations of the verification."""
        limitations = []
        
        # Check for low confidence hypotheses
        low_conf = sum(1 for h in matrix.hypotheses 
                      if h.confidence_level == ConfidenceLevel.LOW)
        if low_conf > 0:
            limitations.append(f"{low_conf} hypotheses had low confidence")
        
        return limitations


def test_hypothesis_matrix():
    """[SANITY_CHECK] Test hypothesis matrix generation."""
    from .model import AutoVerifierConfig
    
    config = AutoVerifierConfig()
    generator = HypothesisMatrixGenerator(config)
    
    # Test confidence levels
    assert ConfidenceLevel.HIGH.value == "High"
    assert ConfidenceLevel.MEDIUM.value == "Medium"
    
    # Test hypothesis labels
    assert HypothesisLabel.SUPPORTED.value == "Supported"
    assert HypothesisLabel.LIKELY_HALLUCINATION.value == "Likely Hallucination"
    
    # Test matrix properties
    h1 = Hypothesis(
        hypothesis_id="h-001",
        statement="Test hypothesis 1",
        final_label=HypothesisLabel.SUPPORTED,
        confidence_level=ConfidenceLevel.HIGH,
        provenance_level=1
    )
    h2 = Hypothesis(
        hypothesis_id="h-002",
        statement="Test hypothesis 2",
        final_label=HypothesisLabel.LIKELY_HALLUCINATION,
        confidence_level=ConfidenceLevel.LOW,
        provenance_level=5
    )
    
    matrix = HypothesisMatrix(
        target_query="Test query",
        hypotheses=[h1, h2]
    )
    
    assert matrix.supported_count == 1
    assert matrix.hallucination_count == 1
    
    print("✓ Hypothesis matrix tests passed")


if __name__ == "__main__":
    test_hypothesis_matrix()
