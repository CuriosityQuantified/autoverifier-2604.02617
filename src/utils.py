"""
Shared utilities for AutoVerifier.
Common helper functions used across layers.
"""

import hashlib
import re
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime


def generate_id(text: str, prefix: str = "") -> str:
    """
    Generate unique ID from text content.
    
    [UNSPECIFIED] ID generation strategy
    Alternatives: UUID, incremental counter, content hash
    Implementation: MD5 hash for reproducibility
    """
    hash_value = hashlib.md5(text.encode()).hexdigest()[:12]
    return f"{prefix}{hash_value}" if prefix else hash_value


def normalize_text(text: str) -> str:
    """
    Normalize text for comparison.
    
    [UNSPECIFIED] Normalization strategy
    Alternatives: Lowercase only, stemming, lemmatization
    Implementation: Basic whitespace normalization
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Trim
    text = text.strip()
    return text


def extract_citations(text: str) -> List[str]:
    """
    Extract citation markers from text.
    
    [UNSPECIFIED] Citation extraction format
    Alternatives: [1], (Author 2024), Author et al. 2024
    Implementation: Simple bracket number extraction
    """
    # Match patterns like [1], [12], [1, 2, 3]
    pattern = r'\[([0-9,\s]+)\]'
    matches = re.findall(pattern, text)
    
    citations = []
    for match in matches:
        # Split on comma and clean
        nums = [n.strip() for n in match.split(',')]
        citations.extend(nums)
    
    return citations


def parse_date(date_str: str) -> Optional[datetime]:
    """
    Parse date string to datetime.
    
    [UNSPECIFIED] Date format handling
    Alternatives: Strict ISO format, flexible parsing
    Implementation: Try common formats
    """
    formats = [
        "%Y-%m-%d",
        "%Y-%m",
        "%Y",
        "%B %Y",
        "%b %Y"
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    return None


def calculate_semantic_entropy(generations: List[str]) -> float:
    """
    Calculate semantic entropy across multiple LLM generations.
    
    §2.6 "Confidence is estimated... based on semantic entropy [21]"
    
    [PARTIALLY_SPECIFIED] Paper cites Kuhn et al. [21]
    Quote: "based on semantic entropy [21] across multiple generations"
    
    [UNSPECIFIED] Entropy calculation method
    Alternatives: Token entropy, semantic clustering, embedding variance
    Implementation: Placeholder returning normalized value
    """
    # [ASSUMPTION] Placeholder - actual implementation would require
    # embedding generations and calculating entropy
    if not generations:
        return 1.0  # Maximum uncertainty
    
    # Simple diversity heuristic
    unique = set(normalize_text(g) for g in generations)
    diversity = len(unique) / len(generations)
    
    return diversity  # Higher = more entropy = lower confidence


def jaccard_similarity(str1: str, str2: str) -> float:
    """
    Calculate Jaccard similarity between two strings.
    
    [UNSPECIFIED] Similarity metric for claim alignment
    Alternatives: Cosine similarity, edit distance, semantic similarity
    Implementation: Simple word-based Jaccard
    """
    set1 = set(str1.lower().split())
    set2 = set(str2.lower().split())
    
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    
    return intersection / union if union > 0 else 0.0


def truncate_with_ellipsis(text: str, max_length: int = 100) -> str:
    """Truncate text with ellipsis if too long."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def merge_dicts(base: Dict, update: Dict) -> Dict:
    """
    Recursively merge two dictionaries.
    
    [UNSPECIFIED] Merge strategy for metadata
    Alternatives: Override, append, recursive merge
    Implementation: Recursive merge with list extension
    """
    result = base.copy()
    
    for key, value in update.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        elif key in result and isinstance(result[key], list) and isinstance(value, list):
            result[key] = result[key] + value
        else:
            result[key] = value
    
    return result


def format_claim_triple(subject: str, predicate: str, object: str) -> str:
    """
    Format claim triple for display.
    
    §1 "claim triples of the form (Subject, Predicate, Object)"
    """
    return f"({subject}, {predicate}, {object})"


def provenance_level_to_string(level: int) -> str:
    """
    Convert provenance level number to string.
    
    §2.2 "five-tier hierarchy:
          Level 1 (Experimental Data)
          Level 2 (Simulation Result)
          Level 3 (Theoretical Estimate)
          Level 4 (Citation of Another Work)
          Level 5 (Author Assertion)"
    """
    levels = {
        1: "Experimental Data",
        2: "Simulation Result",
        3: "Theoretical Estimate",
        4: "Citation of Another Work",
        5: "Author Assertion"
    }
    return levels.get(level, "Unknown")


def trl_to_string(trl: int) -> str:
    """
    Convert Technology Readiness Level to description.
    
    §4.5 "Technology Readiness Level (TRL) [25]"
    
    [PARTIALLY_SPECIFIED] NASA TRL scale per Mankins [25]
    """
    descriptions = {
        1: "Basic principles observed",
        2: "Technology concept formulated",
        3: "Experimental proof of concept",
        4: "Technology validated in lab",
        5: "Technology validated in relevant environment",
        6: "Technology demonstrated in relevant environment",
        7: "System prototype demonstration in operational environment",
        8: "System complete and qualified",
        9: "Actual system proven in operational environment"
    }
    return descriptions.get(trl, f"Unknown TRL: {trl}")


def batch_list(items: List[Any], batch_size: int) -> List[List[Any]]:
    """Split list into batches of specified size."""
    return [items[i:i + batch_size] for i in range(0, len(items), batch_size)]


def flatten_list(nested: List[List[Any]]) -> List[Any]:
    """Flatten nested list."""
    return [item for sublist in nested for item in sublist]


# [SANITY_CHECK] Test utilities
def test_utils():
    """Test utility functions."""
    # Test ID generation
    id1 = generate_id("test text", "prefix-")
    assert id1.startswith("prefix-")
    assert len(id1) == 12 + 7
    
    # Test text normalization
    normalized = normalize_text("  multiple   spaces  ")
    assert normalized == "multiple spaces"
    
    # Test citation extraction
    citations = extract_citations("This is shown in [1, 2] and [3].")
    assert "1" in citations
    assert "2" in citations
    assert "3" in citations
    
    # Test Jaccard similarity
    sim = jaccard_similarity("hello world", "hello there world")
    assert 0 < sim < 1
    
    # Test provenance conversion
    assert provenance_level_to_string(1) == "Experimental Data"
    assert provenance_level_to_string(5) == "Author Assertion"
    
    # Test TRL conversion
    assert "Basic principles" in trl_to_string(1)
    assert "proven in operational" in trl_to_string(9)
    
    print("✓ Utility tests passed")


if __name__ == "__main__":
    test_utils()
