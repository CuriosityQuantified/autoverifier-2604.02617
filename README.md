# AutoVerifier: An Agentic Automated Verification Framework Using Large Language Models

**Paper:** AutoVerifier: An Agentic Automated Verification Framework Using Large Language Models  
**Authors:** Yuntao Du, Minh Dinh, Kaiyuan Zhang, Ninghui Li (TruSeLLM Team, Purdue University)  
**arXiv:** [2604.02617](https://arxiv.org/abs/2604.02617)  
**Winner:** 2025-2026 Radiance Technologies Innovation Bowl

## Citation

```bibtex
@article{du2026autoverifier,
  title={AutoVerifier: An Agentic Automated Verification Framework Using Large Language Models},
  author={Du, Yuntao and Dinh, Minh and Zhang, Kaiyuan and Li, Ninghui},
  journal={arXiv preprint arXiv:2604.02617},
  year={2026}
}
```

## Paper Summary

AutoVerifier is an LLM-based agentic framework that automates end-to-end verification of technical claims without requiring domain expertise. The framework addresses the verification gap between surface-level factual accuracy and deeper methodological validity in Scientific and Technical Intelligence (S&TI) analysis.

### Core Innovation

AutoVerifier decomposes every technical assertion into structured **claim triples** of the form **(Subject, Predicate, Object)**, constructing knowledge graphs that enable structured reasoning rather than free-text inference.

### Six-Layer Verification Pipeline

1. **Layer 1: Corpus Construction & Ingestion** - Assembles comprehensive, bias-aware corpora from diverse sources with quality scoring
2. **Layer 2: Entity & Claim Extraction** - Identifies entities and decomposes claims into structured triples with provenance classification
3. **Layer 3: Intra-Document Verification** - Audits documents for internal consistency using NLI-style reasoning
4. **Layer 4: Cross-Source Verification** - Triangulates claims across independent sources, detecting contradictions and citation distortions
5. **Layer 5: External Signal Corroboration** - Contextualizes technical claims against financial, commercial, and strategic signals
6. **Layer 6: Hypothesis Matrix & Reporting** - Produces final intelligence assessment with confidence scoring and maturity ratings

## Quick Start

```python
from src.model import AutoVerifier
from src.config import AutoVerifierConfig

# Initialize configuration
config = AutoVerifierConfig.from_yaml("configs/base.yaml")

# Create verifier instance
verifier = AutoVerifier(config)

# Run verification on a target claim
result = verifier.verify(
    target_query="Does the paper achieve true runtime quantum advantage?",
    target_document="path/to/paper.pdf"
)

# Access hypothesis matrix
print(result.hypothesis_matrix)
```

## Installation

```bash
pip install -r requirements.txt
```

## Repository Structure

```
autoverifier-2604.02617/
├── README.md                    # This file
├── REPRODUCTION_NOTES.md        # Detailed ambiguity audit
├── requirements.txt             # Pinned dependencies
├── configs/
│   └── base.yaml               # Hyperparameters with [SPECIFIED]/[UNSPECIFIED] tags
├── src/                        # Core implementation
│   ├── model.py               # Main AutoVerifier orchestrator
│   ├── claim_extraction.py    # (S, P, O) triple extraction §2.2
│   ├── knowledge_graph.py     # Knowledge graph construction §1
│   ├── verification_pipeline.py # Six-layer pipeline orchestration §2
│   ├── corpus_ingestion.py    # Layer 1: Corpus construction §2.1
│   ├── entity_extraction.py   # Layer 2: Entity extraction §2.2
│   ├── intra_doc_verify.py    # Layer 3: Intra-document verification §2.3
│   ├── cross_source_verify.py # Layer 4: Cross-source verification §2.4
│   ├── external_signals.py    # Layer 5: External signal corroboration §2.5
│   ├── hypothesis_matrix.py   # Layer 6: Hypothesis generation §2.6
│   └── utils.py               # Shared utilities
└── notebooks/
    └── walkthrough.ipynb      # Pedagogical walkthrough
```

## Key Implementation Notes

### Claim Triples (S, P, O)

The fundamental data structure is the claim triple:
- **Subject**: The entity being described (e.g., "BF-DCQO algorithm")
- **Predicate**: The relationship or property (e.g., "achieves runtime advantage over")
- **Object**: The target entity or value (e.g., "classical Simulated Annealing")

### Provenance Classification (5-Tier Hierarchy) §2.2

| Level | Description |
|-------|-------------|
| 1 | Experimental Data - Physical system measurements |
| 2 | Simulation Result - Computational simulations |
| 3 | Theoretical Estimate - Analytical models/proofs |
| 4 | Citation of Another Work - External results |
| 5 | Author Assertion - No direct supporting evidence |

### NLI-Style Reasoning §2.3, §2.4

Uses Natural Language Inference to classify evidence as:
- **Supports**: Evidence entails the claim
- **Contradicts**: Evidence contradicts the claim
- **Neutral**: Evidence is neutral to the claim

## Case Study Results

The framework was validated on a contested quantum computing claim (BF-DCQO runtime advantage), where it:
- Identified overclaims and metric inconsistencies
- Traced cross-source contradictions to three root causes
- Uncovered undisclosed commercial conflicts of interest
- Produced a final assessment of "Likely Hallucination" for the advantage claim

See [REPRODUCTION_NOTES.md](REPRODUCTION_NOTES.md) for detailed implementation decisions.
