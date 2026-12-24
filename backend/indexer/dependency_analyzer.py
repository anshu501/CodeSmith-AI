def build_dependency_graph(code_index):

    graph = {
        "nodes": [],
        "edges": []
    }

    for file_info in code_index["files"]:

        file_path = file_info["file"]

        for function in file_info["functions"]:

            graph["nodes"].append({
                "id": f"{file_path}:{function['name']}",
                "name": function["name"],
                "file": file_path,
                "type": "function"
            })

        for call in file_info["calls"]:

            if call["caller"] is None:
                continue

            graph["edges"].append({
                "source": f"{file_path}:{call['caller']}",
                "target": call["name"],
                "file": file_path,
                "line": call["line"]
            })

    return graph