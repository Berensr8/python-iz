"""Builds content/resources/mantik-akislari.json: a study area for the course slides "Mantık Akışları"
(specification, counterexample, testing, code review, complexity).

The slides' code is shown with its counterexamples, the questions on each slide are answered, and
every runnable block's output is computed here by running it with this machine's CPython; the
content verifier then runs the same code in the browser's Python (Pyodide) and compares.
Explanations are written in our own words; slide numbers point back to the PDF.

Run: PYTHONIOENCODING=utf-8 python scripts/content-builders/build_resource_mantik.py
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


def run(code):
    with tempfile.TemporaryDirectory(prefix="iz-kaynak-") as folder:
        Path(folder, "cozum.py").write_text(code, encoding="utf-8")
        result = subprocess.run([sys.executable, "cozum.py"], cwd=folder, capture_output=True, text=True,
                                encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=60)
    if result.returncode != 0:
        raise SystemExit(f"Kod hata verdi:\n{code}\n{result.stderr}")
    return result.stdout.rstrip("\n")


PARTS = []
CHECKS = 0


def part(id, title, summary):
    PARTS.append({"id": id, "title": title, "summary": summary, "cards": []})


def card(**fields):
    global CHECKS
    for key in ("code", "fixCode", "localCode"):
        if key in fields:
            fields[key] = c(fields[key])
    if "code" in fields:
        fields["output"] = run(fields["code"])
    if "fixCode" in fields:
        fields["fixOutput"] = run(fields["fixCode"])
    check = fields.get("check")
    if check:
        assert check["answer"] in check["options"] and len(set(check["options"])) == len(check["options"]), fields["id"]
        # Rotate so the right answer is not always first.
        shift = CHECKS % len(check["options"])
        options = check["options"]
        check["options"] = options[-shift:] + options[:-shift] if shift else options
        CHECKS += 1
    PARTS[-1]["cards"].append(fields)


# ============================================================ 01 Specification & Reasoning
part("spec", "01 · Specification & Reasoning",
     "Hata çoğu zaman Python'da değil, gereksinimin yanlış ya da eksik yorumlanmasında. Önce kodun neyi sağlaması gerektiğini (contract) yaz, sonra onu bozacak en kısa girdiyi (counterexample) ara.")

card(id="risk", slides="5–6", title="Örnek 1 · Üç ardışık azalma", tag="State / invariant",
     requirement="Listede herhangi bir yerde üst üste üç azalma varsa (her eleman bir öncekinden küçükse) True döndür.",
     summary="AI'ın kodu bütün listedeki azalmaları topluyor; gereksinim ise kesintisiz bir azalma dizisi istiyor. Sayaç hiç sıfırlanmadığı için aralara artış girse de azalmalar birikiyor.",
     code=r'''
def risk(values):
    decreases = 0
    for i in range(len(values) - 1):
        if values[i + 1] < values[i]:
            decreases += 1
    return decreases >= 3

print(risk([8, 7, 9, 8, 10, 9]))   # üç azalma var ama ardışık değil
print(risk([3, 2, 3, 2, 1]))       # 5 elemanlı counterexample
print(risk([4, 3, 2, 1]))          # gerçekten ardışık
''',
     questions=[
         {"q": "Bu kod hangi yanlış varsayımı yapıyor?",
          "a": "'Toplam üç azalma' ile 'üst üste üç azalma'yı aynı şey sanıyor. decreases değişkeni azalma kesildiğinde sıfırlanmadığı için listenin farklı yerlerindeki azalmaları da sayıyor."},
         {"q": "En kısa counterexample nedir?",
          "a": "5 elemanlı bir liste, örneğin [3, 2, 3, 2, 1] (azalma, artış, azalma, azalma). 4 elemanda üç azalma olursa üçü zorunlu olarak ardışıktır, bu yüzden daha kısası yok. Kod True döndürür, doğru cevap False. Slayttaki [8, 7, 9, 8, 10, 9] de işe yarar ama 6 elemanlıdır."},
         {"q": "Sayaç hangi durumda sıfırlanmalı?",
          "a": "Azalma kesildiği anda, yani values[i + 1] >= values[i] olduğunda. Eşitlik de zinciri bozar: 5'ten 5'e geçmek azalma değildir."},
         {"q": "\"run == 3\" mü, \"run >= 3\" mü? İkisi de neden doğru olabilir?",
          "a": "Düzeltilmiş kod run 3'e ulaştığı anda return ediyor; run hiçbir zaman 3'ü geçemediği için iki koşul aynı sonucu verir. >= daha dayanıklıdır: ileride erken return kaldırılırsa ya da sayaç başka biçimde artarsa da doğru kalır."},
     ],
     fixCode=r'''
def risk(values):
    run = 0                      # şu ana kadar kesintisiz süren azalma sayısı
    for i in range(len(values) - 1):
        if values[i + 1] < values[i]:
            run += 1
            if run == 3:
                return True
        else:
            run = 0
    return False

tests = [([8, 7, 9, 8, 10, 9], False), ([8, 7, 6, 5, 10], True), ([5, 5, 4, 3, 2], True),
         ([3, 2, 3, 2, 1], False), ([4, 3, 2, 1], True), ([], False)]
for values, expected in tests:
    got = risk(values)
    print(f"risk({values}) = {got}", "✓" if got == expected else f"✗ beklenen {expected}")
''',
     check={"prompt": "[5, 4, 4, 3, 2] için hatalı kod ve düzeltilmiş kod ne döndürür?",
            "options": ["Hatalı True, düzeltilmiş False", "İkisi de True", "İkisi de False", "Hatalı False, düzeltilmiş True"],
            "answer": "Hatalı True, düzeltilmiş False",
            "explanation": "Üç azalma var (5→4, 4→3, 3→2) ama 4→4 eşitliği zinciri bölüyor. Hatalı kod toplamı sayar ve True der; düzeltilmiş kodda en uzun zincir 2'dir."},
     takeaway="Kritik bir değişkenin neyi temsil ettiğini tek cümleyle yaz (invariant): 'run, şu ana kadar kesintisiz süren azalma sayısıdır.' Kod bu cümleye uymuyorsa hata oradadır.")

card(id="overlap", slides="7–8", title="Örnek 2 · İki aralık çakışıyor mu?", tag="Specification",
     requirement="İki zaman aralığının çakışıp çakışmadığını söyle. Uç noktaların dahil olup olmadığı yazılmamış.",
     summary="Aynı kod, aralıkların nasıl tanımlandığına göre doğru da yanlış da olabilir. [1, 3] ve [3, 5] kapalı aralıklarsa 3 ortaktır; [1, 3) ve [3, 5) yarı açık aralıklarsa (bir toplantı 3'te biter, diğeri 3'te başlar) ortak nokta yoktur.",
     code=r'''
def overlap(a_start, a_end, b_start, b_end):
    return a_start <= b_end and b_start <= a_end

print(overlap(1, 3, 3, 5))   # yalnızca 3 ortak
print(overlap(1, 4, 2, 3))
print(overlap(1, 2, 3, 4))
''',
     questions=[
         {"q": "[1, 3] ve [3, 5] çakışıyor mu?",
          "a": "Uçlar dahilse (kapalı aralık) evet, ortak nokta 3. Bitiş hariçse hayır. Kod True döndürüyor, yani kapalı aralık varsayıyor."},
         {"q": "Aralıklar [start, end) kabul edilirse sonuç ne olur?",
          "a": "Doğru cevap False olur, kod ise True der. Kod bu sözleşmeye göre hatalıdır."},
         {"q": "Hangi operatör değişmeli: < mü, <= mü?",
          "a": "Yarı açık aralıklar için iki <= de < olmalı: a_start < b_end and b_start < a_end. Kapalı aralıklar için kod olduğu gibi doğrudur."},
         {"q": "Gereksinimde aralık türü yazılmamışsa, düzeltmeden önce ne sormalıyız?",
          "a": "Uç noktalar dahil mi (kapalı mı, yarı açık mı)? start > end gelebilir mi? start == end (boş aralık) olabilir mi? Bu cevaplar olmadan hangi kodun doğru olduğuna karar verilemez; test de yazılamaz, çünkü beklenen çıktı (oracle) bilinmiyor."},
         {"q": "Slayttaki not: \"Aralık olmazsa ne olur?\"",
          "a": "Boş aralıkta iki sürüm de yanılabilir. Yarı açık [3, 3) hiçbir noktayı içermez ama overlap_half_open(3, 3, 1, 5) True döndürür (3 < 5 ve 1 < 3). start > end olan ters bir aralık da anlamsız sonuçlar verir. Çözüm, ön koşulu sözleşmeye yazmak ve fonksiyonun başında denetlemek: start < end değilse hata ver ya da boş aralığı hiçbir şeyle çakışmıyor say."},
     ],
     fixCode=r'''
def overlap_closed(a1, a2, b1, b2):      # [a, b]: uç noktalar dahil
    return a1 <= b2 and b1 <= a2

def overlap_half_open(a1, a2, b1, b2):   # [a, b): bitiş hariç
    return a1 < b2 and b1 < a2

matrix = [((1, 3, 3, 5), True, False), ((1, 4, 2, 3), True, True), ((1, 2, 3, 4), False, False)]
for args, closed, half_open in matrix:
    ok = overlap_closed(*args) == closed and overlap_half_open(*args) == half_open
    print(args, "kapalı:", overlap_closed(*args), "yarı açık:", overlap_half_open(*args), "✓" if ok else "✗")

print("boş aralık [3, 3) ile [1, 5):", overlap_half_open(3, 3, 1, 5), "← boş aralık çakışmamalı")
''',
     check={"prompt": "Toplantı odası: 10–11 ve 11–12 toplantıları aynı odaya konabilir mi, ve bunu hangi sürüm doğru söyler?",
            "options": ["Konabilir; yarı açık sürüm (çakışma yok der)", "Konamaz; kapalı sürüm (çakışma var der)", "Konabilir; kapalı sürüm", "Karar verilemez"],
            "answer": "Konabilir; yarı açık sürüm (çakışma yok der)",
            "explanation": "Toplantılar bitiş anını içermez: 11'de biten toplantıyla 11'de başlayan çakışmaz. Bu [start, end) tanımıdır ve < kullanan sürüm False (çakışma yok) döndürür."},
     takeaway="Doğru kod, verinin nasıl tanımlandığına bağlıdır. Sınırların anlamı yazılmamışsa önce sor, sonra düzelt.")

card(id="find-first", slides="9–10", title="Örnek 3 · Binary search: ilk indeks", tag="Contract violation",
     requirement="Sıralı listede target varsa ilk geçtiği indeksi, yoksa -1 döndür.",
     summary="Kod klasik binary search: eşleşmeyi bulduğu anda döner. Liste tekrar içermiyorsa doğrudur; tekrar varsa ortadaki herhangi bir eşleşmeyi döndürebilir.",
     code=r'''
def find_first(a, target):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

print(find_first([1, 2, 2, 2, 4], 2), "← ilk 2'nin indeksi 1")
print(find_first([1, 2, 3], 2))
print(find_first([1, 2, 3], 4))
''',
     questions=[
         {"q": "Kod neden çalışıyor gibi görünüyor?",
          "a": "Tekrar eden değer yoksa bulduğu tek eşleşme zaten ilkidir. Hata yalnızca tekrar olduğunda ortaya çıkar."},
         {"q": "Counterexample?",
          "a": "a = [1, 2, 2, 2, 4], target = 2: ilk mid = 2 ve a[2] == 2 olduğu için 2 döner; sözleşme 1 ister."},
         {"q": "Düzeltme fikri nedir?",
          "a": "Eşleşmeyi bulunca durma: ans = mid ile aday olarak sakla ve solda aramaya devam et (hi = mid - 1). Döngü bitince ans en soldaki eşleşmedir."},
         {"q": "Ek soru: aynı fikir son geçişi (last occurrence) bulmak için nasıl değişir?",
          "a": "Yön ters döner: a[mid] <= target ise (eşitse ans = mid) lo = mid + 1 ile sağda aramaya devam et, değilse hi = mid - 1."},
     ],
     fixCode=r'''
def find_first(a, target):
    lo, hi = 0, len(a) - 1
    ans = -1                      # şimdiye kadar görülen en soldaki eşleşme
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] >= target:
            if a[mid] == target:
                ans = mid
            hi = mid - 1
        else:
            lo = mid + 1
    return ans

def find_last(a, target):
    lo, hi = 0, len(a) - 1
    ans = -1                      # şimdiye kadar görülen en sağdaki eşleşme
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] <= target:
            if a[mid] == target:
                ans = mid
            lo = mid + 1
        else:
            hi = mid - 1
    return ans

tests = [([], 2, -1, -1), ([2], 2, 0, 0), ([2, 2, 2], 2, 0, 2), ([1, 2, 3], 4, -1, -1), ([1, 2, 2, 2, 4], 2, 1, 3)]
for a, target, first, last in tests:
    ok = find_first(a, target) == first and find_last(a, target) == last
    print(f"{a}, {target}: ilk {find_first(a, target)}, son {find_last(a, target)}", "✓" if ok else "✗")
''',
     check={"prompt": "Hatalı find_first([2, 2, 2], 2) ne döndürür?",
            "options": ["1", "0", "2", "-1"], "answer": "1",
            "explanation": "lo = 0, hi = 2, mid = 1 ve a[1] == 2: kod hemen 1 döndürür. Sözleşme 0 ister."},
     takeaway="'Bulunca dön' yalnızca herhangi bir eşleşme istendiğinde doğrudur. 'İlk' ya da 'son' istenirse adayı sakla ve aramaya devam et.")

card(id="has-pair", slides="11–12", title="Örnek 4 · Aynı elemanı iki kez kullanmak", tag="Contract violation",
     requirement="Toplamı target olan iki farklı indeks var mı? Aynı değer iki farklı pozisyondaysa kullanılabilir; bir eleman kendisiyle eşleşemez.",
     summary="İç döngü i'den başladığı için j == i durumu da deneniyor: tek bir eleman kendisiyle toplanabiliyor.",
     code=r'''
def has_pair(nums, target):
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            if nums[i] + nums[j] == target:
                return True
    return False

print(has_pair([5], 10), "← tek eleman kendisiyle eşleşti")
print(has_pair([5, 5], 10))
print(has_pair([1, 2], 10))
''',
     questions=[
         {"q": "Minimal counterexample?",
          "a": "nums = [5], target = 10. i = j = 0 olduğunda 5 + 5 = 10 bulunur ve kod True döndürür; tek eleman olduğu için doğru cevap False."},
         {"q": "Tek karakterlik düzeltme yeterli mi?",
          "a": "range(i, ...) yerine range(i + 1, ...) yazmak (birkaç karakter, tek fikir) doğruluk için yeterlidir: j her zaman i'den büyük olur, indeksler farklıdır. [5, 5] gibi aynı değerin iki ayrı pozisyonu yine bulunur, yani 2. gereksinim de korunur."},
         {"q": "Çözüm O(n²). AI daha kısa bir O(n) çözüm önerirse ne getirir?",
          "a": "Görülen değerleri bir set'te tutar: her x için önce target - x set'te var mı bakar, sonra x'i ekler. Zaman ortalama O(n) olur ama ek bellek O(n) gerekir ve elemanların hashable olması şarttır. Sıra önemlidir: önce bakıp sonra eklemek, tek elemanın kendisiyle eşleşmesini engeller."},
     ],
     fixCode=r'''
def has_pair(nums, target):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):    # j > i: hep farklı indeks
            if nums[i] + nums[j] == target:
                return True
    return False

def has_pair_fast(nums, target):
    seen = set()
    for x in nums:
        if target - x in seen:               # önce bak,
            return True
        seen.add(x)                          # sonra ekle
    return False

edge_cases = [([5, 5], 10, True), ([5], 10, False), ([], 10, False), ([1, 9, 3], 10, True), ([3, 4], 10, False)]
for nums, target, expected in edge_cases:
    a, b = has_pair(nums, target), has_pair_fast(nums, target)
    print(nums, target, a, b, "✓" if a == b == expected else "✗")
''',
     check={"prompt": "has_pair_fast'te x'i set'e kontrolden ÖNCE eklersek has_pair_fast([5], 10) ne döndürür?",
            "options": ["True (yanlış)", "False (doğru)", "TypeError", "KeyError"], "answer": "True (yanlış)",
            "explanation": "5 eklendikten sonra 10 - 5 = 5 set'te bulunur; eleman yine kendisiyle eşleşmiş olur. Sıra, sözleşmenin bir parçasıdır."},
     takeaway="'Farklı indeks' gibi bir gereksinim kodda döngü sınırına dönüşür; sınırları gereksinimle tek tek karşılaştır.")

card(id="sprint-avg", slides="13–14", title="Mini sprint A · Ortalama", tag="Specification",
     requirement="Bir sayı listesinin ortalamasını döndür.",
     summary="Boş liste için ne olacağı yazılmamış. Kod da bu durumu düşünmüyor.",
     code=r'''
def avg(xs):
    total = 0
    for x in xs:
        total += x
    return total / len(xs)

print(avg([2, 4, 6]))
try:
    print(avg([]))
except ZeroDivisionError as error:
    print("avg([]) →", type(error).__name__)
''',
     questions=[
         {"q": "Counterexample, kök neden ve minimal repair?",
          "a": "avg([]) → ZeroDivisionError, çünkü len(xs) 0. Düzeltme sözleşmeye bağlı: boş liste yasaksa açık bir ValueError ver; 'ortalama yok' anlamında None döndür; ya da gerçekten uygunsa 0.0 döndür. 0.0 tehlikelidir: ortalaması gerçekten 0 olan bir listeyle karışır."},
     ],
     fixCode=r'''
def avg(xs):
    if not xs:
        raise ValueError("boş listenin ortalaması yok")
    return sum(xs) / len(xs)

def avg_or_none(xs):
    return sum(xs) / len(xs) if xs else None

print(avg([2, 4, 6]), avg_or_none([]))
try:
    avg([])
except ValueError as error:
    print("ValueError:", error)
''',
     takeaway="Boş girdi neredeyse her fonksiyon için bir sınır durumudur. Ne olacağını sözleşmeye yaz.")

card(id="sprint-negative", slides="13–14", title="Mini sprint B · İlk negatif", tag="State / invariant",
     requirement="Listedeki ilk negatif sayıyı döndür.",
     summary="Döngü bitince x son elemanı tutar; 'bir şey bulundu mu' bilgisi kaybolur.",
     code=r'''
def first_negative(xs):
    for x in xs:
        if x < 0:
            break
    return x

print(first_negative([3, -1, -5]))
print(first_negative([2, 4, 6]), "← negatif yok ama 6 döndü")
try:
    first_negative([])
except NameError as error:
    print("first_negative([]) →", type(error).__name__)
''',
     questions=[
         {"q": "Negatif hiç yoksa ne olur?",
          "a": "[2, 4, 6] için 6 döner: break hiç çalışmaz ve x döngünün son değeri olarak kalır. Sonuç makul görünen ama yanlış bir sayıdır."},
         {"q": "Slaytta olmayan bir sınır daha var mı?",
          "a": "Boş liste: döngü hiç dönmez, x hiç tanımlanmaz ve return x satırı UnboundLocalError verir (NameError'ın alt türü)."},
         {"q": "Minimal repair?",
          "a": "Bulunca hemen return x; döngüden sonra açık bir 'bulunamadı' sonucu: return None. Alternatif: found bayrağı."},
     ],
     fixCode=r'''
def first_negative(xs):
    for x in xs:
        if x < 0:
            return x
    return None

for xs in ([3, -1, -5], [2, 4, 6], []):
    print(xs, "→", first_negative(xs))
''',
     check={"prompt": "Hatalı first_negative([7]) ne döndürür?",
            "options": ["7", "None", "-1", "UnboundLocalError"], "answer": "7",
            "explanation": "Döngü bir kez döner, x = 7 olur ve break çalışmaz; return x 7 döndürür."},
     takeaway="Döngü değişkeni döngüden sonra 'son bakılan eleman'dır, 'aranan eleman' değil.")

card(id="sprint-palindrome", slides="13–14", title="Mini sprint C · Palindrom", tag="Specification",
     requirement="Metin palindrom mu (tersten okunuşu aynı mı)?",
     summary="Büyük/küçük harfin ve boşlukların sayılıp sayılmayacağı yazılmamış. Kod ham metni karşılaştırıyor.",
     code=r'''
def pal(s):
    return s == s[::-1]

print(pal("kayak"))
print(pal("Kayak"))
print(pal("Never odd or even"))
''',
     questions=[
         {"q": "Counterexample ve kök neden?",
          "a": "\"Never odd or even\" → False. Harfler büyük-küçük farkı ve boşluklar yok sayılınca palindromdur. Kök neden kodda değil sözleşmede: normalizasyon isteniyor mu, yazılmamış."},
         {"q": "Minimal repair?",
          "a": "Sözleşme isterse önce normalize et: küçük harfe çevir ve harf/rakam dışındaki karakterleri at, sonra karşılaştır. Türkçe uyarısı: Python'un lower()'ı Türkçe I/ı kuralını bilmez, \"I\".lower() \"i\" verir."},
     ],
     fixCode=r'''
def pal(s):
    cleaned = "".join(ch.lower() for ch in s if ch.isalnum())
    return cleaned == cleaned[::-1]

for text in ("kayak", "Kayak", "Never odd or even", "Python"):
    print(repr(text), pal(text))
print("I".lower())
''',
     takeaway="Çoğu hata yanlış Python değil, tanımlanmamış bir durum, eksik bir sözleşme ya da yanlış bir durum modelidir.")

# ============================================================ 02 Testing & Edge Cases
part("testing", "02 · Testing & Edge Cases",
     "Test, örnek girdilerle kodu denemek değil, kodu bozabilecek girdileri bilinçli seçmektir. Beklenen çıktıyı (oracle) sen belirlersin; AI'ın verdiği test listesi kanıt değildir.")

card(id="lenses", slides="16", title="Test tasarımında 5 lens", tag="Yöntem",
     summary="Her örnekte bu beş sorudan en az üçünü sor. Hepsinin bu sunumdan bir örneği var.",
     table={"head": ["Lens", "Ne sorar?", "Bu sunumdan örnek"],
            "rows": [
                ["Boundary (sınır)", "0, 1, n-1, n; eşitlik; boş veri", "moving_avg'de len(xs) == k"],
                ["Equivalence class (denklik sınıfı)", "Aynı davranışı beklediğin girdi grupları; her gruptan bir temsilci yeter", "normalize: artan, karışık işaretli, hepsi eşit, boş"],
                ["Adversarial (saldırgan)", "Kodu özellikle bozmak için seçilmiş girdi", "normalize([5, 5, 5])"],
                ["Property (özellik)", "Tek bir örnek değil, her geçerli girdi için doğru olması gereken kural", "Çıktıların en küçüğü 0, en büyüğü 1"],
                ["Metamorphic (dönüşüm)", "Girdiyi değiştirince çıktı nasıl değişmeli?", "rotate(rotate(xs, a), b) == rotate(xs, a + b)"],
            ]},
     takeaway="Testin değeri, seçtiğin girdilerin kodu bozma ihtimaline bağlıdır. Beklenen çıktıyı kodu çalıştırmadan, gereksinimden çıkar.")

card(id="moving-avg", slides="17–18", title="Örnek 5 · Hareketli ortalama: off-by-one", tag="Off-by-one",
     requirement="xs listesinde k uzunluğundaki her ardışık pencerenin ortalamasını döndür.",
     summary="n elemanlı listede k uzunluğunda n - k + 1 pencere vardır. Kod bir eksik pencere üretiyor; bu hata ancak sınırda görünür.",
     code=r'''
def moving_avg(xs, k):
    result = []
    for i in range(len(xs) - k):
        window = xs[i:i+k]
        result.append(sum(window) / k)
    return result

print(moving_avg([1, 2, 3], 3), "← beklenen [2.0]")
print(moving_avg([1, 2, 3, 4], 3), "← beklenen [2.0, 3.0]")
print(moving_avg([1, 2, 3], 1), "← beklenen [1.0, 2.0, 3.0]")
''',
     questions=[
         {"q": "len(xs) == k olduğunda kaç pencere olmalı?",
          "a": "Bir: listenin tamamı. Kod range(0) üretir ve boş liste döndürür."},
         {"q": "len(xs) == k + 1 olduğunda?",
          "a": "İki. Kod yalnızca birini üretir; son pencere hep eksik kalır."},
         {"q": "k = 1 bir boundary test midir?",
          "a": "Evet: en küçük anlamlı pencere. Her eleman kendi penceresidir, sonuç n eleman olmalı. Kod n - 1 üretir ve hatayı hemen gösterir."},
         {"q": "Beklenen pencere sayısı formülü?",
          "a": "max(0, n - k + 1). Düzeltme: range(len(xs) - k + 1)."},
         {"q": "k = 0, k > len(xs), k < 0 durumlarında sözleşme ne demeli?",
          "a": "k = 0'da düzeltilmiş kod boş pencerelerin toplamını 0'a böler: ZeroDivisionError. k > len(xs) için range negatif olur ve [] döner; bu makul bir sonuçtur. k < 0'da kod hata vermeden anlamsız sayılar üretir (en tehlikelisi). Öneri: k < 1 ise ValueError, k > len(xs) ise []. Sözleşmede yazılmalı."},
     ],
     fixCode=r'''
def moving_avg(xs, k):
    result = []
    for i in range(len(xs) - k + 1):
        window = xs[i:i+k]
        result.append(sum(window) / k)
    return result

tests = [(([1, 2, 3], 3), [2.0]), (([1, 2, 3, 4], 3), [2.0, 3.0]), (([1, 2, 3], 1), [1.0, 2.0, 3.0]), (([1, 2], 5), [])]
for (xs, k), expected in tests:
    got = moving_avg(xs, k)
    print(f"moving_avg({xs}, {k}) = {got}", "✓" if got == expected else "✗")

print("k = -1:", moving_avg([1, 2, 3], -1), "← hata yok, ama anlamsız")
try:
    moving_avg([1, 2, 3], 0)
except ZeroDivisionError as error:
    print("k = 0:", type(error).__name__)
''',
     check={"prompt": "n = 10 ve k = 4 için kaç pencere olmalı?",
            "options": ["7", "6", "10", "4"], "answer": "7",
            "explanation": "n - k + 1 = 10 - 4 + 1 = 7. İlk pencere 0. indekste, son pencere 6. indekste başlar."},
     takeaway="Off-by-one hataları ortadaki değerlerde değil sınırlarda görünür: n == k ve n == k + 1 testleri bu hatayı yakalar.")

card(id="normalize", slides="19–20", title="Örnek 6 · Min–max normalizasyonu", tag="Specification",
     requirement="Listeyi en küçük değer 0, en büyük değer 1 olacak biçimde ölçekle.",
     summary="'Normal' veriyle her test geçer. Hata, hi - lo farkının 0 olduğu durumda ve boş listede ortaya çıkar.",
     code=r'''
def normalize(xs):
    lo = min(xs)
    hi = max(xs)
    return [(x - lo) / (hi - lo) for x in xs]

print(normalize([1, 2, 3]))        # artan farklı değerler
print(normalize([-2, 0, 2]))       # negatif ve pozitif
for xs in ([5, 5, 5], []):         # hepsi eşit, boş
    try:
        normalize(xs)
    except (ZeroDivisionError, ValueError) as error:
        print(xs, "→", type(error).__name__)
''',
     questions=[
         {"q": "Dört test sınıfı ve sonuçları?",
          "a": "Artan farklı değerler ve karışık işaretli değerler doğru çalışır. Hepsi eşit ([5, 5, 5]) → ZeroDivisionError (hi - lo = 0). Boş liste → ValueError (min() boş listede hata verir)."},
         {"q": "Property fikri?",
          "a": "Değerler farklıysa çıktının en küçüğü 0, en büyüğü 1 olmalı ve her çıktı 0 ile 1 arasında kalmalı. Bu kural her geçerli girdi için sınanabilir."},
         {"q": "Tüm değerler eşitse A ([0, 0, ...]), B ([0.5, 0.5, ...]) ya da C (ValueError): hangisi doğru?",
          "a": "Tek bir doğru yok; sistemin sözleşmesine hangisinin uyduğu sorulur. A 'hepsi en düşük seviyede' der; sonraki adım 0'ı 'en kötü' sayıyorsa yanıltır. B 'hepsi ortada' der; tarafsız ama gerçek bir ölçüm değildir. C kararı çağırana bırakır ve sessiz hatayı önler. Hangisini seçersen sözleşmeye yaz ve bir testle sabitle."},
     ],
     fixCode=r'''
def normalize(xs):
    """Ön koşul: en az iki farklı değer. Aksi hâlde ValueError (Seçenek C)."""
    if not xs:
        raise ValueError("boş liste")
    lo, hi = min(xs), max(xs)
    if hi == lo:
        raise ValueError("tüm değerler eşit; ölçek tanımsız")
    return [(x - lo) / (hi - lo) for x in xs]

for xs in ([1, 2, 3], [-2, 0, 2], [10, 7, 4, 7]):
    result = normalize(xs)
    print(result, "özellik:", min(result) == 0.0 and max(result) == 1.0)
try:
    normalize([5, 5, 5])
except ValueError as error:
    print("[5, 5, 5] → ValueError:", error)
''',
     check={"prompt": "Hangi girdi 'çıktının en küçüğü 0, en büyüğü 1' özelliğini sınamaya uygun DEĞİLDİR?",
            "options": ["[7, 7]", "[1, 2, 3]", "[-5, 5]", "[0, 10, 5]"], "answer": "[7, 7]",
            "explanation": "Bütün değerler eşitse ölçek tanımsızdır; özellik yalnızca en az iki farklı değer için anlamlıdır. Bu girdi ayrı bir sözleşme kararı ister."},
     takeaway="Sınır durumunda 'tek doğru' yoktur; bir sözleşme kararı vardır. Kararı yaz ve test et.")

card(id="valid", slides="21–22", title="Örnek 7 · Mantıksal öncelik", tag="Operator precedence",
     requirement="Şifre en az 8 karakter olmalı VE (rakam içermeli VEYA özel karakter içermeli).",
     summary="Doğal dildeki parantez koda geçmemiş. Python'da and, or'dan önce değerlendirilir; kod aslında (uzunluk ve rakam) ya da özel karakter diyor.",
     code=r'''
from itertools import product

def valid_ai(length_ok, has_digit, has_special):
    return length_ok and has_digit or has_special

def valid(length_ok, has_digit, has_special):
    return length_ok and (has_digit or has_special)

print("uzunluk rakam özel | AI    doğru")
for row in product([False, True], repeat=3):
    mark = "  ← farklı" if valid_ai(*row) != valid(*row) else ""
    line = " ".join(str(v).ljust(5) for v in row) + " | " + str(valid_ai(*row)).ljust(5) + " " + str(valid(*row)) + mark
    print(line)
''',
     questions=[
         {"q": "Hangi girdide kod yanlış kabul verir?",
          "a": "length_ok=False, has_digit=False, has_special=True: kısa bir şifre yalnızca özel karakter içerdiği için kabul edilir. Doğruluk tablosu ikinci bir yanlış satır da gösterir: length_ok=False, has_digit=True, has_special=True."},
         {"q": "İfade Python'da hangi sırayla değerlendirilir?",
          "a": "Öncelik not > and > or. Yani length_ok and has_digit or has_special, (length_ok and has_digit) or has_special demektir."},
         {"q": "Doğal dilde parantez nerede?",
          "a": "'VE (... VEYA ...)': uzunluk koşulu her durumda gerekli, VEYA yalnızca rakam ile özel karakter arasında. Kod: length_ok and (has_digit or has_special)."},
         {"q": "De Morgan ile tersi nasıl yazılır?",
          "a": "not (L and (D or S)) = (not L) or (not (D or S)) = (not L) or (not D and not S). Geçersiz olma koşulu: kısa ya da hem rakamsız hem özel karaktersiz."},
         {"q": "Bütün girdileri denemek (exhaustive enumeration) ne zaman makul, ne zaman imkânsız?",
          "a": "Girdi uzayı küçük ve sonluysa makul: 3 bool = 8 satır, birkaç değerli bir enum. Tam sayılar, metinler ya da listeler gibi sınırsız ya da dev uzaylarda imkânsızdır; orada sınır, denklik sınıfı ve özellik testleri kullanılır."},
     ],
     fixCode=r'''
from itertools import product

def valid(length_ok, has_digit, has_special):
    return length_ok and (has_digit or has_special)

def invalid(length_ok, has_digit, has_special):
    return (not length_ok) or (not has_digit and not has_special)

rows = list(product([False, True], repeat=3))
agree = sum(valid(*row) != invalid(*row) for row in rows)
print(f"{agree}/{len(rows)} satırda valid ile invalid birbirinin tersi")
print("kabul edilenler:", [row for row in rows if valid(*row)])
''',
     check={"prompt": "Python not a or b and c ifadesini nasıl gruplar?",
            "options": ["(not a) or (b and c)", "not (a or b) and c", "((not a) or b) and c", "not (a or (b and c))"],
            "answer": "(not a) or (b and c)",
            "explanation": "Öncelik not > and > or: önce not a, sonra b and c, en son or."},
     takeaway="Gereksinimdeki parantezi koda da yaz; okuyanın öncelik kuralını hatırlamasına güvenme. Küçük bool uzaylarında bütün doğruluk tablosunu test et.")

card(id="remove-negatives", slides="23–24", title="Örnek 8 · Listeyi gezerken listeyi değiştirmek", tag="Side effect / mutation",
     requirement="Listeden negatif sayıları çıkar.",
     summary="for döngüsü bir sayaçla ilerler. Eleman silinince sonrakiler sola kayar ve sayaç bir sonrakine geçtiği için bir eleman atlanır. Üstelik fonksiyon çağıranın listesini de değiştirir.",
     code=r'''
def remove_negatives(xs):
    for x in xs:
        if x < 0:
            xs.remove(x)
    return xs

data = [-1, -2, 3]
result = remove_negatives(data)
print("sonuç:", result, "← -2 atlandı")
print("çağıranın listesi:", data, "| aynı nesne mi?", result is data)
''',
     questions=[
         {"q": "[-1, -2, 3] sonucunu elle izle.",
          "a": "1. adım: indeks 0'da -1 var, silinir; liste [-2, 3] olur. 2. adım: döngü indeks 1'e geçer, orada artık 3 var. -2 hiç kontrol edilmez. Sonuç: [-2, 3]."},
         {"q": "Hangi eleman neden atlanır?",
          "a": "Silinen elemandan hemen sonraki eleman: silme onu sola kaydırır, döngünün sayacı ise ilerler. Ardışık negatiflerde ikincisi hep atlanır."},
         {"q": "Fonksiyon input listesini değiştiriyor mu?",
          "a": "Evet. Döndürdüğü liste ile çağıranın listesi aynı nesnedir (result is data → True). Çağıran listesinin değiştiğini fark etmeyebilir."},
         {"q": "Üç düzeltme aynı mı?",
          "a": "Çıktıları aynı, davranışları farklı. Yeni liste (list comprehension) girdiye dokunmaz. Kopya üzerinde dolaşmak (xs[:]) ve tersten indekslemek doğru sonucu verir ama girdiyi yine değiştirir. Review'da yalnızca çıktıyı değil, girdinin değişip değişmediğini de belirt."},
     ],
     fixCode=r'''
def new_list(xs):
    return [x for x in xs if x >= 0]

def iterate_copy(xs):
    for x in xs[:]:
        if x < 0:
            xs.remove(x)
    return xs

def reverse_index(xs):
    for i in range(len(xs) - 1, -1, -1):
        if xs[i] < 0:
            xs.pop(i)
    return xs

for repair in (new_list, iterate_copy, reverse_index):
    data = [-1, -2, 3, -4]
    result = repair(data)
    print(f"{repair.__name__}: sonuç {result}, girdi {data}", "(girdi değişmedi)" if data == [-1, -2, 3, -4] else "(girdi değişti)")
''',
     check={"prompt": "Hatalı remove_negatives([-1, 2, -3, -4]) ne döndürür?",
            "options": ["[2, -4]", "[2]", "[2, -3, -4]", "[-4]"], "answer": "[2, -4]",
            "explanation": "-1 silinir ([2, -3, -4]); sayaç 1'e geçer, -3 silinir ([2, -4]); sayaç 2'ye geçer ama liste 2 elemanlı, döngü biter. -4 atlanır."},
     takeaway="Dolaştığın listeyi değiştirme. Yeni bir liste kur ya da girdiyi değiştirdiğini açıkça belgele.")

card(id="lab-run", slides="25–26", title="Test laboratuvarı · En uzun artan ardışık dizi", tag="Test tasarımı",
     requirement="Listedeki en uzun, kesintisiz ve sıkı artan (her eleman bir öncekinden büyük) dizinin uzunluğunu döndür.",
     summary="Bu kez kod yok: önce beklenen çıktıları (oracle) belirle, sonra eksik test sınıflarını bul. Aşağıdaki kod oracle'ı bir uygulamayla ve bir özellik testiyle doğruluyor.",
     questions=[
         {"q": "Altı girdinin beklenen çıktıları?",
          "a": "[] → 0, [5] → 1, [1, 2, 3, 4] → 4, [4, 3, 2, 1] → 1, [1, 2, 2, 3] → 2, [5, 1, 2, 3, 0, 1] → 3."},
         {"q": "[1, 2, 2, 3] neden 3 değil 2?",
          "a": "'Sıkı artan' eşitliği kabul etmez: 2'den 2'ye geçiş zinciri böler. En uzun dizi [1, 2] ya da [2, 3], uzunluk 2."},
         {"q": "Bu test setinde eksik olan sınıflar?",
          "a": "Negatif sayılar ([-3, -2, -1] → 3), hepsi eşit ([1, 1, 1] → 1), dizi sonda ([5, 4, 1, 2, 3, 4] → 4), dizi başta ([1, 2, 3, 0] → 3), eşit uzunlukta iki dizi ([1, 2, 0, 1] → 2)."},
         {"q": "Hangi özellik her girdide doğru olmalı?",
          "a": "0 ≤ cevap ≤ len(xs); boş olmayan listede cevap ≥ 1; liste sıralı ve tekrarsızsa cevap len(xs)."},
     ],
     fixCode=r'''
import random

def longest_increasing_run(xs):
    if not xs:
        return 0
    best = run = 1
    for i in range(1, len(xs)):
        run = run + 1 if xs[i] > xs[i - 1] else 1
        best = max(best, run)
    return best

oracle = [([], 0), ([5], 1), ([1, 2, 3, 4], 4), ([4, 3, 2, 1], 1), ([1, 2, 2, 3], 2), ([5, 1, 2, 3, 0, 1], 3),
          ([-3, -2, -1], 3), ([1, 1, 1], 1), ([5, 4, 1, 2, 3, 4], 4), ([1, 2, 3, 0], 3)]
for xs, expected in oracle:
    got = longest_increasing_run(xs)
    print(f"{xs} → {got}", "✓" if got == expected else f"✗ beklenen {expected}")

random.seed(1)
ok = True
for _ in range(500):
    xs = [random.randint(-5, 5) for _ in range(random.randint(0, 8))]
    answer = longest_increasing_run(xs)
    ok = ok and 0 <= answer <= len(xs) and (answer >= 1 or not xs)
print("özellik 500 rastgele listede:", "tuttu" if ok else "BOZULDU")
''',
     check={"prompt": "[1, 3, 2, 4, 6, 5] için cevap kaçtır?",
            "options": ["3", "4", "2", "6"], "answer": "3",
            "explanation": "Diziler: [1, 3] (2), [2, 4, 6] (3), [5] (1). En uzunu 3."},
     takeaway="Kodu görmeden önce oracle'ı yaz. Testi koddan türetirsen kodun hatasını da teste kopyalarsın.")

# ============================================================ 03 AI Code Review
part("review", "03 · AI Code Review",
     "Doğruluk tek başına yetmez: karmaşıklık, yan etkiler ve bakım kolaylığı da davranışın parçasıdır. Görev, kodu kabul etmeden önce davranışını kanıtlamaktır.")

card(id="is-prime", slides="28–29", title="Örnek 9 · is_prime: iki küçük sınır hatası", tag="Off-by-one",
     requirement="n asal sayıysa True döndür.",
     summary="İki ayrı sınır hatası var: 2'den küçük sayılar hiç denetlenmiyor ve karekök sınırı range'e dahil edilmiyor.",
     code=r'''
def is_prime(n):
    for d in range(2, int(n ** 0.5)):
        if n % d == 0:
            return False
    return True

for n in (1, 4, 9, 25, 2, 3, 5):
    print(n, is_prime(n))
print("n = 4 için denenen bölenler:", list(range(2, int(4 ** 0.5))))
''',
     questions=[
         {"q": "n = 1 için ne olur?",
          "a": "int(1 ** 0.5) = 1, range(2, 1) boş; döngü hiç çalışmaz ve True döner. 1 asal değildir. 0 ve negatif sayılar da asal sayılır."},
         {"q": "n = 4 için range hangi değerleri üretir?",
          "a": "int(4 ** 0.5) = 2, range(2, 2) boş: hiçbir bölen denenmez, 4 asal sanılır. 9, 25, 49 gibi bütün asal kareleri aynı biçimde kaçar."},
         {"q": "Karekök sınırı dahil mi olmalı?",
          "a": "Evet. n = p · p ise tek bölen tam kareköktür; range'in üst sınırı hariç olduğu için int(n ** 0.5) + 1 yazılmalı. Büyük sayılarda n ** 0.5 float yuvarlaması yapabilir; math.isqrt(n) tam sayı karekökü verdiği için daha güvenlidir."},
     ],
     fixCode=r'''
import math

def is_prime(n):
    if n < 2:
        return False
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            return False
    return True

suite = [([-3, -1, 0, 1], False), ([2, 3], True), ([4, 9, 25, 49], False), ([5, 7, 11], True)]
for numbers, expected in suite:
    results = [is_prime(n) for n in numbers]
    print(numbers, results, "✓" if all(r == expected for r in results) else "✗")
''',
     check={"prompt": "Hatalı is_prime(49) ne döndürür?",
            "options": ["True (yanlış)", "False (doğru)", "ZeroDivisionError", "ValueError"], "answer": "True (yanlış)",
            "explanation": "int(49 ** 0.5) = 7, range(2, 7) yalnızca 2–6'yı dener. 49'un tek asal böleni 7 hiç denenmez."},
     takeaway="Sınır değerleri (0, 1, 2 ve tam kareler) her zaman ayrı bir test sınıfıdır. Karmaşıklığı da sor: deneme bölmesi yaklaşık O(√n).")

card(id="rotate", slides="30–31", title="Örnek 10 · rotate_right", tag="Boundary",
     requirement="Listeyi k adım sağa döndür (son elemanlar başa geçer).",
     summary="Normal örneklerde kusursuz çalışır; boş listede modülo sıfıra bölme hatası verir.",
     code=r'''
def rotate_right(xs, k):
    k = k % len(xs)
    return xs[-k:] + xs[:-k]

print(rotate_right([1, 2, 3, 4], 1))
print(rotate_right([1, 2, 3, 4], 5), "← k > len: modülo sayesinde 1 ile aynı")
print(rotate_right([1, 2, 3, 4], 0), "← k = 0: tesadüfen doğru")
print("xs[-0:] =", [1, 2, 3, 4][-0:], "| xs[:-0] =", [1, 2, 3, 4][:-0])
try:
    rotate_right([], 3)
except ZeroDivisionError as error:
    print("rotate_right([], 3) →", type(error).__name__)
''',
     questions=[
         {"q": "k > len(xs) doğru yönetiliyor mu?",
          "a": "Evet: k % len(xs) fazla turları atar; 4 elemanlı listede 5 adım 1 adımla aynıdır."},
         {"q": "k = 0 için slicing ne üretir?",
          "a": "-0 ile 0 aynı sayıdır: xs[-0:] bütün liste, xs[:-0] ise xs[:0], yani boş liste. Toplam yine bütün liste olur; sonuç tesadüfen doğrudur. Düzeltilmiş koddaki 'if k == 0' satırı davranışı değiştirmez, niyeti açık eder ve bu tuzağa güvenmeyi bırakır."},
         {"q": "xs = [] olursa?",
          "a": "len(xs) = 0 olduğu için k % 0 ZeroDivisionError verir. Boş liste kontrolü modülodan önce yapılmalı."},
         {"q": "Negatif k ne yapar?",
          "a": "Python'da -1 % 4 = 3 olduğundan sağa 3 adım, yani sola 1 adım döner. Mantıklı bir anlam ama sözleşmede yazılmalı."},
     ],
     fixCode=r'''
def rotate_right(xs, k):
    if not xs:
        return []
    k = k % len(xs)
    if k == 0:
        return xs[:]
    return xs[-k:] + xs[:-k]

lists = [[1, 2, 3, 4], [7], ["a", "b", "c"]]
ok = True
for xs in lists:
    original = xs[:]
    for a in range(-3, 8):
        out = rotate_right(xs, a)
        ok = ok and len(out) == len(xs) and sorted(out) == sorted(xs)
        for b in range(0, 5):
            ok = ok and rotate_right(rotate_right(xs, a), b) == rotate_right(xs, a + b)
    ok = ok and rotate_right(xs, len(xs)) == xs and xs == original
print("özellikler (uzunluk, aynı elemanlar, len kadar döndürme, a + b):", ok)
print(rotate_right([], 3), rotate_right([1, 2, 3], -1))
''',
     check={"prompt": "rotate_right([1, 2, 3], -1) ne döndürür?",
            "options": ["[2, 3, 1]", "[3, 1, 2]", "[1, 2, 3]", "ZeroDivisionError"], "answer": "[2, 3, 1]",
            "explanation": "-1 % 3 = 2; sağa 2 adım döndürmek sola 1 adım döndürmekle aynıdır: [2, 3, 1]."},
     takeaway="Özellikler (uzunluk korunur, elemanlar aynı kalır, a ve b adımı a + b adıma eşittir) tek tek örneklerden çok daha fazla girdiyi denetler.")

card(id="first-repeat", slides="32", title="Örnek 11 · İki doğru çözüm: hangisini seçersin?", tag="Complexity",
     requirement="Listede ikinci kez görülen ilk değeri döndür; yoksa None.",
     summary="İki çözüm de doğru ve aynı sonucu veriyor. A iç içe döngüyle O(n²) zaman ve O(1) ek bellek; B set ile ortalama O(n) zaman ve O(n) ek bellek kullanıyor.",
     code=r'''
def first_repeat_a(xs):
    for i in range(len(xs)):
        for j in range(i):
            if xs[i] == xs[j]:
                return xs[i]
    return None

def first_repeat_b(xs):
    seen = set()
    for x in xs:
        if x in seen:
            return x
        seen.add(x)
    return None

for xs in ([3, 1, 4, 1, 5, 3], [1, 2, 3], []):
    print(xs, first_repeat_a(xs), first_repeat_b(xs))

print("listelerden oluşan liste:", first_repeat_a([[1], [2], [1]]))
try:
    first_repeat_b([[1], [2], [1]])
except TypeError as error:
    print("B →", type(error).__name__, error)
''',
     questions=[
         {"q": "'Daha hızlı' her zaman 'daha iyi' midir?",
          "a": "Hayır. Liste küçükse fark ölçülemez ve A daha basittir. Bellek çok kısıtlıysa A ek bellek kullanmaz. Elemanlar hashable değilse (ör. listeler) B hiç çalışmaz: TypeError. Liste büyük ve elemanlar sayı ya da metinse B açık ara iyidir."},
         {"q": "Fark ne kadar büyük?",
          "a": "Tekrarsız 1000 elemanlı listede A yaklaşık 500 bin karşılaştırma yapar (n(n-1)/2), B 1000 set araması. Aşağıdaki düzeltilmiş kod bu sayıları sayarak gösteriyor."},
         {"q": "Review'da hangi soruları sorarsın?",
          "a": "Girdi ne kadar büyüyebilir? Bellek sınırı var mı? Elemanların türü ne (hashable mı)? Fonksiyon ne sıklıkla çağrılıyor?"},
     ],
     fixCode=r'''
def count_a(xs):
    comparisons = 0
    for i in range(len(xs)):
        for j in range(i):
            comparisons += 1
            if xs[i] == xs[j]:
                return comparisons
    return comparisons

def count_b(xs):
    lookups = 0
    seen = set()
    for x in xs:
        lookups += 1
        if x in seen:
            return lookups
        seen.add(x)
    return lookups

for n in (10, 100, 1000):
    xs = list(range(n))           # tekrarsız: en kötü durum
    print(f"n = {n}: A {count_a(xs)} karşılaştırma, B {count_b(xs)} arama")
''',
     check={"prompt": "first_repeat_b([[1], [1]]) ne yapar?",
            "options": ["TypeError verir", "[1] döndürür", "None döndürür", "KeyError verir"], "answer": "TypeError verir",
            "explanation": "Listeler değiştirilebilir olduğu için hashable değildir; set'e eklenemez (unhashable type: 'list'). A ise == ile karşılaştırdığı için [1] döndürür."},
     takeaway="Karmaşıklık kararı bağlama bağlıdır: girdi boyutu, bellek ve veri türü sorulmadan 'daha hızlı olan daha iyi' denemez.")

card(id="longest-run", slides="33", title="Örnek 12 · AI'ın 'en uzun artan dizi' kodu", tag="Off-by-one",
     requirement="Test laboratuvarındaki fonksiyonun aynısı: en uzun sıkı artan ardışık dizinin eleman sayısı.",
     summary="Kod artış adımlarını (kenarları) sayıyor, elemanları değil. Bu yüzden her sonuç bir eksik çıkıyor.",
     code=r'''
def longest_run(xs):
    best = 0
    run = 0
    for i in range(1, len(xs)):
        if xs[i] > xs[i-1]:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best

for xs in ([1, 2, 3], [5], [], [5, 1, 2, 3, 0, 1]):
    print(xs, longest_run(xs))
''',
     questions=[
         {"q": "Fonksiyon eleman sayısını mı, artış sayısını mı döndürüyor?",
          "a": "Artış sayısını: [1, 2, 3] içinde iki artış (1→2, 2→3) var ve kod 2 döndürüyor. Sözleşme eleman sayısını, yani 3'ü istiyor."},
         {"q": "[1, 2, 3] ve [5] için beklenen?",
          "a": "3 ve 1. Kod 2 ve 0 döndürüyor."},
         {"q": "Boş liste sözleşmesi?",
          "a": "Laboratuvardaki oracle'a göre 0. Kod 0 döndürüyor, ama bu doğru sebepten değil; düzeltmede boş liste ayrıca ele alınmalı."},
         {"q": "Düzeltme?",
          "a": "Eleman sayarken her dizi tek elemanla başlar: boş liste için 0 döndür, değilse best = run = 1 ile başla ve dizi kırılınca run = 1 yap. Not: sözleşme 'artış sayısı' olsaydı AI'ın kodu doğru olurdu; yine bir tanım sorunu."},
     ],
     fixCode=r'''
def longest_run(xs):
    if not xs:
        return 0
    best = run = 1
    for i in range(1, len(xs)):
        if xs[i] > xs[i-1]:
            run += 1
            best = max(best, run)
        else:
            run = 1
    return best

oracle = [([], 0), ([5], 1), ([1, 2, 3, 4], 4), ([4, 3, 2, 1], 1), ([1, 2, 2, 3], 2), ([5, 1, 2, 3, 0, 1], 3)]
for xs, expected in oracle:
    got = longest_run(xs)
    print(f"{xs} → {got}", "✓" if got == expected else f"✗ beklenen {expected}")
''',
     check={"prompt": "Boş olmayan her listede AI'ın sonucu ile doğru sonuç arasındaki fark kaçtır?",
            "options": ["Her zaman 1", "Her zaman 0", "Her zaman 2", "Listeye göre değişir"], "answer": "Her zaman 1",
            "explanation": "k elemanlı bir artan dizide k - 1 artış vardır. AI en uzun dizinin artış sayısını döndürdüğü için sonuç hep bir eksiktir."},
     takeaway="Sayaçlarda 'neyi sayıyorum?' sorusu off-by-one hatalarının çoğunu önler: elemanları mı, aralarındaki geçişleri mi?")

card(id="rate-limiter", slides="34–36, 47", title="Final challenge · Kayan pencereli istek sınırlayıcı", tag="State / invariant",
     requirement="Bir kullanıcı herhangi bir 60 saniyelik pencerede en fazla 5 istek gönderebilir. Zaman damgaları artan sırada. 6. istek bir pencerede oluşursa ilk ihlal zamanını, yoksa None döndür.",
     summary="AI'ın çözümü pencereyi ilk isteğe sabitliyor ve pencere taşınca sayacı 1'e indiriyor. Oysa 'herhangi bir 60 saniye' her yeni istekle birlikte kayar; taşma anında son 60 saniyedeki eski istekler hâlâ sayılmalıdır.",
     code=r'''
def first_violation_ai(timestamps, limit=5, window=60):
    count = 0
    start = timestamps[0]
    for t in timestamps:
        if t - start <= window:
            count += 1
        else:
            start = t
            count = 1
        if count > limit:
            return t
    return None

suite = [[0, 10, 20, 30, 40], [0, 10, 20, 30, 40, 50], [0, 60, 120, 180, 240, 300],
         [0, 20, 40, 61, 62, 63], [1, 2, 3, 100, 101, 102], [0, 10, 50, 55, 58, 65, 70]]
for timestamps in suite:
    print(timestamps, "→", first_violation_ai(timestamps))
try:
    first_violation_ai([])
except IndexError as error:
    print("[] →", type(error).__name__)
''',
     questions=[
         {"q": "Pencere neden yalnızca 'start' noktasından başlamak zorunda değil?",
          "a": "'Herhangi bir 60 saniyelik pencere' her an için geriye doğru 60 saniyeyi kapsar. Pencere sabit bloklara bölünmez; her yeni istekte sağa kayar."},
         {"q": "Pencere taşınca eski ama hâlâ geçerli istekler ne olur?",
          "a": "AI sayacı 1'e indirip hepsini unutuyor. [0, 10, 50, 55, 58, 65, 70] girdisinde 65'te pencere 0'dan taşar ve sayaç sıfırlanır; ama 70 anında son 60 saniyede 10, 50, 55, 58, 65, 70 olmak üzere 6 istek vardır. Doğru cevap 70, AI None der."},
         {"q": "60. saniye sınırı nasıl tanımlanmalı?",
          "a": "Sözleşme karar vermeli: [t - 60, t] kapalı pencere mi (60 saniye önceki istek dahil), yoksa (t - 60, t] mi? Doğru çözümdeki q[0] < t - window koşulu tam 60 saniye önceki isteği pencerede bırakır (kapalı). Hariç tutmak için <= kullanılır."},
         {"q": "timestamps boşsa?",
          "a": "AI kodu timestamps[0] satırında IndexError verir. Doğru çözüm None döndürür."},
         {"q": "Slayt 36'daki '?' satırı: [0, 20, 40, 61, 62, 63] için oracle nedir?",
          "a": "limit = 5 ile None. 61 geldiğinde 0 pencereden çıkar; 63 anında pencerede 20, 40, 61, 62, 63 olmak üzere 5 istek kalır, limit aşılmaz."},
     ],
     caution="Slayt 47 bu girdi için '63' yazıyor ve 'AI kodu burada hata yapıyordu' diyor. Kodu çalıştırınca hem doğru çözüm hem AI kodu None veriyor, yani bu girdi limit = 5 ile AI'ı kırmıyor. limit = 3 ile denersen ayırt eder (doğru 62, AI None). AI'ı limit = 5 ile kıran bir girdi: [0, 10, 50, 55, 58, 65, 70] (doğru 70, AI None).",
     fixCode=r'''
from collections import deque

def first_violation(timestamps, limit=5, window=60):
    q = deque()                      # pencerede kalan isteklerin zamanları
    for t in timestamps:
        q.append(t)
        while q[0] < t - window:     # [t - window, t] dışına düşenleri at
            q.popleft()
        if len(q) > limit:
            return t
    return None

suite = [([], None), ([0, 10, 20, 30, 40], None), ([0, 10, 20, 30, 40, 50], 50), ([0, 60, 120, 180, 240, 300], None),
         ([0, 20, 40, 61, 62, 63], None), ([1, 2, 3, 100, 101, 102], None), ([0, 10, 50, 55, 58, 65, 70], 70)]
for timestamps, expected in suite:
    got = first_violation(timestamps)
    print(timestamps, "→", got, "✓" if got == expected else f"✗ beklenen {expected}")
print("limit = 3 ile [0, 20, 40, 61, 62, 63] →", first_violation([0, 20, 40, 61, 62, 63], limit=3))
''',
     check={"prompt": "Doğru çözümle first_violation([0, 10, 50, 55, 58, 65, 70]) ne döndürür?",
            "options": ["70", "65", "None", "58"], "answer": "70",
            "explanation": "70 anında [10, 70] penceresinde 10, 50, 55, 58, 65, 70 olmak üzere 6 istek var; limit 5 aşılır. 65 anında 0 zaten pencere dışındadır ve 5 istek kalır."},
     takeaway="Durum (state) her an neyi temsil ediyor? Burada deque 'son 60 saniyedeki istekler'dir. O cümle her adımda doğru kaldığı sürece çözüm doğrudur. Karmaşıklık: O(n) zaman, en fazla limit + 1 elemanlık bellek. deque.popleft() O(1), list.pop(0) ise O(n) maliyetlidir.")

card(id="ownership", slides="37–38", title="Code ownership ve çıkış bileti", tag="Kontrol listesi",
     summary="AI kodu yazsa bile 'bu kod benim' diyebilmek için şu soruların cevabı sende olmalı. Örnek olarak düzeltilmiş rotate_right için cevaplar:",
     table={"head": ["Başlık", "Soru", "rotate_right için cevap"],
            "rows": [
                ["SPEC", "Ön koşul ve son koşul nedir?", "Her liste ve her tam sayı k kabul edilir; sonuç, k adım sağa döndürülmüş yeni bir listedir."],
                ["STATE", "Her kritik değişken neyi temsil ediyor?", "k, fazla turlardan arındırılmış gerçek adım sayısıdır (0 ≤ k < len)."],
                ["BOUNDARY", "Boş, tek eleman, eşitlik, limit?", "[] → [], [7] → [7], k = 0, k = len, k > len, negatif k."],
                ["TEST", "En az bir saldırgan örnek denedim mi?", "rotate_right([], 3): eski kodu kıran örnek."],
                ["COMPLEXITY", "Girdi büyüyünce zaman ve bellek?", "O(n) zaman, O(n) bellek (yeni liste)."],
                ["SIDE EFFECT", "Girdi değişiyor mu, global durum var mı?", "Hayır; her zaman yeni liste döner."],
                ["EVIDENCE", "Doğruluğu hangi testle savunuyorum?", "Uzunluk, aynı elemanlar ve a + b özellikleri."],
            ]},
     bullets=[
         "Çıkış bileti 1: Kodun hangi sözleşmeyi sağladığını söyle.",
         "Çıkış bileti 2: Onu bozacak bir counterexample ver.",
         "Çıkış bileti 3: Bir özellik ya da sınır testiyle savun.",
     ],
     takeaway="Çalışıyor olması kabul için yeterli değil; sözleşme, counterexample ve kanıt üçlüsü gerekir.")

# ============================================================ Ekler
part("ekler", "Ekler · Isınma, prompt, araçlar",
     "Sunumun sonundaki ek slaytlar: ısınma soruları, AI'a soru sorma, property-based ve mutation testing, karmaşıklık sezgisi ve hata türleri. Isınma sorularında tek doğru cevap yok; aşağıdakiler örnek cevaplar.")

card(id="warmups", slides="A–C", title="Isınma soruları ve örnek cevaplar", tag="Tartışma",
     questions=[
         {"q": "Bir fonksiyon için 'doğru çalışıyor' demek için en az kaç girdi denemek gerekir?",
          "a": "Sabit bir sayı yok. Testler bir şeyi kanıtlamaz, örnekler. Mantıklı en az: her denklik sınıfından bir temsilci ve her sınırın iki yanı. Girdi uzayı küçük ve sonluysa (3 bool = 8 durum) hepsi."},
         {"q": "Bir fonksiyon her girdide 'makul' sonuç veriyorsa doğru mudur?",
          "a": "Hayır. Mini sprint B'deki first_negative([2, 4, 6]) 6 döndürür: makul görünen bir sayı ama yanlış. Makul görünen yanlış sonuç, hata vermekten daha tehlikelidir."},
         {"q": "sorted([]) ile sorted([5]) farklı mı davranır? Boundary mi, edge case mi?",
          "a": "İkisi de doğru çalışır ([] ve [5]). İkisi de sınır (boundary) durumudur: girdi uzayının kenarı (0 ve 1 eleman). Edge case daha geniş bir terim: sınırda ya da nadir olup özel davranış isteyen her durum. Çoğu sınır bir edge case'tir ama her edge case bir sınır değildir (ör. tüm değerlerin eşit olması)."},
         {"q": "Bir test 'geçti'. Ne kadar kanıt değeri var?",
          "a": "Yalnızca o girdide, o beklenen çıktıyla uyuştuğunu gösterir. Diğer girdileri, yan etkileri ve performansı kanıtlamaz. Beklenen çıktı yanlış yazıldıysa geçen test hiçbir şey göstermez."},
         {"q": "AI'ın kodunu kabul etmeden önce kontrol edilecek en az üç şey?",
          "a": "Sözleşmeye uyuyor mu (ön ve son koşul)? En az bir sınır ya da saldırgan testte doğru mu? Yan etkisi ve karmaşıklığı kabul edilebilir mi?"},
         {"q": "'Kod O(n²) ama girdim küçük.' Bu gerekçe ne zaman geçersiz olur?",
          "a": "Python saniyede kabaca 10⁶–10⁷ basit işlem yapar. n = 1000'de n² = 10⁶ işlem, saniyenin bir kısmı. n = 10.000'de 10⁸ işlem, onlarca saniye. Fonksiyon sık çağrılıyorsa sınır daha da düşer. Kısacası birkaç bin elemandan sonra gerekçe zayıflar."},
         {"q": "Bir fonksiyon girdisini değiştiriyor ama bunu belgelemiyor. Neden sorun?",
          "a": "Çağıran listesini sonra kullanıyorsa sessizce bozulmuş veriyle çalışır; hata, nedeninden uzak bir yerde görünür. Aynı liste başka adlarla paylaşılıyorsa (M5'teki aliasing) etki daha da yayılır."},
     ],
     takeaway="Isınma sorularının ortak noktası: test kanıt değil örnektir; neyi test ettiğini sözleşmeden seç.")

card(id="prompt", slides="D–E", title="AI'a nasıl sorulur, AI ne zaman yanıltır?", tag="Prompt",
     summary="Sözleşme vermeden istenen kod 'makul' olur ama doğruluğu belirsizdir. Sözleşme ve hedef verilince AI saldırabilir, düzeltebilir ve karşılaştırabilir.",
     table={"head": ["Zayıf istek", "Güçlü istek"],
            "rows": [
                ["Binary search yaz.", "Sıralı listede target'ın ilk geçtiği indeksi döndür. Boş liste ve bulunamama durumunda -1."],
                ["Bu kodu düzelt.", "Bu kodu incele ve sözleşmeyi bozan bir counterexample ver; sınır durumlarına bak."],
                ["Hata var, bak.", "Bu kodu şu sözleşmeye göre test et: [ön koşul, son koşul, sınırlar]."],
                ["Şu fonksiyonu çalıştır.", "O(n) çözüm istiyorum; O(n²) çözüm neden kabul edilmez, açıkla."],
            ]},
     bullets=[
         "Eğitim verisi etkisi: AI yaygın kalıpları tekrar eder; nadir sınır durumları gözünden kaçar.",
         "Makul görünen kod: sözdizimi doğrudur ama ön koşul, invariant ve yan etki farkındalığı olmayabilir.",
         "Sessiz varsayımlar: girdinin sıralı, boş olmayan ya da belli aralıkta olduğunu yazmadan varsayabilir.",
         "Ortalama doğruluk yanıltır: 100 testin 97'sini geçen kod üretmek kolay; kritik 3'ü bulmak senin işin.",
     ],
     takeaway="Hiçbir AI çıktısı counterexample aranmadan doğru sayılmaz.")

card(id="hypothesis", slides="F", title="Property-based testing: hypothesis", tag="Araç",
     summary="hypothesis, test girdilerini senin yerine yüzlerce kez üretir ve testi bozan girdiyi bulunca onu en küçük hâline indirir (shrinking). Tarayıcıdaki Python'da hypothesis kurulu değil; aşağıdaki kod aynı fikri random ile küçük ölçekte gösteriyor. Asıl hypothesis kodu en altta, yerel Python içindir.",
     code=r'''
import random

def normalize(xs):
    lo, hi = min(xs), max(xs)
    return [(x - lo) / (hi - lo) for x in xs]

def fails(xs):
    try:
        result = normalize(xs)
        return not (min(result) == 0.0 and max(result) == 1.0)
    except ZeroDivisionError:
        return True

random.seed(7)
for trial in range(200):
    xs = [random.randint(-3, 3) for _ in range(random.randint(2, 5))]   # en az 2 eleman
    if fails(xs):
        print(f"{trial}. denemede bozan girdi:", xs)
        break

shrunk = True                       # küçült: bozulmaya devam ettiği sürece eleman sil
while shrunk:
    shrunk = False
    for i in range(len(xs)):
        smaller = xs[:i] + xs[i + 1:]
        if len(smaller) >= 2 and fails(smaller):
            xs, shrunk = smaller, True
            break
if fails([0] * len(xs)):            # değerleri de en basite indir
    xs = [0] * len(xs)
print("küçültülmüş örnek:", xs, "→ bütün değerler eşit: hi - lo = 0")
''',
     questions=[
         {"q": "Slayttaki çıktı ('Falsifying example: xs = [5.0, 5.0]', AssertionError) bu testten çıkar mı?",
          "a": "Bu test çıkarmaz. Testin 13–14. satırları bütün değerleri eşit listeleri atlıyor (len(set(xs)) == 1 ise return), bu yüzden [5.0, 5.0] normalize'a hiç ulaşmaz. O satırlar olmasaydı hata AssertionError değil ZeroDivisionError olurdu. Slayt, eşit listeler atlanmazsa ne olacağını anlatıyor olmalı."},
         {"q": "Property ile örnek testi farkı?",
          "a": "Örnek: '[0, 5, 10] için [0.0, 0.5, 1.0] dönmeli.' Property: 'farklı değerlerden oluşan her listede en küçük çıktı 0, en büyük 1.' Property, aklına gelmeyen girdileri de kapsar."},
     ],
     localCode=r'''
# pip install hypothesis   → yerel Python'da, pytest ile çalıştırılır
from hypothesis import given, strategies as st

def normalize(xs):
    lo, hi = min(xs), max(xs)
    return [(x - lo) / (hi - lo) for x in xs]

@given(st.lists(st.floats(min_value=-1e6, max_value=1e6), min_size=2))
def test_normalize_range(xs):
    if len(set(xs)) == 1:      # eşit listeler atlanıyor
        return
    result = normalize(xs)
    assert min(result) == 0.0
    assert max(result) == 1.0
''',
     takeaway="Testin yalnızca örnekleri değil, özellikleri de tanımlaması gerekir. Atlanan girdi sınıfı (burada 'hepsi eşit') bilinçli bir sözleşme kararı olmalı.")

card(id="complexity", slides="G", title="Karmaşıklık sezgisi", tag="Complexity",
     summary="Tablo, n büyüdükçe işlem sayısının nasıl değiştiğini gösteriyor (log taban 2, yuvarlanmış). Slayt saniyede 10⁹ işlem varsayıyor; bu derlenmiş dillerin hızıdır. Python'da basit bir işlem kabaca 10–100 kat yavaştır, bu yüzden sınırlar daha erken gelir.",
     code=r'''
import math

print(f"{'n':>9} {'log n':>6} {'n log n':>10} {'n²':>14}")
for n in (10, 100, 1000, 10**6):
    print(f"{n:>9} {round(math.log2(n)):>6} {round(n * math.log2(n)):>10} {n * n:>14}")
print("2^n, n = 100:", f"{2 ** 100:.2e}")
''',
     questions=[
         {"q": "n² = 10⁶ işlem kabul edilebilir mi?",
          "a": "Genelde evet: saniyenin küçük bir kısmı. Ama n = 10 milyonda n² = 10¹⁴ işlem olur; saniyede 10⁹ işlemle bile 100.000 saniye (bir günden fazla) sürer. Ölçeği her zaman sor."},
     ],
     takeaway="Karmaşıklık, girdi büyüdüğünde kodun hâlâ kullanılabilir olup olmadığını söyler. 'Bugün hızlı' yeterli değildir.")

card(id="mutation", slides="H", title="Mutation testing: testini test et", tag="Araç",
     summary="Kodu bilerek küçük hatalarla bozarsın (mutant) ve testlerin bunu yakalayıp yakalamadığına bakarsın. Yakalanan mutant 'öldü', yakalanmayan 'hayatta'; hayatta kalan mutant eksik bir testi gösterir. mutmut gibi araçlar bunu otomatik yapar; aşağıda elle yapılmış hâli var.",
     code=r'''
def has_pair(nums, target):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return True
    return False

def mutant_1(nums, target):             # i + 1 → i
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            if nums[i] + nums[j] == target:
                return True
    return False

def mutant_2(nums, target):             # == → !=
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] != target:
                return True
    return False

def mutant_3(nums, target):             # return True → return False
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return False
    return False

weak = [(([1, 2, 3], 5), True)]
strong = weak + [(([5], 10), False), (([1, 2], 10), False)]
for name, tests in (("zayıf", weak), ("güçlü", strong)):
    assert all(has_pair(*args) == expected for args, expected in tests)
    killed = 0
    for mutant in (mutant_1, mutant_2, mutant_3):
        dead = any(mutant(*args) != expected for args, expected in tests)
        killed += dead
        print(f"{name} test seti · {mutant.__name__}: {'öldü' if dead else 'hayatta'}")
    print(f"{name} test seti mutation score: {killed}/3\n")
print("mutant_2([1, 2], 10):", mutant_2([1, 2], 10), "← çift yok ama True")
''',
     caution="Slayt, mutant 2 (== yerine !=) için 'hiçbir çift bulunamaz' diyor. Aslında tersi oluyor: toplamı target'a eşit OLMAYAN ilk çiftte True döner, yani neredeyse her girdide True verir. mutant_2([1, 2], 10) çift olmadığı hâlde True döndürüyor.",
     takeaway="Testlerin kodu gerçekten denetleyip denetlemediğini mutant öldürme oranı gösterir. Tek bir 'mutlu yol' testi bu üç mutanttan yalnızca birini yakalar.")

card(id="taxonomy", slides="48", title="Hata türleri haritası", tag="Özet",
     summary="Sunumdaki bütün hatalar altı türe ayrılıyor. Her türün ilacı farklı.",
     table={"head": ["Tür", "Örnekler", "İlaç"],
            "rows": [
                ["Off-by-one", "moving_avg, is_prime, rotate_right, longest_run", "Sınır testi: n == k, n == k + 1, 0, 1, tam kareler"],
                ["State / invariant", "risk, first_violation, first_negative", "Her kritik değişkenin anlamını yaz ve her adımda koru"],
                ["Specification", "overlap, normalize, avg, pal", "Sözleşmeyi yaz; sınırların ve boş girdinin anlamını belgele"],
                ["Contract violation", "has_pair, find_first", "Ön koşulu denetle, minimal counterexample ara"],
                ["Operator precedence", "valid", "Parantez kullan, doğruluk tablosuyla (De Morgan) doğrula"],
                ["Side effect / mutation", "remove_negatives", "Girdiyi değiştirme ya da değiştirdiğini belgele; yeni liste döndür"],
            ]},
     takeaway="Bir hatayla karşılaşınca önce türünü adlandır; hangi testin onu yakalayacağı çoğu zaman türünden belli olur.")


resource = {
    "id": "mantik-akislari",
    "title": "Mantık Akışları",
    "subtitle": "Specification, counterexample, testing, code review, complexity",
    "source": "Ders slaytları (48 sayfa). Kart başlıklarındaki numaralar slayt numaralarıdır.",
    "intro": "Bu kaynak yeni Python yapısı öğretmiyor; bildiğin yapılarla akıl yürütmeyi öğretiyor. Her örnekte aynı döngü var: SPEC (gereksinimi yaz) → TEST (beklenen çıktıyı belirle) → ATTACK (kodu bozacak girdiyi ara) → REVISE (en küçük düzeltmeyi yap). Kartlarda önce hatalı kodu çalıştır, soruları kendin düşün, sonra cevapları aç.",
    "parts": PARTS,
}
ROOT.mkdir(parents=True, exist_ok=True)
(ROOT / "mantik-akislari.json").write_text(json.dumps(resource, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
index = [{"id": resource["id"], "title": resource["title"], "subtitle": resource["subtitle"],
          "cards": sum(len(p["cards"]) for p in PARTS)}]
(ROOT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{len(PARTS)} bölüm, {index[0]['cards']} kart yazıldı.")
for p in PARTS:
    for item in p["cards"]:
        for key in ("output", "fixOutput"):
            if key in item:
                print(f"--- {item['id']} {key}\n{item[key]}")
