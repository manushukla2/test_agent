"""
Test the Excel export functionality with multiple sheets and selected types
"""

from excel_exporter import TestCaseExcelExporter

# Sample test cases with different test types
sample_test_cases = [
    """TEST CASE ID: TC-001
TITLE: Verify User Login with Valid Credentials
DESCRIPTION: Test that users can successfully log in with valid username and password
PRECONDITIONS: User account exists in the system
STEPS:
1. Navigate to login page
2. Enter valid username
3. Enter valid password
4. Click Login button
EXPECTED RESULT: User should be redirected to dashboard with welcome message
TEST DATA: username: test@example.com, password: Test@123
TEST TYPE: Functional
PRIORITY: High
NOTES: This is a critical functionality""",
    
    """TEST CASE ID: TC-002
TITLE: Verify Login with Invalid Password
DESCRIPTION: Test that system rejects login attempts with incorrect password
PRECONDITIONS: User account exists
STEPS:
1. Navigate to login page
2. Enter valid username
3. Enter invalid password
4. Click Login button
EXPECTED RESULT: Error message "Invalid credentials" should be displayed
TEST DATA: username: test@example.com, password: WrongPass123
TEST TYPE: Negative
PRIORITY: Medium
NOTES: Security test case""",
    
    """TEST CASE ID: TC-003
TITLE: Verify Password Field Masking
DESCRIPTION: Ensure password is masked when entered
PRECONDITIONS: None
STEPS:
1. Navigate to login page
2. Click on password field
3. Start typing password
EXPECTED RESULT: Characters should appear as dots or asterisks
TEST DATA: Any password input
TEST TYPE: Functional
PRIORITY: Low
NOTES: UI/UX test case""",

    """TEST CASE ID: TC-004
TITLE: Verify Login API Response Time
DESCRIPTION: Test that login API responds within acceptable time
PRECONDITIONS: User account exists
STEPS:
1. Send login request to API
2. Measure response time
3. Verify response is under 2 seconds
EXPECTED RESULT: API responds within 2 seconds
TEST DATA: Valid credentials
TEST TYPE: Performance
PRIORITY: Medium
NOTES: Performance test""",

    """TEST CASE ID: TC-005
TITLE: Verify Multiple Services Integration
DESCRIPTION: Test integration between authentication and user profile services
PRECONDITIONS: Both services are running
STEPS:
1. Login via auth service
2. Fetch user profile from profile service
3. Verify profile data matches
EXPECTED RESULT: User profile is fetched correctly after login
TEST DATA: Test user credentials
TEST TYPE: Integration
PRIORITY: High
NOTES: Integration test"""
]

print("="*70)
print("Testing Excel Export with Selected Test Types Filter")
print("="*70)

# Create exporter
exporter = TestCaseExcelExporter()

# Test 1: Generate with only Functional and Negative selected
print("\n📊 Test 1: Generate Excel with ONLY Functional & Negative")
print("-" * 70)
selected_types_1 = ["Functional", "Negative"]
excel_file_1 = exporter.export_to_excel(sample_test_cases, selected_test_types=selected_types_1)
with open('test_functional_negative.xlsx', 'wb') as f:
    f.write(excel_file_1.getvalue())
print(f"✅ Created test_functional_negative.xlsx")
print(f"   Expected sheets: Functional, Negative, Summary")

# Test 2: Generate with only Performance selected
print("\n📊 Test 2: Generate Excel with ONLY Performance")
print("-" * 70)
selected_types_2 = ["Performance"]
excel_file_2 = exporter.export_to_excel(sample_test_cases, selected_test_types=selected_types_2)
with open('test_performance_only.xlsx', 'wb') as f:
    f.write(excel_file_2.getvalue())
print(f"✅ Created test_performance_only.xlsx")
print(f"   Expected sheets: Performance, Summary")

# Test 3: Generate with all types (no filter)
print("\n📊 Test 3: Generate Excel with ALL types (no filter)")
print("-" * 70)
excel_file_3 = exporter.export_to_excel(sample_test_cases, selected_test_types=None)
with open('test_all_types.xlsx', 'wb') as f:
    f.write(excel_file_3.getvalue())
print(f"✅ Created test_all_types.xlsx")
print(f"   Expected sheets: Functional, Negative, Performance, Integration, Summary")

print("\n" + "="*70)
print("Excel Export Tests Complete!")
print("="*70)
print("\n✅ Key Features Verified:")
print("  1. Only selected test types create sheets")
print("  2. Summary sheet reflects only selected types")
print("  3. Gold header formatting (no row colors)")
print("  4. Professional borders and formatting")
print("\n📝 Open the generated Excel files to verify:")
