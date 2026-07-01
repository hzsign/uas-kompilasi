"""
tac_generator.py
Tahap 4: Generasi Kode Antara (Three-Address Code / TAC)
Mengubah AST for-loop menjadi urutan instruksi TAC dengan label.

Pola TAC standar untuk for-loop:

    <init>
L_start:
    ifFalse <condition> goto L_end
    <body>
    <update>
    goto L_start
L_end:
"""

from parser import ForNode


class TACGenerator:
    def __init__(self):
        self.label_counter = 1

    def new_label(self):
        label = f"L{self.label_counter}"
        self.label_counter += 1
        return label

    def generate(self, node: ForNode) -> str:
        L_start = self.new_label()
        L_end = self.new_label()

        lines = []
        # 1. Inisialisasi
        lines.append(f"{node.init.var} = {node.init.expr}")

        # 2. Label awal loop
        lines.append(f"{L_start}:")

        # 3. Uji kondisi (dibalik / negasi -> lompat ke akhir jika salah)
        cond = node.condition
        lines.append(f"ifFalse {cond.left} {cond.op} {cond.right} goto {L_end}")

        # 4. Badan loop
        lines.append(f"{node.body.var} = {node.body.expr}")

        # 5. Update
        lines.append(f"{node.update.var} = {node.update.expr}")

        # 6. Kembali ke awal loop
        lines.append(f"goto {L_start}")

        # 7. Label akhir loop
        lines.append(f"{L_end}:")

        return "\n".join(lines)


def generate_tac(node: ForNode) -> str:
    return TACGenerator().generate(node)


if __name__ == "__main__":
    from lexer import tokenize
    from parser import parse

    contoh = "for ( i = 0 ; i < 5 ; i = i + 1 ) { sum = sum + i }"
    ast = parse(tokenize(contoh))
    print(generate_tac(ast))
