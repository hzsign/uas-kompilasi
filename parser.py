"""
parser.py
Tahap 2: Analisis Sintaksis
Membentuk Abstract Syntax Tree (AST) sederhana dari daftar token,
sesuai grammar (BNF):

    <for_stmt>   ::= "for" "(" <init> ";" <condition> ";" <update> ")"
                     "{" <statement> "}"
    <init>       ::= <identifier> "=" <number>
    <condition>  ::= <identifier> <relop> <number>
    <update>     ::= <identifier> "=" <identifier> "+" <number>
    <statement>  ::= <identifier> "=" <expression>
    <expression> ::= <identifier> "+" <identifier>
"""

from lexer import Token


# ----- Node-node AST -----
class AssignNode:
    """Merepresentasikan statement:  var = expr """
    def __init__(self, var, expr):
        self.var = var
        self.expr = expr

    def __repr__(self):
        return f"Assign({self.var} = {self.expr})"


class ConditionNode:
    """Merepresentasikan kondisi:  left op right """
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

    def __repr__(self):
        return f"Condition({self.left} {self.op} {self.right})"


class ForNode:
    """Merepresentasikan keseluruhan struktur for-loop."""
    def __init__(self, init, condition, update, body):
        self.init = init            # AssignNode
        self.condition = condition  # ConditionNode
        self.update = update        # AssignNode
        self.body = body            # AssignNode (statement di dalam {})

    def __repr__(self):
        return (f"ForNode(\n"
                f"  init={self.init},\n"
                f"  condition={self.condition},\n"
                f"  update={self.update},\n"
                f"  body={self.body}\n)")


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        tok = self.current()
        self.pos += 1
        return tok

    def expect(self, kind, value=None):
        tok = self.current()
        if tok is None or tok.kind != kind or (value is not None and tok.value != value):
            raise SyntaxError(f"Diharapkan token {kind} {value or ''}, "
                               f"tapi ditemukan {tok}")
        return self.advance()

    # --- aturan grammar ---
    def parse_assign(self):
        """<identifier> = <expression>"""
        var = self.expect('ID').value
        self.expect('OP', '=')
        # expression bisa: angka, identifier, atau identifier + identifier/angka
        left = self.advance()
        if self.current() is not None and self.current().kind == 'OP' and self.current().value == '+':
            self.advance()  # konsumsi '+'
            right = self.advance()
            expr = f"{left.value} + {right.value}"
        else:
            expr = left.value
        return AssignNode(var, expr)

    def parse_condition(self):
        """<identifier> <relop> <number>"""
        left = self.expect('ID').value
        op = self.expect('OP').value
        right_tok = self.advance()
        return ConditionNode(left, op, right_tok.value)

    def parse_for(self):
        self.expect('FOR')
        self.expect('LPAREN')

        init = self.parse_assign()
        self.expect('SEMI')

        condition = self.parse_condition()
        self.expect('SEMI')

        update = self.parse_assign()
        self.expect('RPAREN')

        self.expect('LBRACE')
        body = self.parse_assign()
        self.expect('RBRACE')

        return ForNode(init, condition, update, body)


def parse(tokens):
    parser = Parser(tokens)
    return parser.parse_for()


if __name__ == "__main__":
    from lexer import tokenize
    contoh = "for ( i = 0 ; i < 5 ; i = i + 1 ) { sum = sum + i }"
    ast = parse(tokenize(contoh))
    print(ast)
