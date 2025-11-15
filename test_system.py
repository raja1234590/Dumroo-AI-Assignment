"""
Simple test script to verify the system works without Streamlit
Run this to test the core functionality before launching the Streamlit app
"""
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_access import DataAccess
from src.role_manager import RoleManager
from src.query_processor import QueryProcessor
from src.query_engine import QueryEngine


def test_system():
    """Test the core system components"""
    print("🧪 Testing Dumroo Admin Panel System\n")
    
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ ERROR: OPENAI_API_KEY not set!")
        print("Please set it using: export OPENAI_API_KEY='your-key'")
        return False
    
    print("✅ API Key found")
    
    # Initialize components
    print("\n📊 Initializing components...")
    try:
        data_access = DataAccess()
        print("✅ DataAccess initialized")
        
        role_manager = RoleManager()
        print("✅ RoleManager initialized")
        
        query_processor = QueryProcessor(api_key=api_key)
        print("✅ QueryProcessor initialized")
        
        query_engine = QueryEngine(data_access, role_manager, query_processor)
        print("✅ QueryEngine initialized")
    except Exception as e:
        print(f"❌ Error initializing: {e}")
        return False
    
    # Test data loading
    print("\n📈 Testing data loading...")
    students = data_access.get_students()
    quizzes = data_access.get_quizzes()
    print(f"✅ Loaded {len(students)} students and {len(quizzes)} quizzes")
    
    # Test role-based access
    print("\n🛡️ Testing role-based access...")
    role_manager.set_admin('admin_grade8_north')
    admin = role_manager.get_current_admin()
    print(f"✅ Admin role set: Grade {admin.grade}, Region {admin.region}")
    
    # Test a simple query
    print("\n💬 Testing query processing...")
    test_query = "Which students haven't submitted their homework yet?"
    print(f"Query: {test_query}")
    
    try:
        results = query_engine.execute_query(test_query)
        print(f"✅ Query executed successfully! Found {len(results)} results")
        if len(results) > 0:
            print("\nSample results:")
            print(results.head().to_string())
    except Exception as e:
        print(f"❌ Query failed: {e}")
        return False
    
    print("\n✅ All tests passed! System is ready to use.")
    print("\n🚀 To launch the Streamlit app, run: streamlit run app.py")
    return True


if __name__ == "__main__":
    success = test_system()
    sys.exit(0 if success else 1)

