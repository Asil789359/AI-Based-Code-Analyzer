"""
Main analyzer module that coordinates all analysis tasks.
"""

import ast
from typing import Dict, List, Any
from pathlib import Path

from code_analyzer.ast_parser import ASTParser
from code_analyzer.linter import Linter
from code_analyzer.refactorer import Refactorer
from code_analyzer.doc_generator import DocGenerator
from code_analyzer.utils import FileReader, format_analysis_result


class CodeAnalyzer:
    """Main code analyzer class that coordinates all analysis tasks."""
    
    def __init__(self):
        self.ast_parser = ASTParser()
        self.linter = Linter()
        self.refactorer = Refactorer()
        self.doc_generator = DocGenerator()
        self.file_reader = FileReader()
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        Perform full analysis of a Python file.
        
        Args:
            file_path: Path to the Python file to analyze
            
        Returns:
            Dictionary containing all analysis results
        """
        source_code = self.file_reader.read_file(file_path)
        
        if not source_code:
            return {"error": "Could not read file", "file_path": file_path}
        
        try:
            tree = ast.parse(source_code)
        except SyntaxError as e:
            return {
                "error": f"Syntax error in file: {str(e)}",
                "file_path": file_path,
                "line": e.lineno
            }
        
        # Perform all analyses
        ast_analysis = self.ast_parser.analyze(tree, source_code)
        lint_results = self.linter.lint(tree, source_code)
        refactor_suggestions = self.refactorer.suggest(tree, source_code)
        doc_suggestions = self.doc_generator.generate(tree, source_code)
        
        return {
            "file_path": file_path,
            "ast_analysis": ast_analysis,
            "lint_results": lint_results,
            "refactor_suggestions": refactor_suggestions,
            "doc_suggestions": doc_suggestions,
            "summary": {
                "total_issues": len(lint_results),
                "total_refactorings": len(refactor_suggestions),
                "total_doc_suggestions": len(doc_suggestions)
            }
        }
    
    def lint_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Lint a Python file and return issues."""
        source_code = self.file_reader.read_file(file_path)
        
        if not source_code:
            return [{"error": "Could not read file"}]
        
        try:
            tree = ast.parse(source_code)
        except SyntaxError as e:
            return [{"error": f"Syntax error: {str(e)}"}]
        
        return self.linter.lint(tree, source_code)
    
    def get_refactor_suggestions(self, file_path: str) -> List[Dict[str, Any]]:
        """Get refactoring suggestions for a Python file."""
        source_code = self.file_reader.read_file(file_path)
        
        if not source_code:
            return [{"error": "Could not read file"}]
        
        try:
            tree = ast.parse(source_code)
        except SyntaxError as e:
            return [{"error": f"Syntax error: {str(e)}"}]
        
        return self.refactorer.suggest(tree, source_code)
    
    def generate_documentation(self, file_path: str) -> Dict[str, Any]:
        """Generate documentation for a Python file."""
        source_code = self.file_reader.read_file(file_path)
        
        if not source_code:
            return {"error": "Could not read file"}
        
        try:
            tree = ast.parse(source_code)
        except SyntaxError as e:
            return {"error": f"Syntax error: {str(e)}"}
        
        return self.doc_generator.generate(tree, source_code)
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        """
        Analyze Python code directly from a string.
        
        Args:
            code: Python source code as string
            
        Returns:
            Dictionary containing all analysis results
        """
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return {"error": f"Syntax error: {str(e)}"}
        
        ast_analysis = self.ast_parser.analyze(tree, code)
        lint_results = self.linter.lint(tree, code)
        refactor_suggestions = self.refactorer.suggest(tree, code)
        doc_suggestions = self.doc_generator.generate(tree, code)
        
        return {
            "ast_analysis": ast_analysis,
            "lint_results": lint_results,
            "refactor_suggestions": refactor_suggestions,
            "doc_suggestions": doc_suggestions
        }
