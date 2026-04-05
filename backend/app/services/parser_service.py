import ast
from pathlib import Path
from typing import Optional

from app.models.parse_models import FunctionInfo, ClassInfo, FileParseInfo


def safe_unparse(node) -> Optional[str]:
    if node is None:
        return None
    try:
        return ast.unparse(node)
    except Exception:
        return None


def calculate_complexity(node: ast.AST) -> int:
    """
    Very basic cyclomatic-style complexity approximation.
    Starts at 1 and adds 1 for each branching structure.
    """
    complexity = 1
    branching_nodes = (
        ast.If,
        ast.For,
        ast.While,
        ast.Try,
        ast.ExceptHandler,
        ast.With,
        ast.AsyncWith,
        ast.BoolOp,
        ast.IfExp,
        ast.ListComp,
        ast.SetComp,
        ast.DictComp,
        ast.GeneratorExp,
        ast.Match,
    )

    for child in ast.walk(node):
        if isinstance(child, branching_nodes):
            complexity += 1

    return complexity


def extract_parameters(args: ast.arguments) -> list[str]:
    parameters = []

    # positional-only args (Python 3.8+)
    for arg in getattr(args, "posonlyargs", []):
        parameters.append(arg.arg)

    # normal args
    for arg in args.args:
        parameters.append(arg.arg)

    # *args
    if args.vararg:
        parameters.append(f"*{args.vararg.arg}")

    # keyword-only args
    for arg in args.kwonlyargs:
        parameters.append(arg.arg)

    # **kwargs
    if args.kwarg:
        parameters.append(f"**{args.kwarg.arg}")

    return parameters


def extract_imports(tree: ast.AST) -> list[str]:
    imports = []

    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            names = ", ".join(alias.name for alias in node.names)
            if module:
                imports.append(f"from {module} import {names}")
            else:
                imports.append(f"from . import {names}")

    return imports


def parse_function(node: ast.AST) -> FunctionInfo:
    is_async = isinstance(node, ast.AsyncFunctionDef)
    parameters = extract_parameters(node.args)
    return_type = safe_unparse(node.returns)
    docstring = ast.get_docstring(node)
    complexity = calculate_complexity(node)

    return FunctionInfo(
        name=node.name,
        parameters=parameters,
        return_type=return_type,
        docstring=docstring,
        is_async=is_async,
        complexity=complexity,
    )


def parse_class(node: ast.ClassDef) -> ClassInfo:
    methods = []

    for child in node.body:
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods.append(parse_function(child))

    return ClassInfo(
        name=node.name,
        docstring=ast.get_docstring(node),
        methods=methods,
    )


def parse_python_file(file_path: Path, repo_path: Path) -> FileParseInfo:
    source_code = file_path.read_text(encoding="utf-8", errors="ignore")
    tree = ast.parse(source_code)

    imports = extract_imports(tree)
    functions = []
    classes = []

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(parse_function(node))
        elif isinstance(node, ast.ClassDef):
            classes.append(parse_class(node))

    return FileParseInfo(
        file_path=str(file_path.relative_to(repo_path)).replace("\\", "/"),
        imports=imports,
        functions=functions,
        classes=classes,
    )