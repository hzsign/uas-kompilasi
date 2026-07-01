# Tugas Proyek Akhir: Representasi Tahapan Kompilasi Irfan Nur Kholik

**Konstruksi yang dipilih:** Perulangan (`for` loop)

---

## 1. Pilihan Konstruksi

Konstruksi yang diimplementasikan adalah **`for` loop**, dengan bentuk umum:

```
for ( init ; kondisi ; update ) { statement }
```

Contoh konkret yang digunakan sebagai kasus uji:

```
for ( i = 0 ; i < 5 ; i = i + 1 ) { sum = sum + i }
```

`for` loop dipilih karena memiliki tiga komponen berbeda (inisialisasi, kondisi,
update) sekaligus badan perulangan, sehingga cukup representatif untuk
didemonstrasikan pada seluruh tahapan kompilasi — khususnya pada tahap
generasi TAC yang memerlukan dua label (`L_start` dan `L_end`) serta instruksi
lompatan (`goto`) untuk membentuk struktur loop.

---

## 2. Pattern / Grammar (BNF)

```text
<for_stmt>   ::= "for" "(" <init> ";" <condition> ";" <update> ")"
                 "{" <statement> "}"

<init>       ::= <identifier> "=" <number>

<condition>  ::= <identifier> <relop> <number>

<update>     ::= <identifier> "=" <identifier> "+" <number>

<statement>  ::= <identifier> "=" <expression>

<expression> ::= <identifier> "+" <identifier>
               | <identifier>

<relop>      ::= "<" | ">" | "<=" | ">=" | "==" | "!="

<identifier> ::= letter { letter | digit }

<number>     ::= digit { digit }
```

Grammar ini sengaja dibuat sederhana (hanya mendukung satu statement di dalam
badan loop, dan ekspresi maksimal satu operasi `+`) agar mudah diimplementasikan
sebagai *recursive-descent parser*, namun tetap mencakup seluruh elemen wajib
dari sebuah `for` loop.

---

## 3. Struktur Program

Program dipecah menjadi 5 file agar setiap tahap kompilasi terpisah jelas:

| File | Tahap | Fungsi Utama |
|---|---|---|
| `lexer.py` | Leksikal | `tokenize(source_code)` |
| `parser.py` | Sintaksis | `parse(tokens)` → menghasilkan `ForNode` (AST) |
| `semantic.py` | Semantik | `check_semantics(ast, symbol_table)` |
| `tac_generator.py` | Generasi Kode | `generate_tac(ast)` |
| `main.py` | Orkestrasi | Menjalankan keempat tahap secara berurutan |

### 3.1 Tahap Leksikal (`lexer.py`)

Menggunakan modul `re` (regular expression) Python. Setiap jenis token
(`FOR`, `ID`, `NUMBER`, `OP`, `LPAREN`, `RPAREN`, `LBRACE`, `RBRACE`, `SEMI`)
didefinisikan sebagai pola regex, kemudian digabung menjadi satu pola besar
menggunakan *named groups*. Fungsi `tokenize()` melakukan iterasi
`re.finditer()` terhadap source code dan mengembalikan daftar objek `Token`.

Spasi/tab/baris baru (`SKIP`) diabaikan, dan karakter yang tidak dikenal akan
memicu `SyntaxError`.

**Contoh output** untuk `for ( i = 0 ; i < 5 ; i = i + 1 ) { sum = sum + i }`:

```
Token(FOR, 'for')
Token(LPAREN, '(')
Token(ID, 'i')
Token(OP, '=')
Token(NUMBER, '0')
Token(SEMI, ';')
...
```

### 3.2 Tahap Sintaksis (`parser.py`)

Diimplementasikan sebagai **recursive-descent parser**. Class `Parser`
menyimpan daftar token dan posisi pembacaan saat ini (`self.pos`), dengan
method utama:

- `parse_for()` — mengikuti aturan `<for_stmt>`, memanggil `parse_assign()`
  dan `parse_condition()` sesuai urutan grammar.
- `parse_assign()` — mengikuti aturan `<init>`, `<update>`, dan `<statement>`
  (ketiganya berbentuk `identifier = expression`).
- `parse_condition()` — mengikuti aturan `<condition>`.
- `expect(kind, value)` — validasi token saat ini sesuai yang diharapkan
  grammar; jika tidak cocok, akan melempar `SyntaxError`.

Hasil akhir tahap ini adalah objek `ForNode`, yang menyimpan empat komponen
sebagai node terpisah: `init`, `condition`, `update`, `body` — inilah AST
(*Abstract Syntax Tree*) sederhana yang diminta pada tugas.

### 3.3 Tahap Semantik (`semantic.py`)

Melakukan dua jenis pengecekan dasar terhadap AST:

1. **Keberadaan variabel** — variabel yang muncul di sisi kanan ekspresi
   (`condition`, `update`, `body`) harus sudah tercatat di *tabel simbol*
   (`symbol_table`, berupa `dict`) atau baru dideklarasikan lewat `init`.
   Jika tidak, akan dilempar `SemanticError`.
2. **Validasi tipe/nilai** — nilai pada `init` dan `condition` harus berupa
   angka (`str.isdigit()`), memastikan tidak ada pencampuran tipe yang tidak
   valid pada bagian tersebut.

Variabel counter (`i`) otomatis ditambahkan ke tabel simbol begitu ditemukan
pada `init`, mensimulasikan proses deklarasi implisit.

### 3.4 Tahap Generasi Kode / TAC (`tac_generator.py`)

AST hasil parsing diterjemahkan menjadi *Three-Address Code* mengikuti pola
standar penerjemahan loop pada teknik kompilasi:

```
<init>
L_start:
    ifFalse <condition> goto L_end
    <body>
    <update>
    goto L_start
L_end:
```

Label (`L1`, `L2`, dst.) dibangkitkan secara dinamis melalui
`TACGenerator.new_label()` agar tidak terjadi tabrakan nama jika program
diperluas untuk menangani banyak loop sekaligus.

---

## 4. Contoh Eksekusi Program

### Input

```
for ( i = 0 ; i < 5 ; i = i + 1 ) { sum = sum + i }
```

### Output Tahap 1 — Token

```
Token(FOR, 'for')
Token(LPAREN, '(')
Token(ID, 'i')
Token(OP, '=')
Token(NUMBER, '0')
Token(SEMI, ';')
Token(ID, 'i')
Token(OP, '<')
Token(NUMBER, '5')
Token(SEMI, ';')
Token(ID, 'i')
Token(OP, '=')
Token(ID, 'i')
Token(OP, '+')
Token(NUMBER, '1')
Token(RPAREN, ')')
Token(LBRACE, '{')
Token(ID, 'sum')
Token(OP, '=')
Token(ID, 'sum')
Token(OP, '+')
Token(ID, 'i')
Token(RBRACE, '}')
```

### Output Tahap 2 — AST

```
ForNode(
  init=Assign(i = 0),
  condition=Condition(i < 5),
  update=Assign(i = i + 1),
  body=Assign(sum = sum + i)
)
```

### Output Tahap 3 — Semantik

```
Status: VALID
Tabel simbol akhir: {'sum': 'int', 'i': 'int'}
```

### Output Tahap 4 — Three-Address Code

```
i = 0
L1:
ifFalse i < 5 goto L2
sum = sum + i
i = i + 1
goto L1
L2:
```

### Contoh Kasus Gagal (Uji Error Semantik)

Input `for ( j = 0 ; j < 3 ; j = j + 1 ) { total = total + j }` dijalankan
dengan tabel simbol **kosong** (variabel `total` belum pernah dideklarasikan),
menghasilkan:

```
Status: ERROR -> Variabel 'total' belum dideklarasikan sebelum dipakai.
```

Ini membuktikan tahap semantik benar-benar melakukan validasi, bukan sekadar
meneruskan data begitu saja ke tahap berikutnya.

---

## 5. Cara Menjalankan Program

1. Buka folder project di **PyCharm**.
2. Pastikan seluruh file (`lexer.py`, `parser.py`, `semantic.py`,
   `tac_generator.py`, `main.py`) berada dalam satu folder.
3. Klik kanan pada `main.py` → **Run 'main'**.
4. Output seluruh tahap (leksikal → sintaksis → semantik → TAC) akan tercetak
   berurutan di jendela **Run**.

Setiap file (`lexer.py`, `parser.py`, `semantic.py`, `tac_generator.py`) juga
dapat dijalankan secara mandiri (masing-masing memiliki blok
`if __name__ == "__main__":`) untuk menguji tahap tersebut secara terpisah.

---

## 6. Kesimpulan

Program ini berhasil mensimulasikan keempat tahap utama kompilasi
(leksikal, sintaksis, semantik, generasi kode antara) untuk konstruksi
`for` loop. Pemisahan tiap tahap ke dalam modul yang berbeda mencerminkan
arsitektur kompiler yang sesungguhnya, di mana setiap tahap memiliki
tanggung jawab dan struktur data (token → AST → tabel simbol tervalidasi →
TAC) yang mengalir secara berurutan dari satu tahap ke tahap berikutnya.
