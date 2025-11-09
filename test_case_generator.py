from langchain_community.llms import Ollama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
import os
from dotenv import load_dotenv
import requests

load_dotenv()

class TestCaseGenerator:
    """Generates test cases using Ollama Mistral and RAG"""
    
    def __init__(self):
        self.ollama_base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.model_name = os.getenv('OLLAMA_MODEL', 'mistral')
        
        # Initialize Ollama LLM
        self.llm = Ollama(
            base_url=self.ollama_base_url,
            model=self.model_name,
            temperature=0.7,
            timeout=60  # 60 second timeout
        )
        
        # Test case generation prompt
        self.prompt_template = self._create_prompt_template()
    
    def _create_prompt_template(self):
        """Create prompt template for test case generation"""
        template = """You are an expert SDET (Software Development Engineer in Test) engineer.
Your task is to generate comprehensive test cases based on the software requirements provided.

Requirements Context:
{context}

Specific Requirement to Test:
{requirement}

Test Case Types to Generate: {test_types}
Detail Level: {detail_level}

Generate test cases following this structure:
1. Test Case ID
2. Test Case Title
3. Objective/Description
4. {preconditions}
5. Test Steps (numbered, clear, and actionable)
6. Expected Results
7. {test_data}
8. Test Type (Functional/Integration/Regression/etc.)
9. Priority (High/Medium/Low)
10. Any special notes or considerations

Generate {num_test_cases} test case(s) covering different scenarios including:
- Happy path (positive scenarios)
- Negative scenarios (invalid inputs, error conditions)
- Edge cases and boundary conditions
- Integration points if applicable

Make the test cases detailed, practical, and executable by a QA engineer.

Test Cases:
"""
        
        return template
    
    def check_ollama_connection(self):
        """Check if Ollama service is running"""
        try:
            response = requests.get(f"{self.ollama_base_url}/api/tags")
            return response.status_code == 200
        except:
            return False
    
    def generate_batch_test_cases(self, requirements, num_test_cases, test_types, 
                                  detected_structure={}, include_preconditions=True, 
                                  include_test_data=True):
        """
        Generate multiple test cases in one batch for speed with smart distribution
        
        Distribution logic based on number of test types selected:
        - 1 type: 10 test cases of that type
        - 2 types: 5 test cases each (5 + 5 = 10)
        - 3 types: 4, 3, 3 test cases (4 + 3 + 3 = 10)
        - 4 types: 5 test cases each (5 + 5 + 5 + 5 = 20)
        
        Args:
            requirements: List of requirement dictionaries
            num_test_cases: Total number of test cases to generate (overridden by distribution logic)
            test_types: List of test case types selected by user
            detected_structure: Detected SRS structure
            include_preconditions: Whether to include preconditions
            include_test_data: Whether to include test data
            
        Returns:
            List of test case strings
        """
        # Calculate distribution based on number of selected test types
        num_types = len(test_types)
        
        if num_types == 0:
            print("⚠️ No test types selected, defaulting to Functional")
            test_types = ["Functional"]
            num_types = 1
        
        # Smart distribution logic
        if num_types == 1:
            distribution = {test_types[0]: 10}
            total_cases = 10
        elif num_types == 2:
            distribution = {test_types[0]: 5, test_types[1]: 5}
            total_cases = 10
        elif num_types == 3:
            distribution = {test_types[0]: 4, test_types[1]: 3, test_types[2]: 3}
            total_cases = 10
        elif num_types >= 4:
            distribution = {test_type: 5 for test_type in test_types[:4]}
            total_cases = 20
        
        print(f"🚀 Batch generating {total_cases} test cases with distribution:")
        for test_type, count in distribution.items():
            print(f"   - {test_type}: {count} test cases")
        
        # Take first few requirements for context
        context_requirements = requirements[:min(5, len(requirements))]
        
        # Build combined context
        combined_context = "\n\n".join([
            f"Requirement {i+1}: {req['content'][:300]}"
            for i, req in enumerate(context_requirements)
        ])
        
        # Build adaptive sections
        preconditions_section = "PRECONDITIONS: [Setup steps]" if include_preconditions else ""
        test_data_section = "TEST DATA: [Input values]" if include_test_data else ""
        
        # Build distribution instructions for the prompt
        distribution_instructions = "\n".join([
            f"- Generate EXACTLY {count} test cases of TEST TYPE: {test_type}"
            for test_type, count in distribution.items()
        ])
        
        # Create optimized batch prompt with distribution
        batch_prompt = f"""You are an expert SDET engineer. Generate {total_cases} comprehensive, DISTINCT test cases based on these requirements.

REQUIREMENTS CONTEXT:
{combined_context}

CRITICAL DISTRIBUTION REQUIREMENT:
{distribution_instructions}

IMPORTANT: 
1. Generate EXACTLY {total_cases} DIFFERENT test cases
2. Follow the distribution above STRICTLY (e.g., if 5 Functional, generate exactly 5 Functional test cases)
3. Each test case MUST have the correct TEST TYPE field matching the distribution

For each test case, use this EXACT format (very important for parsing):

TEST CASE ID: TC-001
TITLE: [Brief title]
DESCRIPTION: [What to test]
{preconditions_section}
STEPS:
1. [Step 1]
2. [Step 2]
3. [Step 3]
EXPECTED RESULT: [What should happen]
{test_data_section}
TEST TYPE: [MUST be one of: {', '.join(test_types)}]
PRIORITY: [High/Medium/Low]
NOTES: [Additional info]

---

Make each test case unique, detailed, and executable. Use the format above for ALL {total_cases} test cases.
Ensure TEST TYPE distribution matches EXACTLY as specified above.
"""
        
        try:
            print(f"⏳ Generating {total_cases} test cases in one batch...")
            response = self.llm.invoke(batch_prompt)
            
            if response and len(response.strip()) > 0:
                # Split response into individual test cases
                test_cases = self._split_batch_response(response, total_cases)
                print(f"✅ Generated {len(test_cases)} test cases in batch")
                
                # Return test cases along with distribution info
                return test_cases
            else:
                print("⚠️ Empty batch response")
                return []
                
        except Exception as e:
            print(f"❌ Batch generation error: {e}")
            return []
    
    def _split_batch_response(self, response, expected_count):
        """
        Split batch response into individual test cases
        
        Args:
            response: Full batch response text
            expected_count: Expected number of test cases
            
        Returns:
            List of individual test case strings
        """
        # Split by test case ID pattern or separator
        import re
        
        # Try splitting by "TEST CASE ID:" or "---"
        parts = re.split(r'(?=TEST CASE ID:|^---$)', response, flags=re.MULTILINE)
        
        test_cases = []
        for part in parts:
            part = part.strip()
            if part and len(part) > 50:  # Valid test case has substantial content
                # Remove separator if present
                part = re.sub(r'^---+', '', part).strip()
                if part:
                    test_cases.append(part)
        
        # If we got fewer than expected, try alternative splitting
        if len(test_cases) < expected_count:
            # Try splitting by double newlines
            parts = response.split('\n\n\n')
            test_cases = [p.strip() for p in parts if p.strip() and len(p.strip()) > 50]
        
        print(f"  → Split into {len(test_cases)} test cases")
        return test_cases[:expected_count]  # Limit to expected count
    
    def _create_adaptive_prompt(self, detected_structure, requirement_text, test_types, 
                               num_test_cases, idx, include_preconditions, include_test_data):
        """
        Create adaptive prompt based on detected SRS structure
        Works with any SRS format
        
        Args:
            detected_structure: Dictionary with detected structure from DocumentProcessor
            requirement_text: The requirement content
            test_types: Types of tests to generate
            num_test_cases: Number of test cases to generate
            idx: Test case index
            include_preconditions: Whether to include preconditions
            include_test_data: Whether to include test data
            
        Returns:
            Adaptive prompt string
        """
        field_mapping = detected_structure.get('field_mapping', {})
        
        # Build adaptive context based on available fields
        available_context = []
        
        if 'id' in field_mapping:
            available_context.append(f"- Requirement has ID field: {field_mapping['id']}")
        
        if 'description' in field_mapping:
            available_context.append(f"- Requirement has description: {field_mapping['description']}")
        
        if detected_structure.get('has_priority'):
            available_context.append(f"- Priority information available: {field_mapping.get('priority')}")
        
        if detected_structure.get('has_acceptance_criteria'):
            available_context.append(f"- Acceptance criteria available: {field_mapping.get('acceptance')}")
        
        if detected_structure.get('has_dependencies'):
            available_context.append(f"- Dependencies tracked: {field_mapping.get('dependencies')}")
        
        context_note = "\n".join(available_context) if available_context else "Using generic SRS format"
        
        # Adaptive sections based on available data
        preconditions_section = "PRECONDITIONS: [Setup steps required]" if include_preconditions else ""
        test_data_section = "TEST DATA: [Specific input values]" if include_test_data else ""
        
        # Special handling based on detected fields
        priority_guidance = ""
        if detected_structure.get('has_priority'):
            priority_guidance = " (consider requirement priority from SRS)"
        
        acceptance_guidance = ""
        if detected_structure.get('has_acceptance_criteria'):
            acceptance_guidance = "\n- Validate against acceptance criteria defined in requirement"
        
        dependency_guidance = ""
        if detected_structure.get('has_dependencies'):
            dependency_guidance = "\n- Consider dependency requirements in test setup"
        
        # Build adaptive prompt
        prompt = f"""You are an expert SDET engineer. Generate {num_test_cases} comprehensive test case(s) for this requirement.

SRS FORMAT CONTEXT:
{context_note}

REQUIREMENT TO TEST:
{requirement_text}

Test Types to Cover: {", ".join(test_types)}

Format each test case as:
TEST CASE ID: TC-{idx}
TITLE: [Brief descriptive title]
DESCRIPTION: [What functionality to test]{acceptance_guidance}
{preconditions_section}{dependency_guidance}
STEPS:
1. [Clear step-by-step instructions]
2. [Be specific and actionable]
3. [Include expected behavior at each step]
EXPECTED RESULT: [What should happen when test passes]
{test_data_section}
TEST TYPE: [Select from: {", ".join(test_types)}]
PRIORITY: [High/Medium/Low based on requirement criticality{priority_guidance}]
NOTES: [Any special considerations or dependencies]

Generate test cases covering:
- Happy path (positive scenarios)
- Negative scenarios (invalid inputs, error conditions)
- Edge cases and boundary conditions
"""
        
        return prompt
    
    def generate_test_cases(self, requirements, test_types, detail_level, 
                          include_test_data=True, include_preconditions=True, 
                          max_requirements=3, doc_processor=None):
        """
        Generate test cases for given requirements using RAG if available
        
        Args:
            requirements: List of requirement dictionaries
            test_types: List of test case types to generate
            detail_level: Level of detail (Brief/Standard/Detailed)
            include_test_data: Whether to include test data
            include_preconditions: Whether to include preconditions
            max_requirements: Maximum number of requirements to process
            doc_processor: DocumentProcessor instance for RAG (optional)
        
        Returns:
            List of generated test cases
        """
        test_cases = []
        
        # Determine number of test cases based on detail level
        num_test_cases_map = {
            'Brief': 1,
            'Standard': 1,
            'Detailed': 2
        }
        num_test_cases = num_test_cases_map.get(detail_level, 1)
        
        # Limit requirements to process (default 3 for faster generation)
        requirements_to_process = requirements[:max_requirements]
        
        print(f"Processing {len(requirements_to_process)} requirements...")
        
        # Check if RAG is available
        use_rag = doc_processor is not None and doc_processor.get_vector_store() is not None
        detected_structure = doc_processor.detected_structure if doc_processor else {}
        
        if use_rag:
            print("✅ Using RAG-based context retrieval for intelligent test generation")
            print(f"📋 Adaptive to SRS format with fields: {', '.join(detected_structure.get('columns', []))}")
        else:
            print("⚠️ RAG not available, using direct generation")
        
        # Process each requirement
        for idx, req in enumerate(requirements_to_process, 1):
            try:
                print(f"Generating test case {idx}/{len(requirements_to_process)}...")
                
                # Build context from requirement
                requirement_text = req['content'][:500]  # Limit context length
                
                # If RAG is available, get similar requirements for context
                rag_context = ""
                if use_rag:
                    try:
                        similar_docs = doc_processor.query_similar_requirements(requirement_text, k=3)
                        if similar_docs:
                            rag_context = "\n\nRelated Requirements for Context:\n"
                            for i, doc in enumerate(similar_docs, 1):
                                rag_context += f"\n{i}. {doc.page_content[:200]}..."
                            print(f"  → Retrieved {len(similar_docs)} related requirements via RAG")
                    except Exception as e:
                        print(f"  → RAG retrieval warning: {e}")
                        rag_context = ""
                
                # Create adaptive prompt based on detected structure
                if detected_structure:
                    prompt = self._create_adaptive_prompt(
                        detected_structure, 
                        requirement_text + rag_context,
                        test_types,
                        num_test_cases,
                        idx,
                        include_preconditions,
                        include_test_data
                    )
                else:
                    # Fallback to generic prompt
                    preconditions_text = "Preconditions/Setup" if include_preconditions else "Preconditions: Not required"
                    test_data_text = "Test Data/Input Values" if include_test_data else "Test Data: As per requirement"
                    
                    prompt = f"""You are an expert SDET engineer. Generate {num_test_cases} comprehensive test case(s) for this requirement:

REQUIREMENT TO TEST:
{requirement_text}
{rag_context}

Test Types to Cover: {", ".join(test_types)}

Format each test case as:
TEST CASE ID: TC-{idx}
TITLE: [Brief descriptive title]
DESCRIPTION: [What functionality to test]
{preconditions_text}
STEPS:
1. [Clear step-by-step instructions]
2. [Be specific and actionable]
3. [Include expected behavior at each step]
EXPECTED RESULT: [What should happen when test passes]
{test_data_text}
TEST TYPE: [Select from: {", ".join(test_types)}]
PRIORITY: [High/Medium/Low based on requirement criticality]
NOTES: [Any special considerations or dependencies]
"""
                
                # Generate test cases using Ollama with timeout
                try:
                    response = self.llm.invoke(prompt)
                    
                    # Add to test cases list
                    if response and len(response.strip()) > 0:
                        test_cases.append(response)
                        print(f"✓ Generated test case {idx}")
                    else:
                        print(f"✗ Empty response for requirement {idx}")
                        
                except Exception as llm_error:
                    print(f"✗ LLM error for requirement {idx}: {llm_error}")
                    # Add a basic test case as fallback
                    fallback_tc = f"""TEST CASE ID: TC-{idx}
TITLE: Test {req.get('sheet', 'Requirement')} 
DESCRIPTION: Verify the requirement functionality
STEPS:
1. Review requirement details
2. Execute test scenario
3. Verify results
EXPECTED RESULT: Requirement should be satisfied
TYPE: {test_types[0] if test_types else 'Functional'}
PRIORITY: Medium
NOTE: Auto-generated fallback (LLM timeout)"""
                    test_cases.append(fallback_tc)
                
            except Exception as e:
                print(f"Error generating test case for requirement {idx}: {e}")
                continue
        
        print(f"Completed! Generated {len(test_cases)} test cases.")
        return test_cases
    
    def generate_test_cases_with_rag(self, doc_processor, requirements, test_types, 
                                    detail_level, include_test_data=True, 
                                    include_preconditions=True, max_requirements=3):
        """
        Generate test cases using RAG (Retrieval-Augmented Generation)
        
        Args:
            doc_processor: DocumentProcessor instance with vector store
            requirements: List of requirement dictionaries
            test_types: List of test case types to generate
            detail_level: Level of detail
            include_test_data: Whether to include test data
            include_preconditions: Whether to include preconditions
            max_requirements: Maximum number of requirements to process
        
        Returns:
            List of generated test cases
        """
        vector_store = doc_processor.get_vector_store()
        
        if vector_store is None:
            print("⚠️ Vector store not available, falling back to standard generation")
            return self.generate_test_cases(
                requirements, test_types, detail_level, 
                include_test_data, include_preconditions, max_requirements
            )
        
        print(f"✅ Using RAG-powered generation with vector store")
        
        test_cases = []
        
        # Determine number of test cases based on detail level
        num_test_cases_map = {
            'Brief': 1,
            'Standard': 1,
            'Detailed': 2
        }
        num_test_cases = num_test_cases_map.get(detail_level, 1)
        
        # Limit requirements to process
        requirements_to_process = requirements[:max_requirements]
        print(f"Processing {len(requirements_to_process)} requirements with RAG...")
        
        # Generate test cases with RAG
        for idx, req in enumerate(requirements_to_process, 1):
            try:
                print(f"Generating test case {idx}/{len(requirements_to_process)} using RAG...")
                
                # Get requirement content
                requirement_text = req['content'][:500]
                
                # Prepare prompt variables
                preconditions_text = "Preconditions/Setup" if include_preconditions else ""
                test_data_text = "Test Data/Input Values" if include_test_data else ""
                
                # Create query for RAG
                query = f"""You are an expert SDET engineer. Generate {num_test_cases} comprehensive test case(s) for this requirement:

REQUIREMENT:
{requirement_text}

Test Types to Cover: {', '.join(test_types)}
Detail Level: {detail_level}

Format each test case as:
TEST CASE ID: TC-{idx}
TITLE: [Brief descriptive title]
DESCRIPTION: [What functionality to test]
{preconditions_text}
STEPS:
1. [Clear actionable step]
2. [Another specific step]
3. [Final step with verification]
EXPECTED RESULT: [What should happen when test passes]
{test_data_text}
TEST TYPE: [Select from: {", ".join(test_types)}]
PRIORITY: [High/Medium/Low]
"""
                
                # Use RAG chain to generate with context
                retriever = vector_store.as_retriever(search_kwargs={"k": 3})
                qa_chain = RetrievalQA.from_chain_type(
                    llm=self.llm,
                    chain_type="stuff",
                    retriever=retriever
                )
                
                response = qa_chain.invoke({"query": query})
                
                if response and 'result' in response and len(response['result'].strip()) > 0:
                    test_cases.append(response['result'])
                    print(f"✓ Generated test case {idx} with RAG context")
                else:
                    print(f"✗ Empty RAG response for requirement {idx}")
                    
            except Exception as e:
                print(f"✗ RAG generation error for requirement {idx}: {e}")
                # Fallback to non-RAG generation for this requirement
                try:
                    fallback_tc = self.generate_test_cases(
                        [req], test_types, detail_level,
                        include_test_data, include_preconditions, 1
                    )
                    if fallback_tc:
                        test_cases.extend(fallback_tc)
                        print(f"✓ Used fallback generation for requirement {idx}")
                except:
                    continue
        
        print(f"Completed RAG generation! Generated {len(test_cases)} test cases.")
        return test_cases
