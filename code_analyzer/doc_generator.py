"""
Auto-documentation generator for creating docstrings and documentation.
"""

import ast
import astor
from typing import Dict, List, Any


class DocGenerator:
    """AI-powered documentation generator for Python code."""
    
    def __init__(self):
        self.documentation = []
    
    def generate(self, tree: ast.AST, source_code: str) -> Dict[str, Any]:
        """
        Generate documentation suggestions for the code.
        
        Args:
            tree: Parsed AST tree
            source_code: Original source code
            
        Returns:
            Dictionary containing documentation suggestions
        """
        self.documentation = []
        
        # Generate module documentation
        module_doc = self._generate_module_doc(tree)
        
        # Generate class documentation
        class_docs = self._generate_class_docs(tree)
        
        # Generate function documentation
        function_docs = self._generate_function_docs(tree)
        
        return {
            "module_doc": module_doc,
            "class_docs": class_docs,
            "function_docs": function_docs,
            "overall_coverage": self._calculate_coverage(tree)
        }
    
    def _generate_module_doc(self, tree: ast.AST) -> Dict[str, Any]:
        """Generate module-level documentation."""
        module_doc = ast.get_docstring(tree)
        if module_doc:
            return {
                "has_docstring": True,
                "docstring": module_doc,
                "quality": self._assess_docstring_quality(module_doc, "module")
            }
        else:
            return {
                "has_docstring": False,
                "suggestion": self._generate_module_docstring_suggestion(tree),
                "template": self._get_module_docstring_template()
            }
    
    def _generate_class_docs(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Generate documentation for classes."""
        class_docs = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_doc = ast.get_docstring(node)
                
                doc_info = {
                    "name": node.name,
                    "line": node.lineno,
                    "has_docstring": class_doc is not None,
                    "bases": [self._get_base_name(base) for base in node.bases]
                }
                
                if class_doc:
                    doc_info["docstring"] = class_doc
                    doc_info["quality"] = self._assess_docstring_quality(class_doc, "class")
                else:
                    doc_info["suggestion"] = self._generate_class_docstring_suggestion(node)
                    doc_info["template"] = self._get_class_docstring_template(node)
                
                # Generate method documentation
                doc_info["method_docs"] = self._generate_method_docs(node)
                
                class_docs.append(doc_info)
        
        return class_docs
    
    def _generate_function_docs(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Generate documentation for functions."""
        function_docs = []
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                # Skip methods (they're handled in class docs)
                if self._is_method(node):
                    continue
                
                func_doc = ast.get_docstring(node)
                
                doc_info = {
                    "name": node.name,
                    "line": node.lineno,
                    "has_docstring": func_doc is not None,
                    "is_async": isinstance(node, ast.AsyncFunctionDef),
                    "args": self._document_arguments(node.args),
                    "returns": self._document_return(node.returns)
                }
                
                if func_doc:
                    doc_info["docstring"] = func_doc
                    doc_info["quality"] = self._assess_docstring_quality(func_doc, "function")
                else:
                    doc_info["suggestion"] = self._generate_function_docstring_suggestion(node)
                    doc_info["template"] = self._get_function_docstring_template(node)
                
                function_docs.append(doc_info)
        
        return function_docs
    
    def _generate_method_docs(self, class_node: ast.ClassDef) -> List[Dict[str, Any]]:
        """Generate documentation for class methods."""
        method_docs = []
        
        for node in class_node.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method_doc = ast.get_docstring(node)
                
                doc_info = {
                    "name": node.name,
                    "line": node.lineno,
                    "has_docstring": method_doc is not None,
                    "is_async": isinstance(node, ast.AsyncFunctionDef),
                    "is_special": node.name.startswith('__'),
                    "args": self._document_arguments(node.args),
                    "returns": self._document_return(node.returns)
                }
                
                if method_doc:
                    doc_info["docstring"] = method_doc
                    doc_info["quality"] = self._assess_docstring_quality(method_doc, "method")
                else:
                    doc_info["suggestion"] = self._generate_method_docstring_suggestion(node)
                    doc_info["template"] = self._get_method_docstring_template(node)
                
                method_docs.append(doc_info)
        
        return method_docs
    
    def _document_arguments(self, args: ast.arguments) -> List[Dict[str, Any]]:
        """Document function arguments."""
        arg_docs = []
        
        # Positional arguments
        for arg in args.args:
            arg_info = {
                "name": arg.arg,
                "type": self._get_type_hint(arg.annotation),
                "has_default": False
            }
            
            # Find default value
            arg_index = args.args.index(arg)
            defaults_start = len(args.args) - len(args.defaults)
            
            if arg_index >= defaults_start:
                default_index = arg_index - defaults_start
                arg_info["has_default"] = True
                arg_info["default"] = astor.to_source(args.defaults[default_index]).strip() if args.defaults else None
            
            arg_docs.append(arg_info)
        
        return arg_docs
    
    def _document_return(self, returns: ast.AST) -> Dict[str, Any]:
        """Document return type."""
        if returns:
            return {
                "type": self._get_type_hint(returns),
                "has_annotation": True
            }
        return {
            "type": None,
            "has_annotation": False
        }
    
    def _get_type_hint(self, annotation: ast.AST) -> str:
        """Get type hint as string."""
        if annotation:
            try:
                return astor.to_source(annotation).strip()
            except:
                return "Unknown"
        return None
    
    def _get_base_name(self, node: ast.AST) -> str:
        """Get base class name."""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return node.attr
        return "Unknown"
    
    def _is_method(self, node: ast.FunctionDef) -> bool:
        """Check if function is a method (inside a class)."""
        for parent in ast.walk(node):
            if isinstance(parent, ast.ClassDef):
                return True
        return False
    
    def _generate_module_docstring_suggestion(self, tree: ast.AST) -> str:
        """Generate a suggestion for module docstring."""
        return "Add a module-level docstring to describe this module's purpose"
    
    def _generate_class_docstring_suggestion(self, node: ast.ClassDef) -> str:
        """Generate a suggestion for class docstring."""
        return f"Add a docstring to class '{node.name}' describing its purpose and usage"
    
    def _generate_function_docstring_suggestion(self, node: ast.FunctionDef) -> str:
        """Generate a suggestion for function docstring."""
        return f"Add a docstring to function '{node.name}' describing its purpose, arguments, and return value"
    
    def _generate_method_docstring_suggestion(self, node: ast.FunctionDef) -> str:
        """Generate a suggestion for method docstring."""
        return f"Add a docstring to method '{node.name}' describing its purpose"
    
    def _get_module_docstring_template(self) -> str:
        """Get template for module docstring."""
        return '''"""Module description.

More detailed explanation of what this module does.

Functions:
    function_name: Description of function.
    
Classes:
    ClassName: Description of class.

Usage:
    >>> import module_name
    >>> module_name.function()
"""'''
    
    def _get_class_docstring_template(self, node: ast.ClassDef) -> str:
        """Get template for class docstring."""
        template = f'''"""Description of {node.name}.
    
More detailed explanation of the class.
    
Attributes:
    attr1: Description of attr1.
    attr2: Description of attr2.
'''
        
        # Add method summaries
        methods = [m.name for m in node.body if isinstance(m, ast.FunctionDef)]
        if methods:
            template += "\nMethods:\n"
            for method in methods[:5]:  # Limit to first 5
                template += f"    {method}: Description of {method}.\n"
        
        template += '"""'
        return template
    
    def _get_function_docstring_template(self, node: ast.FunctionDef) -> str:
        """Get template for function docstring."""
        args_desc = ", ".join([arg.arg for arg in node.args.args])
        return f'''"""Description of {node.name}.

Args:
    {args_desc}: Description of arguments.

Returns:
    Description of return value.

Raises:
    ExceptionType: Description of when exception is raised.
"""'''
    
    def _get_method_docstring_template(self, node: ast.FunctionDef) -> str:
        """Get template for method docstring."""
        args_desc = ", ".join([arg.arg for arg in node.args.args[1:]])  # Skip self
        return f'''"""Description of {node.name}.

Args:
    {args_desc}: Description of arguments.

Returns:
    Description of return value.
    
Raises:
    ExceptionType: Description of when exception is raised.
"""'''
    
    def _assess_docstring_quality(self, docstring: str, doc_type: str) -> Dict[str, Any]:
        """Assess the quality of a docstring."""
        lines = docstring.split('\n')
        length = len(docstring)
        
        quality = {
            "length": length,
            "line_count": len(lines),
            "has_examples": ">>>" in docstring or "Example" in docstring,
            "has_args_section": "Args:" in docstring or "Arguments:" in docstring,
            "has_returns_section": "Returns:" in docstring,
            "has_raises_section": "Raises:" in docstring,
            "overall_score": 0
        }
        
        # Calculate score
        score = 0
        if length > 50:
            score += 1
        if quality["has_args_section"]:
            score += 2
        if quality["has_returns_section"]:
            score += 2
        if quality["has_raises_section"]:
            score += 1
        if quality["has_examples"]:
            score += 2
        
        quality["overall_score"] = score
        
        return quality
    
    def _calculate_coverage(self, tree: ast.AST) -> Dict[str, Any]:
        """Calculate documentation coverage."""
        total_items = 0
        documented_items = 0
        
        # Module
        total_items += 1
        if ast.get_docstring(tree):
            documented_items += 1
        
        # Classes
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                total_items += 1
                if ast.get_docstring(node):
                    documented_items += 1
        
        # Functions (non-methods)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not self._is_method(node):
                    total_items += 1
                    if ast.get_docstring(node):
                        documented_items += 1
        
        coverage = (documented_items / total_items * 100) if total_items > 0 else 0
        
        return {
            "total_items": total_items,
            "documented_items": documented_items,
            "coverage_percentage": round(coverage, 2)
        }
