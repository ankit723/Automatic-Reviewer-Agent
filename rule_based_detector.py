"""
Rule-based detector for identifying ambiguous and incomplete requirements.
"""

import re
from typing import List, Dict, Tuple
from config import (
    VAGUE_TERMS,
    AMBIGUOUS_PATTERNS,
    INCOMPLETE_INDICATORS,
    MISSING_INFO_PATTERNS,
    COMPLETENESS_CRITERIA,
    SCORING_WEIGHTS,
)


class RuleBasedDetector:
    """Rule-based system for detecting ambiguity and incompleteness in requirements."""
    
    def __init__(self):
        self.vague_terms = self._flatten_vague_terms()
        self.ambiguous_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in AMBIGUOUS_PATTERNS]
        self.missing_info_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in MISSING_INFO_PATTERNS]
        
    def _flatten_vague_terms(self) -> Dict[str, List[str]]:
        """Flatten vague terms dictionary for easier searching."""
        return VAGUE_TERMS
    
    def detect_vague_terms(self, text: str) -> List[Dict]:
        """Detect vague terms in the requirement text."""
        findings = []
        text_lower = text.lower()
        
        for category, terms in self.vague_terms.items():
            for term in terms:
                pattern = r'\b' + re.escape(term) + r'\b'
                matches = re.finditer(pattern, text_lower, re.IGNORECASE)
                for match in matches:
                    findings.append({
                        "type": "vague_term",
                        "category": category,
                        "term": term,
                        "position": match.start(),
                        "severity": "medium",
                        "suggestion": f"Replace '{term}' with a specific, measurable criterion"
                    })
        
        return findings
    
    def detect_ambiguous_patterns(self, text: str) -> List[Dict]:
        """Detect ambiguous patterns in the requirement text."""
        findings = []
        
        for i, pattern in enumerate(self.ambiguous_patterns):
            matches = pattern.finditer(text)
            for match in matches:
                findings.append({
                    "type": "ambiguous_pattern",
                    "pattern_index": i,
                    "matched_text": match.group(0),
                    "position": match.start(),
                    "severity": "high",
                    "suggestion": "Clarify the condition or constraint with specific criteria"
                })
        
        return findings
    
    def detect_incomplete_indicators(self, text: str) -> List[Dict]:
        """Detect incomplete requirement indicators."""
        findings = []
        text_lower = text.lower()
        
        for indicator in INCOMPLETE_INDICATORS:
            if indicator.lower() in text_lower:
                # Find all occurrences
                pattern = r'\b' + re.escape(indicator.lower()) + r'\b'
                matches = re.finditer(pattern, text_lower)
                for match in matches:
                    findings.append({
                        "type": "incomplete_indicator",
                        "indicator": indicator,
                        "position": match.start(),
                        "severity": "high",
                        "suggestion": f"Replace '{indicator}' with specific details or remove placeholder"
                    })
        
        return findings
    
    def detect_missing_info(self, text: str) -> List[Dict]:
        """Detect missing information patterns."""
        findings = []
        
        for i, pattern in enumerate(self.missing_info_patterns):
            matches = pattern.finditer(text)
            for match in matches:
                findings.append({
                    "type": "missing_info",
                    "pattern_index": i,
                    "matched_text": match.group(0),
                    "position": match.start(),
                    "severity": "medium",
                    "suggestion": "Specify the missing information explicitly"
                })
        
        return findings
    
    def check_completeness(self, text: str) -> Dict:
        """Check if requirement has all necessary components."""
        issues = []
        text_lower = text.lower()
        
        # Check for subject (noun phrase)
        if not re.search(r'\b(?:the|a|an|system|user|application|component)\s+\w+', text_lower):
            issues.append("Missing clear subject")
        
        # Check for action verb
        action_verbs = ['shall', 'should', 'must', 'will', 'can', 'may', 'supports', 'provides', 'allows', 'enables']
        has_action = any(re.search(r'\b' + verb + r'\b', text_lower) for verb in action_verbs)
        if not has_action:
            issues.append("Missing clear action verb")
        
        # Check for object (what is acted upon)
        if not re.search(r'\b(?:that|which|what|who|where)\b', text_lower) and len(text.split()) < 5:
            issues.append("Requirement may be missing object specification")
        
        return {
            "is_complete": len(issues) == 0,
            "issues": issues,
            "completeness_score": max(0, 1 - (len(issues) * 0.3))
        }
    
    def calculate_ambiguity_score(self, findings: List[Dict]) -> float:
        """Calculate overall ambiguity score based on findings."""
        if not findings:
            return 0.0
        
        score = 0.0
        for finding in findings:
            severity_weight = {"low": 0.2, "medium": 0.5, "high": 0.8}.get(finding.get("severity", "medium"), 0.5)
            type_weight = SCORING_WEIGHTS.get(finding.get("type", ""), 0.1)
            score += severity_weight * type_weight
        
        return min(1.0, score)
    
    def review(self, requirement: str) -> Dict:
        """Complete review of a requirement using all rule-based detectors."""
        findings = []
        
        # Run all detectors
        findings.extend(self.detect_vague_terms(requirement))
        findings.extend(self.detect_ambiguous_patterns(requirement))
        findings.extend(self.detect_incomplete_indicators(requirement))
        findings.extend(self.detect_missing_info(requirement))
        
        # Check completeness
        completeness = self.check_completeness(requirement)
        
        # Calculate scores
        ambiguity_score = self.calculate_ambiguity_score(findings)
        
        # Determine if requirement should be flagged
        should_flag = (
            ambiguity_score > 0.3 or
            not completeness["is_complete"] or
            any(f.get("severity") == "high" for f in findings)
        )
        
        return {
            "requirement": requirement,
            "should_flag": should_flag,
            "ambiguity_score": ambiguity_score,
            "completeness": completeness,
            "findings": findings,
            "total_issues": len(findings) + len(completeness["issues"])
        }

