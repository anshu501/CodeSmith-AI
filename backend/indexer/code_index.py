import json
import sys
import os

sys.path.append(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "parser"
    )
)
from ..parser.repository_parser import parse_repository


def build_code_index(repository_path: str):
    """
    Parse a repository and build a structured code index.
    """

    results = parse_repository(repository_path)

    code_index = {
        "repository": repository_path,
        "files": []
    }

    for result in results:

        file_info = {
            "file": result["file"],
            "functions": result["functions"],
            "classes": result["classes"],
            "imports": result["imports"],
            "calls": result["calls"]
        }

        code_index["files"].append(file_info)

    return code_index


def save_code_index(code_index, output_path: str):

    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(
            code_index,
            file,
            indent=4
        )


if __name__ == "__main__":

    repository_path = "repositories/requests"

    print("=" * 60)
    print("CodeSmith AI - Building Code Index")
    print("=" * 60)

    code_index = build_code_index(repository_path)

    output_path = "code_index.json"

    save_code_index(
        code_index,
        output_path
    )

    print("\nCode index created successfully.")

    print(
        f"Files indexed: "
        f"{len(code_index['files'])}"
    )

    print(
        f"\nSaved to: {output_path}"
    )

    print("=" * 60)