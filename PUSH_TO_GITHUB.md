# Quick Guide: Push to GitHub

## ✅ Step 1: Create GitHub Repository

1. Go to: https://github.com/new
2. **Repository name:** `dumroo-admin-panel` (or any name you like)
3. **Description:** "AI-powered natural language querying system for educational admin panels with role-based access control"
4. Choose **Public** or **Private**
5. **IMPORTANT:** Do NOT check "Add a README file" (we already have one)
6. Click **"Create repository"**

## ✅ Step 2: Connect and Push

After creating the repo, run these commands in your terminal:

```bash
# Navigate to your project
cd D:/dumroo-admin-panel

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/dumroo-admin-panel.git

# Rename branch to main
git branch -M main

# Push to GitHub
git push -u origin main
```

## 🔐 Authentication

When you push, GitHub will ask for authentication:
- **Option 1:** Use GitHub CLI (if installed)
- **Option 2:** Use Personal Access Token (recommended)
  - Go to: https://github.com/settings/tokens
  - Generate new token (classic)
  - Select scopes: `repo`
  - Copy the token and use it as password when pushing

## 📝 Example Commands

```bash
# If your GitHub username is "johndoe"
git remote add origin https://github.com/johndoe/dumroo-admin-panel.git
git branch -M main
git push -u origin main
```

## ✅ Verify

After pushing, visit your repository:
`https://github.com/YOUR_USERNAME/dumroo-admin-panel`

You should see all your files!

## 🔒 Security Note

✅ Files with API keys (`start_app.bat`, `start_app.ps1`, etc.) are already excluded via `.gitignore`

## 📦 What's Included

- ✅ All source code (`src/`)
- ✅ Streamlit app (`app.py`)
- ✅ Data files (`data/`)
- ✅ Documentation (README, SETUP, etc.)
- ✅ Requirements file
- ❌ API keys (excluded)
- ❌ Python cache files (excluded)

