"""
semantic.py
Tahap 3: Analisis Semantik
Melakukan pengecekan dasar:
  1. Variabel yang dipakai harus sudah "dideklarasikan" (ada di tabel simbol)
     atau baru dideklarasikan lewat init for-loop.
  2. Tipe data yang dibandingkan/dioperasikan harus konsisten (di sini: numerik).
"""

from parser import ForNode


class SemanticError(Exception):
    pass


def _is_number(token_value: str) -> bool:
    return token_value.isdigit()


def check_semantics(node: ForNode, symbol_table: dict):
    """
    symbol_table: dict {nama_variabel: tipe}, mis. {'sum': 'int'}
    Variabel loop counter (mis. 'i') akan otomatis ditambahkan dari init.
    """

    # 1. Proses init -> mendeklarasikan variabel loop counter
    var_init = node.init.var
    symbol_table[var_init] = 'int'  # diasumsikan int karena nilainya angka

    if not _is_number(node.init.expr):
        raise SemanticError(f"Nilai inisialisasi '{node.init.expr}' bukan angka.")

    # 2. Cek kondisi: variabel kiri harus sudah ada di tabel simbol
    cond = node.condition
    if cond.left not in symbol_table:
        raise SemanticError(f"Variabel '{cond.left}' belum dideklarasikan.")
    if not _is_number(cond.right):
        raise SemanticError(f"Nilai pembanding '{cond.right}' bukan angka.")

    # 3. Cek update: variabel harus sudah dikenal
    if node.update.var not in symbol_table:
        raise SemanticError(f"Variabel '{node.update.var}' belum dideklarasikan.")

    # 4. Cek body: variabel yang ditulis (var) boleh baru,
    #    tapi variabel yang dibaca di sisi kanan (expr) harus sudah ada.
    body = node.body
    for token in body.expr.split():
        if token == '+':
            continue
        if not _is_number(token) and token not in symbol_table:
            raise SemanticError(f"Variabel '{token}' belum dideklarasikan sebelum dipakai.")

    # Jika variabel hasil body belum ada di tabel, daftarkan (deklarasi implisit)
    symbol_table[body.var] = symbol_table.get(body.var, 'int')

    return True  # lolos semua pengecekan


if __name__ == "__main__":
    from lexer import tokenize
    from parser import parse

    contoh = "for ( i = 0 ; i < 5 ; i = i + 1 ) { sum = sum + i }"
    ast = parse(tokenize(contoh))

    tabel_simbol = {'sum': 'int'}  # anggap 'sum' sudah dideklarasikan sebelumnya
    check_semantics(ast, tabel_simbol)
    print("Semantik valid. Tabel simbol akhir:", tabel_simbol)
