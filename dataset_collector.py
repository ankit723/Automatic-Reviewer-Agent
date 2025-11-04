"""
Dataset collector for gathering requirement statements from open-source projects.
"""

import requests
import re
import os
from typing import List, Dict
from bs4 import BeautifulSoup
import json


class DatasetCollector:
    """Collect requirement statements from Zenodo and other sources."""
    
    def __init__(self, output_file: str = "requirements_dataset.json"):
        self.output_file = output_file
        self.zenodo_record_id = "13880060"
        self.collected_requirements = []
        
    def collect_from_zenodo(self, max_requirements: int = 100) -> List[str]:
        """Collect requirement statements from Zenodo record."""
        requirements = []
        
        try:
            # Zenodo API endpoint
            zenodo_url = f"https://zenodo.org/api/records/{self.zenodo_record_id}"
            
            print(f"Fetching data from Zenodo record {self.zenodo_record_id}...")
            response = requests.get(zenodo_url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                
                # Try to extract requirements from metadata
                if 'metadata' in data:
                    metadata = data['metadata']
                    description = metadata.get('description', '')
                    
                    # Extract requirement-like sentences
                    requirements.extend(self._extract_requirements_from_text(description))
                
                # Try to download and parse files
                if 'files' in data:
                    for file_info in data['files'][:5]:  # Limit to first 5 files
                        file_url = file_info.get('links', {}).get('self', '')
                        if file_url:
                            try:
                                file_content = self._download_and_parse_file(file_url)
                                requirements.extend(self._extract_requirements_from_text(file_content))
                                
                                if len(requirements) >= max_requirements:
                                    break
                            except Exception as e:
                                print(f"Warning: Could not process file {file_url}: {e}")
                                continue
                
        except Exception as e:
            print(f"Error fetching from Zenodo: {e}")
            print("Falling back to sample requirements...")
            requirements = self._get_sample_requirements()
        
        # If we don't have enough, add sample requirements
        if len(requirements) < 50:
            print("Supplementing with sample requirements...")
            requirements.extend(self._get_sample_requirements())
        
        return requirements[:max_requirements]
    
    def _download_and_parse_file(self, url: str) -> str:
        """Download and parse a file from URL."""
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Try to parse as text
        content = response.text
        
        # If it's HTML, extract text
        if 'html' in response.headers.get('content-type', '').lower():
            soup = BeautifulSoup(content, 'html.parser')
            content = soup.get_text()
        
        return content
    
    def _extract_requirements_from_text(self, text: str) -> List[str]:
        """Extract requirement-like sentences from text."""
        requirements = []
        
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        
        # Requirement indicators
        requirement_keywords = [
            r'shall\s+',
            r'should\s+',
            r'must\s+',
            r'will\s+',
            r'requirement',
            r'specification',
            r'the\s+system\s+shall',
            r'the\s+system\s+should',
            r'the\s+system\s+must',
            r'the\s+application\s+shall',
            r'users?\s+shall',
            r'users?\s+should',
            r'users?\s+must',
        ]
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 10:  # Skip very short sentences
                continue
            
            # Check if sentence contains requirement indicators
            for pattern in requirement_keywords:
                if re.search(pattern, sentence, re.IGNORECASE):
                    requirements.append(sentence)
                    break
        
        return requirements
    
    def _get_sample_requirements(self) -> List[str]:
        """Get sample requirement statements for testing."""
        return [
            "The system shall be fast and user-friendly.",
            "The application must support many users simultaneously.",
            "The system should provide good performance.",
            "Users must be able to access the system easily.",
            "The system shall process data quickly.",
            "The application should be reliable and robust.",
            "The system must support multiple file formats.",
            "Users should be able to upload files of various sizes.",
            "The system shall respond to user requests in a timely manner.",
            "The application must be intuitive and easy to use.",
            "The system should handle errors gracefully.",
            "Users must be able to perform operations efficiently.",
            "The system shall support authentication mechanisms.",
            "The application should provide adequate security measures.",
            "The system must be scalable to handle increased load.",
            "The system shall allow users to customize their preferences.",
            "The application should provide clear error messages.",
            "The system must ensure data integrity and consistency.",
            "Users should be able to export data in different formats.",
            "The system shall support multiple languages and locales.",
            "The application must be compatible with various browsers.",
            "The system should provide comprehensive logging functionality.",
            "Users must be able to search and filter data effectively.",
            "The system shall support real-time updates and notifications.",
            "The application should provide adequate documentation.",
            "The system must handle concurrent user sessions properly.",
            "Users should be able to recover from errors easily.",
            "The system shall support backup and restore operations.",
            "The application must provide role-based access control.",
            "The system should be configurable based on user needs.",
            "The system shall process transactions securely.",
            "The application must support offline functionality when needed.",
            "Users should be able to integrate with external systems.",
            "The system shall provide reporting and analytics capabilities.",
            "The application must be responsive across different devices.",
            "The system should handle large volumes of data efficiently.",
            "Users must be able to configure system parameters as appropriate.",
            "The system shall support various authentication methods.",
            "The application should provide adequate performance metrics.",
            "The system must ensure compliance with relevant standards.",
            "The system shall be fast.",
            "The application should be user-friendly.",
            "Users must have good experience.",
            "The system should work well.",
            "The application must be efficient.",
            "The system shall support many features.",
            "Users should find it easy to use.",
            "The system must be reliable.",
            "The application should be scalable.",
            "The system shall handle errors properly.",
            "Users must be satisfied with the performance.",
        ]
    
    def save_dataset(self, requirements: List[str]):
        """Save collected requirements to file."""
        dataset = {
            "source": f"Zenodo record {self.zenodo_record_id}",
            "total_requirements": len(requirements),
            "requirements": requirements
        }
        
        with open(self.output_file, 'w') as f:
            json.dump(dataset, f, indent=2)
        
        print(f"\nDataset saved to {self.output_file}")
        print(f"Total requirements collected: {len(requirements)}")
    
    def load_dataset(self) -> List[str]:
        """Load requirements dataset from file."""
        if os.path.exists(self.output_file):
            try:
                with open(self.output_file, 'r') as f:
                    data = json.load(f)
                    return data.get("requirements", [])
            except Exception as e:
                print(f"Error loading dataset: {e}")
                return []
        return []

