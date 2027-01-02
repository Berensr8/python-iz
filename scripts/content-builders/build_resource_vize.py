"""Builds content/resources/vize-pekistirme.json: a midterm review built from the student's course files
(Kodlar.pdf output-prediction examples, the "Koşullar" practice sheet with the Matrix question, the string
workshop task, the 1 December "kampüs radyosu" practice, the TF-IDF task; merged.pdf is summarised and
points to the "Mantık Akışları" resource).

Three parts: remember (short summaries with runnable demos), predict (output questions with step-by-step
answers) and write (tasks checked by tests). Every output, answer and expected test output is computed
here by running the code with CPython; the content verifier runs the same code in the browser's Python.

Run: PYTHONIOENCODING=utf-8 python scripts/content-builders/build_resource_vize.py
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "content" / "resources"


def c(text):
    return text.strip("\n")


def run(code, stdin=""):
    with tempfile.TemporaryDirectory(prefix="iz-vize-") as folder:
        Path(folder, "cozum.py").write_text(code, encoding="utf-8")
        result = subprocess.run([sys.executable, "cozum.py"], cwd=folder, input=stdin, capture_output=True, text=True,
                                encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=60)
    return result.returncode == 0, result.stdout.rstrip("\n"), result.stderr


def ok_run(code, stdin=""):
    ok, out, err = run(code, stdin)
    if not ok:
        raise SystemExit(f"Kod hata verdi:\n{code}\n{err}")
    return out


PARTS = []
ROTATE = [0]


def part(id, title, summary):
    PARTS.append({"id": id, "title": title, "summary": summary, "cards": []})


def rotate(options, answer):
    assert answer in options and len(set(options)) == len(options), (answer, options)
    shift = ROTATE[0] % len(options)
    ROTATE[0] += 1
    return options[-shift:] + options[:-shift] if shift else options


def predict(prompt, code, wrong, steps, explanation):
    """Output question: the answer is whatever the code really prints."""
    code = c(code)
    answer = ok_run(code)
    options = rotate([answer] + wrong, answer)
    return {"prompt": prompt, "code": code, "options": options, "answer": answer, "explanation": explanation, "steps": steps}


def choice(prompt, answer, wrong, explanation, steps=None, code=None):
    item = {"prompt": prompt, "options": rotate([answer] + wrong, answer), "answer": answer, "explanation": explanation}
    if code:
        item["code"] = c(code)
    if steps:
        item["steps"] = steps
    return item


def task(**fields):
    for key in ("starterCode", "solution"):
        fields[key] = c(fields[key])
    tests = []
    for label, stdin in fields.pop("cases"):
        tests.append({"label": label, "stdin": stdin, "expectedOutput": ok_run(fields["solution"], stdin)})
    fields["tests"] = tests
    fields["exampleInput"] = tests[0]["stdin"]
    fields["exampleOutput"] = tests[0]["expectedOutput"]
    fields.setdefault("moduleId", 0)
    fields.setdefault("sectionId", "vize")
    starter_results = [run(fields["starterCode"], t["stdin"]) for t in tests]
    assert any(not ok or out != t["expectedOutput"] for (ok, out, _), t in zip(starter_results, tests)), f"{fields['id']}: başlangıç kodu bütün testleri geçiyor"
    return fields


def card(**fields):
    if "code" in fields:
        fields["code"] = c(fields["code"])
        fields["output"] = ok_run(fields["code"])
    PARTS[-1]["cards"].append(fields)


# ===================================================================== 1. Hatırla
part("hatirla", "1 · Hatırla: kaynaklardaki önemli noktalar",
     "Her kartta o konunun sınavda karşına çıkacak kuralları, kısa bir çalıştırılabilir örnek ve sık yapılan hatalar var. Örneği çalıştırmadan önce çıktıyı tahmin et.")

card(id="kosullar", slides="Koşullar 1–5 · Kodlar 12–13", title="Koşullar: if, elif, else", tag="Koşul",
     bullets=[
         "if koşulu True ise bloğu çalışır; değilse sıradaki elif denenir; hiçbiri tutmazsa else çalışır. İlk doğru koşulun bloğu çalışır, gerisine bakılmaz.",
         "Blok, 4 boşluk girintiyle belirlenir. Girintisiz satır bloğun dışındadır ve her durumda çalışır (gökyüzü sorusundaki imza gibi).",
         "= atama, == karşılaştırma. Karşılaştırmanın sonucu True ya da False'tur.",
         "Sınır değerlere dikkat: yas >= 18 için 18 dahildir, yas > 18 için değildir.",
         "input() her zaman metin döndürür; sayıyla karşılaştırmadan önce int() ya da float() ile çevir. Metin karşılaştırması büyük/küçük harfe duyarlıdır: \"print\" ile \"Print\" eşit değildir.",
         "İç içe if: içteki koşul yalnızca dıştaki doğruysa denenir (Kodlar 12).",
     ],
     code=r'''
yas = 18
if yas >= 18:
    print("18 ve üstü")      # 18 dahil
else:
    print("18'den küçük")

sayi = 0
if sayi > 0:
    print("pozitif")
elif sayi < 0:
    print("negatif")
else:
    print("sıfır")

cevap = "Print"
print(cevap == "print", cevap.lower() == "print")
print("imza: her durumda çalışır")
''',
     takeaway="Bir koşul zincirini okurken hangi dalın çalışacağını sırayla dene: ilk True olan kazanır.")

card(id="mantik", slides="Koşullar · Kodlar 14, 15, 17 · Matrix", title="Mantık: and, or, not, öncelik ve bool()", tag="Mantık",
     bullets=[
         "and: ikisi de True olmalı. or: en az biri True yeter. not: tersine çevirir.",
         "Öncelik: önce karşılaştırmalar (<, ==, != ...), sonra not, sonra and, en son or. a or b and c, a or (b and c) demektir.",
         "De Morgan: not (a and b) = (not a) or (not b); not (a or b) = (not a) and (not b).",
         "\"5\" == 5 False'tur: biri metin, biri sayı. Matrix sorusundaki anahtar == 1 satırı bu yüzden False verir.",
         "bool() boş olmayan her metne True der: bool(\"False\") ve bool(\"0\") True'dur, yalnızca bool(\"\") False'tur. 0, 0.0, boş liste ve None da False sayılır.",
     ],
     code=r'''
x = 7
print(x > 5 and x < 10 or x == 0)    # (x>5 and x<10) or x==0
print(not x < 3 and x != 7)          # (not (x<3)) and (x != 7)
a, b = True, False
print(not (a and b) == ((not a) or (not b)))
print(bool("False"), bool(""), bool("0"), bool(0), bool([]))
print("5" == 5, int("5") == 5)
''',
     takeaway="Karmaşık bir koşulu okurken önce parantezleri kendin yerleştir: karşılaştırmalar → not → and → or.")

card(id="print", slides="Matrix · Kodlar 12", title="print: sep, end ve f-string", tag="Çıktı",
     bullets=[
         "print(a, b, c) değerlerin arasına varsayılan olarak bir boşluk koyar; sep= bunu değiştirir: sep=\"\" hiç boşluk koymaz, sep=\"::\" araya :: koyar.",
         "print her çağrının sonunda satır atlar; end=\"\" satır atlamayı engeller, sonraki print aynı satıra yazar.",
         "f-string: f\"{age}:{status}\" süslü parantezlerin içindeki değeri metne koyar.",
     ],
     code=r'''
print("MATRIX", "KAPI", sep="::")
print(True, False, sep=" -> ")
print("1", "0", "1", sep="")
print("0", end="")
print("1", end="")
print("0")
age, status = 20, "license"
print(f"{age}:{status}")
''',
     takeaway="end=\"\" kullanılan satırlardan sonra gelen ilk normal print, aynı satırı tamamlar.")

card(id="sayilar", slides="Kodlar 11, 16 · Koşullar 2, 6", title="Sayılar, dönüşümler ve kısayol operatörleri", tag="Sayı",
     bullets=[
         "/ her zaman float verir (10 / 2 = 5.0), // tam bölme yapar, % kalanı verir. n % 2 == 0 çift sayı testidir.",
         "a += 3, a = a + 3 demektir; %=, *=, -= aynı mantıkla çalışır.",
         "Metin ile * tekrar eder: \"5\" * 2 = \"55\", ama int(\"5\") * 2 = 10. \"*\" + \"*\" birleştirir.",
         "int() tam sayıya, float() ondalıklı sayıya, str() metne çevirir.",
     ],
     code=r'''
a = 10
a %= 4      # 2
a += 3      # 5
a *= 2      # 10
print(a)
print(7 // 2, 7 % 2, 7 / 2)
raw = "5"
print(raw * 2, int(raw) * 2)
print("*" + "*" == "**", "*" * 3 == "***")
''',
     takeaway="Bir değişkenin türünü hep aklında tut: aynı * işareti metinde tekrar, sayıda çarpma yapar.")

card(id="metinler", slides="String görevi · Kodlar 03", title="Metinler: tırnaklar, indeks, len, in, split ve join", tag="Metin",
     bullets=[
         "Tek ya da çift tırnak kullanılabilir. İçinde çift tırnak olan metni tek tırnakla yaz: 'Koordinatör: \"Yerler sınırlıdır.\"'",
         "Üç tırnak (\"\"\" ya da ''') birden çok satırlı metin yazar; satır sonları (\\n) da karakter sayılır.",
         "metin[0] ilk, metin[-1] son karakter. len() karakter sayısını verir (boşluk dahil).",
         "\"PYTHON26\" in duyuru parça arar; not in tersini sorar. Büyük/küçük harfe duyarlıdır.",
         "for harf in metin: her karakteri sırayla verir.",
         "split() metni boşluklardan listeye böler; \"-\".join(liste) listeyi aralarına - koyarak birleştirir.",
     ],
     code=r'''
etkinlik = "Python Atölyesi"
print(etkinlik[0], etkinlik[-1], len(etkinlik))
slogan = """Merak et.
Kodla."""
print(len(slogan))
print("Atölye" in etkinlik, "iptal" not in etkinlik)
words = "AI changes code".split()
print(words, "-".join(words[::-1]))
for harf in "PY":
    print(harf)
''',
     takeaway="split metni listeye, join listeyi metne çevirir; ikisi birbirinin tersidir.")

card(id="listeler", slides="Kodlar 01, 02, 05, 06 · Radyo 2", title="Listeler, dilimleme ve demetler", tag="Liste",
     bullets=[
         "a + b iki listeyi birleştirir, c * 2 listeyi iki kez tekrarlar, 2 in c eleman arar.",
         "Dilim [başla:bitir:adım]: bitir dahil değildir. [1:8:2] → 1, 3, 5, 7. [-3:] son üç eleman. [::-1] ters çevirir. [::-3] sondan başlayıp üçer atlar.",
         "append sona ekler, pop(i) i. elemanı çıkarıp döndürür (pop() son elemanı), sort() yerinde sıralar, reverse() yerinde ters çevirir, clear() boşaltır. Bu metotlar listeyi değiştirir ve None döndürür.",
         "Liste değiştirilebilir: vals[1] = 5. Demet (tuple) değiştirilemez ama indekslenebilir: coords[0].",
         "for kod, dakika in [(\"H\", 3), (\"M\", 4)]: her demeti iki değişkene açar.",
     ],
     code=r'''
c = [1, 2, 3] + [4, 5]
print(2 in c, c * 2)
numbers = list(range(10))
print(numbers[1:8:2], numbers[-3:], numbers[::-3])
x = [3, 1, 4]
x.append(2)
y = x.pop(1)
x.sort()
print(y, x)
kuyruk = ["H", "M", "K"]
print(kuyruk.pop(0), kuyruk, kuyruk[-2:])
for kod, dakika in [("H", 3), ("M", 4)]:
    print(kod, dakika)
''',
     takeaway="pop(1) değerine göre değil konumuna göre çıkarır: [3, 1, 4, 2] listesinde 1. konumdaki 1'i.")

card(id="donguler", slides="Kodlar 04, 08–10, 18–20 · Radyo 1", title="Döngüler: for, range, enumerate, while, break, continue", tag="Döngü",
     bullets=[
         "range(2, 10) 2'den 9'a kadar üretir (10 dahil değil). range(3) → 0, 1, 2.",
         "enumerate(liste) her adımda (indeks, eleman) verir; indeks 0'dan başlar. Dilimle birlikte kullanınca indeks dilimin kendi sırasıdır (Kodlar 18).",
         "continue o turun kalanını atlar ve sıradaki tura geçer; break döngüden tamamen çıkar.",
         "while koşul doğru olduğu sürece döner; koşulu değiştiren bir satır yoksa sonsuza gider.",
         "Biriktirici (accumulator): döngüden önce toplam = 0, döngüde toplam += ..., döngüden sonra yazdır.",
         "İç içe döngüde iç döngü, dış döngünün her turunda baştan sona çalışır.",
     ],
     code=r'''
result = []
for i in range(2, 10):
    if i == 5:
        continue
    if i == 8:
        break
    result.append(i)
print(result)
for i, n in enumerate([10, 20, 30][1:]):
    print(i, n)
power, steps = 1, 0
while power <= 27:
    power *= 2
    steps += 1
print(power, steps)
''',
     takeaway="Döngülü bir çıktıyı tahmin ederken her tur için bir satır yaz: değişkenlerin o turdaki değerleri.")

card(id="fonksiyonlar", slides="Kodlar 07 · Radyo 3", title="Fonksiyonlar: def, return, varsayılan argüman", tag="Fonksiyon",
     bullets=[
         "return değeri çağırana geri verir ve fonksiyonu bitirir; print yalnızca ekrana yazar. print eden ama return etmeyen fonksiyon None döndürür.",
         "Varsayılan argüman: def greet(name, greeting=\"Hello\") çağrıda ikinci değer verilmezse \"Hello\" kullanılır.",
         "Arama fonksiyonlarında 'bulunamadı' sonucu (return None) döngünün DIŞINDA olmalı; döngünün içinde olursa ilk eleman eşleşmediğinde hemen None döner (radyo uygulaması, 3. adım).",
         "Bir fonksiyon birden çok değeri demet olarak döndürebilir: return secilen, kalan.",
     ],
     code=r'''
def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

print(greet("Ada"))
print(greet("Linus", "Hi"))

arsiv = [("J", 1), ("H", 3), ("B", 5)]

def sure_bul_hatali(kod):
    for kayit_kodu, dakika in arsiv:
        if kayit_kodu == kod:
            return dakika
        return None          # döngünün içinde: yalnızca ilk kayda bakar

def sure_bul(kod):
    for kayit_kodu, dakika in arsiv:
        if kayit_kodu == kod:
            return dakika
    return None              # bütün arşiv tarandıktan sonra

print(sure_bul_hatali("B"), sure_bul("B"), sure_bul("X"))
''',
     takeaway="Bir return satırının girintisi, fonksiyonun ne zaman biteceğini belirler.")

card(id="mantik-akislari", slides="merged.pdf", title="Mantık Akışları'ndan hatırlanacaklar", tag="Akıl yürütme",
     summary="merged.pdf 'Ders kaynakları' altında 'Mantık Akışları' olarak ayrıntılı duruyor. Sınav için özü:",
     bullets=[
         "Önce sözleşmeyi (ne girer, ne çıkar, sınırlarda ne olur) yaz, sonra kodu değerlendir.",
         "Kodu bozacak en kısa girdiyi (counterexample) ara: boş liste, tek eleman, eşitlik, sınır değeri.",
         "Sayaçların neyi saydığını bir cümleyle söyle; sıfırlanması gereken anı kontrol et.",
         "and/or önceliğini ve De Morgan'ı doğruluk tablosuyla doğrula.",
         "Dolaşırken listeyi değiştirme; yeni liste oluştur.",
     ],
     takeaway="Bir kodun 'çalışması' yetmez; hangi girdide yanlış verdiğini arayan sensin.")

# ===================================================================== 2. Çıktı tahmini
part("tahmin", "2 · Çıktı tahmini",
     "Kodlar.pdf'teki 20 örnek ve uygulama kâğıtlarındaki izleme soruları. Önce kâğıt üzerinde her satırı izle ve seçimini yap; doğru seçince adım adım çözüm açılır, yanlışta istersen açabilirsin.")

card(id="tahmin-listeler", slides="Kodlar 01–03, 05, 06", title="Listeler ve dilimleme", tag="Tahmin",
     checks=[
         predict("Listede arama, birleştirme ve tekrar. Çıktı ne olur?", r'''
a = [1, 2, 3]
b = [4, 5]
c = a + b
print(2 in c)
print(c * 2)
''', ["True\n[2, 4, 6, 8, 10]", "2\n[1, 2, 3, 4, 5, 1, 2, 3, 4, 5]", "True\n[[1, 2, 3, 4, 5], [1, 2, 3, 4, 5]]"],
                 ["c = a + b → [1, 2, 3, 4, 5]", "2 in c → True", "c * 2 → liste iki kez art arda: [1, 2, 3, 4, 5, 1, 2, 3, 4, 5]"],
                 "Listede * elemanları çarpmaz, listeyi tekrarlar."),
         predict("Adımlı dilimleme. Çıktı ne olur?", r'''
numbers = list(range(10))
print(numbers[1:8:2])
print(numbers[-3:])
print(numbers[::-3])
''', ["[1, 3, 5, 7, 9]\n[7, 8, 9]\n[9, 6, 3, 0]", "[1, 3, 5, 7]\n[8, 9]\n[9, 6, 3, 0]", "[1, 3, 5, 7]\n[7, 8, 9]\n[9, 6, 3]"],
                 ["numbers = [0, 1, ..., 9]", "[1:8:2] → 1'den başla, 8'e gelmeden ikişer: 1, 3, 5, 7", "[-3:] → son üç: 7, 8, 9", "[::-3] → sondan (9) başla, üçer geri: 9, 6, 3, 0"],
                 "Bitiş indeksi dahil değildir; negatif adım sondan başlar."),
         predict("split, join ve ters dilim. Çıktı ne olur?", r'''
text = "AI changes code"
words = text.split()
print(len(words))
print("-".join(words[::-1]))
''', ["15\ncode-changes-AI", "3\nedoc-segnahc-IA", "3\nAI-changes-code"],
                 ["split → ['AI', 'changes', 'code']", "len(words) → 3 (kelime sayısı, karakter değil)", "words[::-1] → ['code', 'changes', 'AI']", "'-'.join → code-changes-AI"],
                 "split sonrası len kelime sayar; [::-1] listeyi ters çevirir, kelimelerin harflerini değil."),
         predict("append, pop ve sort. Çıktı ne olur?", r'''
x = [3, 1, 4]
x.append(2)
y = x.pop(1)
x.sort()
print(y, x)
''', ["4 [1, 2, 3]", "1 [1, 2, 3, 4]", "3 [1, 2, 4]"],
                 ["append(2) → [3, 1, 4, 2]", "pop(1) → 1. konumdaki değer 1 çıkar: y = 1, x = [3, 4, 2]", "sort() → [2, 3, 4]"],
                 "pop(1) değeri 1 olan elemanı değil, 1. konumdakini çıkarır."),
         predict("Demet ve indeks ile liste değiştirme. Çıktı ne olur?", r'''
coords = (4, 5)
vals = [1, 2, 3]
vals[coords[0] - 3] = coords[1]
print(vals)
''', ["[1, 2, 5]", "[5, 2, 3]", "TypeError"],
                 ["coords[0] - 3 → 4 - 3 = 1", "coords[1] → 5", "vals[1] = 5 → [1, 5, 3]"],
                 "Demet değiştirilmiyor, yalnızca okunuyor; değişen liste."),
     ],
     takeaway="Dilimlerde önce başlangıcı, sonra adımı, en son 'bitiş dahil değil' kuralını uygula.")

card(id="tahmin-donguler", slides="Kodlar 04, 08–10, 18–20", title="Döngüler", tag="Tahmin",
     checks=[
         predict("enumerate ile indeks ve öğe. Çıktı ne olur?", r'''
fruits = ["apple", "banana", "orange"]
total = 0
for i, fruit in enumerate(fruits):
    total += i * len(fruit)
print(total)
''', ["17", "30", "6"],
                 ["i=0 → 0 × 5 = 0 → total = 0", "i=1 → 1 × 6 = 6 → total = 6", "i=2 → 2 × 6 = 12 → total = 18"],
                 "enumerate indeksi 0'dan başlar; ilk elemanın katkısı 0'dır."),
         predict("İç içe döngüler. Çıktı ne olur?", r'''
s = 0
for x in range(2):
    for y in range(3):
        s += x + y
print(s)
''', ["6", "3", "15"],
                 ["x=0: y = 0, 1, 2 → +0, +1, +2 → s = 3", "x=1, y=0 → +1 → s = 4", "x=1, y=1 → +2 → s = 6", "x=1, y=2 → +3 → s = 9"],
                 "İç döngü, dış döngünün her turunda baştan çalışır: 2 × 3 = 6 tur."),
         predict("continue ve break. Çıktı ne olur?", r'''
result = []
for i in range(2, 10):
    if i == 5:
        continue
    if i == 8:
        break
    result.append(i)
print(result)
''', ["[2, 3, 4, 6, 7, 8]", "[2, 3, 4]", "[2, 3, 4, 6, 7, 9]"],
                 ["2, 3, 4 → eklenir", "i = 5 → continue: append atlanır", "6, 7 → eklenir", "i = 8 → break: döngü biter, 8 eklenmez"],
                 "continue yalnızca o turu atlar, break döngüyü bitirir."),
         predict("while ile güç büyütme. Çıktı ne olur?", r'''
number = 27
power = 1
steps = 0
while power <= number:
    power *= 2
    steps += 1
print(power, steps)
''', ["16 4", "27 5", "32 6"],
                 ["1 → 2, steps = 1", "2 → 4, steps = 2", "4 → 8, steps = 3", "8 → 16, steps = 4", "16 → 32, steps = 5; 32 <= 27 yanlış, döngü biter"],
                 "Koşul turun başında denetlenir; son tur power'ı 27'nin üstüne çıkarır."),
         predict("Dilim, enumerate ve koşul. Çıktı ne olur?", r'''
nums = [1, 2, 3, 4, 5, 6]
out = []
for i, n in enumerate(nums[1::2]):
    if n % 2 == 0 and i < 2:
        out.append(n + i)
print(out)
''', ["[2, 4]", "[3, 6]", "[2, 5, 8]"],
                 ["nums[1::2] → [2, 4, 6]", "i=0, n=2 → 2 + 0 = 2 eklenir", "i=1, n=4 → 4 + 1 = 5 eklenir", "i=2, n=6 → i < 2 yanlış, eklenmez"],
                 "enumerate, dilimin kendi sırasını sayar: i, nums içindeki konum değil."),
         predict("Liste üzerinde karar akışı. Çıktı ne olur?", r'''
data = [3, 6, 1, 8, 4, 9]
acc = 0
for i, x in enumerate(data):
    if i % 2 == 0 and x < 5:
        acc += x
    elif x > 7:
        acc -= x
print(acc)
''', ["8", "-17", "0"],
                 ["i0, x3 → çift indeks ve < 5 → acc = 3", "i1, x6 → iki koşul da yanlış", "i2, x1 → acc = 4", "i3, x8 → elif: acc = -4", "i4, x4 → acc = 0", "i5, x9 → elif: acc = -9"],
                 "elif yalnızca if yanlışsa denenir."),
         predict("Final: hepsi birlikte. Çıktı ne olur?", r'''
values = [2, 5, 8, 3, 6]
result = []
for i, v in enumerate(values):
    if i == 3:
        continue
    if v % 2 == 0:
        result.append(v // 2)
    elif v > 4:
        result.append(v + i)
print(result[::-1])
''', ["[1, 6, 4, 3]", "[1, 4, 6, 3]", "[3, 4, 3, 6, 1]"],
                 ["i0, v2 → çift → 2 // 2 = 1", "i1, v5 → tek ve > 4 → 5 + 1 = 6", "i2, v8 → 4", "i3 → continue", "i4, v6 → 3", "result = [1, 6, 4, 3] → ters: [3, 4, 6, 1]"],
                 "Son satırdaki [::-1] listeyi ters çevirir."),
     ],
     takeaway="Her tur için i, değer ve biriktiricinin yeni değerini bir satıra yazmak, tahmin hatalarının çoğunu önler.")

card(id="tahmin-kosullar", slides="Kodlar 07, 11–17 · Koşullar 6–8", title="Fonksiyon, koşullar, mantık ve türler", tag="Tahmin",
     checks=[
         predict("Varsayılan argüman ve return. Çıktı ne olur?", r'''
def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

print(greet("Ada"))
print(greet("Linus", "Hi"))
''', ["Hello, Ada!\nHello, Linus!", "Ada, Hello!\nLinus, Hi!", "Hello, Ada!\nHi, Linus, Hi!"],
                 ["greet(\"Ada\") → greeting verilmedi, varsayılan \"Hello\" kullanılır", "return → \"Hello, Ada!\"", "greet(\"Linus\", \"Hi\") → greeting = \"Hi\" → \"Hi, Linus!\""],
                 "Çağrıda değer verilen parametre varsayılanı ezer."),
         predict("Metin mi sayı mı? Çıktı ne olur?", r'''
raw = "5"
n = int(raw)
print(raw * 2)
print(n * 2)
''', ["10\n10", "55\n55", "10\n55"],
                 ["raw * 2 → '5' iki kez → 55", "int(raw) → 5", "n * 2 → 10"],
                 "Metinde * tekrar, sayıda çarpma yapar."),
         predict("f-string ve iç içe koşul. Çıktı ne olur?", r'''
age = 20
has_license = False
if age > 18:
    if has_license:
        status = "drive"
    else:
        status = "license"
else:
    status = "young"
print(f"{age}:{status}")
''', ["20:drive", "20:young", "age:status"],
                 ["age > 18 → True: dıştaki if", "has_license → False: içteki else", "status = 'license'", "f-string → 20:license"],
                 "İç koşul yalnızca dış koşul doğruysa denenir."),
         predict("if, elif, else. Çıktı ne olur?", r'''
age = 68
if age < 18:
    status = "Young"
elif age >= 18 and age <= 65:
    status = "Adult"
else:
    status = "Old"
print(status)
''', ["Adult", "Young", "Hiçbir şey yazılmaz"],
                 ["68 < 18 → False", "68 >= 18 and 68 <= 65 → False", "else → status = 'Old'"],
                 "Hiçbir koşul tutmazsa else çalışır."),
         predict("De Morgan eşdeğerliği. Çıktı ne olur?", r'''
a = True
b = False
c = True
x = not (a and b) and c
y = ((not a) or (not b)) and c
print(x, y)
''', ["False True", "True False", "False False"],
                 ["a and b → False; not False → True; True and c → True", "not a → False, not b → True; False or True → True; True and c → True"],
                 "not (a and b) ile (not a) or (not b) her zaman aynıdır (De Morgan)."),
         predict("Mantıksal öncelik. Çıktı ne olur?", r'''
x = 7
print(x > 5 and x < 10 or x == 0)
print(not x < 3 and x != 7)
''', ["True\nTrue", "False\nFalse", "True\nTypeError"],
                 ["x > 5 and x < 10 → True; True or (x == 0) → True", "not (x < 3) → True; x != 7 → False; True and False → False"],
                 "not, karşılaştırmadan sonra uygulanır: not x < 3, not (x < 3) demektir."),
         predict("Kalan ve kısayol operatörleri. Çıktı ne olur?", r'''
a = 10
a %= 4
a += 3
a *= 2
print(a)
''', ["26", "2", "17"],
                 ["10 % 4 → 2", "2 + 3 → 5", "5 × 2 → 10"],
                 "a %= 4, a = a % 4 demektir."),
         predict("bool() dönüşümünün sürprizi. Çıktı ne olur?", r'''
a = bool("False")
b = bool("")
c = bool("0")
print(a, b, c)
''', ["False False False", "False False True", "True True True"],
                 ["'False' boş olmayan bir metin → True", "'' boş metin → False", "'0' boş olmayan bir metin → True"],
                 "bool() metnin içeriğine değil boş olup olmadığına bakar."),
         predict("Koşullar 6: her satırın çıktısı ne olur?", r'''
print(5 > 3)
print(4 == 7)
print("*" + "*" == "**")
print("*" * 3 == "***")
print("*-" == "-*")
print("5" == 5)
''', ["True\nFalse\nTrue\nTrue\nFalse\nTrue", "True\nFalse\nFalse\nTrue\nFalse\nFalse", "True\nFalse\nTrue\nFalse\nTrue\nFalse"],
                 ["5 > 3 → True; 4 == 7 → False", "'*' + '*' birleştirir → '**' → True", "'*' * 3 tekrar eder → '***' → True (farklı işlem, aynı sonuç)", "'*-' ile '-*' farklı sırada → False", "'5' metin, 5 sayı → False"],
                 "Metinlerde sıra önemlidir; farklı türler asla eşit değildir."),
         choice("Koşullar 7: şekil sorusunda 4 > 2 iken altı print satırından kaçı çalışır?", "3", ["6", "0", "4"],
                "4 > 2 True olduğu için yalnızca if bloğundaki üç print çalışır; else bloğu atlanır. 'Altı satırın tamamı yürütülür' yargısı yanlıştır. Karşılaştırmayı 4 < 2 yapmak şekli ters çevirir."),
         predict("Koşullar 8: uyanik = 8 == 9 iken robot nasıl görünür?", r'''
uyanik = 8 == 9
print("+-----+")
if uyanik:
    print("| O O |")
else:
    print("| - - |")
print("|  _  |")
print("+-----+")
''', ["+-----+\n| O O |\n|  _  |\n+-----+", "+-----+\n| O O |\n| - - |\n|  _  |\n+-----+", "False"],
                 ["8 == 9 → False, uyanik = False", "else bloğu çalışır: gözler kapalı | - - |", "Ağız ve kenarlar bloğun dışında, her durumda çizilir"],
                 "Bir karşılaştırmanın sonucu (True/False) değişkene atanabilir."),
     ],
     takeaway="Türü (metin mi, sayı mı, bool mu) ve önceliği doğru belirlersen çoğu mantık sorusu mekanik hale gelir.")

card(id="tahmin-radyo", slides="1 Aralık uygulaması · 1–2", title="Kampüs radyosu: izleme ve kuyruk", tag="Tahmin",
     summary="Uygulamanın ilk iki bölümü: yayın süresini adım adım izlemek ve kuyruk listesini düzenlemek.",
     checks=[
         predict("limit = 7 yerine limit = 6 yapılınca çıktı ne olur?", r'''
istekler = [("H", 3), ("M", 4), ("K", 2)]
limit = 6
kalan = limit
secilen = []

for kod, dakika in istekler:
    if dakika > kalan:
        print(f"{kod} SÜRE | kalan {kalan}")
        continue

    secilen.append(kod)
    kalan -= dakika
    print(f"{kod} KABUL | kalan {kalan}")

print("Yayın sırası:", " ".join(secilen))
''', ["H KABUL | kalan 3\nM KABUL | kalan -1\nK SÜRE | kalan -1\nYayın sırası: H M",
      "H KABUL | kalan 3\nM SÜRE | kalan 3\nYayın sırası: H",
      "H KABUL | kalan 6\nM KABUL | kalan 2\nK KABUL | kalan 0\nYayın sırası: H M K"],
                 ["H: 3 > 6 False → kabul, kalan 6 - 3 = 3", "M: 4 > 3 True → SÜRE yazılır, continue ile sıradaki isteğe geçilir", "K: 2 > 3 False → kabul, kalan 1", "Yayın sırası: H K, kalan 1 dakika"],
                 "continue döngüyü bitirmez: M sığmasa da K incelenir."),
         predict("Kuyruk düzenleme: dört boşluk doğru doldurulunca çıktı ne olur?", r'''
ilk_liste = "H M".split()
ikinci_liste = ["K", "J"]

kuyruk = ilk_liste + ikinci_liste
kuyruk[1] = "B"
kuyruk.append("S")
iptal_edilen = kuyruk.pop(0)

print("İptal:", iptal_edilen)
print("Kuyruk:", " ".join(kuyruk))
print("Son iki:", " ".join(kuyruk[-2:]))
''', ["İptal: H\nKuyruk: H B K J S\nSon iki: J S", "İptal: S\nKuyruk: H B K J\nSon iki: K J", "İptal: H\nKuyruk: B K J S\nSon iki: B K"],
                 ["kuyruk = ilk_liste + ikinci_liste → ['H', 'M', 'K', 'J']", "kuyruk[1] = 'B' → ['H', 'B', 'K', 'J']", "append('S') → ['H', 'B', 'K', 'J', 'S']", "pop(0) → 'H' çıkar: ['B', 'K', 'J', 'S']", "kuyruk[-2:] → ['J', 'S']"],
                 "Boşluklar: ilk_liste + ikinci_liste, append, pop, -2:"),
         predict("Aynı kuyruk ve prova listesi. Çıktı ne olur?", r'''
kuyruk = ["B", "K", "J", "S"]
print(kuyruk[::2], kuyruk[::-1])
prova = kuyruk * 2
prova.sort()
print(prova)
prova.reverse()
print(prova)
prova.clear()
print(prova, len(prova), len(kuyruk))
''', ["['B', 'J'] ['S', 'J', 'K', 'B']\n['B', 'B', 'J', 'J', 'K', 'K', 'S', 'S']\n['S', 'S', 'K', 'K', 'J', 'J', 'B', 'B']\n[] 0 0",
      "['B', 'K'] ['S', 'J', 'K', 'B']\n['B', 'J', 'K', 'S']\n['S', 'K', 'J', 'B']\n[] 0 4",
      "['K', 'S'] ['B', 'K', 'J', 'S']\n['B', 'B', 'J', 'J', 'K', 'K', 'S', 'S']\n['S', 'S', 'K', 'K', 'J', 'J', 'B', 'B']\n[] 0 4"],
                 ["kuyruk[::2] → 0. ve 2. elemanlar: ['B', 'J']", "kuyruk[::-1] → ters", "prova = kuyruk * 2 → yeni bir liste (8 eleman)", "sort ve reverse prova'yı yerinde değiştirir", "clear prova'yı boşaltır; kuyruk ayrı bir liste olduğu için 4 elemanlı kalır"],
                 "kuyruk * 2 yeni bir liste oluşturur; prova üzerindeki işlemler kuyruğu etkilemez, bu yüzden uzunluklar 0 ve 4."),
     ],
     takeaway="Sıralı bir kuyruğu izlerken her istekten önce ve sonra kalan süreyi yaz; continue ile break'in farkı tam burada görünür.")

card(id="tahmin-matrix", slides="Koşullar · Matrix (a, b, d)", title="Vize hazırlık: Matrix çıkış protokolü", tag="Tahmin",
     summary="Güvenlik kuralı: Neo uyanmışsa veya geçerli bir anahtarı varsa kapı açılabilir; ama bir ajan varsa kapı her durumda kilitli kalmalı. (c) şıkkı, yani kodu düzeltme, '3 · Kendin yaz' bölümünde.",
     checks=[
         predict("a) Terminal çıktısı ne olur?", r'''
uyanmis = True
ajan_var = True
anahtar = "1"

yetkili = anahtar == 1
cikis = uyanmis or yetkili and not ajan_var

print("MATRIX", "KAPI", sep="::")
print(yetkili, cikis, sep=" -> ")

if cikis:
    print("1", "0", "1", sep="")
    print("0", end="")
    if yetkili:
        print("1", end="")
    else:
        print("0", end="")
    print("0")
    print("1", "0", "1", sep="")
    print("KAPI ACIK")
else:
    print("111")
    print("111")
    print("111")
    print("KAPI KILITLI")
''', ["MATRIX::KAPI\nFalse -> False\n111\n111\n111\nKAPI KILITLI",
      "MATRIX::KAPI\nTrue -> True\n101\n010\n101\nKAPI ACIK",
      "MATRIX KAPI\nFalse -> True\n1 0 1\n0\n0\n0\n1 0 1\nKAPI ACIK"],
                 ["anahtar = '1' metin; '1' == 1 → False, yetkili = False",
                  "cikis = uyanmis or (yetkili and not ajan_var) → True or ... → True",
                  "sep='::' → MATRIX::KAPI; sep=' -> ' → False -> True",
                  "cikis True: 101; sonra '0' end='' ile satırda kalır, yetkili False → '0' end='', sonra '0' ve satır biter → 000",
                  "101 ve KAPI ACIK"],
                 "Ajan olduğu hâlde kapı açılıyor: and, or'dan önce bağlandığı için 'not ajan_var' yalnızca yetkili ile birleşiyor."),
         choice("b) 'Başlangıçta yetkili değişkeninin değeri True olur.'", "False", ["True"],
                "anahtar = \"1\" bir metin, 1 bir sayı; farklı türler eşit değildir, yetkili False olur."),
         choice("b) 'Python'da and, or işleminden önce değerlendirilir.'", "True", ["False"],
                "Öncelik: not, sonra and, en son or."),
         choice("b) 'end=\"\", ilgili print() çağrısının sonunda yeni satıra geçilmesini engeller.'", "True", ["False"],
                "end varsayılan olarak \\n'dir; \"\" yapınca satır atlanmaz."),
         choice("b) 'Mevcut programda ajan_var = True olduğunda cikis mutlaka False olur.'", "False", ["True"],
                "uyanmis True ise or'un sol tarafı zaten True'dur; ajan olsa da cikis True olur. Açık tam olarak bu."),
         predict("d) Düzeltmeden sonra (cikis = (uyanmis or yetkili) and not ajan_var) ve uyanmis = False, ajan_var = False, anahtar = 1 iken ekrana gelen 0–1 deseni ne olur?", r'''
uyanmis = False
ajan_var = False
anahtar = 1
yetkili = anahtar == 1
cikis = (uyanmis or yetkili) and not ajan_var
if cikis:
    print("1", "0", "1", sep="")
    print("0", end="")
    if yetkili:
        print("1", end="")
    else:
        print("0", end="")
    print("0")
    print("1", "0", "1", sep="")
''', ["101\n000\n101", "111\n111\n111", "101\n0\n1\n0\n101"],
                 ["anahtar = 1 sayı; 1 == 1 → yetkili = True", "cikis = (False or True) and not False → True", "Orta satır: '0' (end='') + '1' (yetkili True, end='') + '0' → 010"],
                 "Orta satır üç ayrı print'ten oluşur; end=\"\" ilk ikisini aynı satırda tutar."),
     ],
     takeaway="Sınavdaki bu tip sorularda üç şeye bak: türler (\"1\" mi 1 mi), öncelik (and önce) ve end/sep.")

# ===================================================================== 3. Kendin yaz
part("yaz", "3 · Kendin yaz",
     "Kodu kendin yaz ve 'Çözümümü test et' ile kontrol et. Testler farklı girdilerle çalışır; yalnızca örnek çıktıyı yazdırmak yetmez. İpucu ve çözüm isteğe bağlıdır; önce ipucusuz dene.")

MATRIX_PROGRAM_TAIL = r'''
print("MATRIX", "KAPI", sep="::")
print(yetkili, cikis, sep=" -> ")
if cikis:
    print("1", "0", "1", sep="")
    print("0", end="")
    if yetkili:
        print("1", end="")
    else:
        print("0", end="")
    print("0")
    print("1", "0", "1", sep="")
    print("KAPI ACIK")
else:
    print("111")
    print("111")
    print("111")
    print("KAPI KILITLI")
'''
MATRIX_HEAD = r'''
uyanmis = input() == "True"
ajan_var = input() == "True"
anahtar = int(input())
yetkili = anahtar == 1
'''
card(id="yaz-matrix", slides="Koşullar · Matrix (c)", title="Matrix: güvenlik açığını kapat", tag="Düzelt",
     task=task(id="vize-matrix", title="Matrix: güvenlik açığını kapat", level="Düzelt",
               objective="Doğal dildeki kuralı doğru parantezle koda çevir.",
               prompt="Kural: Neo uyanmışsa VEYA geçerli anahtarı varsa kapı açılabilir; ANCAK ajan varsa kapı her durumda kilitli kalır. Program uyanmis, ajan_var (True/False) ve anahtar değerini okuyor. Yalnızca cikis satırını değiştirerek kuralı doğru uygula.",
               starterCode=MATRIX_HEAD + "cikis = uyanmis or yetkili and not ajan_var\n" + MATRIX_PROGRAM_TAIL,
               solution=MATRIX_HEAD + "cikis = (uyanmis or yetkili) and not ajan_var\n" + MATRIX_PROGRAM_TAIL,
               hints=["Kural 'VEYA'yı bir grup olarak kuruyor, 'ANCAK ajan varsa' bu grubun tamamını kesiyor.", "Parantez: (uyanmis or yetkili) and not ajan_var"],
               cases=[("Uyanık ama ajan var", "True\nTrue\n0"), ("Anahtarlı, ajan yok", "False\nFalse\n1"), ("Hiçbiri yok", "False\nFalse\n0"), ("Uyanık, ajan yok", "True\nFalse\n0")]),
     takeaway="Doğal dildeki 'ancak' genellikle bütün önceki koşulu kapsar; parantezi sen koymalısın.")

STRING_SOLUTION = r'''
etkinlik_adi = "Python Atölyesi"
kayit_kodu = 'PYTHON26'
alinti = 'Koordinatör: "Yerler sınırlıdır."'
duyuru = """Merhaba öğrenciler!
Python Atölyesi için kayıtlar başladı.
Kayıt kodu PYTHON26; katılım ücretsizdir."""
slogan = \'\'\'Merak et.
Kodla.
Geliştir.\'\'\'

print("Etkinlik:", etkinlik_adi)
print("Kayıt kodu:", kayit_kodu)
print("Alıntı:", alinti)
print("Duyuru:")
print(duyuru)
print("Slogan:")
print(slogan)
print("İlk karakter:", etkinlik_adi[0])
print("Son karakter:", etkinlik_adi[-1])
print("Etkinlik adı uzunluğu:", len(etkinlik_adi))
print("Duyuru uzunluğu:", len(duyuru))
for karakter in kayit_kodu:
    print(karakter)
print("Etkinlik adı duyuruda:", etkinlik_adi in duyuru)
print("İptal duyuruda yok:", "iptal" not in duyuru)
if "PYTHON26" in duyuru:
    print("Kayıt kodu duyuruda mevcut.")
if "ücretsiz" in duyuru:
    print("Katılım ücretsiz.")
if "iptal" not in duyuru:
    print("Etkinlik planlandığı gibi devam ediyor.")
'''
STRING_SOLUTION = STRING_SOLUTION.replace("\\'", "'")
card(id="yaz-string", slides="String görevi (01–11)", title="Duyuru denetleyicisi", tag="Sıfırdan yaz",
     task=task(id="vize-string", title="Python Atölyesi duyuru denetleyicisi", level="Sıfırdan yaz",
               objective="Metin tanımlama, indeks, len, for, in/not in ve if'i tek programda kullan.",
               prompt="Görev kâğıdındaki 11 adımı tek programda yap. Otomatik kontrol için çıktı tam olarak şu sırada olmalı: 'Etkinlik: ...', 'Kayıt kodu: ...', 'Alıntı: ...', 'Duyuru:' ve alt satırlarda duyuru, 'Slogan:' ve alt satırlarda slogan, 'İlk karakter: P', 'Son karakter: i', 'Etkinlik adı uzunluğu: 15', 'Duyuru uzunluğu: ...', kayıt kodunun harfleri alt alta, 'Etkinlik adı duyuruda: True', 'İptal duyuruda yok: True', sonra duyuruda varsa 'Kayıt kodu duyuruda mevcut.', 'Katılım ücretsiz.' ve 'Etkinlik planlandığı gibi devam ediyor.' Alıntıyı tek tırnakla, duyuruyu üç çift tırnakla, sloganı üç tek tırnakla yaz.",
               starterCode=r'''
etkinlik_adi = "Python Atölyesi"
# kayit_kodu, alinti (tek tırnakla), duyuru (üç çift tırnak), slogan (üç tek tırnak) değişkenlerini tanımla

print("Etkinlik:", etkinlik_adi)
# sıradaki adımları ekle
''',
               solution=STRING_SOLUTION,
               hints=["İçinde çift tırnak olan metni tek tırnakla yaz: 'Koordinatör: \"Yerler sınırlıdır.\"'. İlk ve son karakter: etkinlik_adi[0], etkinlik_adi[-1].", "for karakter in kayit_kodu: print(karakter). in sonucu bir bool'dur: print(\"Etkinlik adı duyuruda:\", etkinlik_adi in duyuru)."],
               cases=[("Tam program", "")]),
     takeaway="Aynı metni farklı sorularla (indeks, uzunluk, in) sorgulamak, string bölümünün bütün sınav konusu.")

RADYO_KUYRUK = r'''
ilk_liste = input().split()
ikinci_liste = input().split()

kuyruk = {0}
kuyruk[1] = "B"
kuyruk.{1}("S")
iptal_edilen = kuyruk.{2}(0)

print("İptal:", iptal_edilen)
print("Kuyruk:", " ".join(kuyruk))
print("Son iki:", " ".join(kuyruk[{3}]))
'''
card(id="yaz-kuyruk", slides="1 Aralık uygulaması · 2", title="Radyo: yayın kuyruğunu düzenle", tag="Tamamla",
     task=task(id="vize-kuyruk", title="Yayın kuyruğunu düzenle", level="Tamamla",
               objective="Liste birleştirme, indeksle değiştirme, append, pop ve negatif dilimi kullan.",
               prompt="İki sunucunun listesi iki satırda geliyor. Listeleri sırayla birleştir, ikinci kaydı B yap, sona S ekle, ilk kaydı çıkarıp sakla ve sonuçları yazdır. Dört ___ boşluğunu doldur.",
               starterCode=RADYO_KUYRUK.replace("{0}", "___").replace("{1}", "___").replace("{2}", "___").replace("{3}", "___"),
               solution=RADYO_KUYRUK.replace("{0}", "ilk_liste + ikinci_liste").replace("{1}", "append").replace("{2}", "pop").replace("{3}", "-2:"),
               hints=["Birleştirme için + kullanılır; sona ekleyen metot append, çıkarıp değeri döndüren pop.", "Son iki eleman dilimi: kuyruk[-2:]"],
               cases=[("Derstekiler", "H M\nK J"), ("Farklı kayıtlar", "A C D\nE"), ("Kısa listeler", "X\nY Z")]),
     takeaway="pop hem çıkarır hem döndürür; append ise yalnızca ekler ve None döndürür.")

ARSIV = r'''
arsiv = [("J", 1), ("H", 3), ("M", 4),
         ("S", 6), ("K", 2), ("B", 5)]
'''
KARAR_MAIN = r'''
for _ in range(int(input())):
    parcalar = input().split()
    kod, kalan = parcalar[0], int(parcalar[1])
    secilen = parcalar[2:]
    print(kod, karar_ver(kod, secilen, kalan))
'''
KARAR_SOLUTION = ARSIV + r'''
def sure_bul(kod, arsiv):
    for kayit_kodu, dakika in arsiv:
        if kayit_kodu == kod:
            return dakika
    return None

def karar_ver(kod, secilen, kalan=12):
    if kod == "BITIR":
        return "DUR"
    dakika = sure_bul(kod, arsiv)
    if dakika is None:
        return "TANIMSIZ"
    if kod in secilen:
        return "TEKRAR"
    if dakika > kalan:
        return "SÜRE"
    return "KABUL"
''' + KARAR_MAIN
card(id="yaz-karar", slides="1 Aralık uygulaması · 3", title="Radyo: süreyi bul, kararı ver", tag="Tamamla",
     task=task(id="vize-karar", title="Süreyi bul, kararı ver", level="Tamamla",
               objective="Aramada 'bulunamadı' sonucunu doğru yere koy ve öncelik sırasını koşul sırasına çevir.",
               prompt="sure_bul kodu bulursa süresini, bulamazsa None döndürsün. karar_ver şu öncelikle karar versin: BITIR → DUR; arşivde yok → TANIMSIZ; daha önce kabul edilmiş (secilen listesinde) → TEKRAR; süre kalan süreden büyük → SÜRE; diğer → KABUL. Girdi: ilk satır sorgu sayısı, sonraki her satır 'kod kalan [önceden seçilenler]'. Program her sorgu için 'kod karar' yazar.",
               starterCode=ARSIV + r'''
def sure_bul(kod, arsiv):
    for kayit_kodu, dakika in arsiv:
        if kayit_kodu == kod:
            return dakika
        return None

def karar_ver(kod, secilen, kalan=12):
    if kod == "BITIR":
        return "DUR"
    dakika = sure_bul(kod, arsiv)
    # Buradan sonrasını tamamla: TANIMSIZ, TEKRAR, SÜRE, KABUL
    return "KABUL"
''' + KARAR_MAIN,
               solution=KARAR_SOLUTION,
               hints=["Başlangıç kodundaki sure_bul'da return None döngünün içinde: yalnızca ilk kayda bakıyor. Onu döngüden sonraya al.", "Koşullar öncelik sırasıyla: if dakika is None → TANIMSIZ; if kod in secilen → TEKRAR; if dakika > kalan → SÜRE; return KABUL."],
               cases=[("Üç kritik test", "3\nM 1 M\nK 2\nX 12"), ("Sıra önemli", "4\nBITIR 0\nB 4\nB 5\nH 12 J H"), ("Tam sığan kayıt", "2\nS 6 J\nJ 0")]),
     takeaway="Öncelik tablosu, if sırası demektir: M hem tekrar hem süreye sığmıyorsa, önce yazılan TEKRAR koşulu kazanır.")

PROVA_MAIN = r'''
limit = int(input())
kayitlar = []
for parca in input().split():
    kod, dakika = parca.split(":")
    kayitlar.append((kod, int(dakika)))
print(prova(kayitlar, limit))
'''
PROVA_BUGGY = r'''
def prova(kayitlar, limit):
    secilen = []
    kalan = limit
    i = 0

    while i < len(kayitlar):
        kod, dakika = kayitlar[i]
        i += 1

        if kod == "BITIR":
            continue

        if dakika >= kalan:
            continue

        secilen.append(kod)
        kalan += dakika

    return secilen, kalan
''' + PROVA_MAIN
PROVA_FIXED = PROVA_BUGGY.replace('        if kod == "BITIR":\n            continue', '        if kod == "BITIR":\n            break').replace("if dakika >= kalan:", "if dakika > kalan:").replace("kalan += dakika", "kalan -= dakika")
card(id="yaz-prova", slides="1 Aralık uygulaması · 4", title="Radyo: üç mantık hatasını bul", tag="Düzelt",
     task=task(id="vize-prova", title="Prova programındaki üç hata", level="Düzelt",
               objective="Sözdizimi hatası vermeyen ama yanlış sonuç üreten kodu testlerle onar.",
               prompt="prova fonksiyonunda üç mantık hatası var: yayın bitirme kuralı, tam sığan kaydın reddi ve kalan sürenin güncellenmesi. Her seferinde yalnızca bir satırı değiştirip testleri yeniden çalıştır. Girdi: ilk satır limit, ikinci satır 'kod:dakika' kayıtları.",
               starterCode=PROVA_BUGGY, solution=PROVA_FIXED,
               hints=["Test A (J:1, limit 3) kalanın azalması gerektiğini, test B (K:2, limit 2) tam sığan kaydın kabul edilmesi gerektiğini, test C (BITIR önce) döngünün durması gerektiğini gösteriyor.", "continue → break; >= → >; += → -="],
               cases=[("A", "3\nJ:1"), ("B", "2\nK:2"), ("C", "6\nBITIR:0 M:4"), ("Karışık", "10\nJ:1 H:3 BITIR:0 M:4")]),
     takeaway="Her düzeltmeyi tek başına test et: hangi testin hangi hatayı yakaladığını görmek, hatanın yerini gösterir.")

YAYIN_SOLUTION = ARSIV + r'''
def sure_bul(kod, arsiv):
    for kayit_kodu, dakika in arsiv:
        if kayit_kodu == kod:
            return dakika
    return None

def karar_ver(kod, secilen, kalan=12):
    if kod == "BITIR":
        return "DUR"
    dakika = sure_bul(kod, arsiv)
    if dakika is None:
        return "TANIMSIZ"
    if kod in secilen:
        return "TEKRAR"
    if dakika > kalan:
        return "SÜRE"
    return "KABUL"

def yayin_akisi(istekler, arsiv, limit=12):
    secilen = []
    kalan = limit
    for adim, kod in enumerate(istekler, start=1):
        karar = karar_ver(kod, secilen, kalan)
        if karar == "KABUL":
            secilen.append(kod)
            kalan -= sure_bul(kod, arsiv)
        print(f"{adim}. {kod} {karar} | kalan {kalan}")
        if karar == "DUR":
            break
    return secilen, kalan

limit = int(input())
istekler = input().split()
secilen, kalan = yayin_akisi(istekler, arsiv, limit)
print("Yayın sırası:", " ".join(secilen) if secilen else "—")
print("Son iki:", " ".join(secilen[-2:]) if secilen else "—")
print("Kalan:", kalan, "dk")
'''
card(id="yaz-yayin", slides="1 Aralık uygulaması · 5", title="Radyo: canlı yayın masası", tag="Sıfırdan yaz",
     task=task(id="vize-yayin", title="Canlı yayın masasını yönet", level="Sıfırdan yaz",
               objective="Önceki adımlardaki fonksiyonları birleştirip bütün programı kur.",
               prompt="İlk satırda yayın süresi, ikinci satırda boşlukla ayrılmış istek kodları gelir. yayin_akisi(istekler, arsiv, limit) her isteği sırayla işlesin: karar_ver kararı versin; yalnızca KABUL listeyi ve kalan süreyi değiştirsin; DUR'da döngüden çıkılsın. Her adımda enumerate ile f'{adim}. {kod} {karar} | kalan {kalan}' yaz (adımlar 1'den başlar, DUR satırı da yazılır). Sonda 'Yayın sırası: ...', 'Son iki: ...' (boş listede —) ve 'Kalan: N dk'.",
               starterCode=ARSIV + r'''
# sure_bul, karar_ver ve yayin_akisi fonksiyonlarını yaz

limit = int(input())
istekler = input().split()
''',
               solution=YAYIN_SOLUTION,
               hints=["for adim, kod in enumerate(istekler, start=1): ile adım numarası 1'den başlar. Kararı karar_ver(kod, secilen, kalan) ile al; kalan süreyi mutlaka geçir.", "KABUL ise secilen.append(kod) ve kalan -= sure_bul(kod, arsiv). Satırı yazdıktan sonra karar DUR ise break. Boş liste için: ' '.join(secilen) if secilen else '—'."],
               cases=[("İlk komutta kapanır", "12\nBITIR M"), ("Son kayıt tam sığar", "12\nS M K BITIR"), ("Uzun kayıt atlanır", "8\nB S K J BITIR"), ("Tanımsız, tekrar, bitiş", "12\nX H H K BITIR B")]),
     takeaway="Büyük program küçük fonksiyonların toplamıdır: önce sure_bul, sonra karar_ver, en son akış.")

TFIDF_SOLUTION = r'''
import math

kayitlar = [input() for _ in range(int(input()))]
kelime_listeleri = [kayit.split() for kayit in kayitlar]
N = len(kelime_listeleri)

for numara, kelimeler in enumerate(kelime_listeleri, start=1):
    en_iyi, en_iyi_puan = None, -1.0
    for kelime in kelimeler:
        tf = kelimeler.count(kelime) / len(kelimeler)
        df = 0
        for diger in kelime_listeleri:
            if kelime in diger:
                df += 1
        puan = tf * math.log2(N / df)
        if puan > en_iyi_puan:
            en_iyi, en_iyi_puan = kelime, puan
    print(f"{numara}. kayıt: {en_iyi} ({en_iyi_puan:.3f})")
'''
card(id="yaz-tfidf", slides="Python Ders Uygulama Görevi", title="Hata kayıtlarını etiketle (TF-IDF)", tag="Sıfırdan yaz",
     bullets=[
         "TF (terim sıklığı): kelimenin kayıttaki tekrar sayısı / kayıttaki toplam kelime sayısı. Yalnızca o kayda bağlıdır.",
         "DF: kelimenin kaç farklı kayıtta geçtiği. IDF = log2(toplam kayıt sayısı / DF). Her kayıtta geçen 'hata' için log2(1) = 0: hiç ayırt edici değil.",
         "Puan = TF × IDF. Kaydı en iyi ayırt eden kelime en yüksek puanlı olandır.",
     ],
     checks=[
         choice("Listeye 'hata modem' eklenince ilk kaydın ('hata ağ ağ modem') etiketi ne olur?", "ağ", ["modem", "hata", "Değişmez, modem kalır"],
                "Önce modem (0.25 × log2(4/1) = 0.5) ağ'dan (0.5 × log2(4/3) ≈ 0.208) yüksekti. Beşinci kayıtla modem iki kayıtta geçer: 0.25 × log2(5/2) ≈ 0.330; ağ 0.5 × log2(5/3) ≈ 0.368 olur ve etiket ağ'a döner.",
                steps=["TF değerleri değişmez: hata 0.25, ağ 0.5, modem 0.25", "N 4'ten 5'e çıkar; modem'in DF'i 1'den 2'ye çıkar", "modem: 0.25 × log2(2.5) ≈ 0.330", "ağ: 0.5 × log2(5/3) ≈ 0.368 → etiket ağ", "hata: her kayıtta geçtiği için IDF yine 0"]),
         choice("Yeni kayıt eklenince hangi sayılar sabit kalır?", "TF değerleri", ["IDF değerleri", "Puanların hepsi", "Hiçbiri"],
                "TF yalnızca kaydın kendi kelimelerine bağlıdır. IDF toplam kayıt sayısına ve DF'e bağlı olduğu için değişir; puanlar da IDF'e bağlı olduğu için değişebilir."),
     ],
     task=task(id="vize-tfidf", title="TF-IDF ile etiket", level="Sıfırdan yaz",
               objective="Hazır kütüphane kullanmadan TF-IDF puanını hesapla ve her kayda etiket ver.",
               prompt="İlk satır kayıt sayısı, sonraki her satır bir kayıt. Her kelime için TF = kayıttaki sayısı / kayıttaki kelime sayısı, IDF = math.log2(kayıt sayısı / kelimenin geçtiği kayıt sayısı), puan = TF × IDF. Her kayıt için en yüksek puanlı kelimeyi '1. kayıt: modem (0.500)' biçiminde yaz (puan üç ondalıkla). Eşitlikte kayıtta önce geçen kelime seçilir.",
               starterCode=r'''
import math

kayitlar = [input() for _ in range(int(input()))]
kelime_listeleri = [kayit.split() for kayit in kayitlar]
N = len(kelime_listeleri)

for numara, kelimeler in enumerate(kelime_listeleri, start=1):
    # her kelimenin TF, DF, IDF ve puanını hesapla; en yükseğini seç
    print(f"{numara}. kayıt: ?")
''',
               solution=TFIDF_SOLUTION,
               hints=["TF: kelimeler.count(kelime) / len(kelimeler). DF: kelime listelerini dolaşıp kelimenin geçtiği kayıtları say.", "Puanı math.log2(N / df) ile çarp; en büyüğü için en_iyi_puan = -1 ile başla ve yalnızca puan > en_iyi_puan ise güncelle (eşitlikte ilk kelime kalır)."],
               cases=[("Görevdeki dört kayıt", "4\nhata ağ ağ modem\nhata ağ sunucu sunucu\nhata ağ sunucu\nhata parola parola oturum"),
                      ("Beşinci kayıt eklenince", "5\nhata ağ ağ modem\nhata ağ sunucu sunucu\nhata ağ sunucu\nhata parola parola oturum\nhata modem"),
                      ("İki kayıt", "2\nyazici kagit kagit\nyazici toner")]),
     takeaway="TF kaydın içine, IDF bütün kayıtlara bakar; bir kelime her yerde geçiyorsa (hata) hiçbir kaydı ayırt etmez.")


resource = {
    "id": "vize-pekistirme",
    "title": "Vize pekiştirme",
    "subtitle": "Koşullar, metinler, listeler, döngüler, fonksiyonlar ve derste verilen uygulamalar",
    "source": "Kaynaklar: Kodlar.pdf, Koşullar uygulama kâğıdı (Matrix sorusu dahil), String haftası görevi, 1 Aralık kampüs radyosu uygulaması, TF-IDF görevi ve merged.pdf (Mantık Akışları).",
    "intro": "Üç adımda çalış: önce '1 · Hatırla' kartlarıyla kuralları gözden geçir, sonra '2 · Çıktı tahmini' ile kodu kafanda çalıştırmayı dene, en son '3 · Kendin yaz' görevlerini ipucusuz çözmeye çalış. Yazma görevlerindeki testler farklı girdiler kullanır.",
    "sourceLabel": "",
    "parts": PARTS,
}
ROOT.mkdir(parents=True, exist_ok=True)
(ROOT / "vize-pekistirme.json").write_text(json.dumps(resource, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
index_path = ROOT / "index.json"
index = [item for item in json.loads(index_path.read_text(encoding="utf-8")) if item["id"] != resource["id"]]
index.insert(0, {"id": resource["id"], "title": resource["title"], "subtitle": resource["subtitle"], "cards": sum(len(p["cards"]) for p in PARTS)})
index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{len(PARTS)} bölüm, {sum(len(p['cards']) for p in PARTS)} kart.")
for p in PARTS:
    for item in p["cards"]:
        if "output" in item:
            print(f"--- {item['id']} output\n{item['output']}")
        for ch in item.get("checks", []):
            print(f"--- {item['id']} check: {ch['prompt'][:50]} → {ch['answer']!r}")
        if "task" in item:
            for t in item["task"]["tests"]:
                print(f"--- {item['task']['id']} {t['label']}\n{t['expectedOutput']}")
