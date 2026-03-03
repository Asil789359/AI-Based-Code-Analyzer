# AI-Based Code Analyzer

A powerful AI-powered code analysis tool that provides linting, refactoring suggestions, and auto-documentation using language models and AST parsing.

## Features

- **Linting**: Static code analysis to identify issues, bugs, and code smells
- **Refactoring Suggestions**: AI-powered suggestions to improve code structure and quality
- **Auto-Documentation**: Automatically generate docstrings and documentation for functions, classes, and modules
- **AST Parsing**: Deep code analysis using Abstract Syntax Tree parsing

## Installation

```
bash
pip install -r requirements.txt
```

## Usage

### CLI Usage

```
bash
# Analyze a Python file
python -m code_analyzer.main analyze <file_path>

# Generate documentation
python -m code_analyzer.main doc <file_path>

# Get refactoring suggestions
python -m code_analyzer.main refactor <file_path>

# Run full analysis
python -m code_analyzer.main full <file_path>
```

### Python API

```
python
from code_analyzer import CodeAnalyzer

analyzer = CodeAnalyzer()
result = analyzer.analyze_file("example.py")
print(result)
```

## Project Structure

```
code_analyzer/
├── __init__.py
├── main.py              # CLI entry point
├── analyzer.py          # Main analyzer class
├── ast_parser.py        # AST parsing utilities
├── linter.py            # Linting rules and checks
├── refactorer.py        # Refactoring suggestions
├── doc_generator.py     # Documentation generator
└── utils.py             # Utility functions
```

## Requirements

- Python 3.8+
- astor >= 0.8.1
- click >= 8.0.0
- rich >= 10.0.0
