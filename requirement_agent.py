"""
Main requirement reviewer agent combining rule-based and learning-based components.
"""

from typing import List, Dict, Optional
from rule_based_detector import RuleBasedDetector
from learning_component import LearningComponent
from feedback_system import FeedbackSystem
from dataset_collector import DatasetCollector


class RequirementReviewerAgent:
    """Hybrid agent for reviewing requirement statements."""
    
    def __init__(self, enable_feedback: bool = True):
        self.rule_detector = RuleBasedDetector()
        self.learning_component = LearningComponent()
        self.feedback_system = FeedbackSystem(self.learning_component) if enable_feedback else None
        self.dataset_collector = DatasetCollector()
        
    def review_requirement(self, requirement: str, use_learning: bool = True) -> Dict:
        """Review a single requirement statement."""
        # Rule-based detection
        rule_result = self.rule_detector.review(requirement)
        
        # Enhance with learning component if enabled
        if use_learning:
            enhanced_findings = self.learning_component.enhance_findings_with_learning(
                requirement,
                rule_result["findings"]
            )
            
            # Update findings with enhanced ones
            rule_result["findings"] = enhanced_findings
            
            # Recalculate scores
            rule_result["ambiguity_score"] = self.rule_detector.calculate_ambiguity_score(enhanced_findings)
            rule_result["should_flag"] = (
                rule_result["ambiguity_score"] > 0.3 or
                not rule_result["completeness"]["is_complete"] or
                any(f.get("severity") == "high" for f in enhanced_findings)
            )
        
        return rule_result
    
    def review_batch(self, requirements: List[str], use_learning: bool = True) -> List[Dict]:
        """Review multiple requirements."""
        results = []
        for req in requirements:
            result = self.review_requirement(req, use_learning)
            results.append(result)
        return results
    
    def review_with_feedback(self, requirement: str) -> Dict:
        """Review requirement and collect feedback for learning."""
        # Perform review
        result = self.review_requirement(requirement, use_learning=True)
        
        # Collect feedback if feedback system is enabled
        if self.feedback_system:
            feedback = self.feedback_system.get_interactive_feedback(
                requirement,
                result["findings"]
            )
            
            # Process feedback
            self.feedback_system.process_feedback(
                requirement,
                result["findings"],
                feedback
            )
        
        return result
    
    def collect_dataset(self, max_requirements: int = 100) -> List[str]:
        """Collect requirement dataset."""
        print("Collecting requirement dataset...")
        requirements = self.dataset_collector.collect_from_zenodo(max_requirements)
        self.dataset_collector.save_dataset(requirements)
        return requirements
    
    def analyze_dataset(self, requirements: Optional[List[str]] = None) -> Dict:
        """Analyze a dataset of requirements."""
        if requirements is None:
            requirements = self.dataset_collector.load_dataset()
            if not requirements:
                print("No dataset found. Collecting new dataset...")
                requirements = self.collect_dataset()
        
        print(f"\nAnalyzing {len(requirements)} requirements...")
        results = self.review_batch(requirements, use_learning=True)
        
        # Generate statistics
        flagged_count = sum(1 for r in results if r["should_flag"])
        total_issues = sum(r["total_issues"] for r in results)
        avg_ambiguity = sum(r["ambiguity_score"] for r in results) / len(results) if results else 0
        
        statistics = {
            "total_requirements": len(requirements),
            "flagged_requirements": flagged_count,
            "flag_percentage": (flagged_count / len(requirements) * 100) if requirements else 0,
            "total_issues_found": total_issues,
            "average_ambiguity_score": avg_ambiguity,
            "requirements_by_severity": {
                "high": sum(1 for r in results if any(f.get("severity") == "high" for f in r["findings"])),
                "medium": sum(1 for r in results if any(f.get("severity") == "medium" for f in r["findings"])),
                "low": sum(1 for r in results if any(f.get("severity") == "low" for f in r["findings"]))
            }
        }
        
        return {
            "statistics": statistics,
            "detailed_results": results
        }
    
    def get_flagged_requirements(self, requirements: List[str]) -> List[Dict]:
        """Get only the flagged requirements with their issues."""
        results = self.review_batch(requirements, use_learning=True)
        flagged = [r for r in results if r["should_flag"]]
        return flagged

