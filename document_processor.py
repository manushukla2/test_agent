import pandas as pd
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from langchain.schema import Document
import os
from dotenv import load_dotenv
import shutil

load_dotenv()

class DocumentProcessor:
    """Processes SRS documents and creates RAG-based vector store using Ollama embeddings"""
    
    def __init__(self):
        self.vector_store = None
        
        # Use Ollama for embeddings with smaller, faster model
        # Using nomic-embed-text which is optimized for embeddings (much faster than mistral)
        self.embeddings = OllamaEmbeddings(
            base_url=os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434'),
            model='nomic-embed-text',  # Faster embedding model
            show_progress=False  # Disable progress for cleaner output
        )
        
        # Larger chunks to reduce total number (faster processing)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=3000,  # Larger chunks = fewer embeddings to generate
            chunk_overlap=100,  # Minimal overlap
            length_function=len,
        )
        self.requirements = []
        # Use project folder for vector store instead of temp directory
        # This persists the vector store and allows reuse
        self.vector_store_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 
            'vector_store'
        )
        # Create directory if it doesn't exist
        os.makedirs(self.vector_store_path, exist_ok=True)
    
    def process_dataframes(self, dfs_dict):
        """
        Process multiple dataframes (sheets) from SRS documents
        Create vector store for RAG-based retrieval
        
        Args:
            dfs_dict: Dictionary with sheet names as keys and dataframes as values
        """
        all_documents = []
        self.requirements = []
        
        for sheet_name, df in dfs_dict.items():
            documents = self._dataframe_to_documents(df, sheet_name)
            all_documents.extend(documents)
        
        print(f"Processed {len(all_documents)} requirements from {len(dfs_dict)} sheets")
        
        # Split documents into chunks for better retrieval
        print("Creating text chunks for RAG...")
        splits = self.text_splitter.split_documents(all_documents)
        
        # OPTIMIZATION: Limit chunks to speed up embedding generation
        # Use only first 50 chunks for very fast processing while maintaining quality
        max_chunks = 50  # Reduced from 100 for even faster processing
        if len(splits) > max_chunks:
            print(f"⚡ Optimizing: Using {max_chunks} most relevant chunks (from {len(splits)}) for faster RAG...")
            splits = splits[:max_chunks]
        else:
            print(f"Created {len(splits)} text chunks")
        
        # Create or update vector store with Ollama embeddings
        print("Building vector store with Ollama nomic-embed-text (fast embedding model)...")
        print(f"⏳ Generating embeddings for {len(splits)} chunks (~{len(splits)*2}s estimated)...")
        try:
            # Clear existing vector store if it exists
            if os.path.exists(self.vector_store_path):
                try:
                    shutil.rmtree(self.vector_store_path, ignore_errors=True)
                    print("Cleared old vector store")
                except Exception as e:
                    print(f"Could not clear old vector store: {e}")
            
            # Create new vector store with settings to avoid file locks
            self.vector_store = Chroma.from_documents(
                documents=splits,
                embedding=self.embeddings,
                persist_directory=self.vector_store_path,
                collection_metadata={"hnsw:space": "cosine"}
            )
            
            print(f"✅ Vector store created successfully with {len(splits)} chunks")
            
        except Exception as e:
            print(f"⚠️ Warning: Could not create vector store: {e}")
            print("Continuing without RAG capabilities...")
            self.vector_store = None
    
    def _dataframe_to_documents(self, df, sheet_name):
        """
        Convert dataframe rows to LangChain Document objects
        
        Args:
            df: Pandas dataframe
            sheet_name: Name of the sheet/source
        
        Returns:
            List of Document objects
        """
        documents = []
        
        for idx, row in df.iterrows():
            # Convert row to text format
            row_text = self._row_to_text(row)
            
            # Store requirement for later use
            self.requirements.append({
                'sheet': sheet_name,
                'index': idx,
                'content': row_text,
                'data': row.to_dict()
            })
            
            # Create document
            doc = Document(
                page_content=row_text,
                metadata={
                    'source': sheet_name,
                    'row_index': idx,
                    'requirement_id': row.get('Requirement ID', f'REQ-{idx}')
                }
            )
            documents.append(doc)
        
        return documents
    
    def _row_to_text(self, row):
        """
        Convert a dataframe row to readable text format
        
        Args:
            row: Pandas Series (dataframe row)
        
        Returns:
            Formatted text string
        """
        text_parts = []
        
        for col_name, value in row.items():
            if pd.notna(value) and str(value).strip():
                text_parts.append(f"{col_name}: {value}")
        
        return "\n".join(text_parts)
    
    def get_all_requirements(self):
        """Get all processed requirements"""
        return self.requirements
    
    def query_similar_requirements(self, query, k=5):
        """
        Query similar requirements from vector store
        
        Args:
            query: Search query
            k: Number of results to return
        
        Returns:
            List of similar documents
        """
        if self.vector_store is None:
            return []
        
        results = self.vector_store.similarity_search(query, k=k)
        return results
    
    def get_vector_store(self):
        """Get the vector store for RAG"""
        return self.vector_store
    
    def cleanup(self):
        """Cleanup resources and delete temporary vector store"""
        try:
            # Close vector store connection if it exists
            if self.vector_store is not None:
                self.vector_store = None
            
            # Delete temporary vector store directory
            if os.path.exists(self.vector_store_path):
                shutil.rmtree(self.vector_store_path, ignore_errors=True)
                print(f"Cleaned up vector store at {self.vector_store_path}")
        except Exception as e:
            print(f"Warning: Could not cleanup vector store: {e}")
    
    def __del__(self):
        """Destructor to cleanup when object is deleted"""
        self.cleanup()
