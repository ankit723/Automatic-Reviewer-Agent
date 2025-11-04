"""
Feedback system for iterative improvement of the requirement reviewer agent.
"""

import json
from typing import Dict, List, Optional
from learning_component import LearningComponent


class FeedbackSystem:
    """System for collecting and processing user feedback."""
    
    def __init__(self, learning_component: LearningComponent):
        self.learning_component = learning_component
    
    def collect_feedback(self, requirement: str, findings: List[Dict]) -> Dict:
        """Collect feedback from user about the findings."""
        print("\n" + "="*80)
        print("FEEDBACK COLLECTION")
        print("="*80)
        print(f"\nRequirement: {requirement}\n")
        print("Findings:")
        for i, finding in enumerate(findings, 1):
            print(f"\n{i}. [{finding.get('severity', 'unknown').upper()}] {finding.get('type', 'unknown')}")
            print(f"   Issue: {finding.get('suggestion', 'No suggestion')}")
            if 'term' in finding:
                print(f"   Term: '{finding['term']}'")
            if 'matched_text' in finding:
                print(f"   Matched: '{finding['matched_text']}'")
        
        print("\nPlease provide feedback:")
        print("1. Are these findings correct? (yes/no)")
        print("2. Any findings to remove? (enter numbers separated by commas, or 'none')")
        print("3. Any additional issues to add? (enter 'none' or describe)")
        
        # In automated mode, return empty feedback
        # In interactive mode, this would prompt for user input
        return {
            "is_correct": None,
            "removals": [],
            "additions": []
        }
    
    def process_feedback(self, requirement: str, original_findings: List[Dict], 
                        feedback: Dict):
        """Process user feedback and update learning component."""
        is_correct = feedback.get("is_correct")
        removals = feedback.get("removals", [])
        additions = feedback.get("additions", [])
        
        user_corrections = {
            "removals": [original_findings[i] for i in removals if 0 <= i < len(original_findings)],
            "additions": additions
        }
        
        # Learn from feedback
        if is_correct is not None:
            self.learning_component.learn_from_feedback(
                requirement,
                original_findings,
                user_corrections,
                is_correct
            )
    
    def get_interactive_feedback(self, requirement: str, findings: List[Dict]) -> Dict:
        """Get feedback interactively from user."""
        print("\n" + "="*80)
        print("FEEDBACK COLLECTION")
        print("="*80)
        print(f"\nRequirement: {requirement}\n")
        
        if not findings:
            print("No issues found in this requirement.")
            response = input("\nDo you agree? (yes/no): ").strip().lower()
            return {
                "is_correct": response in ['yes', 'y'],
                "removals": [],
                "additions": []
            }
        
        print("Findings:")
        for i, finding in enumerate(findings, 1):
            print(f"\n{i}. [{finding.get('severity', 'unknown').upper()}] {finding.get('type', 'unknown')}")
            print(f"   Issue: {finding.get('suggestion', 'No suggestion')}")
            if 'term' in finding:
                print(f"   Term: '{finding['term']}'")
            if 'matched_text' in finding:
                print(f"   Matched: '{finding['matched_text']}'")
        
        # Get feedback
        is_correct_input = input("\nAre these findings correct? (yes/no): ").strip().lower()
        is_correct = is_correct_input in ['yes', 'y']
        
        removals_input = input("Any findings to remove? (enter numbers separated by commas, or 'none'): ").strip()
        if removals_input.lower() == 'none':
            removals = []
        else:
            try:
                removals = [int(x.strip()) - 1 for x in removals_input.split(',')]
            except:
                removals = []
        
        additions_input = input("Any additional issues to add? (enter 'none' or describe): ").strip()
        if additions_input.lower() == 'none':
            additions = []
        else:
            # For simplicity, just record the description
            additions = [{"description": additions_input, "type": "user_added", "severity": "medium"}]
        
        return {
            "is_correct": is_correct,
            "removals": removals,
            "additions": additions
        }

