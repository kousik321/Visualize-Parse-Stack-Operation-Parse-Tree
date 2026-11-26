

import json


class Node:
    def __init__(self, value):
        self.value = value
        self.children = []

    def add_child(self, child):
        self.children.append(child)


def generate_dot(root):
    """Convert the parse tree into Graphviz DOT format."""

    lines = [
        "digraph ParseTree {",
        'graph [rankdir=TB, bgcolor="white"];',
        'node [shape=box, style="rounded,filled", '
        'fillcolor="#E8F1FF", color="#3973AC", '
        'fontname="Arial"];',
        'edge [color="#555555"];'
    ]

    counter = [0]

    def add_nodes(node, parent=None):
        counter[0] += 1
        node_id = f"node{counter[0]}"

        label = json.dumps(str(node.value))
        lines.append(f'{node_id} [label={label}];')

        if parent is not None:
            lines.append(f"{parent} -> {node_id};")

        for child in node.children:
            add_nodes(child, node_id)

    add_nodes(root)

    lines.append("}")
    return "\n".join(lines)
