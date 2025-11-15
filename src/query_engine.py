"""
Main Query Engine that orchestrates query processing, role checking, and data retrieval
"""
from typing import Dict, Any, Optional
import pandas as pd
from .data_access import DataAccess
from .role_manager import RoleManager
from .query_processor import QueryProcessor


class QueryEngine:
    """Main engine that processes queries with role-based access control"""
    
    def __init__(self, data_access: DataAccess, role_manager: RoleManager, query_processor: QueryProcessor):
        self.data_access = data_access
        self.role_manager = role_manager
        self.query_processor = query_processor
    
    def execute_query(self, natural_language_query: str) -> pd.DataFrame:
        """
        Execute a natural language query with role-based access control
        
        Args:
            natural_language_query: Natural language question from admin
            
        Returns:
            DataFrame with filtered results based on query and admin role
        """
        # Parse the natural language query
        try:
            query_params = self.query_processor.parse_query(natural_language_query)
        except Exception as e:
            error_msg = str(e)
            # If API quota exceeded, use fallback parser
            if 'quota' in error_msg.lower() or 'insufficient_quota' in error_msg.lower() or '429' in error_msg:
                # Use fallback parser
                query_params = self.query_processor._fallback_parse(natural_language_query)
            else:
                raise e
        
        # Validate and apply role-based filters
        filtered_params = self.role_manager.validate_and_filter_query(query_params)
        
        # Execute the query
        results = self.data_access.execute_query(filtered_params)
        
        return results
    
    def format_results(self, df: pd.DataFrame, query: str) -> str:
        """Format query results as a readable string"""
        if df.empty:
            return "No results found matching your query."
        
        # Create a formatted summary
        summary = f"Found {len(df)} result(s):\n\n"
        
        # For homework queries, show student names
        if 'homework_submitted' in df.columns:
            if 'submitted' in query.lower() and 'not' in query.lower() or "haven't" in query.lower():
                summary += "Students who haven't submitted homework:\n"
                for _, row in df.iterrows():
                    summary += f"- {row['student_name']} (Grade {row['grade']}, Class {row['class']}, Due: {row['homework_due_date'].strftime('%Y-%m-%d')})\n"
            else:
                summary += df.to_string(index=False)
        
        # For quiz queries
        elif 'quiz_name' in df.columns and 'subject' in df.columns:
            summary += "Upcoming/Past Quizzes:\n"
            for _, row in df.iterrows():
                summary += f"- {row['quiz_name']} ({row['subject']}) - Grade {row['grade']}, Class {row['class']} on {row['quiz_date'].strftime('%Y-%m-%d')}\n"
        
        # For performance queries
        elif 'quiz_score' in df.columns:
            summary += "Performance Data:\n"
            summary += df[['student_name', 'grade', 'class', 'quiz_name', 'quiz_score', 'quiz_date']].to_string(index=False)
            if len(df) > 0:
                avg_score = df['quiz_score'].mean()
                summary += f"\n\nAverage Score: {avg_score:.2f}"
        
        # Default formatting
        else:
            summary += df.to_string(index=False)
        
        return summary

