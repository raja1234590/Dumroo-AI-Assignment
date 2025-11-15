"""
Data Access Layer - Modular design to easily swap CSV for database later
"""
import pandas as pd
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import os


class DataAccess:
    """Data access layer that can be swapped for database connection later"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.students_df = None
        self.quizzes_df = None
        self._load_data()
    
    def _load_data(self):
        """Load data from CSV files"""
        students_path = os.path.join(self.data_dir, "students.csv")
        quizzes_path = os.path.join(self.data_dir, "quizzes.csv")
        
        if os.path.exists(students_path):
            self.students_df = pd.read_csv(students_path)
            # Convert date columns to datetime
            self.students_df['homework_due_date'] = pd.to_datetime(self.students_df['homework_due_date'])
            self.students_df['quiz_date'] = pd.to_datetime(self.students_df['quiz_date'])
        
        if os.path.exists(quizzes_path):
            self.quizzes_df = pd.read_csv(quizzes_path)
            self.quizzes_df['quiz_date'] = pd.to_datetime(self.quizzes_df['quiz_date'])
    
    def get_students(self, 
                    grade: Optional[int] = None,
                    class_name: Optional[str] = None,
                    region: Optional[str] = None) -> pd.DataFrame:
        """Get students filtered by grade, class, or region"""
        df = self.students_df.copy()
        
        if grade is not None:
            df = df[df['grade'] == grade]
        if class_name is not None:
            df = df[df['class'] == class_name]
        if region is not None:
            df = df[df['region'] == region]
        
        return df
    
    def get_quizzes(self,
                   grade: Optional[int] = None,
                   class_name: Optional[str] = None,
                   region: Optional[str] = None,
                   start_date: Optional[datetime] = None,
                   end_date: Optional[datetime] = None) -> pd.DataFrame:
        """Get quizzes filtered by various criteria"""
        df = self.quizzes_df.copy()
        
        if grade is not None:
            df = df[df['grade'] == grade]
        if class_name is not None:
            df = df[df['class'] == class_name]
        if region is not None:
            df = df[df['region'] == region]
        if start_date is not None:
            df = df[df['quiz_date'] >= start_date]
        if end_date is not None:
            df = df[df['quiz_date'] <= end_date]
        
        return df
    
    def get_homework_submissions(self,
                                 grade: Optional[int] = None,
                                 class_name: Optional[str] = None,
                                 region: Optional[str] = None,
                                 submitted: Optional[bool] = None) -> pd.DataFrame:
        """Get homework submission data"""
        df = self.get_students(grade, class_name, region)
        
        if submitted is not None:
            if submitted:
                df = df[df['homework_submitted'] == 'Yes']
            else:
                df = df[df['homework_submitted'] == 'No']
        
        return df
    
    def get_performance_data(self,
                            grade: Optional[int] = None,
                            class_name: Optional[str] = None,
                            region: Optional[str] = None,
                            start_date: Optional[datetime] = None,
                            end_date: Optional[datetime] = None) -> pd.DataFrame:
        """Get performance data (quiz scores)"""
        df = self.get_students(grade, class_name, region)
        
        if start_date is not None:
            df = df[df['quiz_date'] >= start_date]
        if end_date is not None:
            df = df[df['quiz_date'] <= end_date]
        
        return df
    
    def execute_query(self, query_params: Dict[str, Any]) -> pd.DataFrame:
        """Execute a query based on parameters dictionary"""
        query_type = query_params.get('type', 'students')
        
        # Handle class_name vs class parameter
        class_name = query_params.get('class_name') or query_params.get('class')
        
        if query_type == 'students':
            return self.get_students(
                grade=query_params.get('grade'),
                class_name=class_name,
                region=query_params.get('region')
            )
        elif query_type == 'homework':
            return self.get_homework_submissions(
                grade=query_params.get('grade'),
                class_name=class_name,
                region=query_params.get('region'),
                submitted=query_params.get('submitted')
            )
        elif query_type == 'quizzes':
            return self.get_quizzes(
                grade=query_params.get('grade'),
                class_name=class_name,
                region=query_params.get('region'),
                start_date=query_params.get('start_date'),
                end_date=query_params.get('end_date')
            )
        elif query_type == 'performance':
            return self.get_performance_data(
                grade=query_params.get('grade'),
                class_name=class_name,
                region=query_params.get('region'),
                start_date=query_params.get('start_date'),
                end_date=query_params.get('end_date')
            )
        else:
            return pd.DataFrame()

