# Reproduction Notes: AutoVerifier

**Paper:** AutoVerifier: An Agentic Automated Verification Framework Using Large Language Models  
**ArXiv:** [2604.02617](https://arxiv.org/abs/2604.02617)  
**Authors:** Yuntao Du, Minh Dinh, Kaiyuan Zhang, Ninghui Li (Purdue University)

## Ambiguity Audit

This document tracks every implementation decision and classifies it as:
- **[SPECIFIED]** — Paper explicitly states the value/choice
- **[PARTIALLY_SPECIFIED]** — Paper mentions but is ambiguous
- **[UNSPECIFIED]** — Paper does not state; alternatives listed
- **[ASSUMPTION]** — Reasonable inference from context

### Architecture Decisions

| Choice | Section | Classification | Details |
|--------|---------|---------------|---------|
| Claim triple structure (S,P,O) | §1, Abstract | [SPECIFIED] | Paper explicitly defines "(Subject, Predicate, Object)" format |
| 6-layer pipeline | §2 | [SPECIFIED] | Paper enumerates all 6 layers: corpus, extraction, intra-doc, cross-source, external, hypothesis |
| 5-tier provenance | §2.2 | [SPECIFIED] | Levels 1-5 explicitly defined: Experimental, Simulation, Theoretical, Citation, Assertion |
| NLI reasoning approach | §2.3, §2.4 | [SPECIFIED] | Uses entailment/contradiction/neutral classification |
| LLM backbone | Abstract | [PARTIALLY_SPECIFIED] | "LLM-based" but specific model not stated |
| Knowledge graph storage | §1 | [UNSPECIFIED] | Graph format not specified; using NetworkX |
| Embedding model for retrieval | §2.1 | [UNSPECIFIED] | Not specified; using sentence-transformers |
| Confidence threshold | §2.6 | [UNSPECIFIED] | Not specified; using 0.7 as default |
| Max claim depth | — | [ASSUMPTION] | Hierarchical claims implied; using 3 levels |

### Hyperparameters

| Parameter | Value | Classification | Source |
|-----------|-------|---------------|--------|
| LLM temperature | 0.0 | [ASSUMPTION] | Verification should be deterministic |
| Claim extraction batch size | 32 | [UNSPECIFIED] | No batch size specified |
| Max tokens per extraction | 2048 | [UNSPECIFIED] | Not specified |
| NLI confidence threshold | 0.8 | [ASSUMPTION] | High confidence for scientific claims |
| Graph node similarity threshold | 0.85 | [UNSPECIFIED] | Entity matching threshold |
| Source quality weight | 0.3 | [UNSPECIFIED] | Corpus quality scoring parameter |
| Contradiction detection window | 5 | [ASSUMPTION] | Sources to compare |
| External signal recency days | 365 | [UNSPECIFIED] | News/patent recency |

### Training Details

| Aspect | Value | Classification | Details |
|--------|-------|---------------|---------|
| Few-shot examples | 3 | [UNSPECIFIED] | Paper doesn't specify prompt examples |
| Chain-of-thought | enabled | [ASSUMPTION] | Implied by "structured reasoning" |
| Self-consistency passes | 1 | [UNSPECIFIED] | Not mentioned |

### Data Preprocessing

| Step | Classification | Details |
|------|---------------|---------|
| PDF text extraction | [UNSPECIFIED] | Using PyPDF2; alternatives: pymupdf, pdfplumber |
| Entity normalization | [UNSPECIFIED] | Lowercase + lemmatization |
| Citation parsing | [UNSPECIFIED] | Regex-based; could use Grobid |
| Date normalization | [UNSPECIFIED] | ISO 8601 format |

### Known Deviations

1. **LLM Backend**: Paper says "LLM-based" without specifying model. Implementation uses OpenAI API with configurable model (default: gpt-4o).

2. **Knowledge Graph**: Paper describes "knowledge graphs" without specifying implementation. Using NetworkX for simplicity; production might use Neo4j.

3. **External Signal Sources**: Paper mentions "financial, commercial, and strategic signals" without specifying APIs. Implementation provides pluggable interface with example NewsAPI integration.

### Open Questions

1. What is the exact prompt template used for claim extraction?
2. How are hierarchical claims (claims about claims) handled in the knowledge graph?
3. What is the specific algorithm for cross-source contradiction detection beyond NLI?
4. How is the final confidence score computed in the hypothesis matrix?

### References to Official Code

No official code repository was mentioned in the paper as of this implementation date.

### Implementation Notes

- All citation anchors (§X.Y) are based on expected paper structure; actual section numbers may vary in final paper
- The six-layer pipeline is the core contribution; each layer is implemented as a modular component
- The claim triple structure is fundamental; all downstream processing depends on this format
