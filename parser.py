

import re
from parse_tree import Node


class Parser:

    def __init__(self, expression):
        self.expression = expression
        self.tokens = []
        self.position = 0
        self.stack = []
        self.steps = []

        self.root = Node("E")
        self.error = None

    def tokenize(self):
        pattern = r'[A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?|[()+*]'

        matches = list(re.finditer(pattern, self.expression))

        # Check that every non-space character is valid.
        remaining = re.sub(r'\s+', '', self.expression)
        combined = ''.join(match.group() for match in matches)

        if remaining != combined:
            raise ValueError("Invalid character in expression.")

        self.tokens = [
            {
                "type": "id" if re.fullmatch(
                    r'[A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?',
                    match.group()
                ) else match.group(),
                "value": match.group()
            }
            for match in matches
        ]

        self.tokens.append({
            "type": "$",
            "value": "$"
        })

    def lookahead(self):
        return self.tokens[self.position]["type"]

    def remaining_input(self):
        return " ".join(
            token["value"] for token in self.tokens[self.position:]
        )

    def stack_text(self):
        return " ".join(
            symbol for symbol, node in reversed(self.stack)
        )

    def record(self, old_stack, old_input, action):
        self.steps.append({
            "Step": len(self.steps) + 1,
            "Stack": old_stack,
            "Input": old_input,
            "Action": action
        })

    def parse(self):

        try:
            self.tokenize()

            self.stack = [
                ("$", None),
                ("E", self.root)
            ]

            while self.stack:

                old_stack = self.stack_text()
                old_input = self.remaining_input()

                symbol, node = self.stack.pop()
                current = self.lookahead()

                # Accept the expression.
                if symbol == "$" and current == "$":
                    self.record(
                        old_stack,
                        old_input,
                        "ACCEPT"
                    )
                    return True, self.steps, self.root, None

                # Terminal matching.
                if symbol in ["+", "*", "(", ")"] or symbol == "id":

                    token = self.tokens[self.position]

                    if symbol == "id" and token["type"] == "id":
                        node.value = token["value"]
                        self.position += 1

                        self.record(
                            old_stack,
                            old_input,
                            f"MATCH {token['value']}"
                        )

                    elif symbol == token["type"]:
                        self.position += 1

                        self.record(
                            old_stack,
                            old_input,
                            f"MATCH {symbol}"
                        )

                    else:
                        raise ValueError(
                            f"Expected {symbol}, found {token['value']}"
                        )

                    continue

                # Predictive parsing grammar.
                if symbol == "E":
                    production = ["T", "E'"]
                    action = "E -> T E'"

                elif symbol == "E'":
                    if current == "+":
                        production = ["+", "T", "E'"]
                        action = "E' -> + T E'"
                    elif current in [")", "$"]:
                        production = ["ε"]
                        action = "E' -> ε"
                    else:
                        raise ValueError(
                            "Invalid token after expression."
                        )

                elif symbol == "T":
                    production = ["F", "T'"]
                    action = "T -> F T'"

                elif symbol == "T'":
                    if current == "*":
                        production = ["*", "F", "T'"]
                        action = "T' -> * F T'"
                    elif current in ["+", ")", "$"]:
                        production = ["ε"]
                        action = "T' -> ε"
                    else:
                        raise ValueError(
                            "Invalid token after term."
                        )

                elif symbol == "F":
                    if current == "id":
                        production = ["id"]
                        action = "F -> id"

                    elif current == "(":
                        production = ["(", "E", ")"]
                        action = "F -> ( E )"

                    else:
                        raise ValueError(
                            "Expected an identifier or opening bracket."
                        )

                else:
                    raise ValueError("Invalid grammar symbol.")

                # Create tree children in grammar order.
                children = []

                for item in production:
                    child = Node(item)
                    node.add_child(child)
                    children.append((item, child))

                # Epsilon is displayed in the tree but not pushed.
                if production == ["ε"]:
                    self.record(
                        old_stack,
                        old_input,
                        action
                    )
                    continue

                # Push production symbols in reverse order.
                for item in reversed(children):
                    self.stack.append(item)

                self.record(
                    old_stack,
                    old_input,
                    action
                )

            raise ValueError("Unexpected end of parsing.")

        except (ValueError, IndexError) as error:
            self.error = str(error)

            self.steps.append({
                "Step": len(self.steps) + 1,
                "Stack": self.stack_text(),
                "Input": self.remaining_input(),
                "Action": "REJECT"
            })

            return False, self.steps, None, self.error
