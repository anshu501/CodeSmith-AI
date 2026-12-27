def build_dependency_graph(code_index):

    graph = {
        "nodes": [],
        "edges": []
    }

    for file_info in code_index["files"]:

        file_path = file_info["file"]

        for function in file_info["functions"]:

            class_name = function.get("class_name")

            if class_name:
                node_id = f"{file_path}:{class_name}.{function['name']}"
                node_type = "method"
            else:
                node_id = f"{file_path}:{function['name']}"
                node_type = "function"

            graph["nodes"].append({
                "id": node_id,
                "name": function["name"],
                "class_name": class_name,
                "file": file_path,
                "type": node_type
            })

        # Create preliminary call edges
        for call in file_info["calls"]:

            if call["caller"] is None:
                continue

            caller_class = call.get("caller_class")

            if caller_class:
                source_id = f"{file_path}:{caller_class}.{call['caller']}"
            else:
                source_id = f"{file_path}:{call['caller']}"

            graph["edges"].append({
                "source": source_id,
                "target": call["name"],
                "file": file_path,
                "line": call["line"]
            })

    return graph
