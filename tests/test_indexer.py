from backend.indexer.dependency_analyzer import build_dependency_graph
from backend.indexer.search import search_functions, search_classes


def sample_index():
    return {
        "files": [
            {
                "file": "src/app.py",
                "functions": [
                    {"name": "main", "class_name": None, "start_line": 1, "end_line": 4},
                    {"name": "load_data", "class_name": None, "start_line": 6, "end_line": 8},
                    {"name": "save", "class_name": "Store", "start_line": 11, "end_line": 13},
                ],
                "classes": [{"name": "Store", "start_line": 10, "end_line": 14}],
                "calls": [
                    {"caller": "main", "caller_class": None, "name": "load_data", "line": 2},
                    {"caller": "main", "caller_class": None, "name": "unknown", "line": 3},
                ],
            }
        ]
    }


def test_search_functions_and_classes():
    index = sample_index()
    assert [x["name"] for x in search_functions(index, "LOAD")] == ["load_data"]
    assert [x["name"] for x in search_classes(index, "sto")] == ["Store"]


def test_dependency_graph_resolves_unique_calls():
    graph = build_dependency_graph(sample_index())
    assert graph["nodes"]
    resolved = next(edge for edge in graph["edges"] if edge["target_name"] == "load_data")
    unresolved = next(edge for edge in graph["edges"] if edge["target_name"] == "unknown")
    assert resolved["resolved"] is True
    assert resolved["target"].endswith(":load_data")
    assert unresolved["resolved"] is False
