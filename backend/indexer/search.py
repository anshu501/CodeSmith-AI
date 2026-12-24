
import json
import os


def load_code_index(index_path="code_index.json"):
    """Load the saved code index."""

    with open(index_path, "r", encoding="utf-8") as file:
        return json.load(file)


def search_functions(code_index, query):
    """Find functions whose names contain the query."""

    query = query.lower()
    results = []

    for file_info in code_index["files"]:
        for function in file_info["functions"]:

            if query in function["name"].lower():
                results.append({
                    "file": file_info["file"],
                    "name": function["name"],
                    "start_line": function["start_line"],
                    "end_line": function["end_line"]
                })

    return results


def search_classes(code_index, query):
    """Find classes whose names contain the query."""

    query = query.lower()
    results = []

    for file_info in code_index["files"]:
        for class_info in file_info["classes"]:

            if query in class_info["name"].lower():
                results.append({
                    "file": file_info["file"],
                    "name": class_info["name"],
                    "start_line": class_info["start_line"],
                    "end_line": class_info["end_line"]
                })

    return results


if __name__ == "__main__":

    index = load_code_index()

    print("=" * 60)
    print("CodeSmith AI - Code Search")
    print("=" * 60)

    query = input("\nEnter a function or class name: ").strip()

    if not query:
        print("Please enter a search term.")
    else:
        functions = search_functions(index, query)
        classes = search_classes(index, query)

        print("\nFUNCTIONS")
        for result in functions:
            print(
                f"{result['name']} | {result['file']} | "
                f"Lines {result['start_line']}-{result['end_line']}"
            )

        print("\nCLASSES")
        for result in classes:
            print(
                f"{result['name']} | {result['file']} | "
                f"Lines {result['start_line']}-{result['end_line']}"
            )

        if not functions and not classes:
            print("No matching functions or classes found.")

def get_source_code(file_path, start_line, end_line):
    """Retrieve source code using 1-based line numbers."""

    with open(
        os.path.normpath(file_path),
        "r",
        encoding="utf-8",
        errors="replace"
    ) as file:
        lines = file.readlines()

    return "".join(lines[start_line - 1:end_line])


def search_source_content(repository_path, query):
    """Find source files containing a text query."""

    results = []
    query = query.lower()

    ignored_directories = {
        ".git", "__pycache__", "node_modules",
        "venv", ".venv", "env"
    }

    for root, directories, files in os.walk(repository_path):
        directories[:] = [
            directory for directory in directories
            if directory not in ignored_directories
        ]

        for filename in files:
            if not filename.endswith(".py"):
                continue

            file_path = os.path.join(root, filename)

            try:
                with open(
                    file_path,
                    "r",
                    encoding="utf-8",
                    errors="replace"
                ) as file:
                    for line_number, line in enumerate(file, start=1):
                        if query in line.lower():
                            results.append({
                                "file": file_path,
                                "line": line_number,
                                "content": line.strip()
                            })
            except OSError as error:
                print(f"Could not read {file_path}: {error}")

    return results


if __name__ == "__main__":
    index = load_code_index()

    results = search_functions(index, "get")

    content_results = search_source_content(
    "repositories/requests",
    "raise_for_status"
)

    print("\nSOURCE CONTENT SEARCH")
    print("-" * 60)

    for result in content_results[:10]:
        print(
            f"{result['file']}:{result['line']} "
            f"| {result['content']}"
        )

    print(f"\nTotal matches: {len(content_results)}")

    # Find the exact function named "get" in api.py.
    match = next(
        (
            result for result in results
            if result["name"] == "get"
            and result["file"].replace("\\", "/").endswith(
                "/src/requests/api.py"
            )
        ),
        None
    )

    if match:
        print("\nFunction:", match["name"])
        print("File:", match["file"])
        print(
            f"Lines: {match['start_line']}-"
            f"{match['end_line']}"
        )

        print("\nSOURCE CODE")
        print("-" * 60)

        print(
            get_source_code(
                match["file"],
                match["start_line"],
                match["end_line"]
            )
        )
    else:
        print("Function not found.")


def find_references(repository_path: str, function_name: str):
    """
    Find textual references to a function throughout a repository.
    """

    results = search_source_content(
        repository_path,
        function_name
    )

    return results
