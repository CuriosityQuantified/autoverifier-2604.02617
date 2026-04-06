"""
AutoVerifier: An Agentic Automated Verification Framework
"""

from .model import AutoVerifier, AutoVerifierConfig
from .claim_extraction import ClaimTriple, ClaimExtractor
from .knowledge_graph import KnowledgeGraph, KnowledgeGraphBuilder
from .verification_pipeline import VerificationPipeline
from .hypothesis_matrix import VerificationResult, HypothesisMatrixGenerator

__version__ = "0.1.0"
__all__ = [
    "AutoVerifier",
    "AutoVerifierConfig", 
    "ClaimTriple",
    "ClaimExtractor",
    "KnowledgeGraph",
    "KnowledgeGraphBuilder",
    "VerificationPipeline",
    "VerificationResult",
    "HypothesisMatrixGenerator",
]
