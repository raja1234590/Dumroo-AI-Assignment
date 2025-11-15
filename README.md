# Dumroo Admin Panel - AI Query System

An AI-powered natural language querying system for educational admin panels with role-based access control. Admins can ask questions in plain English to query student data, homework submissions, quizzes, and performance metrics.

## 🎯 Features

- **Natural Language Queries**: Ask questions in plain English like "Which students haven't submitted their homework yet?"
- **Role-Based Access Control**: Admins can only access data within their assigned scope (grade, class, or region)
- **AI-Powered Parsing**: Uses LangChain and OpenAI to understand and parse natural language queries
- **Modular Architecture**: Easy to swap CSV data source for a real database later
- **Streamlit Interface**: User-friendly web interface for querying data

## 🛠️ Tech Stack

- **Python 3.8+**
- **LangChain**: For natural language query processing
- **OpenAI API**: For LLM-powered query understanding
- **Streamlit**: For the web interface
- **Pandas**: For data manipulation
- **Pydantic**: For structured data validation

## 📋 Prerequisites

1. Python 3.8 or higher
2. OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## 🚀 Setup Instructions

1. **Clone the repository** (or download the files)

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your OpenAI API key**:
   
   **Option A: Environment Variable (Recommended)**
   ```bash
   # On Windows (PowerShell)
   $env:OPENAI_API_KEY="your-api-key-here"
   
   # On Windows (Command Prompt)
   set OPENAI_API_KEY=your-api-key-here
   
   # On Linux/Mac
   export OPENAI_API_KEY="your-api-key-here"
   ```
   
   **Option B: Create a `.env` file** (requires python-dotenv):
   ```
   OPENAI_API_KEY=your-api-key-here
   ```

4. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

5. **Open your browser** to the URL shown in the terminal (usually `http://localhost:8501`)

## 📊 Dataset

The system uses sample CSV files located in the `data/` directory:
- `students.csv`: Student information, homework submissions, and quiz scores
- `quizzes.csv`: Quiz schedules and information

The data includes:
- Student names, grades, classes, and regions
- Homework submission status and due dates
- Quiz names, dates, and scores
- Regional assignments (North, South, East, West)

## 🎮 Usage

1. **Select your Admin Role** in the sidebar:
   - Grade 8 North Region Admin
   - Grade 7 South Region Admin
   - Grade 9 East Region Admin
   - Class 8A Admin
   - West Region Admin
   - Super Admin (Full Access)

2. **Enter a natural language query** in the main input field, for example:
   - "Which students haven't submitted their homework yet?"
   - "Show me performance data for Grade 8 from last week"
   - "List all upcoming quizzes scheduled for next week"
   - "What are the quiz scores for Class A?"
   - "Show me all students in Grade 7"

3. **Click "Query"** to execute the query

4. **View results** in the table and detailed summary

## 📝 Example Queries

### Homework Queries
- "Which students haven't submitted their homework yet?"
- "Show me students who submitted homework in Grade 8"
- "List all missing homework submissions"

### Performance Queries
- "Show me performance data for Grade 8 from last week"
- "What are the quiz scores for Class A?"
- "Display performance metrics for the North region"

### Quiz Queries
- "List all upcoming quizzes scheduled for next week"
- "Show me quizzes for Grade 7"
- "What quizzes are scheduled for this week?"

### Student Queries
- "Show me all students in Grade 7"
- "List students in Class A"
- "Display all students in the North region"

## 🛡️ Role-Based Access Control

The system enforces role-based access control:

- **Grade Admins**: Can only access data for their assigned grade
- **Class Admins**: Can only access data for their assigned class
- **Region Admins**: Can only access data for their assigned region
- **Super Admins**: Have full access to all data

When an admin tries to query data outside their scope, the system will:
1. Automatically filter results to their scope
2. Show an error if they explicitly request data outside their permissions

## 🏗️ Architecture

The codebase is organized into modular components:

```
D:/dumroo-admin-panel/
├── app.py                 # Streamlit application entry point
├── src/
│   ├── __init__.py
│   ├── data_access.py     # Data access layer (can be swapped for DB)
│   ├── role_manager.py    # Role-based access control
│   ├── query_processor.py # LangChain-based query parsing
│   └── query_engine.py    # Main orchestration engine
├── data/
│   ├── students.csv       # Student data
│   └── quizzes.csv        # Quiz data
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── SETUP.md              # Quick setup guide
└── test_system.py        # Test script
```

### Key Components

1. **DataAccess**: Handles data retrieval from CSV files (designed to be easily swapped for database)
2. **RoleManager**: Manages admin roles and enforces access control
3. **QueryProcessor**: Uses LangChain to parse natural language into structured queries
4. **QueryEngine**: Orchestrates the query processing pipeline

## 🔄 Extending to Database

The system is designed to be easily extended to use a real database. Simply modify the `DataAccess` class in `src/data_access.py` to connect to your database instead of reading CSV files.

Example:
```python
class DataAccess:
    def __init__(self, db_connection_string: str):
        self.db = create_connection(db_connection_string)
    
    def get_students(self, ...):
        # Query database instead of CSV
        return pd.read_sql_query(query, self.db)
```

## 🐛 Troubleshooting

### "OpenAI API key not found" error
- Make sure you've set the `OPENAI_API_KEY` environment variable
- Verify the API key is correct and has sufficient credits

### "No results found" for valid queries
- Check that your admin role has access to the requested data
- Verify the data files exist in the `data/` directory
- Try a Super Admin role to test if it's a permissions issue

### Import errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Verify you're using Python 3.8 or higher

## 📄 License

This project is created for the Dumroo.ai assignment.

## 👤 Author

Created as part of the Dumroo.ai AI Developer Assignment.

---

**Note**: This is a demonstration system. For production use, consider:
- Adding authentication and user management
- Implementing proper database connections
- Adding query caching for performance
- Enhancing error handling and validation
- Adding logging and monitoring

