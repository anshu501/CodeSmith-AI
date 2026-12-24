
import os
import json


def get_function_source(repository_path: str, function_name: str):
    """
    Retrieve the complete source code of a function
    using the repository's code index.
    """

    index_path = os.path.join(
        repository_path,
        "code_index.json"
    )

    if not os.path.isfile(index_path):
        raise FileNotFoundError("Code index not found.")

    with open(index_path, "r", encoding="utf-8") as file:
        code_index = json.load(file)

    matches = []

    for file_info in code_index["files"]:

        for function in file_info["functions"]:

            if function["name"] == function_name:
                matches.append({
                    "file": file_info["file"],
                    "start_line": function["start_line"],
                    "end_line": function["end_line"]
                })

    if not matches:
        return []

    results = []

    for match in matches:

        file_path = match["file"]

        with open(file_path, "r", encoding="utf-8") as file:
            lines = file.readlines()

        start = match["start_line"] - 1
        end = match["end_line"]

        source_code = "".join(lines[start:end])

        results.append({
            "file": file_path,
            "function": function_name,
            "start_line": match["start_line"],
            "end_line": match["end_line"],
            "source_code": source_code
        })

    return results
