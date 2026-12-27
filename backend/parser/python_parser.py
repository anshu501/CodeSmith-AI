from tree_sitter import Language, Parser
import tree_sitter_python


# --------------------------------------------------
# 1. Configure Python language for Tree-sitter
# --------------------------------------------------

PYTHON_LANGUAGE = Language(
    tree_sitter_python.language()
)

parser = Parser(PYTHON_LANGUAGE)


# --------------------------------------------------
# 2. Parse a Python file
# --------------------------------------------------

def parse_python_file(file_path: str):
    """
    Read a Python source file and parse it
    using Tree-sitter.

    Returns:
        tree: Tree-sitter syntax tree
        source_code: Original source code as bytes
    """

    with open(file_path, "rb") as file:
        source_code = file.read()

    tree = parser.parse(source_code)

    return tree, source_code


# --------------------------------------------------
# 3. Extract functions and classes
# --------------------------------------------------

def extract_code_entities(tree, source_code):
    """
    Extract functions and classes from
    the Tree-sitter syntax tree.
    """

    functions = []
    classes = []
    imports = []
    calls=[]

    def walk(node, current_function=None, current_class=None):

                # ------------------------------------------
        # Import statements
        # ------------------------------------------

        if node.type == "import_statement":

            for child in node.named_children:

                if child.type == "dotted_name":

                    import_name = source_code[
                        child.start_byte:
                        child.end_byte
                    ].decode("utf-8")

                    imports.append(import_name)

        elif node.type == "import_from_statement":

            module_node = node.child_by_field_name("module")

            if module_node:

                import_name = source_code[
                    module_node.start_byte:
                    module_node.end_byte
                ].decode("utf-8")

                imports.append(import_name)

                # ------------------------------------------
        # Function calls
        # ------------------------------------------

        if node.type == "call":

            function_node = node.child_by_field_name("function")

            if function_node:

                call_name = source_code[
                    function_node.start_byte:
                    function_node.end_byte
                ].decode("utf-8")

                calls.append({
                    "caller": current_function,
                    "caller_class": current_class,
                    "name": call_name,
                    "line": node.start_point[0] + 1
                })
        # ------------------------------------------
        # Function definition
        # ------------------------------------------

        if node.type == "function_definition":

            name_node = node.child_by_field_name("name")

            if name_node:

                name = source_code[
                    name_node.start_byte:
                    name_node.end_byte
                ].decode("utf-8")

                is_overload = False

                if node.parent.type == "decorated_definition":
                    for child in node.parent.children:
                        if child.type == "decorator":
                            decorator_text = source_code[
                                child.start_byte:child.end_byte
                            ].decode("utf-8").strip()

                            if decorator_text == "@overload":
                                is_overload = True

                functions.append({
                    "name": name,
                    "class_name": current_class,
                    "start_line": node.start_point[0] + 1,
                    "end_line": node.end_point[0] + 1,
                    "is_overload": is_overload
                })

        # ------------------------------------------
        # Class definition
        # ------------------------------------------

        elif node.type == "class_definition":

            name_node = node.child_by_field_name("name")

            if name_node:

                name = source_code[
                    name_node.start_byte:
                    name_node.end_byte
                ].decode("utf-8")

                classes.append({
                    "name": name,
                    "start_line": node.start_point[0] + 1,
                    "end_line": node.end_point[0] + 1
                })

        # ------------------------------------------
        # Visit child nodes
        # ------------------------------------------

        for child in node.children:
            if node.type == "class_definition":
                name_node = node.child_by_field_name("name")
                class_name = source_code[
                    name_node.start_byte:name_node.end_byte
                ].decode("utf-8")

                walk(child, current_function, class_name)

            elif node.type == "function_definition":
                name_node = node.child_by_field_name("name")
                function_name = source_code[
                    name_node.start_byte:name_node.end_byte
                ].decode("utf-8")

                walk(child, function_name, current_class)

            else:
                walk(child, current_function, current_class)
    # Start walking from the root
    walk(tree.root_node)

    return {
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "calls": calls
    }

# --------------------------------------------------
# 4. Test the parser
# --------------------------------------------------

if __name__ == "__main__":

    # Path to the Requests repository that
    # CodeSmith previously cloned
    file_path = "repositories/requests/src/requests/api.py"

    print("=" * 60)
    print("CodeSmith AI - Python Code Parser")
    print("=" * 60)

    print(f"\nParsing file:")
    print(file_path)

    try:

        # Parse the Python file
        tree, source_code = parse_python_file(file_path)

        # Extract classes and functions
        entities = extract_code_entities(
            tree,
            source_code
        )

        # ------------------------------------------
        # Display functions
        # ------------------------------------------

        print("\n" + "=" * 60)
        print("FUNCTIONS")
        print("=" * 60)

        if entities["functions"]:

            for function in entities["functions"]:

                print(
                    f"\nFunction: {function['name']}"
                )

                print(
                    f"Lines: "
                    f"{function['start_line']}"
                    f"-"
                    f"{function['end_line']}"
                )

        else:

            print("\nNo functions found.")

        # ------------------------------------------
        # Display classes
        # ------------------------------------------

        print("\n" + "=" * 60)
        print("CLASSES")
        print("=" * 60)

        if entities["classes"]:

            for class_info in entities["classes"]:

                print(
                    f"\nClass: {class_info['name']}"
                )

                print(
                    f"Lines: "
                    f"{class_info['start_line']}"
                    f"-"
                    f"{class_info['end_line']}"
                )

        else:

            print("\nNo classes found.")

        # ------------------------------------------
        # Parsing status
        # ------------------------------------------

        print("\n" + "=" * 60)
        print("PARSING COMPLETE")
        print("=" * 60)

    except FileNotFoundError:

        print("\nERROR: File not found.")

        print(
            "\nMake sure the Requests repository "
            "has been cloned and this path exists:"
        )

        print(file_path)

    except Exception as e:

        print("\nERROR while parsing:")
        print(str(e))

#temp
if __name__ == "__main__":
    path = "repositories/requests_8f91c133/src/requests/auth.py"

    tree, source_code = parse_python_file(path)

    def inspect_functions(node):
        if node.type == "function_definition":
            if 90 <= node.start_point[0] + 1 <= 98:
                print("\nFunction:", node)
                print("Parent type:", node.parent.type)

                if node.parent.type == "decorated_definition":
                    print("Parent children:")

                    for child in node.parent.children:
                         if child.type == "decorator":
                            decorator_text = source_code[
                                child.start_byte:child.end_byte
                            ].decode("utf-8")

                            print("Decorator:", decorator_text)

                for child in node.children:
                    print(child.type, child)

        for child in node.children:
            inspect_functions(child)

    inspect_functions(tree.root_node)