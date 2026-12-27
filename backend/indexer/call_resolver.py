def build_function_lookup(code_index):
    """
    Build a lookup table containing every function and method
    in the repository.
    """

    function_lookup = {}

    for file_info in code_index["files"]:

        file_path = file_info["file"]

        for function in file_info["functions"]:

            function_name = function["name"]
            class_name = function.get("class_name")

            if class_name:
                function_id = (
                    f"{file_path}:{class_name}.{function_name}"
                )
            else:
                function_id = f"{file_path}:{function_name}"

            function_lookup.setdefault(function_name, []).append({
                "id": function_id,
                "name": function_name,
                "class_name": class_name,
                "file": file_path
            })

    return function_lookup