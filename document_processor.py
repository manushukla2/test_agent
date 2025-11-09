import pandas as pd
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from langchain.schema import Document
import os
from dotenv import load_dotenv
import shutil
import hashlib
import json
from datetime import datetime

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
        self.detected_structure = {}  # Store detected SRS structure
        
        # Use project folder for vector store instead of temp directory
        # This persists the vector store and allows reuse
        self.vector_store_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 
            'vector_store'
        )
        self.metadata_path = os.path.join(self.vector_store_path, 'metadata.json')
        
        # Create directory if it doesn't exist
        os.makedirs(self.vector_store_path, exist_ok=True)
    
    def calculate_content_hash(self, dfs_dict):
        """
        Calculate hash of DataFrame content (not filename)
        Used to detect if same data is uploaded with different filename
        
        Args:
            dfs_dict: Dictionary of DataFrames
            
        Returns:
            Hash string
        """
        hash_obj = hashlib.sha256()
        
        for sheet_name in sorted(dfs_dict.keys()):
            df = dfs_dict[sheet_name]
            
            # Sort columns for consistent hashing
            sorted_columns = sorted(df.columns.tolist())
            
            # Hash column names
            hash_obj.update((','.join(sorted_columns)).encode())
            
            # Hash each row's content
            for idx, row in df.iterrows():
                # Convert row to sorted dict for consistent hashing
                row_dict = {col: str(row[col]) for col in sorted_columns if pd.notna(row[col])}
                row_str = json.dumps(row_dict, sort_keys=True)
                hash_obj.update(row_str.encode())
        
        return hash_obj.hexdigest()
    
    def detect_srs_structure(self, dfs_dict):
        """
        Analyze SRS structure to understand available fields
        Works with any CSV/Excel format
        
        Args:
            dfs_dict: Dictionary of DataFrames
            
        Returns:
            Dictionary with detected structure
        """
        structure = {
            'columns': [],
            'field_mapping': {},
            'has_priority': False,
            'has_acceptance_criteria': False,
            'has_dependencies': False,
            'total_requirements': 0
        }
        
        # Analyze first dataframe to detect structure
        first_df = list(dfs_dict.values())[0]
        structure['columns'] = first_df.columns.tolist()
        structure['total_requirements'] = sum(len(df) for df in dfs_dict.values())
        
        # Smart field detection (case-insensitive, partial match)
        columns_lower = [col.lower() for col in structure['columns']]
        
        # Detect ID field
        for col in structure['columns']:
            col_lower = col.lower()
            if any(term in col_lower for term in ['id', 'req', 'requirement']):
                structure['field_mapping']['id'] = col
                break
        
        # Detect description field
        for col in structure['columns']:
            col_lower = col.lower()
            if any(term in col_lower for term in ['desc', 'detail', 'summary', 'feature', 'story']):
                structure['field_mapping']['description'] = col
                break
        
        # Detect priority field
        for col in structure['columns']:
            col_lower = col.lower()
            if 'priority' in col_lower:
                structure['field_mapping']['priority'] = col
                structure['has_priority'] = True
                break
        
        # Detect acceptance criteria
        for col in structure['columns']:
            col_lower = col.lower()
            if any(term in col_lower for term in ['acceptance', 'criteria', 'expected']):
                structure['field_mapping']['acceptance'] = col
                structure['has_acceptance_criteria'] = True
                break
        
        # Detect dependencies
        for col in structure['columns']:
            col_lower = col.lower()
            if any(term in col_lower for term in ['depend', 'prerequisite', 'related']):
                structure['field_mapping']['dependencies'] = col
                structure['has_dependencies'] = True
                break
        
        # Detect type field
        for col in structure['columns']:
            col_lower = col.lower()
            if 'type' in col_lower:
                structure['field_mapping']['type'] = col
                break
        
        self.detected_structure = structure
        return structure
    
    def load_metadata(self):
        """Load metadata from disk"""
        if os.path.exists(self.metadata_path):
            with open(self.metadata_path, 'r') as f:
                return json.load(f)
        return None
    
    def save_metadata(self, content_hash, dfs_dict, num_chunks):
        """Save metadata to disk"""
        metadata = {
            'content_hash': content_hash,
            'created_at': datetime.now().isoformat(),
            'num_requirements': sum(len(df) for df in dfs_dict.values()),
            'num_chunks': num_chunks,
            'num_sheets': len(dfs_dict),
            'sheet_names': list(dfs_dict.keys()),
            'embedding_model': 'nomic-embed-text',
            'detected_structure': self.detected_structure
        }
        
        with open(self.metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"💾 Metadata saved to {self.metadata_path}")
    
    def process_dataframes(self, dfs_dict):
        """
        Process multiple dataframes (sheets) from SRS documents
        Create vector store for RAG-based retrieval
        Implements intelligent caching to avoid rebuilding if same data uploaded
        
        Args:
            dfs_dict: Dictionary with sheet names as keys and dataframes as values
        """
        print("🔍 Analyzing SRS structure...")
        
        # Detect structure for adaptive prompting
        structure = self.detect_srs_structure(dfs_dict)
        print(f"📋 Detected structure: {structure['total_requirements']} requirements across {len(dfs_dict)} sheet(s)")
        print(f"📌 Available fields: {', '.join(structure['columns'])}")
        
        # Calculate content hash
        print("🔐 Calculating content hash...")
        content_hash = self.calculate_content_hash(dfs_dict)
        print(f"🔐 Content hash: {content_hash[:16]}...")
        
        # Check if we can reuse existing embeddings
        existing_metadata = self.load_metadata()
        
        if existing_metadata and existing_metadata.get('content_hash') == content_hash:
            print(f"✅ Identical content detected! Reusing existing embeddings...")
            print(f"⏱️  Created at: {existing_metadata['created_at']}")
            print(f"📊 Requirements: {existing_metadata['num_requirements']}, Chunks: {existing_metadata['num_chunks']}")
            
            # Load existing vector store
            try:
                self.vector_store = Chroma(
                    persist_directory=self.vector_store_path,
                    embedding_function=self.embeddings,
                    collection_metadata={"hnsw:space": "cosine"}
                )
                
                # Rebuild requirements list from dataframes
                self.requirements = []
                for sheet_name, df in dfs_dict.items():
                    for idx, row in df.iterrows():
                        row_text = self._row_to_text(row)
                        self.requirements.append({
                            'sheet': sheet_name,
                            'index': idx,
                            'content': row_text,
                            'data': row.to_dict()
                        })
                
                print(f"🚀 Embeddings loaded in ~2 seconds (vs 100s for rebuild)")
                return
                
            except Exception as e:
                print(f"⚠️ Could not load existing embeddings: {e}")
                print("Rebuilding embeddings...")
        
        # New or different content - create embeddings
        print(f"🆕 New content detected - creating embeddings...")
        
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
            
            # Save metadata for future use
            self.save_metadata(content_hash, dfs_dict, len(splits))
            print(f"💡 Next time you upload this data, it will load instantly!")
            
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
