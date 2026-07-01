"""
lexer.py
Tahap 1: Analisis Leksikal
Memecah source code (string) menjadi daftar token.
"""

import re

# Definisi pola token menggunakan regex.
# Urutan penting: pola yang lebih spesifik diletakkan lebih dulu.
TOKEN_SPEC = [
    ('FOR',      r'\bfor\b'),
    ('NUMBER',   r'\d+'),
    ('ID',       r'[A-Za-z_]\w*'),
    ('OP',       r'<=|>=|==|!=|<|>|=|\+|-|\*|/'),
    ('LPAREN',   r'\('),
    ('RPAREN',   r'\)'),
    ('LBRACE',   r'\{'),
    ('RBRACE',   r'\}'),
    ('SEMI',     r';'),
    ('SKIP',     r'[ \t\n]+'),
    ('MISMATCH', r'.'),   # karakter tak dikenal
]


class Token:
    def __init__(self, kind, value):
        self.kind = kind
        self.value = value

    def __repr__(self):
        return f"Token({self.kind}, {self.value!r})"


def tokenize(source_code: str):
    """Mengubah source code menjadi list objek Token."""
    tokens = []
    pattern = '|'.join(f'(?P<{name}>{regex})' for name, regex in TOKEN_SPEC)

    for match in re.finditer(pattern, source_code):
        kind = match.lastgroup
        value = match.group()

        if kind == 'SKIP':
            continue
        if kind == 'MISMATCH':
            raise SyntaxError(f"Karakter tidak dikenal: {value!r}")

        tokens.append(Token(kind, value))

    return tokens


if __name__ == "__main__":
    # Uji coba mandiri (bisa dijalankan langsung di PyCharm: klik kanan > Run)
    contoh = "for ( i = 0 ; i < 5 ; i = i + 1 ) { sum = sum + i }"
    for t in tokenize(contoh):
        print(t)
