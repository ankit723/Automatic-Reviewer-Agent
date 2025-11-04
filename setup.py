clear"""
Setup script for the Requirement Reviewer Agent.
"""

import subprocess
import sys
import os

def install_dependencies():
    """Install required dependencies."""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        sys.exit(1)

def download_nltk_data():
    """Download required NLTK data."""
    print("Downloading NLTK data...")
    try:
        import nltk
        nltk.download('stopwords', quiet=True)
        print("NLTK data downloaded successfully!")
    except Exception as e:
        print(f"Warning: Could not download NLTK data: {e}")
        print("You may need to download it manually later.")

if __name__ == "__main__":
    print("Setting up Requirement Reviewer Agent...")
    install_dependencies()
    download_nltk_data()
    print("\nSetup complete! You can now run the agent using:")
    print("  python app.py --help")

