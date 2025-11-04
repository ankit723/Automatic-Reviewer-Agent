"""
Main application entry point for the Autonomous Requirement Reviewer Agent.
"""

import sys
import argparse
from requirement_agent import RequirementReviewerAgent
from dataset_collector import DatasetCollector


def print_review_result(result: dict):
    """Print a formatted review result."""
    print("\n" + "="*80)
    print("REQUIREMENT REVIEW RESULT")
    print("="*80)
    print(f"\nRequirement: {result['requirement']}")
    print(f"\nStatus: {'FLAGGED' if result['should_flag'] else 'ACCEPTED'}")
    print(f"Ambiguity Score: {result['ambiguity_score']:.2f}")
    print(f"Completeness: {'Complete' if result['completeness']['is_complete'] else 'Incomplete'}")
    
    if result['completeness']['issues']:
        print(f"Completeness Issues: {', '.join(result['completeness']['issues'])}")
    
    if result['findings']:
        print(f"\nIssues Found ({len(result['findings'])}):")
        for i, finding in enumerate(result['findings'], 1):
            print(f"\n  {i}. [{finding.get('severity', 'unknown').upper()}] {finding.get('type', 'unknown')}")
            print(f"     Suggestion: {finding.get('suggestion', 'No suggestion')}")
            if 'term' in finding:
                print(f"     Term: '{finding['term']}'")
            if 'matched_text' in finding:
                print(f"     Matched: '{finding['matched_text']}'")
            if 'source' in finding:
                print(f"     Source: {finding['source']}")
    else:
        print("\nNo issues found.")
    
    print("\n" + "="*80)


def print_statistics(analysis_result: dict):
    """Print analysis statistics."""
    stats = analysis_result['statistics']
    
    print("\n" + "="*80)
    print("DATASET ANALYSIS STATISTICS")
    print("="*80)
    print(f"\nTotal Requirements: {stats['total_requirements']}")
    print(f"Flagged Requirements: {stats['flagged_requirements']}")
    print(f"Flag Percentage: {stats['flag_percentage']:.2f}%")
    print(f"Total Issues Found: {stats['total_issues_found']}")
    print(f"Average Ambiguity Score: {stats['average_ambiguity_score']:.2f}")
    
    print(f"\nRequirements by Severity:")
    print(f"  High: {stats['requirements_by_severity']['high']}")
    print(f"  Medium: {stats['requirements_by_severity']['medium']}")
    print(f"  Low: {stats['requirements_by_severity']['low']}")
    
    print("\n" + "="*80)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Autonomous Requirement Reviewer Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Review a single requirement
  python app.py --review "The system shall be fast and user-friendly."
  
  # Review from file
  python app.py --file requirements.txt
  
  # Collect and analyze dataset
  python app.py --collect --analyze
  
  # Review with interactive feedback
  python app.py --review "The system must work well." --feedback
        """
    )
    
    parser.add_argument('--review', type=str, help='Review a single requirement statement')
    parser.add_argument('--file', type=str, help='Review requirements from a file (one per line)')
    parser.add_argument('--collect', action='store_true', help='Collect requirement dataset from Zenodo')
    parser.add_argument('--analyze', action='store_true', help='Analyze the collected dataset')
    parser.add_argument('--feedback', action='store_true', help='Enable interactive feedback mode')
    parser.add_argument('--no-learning', action='store_true', help='Disable learning component')
    parser.add_argument('--max-requirements', type=int, default=100, 
                       help='Maximum number of requirements to collect (default: 100)')
    
    args = parser.parse_args()
    
    # Initialize agent
    agent = RequirementReviewerAgent(enable_feedback=args.feedback)
    
    # Handle different modes
    if args.collect:
        print("Collecting requirement dataset...")
        agent.collect_dataset(max_requirements=args.max_requirements)
    
    if args.analyze:
        print("Analyzing dataset...")
        analysis_result = agent.analyze_dataset()
        print_statistics(analysis_result)
        
        # Show some flagged examples
        flagged = [r for r in analysis_result['detailed_results'] if r['should_flag']]
        if flagged:
            print("\n\nSample Flagged Requirements:")
            for i, result in enumerate(flagged[:5], 1):  # Show first 5
                print_review_result(result)
    
    if args.review:
        requirement = args.review
        if args.feedback:
            result = agent.review_with_feedback(requirement)
        else:
            result = agent.review_requirement(requirement, use_learning=not args.no_learning)
        print_review_result(result)
    
    if args.file:
        try:
            with open(args.file, 'r') as f:
                requirements = [line.strip() for line in f if line.strip()]
            
            print(f"Reviewing {len(requirements)} requirements from file...")
            results = agent.review_batch(requirements, use_learning=not args.no_learning)
            
            flagged = [r for r in results if r['should_flag']]
            print(f"\nFound {len(flagged)} flagged requirements out of {len(requirements)} total.")
            
            for result in flagged:
                print_review_result(result)
                
        except FileNotFoundError:
            print(f"Error: File '{args.file}' not found.")
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file: {e}")
            sys.exit(1)
    
    # If no arguments provided, show help or run demo
    if not any([args.review, args.file, args.collect, args.analyze]):
        print("Autonomous Requirement Reviewer Agent")
        print("\nNo arguments provided. Use --help for usage information.")
        print("\nRunning demo with sample requirements...\n")
        
        # Demo mode
        demo_requirements = [
            "The system shall be fast and user-friendly.",
            "The application must support authentication for users.",
            "Users should be able to upload files quickly.",
            "The system must process data efficiently.",
        ]
        
        for req in demo_requirements:
            result = agent.review_requirement(req)
            print_review_result(result)


if __name__ == "__main__":
    main()

