"""
Excel Exporter for Test Cases
Converts text-based test cases to beautifully formatted Excel files
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import re
from io import BytesIO


class TestCaseExcelExporter:
    """Export test cases to formatted Excel with colors"""
    
    def __init__(self):
        # Define color scheme
        self.colors = {
            'header': 'FFD700',  # Gold
            'high': 'FF6B6B',    # Red
            'medium': 'FFE66D',  # Yellow
            'low': '95E1D3',     # Green
            'default': 'F5F5F5'  # Light gray
        }
    
    def parse_test_case(self, test_case_text):
        """
        Parse text-based test case into structured dictionary
        
        Args:
            test_case_text: String containing test case details
            
        Returns:
            Dictionary with parsed test case fields
        """
        test_case = {
            'Test Case ID': '',
            'Title': '',
            'Description': '',
            'Preconditions': '',
            'Test Steps': '',
            'Expected Result': '',
            'Test Data': '',
            'Test Type': '',
            'Priority': 'Medium',
            'Notes': ''
        }
        
        # Parse using regex patterns
        patterns = {
            'Test Case ID': r'TEST CASE ID:\s*(.+?)(?:\n|$)',
            'Title': r'TITLE:\s*(.+?)(?:\n|$)',
            'Description': r'DESCRIPTION:\s*(.+?)(?=\n[A-Z]+:|$)',
            'Preconditions': r'PRECONDITIONS?:\s*(.+?)(?=\n[A-Z]+:|$)',
            'Test Steps': r'STEPS?:\s*(.+?)(?=\n(?:EXPECTED|TEST TYPE|PRIORITY|NOTES):|$)',
            'Expected Result': r'EXPECTED\s+RESULTS?:\s*(.+?)(?=\n[A-Z]+:|$)',
            'Test Data': r'TEST DATA:\s*(.+?)(?=\n[A-Z]+:|$)',
            'Test Type': r'TEST TYPE:\s*(.+?)(?:\n|$)',
            'Priority': r'PRIORITY:\s*(.+?)(?:\n|$)',
            'Notes': r'NOTES?:\s*(.+?)(?:\n|$)'
        }
        
        for field, pattern in patterns.items():
            match = re.search(pattern, test_case_text, re.IGNORECASE | re.DOTALL)
            if match:
                value = match.group(1).strip()
                # Clean up multi-line content
                value = re.sub(r'\n+', ' | ', value)
                test_case[field] = value
        
        return test_case
    
    def create_formatted_excel(self, test_cases_list, selected_test_types=None):
        """
        Create beautifully formatted Excel file from test cases
        Organized by test type with separate sheets and a summary
        Only creates sheets for selected test types
        
        Args:
            test_cases_list: List of test case text strings
            selected_test_types: List of test types selected by user (optional, filters sheets)
            
        Returns:
            BytesIO object containing Excel file
        """
        # Parse all test cases
        parsed_cases = []
        for idx, tc_text in enumerate(test_cases_list, 1):
            parsed = self.parse_test_case(tc_text)
            # Ensure Test Case ID exists
            if not parsed['Test Case ID']:
                parsed['Test Case ID'] = f'TC-{idx:03d}'
            parsed_cases.append(parsed)
        
        # Create DataFrame
        df = pd.DataFrame(parsed_cases)
        
        # Get unique test types from generated test cases
        all_test_types = df['Test Type'].unique()
        
        # Filter to only selected test types if provided
        if selected_test_types:
            # Only create sheets for test types that were selected by user
            test_types_to_include = [
                tt for tt in all_test_types 
                if tt and any(selected.lower() in tt.lower() for selected in selected_test_types)
            ]
        else:
            test_types_to_include = all_test_types
        
        # Create Excel file in memory
        output = BytesIO()
        
        # Write to Excel with openpyxl for formatting
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # Create separate sheet for each SELECTED test type only
            for test_type in test_types_to_include:
                if test_type and test_type.strip():
                    # Filter test cases by type
                    type_df = df[df['Test Type'] == test_type].copy()
                    
                    # Clean sheet name (Excel has 31 char limit)
                    sheet_name = str(test_type).strip()[:31]
                    
                    # Write to sheet
                    type_df.to_excel(writer, sheet_name=sheet_name, index=False)
                    
                    # Get worksheet and apply formatting
                    worksheet = writer.sheets[sheet_name]
                    self._format_worksheet(worksheet, type_df)
            
            # Create Summary sheet (last sheet) - only for selected types
            self._create_summary_sheet(writer, df, test_types_to_include)
        
        output.seek(0)
        return output
    
    def _create_summary_sheet(self, writer, df, test_types):
        """
        Create a summary sheet with statistics
        
        Args:
            writer: ExcelWriter object
            df: DataFrame with all test cases
            test_types: List of test types
        """
        # Calculate summary statistics
        summary_data = {
            'Metric': [
                'Total Test Cases',
                'Test Types',
                '',
                'Priority Breakdown:',
                '  High Priority',
                '  Medium Priority',
                '  Low Priority',
                '',
                'Test Type Breakdown:'
            ],
            'Value': [
                len(df),
                len(test_types),
                '',
                '',
                len(df[df['Priority'].str.contains('High', case=False, na=False)]),
                len(df[df['Priority'].str.contains('Medium', case=False, na=False)]),
                len(df[df['Priority'].str.contains('Low', case=False, na=False)]),
                '',
                ''
            ]
        }
        
        # Add test type counts
        for test_type in test_types:
            if test_type and test_type.strip():
                count = len(df[df['Test Type'] == test_type])
                summary_data['Metric'].append(f'  {test_type}')
                summary_data['Value'].append(count)
        
        # Create summary DataFrame
        summary_df = pd.DataFrame(summary_data)
        
        # Write to Summary sheet
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        # Format summary sheet
        worksheet = writer.sheets['Summary']
        self._format_summary_sheet(worksheet, summary_df)
    
    def _format_summary_sheet(self, worksheet, df):
        """Apply formatting to summary sheet"""
        
        # Define border style
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Format header row
        header_fill = PatternFill(start_color=self.colors['header'], 
                                  end_color=self.colors['header'], 
                                  fill_type='solid')
        header_font = Font(bold=True, size=12, color='000000')
        
        for col_num in range(1, 3):
            cell = worksheet.cell(row=1, column=col_num)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = thin_border
        
        # Format data rows (no color, just borders)
        for row_num in range(2, len(df) + 2):
            for col_num in range(1, 3):
                cell = worksheet.cell(row=row_num, column=col_num)
                cell.alignment = Alignment(horizontal='left', vertical='center')
                cell.border = thin_border
                
                # Bold for section headers
                cell_value = str(cell.value) if cell.value else ''
                if 'Breakdown' in cell_value or cell_value.startswith('Total'):
                    cell.font = Font(bold=True)
        
        # Adjust column widths
        worksheet.column_dimensions['A'].width = 30
        worksheet.column_dimensions['B'].width = 20
    
    def _format_worksheet(self, worksheet, df):
        """Apply formatting to worksheet - header only, no row colors"""
        
        # Define border style
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Format header row (gold color)
        header_fill = PatternFill(start_color=self.colors['header'], 
                                  end_color=self.colors['header'], 
                                  fill_type='solid')
        header_font = Font(bold=True, size=12, color='000000')
        
        for col_num, column in enumerate(df.columns, 1):
            cell = worksheet.cell(row=1, column=col_num)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = thin_border
        
        # Format data rows (no color, just borders and alignment)
        for row_num in range(2, len(df) + 2):
            for col_num in range(1, len(df.columns) + 1):
                cell = worksheet.cell(row=row_num, column=col_num)
                cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
                cell.border = thin_border
                
                # Special formatting for specific columns
                if col_num == 1:  # Test Case ID
                    cell.font = Font(bold=True)
                    cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Adjust column widths
        column_widths = {
            'Test Case ID': 15,
            'Title': 30,
            'Description': 40,
            'Preconditions': 30,
            'Test Steps': 50,
            'Expected Result': 40,
            'Test Data': 25,
            'Test Type': 15,
            'Priority': 12,
            'Notes': 30
        }
        
        for col_num, column in enumerate(df.columns, 1):
            column_letter = get_column_letter(col_num)
            width = column_widths.get(column, 20)
            worksheet.column_dimensions[column_letter].width = width
        
        # Set row heights
        worksheet.row_dimensions[1].height = 30  # Header row
        for row_num in range(2, len(df) + 2):
            worksheet.row_dimensions[row_num].height = 60  # Data rows
        
        # Freeze header row
        worksheet.freeze_panes = 'A2'
    
    def export_to_excel(self, test_cases_list, selected_test_types=None):
        """
        Main method to export test cases to Excel
        
        Args:
            test_cases_list: List of test case text strings
            selected_test_types: List of test types selected by user (optional)
            
        Returns:
            BytesIO object containing Excel file
        """
        return self.create_formatted_excel(test_cases_list, selected_test_types)

