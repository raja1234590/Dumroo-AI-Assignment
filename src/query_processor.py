"""
AI-Powered Query Processor using LangChain
Parses natural language queries and converts them to structured queries
"""
try:
    # Try newer LangChain import structure (preferred)
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import PydanticOutputParser
except ImportError:
    # Fallback to langchain-community (recommended fallback)
    try:
        from langchain_community.chat_models import ChatOpenAI
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_core.output_parsers import PydanticOutputParser
    except ImportError:
        # Last resort: old structure (deprecated)
        try:
            from langchain.chat_models import ChatOpenAI
            from langchain.prompts import ChatPromptTemplate
            from langchain.output_parsers import PydanticOutputParser
        except ImportError:
            raise ImportError(
                "Could not import ChatOpenAI. Please install langchain-openai or langchain-community:\n"
                "pip install langchain-openai langchain-community"
            )
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import json
import os


class QueryIntent(BaseModel):
    """Structured representation of a query intent"""
    type: str = Field(description="Type of query: 'homework', 'quizzes', 'performance', or 'students'")
    grade: Optional[int] = Field(None, description="Grade level (e.g., 8, 7, 9)")
    class_name: Optional[str] = Field(None, description="Class name (e.g., 'A', 'B', 'C')")
    region: Optional[str] = Field(None, description="Region (e.g., 'North', 'South', 'East', 'West')")
    submitted: Optional[bool] = Field(None, description="For homework queries: True if submitted, False if not submitted")
    start_date: Optional[str] = Field(None, description="Start date in YYYY-MM-DD format")
    end_date: Optional[str] = Field(None, description="End date in YYYY-MM-DD format")
    time_period: Optional[str] = Field(None, description="Relative time period: 'last_week', 'next_week', 'this_week', 'last_month'")


class QueryProcessor:
    """Processes natural language queries using LangChain"""
    
    def __init__(self, api_key: Optional[str] = None):
        # Use API key from parameter or environment variable
        api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            raise ValueError(
                "OpenAI API key not found. Please set OPENAI_API_KEY environment variable "
                "or pass it to QueryProcessor constructor."
            )
        
        # Initialize LangChain with OpenAI
        try:
            # Try newer API
            self.llm = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0,
                api_key=api_key
            )
        except TypeError:
            # Fallback to older API
            self.llm = ChatOpenAI(
                model_name="gpt-3.5-turbo",
                temperature=0,
                openai_api_key=api_key
            )
        
        # Set up output parser
        self.parser = PydanticOutputParser(pydantic_object=QueryIntent)
        
        # Create prompt template
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", """You are a query parser for an educational admin system. 
            Parse the user's natural language question and extract structured information.
            
            Available data types:
            - homework: Student homework submission data
            - quizzes: Upcoming or past quiz information
            - performance: Student quiz scores and performance metrics
            - students: General student information
            
            Time period keywords:
            - "last week" or "last week's" -> time_period: "last_week"
            - "next week" or "next week's" -> time_period: "next_week"
            - "this week" -> time_period: "this_week"
            - "last month" -> time_period: "last_month"
            
            For homework queries:
            - "haven't submitted" or "not submitted" or "missing" -> submitted: false
            - "submitted" or "completed" -> submitted: true
            
            Extract grade numbers (e.g., "Grade 8" -> grade: 8).
            Extract class letters (e.g., "Class A" -> class_name: "A").
            Extract regions: North, South, East, West.
            
            {format_instructions}
            """),
            ("human", "{query}")
        ])
    
    def parse_query(self, query: str) -> Dict[str, Any]:
        """Parse a natural language query into structured parameters"""
        # Format the prompt
        prompt = self.prompt_template.format_messages(
            query=query,
            format_instructions=self.parser.get_format_instructions()
        )
        
        # Get response from LLM
        response = self.llm(prompt)
        
        # Parse the response
        try:
            intent = self.parser.parse(response.content)
            query_params = intent.dict(exclude_none=True)
            
            # Convert time period to actual dates
            if 'time_period' in query_params:
                query_params = self._convert_time_period(query_params)
            
            # Convert date strings to datetime objects
            if 'start_date' in query_params and query_params['start_date']:
                query_params['start_date'] = datetime.strptime(query_params['start_date'], '%Y-%m-%d')
            if 'end_date' in query_params and query_params['end_date']:
                query_params['end_date'] = datetime.strptime(query_params['end_date'], '%Y-%m-%d')
            
            return query_params
        except Exception as e:
            # Fallback: try to extract basic information
            print(f"Error parsing query: {e}")
            return self._fallback_parse(query)
    
    def _convert_time_period(self, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Convert relative time periods to actual dates"""
        time_period = query_params.pop('time_period', None)
        today = datetime.now()
        
        if time_period == 'last_week':
            end_date = today - timedelta(days=today.weekday() + 1)  # Last Sunday
            start_date = end_date - timedelta(days=7)
            query_params['start_date'] = start_date
            query_params['end_date'] = end_date
        elif time_period == 'next_week':
            days_until_monday = (7 - today.weekday()) % 7 or 7
            start_date = today + timedelta(days=days_until_monday)
            end_date = start_date + timedelta(days=6)
            query_params['start_date'] = start_date
            query_params['end_date'] = end_date
        elif time_period == 'this_week':
            start_date = today - timedelta(days=today.weekday())
            end_date = start_date + timedelta(days=6)
            query_params['start_date'] = start_date
            query_params['end_date'] = end_date
        elif time_period == 'last_month':
            first_day_this_month = today.replace(day=1)
            last_day_last_month = first_day_this_month - timedelta(days=1)
            first_day_last_month = last_day_last_month.replace(day=1)
            query_params['start_date'] = first_day_last_month
            query_params['end_date'] = last_day_last_month
        
        return query_params
    
    def _fallback_parse(self, query: str) -> Dict[str, Any]:
        """Simple fallback parser if LLM parsing fails"""
        query_lower = query.lower()
        params = {'type': 'students'}
        
        # Extract grade
        for grade in [7, 8, 9]:
            if f'grade {grade}' in query_lower:
                params['grade'] = grade
                break
        
        # Extract class
        for class_letter in ['a', 'b', 'c']:
            if f'class {class_letter}' in query_lower or f'class {class_letter.upper()}' in query_lower:
                params['class'] = class_letter.upper()
                break
        
        # Extract region
        for region in ['north', 'south', 'east', 'west']:
            if region in query_lower:
                params['region'] = region.capitalize()
                break
        
        # Extract homework submission status
        if 'not submitted' in query_lower or "haven't submitted" in query_lower or 'missing' in query_lower or "haven't" in query_lower:
            params['type'] = 'homework'
            params['submitted'] = False
        elif 'submitted' in query_lower and 'not' not in query_lower:
            params['type'] = 'homework'
            params['submitted'] = True
        
        # Extract quiz-related queries
        if 'quiz' in query_lower:
            params['type'] = 'quizzes'
            # Check for time periods
            if 'next week' in query_lower or "next week's" in query_lower:
                from datetime import datetime, timedelta
                today = datetime.now()
                days_until_monday = (7 - today.weekday()) % 7 or 7
                start_date = today + timedelta(days=days_until_monday)
                end_date = start_date + timedelta(days=6)
                params['start_date'] = start_date
                params['end_date'] = end_date
            elif 'last week' in query_lower or "last week's" in query_lower:
                from datetime import datetime, timedelta
                today = datetime.now()
                end_date = today - timedelta(days=today.weekday() + 1)
                start_date = end_date - timedelta(days=7)
                params['start_date'] = start_date
                params['end_date'] = end_date
        
        # Extract performance-related queries
        if 'performance' in query_lower or 'score' in query_lower:
            params['type'] = 'performance'
            # Check for time periods
            if 'last week' in query_lower or "last week's" in query_lower:
                from datetime import datetime, timedelta
                today = datetime.now()
                end_date = today - timedelta(days=today.weekday() + 1)
                start_date = end_date - timedelta(days=7)
                params['start_date'] = start_date
                params['end_date'] = end_date
        
        return params

