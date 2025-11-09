# 🧪 AI-Powered Test Case Generator with RAG

An intelligent test case generation system that uses **RAG (Retrieval-Augmented Generation)** with Ollama Mistral and LangChain to automatically generate comprehensive, context-aware test cases from SRS (Software Requirements Specification) documents.

## 🎯 Features

- **🧠 RAG-Based Intelligence**: Uses vector embeddings and semantic search for context-aware generation
- **Multi-Sheet SRS Support**: Upload CSV/Excel files with multiple sheets
- **ChromaDB Vector Store**: Efficient storage and retrieval of requirement embeddings
- **Ollama Embeddings**: Uses Mistral for both embeddings and generation (fully local)
- **Context-Aware Test Cases**: Considers related requirements when generating tests
- **SDET-Level Quality**: Generates test cases like an experienced SDET engineer
- **Multiple Test Types**: Functional, Integration, Regression, Performance, Security, Usability, Boundary, and Negative tests
- **Customizable Output**: Adjust detail level and included sections
- **User-Friendly UI**: Built with Streamlit for easy interaction

## 📋 Prerequisites

1. **Python 3.8+**
2. **Ollama** installed and running with Mistral model

### Install Ollama and Mistral

```bash
# Install Ollama from https://ollama.ai/

# Pull Mistral model
ollama pull mistral

# Verify it's running
ollama list
```

## 🚀 Installation

1. **Clone or navigate to the project directory**

```bash
cd c:\Users\manus\OneDrive\Desktop\testing_Agent
```

2. **Create a virtual environment (recommended)**

```bash
python -m venv venv
.\venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Edit `.env` file if needed (default values should work):

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral
VECTOR_STORE_PATH=./vector_store
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

## 🏃‍♂️ Running the Application

1. **Ensure Ollama is running**

```bash
ollama serve
```

2. **Start the Streamlit application**

```bash
streamlit run app.py
```

3. **Open your browser** to `http://localhost:8501`

## 📖 How to Use

1. **Upload SRS Documents**
   - Click "Browse files" and select your CSV or Excel files
   - The system supports multiple sheets in Excel files
   - Preview your uploaded data

2. **Configure Test Case Generation**
   - Select test case types (Functional, Integration, Negative, etc.)
   - Choose detail level (Brief, Standard, or Detailed)
   - Toggle options for test data and preconditions

3. **Generate Test Cases**
   - Click "🚀 Generate Test Cases"
   - Wait for AI processing (uses RAG to understand context)
   - View generated test cases in structured format

4. **Download Results**
   - Click "📥 Download Test Cases" to save as text file

## 📁 Project Structure

```
testing_Agent/
│
├── app.py                      # Main Streamlit application
├── test_case_generator.py      # Test case generation logic with Ollama
├── document_processor.py       # SRS document processing and RAG setup
├── requirements.txt            # Python dependencies
├── .env                        # Environment configuration
├── README.md                   # This file
│
└── vector_store/               # Auto-created: ChromaDB vector store
```

## 🔧 Configuration Options

### Test Case Types
- **Functional**: Tests core functionality
- **Integration**: Tests component interactions
- **Regression**: Ensures existing features still work
- **Performance**: Tests speed and efficiency
- **Security**: Tests for vulnerabilities
- **Usability**: Tests user experience
- **Boundary**: Tests edge cases and limits
- **Negative**: Tests error handling

### Detail Levels
- **Brief**: 1 test case per requirement
- **Standard**: 2 test cases per requirement
- **Detailed**: 3 test cases per requirement

## 📊 Sample SRS Format

Your CSV/Excel file should have columns like:

```csv
Requirement ID,Module,Description,Priority,Type,Acceptance Criteria
REQ-001,Login,User login with email and password,High,Functional,User can login successfully
REQ-002,Dashboard,Display user statistics,Medium,Functional,Statistics load within 2 seconds
```

## 🛠️ Troubleshooting

### Ollama Not Connected
- Ensure Ollama is running: `ollama serve`
- Verify Mistral is installed: `ollama list`
- Check Ollama URL in `.env` file

### Slow Generation
- Mistral model requires good CPU/GPU
- Reduce number of requirements processed
- Lower the detail level

### Memory Issues
- Reduce `CHUNK_SIZE` in `.env`
- Process fewer requirements at once
- Restart the application

## 🎨 Customization

### Change LLM Model
Edit `.env`:
```env
OLLAMA_MODEL=llama2  # or any other Ollama model
```

### Adjust Chunk Sizes
Edit `.env`:
```env
CHUNK_SIZE=500
CHUNK_OVERLAP=100
```

## 🤝 Contributing

Feel free to enhance this system:
- Add more test case templates
- Improve prompt engineering
- Add export formats (Excel, JSON)
- Integrate with test management tools

## 📝 License

This project is open source and available for modification.

## 🙏 Credits

Built with:
- **Streamlit** - UI framework
- **LangChain** - RAG framework
- **Ollama** - Local LLM runtime
- **Mistral** - Language model
- **ChromaDB** - Vector database

---

**Happy Testing! 🧪✨**
