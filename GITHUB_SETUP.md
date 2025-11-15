# How to Push to GitHub

## Step 1: Initialize Git (if not already done)

```bash
cd D:/dumroo-admin-panel
git init
```

## Step 2: Add All Files

```bash
git add .
```

## Step 3: Make Your First Commit

```bash
git commit -m "Initial commit: Dumroo Admin Panel - AI Query System"
```

## Step 4: Create a GitHub Repository

1. Go to https://github.com/new
2. Repository name: `dumroo-admin-panel` (or any name you prefer)
3. Description: "AI-powered natural language querying system for educational admin panels with role-based access control"
4. Choose **Public** or **Private**
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

## Step 5: Connect and Push

After creating the repo, GitHub will show you commands. Use these:

```bash
# Add the remote repository (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/dumroo-admin-panel.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

## Alternative: Using SSH

If you prefer SSH:

```bash
git remote add origin git@github.com:YOUR_USERNAME/dumroo-admin-panel.git
git branch -M main
git push -u origin main
```

## Important Notes

⚠️ **Security Warning**: The `start_app.bat` and `start_app.ps1` files contain your API key. 

**Before pushing, either:**
1. Remove these files: `rm start_app.bat start_app.ps1`
2. Or add them to .gitignore (they're already there, but double-check)

The `.gitignore` file should already exclude:
- API keys
- Python cache files
- Virtual environments
- Environment files

## Verify Your Push

After pushing, visit:
`https://github.com/YOUR_USERNAME/dumroo-admin-panel`

You should see all your files there!

## Next Steps

1. Add a description to your GitHub repo
2. Consider adding topics/tags: `ai`, `langchain`, `streamlit`, `education`, `nlp`
3. Update the README with your GitHub repo link
4. Add screenshots to the README (optional but recommended)

