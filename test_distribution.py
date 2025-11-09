"""
Test the test case distribution logic
"""

from test_case_generator import TestCaseGenerator

print("="*70)
print("Testing Test Case Distribution Logic")
print("="*70)

# Create generator
generator = TestCaseGenerator()

# Mock requirements for testing
mock_requirements = [
    {'content': 'Requirement 1: User authentication'},
    {'content': 'Requirement 2: Data validation'},
    {'content': 'Requirement 3: Error handling'},
]

# Test Case 1: 1 test type selected (should get 10 cases)
print("\n📊 Test 1: 1 Test Type Selected")
print("-" * 70)
test_types_1 = ["Functional"]
print(f"Selected types: {test_types_1}")
print("Expected distribution: Functional = 10 (Total: 10)")
print("Expected sheets: [Functional], [Summary]")

# Test Case 2: 2 test types selected (should get 5 + 5 = 10 cases)
print("\n📊 Test 2: 2 Test Types Selected")
print("-" * 70)
test_types_2 = ["Functional", "Negative"]
print(f"Selected types: {test_types_2}")
print("Expected distribution: Functional = 5, Negative = 5 (Total: 10)")
print("Expected sheets: [Functional], [Negative], [Summary]")

# Test Case 3: 3 test types selected (should get 4 + 3 + 3 = 10 cases)
print("\n📊 Test 3: 3 Test Types Selected")
print("-" * 70)
test_types_3 = ["Functional", "Negative", "Integration"]
print(f"Selected types: {test_types_3}")
print("Expected distribution: Functional = 4, Negative = 3, Integration = 3 (Total: 10)")
print("Expected sheets: [Functional], [Negative], [Integration], [Summary]")

# Test Case 4: 4 test types selected (should get 5 + 5 + 5 + 5 = 20 cases)
print("\n📊 Test 4: 4 Test Types Selected")
print("-" * 70)
test_types_4 = ["Functional", "Negative", "Integration", "Performance"]
print(f"Selected types: {test_types_4}")
print("Expected distribution: Functional = 5, Negative = 5, Integration = 5, Performance = 5 (Total: 20)")
print("Expected sheets: [Functional], [Negative], [Integration], [Performance], [Summary]")

# Test Case 5: 5+ test types selected (should still use first 4 types with 5 each = 20)
print("\n📊 Test 5: 5+ Test Types Selected (uses first 4)")
print("-" * 70)
test_types_5 = ["Functional", "Negative", "Integration", "Performance", "Security"]
print(f"Selected types: {test_types_5}")
print("Expected distribution: First 4 types with 5 each (Total: 20)")
print("Expected sheets: [Functional], [Negative], [Integration], [Performance], [Summary]")
print("Note: Security would be ignored in distribution (only first 4 types used)")

print("\n" + "="*70)
print("Distribution Logic Summary")
print("="*70)
print("""
Distribution Rules:
├── 1 type  → 10 test cases (10 of selected type)
├── 2 types → 10 test cases (5 + 5)
├── 3 types → 10 test cases (4 + 3 + 3)
└── 4+ types → 20 test cases (5 + 5 + 5 + 5 for first 4 types)

Excel Sheets:
├── Only selected test types get their own sheets
├── Summary sheet is always last
└── No sheets for unselected or accidentally generated types
""")

print("\n✅ To test live generation, run the Streamlit app and:")
print("   1. Upload an SRS file")
print("   2. Select different combinations of test types")
print("   3. Generate test cases")
print("   4. Download Excel and verify sheet structure")
print("   5. Verify test case distribution matches expectations")
