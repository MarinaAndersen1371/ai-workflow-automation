def calculate(expression: str) -> str:
    """Evaluate a basic arithmetic expression safely."""
    import ast
    import operator

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in allowed_operators:
            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent is too large")

            return allowed_operators[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed_operators:
            return allowed_operators[type(node.op)](evaluate(node.operand))

        raise ValueError("Unsupported expression")

    try:
        tree = ast.parse(expression, mode="eval")
        return str(evaluate(tree.body))
    except (SyntaxError, ZeroDivisionError, OverflowError) as error:
        raise ValueError("Invalid arithmetic expression") from error


def count_words(text: str) -> str:
    """Count words, characters, and sentences in text."""
    import re

    words = text.split()
    sentences = [sentence for sentence in re.split(r"[.!?]+", text) if sentence.strip()]

    return f"Words: {len(words)}, Characters: {len(text)}, Sentences: {len(sentences)}"
