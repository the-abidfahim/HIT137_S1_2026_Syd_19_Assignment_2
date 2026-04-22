import os
from typing import List, Dict, Tuple, Any, Union

def tokenize(line: str) -> List[Tuple[str, Union[str, None]]]:
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch.isspace():
            i += 1
            continue
        if ch.isdigit() or ch == '.':
            start = i
            dot = False
            while i < n and (line[i].isdigit() or line[i] == '.'):
                if line[i] == '.':
                    if dot: raise ValueError("Invalid number")
                    dot = True
                i += 1
            tokens.append(('NUM', line[start:i]))
            continue
        if ch in '+-*/':
            tokens.append(('OP', ch))
            i += 1
            continue
        if ch == '(':
            tokens.append(('LPAREN', None))
            i += 1
            continue
        if ch == ')':
            tokens.append(('RPAREN', None))
            i += 1
            continue
        raise ValueError(f"Invalid char: {ch}")
    tokens.append(('END', None))
    return tokens


class ParseError(Exception):
    pass

def parse(tokens):
    idx = [0]
    def cur():
        return tokens[idx[0]]
    def consume(typ=None, val=None):
        t = cur()
        if typ and t[0] != typ:
            raise ParseError(f"Expected {typ}, got {t[0]}")
        if val and t[1] != val:
            raise ParseError(f"Expected {val}, got {t[1]}")
        idx[0] += 1
        return t
    def match(typ):
        if idx[0] < len(tokens) and tokens[idx[0]][0] == typ:
            consume()
            return True
        return False

    def parse_expr():
        left = parse_term()
        while cur()[0] == 'OP' and cur()[1] in ('+', '-'):
            op = consume()[1]
            right = parse_term()
            left = ('binop', op, left, right)
        return left

    def parse_term():
        left = parse_factor()
        while cur()[0] == 'OP' and cur()[1] in ('*', '/'):
            op = consume()[1]
            right = parse_factor()
            left = ('binop', op, left, right)
        return left

    def parse_factor():
        left = parse_unary()
        while cur()[0] in ('NUM', 'LPAREN'):
            right = parse_unary()
            left = ('binop', '*', left, right)
        return left

    def parse_unary():
        if cur()[0] == 'OP' and cur()[1] == '+':
            raise ParseError("Unary plus not allowed")
        if cur()[0] == 'OP' and cur()[1] == '-':
            consume()
            operand = parse_unary()
            return ('unary', 'neg', operand)
        return parse_primary()

    def parse_primary():
        t = cur()
        if t[0] == 'NUM':
            consume()
            return ('num', float(t[1]))
        if t[0] == 'LPAREN':
            consume()
            node = parse_expr()
            if cur()[0] != 'RPAREN':
                raise ParseError("Expected )")
            consume()
            return node
        raise ParseError(f"Unexpected token: {t}")

    result = parse_expr()
    if cur()[0] != 'END':
        raise ParseError("Extra tokens")
    return result

def evaluate(node):
    if node[0] == 'num':
        return node[1]
    if node[0] == 'binop':
        _, op, left, right = node
        l, r = evaluate(left), evaluate(right)
        if op == '+': return l + r
        if op == '-': return l - r
        if op == '*': return l * r
        if op == '/':
            if r == 0: raise ZeroDivisionError()
            return l / r
    if node[0] == 'unary':
        _, _, operand = node
        return -evaluate(operand)
    raise ValueError("Unknown node")

def tree_to_str(node):
    if node[0] == 'num':
        v = node[1]
        return str(int(v)) if v.is_integer() else f"{v:.10f}".rstrip('0').rstrip('.')
    if node[0] == 'binop':
        _, op, l, r = node
        return f"({op} {tree_to_str(l)} {tree_to_str(r)})"
    if node[0] == 'unary':
        _, _, opd = node
        return f"(neg {tree_to_str(opd)})"

def tokens_to_str(tokens):
    parts = []
    for typ, val in tokens:
        if typ == 'END':
            parts.append("[END]")
        elif typ in ('LPAREN', 'RPAREN'):
            parts.append(f"[{typ}:]")
        else:
            parts.append(f"[{typ}:{val}]")
    return " ".join(parts)

def result_to_str(v):
    return str(int(v)) if v.is_integer() else f"{v:.4f}".rstrip('0').rstrip('.')


def evaluate_file(input_path: str) -> List[Dict]:
    with open(input_path, 'r', encoding='utf-8') as f:
        lines = [ln.rstrip('\n') for ln in f if ln.strip() != '']

    results = []
    out_lines = []
    for line in lines:
        try:
            tokens = tokenize(line)
            tok_str = tokens_to_str(tokens)
            tree = parse(tokens)
            tree_str = tree_to_str(tree)
            val = evaluate(tree)
            res_str = result_to_str(val)
            results.append({"input": line, "tree": tree_str, "tokens": tok_str, "result": val})
        except Exception:
            results.append({"input": line, "tree": "ERROR", "tokens": "ERROR", "result": "ERROR"})
            tok_str = tree_str = res_str = "ERROR"

        out_lines.extend([
            f"Input: {line}",
            f"Tree: {tree_str if 'tree_str' in locals() else 'ERROR'}",
            f"Tokens: {tok_str if 'tok_str' in locals() else 'ERROR'}",
            f"Result: {res_str if 'res_str' in locals() else 'ERROR'}",
            ""
        ])

    out_path = os.path.join(os.path.dirname(input_path), "output.txt")
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(out_lines).rstrip() + "\n")
    return results

if __name__ == "__main__":
    import sys
    inp = sys.argv[1] if len(sys.argv) > 1 else "sample_input.txt"
    evaluate_file(inp)