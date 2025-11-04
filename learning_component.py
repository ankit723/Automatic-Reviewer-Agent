"""
Learning-based component for pattern detection and improvement through feedback.
"""

import re
import json
import os
from typing import List, Dict, Tuple
from collections import defaultdict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from config import LEARNING_PARAMS


class LearningComponent:
    """Learning-based component that improves through feedback."""
    
    def __init__(self, feedback_file: str = "feedback_data.json"):
        self.feedback_file = feedback_file
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english', ngram_range=(1, 2))
        self.feedback_history = []
        self.pattern_confidence = defaultdict(float)
        self.load_feedback()
        
    def load_feedback(self):
        """Load feedback history from file."""
        if os.path.exists(self.feedback_file):
            try:
                with open(self.feedback_file, 'r') as f:
                    data = json.load(f)
                    self.feedback_history = data.get("feedback_history", [])
                    self.pattern_confidence = defaultdict(float, data.get("pattern_confidence", {}))
            except Exception as e:
                print(f"Warning: Could not load feedback data: {e}")
                self.feedback_history = []
                self.pattern_confidence = defaultdict(float)
    
    def save_feedback(self):
        """Save feedback history to file."""
        try:
            data = {
                "feedback_history": self.feedback_history,
                "pattern_confidence": dict(self.pattern_confidence)
            }
            with open(self.feedback_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save feedback data: {e}")
    
    def learn_from_feedback(self, requirement: str, original_findings: List[Dict], 
                           user_corrections: Dict, is_correct: bool):
        """Learn from user feedback to improve detection."""
        feedback_entry = {
            "requirement": requirement,
            "original_findings": original_findings,
            "user_corrections": user_corrections,
            "is_correct": is_correct,
            "timestamp": str(os.path.getmtime(self.feedback_file) if os.path.exists(self.feedback_file) else 0)
        }
        
        self.feedback_history.append(feedback_entry)
        
        # Update pattern confidence based on feedback
        if is_correct:
            # If feedback confirms findings, increase confidence
            for finding in original_findings:
                pattern_key = f"{finding.get('type', 'unknown')}_{finding.get('severity', 'medium')}"
                self.pattern_confidence[pattern_key] = min(1.0, 
                    self.pattern_confidence[pattern_key] + LEARNING_PARAMS["feedback_weight"])
        else:
            # If feedback contradicts, decrease confidence
            for finding in original_findings:
                pattern_key = f"{finding.get('type', 'unknown')}_{finding.get('severity', 'medium')}"
                self.pattern_confidence[pattern_key] = max(0.0,
                    self.pattern_confidence[pattern_key] - LEARNING_PARAMS["feedback_weight"])
        
        # Apply user corrections
        if user_corrections:
            for correction in user_corrections.get("additions", []):
                pattern_key = f"{correction.get('type', 'unknown')}_{correction.get('severity', 'medium')}"
                self.pattern_confidence[pattern_key] = min(1.0,
                    self.pattern_confidence[pattern_key] + LEARNING_PARAMS["feedback_weight"] * 0.5)
            
            for correction in user_corrections.get("removals", []):
                pattern_key = f"{correction.get('type', 'unknown')}_{correction.get('severity', 'medium')}"
                self.pattern_confidence[pattern_key] = max(0.0,
                    self.pattern_confidence[pattern_key] - LEARNING_PARAMS["feedback_weight"] * 0.5)
        
        self.save_feedback()
    
    def find_similar_requirements(self, requirement: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Find similar requirements from feedback history."""
        if not self.feedback_history:
            return []
        
        # Extract requirements from feedback history
        historical_requirements = [entry["requirement"] for entry in self.feedback_history]
        
        if len(historical_requirements) < 2:
            return []
        
        try:
            # Vectorize all requirements
            all_requirements = historical_requirements + [requirement]
            vectors = self.vectorizer.fit_transform(all_requirements)
            
            # Calculate similarity with the new requirement
            new_vector = vectors[-1:]
            historical_vectors = vectors[:-1]
            
            similarities = cosine_similarity(new_vector, historical_vectors)[0]
            
            # Get top k similar requirements
            top_indices = np.argsort(similarities)[::-1][:top_k]
            similar_requirements = [
                (historical_requirements[i], float(similarities[i]))
                for i in top_indices
                if similarities[i] >= LEARNING_PARAMS["min_similarity_threshold"]
            ]
            
            return similar_requirements
        except Exception as e:
            print(f"Warning: Error finding similar requirements: {e}")
            return []
    
    def enhance_findings_with_learning(self, requirement: str, 
                                      rule_based_findings: List[Dict]) -> List[Dict]:
        """Enhance rule-based findings using learned patterns."""
        enhanced_findings = rule_based_findings.copy()
        
        # Find similar requirements
        similar_reqs = self.find_similar_requirements(requirement)
        
        if similar_reqs:
            # Extract patterns from similar requirements
            for similar_req, similarity in similar_reqs:
                # Find corresponding feedback entry
                for entry in self.feedback_history:
                    if entry["requirement"] == similar_req:
                        # Apply learned patterns with confidence weighting
                        if entry.get("is_correct", False):
                            for finding in entry.get("original_findings", []):
                                pattern_key = f"{finding.get('type', 'unknown')}_{finding.get('severity', 'medium')}"
                                confidence = self.pattern_confidence.get(pattern_key, 0.5)
                                
                                if confidence >= LEARNING_PARAMS["pattern_confidence_threshold"]:
                                    # Check if similar pattern exists in current requirement
                                    if self._check_pattern_exists(requirement, finding):
                                        enhanced_findings.append({
                                            **finding,
                                            "source": "learned_pattern",
                                            "similarity": similarity,
                                            "confidence": confidence
                                        })
        
        return enhanced_findings
    
    def _check_pattern_exists(self, requirement: str, finding: Dict) -> bool:
        """Check if a pattern from finding exists in the requirement."""
        finding_type = finding.get("type", "")
        
        if finding_type == "vague_term":
            term = finding.get("term", "")
            return term.lower() in requirement.lower()
        elif finding_type == "ambiguous_pattern":
            matched_text = finding.get("matched_text", "")
            return matched_text.lower() in requirement.lower()
        elif finding_type == "incomplete_indicator":
            indicator = finding.get("indicator", "")
            return indicator.lower() in requirement.lower()
        
        return False
    
    def get_pattern_confidence(self, finding: Dict) -> float:
        """Get confidence score for a finding based on learned patterns."""
        pattern_key = f"{finding.get('type', 'unknown')}_{finding.get('severity', 'medium')}"
        return self.pattern_confidence.get(pattern_key, 0.5)

