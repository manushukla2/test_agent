import streamlit as st
import pandas as pd
from pathlib import Path
import os
from test_case_generator import TestCaseGenerator
from document_processor import DocumentProcessor

# Page configuration
st.set_page_config(
    page_title="AI Test Case Generator",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .test-case-box {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 5px solid #1f77b4;
        color: #000000;
    }
    .test-case-content {
        color: #1f1f1f;
        white-space: pre-wrap;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        line-height: 1.6;
    }
    .requirement-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'test_generator' not in st.session_state:
        st.session_state.test_generator = TestCaseGenerator()
    if 'doc_processor' not in st.session_state:
        st.session_state.doc_processor = DocumentProcessor()
    if 'srs_processed' not in st.session_state:
        st.session_state.srs_processed = False
    if 'test_cases' not in st.session_state:
        st.session_state.test_cases = []

def display_srs_preview(dfs_dict):
    """Display preview of uploaded SRS sheets"""
    st.subheader("📄 SRS Document Preview")
    
    for sheet_name, df in dfs_dict.items():
        with st.expander(f"Sheet: {sheet_name} ({len(df)} rows)"):
            st.dataframe(df.head(10), use_container_width=True)

def display_test_cases(test_cases):
    """Display generated test cases in a structured format"""
    st.subheader("🧪 Generated Test Cases")
    
    for idx, test_case in enumerate(test_cases, 1):
        with st.container():
            # Display with colored header
            st.markdown(f"### 📝 Test Case #{idx}")
            
            # Display test case content in a code block for visibility
            st.code(test_case, language=None)
            
            st.markdown("---")

def main():
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🧪 AI-Powered Test Case Generator</h1>', unsafe_allow_html=True)
    st.markdown("### Upload your SRS documents and let RAG-powered AI generate comprehensive test cases like an SDET engineer")
    st.info("🔬 **RAG-Powered**: Uses Retrieval-Augmented Generation for context-aware, intelligent test case creation")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Ollama status check - only if test_generator is initialized
        if 'test_generator' in st.session_state:
            ollama_status = st.session_state.test_generator.check_ollama_connection()
            if ollama_status:
                st.success("✅ Ollama Connected")
            else:
                st.error("❌ Ollama Not Connected")
                st.info("Please ensure Ollama is running with Mistral model installed.")
        else:
            st.info("🔄 Initializing...")
        
        # RAG status indicator
        if 'doc_processor' in st.session_state and st.session_state.srs_processed:
            vector_store = st.session_state.doc_processor.get_vector_store()
            if vector_store is not None:
                st.success("🧠 RAG Enabled (Context-Aware)")
                
                # Display metadata if available
                metadata = st.session_state.doc_processor.load_metadata()
                if metadata:
                    with st.expander("📊 Knowledge Base Info"):
                        st.write(f"**Created:** {metadata.get('created_at', 'N/A')}")
                        st.write(f"**Requirements:** {metadata.get('num_requirements', 'N/A')}")
                        st.write(f"**Chunks:** {metadata.get('num_chunks', 'N/A')}")
                        st.write(f"**Format:** {', '.join(metadata.get('detected_structure', {}).get('columns', []))[:100]}...")
                    
                    # Force rebuild button
                    if st.button("🔄 Force Rebuild Embeddings", help="Rebuild vector store even if content matches"):
                        import shutil
                        vector_store_path = st.session_state.doc_processor.vector_store_path
                        if os.path.exists(vector_store_path):
                            shutil.rmtree(vector_store_path, ignore_errors=True)
                            os.makedirs(vector_store_path, exist_ok=True)
                        st.session_state.srs_processed = False
                        st.success("✅ Cache cleared! Upload your files again to rebuild.")
                        st.experimental_rerun()
            else:
                st.warning("⚡ RAG Disabled (Direct Mode)")
        
        st.markdown("---")
        
        # Test case generation options
        st.subheader("Test Case Options")
        
        use_rag = st.checkbox("🔬 Use RAG for Context-Aware Generation", value=True, 
                             help="RAG retrieves relevant context from all requirements for smarter test cases.")
        
        test_types = st.multiselect(
            "Test Case Types",
            ["Functional", "Integration", "Regression", "Performance", "Security", "Usability", "Boundary", "Negative"],
            default=["Functional", "Integration", "Negative"]
        )
        
        test_detail_level = st.select_slider(
            "Detail Level",
            options=["Brief", "Standard", "Detailed"],
            value="Brief"
        )
        
        num_requirements = st.slider(
            "Number of Requirements",
            min_value=1,
            max_value=10,
            value=3,
            help="How many requirements to process (fewer = faster)"
        )
        
        include_test_data = st.checkbox("Include Test Data", value=True)
        include_preconditions = st.checkbox("Include Preconditions", value=True)
        
        st.markdown("---")
        st.info("💡 **Tip**: Upload CSV files that contain your SRS requirements")
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📤 Upload SRS Documents")
        uploaded_files = st.file_uploader(
            "Upload CSV files containing SRS",
            type=['csv', 'xlsx', 'xls'],
            accept_multiple_files=True,
            help="Upload one or more CSV/Excel files containing your Software Requirements Specification"
        )
    
    with col2:
        st.subheader("🎯 Generate Test Cases")
        generate_button = st.button("🚀 Generate Test Cases", type="primary", use_container_width=True)
    
    # Process uploaded files
    if uploaded_files:
        st.markdown("---")
        
        try:
            # Read and display SRS files
            all_dfs = {}
            
            for uploaded_file in uploaded_files:
                file_name = uploaded_file.name
                
                if file_name.endswith('.csv'):
                    # For CSV files, treat as single sheet
                    df = pd.read_csv(uploaded_file)
                    all_dfs[file_name] = df
                else:
                    # For Excel files, read all sheets
                    excel_file = pd.ExcelFile(uploaded_file)
                    for sheet_name in excel_file.sheet_names:
                        df = pd.read_excel(uploaded_file, sheet_name=sheet_name)
                        all_dfs[f"{file_name} - {sheet_name}"] = df
            
            # Display preview
            display_srs_preview(all_dfs)
            
            # Process documents for RAG only if enabled
            if use_rag and (not st.session_state.srs_processed or generate_button):
                with st.spinner("Processing SRS documents and building RAG knowledge base..."):
                    st.session_state.doc_processor.process_dataframes(all_dfs)
                    st.session_state.srs_processed = True
                    st.success("✅ SRS documents processed with RAG!")
            elif not use_rag:
                # Simple processing without RAG
                with st.spinner("Processing SRS documents..."):
                    # Just store requirements without vector store
                    for file_name, df in all_dfs.items():
                        for idx, row in df.iterrows():
                            row_text = "\n".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                            st.session_state.doc_processor.requirements.append({
                                'sheet': file_name,
                                'index': idx,
                                'content': row_text,
                                'data': row.to_dict()
                            })
                    st.session_state.srs_processed = True
                    st.success("✅ SRS documents processed (fast mode)!")
            
        except Exception as e:
            st.error(f"Error processing files: {str(e)}")
    
    # Generate test cases
    if generate_button and uploaded_files and st.session_state.srs_processed:
        st.markdown("---")
        
        # Create a progress container
        progress_text = st.empty()
        progress_bar = st.progress(0)
        
        with st.spinner("🤖 AI is generating test cases like an SDET engineer..."):
            try:
                # Get all requirements from processed documents
                requirements = st.session_state.doc_processor.get_all_requirements()
                
                progress_text.text(f"Found {len(requirements)} total requirements. Processing {num_requirements}...")
                progress_bar.progress(10)
                
                # Generate test cases with or without RAG
                if use_rag and st.session_state.doc_processor.get_vector_store() is not None:
                    progress_text.text("Using RAG for intelligent test case generation...")
                    test_cases = st.session_state.test_generator.generate_test_cases_with_rag(
                        doc_processor=st.session_state.doc_processor,
                        requirements=requirements,
                        test_types=test_types,
                        detail_level=test_detail_level,
                        include_test_data=include_test_data,
                        include_preconditions=include_preconditions,
                        max_requirements=num_requirements
                    )
                else:
                    progress_text.text("Generating test cases (fast mode)...")
                    test_cases = st.session_state.test_generator.generate_test_cases(
                        requirements=requirements,
                        test_types=test_types,
                        detail_level=test_detail_level,
                        include_test_data=include_test_data,
                        include_preconditions=include_preconditions,
                        max_requirements=num_requirements
                    )
                
                progress_bar.progress(100)
                progress_text.text("✅ Generation complete!")
                
                st.session_state.test_cases = test_cases
                
                # Display test cases
                if test_cases:
                    st.success(f"✅ Generated {len(test_cases)} test cases successfully!")
                    display_test_cases(test_cases)
                    
                    # Download option
                    test_cases_text = "\n\n".join([f"Test Case #{idx}\n{tc}" for idx, tc in enumerate(test_cases, 1)])
                    st.download_button(
                        label="📥 Download Test Cases",
                        data=test_cases_text,
                        file_name="generated_test_cases.txt",
                        mime="text/plain"
                    )
                else:
                    st.warning("No test cases were generated. Please check your SRS documents.")
                    
            except Exception as e:
                st.error(f"Error generating test cases: {str(e)}")
                st.exception(e)
    
    elif generate_button and not uploaded_files:
        st.warning("⚠️ Please upload SRS documents first!")
    
    # Footer
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; color: #666;'>
            <p>Powered by Ollama Mistral + LangChain RAG | Built with ❤️ for SDET Engineers</p>
        </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
