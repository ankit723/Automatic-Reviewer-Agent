# Autonomous Requirement Reviewer Agent

An intelligent agent that reviews requirement statements for clarity, ambiguity, and completeness. This hybrid system combines rule-based detection with learning-based pattern recognition to identify vague or incomplete requirement sentences.

## Features

- **Rule-Based Detection**: Identifies vague terms, ambiguous patterns, and incomplete indicators
- **Learning Component**: Improves detection accuracy through user feedback
- **Iterative Feedback**: Agent learns from corrections and improves suggestions
- **Dataset Collection**: Automatically collects requirement statements from open-source projects
- **Comprehensive Analysis**: Flags vague or incomplete requirements with detailed suggestions

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Download NLTK data (if needed):
```python
import nltk
nltk.download('stopwords')
```

## Usage

### Review a Single Requirement

```bash
python app.py --review "The system shall be fast and user-friendly."
```

### Review Requirements from a File

```bash
python app.py --file requirements.txt
```

### Collect Dataset from Zenodo

```bash
python app.py --collect --max-requirements 100
```

### Analyze Collected Dataset

```bash
python app.py --analyze
```

### Interactive Feedback Mode

```bash
python app.py --review "The system must work well." --feedback
```

### Complete Workflow

```bash
# Collect dataset
python app.py --collect

# Analyze dataset
python app.py --analyze

# Review specific requirements
python app.py --review "Your requirement here"
```

## Configuration

The system uses `config.py` to define:

- **Vague Terms**: Categories of ambiguous words (performance, usability, quality, etc.)
- **Ambiguous Patterns**: Regex patterns for detecting ambiguous structures
- **Incomplete Indicators**: Placeholders like "TBD", "TBA", etc.
- **Completeness Criteria**: Required components of a complete requirement
- **Scoring Weights**: How different types of issues contribute to overall ambiguity score

## Architecture

### Components

1. **RuleBasedDetector** (`rule_based_detector.py`)
   - Detects vague terms
   - Identifies ambiguous patterns
   - Checks for incomplete indicators
   - Validates completeness

2. **LearningComponent** (`learning_component.py`)
   - Learns from user feedback
   - Finds similar requirements
   - Enhances rule-based findings
   - Stores pattern confidence scores

3. **FeedbackSystem** (`feedback_system.py`)
   - Collects user feedback
   - Processes corrections
   - Updates learning component

4. **DatasetCollector** (`dataset_collector.py`)
   - Collects requirements from Zenodo
   - Extracts requirement-like sentences
   - Saves dataset for analysis

5. **RequirementReviewerAgent** (`requirement_agent.py`)
   - Orchestrates all components
   - Provides unified API
   - Handles batch processing

## Output Format

The agent provides detailed reviews including:

- **Status**: Whether requirement is FLAGGED or ACCEPTED
- **Ambiguity Score**: Numerical score (0.0 - 1.0) indicating ambiguity level
- **Completeness**: Whether requirement has all necessary components
- **Findings**: List of specific issues with:
  - Type (vague_term, ambiguous_pattern, incomplete_indicator, etc.)
  - Severity (low, medium, high)
  - Suggestion for improvement
  - Position in text

## Examples

### Example 1: Vague Requirement
```
Input: "The system shall be fast and user-friendly."

Output:
Status: FLAGGED
Ambiguity Score: 0.65
Issues:
  - Vague term: "fast" (performance category)
  - Vague term: "user-friendly" (usability category)
```

### Example 2: Complete Requirement
```
Input: "The system shall support user authentication using OAuth 2.0 protocol."

Output:
Status: ACCEPTED
Ambiguity Score: 0.0
Completeness: Complete
```

## Dataset

The system can collect requirement statements from:
- Zenodo record: https://zenodo.org/records/13880060
- Custom requirement documents
- Sample requirements included for testing

## Research Application

This agent is designed as part of an AI-assisted requirement review system for SRE (Software Requirements Engineering) research. It can be extended with:
- More sophisticated NLP models
- Domain-specific rule sets
- Integration with requirement management tools
- Advanced learning algorithms

## File Structure

```
aiml-project/
├── app.py                      # Main application entry point
├── config.py                   # Configuration and rules
├── rule_based_detector.py      # Rule-based detection system
├── learning_component.py       # Learning-based component
├── feedback_system.py          # Feedback collection system
├── dataset_collector.py        # Dataset collection utility
├── requirement_agent.py        # Main agent orchestrator
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── feedback_data.json          # Feedback history (generated)
└── requirements_dataset.json   # Collected dataset (generated)
```

## License

This project is part of SRE research and is intended for academic and research purposes.

