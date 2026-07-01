"""
main.py
Program utama: menjalankan seluruh pipeline kompilasi untuk konstruksi FOR LOOP
  1. Analisis Leksikal   -> tokens
  2. Analisis Sintaksis  -> AST
  3. Analisis Semantik   -> validasi
  4. Generasi Kode (TAC) -> Three-Address Code
"""

from lexer import tokenize
from parser import parse
from semantic import check_semantics, SemanticError
from tac_generator import generate_tac


def run_pipeline(source_code: str, symbol_table: dict):
    print(f"SOURCE CODE:\n  {source_code}\n")

    # ---- Tahap 1: Leksikal ----
    print("=" * 50)
    print("TAHAP 1: ANALISIS LEKSIKAL (Tokenizing)")
    print("=" * 50)
    tokens = tokenize(source_code)
    for t in tokens:
        print(" ", t)

    # ---- Tahap 2: Sintaksis ----
    print("\n" + "=" * 50)
    print("TAHAP 2: ANALISIS SINTAKSIS (AST)")
    print("=" * 50)
    ast = parse(tokens)
    print(ast)

    # ---- Tahap 3: Semantik ----
    print("\n" + "=" * 50)
    print("TAHAP 3: ANALISIS SEMANTIK")
    print("=" * 50)
    try:
        check_semantics(ast, symbol_table)
        print("Status: VALID")
        print("Tabel simbol akhir:", symbol_table)
    except SemanticError as e:
        print("Status: ERROR ->", e)
        return

    # ---- Tahap 4: Generasi TAC ----
    print("\n" + "=" * 50)
    print("TAHAP 4: GENERASI THREE-ADDRESS CODE (TAC)")
    print("=" * 50)
    tac = generate_tac(ast)
    print(tac)


if __name__ == "__main__":
    source = "for ( i = 0 ; i < 5 ; i = i + 1 ) { sum = sum + i }"
    tabel_simbol = {'sum': 'int'}  # 'sum' dianggap sudah dideklarasikan sebelumnya

    run_pipeline(source, tabel_simbol)

    # ---- Contoh kasus GAGAL semantik (variabel belum dideklarasikan) ----
    print("\n\n" + "#" * 50)
    print("# CONTOH KASUS ERROR SEMANTIK")
    print("#" * 50)
    source_error = "for ( j = 0 ; j < 3 ; j = j + 1 ) { total = total + j }"
    run_pipeline(source_error, {})  # tabel simbol kosong -> 'total' belum dikenal
