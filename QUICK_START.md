# Quick Start Guide - Setting OpenAI API Key

## Option 1: Using PowerShell Script (Recommended)

1. Right-click on `run_app.ps1` and select "Run with PowerShell"
2. Enter your OpenAI API key when prompted
3. The app will start automatically

## Option 2: Set API Key Manually (PowerShell)

Open PowerShell in this directory and run:

```powershell
$env:OPENAI_API_KEY="your-api-key-here"
py -m streamlit run app.py
```

## Option 3: Set API Key Manually (Command Prompt)

Open Command Prompt in this directory and run:

```cmd
set OPENAI_API_KEY=your-api-key-here
py -m streamlit run app.py
```

## Option 4: Set API Key Permanently (Windows)

1. Press `Win + X` and select "System"
2. Click "Advanced system settings"
3. Click "Environment Variables"
4. Under "User variables", click "New"
5. Variable name: `OPENAI_API_KEY`
6. Variable value: `your-api-key-here`
7. Click OK and restart your terminal
8. Run: `py -m streamlit run app.py`

## Get Your OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (you won't be able to see it again!)

## After Setting the Key

The app will open at: **http://localhost:8501**

You should see the Dumroo Admin Panel interface with:
- Admin role selector in the sidebar
- Query input box
- Example queries

