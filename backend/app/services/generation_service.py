from app.models.parse_models import FileParseInfo
from app.models.generation_models import SpecItem, DocItem


def generate_function_doc(
    file_path: str,
    name: str,
    parameters: list[str],
    return_type: str | None,
    is_async: bool,
    complexity: int,
    docstring: str | None,
    class_name: str | None = None,
    item_type: str = "function",
) -> str:
    role = "method" if class_name else "function"
    async_text = "This is an async operation." if is_async else "This is a synchronous operation."
    return_text = f"It returns `{return_type}`." if return_type else "No explicit return type is declared."
    param_text = (
        f"It accepts the following parameters in order: {', '.join(parameters)}."
        if parameters
        else "It does not declare any parameters."
    )
    complexity_text = f"Estimated structural complexity is {complexity}."
    docstring_text = f"Existing docstring: {docstring}" if docstring else "No existing docstring is present."

    if class_name:
        intro = f"`{name}` is a {role} defined in class `{class_name}` in `{file_path}`."
    else:
        intro = f"`{name}` is a {role} defined in `{file_path}`."

    return " ".join([intro, param_text, return_text, async_text, complexity_text, docstring_text])


def generate_from_parsed_files(parsed_files: list[FileParseInfo]):
    specs: list[SpecItem] = []
    docs: list[DocItem] = []

    for file in parsed_files:
        for fn in file.functions:
            specs.append(
                SpecItem(
                    item_type="function",
                    file_path=file.file_path,
                    name=fn.name,
                    parameters=fn.parameters,
                    return_type=fn.return_type,
                    is_async=fn.is_async,
                    complexity=fn.complexity,
                    docstring=fn.docstring,
                )
            )

            docs.append(
                DocItem(
                    item_type="function",
                    file_path=file.file_path,
                    name=fn.name,
                    content=generate_function_doc(
                        file_path=file.file_path,
                        name=fn.name,
                        parameters=fn.parameters,
                        return_type=fn.return_type,
                        is_async=fn.is_async,
                        complexity=fn.complexity,
                        docstring=fn.docstring,
                        item_type="function",
                    ),
                )
            )

        for cls in file.classes:
            for method in cls.methods:
                specs.append(
                    SpecItem(
                        item_type="method",
                        file_path=file.file_path,
                        name=method.name,
                        class_name=cls.name,
                        parameters=method.parameters,
                        return_type=method.return_type,
                        is_async=method.is_async,
                        complexity=method.complexity,
                        docstring=method.docstring,
                    )
                )

                docs.append(
                    DocItem(
                        item_type="method",
                        file_path=file.file_path,
                        name=method.name,
                        class_name=cls.name,
                        content=generate_function_doc(
                            file_path=file.file_path,
                            name=method.name,
                            class_name=cls.name,
                            parameters=method.parameters,
                            return_type=method.return_type,
                            is_async=method.is_async,
                            complexity=method.complexity,
                            docstring=method.docstring,
                            item_type="method",
                        ),
                    )
                )

    return specs, docs