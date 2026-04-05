from app.models.parse_models import FileParseInfo


def build_chunks_from_parsed_files(parsed_files: list[FileParseInfo]) -> list[dict]:
    chunks = []

    for file in parsed_files:
        # File-level chunk
        file_summary_parts = [
            f"File: {file.file_path}",
        ]

        if file.imports:
            file_summary_parts.append("Imports: " + ", ".join(file.imports))

        if file.functions:
            function_names = ", ".join(fn.name for fn in file.functions)
            file_summary_parts.append("Functions: " + function_names)

        if file.classes:
            class_names = ", ".join(cls.name for cls in file.classes)
            file_summary_parts.append("Classes: " + class_names)

        chunks.append(
            {
                "type": "file",
                "file_path": file.file_path,
                "name": file.file_path,
                "text": "\n".join(file_summary_parts),
            }
        )

        # Function-level chunks
        for fn in file.functions:
            parts = [
                f"File: {file.file_path}",
                f"Type: function",
                f"Name: {fn.name}",
                f"Parameters: {', '.join(fn.parameters) if fn.parameters else 'None'}",
                f"Return type: {fn.return_type or 'None'}",
                f"Async: {fn.is_async}",
                f"Complexity: {fn.complexity}",
            ]

            if fn.docstring:
                parts.append(f"Docstring: {fn.docstring}")

            chunks.append(
                {
                    "type": "function",
                    "file_path": file.file_path,
                    "name": fn.name,
                    "text": "\n".join(parts),
                }
            )

        # Class-level chunks
        for cls in file.classes:
            class_parts = [
                f"File: {file.file_path}",
                f"Type: class",
                f"Name: {cls.name}",
            ]

            if cls.docstring:
                class_parts.append(f"Docstring: {cls.docstring}")

            if cls.methods:
                class_parts.append(
                    "Methods: " + ", ".join(method.name for method in cls.methods)
                )

            chunks.append(
                {
                    "type": "class",
                    "file_path": file.file_path,
                    "name": cls.name,
                    "text": "\n".join(class_parts),
                }
            )

            # Method-level chunks
            for method in cls.methods:
                method_parts = [
                    f"File: {file.file_path}",
                    f"Type: method",
                    f"Class: {cls.name}",
                    f"Name: {method.name}",
                    f"Parameters: {', '.join(method.parameters) if method.parameters else 'None'}",
                    f"Return type: {method.return_type or 'None'}",
                    f"Async: {method.is_async}",
                    f"Complexity: {method.complexity}",
                ]

                if method.docstring:
                    method_parts.append(f"Docstring: {method.docstring}")

                chunks.append(
                    {
                        "type": "method",
                        "file_path": file.file_path,
                        "class_name": cls.name,
                        "name": method.name,
                        "text": "\n".join(method_parts),
                    }
                )

    return chunks