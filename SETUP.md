# Quick Setup Guide

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Set OpenAI API Key

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your-api-key-here"
```

**Windows (Command Prompt):**
```cmd
set OPENAI_API_KEY=your-api-key-here
```

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your-api-key-here"
```

**Or create a `.env` file:**
```
OPENAI_API_KEY=your-api-key-here
```

## Step 3: Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Step 4: Test the System

1. Select an admin role from the sidebar (e.g., "Grade 8 North Region Admin")
2. Try one of these example queries:
   - "Which students haven't submitted their homework yet?"
   - "Show me performance data for Grade 8 from last week"
   - "List all upcoming quizzes scheduled for next week"

## Troubleshooting

### Import Errors
If you get import errors, try:
```bash
pip install --upgrade langchain langchain-openai langchain-core
```

### API Key Issues
- Make sure your OpenAI API key is valid and has credits
- Check that the environment variable is set correctly
- Restart your terminal/command prompt after setting the variable

### No Results
- Check that the data files exist in the `data/` directory
- Verify your admin role has access to the data you're querying
- Try using "Super Admin" role to test if it's a permissions issue

