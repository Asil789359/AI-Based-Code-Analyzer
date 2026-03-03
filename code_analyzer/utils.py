"""
Utility functions for the code analyzer.
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
import json


class FileReader:
    """Utility class for reading files."""
    
    def __init__(self):
        self.encoding = 'utf-8'
    
    def read_file(self, file_path: str) -> Optional[str]:
        """
        Read the contents of a file.
        
        Args:
            file_path: Path to the file to read
            
        Returns:
            File contents as string, or None if file cannot be read
        """
        try:
            with open(file_path, 'r', encoding=self.encoding) as f:
                return f.read()
        except FileNotFoundError:
            print(f"Error: File not found: {file_path}")
            return None
        except PermissionError:
            print(f"Error: Permission denied: {file_path}")
            return None
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except:
                print(f"Error: Could not decode file: {file_path}")
                return None
        except Exception as e:
            print(f"Error reading file {file_path}: {str(e)}")
            return None
    
    def read_file_lines(self, file_path: str) -> Optional[list]:
        """
        Read file as list of lines.
        
        Args:
            file_path: Path to the file
            
        Returns:
            List of lines, or None if file cannot be read
        """
        content = self.read_file(file_path)
        if content is not None:
            return content.split('\n')
        return None


def format_analysis_result(result: Dict[str, Any], format: str = 'text') -> str:
    """
    Format analysis result for display.
    
    Args:
        result: Analysis result dictionary
        format: Output format ('text', 'json', 'summary')
        
    Returns:
        Formatted string
    """
    if format == 'json':
        return json.dumps(result, indent=2)
    
    elif format == 'summary':
        summary = result.get('summary', {})
        output = []
        output.append("=" * 50)
        output.append("CODE ANALYSIS SUMMARY")
        output.append("=" * 50)
        output.append(f"File: {result.get('file_path', 'Unknown')}")
        output.append("")
        output.append(f"Total Issues Found: {summary.get('total_issues', 0)}")
        output.append(f"Total Refactoring Suggestions: {summary.get('total_refactorings', 0)}")
        output.append(f"Documentation Suggestions: {summary.get('total_doc_suggestions', 0)}")
        output.append("=" * 50)
        return "\n".join(output)
    
    else:  # text format
        output = []
        output.append("=" * 60)
        output.append("DETAILED CODE ANALYSIS")
        output.append("=" * 60)
        
        # File info
        output.append(f"\nFile: {result.get('file_path', 'Unknown')}")
        
        # AST Analysis
        if 'ast_analysis' in result:
            ast_analysis = result['ast_analysis']
            output.append("\n--- AST Analysis ---")
            if 'file_info' in ast_analysis:
                info = ast_analysis['file_info']
                output.append(f"Total Lines: {info.get('total_lines', 0)}")
                output.append(f"Code Lines: {info.get('code_lines', 0)}")
                output.append(f"Comment Lines: {info.get('comment_lines', 0)}")
            
            if 'complexity' in ast_analysis:
                comp = ast_analysis['complexity']
                output.append(f"\nComplexity Metrics:")
                output.append(f"  Functions: {comp.get('function_count', 0)}")
                output.append(f"  Classes: {comp.get('class_count', 0)}")
                output.append(f"  Loops: {comp.get('loop_count', 0)}")
                output.append(f"  Conditionals: {comp.get('conditional_count', 0)}")
        
        # Lint Results
        if 'lint_results' in result and result['lint_results']:
            output.append("\n--- Linting Issues ---")
            for issue in result['lint_results'][:10]:  # Limit to first 10
                line = issue.get('line', '?')
                msg = issue.get('message', '')
                severity = issue.get('severity', 'info')
                output.append(f"  [{severity.upper()}] Line {line}: {msg}")
        
        # Refactoring Suggestions
        if 'refactor_suggestions' in result and result['refactor_suggestions']:
            output.append("\n--- Refactoring Suggestions ---")
            for suggestion in result['refactor_suggestions'][:10]:
                line = suggestion.get('line', '?')
                msg = suggestion.get('message', '')
                output.append(f"  Line {line}: {msg}")
        
        # Documentation Suggestions
        if 'doc_suggestions' in result:
            doc = result['doc_suggestions']
            output.append("\n--- Documentation ---")
            if 'overall_coverage' in doc:
                coverage = doc['overall_coverage']
                output.append(f"  Documentation Coverage: {coverage.get('coverage_percentage', 0)}%")
                output.append(f"  Documented: {coverage.get('documented_items', 0)}/{coverage.get('total_items', 0)}")
        
        output.append("\n" + "=" * 60)
        return "\n".join(output)


def get_file_extension(file_path: str) -> str:
    """
    Get the file extension from a file path.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File extension (without dot)
    """
    return Path(file_path).suffix.lstrip('.')


def is_python_file(file_path: str) -> bool:
    """
    Check if a file is a Python file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        True if file is a Python file
    """
    return get_file_extension(file_path) in ('py', 'pyw', 'pyi')


def ensure_directory(directory: str) -> bool:
    """
    Ensure a directory exists, create if it doesn't.
    
    Args:
        directory: Path to directory
        
    Returns:
        True if directory exists or was created
    """
    try:
        Path(directory).mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        print(f"Error creating directory {directory}: {str(e)}")
        return False


def get_analysis_output_path(file_path: str, output_dir: str, format: str = 'json') -> str:
    """
    Get the output path for analysis results.
    
    Args:
        file_path: Original file path
        output_dir: Output directory
        format: Output format
        
    Returns:
        Output file path
    """
    base_name = Path(file_path).stem
    return os.path.join(output_dir, f"{base_name}_analysis.{format}")
