"""
Configuration file for requirement review rules and heuristics.
"""

# Vague terms that indicate ambiguity
VAGUE_TERMS = {
    "performance": ["fast", "quick", "rapid", "slow", "efficient", "optimized"],
    "usability": ["user-friendly", "intuitive", "easy", "simple", "convenient"],
    "quality": ["good", "excellent", "high-quality", "reliable", "robust"],
    "quantity": ["many", "several", "some", "few", "adequate", "sufficient"],
    "time": ["soon", "later", "eventually", "timely", "quickly", "immediately"],
    "size": ["large", "small", "big", "tiny", "significant"],
    "frequency": ["often", "frequently", "rarely", "occasionally", "sometimes"],
    "comparison": ["better", "worse", "similar", "comparable"],
    "manner": ["properly", "correctly", "appropriately", "adequately"],
}

# Ambiguous patterns (regex patterns)
AMBIGUOUS_PATTERNS = [
    r"\b(should|must|shall)\s+(?:be|have|support|provide|allow|enable)\s+(?:.*?)\s*(?:as|when|if)\s+(?:.*?)\s*(?:possible|needed|required|appropriate)",
    r"\b(?:when|if)\s+(?:.*?)\s+(?:applicable|necessary|possible)",
    r"\b(?:may|might|could|should)\s+(?:optionally|potentially)",
    r"\b(?:all|every|any)\s+(?:.*?)\s+(?:should|must|can)",
    r"\b(?:ensure|guarantee)\s+(?:that\s+)?(?:.*?)\s+(?:is|are|be)\s+(?:.*?)\s*(?:without|with)\s+(?:specifying|defining)",
]

# Incomplete requirement indicators
INCOMPLETE_INDICATORS = [
    "TBD",  # To Be Determined
    "TBA",  # To Be Announced
    "etc.",
    "...",
    "and so on",
    "and others",
    "similar",
    "as appropriate",
    "as needed",
    "if applicable",
]

# Missing information patterns
MISSING_INFO_PATTERNS = [
    r"(?:.*?)\s+(?:shall|should|must)\s+(?:.*?)\s+(?:but|without)\s+(?:specifying|defining|mentioning|stating)",
    r"(?:.*?)\s+(?:.*?)\s+(?:undefined|unspecified|not specified|not defined)",
]

# Completeness criteria
COMPLETENESS_CRITERIA = {
    "subject": True,  # Requirement should have a clear subject
    "action": True,   # Requirement should specify an action
    "object": True,   # Requirement should specify what is acted upon
    "condition": False,  # Optional: conditions under which requirement applies
    "measurement": False,  # Optional: measurable criteria
}

# Scoring weights
SCORING_WEIGHTS = {
    "vague_terms": 0.3,
    "ambiguous_patterns": 0.25,
    "incomplete_indicators": 0.25,
    "missing_info": 0.2,
}

# Learning component parameters
LEARNING_PARAMS = {
    "min_similarity_threshold": 0.7,
    "feedback_weight": 0.1,
    "pattern_confidence_threshold": 0.6,
}

