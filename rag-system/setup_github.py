#!/usr/bin/env python3
"""
GitHub Repository Setup Script for RAG PDF Question Answering System
This script helps you create a new GitHub repository and push your code.
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, cwd=None):
    """Run a shell command and return the result"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=cwd)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def check_git_installed():
    """Check if git is installed"""
    success, stdout, stderr = run_command("git --version")
    if not success:
        print("❌ Git is not installed or not in PATH")
        print("Please install Git from: https://git-scm.com/downloads")
        return False
    print(f"✅ Git found: {stdout.strip()}")
    return True

def initialize_git_repo():
    """Initialize git repository"""
    print("\n🔧 Initializing Git repository...")
    success, stdout, stderr = run_command("git init")
    if not success:
        print(f"❌ Failed to initialize git repository: {stderr}")
        return False
    
    print("✅ Git repository initialized")
    return True

def add_files_to_git():
    """Add all files to git"""
    print("\n📁 Adding files to git...")
    success, stdout, stderr = run_command("git add .")
    if not success:
        print(f"❌ Failed to add files: {stderr}")
        return False
    
    print("✅ Files added to git")
    return True

def make_initial_commit():
    """Make initial commit"""
    print("\n💾 Making initial commit...")
    success, stdout, stderr = run_command('git commit -m "Initial commit: RAG PDF Question Answering System"')
    if not success:
        print(f"❌ Failed to make commit: {stderr}")
        return False
    
    print("✅ Initial commit made")
    return True

def create_github_repo_instructions():
    """Print instructions for creating GitHub repository"""
    print("\n" + "="*60)
    print("🚀 GITHUB REPOSITORY SETUP INSTRUCTIONS")
    print("="*60)
    print("\n1. Go to GitHub: https://github.com/new")
    print("2. Repository name: rag-pdf-system (or your preferred name)")
    print("3. Description: RAG PDF Question Answering System")
    print("4. Make it Public or Private (your choice)")
    print("5. DO NOT initialize with README (we already have one)")
    print("6. Click 'Create repository'")
    print("\n7. After creating, GitHub will show you commands like:")
    print("   git remote add origin https://github.com/YOUR_USERNAME/rag-pdf-system.git")
    print("   git branch -M main")
    print("   git push -u origin main")
    print("\n8. Replace YOUR_USERNAME with your actual GitHub username")
    print("9. Run those commands in this directory")
    print("\n" + "="*60)

def main():
    """Main setup function"""
    print("🎯 RAG PDF System - GitHub Repository Setup")
    print("="*50)
    
    # Check if we're in the right directory
    if not os.path.exists("ui.py"):
        print("❌ Please run this script from the rag-system directory")
        print("Current directory:", os.getcwd())
        return
    
    # Check git installation
    if not check_git_installed():
        return
    
    # Initialize git repository
    if not initialize_git_repo():
        return
    
    # Add files
    if not add_files_to_git():
        return
    
    # Make initial commit
    if not make_initial_commit():
        return
    
    # Show GitHub setup instructions
    create_github_repo_instructions()
    
    print("\n✅ Setup completed! Follow the instructions above to create your GitHub repository.")

if __name__ == "__main__":
    main() 