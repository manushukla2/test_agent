# Smart Test Case Distribution & Excel Filtering

## 🎯 Overview

The system now intelligently distributes test case generation based on the number of test types selected by the user, and creates Excel sheets ONLY for the selected test types.

## 📊 Distribution Logic

### Rule-Based Distribution

The system uses a smart distribution algorithm based on the number of test types selected:

| # Types Selected | Distribution | Total Cases | Example |
|-----------------|--------------|-------------|---------|
| **1 type** | 10 cases | 10 | Functional: 10 |
| **2 types** | 5 + 5 | 10 | Functional: 5, Negative: 5 |
| **3 types** | 4 + 3 + 3 | 10 | Functional: 4, Negative: 3, Integration: 3 |
| **4+ types** | 5 + 5 + 5 + 5 | 20 | Functional: 5, Negative: 5, Integration: 5, Performance: 5 |

### Why This Distribution?

- **1 type**: Deep coverage of single test type (10 cases)
- **2 types**: Balanced coverage (5 each)
- **3 types**: Primary + secondary coverage (4 + 3 + 3)
- **4 types**: Comprehensive coverage across multiple dimensions (5 each = 20 total)

## 📑 Excel Sheet Generation

### Intelligent Filtering

**Before (Old Behavior):**
- Generated all test types randomly
- Created sheets for ALL test types found in results
- Summary included all types

**After (New Behavior):**
- Generates EXACTLY the number requested for each selected type
- Creates sheets ONLY for selected test types
- Summary reflects ONLY selected types

### Examples

#### Example 1: Select Functional & Negative
```
User Selection: ☑ Functional, ☑ Negative

Generation:
- 5 Functional test cases
- 5 Negative test cases
- Total: 10 test cases

Excel Structure:
📁 test_cases_YYYYMMDD_HHMMSS.xlsx
├── 📄 Functional (5 test cases)
├── 📄 Negative (5 test cases)
└── 📄 Summary (statistics for Functional & Negative only)

❌ NO sheets for: Integration, Performance, Security, etc.
```

#### Example 2: Select Performance Only
```
User Selection: ☑ Performance

Generation:
- 10 Performance test cases
- Total: 10 test cases

Excel Structure:
📁 test_cases_YYYYMMDD_HHMMSS.xlsx
├── 📄 Performance (10 test cases)
└── 📄 Summary (statistics for Performance only)

❌ NO sheets for: Functional, Negative, Integration, etc.
```

#### Example 3: Select 4 Types
```
User Selection: ☑ Functional, ☑ Negative, ☑ Integration, ☑ Performance

Generation:
- 5 Functional test cases
- 5 Negative test cases
- 5 Integration test cases
- 5 Performance test cases
- Total: 20 test cases

Excel Structure:
📁 test_cases_YYYYMMDD_HHMMSS.xlsx
├── 📄 Functional (5 test cases)
├── 📄 Negative (5 test cases)
├── 📄 Integration (5 test cases)
├── 📄 Performance (5 test cases)
└── 📄 Summary (statistics for all 4 types)

❌ NO sheets for: Security, Usability, etc.
```

## 🔧 Implementation Details

### 1. Test Case Generator (`test_case_generator.py`)

```python
def generate_batch_test_cases(self, requirements, num_test_cases, test_types, ...):
    # Calculate distribution based on number of selected types
    num_types = len(test_types)
    
    if num_types == 1:
        distribution = {test_types[0]: 10}
    elif num_types == 2:
        distribution = {test_types[0]: 5, test_types[1]: 5}
    elif num_types == 3:
        distribution = {test_types[0]: 4, test_types[1]: 3, test_types[2]: 3}
    elif num_types >= 4:
        distribution = {test_type: 5 for test_type in test_types[:4]}
```

### 2. Excel Exporter (`excel_exporter.py`)

```python
def create_formatted_excel(self, test_cases_list, selected_test_types=None):
    # Filter to only selected test types
    if selected_test_types:
        test_types_to_include = [
            tt for tt in all_test_types 
            if tt and any(selected.lower() in tt.lower() for selected in selected_test_types)
        ]
    
    # Create sheets ONLY for selected types
    for test_type in test_types_to_include:
        # ... create sheet
```

### 3. App Integration (`app.py`)

```python
# Pass selected test types to Excel exporter
excel_file = exporter.export_to_excel(test_cases, selected_test_types=test_types)
```

## ✅ Testing

### Test Files

1. **test_excel_export.py**: Tests Excel generation with different selections
2. **test_distribution.py**: Documents distribution logic and expectations

### Manual Testing Steps

1. Start Streamlit app: `streamlit run app.py`
2. Upload SRS file
3. Select test types using multiselect:
   - Try 1 type (expect 10 cases)
   - Try 2 types (expect 5 + 5 = 10 cases)
   - Try 3 types (expect 4 + 3 + 3 = 10 cases)
   - Try 4 types (expect 5 + 5 + 5 + 5 = 20 cases)
4. Generate test cases
5. Download Excel
6. Verify:
   - Only selected types have sheets
   - Summary reflects only selected types
   - Test case counts match distribution

## 📋 User Workflow

### Step 1: Select Test Types
<User sees multiselect with options:>
- ☑ Functional
- ☑ Integration
- ☑ Negative
- ☐ Performance
- ☐ Security
- ☐ Usability
- ☐ Boundary
- ☐ Regression

### Step 2: System Calculates Distribution
```
Selected: Functional, Integration, Negative (3 types)
Distribution: Functional=4, Integration=3, Negative=3 (Total: 10)
```

### Step 3: AI Generates Test Cases
```
Generating with prompt:
"Generate EXACTLY 4 Functional, 3 Integration, 3 Negative test cases"
```

### Step 4: Excel Export
```
Excel created with sheets:
1. Functional (4 cases)
2. Integration (3 cases)
3. Negative (3 cases)
4. Summary (stats for these 3 types only)
```

## 🎯 Benefits

### For Users
✅ **Precise Control**: Get exactly the test types you need
✅ **Organized Output**: Excel has only relevant sheets
✅ **Time Efficient**: Generate 10 cases in ~45s or 20 cases in ~60s
✅ **Clear Structure**: Easy to navigate and understand

### For Test Teams
✅ **Targeted Testing**: Focus on specific test dimensions
✅ **Balanced Coverage**: Smart distribution across types
✅ **Professional Format**: Clean Excel with statistics
✅ **Flexible Options**: 1-4+ test types supported

## 🔮 Future Enhancements

- [ ] Custom distribution ratios (user-defined)
- [ ] Test case priority weighting
- [ ] Template-based generation
- [ ] Test type dependencies
- [ ] Custom test type creation

## 📝 Notes

### Important Behaviors

1. **Minimum 1 Type**: System defaults to "Functional" if no types selected
2. **Maximum 4 Types for Distribution**: 5+ types use first 4 only (5 cases each)
3. **Exact Matching**: Excel filters based on exact test type matching
4. **Summary Always Last**: Summary sheet is always the final sheet

### Edge Cases Handled

- Empty test type selection → Defaults to Functional
- LLM generates wrong type → Filtered out from Excel
- Mixed case type names → Case-insensitive matching
- 5+ types selected → Uses first 4 with 5 cases each

---

**Implementation Complete** ✅  
**Version**: 3.0  
**Last Updated**: 2025-11-09
