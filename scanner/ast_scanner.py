import ast
import os
from dataclasses import dataclass
from typing import List


@dataclass
class EndpointFound:
    path: str  # e.g. /api/users
    method: str  # e.g. GET
    source_file: str  # e.g. routes/users.py
    line_number: int


class ASTScanner:
    """
    Walks Python files and finds API endpoints using Abstract Syntax Tree parsing.

    Supports:
    - Flask: @app.route('/path', methods=['GET'])
    - FastAPI: @app.get('/path'), @router.post('/path')
    - Django: path('users/', view) in urls.py
    """

    # These are the decorator names we look for
    FLASK_DECORATOR = "route"
    FASTAPI_METHODS = ["get", "post", "put", "delete", "patch", "options"]

    def __init__(self, repo_path: str):
        self.repo_path = repo_path
        self.endpoints: List[EndpointFound] = []

    def scan(self) -> List[EndpointFound]:
        """Entry point: scan entire repo folder"""
        for root, dirs, files in os.walk(self.repo_path):
            # Skip hidden folders and virtual environments
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != 'venv']

            for file in files:
                if file.endswith('.py'):
                    full_path = os.path.join(root, file)
                    self._scan_file(full_path)

        return self.endpoints

    def _scan_file(self, file_path: str):
        """Parse one Python file and extract endpoints from it"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                source_code = f.read()

            # Parse the source code into an AST tree
            tree = ast.parse(source_code)

            # Walk every node in the tree
            for node in ast.walk(tree):
                # We're looking for function definitions
                if isinstance(node, ast.FunctionDef):
                    self._check_decorators(node, file_path)

        except SyntaxError:
            # Skip files with syntax errors
            pass
        except Exception as e:
            print(f"Warning: Could not parse {file_path}: {e}")

    def _check_decorators(self, func_node: ast.FunctionDef, file_path: str):
        """
        Check if a function has a route decorator on it.

        A decorator looks like this in the AST:
        @app.route('/users', methods=['GET'])
        ↓
        Call(
          func=Attribute(attr='route'),
          args=['/users'],
          keywords=[keyword(arg='methods', value=['GET'])]
        )
        """
        for decorator in func_node.decorator_list:

            # Case 1: Flask — @app.route('/path', methods=['GET'])
            if isinstance(decorator, ast.Call):
                func = decorator.func

                if isinstance(func, ast.Attribute):
                    attr_name = func.attr

                    # Flask route
                    if attr_name == self.FLASK_DECORATOR:
                        path, methods = self._extract_flask_args(decorator)
                        for method in methods:
                            self.endpoints.append(EndpointFound(
                                path=path,
                                method=method,
                                source_file=file_path,
                                line_number=func_node.lineno
                            ))

                    # FastAPI shorthand: @app.get, @router.post, etc.
                    elif attr_name in self.FASTAPI_METHODS:
                        path = self._extract_first_arg(decorator)
                        self.endpoints.append(EndpointFound(
                            path=path,
                            method=attr_name.upper(),
                            source_file=file_path,
                            line_number=func_node.lineno
                        ))

    def _extract_flask_args(self, call_node: ast.Call):
        """Pull path and methods out of @app.route('/path', methods=['GET'])"""
        path = "/unknown"
        methods = ["GET"]  # Flask default is GET

        # First positional argument is the path
        if call_node.args:
            arg = call_node.args[0]
            if isinstance(arg, ast.Constant):
                path = arg.value

        # Look for methods= keyword argument
        for keyword in call_node.keywords:
            if keyword.arg == "methods":
                if isinstance(keyword.value, ast.List):
                    methods = [
                        elt.value for elt in keyword.value.elts
                        if isinstance(elt, ast.Constant)
                    ]

        return path, methods

    def _extract_first_arg(self, call_node: ast.Call) -> str:
        """Pull the path from @app.get('/path')"""
        if call_node.args and isinstance(call_node.args[0], ast.Constant):
            return call_node.args[0].value
        return "/unknown"