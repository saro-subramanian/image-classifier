#!/bin/bash

# GitHub Setup Script for Image Classifier
# This script helps you push your project to GitHub

echo "🚀 GitHub Setup for Image Classifier"
echo "====================================="
echo ""

# Get current directory
PROJECT_DIR="/Users/saravanansubramanian/Documents/projects/claude code/image classifier"
cd "$PROJECT_DIR"

# Step 1: Initialize Git
echo "📦 Step 1: Initializing Git repository..."
git init
echo "✅ Git initialized"
echo ""

# Step 2: Verify .gitignore
echo "🔒 Step 2: Verifying .gitignore (protecting sensitive files)..."
if grep -q ".env" .gitignore && grep -q "venv/" .gitignore; then
    echo "✅ .gitignore is properly configured"
    echo "   Protected files: .env, venv/, __pycache__/, etc."
else
    echo "⚠️  Warning: .gitignore may not be complete"
fi
echo ""

# Step 3: Show what will be committed
echo "📋 Step 3: Files that will be committed:"
git add .
git status --short
echo ""

# Step 4: Check for sensitive files
echo "🔍 Step 4: Security check..."
if git ls-files | grep -q ".env"; then
    echo "❌ ERROR: .env file is staged! This contains your API key!"
    echo "   Run: git rm --cached .env"
    exit 1
else
    echo "✅ No sensitive files detected"
fi
echo ""

# Step 5: Create initial commit
echo "💾 Step 5: Creating initial commit..."
git commit -m "Initial commit: Image Classifier with Claude AI

- Flask backend with Claude 3.5 Haiku integration
- Vanilla JavaScript frontend with drag-and-drop
- Prominent API cost tracking
- Responsive design
- Comprehensive documentation (README.md, CLAUDE.md)

Built with Claude Code"

if [ $? -eq 0 ]; then
    echo "✅ Initial commit created successfully"
else
    echo "❌ Commit failed"
    exit 1
fi
echo ""

# Step 6: Instructions for GitHub
echo "📝 Step 6: Next Steps - Create GitHub Repository"
echo "=============================================="
echo ""
echo "1. Go to: https://github.com/new"
echo "2. Repository name: image-classifier (or your choice)"
echo "3. Description: AI-powered image classifier using Claude's vision API"
echo "4. Choose: Public or Private"
echo "5. ⚠️  DO NOT initialize with README, .gitignore, or license"
echo "6. Click 'Create repository'"
echo ""
echo "After creating the repository on GitHub, come back here."
echo ""
read -p "Press Enter when you've created the GitHub repository..."
echo ""

# Step 7: Get repository URL
echo "📡 Step 7: Connect to GitHub"
echo "============================"
echo ""
echo "What is your GitHub repository URL?"
echo "Example: https://github.com/username/image-classifier.git"
echo ""
read -p "Enter repository URL: " REPO_URL

if [ -z "$REPO_URL" ]; then
    echo "❌ No URL provided. Exiting."
    exit 1
fi

# Add remote
git remote add origin "$REPO_URL"
echo "✅ Remote repository added: $REPO_URL"
echo ""

# Step 8: Push to GitHub
echo "🚀 Step 8: Pushing to GitHub..."
echo "==============================="
echo ""
echo "You may be prompted for credentials:"
echo "  Username: Your GitHub username"
echo "  Password: Your Personal Access Token (NOT your GitHub password)"
echo ""
echo "If you don't have a token, create one at:"
echo "https://github.com/settings/tokens/new"
echo "(Select 'repo' scope)"
echo ""

git branch -M main
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Successfully pushed to GitHub!"
    echo ""
    echo "🎉 Your repository is now live at:"
    echo "   $REPO_URL"
    echo ""
    echo "Next steps:"
    echo "  • Add repository topics: python, flask, claude-ai, image-classification"
    echo "  • Consider adding a LICENSE file"
    echo "  • Share your project!"
else
    echo ""
    echo "❌ Push failed. Please check your credentials and try again."
    echo ""
    echo "To push manually:"
    echo "  git push -u origin main"
fi
