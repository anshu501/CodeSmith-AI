import os

from python_parser import (
    parse_python_file,
    extract_code_entities
)


def parse_repository(repository_path: str):
    all_entities = []

    for root, directories, files in os.walk(repository_path):

        # Ignore unnecessary directories
        directories[:] = [
            directory
            for directory in directories
            if directory not in {
                ".git",
                "__pycache__",
                "node_modules",
                "venv",
                ".venv",
                "env"
            }
        ]

        for file in files:

            # We currently support Python
            if not file.endswith(".py"):
                continue

            file_path = os.path.join(root, file)

            try:
                tree, source_code = parse_python_file(file_path)

                entities = extract_code_entities(
                    tree,
                    source_code
                )

                all_entities.append({
                    "file": file_path,
                    "functions": entities["functions"],
                    "classes": entities["classes"],
                    "imports": entities["imports"],
                    "calls": entities["calls"]
                })

            except Exception as e:
                print(f"Could not parse {file_path}: {e}")

    return all_entities


if __name__ == "__main__":

    repository_path = "repositories/requests"

    print("=" * 60)
    print("CodeSmith AI - Repository Parser")
    print("=" * 60)

    results = parse_repository(repository_path)

    total_files = len(results)
    total_functions = sum(
        len(result["functions"])
        for result in results
    )
    total_classes = sum(
        len(result["classes"])
        for result in results
    )

    print("\nRepository parsing complete.")

    print(f"\nPython files parsed: {total_files}")
    print(f"Functions found: {total_functions}")
    print(f"Classes found: {total_classes}")

    print("\n" + "=" * 60)
    print("FILES")
    print("=" * 60)

    for result in results:

        print(f"\n{result['file']}")

        for function in result["functions"]:
            print(
                f"  Function: {function['name']} "
                f"(lines {function['start_line']}-"
                f"{function['end_line']})"
            )

        for class_info in result["classes"]:
            print(
                f"  Class: {class_info['name']} "
                f"(lines {class_info['start_line']}-"
                f"{class_info['end_line']})"
            )