# 🧪 AI-Powered Test Case Generator

An intelligent test case generation system powered by **RAG (Retrieval-Augmented Generation)** using LangChain and Ollama's Mistral model. Generates comprehensive test cases from SRS documents like an expert SDET engineer.

## 🌟 Key Features

### 1. **Persistent Vector Embeddings** 🔐
- **Content-Based Hashing**: Intelligently detects if the same data is uploaded (even with different filenames)
- **Instant Loading**: Reuse existing embeddings (~2 seconds) instead of rebuilding (~100 seconds)
- **Smart Caching**: Automatically saves knowledge base to `./vector_store/` with metadata
- **98% Speed Improvement**: Skip re-embedding on identical content uploads

### 2. **Universal SRS Format Support** 📋
- **Adaptive Structure Detection**: Automatically analyzes any SRS CSV/Excel format
- **Smart Field Mapping**: Detects ID, description, priority, acceptance criteria, dependencies, type fields
- **Format Agnostic**: Works with any column names (case-insensitive, partial matching)
- **Dynamic Prompting**: Adjusts test case generation based on available fields

### 3. **RAG-Powered Intelligence** 🧠
- **Context-Aware**: Retrieves similar requirements for better test coverage
- **Semantic Search**: Uses nomic-embed-text for fast, accurate embeddings (384 dimensions)
- **Intelligent Chunking**: Optimized for 50 chunks (~100s generation time)
- **Dual Mode**: Toggle between RAG (intelligent) and Direct (fast) generation

### 4. **SDET-Quality Test Cases** ✅
- Generates test cases with: ID, Title, Description, Preconditions, Steps, Expected Results, Test Data, Type, Priority, Notes
- Covers: Happy path, Negative scenarios, Edge cases, Boundary conditions, Integration points
- Multiple test types: Functional, Integration, Regression, Performance, Security, Usability, Boundary, Negative

### 5. **Streamlit UI** 🎨
- Multi-file upload (CSV/Excel with multiple sheets)
- Live progress tracking
- Knowledge base metadata viewer
- Force rebuild option
- Download generated test cases
- Ollama connection status

## 🚀 Quick Start

### Prerequisites
1. **Python 3.11+**
2. **Ollama** with models:
   ```bash
   ollama pull mistral
   ollama pull nomic-embed-text
   ```

### Installation
```bash
# Clone repository
git clone <your-repo>
cd testing_Agent

# Install dependencies
pip install -r requirements.txt

# Create .env file
echo OLLAMA_BASE_URL=http://localhost:11434 > .env
echo OLLAMA_MODEL=mistral >> .env
```

### Run Application
```bash
streamlit run app.py
```

## 📖 How It Works

### First Upload (New Content)
1. **Upload** SRS file (CSV/Excel)
2. **Structure Detection** - Analyzes columns and maps fields
3. **Content Hashing** - Calculates SHA256 hash of data
4. **Chunking** - Splits into 50 optimized chunks
5. **Embedding** - Generates 384-dim vectors (~100 seconds)
6. **Storage** - Saves to `./vector_store/` with metadata
7. **Generation** - Creates test cases with RAG context

### Subsequent Upload (Same Content)
1. **Upload** same data (even with different filename)
2. **Hash Check** - Compares with stored hash
3. **Instant Load** - Loads existing embeddings (~2 seconds)
4. **Generation** - Uses cached knowledge base

### Content Hash Calculation
```python
# Hashes column names + row content (filename-independent)
hash = SHA256(sorted_columns + sorted_row_values)
```

### Structure Detection
Automatically detects:
- **ID fields**: "id", "req", "requirement"
- **Description**: "desc", "detail", "summary", "feature", "story"
- **Priority**: "priority"
- **Acceptance Criteria**: "acceptance", "criteria", "expected"
- **Dependencies**: "depend", "prerequisite", "related"
- **Type**: "type"

### Adaptive Prompting
Generates test case prompts dynamically:
```python
if has_priority:
    prompt += "Consider requirement priority from SRS"
if has_acceptance_criteria:
    prompt += "Validate against acceptance criteria"
if has_dependencies:
    prompt += "Consider dependency requirements"
```

## 📁 Project Structure

```
testing_Agent/
├── app.py                  # Streamlit UI
├── document_processor.py   # SRS processing, RAG, persistence
├── test_case_generator.py  # Test case generation with adaptive prompts
├── requirements.txt        # Python dependencies
├── .env                    # Ollama configuration
├── .gitignore             # Git exclusions
├── README.md              # This file
├── vector_store/          # Persistent embeddings (git-ignored)
│   └── metadata.json      # Content hash, structure, timestamps
└── sample_srs.csv         # Example SRS file
```

## 🔧 Configuration

### Environment Variables (.env)
```bash
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral
```

### Streamlit Options
- **Test Types**: Functional, Integration, Regression, Performance, Security, Usability, Boundary, Negative
- **Detail Level**: Brief (1 TC), Standard (1 TC), Detailed (2 TCs)
- **Number of Requirements**: 1-10
- **RAG Mode**: Enable/Disable context retrieval
- **Include Test Data**: Yes/No
- **Include Preconditions**: Yes/No

## 📊 Performance

| Operation | Time | Description |
|-----------|------|-------------|
| First Upload (New) | ~100s | Generate 50 embeddings |
| Subsequent Upload (Same) | ~2s | Load existing embeddings |
| Test Case Generation | ~30-60s | 3 test cases with RAG |
| Structure Detection | <1s | Analyze columns |
| Content Hashing | <1s | SHA256 calculation |

**Speed Improvement**: 98% faster on cached content (100s → 2s)

## 🛠️ Advanced Features

### Force Rebuild
Click "🔄 Force Rebuild Embeddings" in sidebar to:
- Clear cached embeddings
- Force re-analysis on next upload
- Useful after Ollama model updates

### Metadata Viewer
View knowledge base info:
- Creation timestamp
- Number of requirements
- Number of chunks
- Detected SRS format

### Multi-Sheet Support
- Upload Excel files with multiple sheets
- Each sheet processed separately
- Combined knowledge base

## 🔍 Example SRS Formats Supported

### Format 1: User Stories
```csv
Story ID,User Story,Acceptance Criteria,Priority
US-001,As a user I want to login,Login successful with valid credentials,High
```

### Format 2: Traditional Requirements
```csv
Req ID,Description,Type,Dependencies
REQ-001,System shall validate input,Functional,REQ-002
```

### Format 3: Minimal Format
```csv
ID,Description
1,Login feature
2,Dashboard view
```

**All formats work!** The system adapts automatically.

## 🐛 Troubleshooting

### Ollama Not Connected
```bash
# Start Ollama service
ollama serve

# Verify models
ollama list
```

### Embeddings Too Slow
- Reduce chunk count in `document_processor.py` (max_chunks)
- Use smaller model (already using nomic-embed-text, fastest option)
- Upgrade CPU (embeddings are CPU-bound)

### Vector Store Errors
1. Click "Force Rebuild Embeddings"
2. Delete `./vector_store/` manually
3. Restart application

### Out of Memory
- Reduce `max_requirements` slider
- Use "Brief" detail level
- Process fewer files at once

## 📚 Dependencies

```
streamlit>=1.29.0
langchain>=0.1.0
langchain-community>=0.0.10
pandas>=2.1.4
chromadb>=0.4.22
sentence-transformers>=2.2.2
torch>=2.1.0
ollama>=0.1.0
python-dotenv>=1.0.0
```

## 🎯 Use Cases

1. **QA Teams**: Generate test cases from requirements docs
2. **SDET Engineers**: Accelerate test planning
3. **Product Managers**: Validate requirement testability
4. **Automation Teams**: Create test automation templates
5. **Compliance**: Generate audit-ready test documentation

## 🔐 Data Privacy

- **Local Processing**: All data processed locally with Ollama
- **No Cloud Calls**: Zero external API calls
- **Git-Ignored Storage**: `vector_store/` excluded from version control
- **Content Hashing**: Only stores SHA256 hashes, not raw data in metadata

## 🤝 Contributing

1. Fork repository
2. Create feature branch
3. Make changes
4. Test with different SRS formats
5. Submit pull request

## 📝 License

MIT License - See LICENSE file

## 🙏 Acknowledgments

- **LangChain**: RAG framework
- **Ollama**: Local LLM runtime
- **ChromaDB**: Vector database
- **Streamlit**: Web UI framework
- **Mistral AI**: Language model
- **nomic-embed-text**: Fast embedding model

---

Built with ❤️ for SDET Engineers | Powered by Ollama + LangChain RAG
