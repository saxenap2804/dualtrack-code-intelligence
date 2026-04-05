from app.models.parse_models import FileParseInfo
from app.models.generation_models import SpecItem
from app.models.validation_models import ValidationIssue, ValidationItem


def build_ast_lookup(parsed_files: list[FileParseInfo]) -> dict:
    lookup = {}

    for file in parsed_files:
        for fn in file.functions:
            key = ("function", file.file_path, fn.name, None)
            lookup[key] = {
                "parameters": fn.parameters,
                "return_type": fn.return_type,
                "is_async": fn.is_async,
                "complexity": fn.complexity,
            }

        for cls in file.classes:
            for method in cls.methods:
                key = ("method", file.file_path, method.name, cls.name)
                lookup[key] = {
                    "parameters": method.parameters,
                    "return_type": method.return_type,
                    "is_async": method.is_async,
                    "complexity": method.complexity,
                }

    return lookup


def validate_spec_against_ast(spec: SpecItem, ast_lookup: dict) -> ValidationItem:
    key = (spec.item_type, spec.file_path, spec.name, spec.class_name)
    issues: list[ValidationIssue] = []

    ast_item = ast_lookup.get(key)

    if not ast_item:
        return ValidationItem(
            item_type=spec.item_type,
            file_path=spec.file_path,
            name=spec.name,
            class_name=spec.class_name,
            status="fail",
            score=0.0,
            issues=[
                ValidationIssue(
                    field="lookup",
                    expected="matching AST item",
                    actual="not found",
                    message="No matching parsed AST item was found for this generated spec.",
                )
            ],
        )

    # Parameters
    if spec.parameters != ast_item["parameters"]:
        issues.append(
            ValidationIssue(
                field="parameters",
                expected=", ".join(ast_item["parameters"]) or "None",
                actual=", ".join(spec.parameters) or "None",
                message="Parameter list does not match parsed AST order/content.",
            )
        )

    # Return type
    expected_return = ast_item["return_type"] or "None"
    actual_return = spec.return_type or "None"
    if actual_return != expected_return:
        issues.append(
            ValidationIssue(
                field="return_type",
                expected=expected_return,
                actual=actual_return,
                message="Return type does not match parsed AST.",
            )
        )

    # Async flag
    expected_async = str(ast_item["is_async"])
    actual_async = str(spec.is_async)
    if actual_async != expected_async:
        issues.append(
            ValidationIssue(
                field="is_async",
                expected=expected_async,
                actual=actual_async,
                message="Async flag does not match parsed AST.",
            )
        )

    # Class ownership sanity for methods
    if spec.item_type == "method" and not spec.class_name:
        issues.append(
            ValidationIssue(
                field="class_name",
                expected="non-empty class name",
                actual="None",
                message="Method spec is missing class ownership.",
            )
        )

    total_checks = 3
    passed_checks = total_checks - min(len(issues), total_checks)
    score = round(passed_checks / total_checks, 2)

    if len(issues) == 0:
        status = "pass"
    elif score >= 0.5:
        status = "warning"
    else:
        status = "fail"

    return ValidationItem(
        item_type=spec.item_type,
        file_path=spec.file_path,
        name=spec.name,
        class_name=spec.class_name,
        status=status,
        score=score,
        issues=issues,
    )


def validate_specs(specs: list[SpecItem], parsed_files: list[FileParseInfo]) -> list[ValidationItem]:
    ast_lookup = build_ast_lookup(parsed_files)
    return [validate_spec_against_ast(spec, ast_lookup) for spec in specs]