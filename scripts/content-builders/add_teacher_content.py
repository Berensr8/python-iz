"""Adds "Hocanın notu" cards and "Hocanın sorusu" questions to M1, M2, M3 and M8.

Source: the teacher's in-class programs (ders1.py, ders2.py, ders3.py, ders4.py, ders8.py,
python_strings_genel_uygulama.py). The notes and questions focus on what the teacher added beyond
the usual material: blocks "commented out" with triple quotes, ANSI colour codes, chr/ord, chained
comparisons, input == "True" without parentheses, f-string braces, elif gaps, a text file named .accdb.

Idempotent: earlier teacher notes/questions are removed first, so the script can be re-run after edits.
Questions get the next free ids (m1-q41, ...) and are added to the module's practice list.
Run: PYTHONIOENCODING=utf-8 python scripts/content-builders/add_teacher_content.py
"""
import json
from pathlib import Path

from _qhelper import make_questions

ROOT = Path(__file__).resolve().parents[2] / "content"


def c(text):
    return text.strip("\n")


NOTES = {}      # module id -> section id -> [note]
QUESTIONS = {}  # module id -> [question]


def note(module, section, *, title, source, text, code, expectedOutput, stdin=None):
    item = {"title": title, "source": source, "text": text, "code": c(code), "expectedOutput": c(expectedOutput)}
    if stdin is not None:
        item["stdin"] = stdin
    NOTES.setdefault(module, {}).setdefault(section, []).append(item)


def questions_for(module):
    items, q = make_questions(f"m{module}")
    QUESTIONS[module] = items

    def add(teacher, **fields):
        q(**fields)
        items[-1]["teacher"] = teacher

    return add


# ================================================================== M1 Temeller
note(1, "repl-syntax",
     title="Üç tırnakla kod bloğunu kapatmak",
     source="ders1.py, ders2.py, ders4.py, ders8.py",
     text=(
         "Hocan denediği kodları silmek yerine üç tırnak (\"\"\" ... \"\"\") arasına aldı. Bu bir yorum değildir: Python onu hiçbir değişkene "
         "atanmamış bir metin olarak okur ve hiçbir şey yapmadan geçer, bu yüzden içindeki kod çalışmaz. Gerçek yorum # ile yazılır. "
         "Farkı şu durumlarda görürsün: bloğun içinde de \"\"\" geçerse metin erken kapanır ve SyntaxError alırsın; REPL'de bu metin ekrana "
         "geri yazılır. Satırları kapatmanın güvenli yolu, editörde seçip Ctrl+/ ile her satırın başına # koymaktır. Fonksiyonların en "
         "başındaki üç tırnaklı metin ise özel bir işe yarar (docstring, M6)."
     ),
     code=r'''
print("Hello, World!")  # Bu bir yorum satırı
"""
İnanmazsın bu da bir yorum satırı
print("Bu satır çalışmaz")
"""
#print("Goodbye!")
print("Bitti")
''',
     expectedOutput="""
Hello, World!
Bitti
""")

note(1, "repl-syntax",
     title="type(x) tek başına neden hiçbir şey yazmadı?",
     source="ders8.py",
     text=(
         "Hocanın programında type(status) satırı tek başına duruyor. REPL'de bu satır sonucu hemen gösterir (<class 'str'>), ama bir .py "
         "dosyasında sonuç hesaplanır ve kimseye gösterilmeden atılır. Dosyada bir şeyi görmek için print gerekir. Aynı şey status + \"!\" "
         "gibi her tek başına duran ifade için geçerlidir."
     ),
     code=r'''
status = "Calm"
type(status)          # dosyada sonuç ekrana yazılmaz
status + "!"          # bu da hesaplanıp atılır
print(type(status))   # görmek için print gerekir
''',
     expectedOutput="""
<class 'str'>
""")

note(1, "arithmetic",
     title="/ her zaman float verir; % kalanı verir; += kısayolları",
     source="ders2.py, ders4.py",
     text=(
         "10 / 2 tam bölünse bile 5.0 verir: / işlecinin sonucu her zaman float'tır. Tam sayı bölmesi için // kullanılır. % bölümden "
         "kalanı verir: 7 % 3 = 1, ve bir sayının çift olup olmadığını number % 2 == 0 ile anlarsın. count += 4, count = count + 4'ün "
         "kısa yazımıdır; *=, -= ve /= de aynı mantıkla çalışır."
     ),
     code=r'''
a = 5.2
b = 2.6
print(a / b)
print(7 % 3, 6 % 2 == 0)
bolum = 10 / 2
print(bolum, type(bolum), 10 // 2)
count = 0
count += 4
count *= 2
count -= 1
print(count)
''',
     expectedOutput="""
2.0
1 True
5.0 <class 'float'> 5
7
""")

note(1, "comparison-logic",
     title="Zincirleme karşılaştırma: 1 < 1 + 0 < 1",
     source="ders8.py",
     text=(
         "Python'da a < b < c, a < b and b < c demektir; birçok dildeki gibi önce (a < b) hesaplanıp sonuç c ile karşılaştırılmaz. "
         "Ayrıca + işlemi < karşılaştırmasından önce yapılır. Hocanın satırında önce 1 + 0 = 1 hesaplanır, sonra 1 < 1 and 1 < 1 sorulur: "
         "False; not False ise True'dur. True ve False aslında sayıdır (True == 1, False == 0), bu yüzden True < True + False < True da "
         "True < 1 and 1 < True olarak okunur ve False verir. Hocanın yaş koşulu age < 65 and age > 18 da aynı fikirle 18 < age < 65 "
         "diye yazılabilir."
     ),
     code=r'''
sonuc = 1 < 1 + 0 < 1
print(sonuc, not sonuc)
print(1 < 1 + 0, (1 < 1) + 0)
print(True < True + False < True)
print(True + True, True + False)
age = 40
print(18 < age < 65, age < 65 and age > 18)
''',
     expectedOutput="""
False True
False 0
False
2 1
True True
""")

add = questions_for(1)
add("ders1.py", type="output", topic="uc-tirnak", sectionId="repl-syntax", difficulty=1,
    prompt="Hocan bazı satırları üç tırnakla, birini # ile kapattı. Çıktı ne olur?",
    code=r'''
print("A")
"""
print("B")
"""
#print("C")
print("D")
''',
    expectedOutput="A\nD",
    options=["A / D", "A / B / D", "A / B / C / D", "D"],
    optionFeedback={
        "A / B / D": "print(\"B\") üç tırnağın içinde: kod değil, kullanılmayan bir metnin parçası.",
        "A / B / C / D": "Üç tırnak arasındaki satır da # ile başlayan satır da çalışmaz.",
        "D": "İlk print bloğun dışında ve çalışır.",
    },
    hints=["Üç tırnak arasındaki her şey tek bir metin olur.", "# ile başlayan satır yorumdur."],
    explanation="Üç tırnak arası, hiçbir yere atanmamış bir metindir; içindeki print çalışmaz. # satırı da yorumdur. Yalnızca A ve D yazılır.")

add("ders8.py", type="output", topic="tek-ifade", sectionId="repl-syntax", difficulty=2,
    prompt="Bu kod bir .py dosyasında çalıştırılıyor. Ekranda ne görünür?",
    code=r'''
status = "Gale"
type(status)
status + "!"
print(status)
''',
    expectedOutput="Gale",
    options=["Gale", "<class 'str'> / Gale! / Gale", "Gale!", "<class 'str'> / Gale"],
    optionFeedback={
        "<class 'str'> / Gale! / Gale": "Bu, REPL'de satır satır yazılsaydı görünürdü; dosyada tek başına duran ifadenin sonucu yazılmaz.",
        "Gale!": "status + \"!\" yeni bir metin üretir ama status'u değiştirmez ve sonucu bir yere atanmaz.",
        "<class 'str'> / Gale": "type(status) tek başına bir şey yazdırmaz; print gerekir.",
    },
    hints=["Dosyada sonucu ekrana yazan nedir?", "status + \"!\" status'u değiştirir mi?"],
    explanation="Dosyada type(status) ve status + \"!\" hesaplanır ama gösterilmez; status da değişmez. Yalnızca print satırı çıktı verir.")

add("ders2.py", type="output", topic="bolme-float", sectionId="arithmetic", difficulty=1,
    prompt="Hocanın bölme örneği. Çıktı ne olur?",
    code=r'''
bolum = 10 / 2
print(bolum, 7 % 3, type(bolum))
''',
    expectedOutput="5.0 1 <class 'float'>",
    options=["5.0 1 <class 'float'>", "5 1 <class 'int'>", "5.0 2 <class 'float'>", "5 2.333 <class 'int'>"],
    optionFeedback={
        "5 1 <class 'int'>": "/ tam bölünse bile float verir; tam sayı bölmesi // ile yapılır.",
        "5.0 2 <class 'float'>": "7 % 3 bölümü değil kalanı verir: 7 = 2 x 3 + 1.",
        "5 2.333 <class 'int'>": "% kalanı verir; / ise her zaman float'tır.",
    },
    hints=["/ işlecinin sonucu hangi türdedir?", "% bölümü mü, kalanı mı verir?"],
    explanation="/ her zaman float verir: 5.0. 7 % 3, 7'nin 3'e bölümünden kalandır: 1.")

add("ders4.py", type="output", topic="artirmali-atama", sectionId="arithmetic", difficulty=2,
    prompt="count adım adım değiştiriliyor. Son değer ne olur?",
    code=r'''
count = 0
count += 4
count *= 2
count -= 1
print(count)
''',
    expectedOutput="7",
    options=["7", "8", "3", "5"],
    hints=["count += 4, count = count + 4 demektir.", "Sırayla: 0 → 4 → 8 → ?"],
    explanation="0 + 4 = 4, 4 x 2 = 8, 8 - 1 = 7.")

add("ders8.py", type="output", topic="zincirleme", sectionId="comparison-logic", difficulty=3,
    prompt="Hocanın tahtaya yazdığı satır. Çıktı ne olur?",
    code=r'''
sonuc = 1 < 1 + 0 < 1
print(not sonuc)
''',
    expectedOutput="True",
    options=["True", "False", "1", "TypeError verir"],
    optionFeedback={
        "False": "1 < 1 + 0 < 1, 1 < 1 and 1 < 1 demektir ve False'tur; not ile True olur.",
        "1": "not her zaman True ya da False döndürür.",
        "TypeError verir": "Sayıları zincirleme karşılaştırmak geçerlidir.",
    },
    hints=["Önce + mı, < mı yapılır?", "a < b < c, a < b and b < c demektir."],
    explanation="Önce 1 + 0 = 1 hesaplanır. 1 < 1 < 1, 1 < 1 and 1 < 1 demektir: False. not False ise True'dur.")

add("ders8.py", type="output", topic="bool-sayi", sectionId="comparison-logic", difficulty=3,
    prompt="True ve False ile zincirleme karşılaştırma. Çıktı ne olur?",
    code=r'''
print(True < True + False < True)
''',
    expectedOutput="False",
    options=["False", "True", "1", "TypeError verir"],
    optionFeedback={
        "True": "True + False = 1; 1 < True, yani 1 < 1 yanlıştır.",
        "1": "Karşılaştırma sonucu bool'dur.",
        "TypeError verir": "bool değerler sayı gibi toplanabilir ve karşılaştırılabilir.",
    },
    hints=["True ve False'un sayı değerleri nedir?", "Zinciri iki karşılaştırmaya ayır: True < 1 and 1 < True."],
    explanation="True + False = 1. Zincir True < 1 and 1 < True olur; True 1 olduğundan iki taraf da 1 < 1 ve False'tur.")

add("ders4.py", type="bug", topic="input-parantez", sectionId="conversion-input", difficulty=2,
    prompt="Girdi 20, True, True olduğu hâlde program False yazıyor. Hata nerede?",
    code=r'''
age = int(input())
has_license = input() == "True"
has_car = input == "True"
print(age >= 18 and has_license and has_car)
''',
    answer="has_car satırında input'tan sonra parantez yok; fonksiyonun kendisi \"True\" metniyle karşılaştırılıyor ve sonuç hep False",
    options=[
        "has_car satırında input'tan sonra parantez yok; fonksiyonun kendisi \"True\" metniyle karşılaştırılıyor ve sonuç hep False",
        "input() == \"True\" yerine bool(input()) yazılmalı",
        "int(input()) yaşı metne çeviriyor",
        "and yerine or kullanılmalı",
    ],
    optionFeedback={
        "input() == \"True\" yerine bool(input()) yazılmalı": "bool(\"False\") bile True'dur; boş olmayan her metin True sayılır. == \"True\" karşılaştırması doğru yöntem.",
        "int(input()) yaşı metne çeviriyor": "int() metni tam sayıya çevirir; yaş doğru okunuyor.",
        "and yerine or kullanılmalı": "Üç koşulun da sağlanması gerekiyor; sorun bir koşulun hiç okunmaması.",
    },
    hints=["Üç satırdaki input yazımlarını karşılaştır.", "input ile input() aynı şey mi?"],
    explanation="input() fonksiyonu çağırır ve bir satır okur; parantezsiz input ise fonksiyonun kendisidir ve hiçbir zaman \"True\" metnine eşit olmaz. Üçüncü girdi hiç okunmaz ve has_car hep False kalır.")

add("ders4.py", type="code", topic="input-parantez", sectionId="conversion-input", difficulty=2,
    prompt="Program yaşı ve iki evet/hayır cevabını (E ya da H) okur; 18 yaş ve üstü, ehliyeti ve arabası olan için 'can buy', diğerleri için 'can't buy' yazmalı. Ama her durumda 'can't buy' yazıyor. Düzelt.",
    starterCode=r'''
age = int(input())
has_license = input() == "E"
has_car = input == "E"
status = "can buy" if age >= 18 and has_license and has_car else "can't buy"
print(status)
''',
    answer=r'''
age = int(input())
has_license = input() == "E"
has_car = input() == "E"
status = "can buy" if age >= 18 and has_license and has_car else "can't buy"
print(status)
''',
    exampleInput="20\nE\nE",
    expectedOutput="can buy",
    tests=[
        {"label": "Hepsi uygun", "stdin": "20\nE\nE", "expectedOutput": "can buy"},
        {"label": "Yaş küçük", "stdin": "17\nE\nE", "expectedOutput": "can't buy"},
        {"label": "Araba yok", "stdin": "30\nE\nH", "expectedOutput": "can't buy"},
    ],
    hints=["Her input satırının sonunda parantez var mı?", "has_car = input() == \"E\""],
    explanation="Parantezsiz input bir fonksiyon nesnesidir ve \"E\" ile hiç eşit olmaz. input() ile çağırınca üçüncü satır okunur.")

add("ders4.py", type="fill", topic="zincirleme", sectionId="comparison-logic", difficulty=1,
    prompt="Hocanın age < 65 and age > 18 koşulunu zincirleme yazımla tamamla.",
    code=r'''
age = 40
print(18 < age ___ 65)
''',
    answer="<",
    expectedOutput="True",
    hints=["Zincir soldan sağa küçükten büyüğe okunur.", "18 < age ve age ... 65"],
    explanation="18 < age < 65, age > 18 and age < 65 ile aynıdır ve daha kolay okunur.")

# ================================================================== M2 String'ler
note(2, "escape-raw",
     title="Yazıyı renkli ve kalın yapmak: ANSI kaçış kodları",
     source="ders3.py",
     text=(
         "\\033, sekizlik (octal) yazımla ESC karakteridir (kodu 27; \\x1b ile aynı). Terminal ESC[ ... m dizisini görünce yazının "
         "stilini değiştirir: 1 kalın, 4 altı çizili, 31 kırmızı, 32 yeşil, 33 sarı, 34 mavi, 0 her şeyi sıfırla. Kodlar ; ile birleşir: "
         "1;34 kalın mavidir. Kod ekranda görünmez ama metnin içindedir, bu yüzden len'i artırır. Stili \\033[0m ile kapatmazsan sonraki "
         "her şey o renkte kalır. Bu sitenin çıktı paneli kodları terminal gibi boyar; eski Windows komut ekranında ise düz karakter "
         "olarak görünebilirler."
     ),
     code=r'''
print("\033[1;34mBaşlayalım\033[0m")
print("\033[31mHata\033[0m ve \033[32mBaşarı\033[0m")
print("\033[4mAltı çizili\033[0m normal")
mesaj = "\033[1mA\033[0m"
print(len(mesaj), mesaj == "A")
print("\033" == "\x1b", ord("\033"))
''',
     expectedOutput=(
         "\033[1;34mBaşlayalım\033[0m\n"
         "\033[31mHata\033[0m ve \033[32mBaşarı\033[0m\n"
         "\033[4mAltı çizili\033[0m normal\n"
         "9 False\n"
         "True 27"
     ))

note(2, "unicode-encoding",
     title="chr ve ord: karakterlerin sayı karşılıkları",
     source="ders3.py",
     text=(
         "Her karakterin bir sayı kodu vardır. ord(\"A\") 65'i, chr(65) \"A\"yı verir; chr(32) boşluktur. Hocanın "
         "print(\"Python\", chr(32), 101) satırında print zaten değerlerin arasına birer boşluk koyar, chr(32) de bir boşluk olduğundan "
         "Python ile 101 arasında üç boşluk görünür; 101 burada sayıdır, chr(101) olsaydı \"e\" yazılırdı. ord(\"A\") + ord(\"B\") iki kodu "
         "toplar: 131. Hocanın ödevi 'Hello World ne kadar yer tutuyor?' için iki cevap var: len 11 karakter sayar (boşluk da karakterdir); "
         "UTF-8 bayt sayısı ise .encode(\"utf-8\") ile bulunur ve Türkçe harflerde karakter sayısından büyüktür."
     ),
     code=r'''
print("Python", chr(32), 101)
print("Python" + chr(32) + chr(101))
toplam = ord("A") + ord("B")
print(toplam, chr(ord("A") + 1))
print(len("Hello World"), len("Hello World".encode("utf-8")))
print(len("Merhaba Dünya"), len("Merhaba Dünya".encode("utf-8")))
''',
     expectedOutput="""
Python   101
Python e
131 B
11 11
13 14
""")

note(2, "methods",
     title="in ve not in: metnin içinde ara",
     source="ders3.py, ders4.py, python_strings_genel_uygulama.py",
     text=(
         "\"Python\" in cumle, metnin içinde o parçanın geçip geçmediğini True/False olarak verir; not in tersini sorar. Arama büyük/küçük "
         "harfe duyarlıdır: \"python\" bulunmaz, önce .lower() gerekir. Dikkat: hocanın etiketleri tek bir metin olduğu için \"bot\" gibi "
         "bir parça da bulunur, oysa öyle bir etiket yok. Gerçek etiket araması için metni listeye bölmek gerekir (split, M4). Hocanın "
         "input().upper() == \"E\" kalıbı da buraya bağlanır: cevap önce büyük harfe çevrilir, böylece \"e\" ve \"E\" ikisi de evet sayılır."
     ),
     code=r'''
cumle = "Python öğrenmek eğlenceli"
print("Python" in cumle, "Java" in cumle)
print("python" in cumle, "python" in cumle.lower())
etiketler = "python, veri, yazilim, robotik"
print("robotik" not in etiketler)
print("bot" in etiketler, "ver" in etiketler)
cevap = "e"
print(cevap.upper() == "E")
''',
     expectedOutput="""
True False
False True
False
True True
True
""")

note(2, "formatting",
     title="f-string içinde \\n ve print'in sep parametresi",
     source="ders2.py, ders4.py, python_strings_genel_uygulama.py",
     text=(
         "Hocan bütün değişkenleri tek bir f-string'de, aralarına \\n koyarak alt alta yazdırdı. Aynı işi print'in sep parametresi de "
         "yapar: sep=\"\\n\" değerlerin arasına boşluk yerine satır sonu koyar. f-string'de değer yalnızca süslü parantez içinde yerine "
         "konur: (is_even) düz metin olarak kalır, {is_even} ise değeri yazar. None da metne çevrilip \"None\" olarak görünür."
     ),
     code=r'''
musteri_adi = "Beren"
tost_adedi = 2
indirim = None
print(f'{musteri_adi}\n{tost_adedi}\n{indirim}')
print("Python", "Atölyesi", sep="\n")
print("a", "b", "c", sep=" | ")
number = 6
is_even = number % 2 == 0
print(f"number çift mi? (is_even)")
print(f"{number} çift mi? {is_even}")
''',
     expectedOutput="""
Beren
2
None
Python
Atölyesi
a | b | c
number çift mi? (is_even)
6 çift mi? True
""")

note(2, "indexing",
     title="Üç tırnaklı metnin uzunluğu satır sonlarını da sayar",
     source="ders3.py",
     text=(
         "Hocan duyuruyu üç tırnakla birkaç satıra yazdı ve len(duyuru) ile uzunluğunu buldu. Satır sonları da birer karakterdir (\\n), bu "
         "yüzden len görünen harflerden fazladır. Tek tırnaklı metnin içinde çift tırnak (ya da tersi) kaçış gerekmeden yazılabilir: "
         "'Koordinatör:\"Yerler sınırlıdır\"'."
     ),
     code=r'''
etkinlik_adi = "Python Atölyesi"
print(etkinlik_adi[0], etkinlik_adi[-1], len(etkinlik_adi))
slogan = """Merak et
Kodla
Geliştir"""
print(len(slogan), slogan.count("\n"))
alinti = 'Koordinatör:"Yerler sınırlıdır"'
print(alinti)
''',
     expectedOutput="""
P i 15
23 2
Koordinatör:"Yerler sınırlıdır"
""")

add = questions_for(2)
add("ders3.py", type="output", topic="ansi-len", sectionId="escape-raw", difficulty=2,
    prompt="Renk kodlu bir metnin uzunluğu soruluyor. Çıktı ne olur?",
    code=r'''
print(len("\033[1;34mHi\033[0m"))
''',
    expectedOutput="13",
    options=["13", "2", "19", "9"],
    optionFeedback={
        "2": "Kodlar ekranda görünmez ama metnin içindedir; len onları da sayar.",
        "19": "\\033 yazımı dört değil tek bir karakterdir (ESC).",
        "9": "Kodları say: \\033[1;34m 7, \\033[0m 4 karakterdir.",
    },
    hints=["\\033 kaç karakterdir?", "ESC [ 1 ; 3 4 m dizisini harf harf say."],
    explanation="\\033[1;34m 7 karakter (ESC, [, 1, ;, 3, 4, m), Hi 2, \\033[0m 4 karakterdir: toplam 13.")

add("ders3.py", type="bug", topic="ansi-sifirlama", sectionId="escape-raw", difficulty=3,
    prompt="Hocan 'A,n,a' harflerini farklı stillerde yazdırmak istedi. Ekranda virgüller ve son harf görünmüyor, 'Program bitti' de kalın ve mavi kalıyor. Neden?",
    code=r'''
kelime = "Ankara"
print(f"\033[1m{kelime[0]}\033,\033[34m{kelime[1]}\033,{kelime[-1]}")
print("Program bitti")
''',
    answer="Stil hiçbir yerde \\033[0m ile sıfırlanmıyor; ayrıca \\033, tamamlanmamış bir kaçış dizisi, terminal virgülü ve ardından gelen harfi kodun parçası sanıp yutuyor",
    options=[
        "Stil hiçbir yerde \\033[0m ile sıfırlanmıyor; ayrıca \\033, tamamlanmamış bir kaçış dizisi, terminal virgülü ve ardından gelen harfi kodun parçası sanıp yutuyor",
        "f-string içinde \\033 kullanılamaz",
        "kelime[-1] boş metin döndürüyor",
        "34 kırmızının kodu olduğu için yazı yanlış renkte",
    ],
    optionFeedback={
        "f-string içinde \\033 kullanılamaz": "Kaçış dizileri f-string'de de çalışır; ilk harf gerçekten kalın görünüyor.",
        "kelime[-1] boş metin döndürüyor": "kelime[-1] 'a'dır; onu terminal yutuyor.",
        "34 kırmızının kodu olduğu için yazı yanlış renkte": "34 mavidir (31 kırmızı); sorun rengin hiç kapatılmaması.",
    },
    hints=["Stili kapatan kod hangisi ve bu satırda var mı?", "\\033'tan sonra [ gelmezse terminal ne yapar?"],
    explanation="Her renk/kalınlık \\033[0m ile kapatılmazsa sonraki bütün çıktıya bulaşır. \\033'tan sonra [ yerine virgül gelince terminal bunu başka bir kaçış dizisinin başı sanar ve virgülü, sonda da 'a' harfini yutar. Doğrusu: f\"\\033[1m{kelime[0]}\\033[0m,\\033[34m{kelime[1]}\\033[0m,{kelime[-1]}\".")

add("ders3.py", type="output", topic="ord-toplam", sectionId="unicode-encoding", difficulty=1,
    prompt="Hocanın ord örneği. Çıktı ne olur?",
    code=r'''
toplam = ord('A') + ord('B')
print(toplam)
''',
    expectedOutput="131",
    options=["131", "AB", "3", "TypeError verir"],
    optionFeedback={
        "AB": "ord harfi değil, harfin sayı kodunu verir; sayılar toplanır.",
        "3": "Kodlar alfabedeki sıra değildir: 'A' 65, 'B' 66.",
        "TypeError verir": "İki tam sayı toplanıyor; hata yok.",
    },
    hints=["ord('A') kaçtır?", "65 + 66"],
    explanation="ord('A') 65, ord('B') 66'dır; toplamları 131.")

add("ders3.py", type="output", topic="chr-ord", sectionId="unicode-encoding", difficulty=2,
    prompt="chr ve ord birlikte. Çıktı ne olur?",
    code=r'''
print("[" + chr(32) + "]", chr(101), ord("a") - ord("A"))
''',
    expectedOutput="[ ] e 32",
    options=["[ ] e 32", "[32] 101 32", "[ ] e -32", "[] e 32"],
    optionFeedback={
        "[32] 101 32": "chr sayıyı karaktere çevirir: chr(32) boşluk, chr(101) 'e'.",
        "[ ] e -32": "Küçük harflerin kodları büyüklerden 32 fazladır: 97 - 65.",
        "[] e 32": "chr(32) boş metin değil, bir boşluk karakteridir.",
    },
    hints=["chr(32) hangi karakter?", "ord('a') 97, ord('A') 65."],
    explanation="chr(32) boşluk, chr(101) 'e'dir; küçük ve büyük harf kodları arasındaki fark 32'dir.")

add("ders3.py", type="code", topic="hello-world-boyut", sectionId="unicode-encoding", difficulty=2,
    prompt="Hocanın ödevi: 'Hello World ne kadar yer tutuyor?' Bir satır oku; karakter sayısını, boşluklar hariç karakter sayısını ve UTF-8 bayt sayısını 'karakter: 11', 'boşluksuz: 10', 'bayt: 11' biçiminde yaz.",
    starterCode=r'''
text = input()
print("karakter:", len(text))
# boşluksuz ve bayt satırlarını ekle
''',
    answer=r'''
text = input()
print("karakter:", len(text))
print("boşluksuz:", len(text.replace(" ", "")))
print("bayt:", len(text.encode("utf-8")))
''',
    exampleInput="Hello World",
    expectedOutput="karakter: 11\nboşluksuz: 10\nbayt: 11",
    tests=[
        {"label": "Hocanın örneği", "stdin": "Hello World", "expectedOutput": "karakter: 11\nboşluksuz: 10\nbayt: 11"},
        {"label": "Türkçe harf", "stdin": "Merhaba Dünya", "expectedOutput": "karakter: 13\nboşluksuz: 12\nbayt: 14"},
        {"label": "Tek harf", "stdin": "ğ", "expectedOutput": "karakter: 1\nboşluksuz: 1\nbayt: 2"},
    ],
    hints=["Boşlukları silmek için text.replace(\" \", \"\") ya da len(text) - text.count(\" \").", "Bayt sayısı: len(text.encode(\"utf-8\"))."],
    explanation="len karakter sayar; boşluk da bir karakterdir. UTF-8'de İngilizce harfler 1, ğ ve ü gibi harfler 2 bayt tutar.")

add("ders3.py", type="output", topic="in", sectionId="methods", difficulty=1,
    prompt="Metin içinde arama yapılıyor. Çıktı ne olur?",
    code=r'''
cumle = "Python öğrenmek eğlenceli"
print("Python" in cumle, "Java" in cumle, "python" in cumle)
''',
    expectedOutput="True False False",
    options=["True False False", "True False True", "True True False", "False False False"],
    optionFeedback={
        "True False True": "in büyük/küçük harfe duyarlıdır: 'python' ile 'Python' farklıdır.",
        "True True False": "Cümlede 'Java' geçmiyor.",
        "False False False": "'Python' cümlenin başında aynen geçiyor.",
    },
    hints=["in büyük/küçük harfe duyarlı mı?", "Cümlede 'Java' var mı?"],
    explanation="'Python' aynen geçer, 'Java' geçmez; 'python' küçük harfle yazıldığı için bulunmaz.")

add("ders3.py", type="output", topic="etiket-tuzagi", sectionId="methods", difficulty=2,
    prompt="Hocanın etiketleri tek bir metin. Çıktı ne olur?",
    code=r'''
etiketler = "python, veri, yazilim, robotik"
print("bot" in etiketler, "robotik" not in etiketler)
''',
    expectedOutput="True False",
    options=["True False", "False False", "False True", "True True"],
    optionFeedback={
        "False False": "in tam etiket değil, metnin herhangi bir parçasını arar: 'robotik' içinde 'bot' geçer.",
        "False True": "'robotik' metinde geçiyor; not in False verir.",
        "True True": "'robotik' metinde var, bu yüzden not in False'tur.",
    },
    hints=["in tam kelime mi arar, yoksa herhangi bir parça mı?", "'robotik' kelimesinin içinde 'bot' var mı?"],
    explanation="Etiketler tek bir metin olduğundan 'bot' parçası 'robotik'in içinde bulunur. Gerçek etiket araması için metni listeye bölmek gerekir (M4).")

add("ders4.py", type="bug", topic="fstring-parantez", sectionId="formatting", difficulty=1,
    prompt="Ekranda 'number çift mi ? True' yerine 'number çift mi ? (is_even)' yazıyor. Hata nerede?",
    code=r'''
number = 6
is_even = number % 2 == 0
print(f"number çift mi ? (is_even)")
''',
    answer="f-string'de değer süslü parantezle yazılır: {is_even}; normal parantez düz metin olarak kalır",
    options=[
        "f-string'de değer süslü parantezle yazılır: {is_even}; normal parantez düz metin olarak kalır",
        "f harfi tırnaktan sonra yazılmalı",
        "is_even bir bool olduğu için f-string'de gösterilemez",
        "number % 2 == 0 bir sayı döndürür",
    ],
    optionFeedback={
        "f harfi tırnaktan sonra yazılmalı": "f, tırnaktan önce yazılır; burada doğru.",
        "is_even bir bool olduğu için f-string'de gösterilemez": "{is_even} True ya da False olarak görünür.",
        "number % 2 == 0 bir sayı döndürür": "== karşılaştırması bool döndürür; is_even True'dur.",
    },
    hints=["f-string'de değerin yerine konması için hangi parantez gerekir?", "number kelimesi de neden sayı olarak görünmüyor?"],
    explanation="f-string yalnızca {} içindeki ifadeleri değerle değiştirir. (is_even) ve number düz metindir; doğrusu f\"{number} çift mi ? {is_even}\".")

add("python_strings_genel_uygulama.py", type="fill", topic="sep", sectionId="formatting", difficulty=1,
    prompt="Değerleri alt alta yazdıran print parametresini tamamla.",
    code=r'''
print("Python", "Atölyesi", ___="\n")
''',
    answer="sep",
    expectedOutput="Python\nAtölyesi",
    hints=["Değerlerin arasına ne konacağını belirleyen parametre.", "Varsayılanı bir boşluktur."],
    explanation="sep, print'in değerler arasına koyduğu ayırıcıdır; varsayılan boşluk yerine \"\\n\" verilince her değer ayrı satıra yazılır.")

add("ders2.py", type="output", topic="fstring-satir", sectionId="formatting", difficulty=1,
    prompt="Tek bir f-string ile üç değer yazdırılıyor. Çıktı ne olur?",
    code=r'''
musteri_adi = "Beren"
tost_adedi = 2
indirim = None
print(f'{musteri_adi}\n{tost_adedi}\n{indirim}')
''',
    expectedOutput="Beren\n2\nNone",
    options=["Beren / 2 / None", "Beren\\n2\\nNone", "Beren / 2", "Beren 2 None"],
    optionFeedback={
        "Beren\\n2\\nNone": "\\n, f-string içinde de satır sonuna dönüşür.",
        "Beren / 2": "None da yazdırılır; boş satır değil 'None' görünür.",
        "Beren 2 None": "Değerlerin arasında boşluk değil satır sonu var.",
    },
    hints=["\\n f-string içinde ne olur?", "None nasıl yazdırılır?"],
    explanation="\\n satır sonudur; her değer ayrı satıra yazılır. None metne çevrilince 'None' görünür.")

add("ders4.py", type="code", topic="upper-evet", sectionId="methods", difficulty=2,
    prompt="Hocanın sorusu: deneyim, boş zaman ve ilgi için E/H cevapları okunuyor; kullanıcı küçük harf de yazabilir. Her cevabı True/False olarak 'deneyim: True' biçiminde yaz, sonra üçü de evetse 'hepsi: True'. Şu an küçük 'e' evet sayılmıyor; düzelt.",
    starterCode=r'''
has_experience = input() == "E"
has_freetime = input() == "E"
interest = input() == "E"
print("deneyim:", has_experience)
print("boş zaman:", has_freetime)
print("ilgi:", interest)
print("hepsi:", has_experience and has_freetime and interest)
''',
    answer=r'''
has_experience = input().upper() == "E"
has_freetime = input().upper() == "E"
interest = input().upper() == "E"
print("deneyim:", has_experience)
print("boş zaman:", has_freetime)
print("ilgi:", interest)
print("hepsi:", has_experience and has_freetime and interest)
''',
    exampleInput="E\ne\nH",
    expectedOutput="deneyim: True\nboş zaman: True\nilgi: False\nhepsi: False",
    tests=[
        {"label": "Karışık harf", "stdin": "E\ne\nH", "expectedOutput": "deneyim: True\nboş zaman: True\nilgi: False\nhepsi: False"},
        {"label": "Hepsi küçük evet", "stdin": "e\ne\ne", "expectedOutput": "deneyim: True\nboş zaman: True\nilgi: True\nhepsi: True"},
        {"label": "Başka harf", "stdin": "h\nX\nE", "expectedOutput": "deneyim: False\nboş zaman: False\nilgi: True\nhepsi: False"},
    ],
    hints=["Cevabı karşılaştırmadan önce büyük harfe çevir.", "input().upper() == \"E\""],
    explanation="upper() cevabı büyük harfe çevirir; böylece 'e' ve 'E' ikisi de \"E\"ye eşit olur.")

add("ders3.py", type="output", topic="uc-tirnak-len", sectionId="indexing", difficulty=2,
    prompt="Üç satırlık bir metnin uzunluğu soruluyor. Çıktı ne olur?",
    code=r'''
slogan = """Merak et
Kodla
Geliştir"""
print(len(slogan))
''',
    expectedOutput="23",
    options=["23", "21", "19", "3"],
    optionFeedback={
        "21": "Satır sonları da (\\n) birer karakterdir.",
        "19": "Boşluk ('Merak et' içindeki) ve satır sonları da sayılır.",
        "3": "len satır değil karakter sayar.",
    },
    hints=["Satır sonu bir karakter mi?", "8 + 1 + 5 + 1 + 8"],
    explanation="'Merak et' 8, 'Kodla' 5, 'Geliştir' 8 karakter; iki satır sonuyla birlikte 23.")

# ================================================================== M3 Akış kontrolü
note(3, "if-elif-else",
     title="elif zincirinde boşluk kalmasın",
     source="ders4.py, ders8.py",
     text=(
         "Hocanın yaş örneğinde dallar age == 18, 18 ile 65 arası ve 18'den küçük için yazılmış; 65 ve üstü hiçbir dala girmez ve program "
         "hiçbir şey yazmaz. Bir değişkene dallarda değer veriyorsan ya başta bir varsayılan ver (hocanın rüzgâr örneğindeki "
         "status = \"unset\" gibi) ya da sona else koy. Rüzgâr örneğinde sıralı elif'lerde alt sınırı tekrar yazmaya gerek yoktur: "
         "ilk dal 8'den küçükleri zaten elediği için ikinci dalda yalnızca wind <= 31 yeterlidir."
     ),
     code=r'''
age = 70
status = "belirsiz"
if age == 18:
    status = "adult"
elif age < 65 and age > 18:
    status = "old"
elif age < 18:
    status = "young"
print(age, status)

wind = 70
if wind < 8:
    status = "Calm"
elif wind <= 31:
    status = "Breeze"
elif wind <= 63:
    status = "Gale"
else:
    status = "Storm"
print(wind, status)
''',
     expectedOutput="""
70 belirsiz
70 Storm
""")

note(3, "while",
     title="while True ve break: 'q' girilene kadar oku",
     source="ders8.py",
     text=(
         "Hocan kaç değer girileceğini bilmediği için sonsuz bir döngü (while True) kurdu ve kullanıcı q yazınca break ile çıktı. Bu "
         "kalıba 'nöbetçi değer' denir. Önemli olan, break denetiminin değer işlenmeden önce yapılmasıdır; yoksa q da sayılır. Hocanın "
         "programı girişte bir mesaj gösteriyordu (input(\"Bir değer gir (bitirmek için q): \")); burada girdiler alttaki kutudan "
         "okunduğu için mesaj kaldırıldı."
     ),
     code=r'''
adet = 0
toplam = 0
while True:
    veri = input()
    if veri == "q":
        break
    adet += 1
    toplam += int(veri)
print("adet:", adet, "toplam:", toplam)
''',
     stdin="5\n7\nq",
     expectedOutput="""
adet: 2 toplam: 12
""")

note(3, "for-range",
     title="Bir metni harf harf dolaşmak",
     source="python_strings_genel_uygulama.py",
     text=(
         "for döngüsü yalnızca range ile değil, her dizi ile çalışır: for harf in kayit_kodu: metnin her karakterini sırayla verir. Hocan "
         "aynı uygulamada in ve not in'i if ile birleştirip duyurunun içeriğine göre mesaj yazdırdı."
     ),
     code=r'''
kayit_kodu = "PY26"
for harf in kayit_kodu:
    print(harf)
duyuru = "Kayıt kodu PY26; katılım ücretsizdir"
if "PY26" in duyuru:
    print("Kayıt kodu duyuruda mevcut")
if "iptal" not in duyuru:
    print("Etkinlik planlandığı gibi devam ediyor.")
''',
     expectedOutput="""
P
Y
2
6
Kayıt kodu duyuruda mevcut
Etkinlik planlandığı gibi devam ediyor.
""")

add = questions_for(3)
add("ders4.py", type="output", topic="elif-bosluk", sectionId="if-elif-else", difficulty=2,
    prompt="Hocanın yaş zinciri age = 65 ile çalışıyor. Çıktı ne olur?",
    code=r'''
age = 65
if age == 18:
    print("adult")
elif age < 65 and age > 18:
    print("old")
elif age < 18:
    print("young")
print("son")
''',
    expectedOutput="son",
    options=["son", "old / son", "young / son", "adult / son"],
    optionFeedback={
        "old / son": "age < 65, 65 için yanlıştır; 65 bu dala girmez.",
        "young / son": "65, 18'den küçük değildir.",
        "adult / son": "Yalnızca age tam 18 iken 'adult' yazılır.",
    },
    hints=["65 < 65 doğru mu?", "Hiçbir dal tutmazsa ne olur?"],
    explanation="65 hiçbir koşulu sağlamaz ve else de yok; zincirden hiçbir şey yazılmaz, yalnızca 'son' görünür.")

add("ders4.py", type="bug", topic="elif-bosluk", sectionId="if-elif-else", difficulty=2,
    prompt="70 yaşındaki biri için hiçbir sınıf yazılmıyor. Hata nerede?",
    code=r'''
age = 70
if age == 18:
    print("adult")
elif age < 65 and age > 18:
    print("old")
elif age < 18:
    print("young")
''',
    answer="65 ve üstünü yakalayan dal yok; zincirin sonuna else (ya da elif age >= 65) eklenmeli",
    options=[
        "65 ve üstünü yakalayan dal yok; zincirin sonuna else (ya da elif age >= 65) eklenmeli",
        "elif yerine her koşul ayrı if olmalı",
        "age < 65 and age > 18 Python'da yazılamaz",
        "age == 18 yerine age = 18 yazılmalı",
    ],
    optionFeedback={
        "elif yerine her koşul ayrı if olmalı": "Ayrı if'ler de 70'i yakalamaz; eksik olan bir dal.",
        "age < 65 and age > 18 Python'da yazılamaz": "Geçerli bir koşul; 18 < age < 65 diye de yazılabilir.",
        "age == 18 yerine age = 18 yazılmalı": "= atamadır; koşulda == kullanılır.",
    },
    hints=["70 hangi koşulu sağlıyor?", "Hiçbir koşul tutmayınca çalışan dal hangisi?"],
    explanation="Zincir 18, 18–65 arası ve 18'den küçük yaşları kapsıyor; 65 ve üstü için dal yok. Sona else eklemek her yaşın bir sonuç almasını sağlar.")

add("ders8.py", type="code", topic="ruzgar", sectionId="if-elif-else", difficulty=2,
    prompt="Hocanın rüzgâr sorusu: bir tam sayı oku; 8'den küçükse Calm, 8–31 Breeze, 32–63 Gale, 64 ve üstü Storm. Önce sınıfı, sonra 'Status=...' satırını yaz.",
    starterCode=r'''
status = "unset"
wind = int(input())
# sınıfı bul, yazdır ve status'a ata
print(f"Status={status}")
''',
    answer=r'''
status = "unset"
wind = int(input())
if wind < 8:
    status = "Calm"
elif wind <= 31:
    status = "Breeze"
elif wind <= 63:
    status = "Gale"
else:
    status = "Storm"
print(status)
print(f"Status={status}")
''',
    exampleInput="20",
    expectedOutput="Breeze\nStatus=Breeze",
    tests=[
        {"label": "Esinti", "stdin": "20", "expectedOutput": "Breeze\nStatus=Breeze"},
        {"label": "Sakin", "stdin": "5", "expectedOutput": "Calm\nStatus=Calm"},
        {"label": "Sınır 8", "stdin": "8", "expectedOutput": "Breeze\nStatus=Breeze"},
        {"label": "Sınır 32", "stdin": "32", "expectedOutput": "Gale\nStatus=Gale"},
        {"label": "Fırtına", "stdin": "64", "expectedOutput": "Storm\nStatus=Storm"},
    ],
    hints=["Küçükten büyüğe sırala: if wind < 8, elif wind <= 31, elif wind <= 63, else.", "Sıralı elif'te alt sınırı tekrar yazmana gerek yok."],
    explanation="Dallar sırayla denenir; bir dal tutunca diğerlerine bakılmaz. else, 64 ve üstünü yakalar ve status hiçbir zaman 'unset' kalmaz.")

add("ders8.py", type="output", topic="while-true", sectionId="while", difficulty=2,
    prompt="while True döngüsü break ile bitiyor. Çıktı ne olur?",
    code=r'''
veriler = ""
sayac = 0
while True:
    sayac += 1
    if sayac == 4:
        break
    veriler += str(sayac)
print(veriler, sayac)
''',
    expectedOutput="123 4",
    options=["123 4", "1234 4", "123 3", "1234 5"],
    optionFeedback={
        "1234 4": "sayac 4 olunca break, ekleme satırından önce çalışır.",
        "123 3": "sayac önce artırılır, sonra denetlenir; döngü sayac 4 iken biter.",
        "1234 5": "Döngü sayac 4 olduğunda biter.",
    },
    hints=["break hangi satırdan önce?", "sayac 4 olunca veriler'e eklenir mi?"],
    explanation="sayac 1, 2, 3 iken eklenir; 4 olunca break ekleme satırına gelmeden döngüden çıkar.")

add("ders8.py", type="code", topic="while-true", sectionId="while", difficulty=2,
    prompt="Hocanın sorusu: kullanıcı 'q' yazana kadar değer oku. Sonra kaç değer girildiğini 'girilen: 3' ve son girilen değeri 'son değer: c' biçiminde yaz; hiç değer yoksa 'son değer: yok'. q'dan sonraki satırlar okunmamalı.",
    starterCode=r'''
adet = 0
son = "yok"
while True:
    veri = input()
    adet += 1
    son = veri
print("girilen:", adet)
print("son değer:", son)
''',
    answer=r'''
adet = 0
son = "yok"
while True:
    veri = input()
    if veri == "q":
        break
    adet += 1
    son = veri
print("girilen:", adet)
print("son değer:", son)
''',
    exampleInput="a\nb\nc\nq",
    expectedOutput="girilen: 3\nson değer: c",
    tests=[
        {"label": "Üç değer", "stdin": "a\nb\nc\nq", "expectedOutput": "girilen: 3\nson değer: c"},
        {"label": "Hemen q", "stdin": "q", "expectedOutput": "girilen: 0\nson değer: yok"},
        {"label": "q'dan sonrası", "stdin": "x\nq\ny", "expectedOutput": "girilen: 1\nson değer: x"},
    ],
    hints=["Döngüden çıkış koşulu nerede?", "if veri == \"q\": break satırı, sayma ve atamadan önce gelmeli."],
    explanation="while True kendi kendine bitmez; q gelince break ile çıkılır. Denetim sayma işleminden önce olmalı, yoksa q da değer sayılır.")

add("python_strings_genel_uygulama.py", type="output", topic="for-metin", sectionId="for-range", difficulty=1,
    prompt="Bir metin for ile dolaşılıyor. Çıktı ne olur?",
    code=r'''
for i in "PY26":
    print(i)
''',
    expectedOutput="P\nY\n2\n6",
    options=["P / Y / 2 / 6", "PY26", "P / Y / 26", "0 / 1 / 2 / 3"],
    optionFeedback={
        "PY26": "Döngü metnin her karakterini ayrı ayrı verir; her print ayrı satıra yazar.",
        "P / Y / 26": "Rakamlar da ayrı karakterlerdir.",
        "0 / 1 / 2 / 3": "for i in metin indeksleri değil karakterleri verir.",
    },
    hints=["for bir metinde neyi tek tek verir?", "Her print yeni satıra yazar."],
    explanation="for i in \"PY26\" karakterleri sırayla verir: P, Y, 2, 6.")

add("ders3.py", type="fill", topic="not-in", sectionId="if-elif-else", difficulty=1,
    prompt="Etiket yoksa uyarı veren koşulu tamamla (iki kelime).",
    code=r'''
etiketler = "python, veri, yazilim, robotik"
if "robotik" ___ etiketler:
    print("Robotik etiketi yok")
else:
    print("Varmış")
''',
    answer="not in",
    expectedOutput="Varmış",
    hints=["'içinde değilse' anlamına gelen işleç.", "in'in önüne bir kelime gelir."],
    explanation="not in, parça metinde geçmiyorsa True verir. 'robotik' etiketlerde geçtiği için else çalışır: Varmış.")

# ================================================================== M8 Dosyalar
note(8, "open-modes",
     title="Uzantı içeriği belirlemez: output.accdb",
     source="ders8.py",
     text=(
         "Hocan kullanıcının girdiği değerleri output.accdb adlı dosyaya satır satır yazdı. .accdb Microsoft Access veritabanlarının "
         "uzantısıdır, ama dosyanın adı içeriğini değiştirmez: open ile \"w\" kipinde yazılan şey düz metindir ve Access onu açamaz. Düz "
         "metin için .txt (ya da virgülle ayrılmış veri için .csv) kullan. Ayrıca \"w\" kipi dosyayı her açılışta sıfırlar: program iki "
         "kez çalışırsa ilk çalışmanın verileri kaybolur, eklemek için \"a\" kipi gerekir."
     ),
     code=r'''
veriler = ["elma", "armut", "kiraz"]
with open("output.accdb", "w", encoding="utf-8") as dosya:
    for veri in veriler:
        dosya.write(f"{veri}\n")
with open("output.accdb", encoding="utf-8") as dosya:
    print(repr(dosya.read()))
with open("output.accdb", "w", encoding="utf-8") as dosya:
    dosya.write("yeni\n")
with open("output.accdb", encoding="utf-8") as dosya:
    print(dosya.read().strip())
''',
     expectedOutput=r'''
'elma\narmut\nkiraz\n'
yeni
''')

add = questions_for(8)
add("ders8.py", type="output", topic="w-kipi", sectionId="open-modes", difficulty=2,
    prompt="Aynı dosya iki kez \"w\" kipinde açılıyor. Çıktı ne olur?",
    code=r'''
with open("output.accdb", "w", encoding="utf-8") as dosya:
    dosya.write("a\n")
with open("output.accdb", "w", encoding="utf-8") as dosya:
    dosya.write("b\n")
with open("output.accdb", encoding="utf-8") as dosya:
    print(dosya.read().strip())
''',
    expectedOutput="b",
    options=["b", "a / b", "a", "Access dosyası olduğu için okunamaz"],
    optionFeedback={
        "a / b": "\"w\" her açılışta dosyayı sıfırlar; eklemek için \"a\" gerekir.",
        "a": "İkinci açılış ilk yazılanı siler.",
        "Access dosyası olduğu için okunamaz": "Uzantı içeriği belirlemez; dosya düz metindir.",
    },
    hints=["\"w\" kipi var olan dosyaya ne yapar?", ".accdb uzantısı dosyanın içeriğini değiştirir mi?"],
    explanation="\"w\" dosyayı her açılışta boşaltır; geriye yalnızca b kalır. Uzantı .accdb olsa da içerik düz metindir ve okunur.")

add("ders8.py", type="bug", topic="uzanti", sectionId="open-modes", difficulty=2,
    prompt="Program output.accdb dosyasını oluşturuyor ama Access ile açınca 'tanınmayan biçim' hatası veriyor. Neden?",
    code=r'''
veriler = ["elma", "armut"]
with open("output.accdb", "w", encoding="utf-8") as dosya:
    for veri in veriler:
        dosya.write(f"{veri}\n")
''',
    answer="Dosya düz metin; .accdb uzantısı içeriği Access veritabanına çevirmez, metin için .txt (ya da .csv) kullanılmalı",
    options=[
        "Dosya düz metin; .accdb uzantısı içeriği Access veritabanına çevirmez, metin için .txt (ya da .csv) kullanılmalı",
        "encoding=\"utf-8\" Access ile uyumsuz; kaldırılmalı",
        "with bloğu dosyayı kapattığı için Access açamıyor",
        "\"w\" yerine \"a\" kipi kullanılmalı",
    ],
    optionFeedback={
        "encoding=\"utf-8\" Access ile uyumsuz; kaldırılmalı": "Kodlama ne olursa olsun içerik düz metin kalır; Access veritabanı biçimi değildir.",
        "with bloğu dosyayı kapattığı için Access açamıyor": "Dosyanın kapatılması doğrudur; başka programlar ancak kapandıktan sonra güvenle okur.",
        "\"w\" yerine \"a\" kipi kullanılmalı": "Kip yalnızca silme/ekleme davranışını değiştirir; içerik yine düz metindir.",
    },
    hints=["Dosya adının sonu dosyanın içini değiştirir mi?", "write ne tür veri yazar?"],
    explanation="open ve write düz metin yazar. .accdb bir Access veritabanı biçimidir; adı öyle olan bir metin dosyası veritabanı olmaz. Doğru uzantı .txt'dir.")

add("ders8.py", type="code", topic="girdileri-kaydet", sectionId="with-lifecycle", difficulty=2,
    prompt="Hocanın programı: kullanıcı 'q' yazana kadar değerleri bir listeye topla, her değeri ayrı satır olarak output.txt'ye yaz. Sonra dosyayı yeniden açıp okuyarak 'satır: 3' ve değerleri virgülle 'elma, armut, kiraz' biçiminde yazdır.",
    starterCode=r'''
veriler = []
while True:
    veri = input()
    if veri == "q":
        break
    veriler.append(veri)
# veriler'i output.txt'ye yaz, sonra dosyadan okuyup sonucu yazdır
''',
    answer=r'''
veriler = []
while True:
    veri = input()
    if veri == "q":
        break
    veriler.append(veri)
with open("output.txt", "w", encoding="utf-8") as dosya:
    for veri in veriler:
        dosya.write(f"{veri}\n")
with open("output.txt", encoding="utf-8") as dosya:
    satirlar = dosya.read().splitlines()
print("satır:", len(satirlar))
print(", ".join(satirlar))
''',
    exampleInput="elma\narmut\nkiraz\nq",
    expectedOutput="satır: 3\nelma, armut, kiraz",
    tests=[
        {"label": "Üç değer", "stdin": "elma\narmut\nkiraz\nq", "expectedOutput": "satır: 3\nelma, armut, kiraz"},
        {"label": "Tek değer", "stdin": "Ada\nq", "expectedOutput": "satır: 1\nAda"},
        {"label": "Boşluklu değer", "stdin": "iki kelime\nüç\nq", "expectedOutput": "satır: 2\niki kelime, üç"},
    ],
    hints=["Yazma: with open(\"output.txt\", \"w\", encoding=\"utf-8\") as dosya: ve her değer için dosya.write(f\"{veri}\\n\").", "Okuma: dosya.read().splitlines() satırları sondaki \\n olmadan verir; \", \".join ile birleştir."],
    explanation="Değerler önce listede toplanır, sonra satır satır yazılır. Dosyayı yeniden okumak, yazılanın gerçekten diske gittiğini gösterir; with bloğu kapanınca dosya kapatılır.")


# ================================================================== apply
for module_id in sorted(set(NOTES) | set(QUESTIONS)):
    path = ROOT / f"module-{module_id:02d}.json"
    module = json.loads(path.read_text(encoding="utf-8"))
    before = json.dumps(module, ensure_ascii=False)
    sections = {section["id"]: section for section in module["sections"]}
    for section in module["sections"]:
        section.pop("teacherNotes", None)
    old_teacher = {q["id"] for q in module["questions"] if q.get("teacher")}
    module["questions"] = [q for q in module["questions"] if not q.get("teacher")]
    module["practiceIds"] = [qid for qid in module["practiceIds"] if qid not in old_teacher]
    for section_id, notes in NOTES.get(module_id, {}).items():
        sections[section_id]["teacherNotes"] = notes
    start = len(module["questions"])
    for offset, question in enumerate(QUESTIONS.get(module_id, []), start=1):
        assert question["sectionId"] in sections, (module_id, question["sectionId"])
        question["id"] = f"m{module_id}-q{start + offset:02d}"
        module["questions"].append(question)
        module["practiceIds"].append(question["id"])
    if json.dumps(module, ensure_ascii=False) != before:
        if not old_teacher and not any(s.get("teacherNotes") for s in json.loads(before)["sections"]):
            module["contentVersion"] += 1
        path.write_text(json.dumps(module, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"M{module_id}: {sum(len(n) for n in NOTES.get(module_id, {}).values())} not, {len(QUESTIONS.get(module_id, []))} soru")
