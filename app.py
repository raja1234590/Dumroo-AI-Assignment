"""
Streamlit Application for Dumroo Admin Panel
Natural Language Query Interface with Role-Based Access Control
"""
import streamlit as st
import pandas as pd
import os
import sys
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_access import DataAccess
from src.role_manager import RoleManager
from src.query_processor import QueryProcessor
from src.query_engine import QueryEngine


# Page configuration
st.set_page_config(
    page_title="Dumroo Admin Panel - AI Query System",
    page_icon="🎓",
    layout="wide"
)

# Initialize session state
if 'query_engine' not in st.session_state:
    # Initialize components
    data_access = DataAccess()
    role_manager = RoleManager()
    st.session_state.role_manager = role_manager
    st.session_state.data_access = data_access
    st.session_state.query_engine = None  # Will be initialized after API key is set

# Check for API key - allow user to enter it in the interface
api_key = os.getenv("OPENAI_API_KEY") or st.session_state.get('openai_api_key', '')

if not api_key:
    st.title("🎓 Dumroo Admin Panel - Setup")
    st.markdown("### 🔑 OpenAI API Key Required")
    st.info("""
    **To use this AI-powered query system, you need an OpenAI API key.**
    
    **How to get your API key:**
    1. Go to https://platform.openai.com/api-keys
    2. Sign in or create an account
    3. Click "Create new secret key"
    4. Copy the key and paste it below
    
    **Note:** Your API key will be stored in this session only. For permanent setup, set the `OPENAI_API_KEY` environment variable.
    """)
    
    api_key_input = st.text_input(
        "Enter your OpenAI API Key:",
        type="password",
        placeholder="sk-...",
        key="api_key_input"
    )
    
    if st.button("✅ Save API Key", type="primary"):
        if api_key_input and api_key_input.startswith("sk-"):
            st.session_state.openai_api_key = api_key_input
            st.success("API Key saved! Refreshing...")
            st.rerun()
        else:
            st.error("Please enter a valid OpenAI API key (should start with 'sk-')")
    
    st.stop()

# Initialize query engine if API key is available
if st.session_state.query_engine is None and api_key:
    try:
        query_processor = QueryProcessor(api_key=api_key)
        query_engine = QueryEngine(
            st.session_state.data_access, 
            st.session_state.role_manager, 
            query_processor
        )
        st.session_state.query_engine = query_engine
        st.session_state.use_fallback = False
    except Exception as e:
        error_msg = str(e)
        # Check if it's a quota/billing error
        if 'quota' in error_msg.lower() or 'insufficient_quota' in error_msg.lower() or '429' in error_msg:
            st.warning("⚠️ OpenAI API Quota Exceeded")
            st.info("""
            **Your OpenAI API key has exceeded its quota or billing is not set up.**
            
            **Options:**
            1. **Add billing to your OpenAI account** at https://platform.openai.com/account/billing
            2. **Use fallback mode** - The app will use a simple rule-based parser (less accurate but works without API)
            
            Click "Use Fallback Mode" below to continue with basic functionality.
            """)
            if st.button("🔄 Use Fallback Mode (No API Required)", type="primary"):
                st.session_state.use_fallback = True
                # Create a simple fallback processor
                from src.query_processor import QueryProcessor
                # We'll handle fallback in the query execution
                st.rerun()
            st.stop()
        else:
            st.error(f"Error initializing query processor: {error_msg}")
            st.info("Please check your API key and try again.")
            st.stop()

# Title and description
st.title("🎓 Dumroo Admin Panel - AI Query System")
st.markdown("Ask questions in plain English to query student data, homework submissions, quizzes, and performance metrics.")

# Sidebar for admin selection
st.sidebar.header("Admin Configuration")
st.sidebar.markdown("Select your admin role to set access permissions:")

admin_options = {
    "Grade 8 North Region Admin": "admin_grade8_north",
    "Grade 7 South Region Admin": "admin_grade7_south",
    "Grade 9 East Region Admin": "admin_grade9_east",
    "Class 8A Admin": "admin_class8a",
    "West Region Admin": "admin_west_region",
    "Super Admin (Full Access)": "super_admin",
}

selected_admin = st.sidebar.selectbox(
    "Select Admin Role",
    options=list(admin_options.keys()),
    index=0
)

# Set admin role
admin_id = admin_options[selected_admin]
st.session_state.role_manager.set_admin(admin_id)

# Display current admin scope
current_admin = st.session_state.role_manager.get_current_admin()
st.sidebar.markdown("### Current Access Scope:")
if current_admin.is_super_admin:
    st.sidebar.success("✅ Full Access (Super Admin)")
else:
    scope_info = []
    if current_admin.grade:
        scope_info.append(f"Grade: {current_admin.grade}")
    if current_admin.class_name:
        scope_info.append(f"Class: {current_admin.class_name}")
    if current_admin.region:
        scope_info.append(f"Region: {current_admin.region}")
    if scope_info:
        st.sidebar.info(" | ".join(scope_info))
    else:
        st.sidebar.warning("⚠️ Restricted Access")

# Example queries
st.sidebar.markdown("### Example Queries:")
example_queries = [
    "Which students haven't submitted their homework yet?",
    "Show me performance data for Grade 8 from last week",
    "List all upcoming quizzes scheduled for next week",
    "What are the quiz scores for Class A?",
    "Show me all students in Grade 7",
]

for i, example in enumerate(example_queries):
    if st.sidebar.button(f"📝 {example}", key=f"example_{i}"):
        st.session_state.query_input = example

# Main query interface
st.markdown("---")
st.subheader("💬 Ask a Question")

# Query input
query_input = st.text_input(
    "Enter your question:",
    value=st.session_state.get('query_input', ''),
    placeholder="e.g., Which students haven't submitted their homework yet?",
    key="query_input_main"
)

col1, col2 = st.columns([1, 5])
with col1:
    submit_button = st.button("🔍 Query", type="primary", use_container_width=True)

# Process query
if submit_button and query_input:
    with st.spinner("Processing your query..."):
        try:
            # Check if query mentions a different grade/class/region than admin's scope
            current_admin = st.session_state.role_manager.get_current_admin()
            query_lower = query_input.lower()
            
            # Execute query
            results_df = st.session_state.query_engine.execute_query(query_input)
            
            # Check if query was automatically filtered
            auto_filtered = False
            filter_message = []
            if current_admin and not current_admin.is_super_admin:
                # Check if query mentioned grade 7 but admin is grade 8
                if 'grade 7' in query_lower and current_admin.grade == 8:
                    auto_filtered = True
                    filter_message.append("Your query mentioned Grade 7, but results are filtered to Grade 8 (your access scope).")
                elif 'grade 8' in query_lower and current_admin.grade == 7:
                    auto_filtered = True
                    filter_message.append("Your query mentioned Grade 8, but results are filtered to Grade 7 (your access scope).")
                elif 'grade 9' in query_lower and current_admin.grade != 9:
                    auto_filtered = True
                    filter_message.append(f"Your query mentioned Grade 9, but results are filtered to Grade {current_admin.grade} (your access scope).")
            
            # Display results
            st.markdown("### 📊 Results")
            
            if auto_filtered:
                st.info("ℹ️ " + " ".join(filter_message))
            
            if results_df.empty:
                st.warning("No results found matching your query and access permissions.")
                # Show debug info to help diagnose
                with st.expander("🔍 Debug Information"):
                    st.write("**Your Query:**", query_input)
                    try:
                        # Try to show what was parsed
                        parsed = st.session_state.query_engine.query_processor._fallback_parse(query_input)
                        st.write("**Parsed Parameters:**")
                        st.json(parsed)
                        
                        current_admin = st.session_state.role_manager.get_current_admin()
                        st.write("**Your Admin Role:**")
                        st.json({
                            "grade": current_admin.grade,
                            "class": current_admin.class_name,
                            "region": current_admin.region,
                            "is_super_admin": current_admin.is_super_admin
                        })
                        
                        # Show what data exists
                        all_data = st.session_state.data_access.get_students()
                        st.write(f"**Total students in database:** {len(all_data)}")
                        if len(all_data) > 0:
                            st.write("**Sample data:**")
                            st.dataframe(all_data.head(3))
                    except Exception as debug_error:
                        st.write(f"Debug error: {str(debug_error)}")
            else:
                # Show formatted summary
                formatted_results = st.session_state.query_engine.format_results(results_df, query_input)
                st.markdown(f"**Found {len(results_df)} result(s)**")
                
                # Display as table
                st.dataframe(results_df, use_container_width=True)
                
                # Show formatted text summary
                with st.expander("📝 Detailed Summary"):
                    st.text(formatted_results)
                
                # Download option
                csv = results_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Results as CSV",
                    data=csv,
                    file_name=f"query_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        except PermissionError as e:
            # This shouldn't happen anymore with the new auto-filtering, but keep it as a fallback
            st.warning(f"⚠️ Query automatically filtered to your access scope")
            st.info("""
            Your query requested data outside your admin scope. The system automatically filtered it to show only data you have access to.
            
            **Tip:** Select "Super Admin (Full Access)" from the sidebar if you want to see all data.
            """)
            # Try to execute with auto-filtering
            try:
                query_params = st.session_state.query_engine.query_processor._fallback_parse(query_input)
                filtered_params = st.session_state.role_manager.validate_and_filter_query(query_params)
                results_df = st.session_state.data_access.execute_query(filtered_params)
                if not results_df.empty:
                    st.markdown("### 📊 Results (Filtered to Your Scope)")
                    st.markdown(f"**Found {len(results_df)} result(s)**")
                    st.dataframe(results_df, use_container_width=True)
            except:
                pass
        
        except Exception as e:
            error_msg = str(e)
            # Check if it's a quota error
            if 'quota' in error_msg.lower() or 'insufficient_quota' in error_msg.lower() or '429' in error_msg:
                st.error("❌ OpenAI API Quota Exceeded")
                st.warning("""
                **Your OpenAI API account has exceeded its quota or billing is not set up.**
                
                **To fix this:**
                1. Go to https://platform.openai.com/account/billing
                2. Add a payment method and add credits
                3. Refresh this page and try again
                
                **Note:** The app will automatically use fallback mode (rule-based parsing) for your queries.
                This is less accurate but works without the API.
                """)
                # Try to use fallback parser
                try:
                    st.info("🔄 Attempting to use fallback parser...")
                    query_params = st.session_state.query_engine.query_processor._fallback_parse(query_input)
                    
                    # Debug: Show what was parsed
                    with st.expander("🔍 Debug: Parsed Query Parameters"):
                        st.json(query_params)
                    
                    filtered_params = st.session_state.role_manager.validate_and_filter_query(query_params)
                    
                    # Debug: Show filtered params
                    with st.expander("🔍 Debug: Filtered Parameters (after role check)"):
                        st.json(filtered_params)
                    
                    results_df = st.session_state.data_access.execute_query(filtered_params)
                    
                    if not results_df.empty:
                        st.success("✅ Using fallback parser (limited functionality)")
                        st.markdown(f"**Found {len(results_df)} result(s)**")
                        st.dataframe(results_df, use_container_width=True)
                    else:
                        st.warning("⚠️ No results found. The fallback parser may not have understood your query correctly.")
                        st.info("""
                        **Try these query formats:**
                        - "Which students haven't submitted their homework yet?"
                        - "Show me students in Grade 8"
                        - "List quizzes for next week"
                        - "Show performance data for Grade 8"
                        """)
                except Exception as fallback_error:
                    st.error(f"Fallback parser failed: {str(fallback_error)}")
                    import traceback
                    with st.expander("🔍 Error Details"):
                        st.code(traceback.format_exc())
            else:
                st.error(f"❌ Error processing query: {error_msg}")
                st.info("Please try rephrasing your question or check the example queries in the sidebar.")

# Data overview section
with st.expander("📈 Data Overview"):
    st.subheader("Available Data Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        all_students = st.session_state.data_access.get_students()
        st.metric("Total Students", len(all_students))
    
    with col2:
        all_quizzes = st.session_state.data_access.get_quizzes()
        st.metric("Total Quizzes", len(all_quizzes))
    
    with col3:
        pending_homework = st.session_state.data_access.get_homework_submissions(submitted=False)
        st.metric("Pending Homework", len(pending_homework))
    
    # Show filtered data based on current admin role
    st.markdown("### Your Accessible Data")
    filtered_students = st.session_state.data_access.get_students(
        grade=current_admin.grade if current_admin else None,
        class_name=current_admin.class_name if current_admin else None,
        region=current_admin.region if current_admin else None
    )
    st.dataframe(filtered_students, use_container_width=True)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "Dumroo Admin Panel - AI-Powered Query System | Built with LangChain & Streamlit"
    "</div>",
    unsafe_allow_html=True
)

