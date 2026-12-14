# Sunum senaryosu (Grup 21) – TASLAK

> **Durum:** Taslak. Süreler tahmini; ekip provasında ölçülüp güncellenecek. Postman adımları, Postman provasından sonra ayrıntılandırılacak.
> **Kaynak:** Test sonuçları `sonuclar/calistirma_20261125-175410` (raporun 136 senaryosu) ve `sonuclar/calistirma_20261210-124609` (sunum için eklenen 49 ek senaryo). Sorumlular `demo/test_dagilimi.json` ile aynıdır.

## Bu senaryonun kuralı: bağlantılı testler ayrılmaz

Testler kişiye göre değil, **konuya göre** sıralandı. Aynı özelliği ya da aynı bulguyu gösteren testler **aynı blokta ve arka arkaya** gösterilir; bir testin sahibi değişince sıra o kişiye geçer (bayrak yarışı gibi). Böylece hoca bir hatanın POST'ta, PUT'ta ve PATCH'te tekrarladığını tek seferde görür.

- Her kişi **yalnızca kendi testlerini** çalıştırır ve anlatır (sahiplik issue'lardaki dağılımla aynı).
- Sunum için eklenen testler (TC-65…TC-76) kendi konusunun içinde gösterilir ve her seferinde **"raporda yok, sunum için ekledik"** denir. *(Değişiklik önerisi: `SUNUM_TEST_DAGILIMI.md` ek testleri kişinin rapor testlerinden sonra göstermeyi öneriyordu; bağlantı kuralı nedeniyle konuya taşındı. Ekip onayı gerekir.)*
- **Her test ayrı açılır ve ayrı çalıştırılır** (hocanın isteği). Bağlantılı testler yine arka arkaya gelir: örneğin TC-31 çalıştırılıp anlatılır, hemen ardından TC-50 çalıştırılıp ikisi karşılaştırılır. Her bloğun altında testlerin tek tek komutları sunum sırasıyla verilmiştir.
- Konuşmacı tabloda ⭐ işaretli testleri ayrıntılı anlatır, diğerlerinde beklentiyi ve sonucu bir iki cümleyle söyler.
- Bir bulgu bir kez ayrıntılı anlatılır; sonraki tekrarlarında "aynı hata burada da var" denir. Bu, 59 FAIL'in neden 35 bulguya karşılık geldiğini de gösterir.
- **Testler terminalden çalıştırılır** (hocanın isteği). Demo paneli bloklarda kullanılmaz; sunumun sonunda ayrı bir bölümde (Blok 12) gösterilir.

## İşaretlerin anlamı

Bu dosyada kullanılan işaretler:

| İşaret | Anlamı |
|---|---|
| 📄 | **Statik bulgu:** API çalıştırılmadan, yalnızca doküman okunarak bulunan hata (S-01…S-19). Konuşmacı apiDoc sayfasını (http://localhost:3001/apidoc/index.html) açıp hatalı yeri ekranda gösterir. |
| ▶️ | **Dinamik test:** Terminalde çalıştırılan test (TC-01…TC-76). Konuşmacı testi editörde açar, komutunu çalıştırır ve çıktıyı yorumlar. |
| ⭐ | **Ayrıntılı anlatılacak test.** Bir bulguyu ilk kez gösteren ya da sunum için önemli olan test. |
| ↻ | **Tekrar eden hata.** Bu hata daha önce başka bir işlemde (ör. PUT'ta) gösterildi. *"Aynı hata burada da var"* deyip sonucu göstermek yeterli; baştan anlatılmaz. |
| (ek) | **Ek test:** Raporda yok, sunum için eklendi (TC-65…TC-76). Gösterirken bunu söyle. Komutunda `-m ek` vardır. |
| *(öneri)* | Konuşmacı ya da içerik ekibin onayını bekleyen bir öneridir; değiştirilebilir. |
| ⚠️ | Dikkat edilmesi gereken not. |

Sonuç sütunundaki **PASS** testin beklentisinin karşılandığını, **FAIL** karşılanmadığını (bir bulgu), **SKIP** testin bu koşulda uygulanamadığını gösterir. Bulgu kodları (B-…, S-…) `dokumantasyon/BULGULAR.md` ve `dokumantasyon/STATIK_INCELEME.md` dosyalarındadır.

## Her test nasıl gösterilir

Her test için aynı üç adım izlenir:

1. **Testi aç.** Bloğun altındaki listede yazan dosyayı editörde (ör. VS Code) aç ve verilen satıra git. Orada testin `@pytest.mark.tc(...)` etiketi var. `id` testin numarasını, `beklenen` testin neyi beklediğini, `kaynak` bu beklentinin nereden geldiğini (doküman, dokümandan çıkarım, HTTP standardı, kalite) söyler. Bunu bir cümleyle anlat: *"Bu test şunu soruyor, beklentimiz şu."*
2. **Çalıştır.** Listede o testin altındaki tek satırlık komutu terminalde çalıştır. Yalnızca o test çalışır.
3. **Çıktıyı yorumla.** En alttaki özet satırı (`passed` / `failed`) ve testin **HTTP kanıtı** bölümü: gönderilen istek (yöntem, adres, gövde), gelen durum kodu (`-> HTTP …`) ve yanıt gövdesi. FAIL ise hata mesajını oku ve bulgu kodunu söyle (bulguların tamamı: `dokumantasyon/BULGULAR.md`).

Notlar:

- `-rA` her testin HTTP kanıtını ekrana yazdırır; PASS olan testlerde de gösterilir.
- Ek testlerin (TC-65…TC-76) komutunda `-m ek` vardır. Bu olmadan pytest ek testi atlar ve `no tests collected (1 deselected)` yazar.
- Parametreli bir testin yalnızca tek senaryosunu göstermek için fonksiyon adının sonuna köşeli parantezle senaryo adı eklenir, ör. `"tests/test_04_update_delete.py::test_patch_tek_opsiyonel_alan[yalniz_checkin]"`. Senaryo adları sonuç tablosundaki `TC-49/yalniz_checkin` gibi kimliklerin `/` sonrasıdır.
- Her test kendi rezervasyonunu kendisi oluşturur; testler birbirine veri aktarmaz. Bu yüzden ayrı ayrı çalıştırmak sonucu değiştirmez.

## Akış özeti

| # | Bölüm | Konuşmacılar (sırayla) | Senaryo | Tahmini süre |
|---|---|---|---|---|
| 0 | Açılış: amaç, yöntem, beklenti kaynakları | Saime *(öneri)* | – | 2 dk |
| 1 | Ortam, doküman ve kimlik doğrulama | Bahar | 20 | 2 dk |
| 2 | Bir rezervasyonun yaşam döngüsü (mutlu yol) | Pınar → Bahar → Cem → Saime → Cem → Saime | 15 | 4 dk |
| 3 | Arama filtreleri ve sınır değer analizi | Bahar | 14 | 3 dk |
| 4 | Zorunlu alanlar | Pınar → Cem | 23 | 3 dk |
| 5 | Veri tipleri | Pınar → Cem → Saime | 40 | 4 dk |
| 6 | İstek ve yanıt formatları (JSON, XML, URL-encoded) | Bahar → Pınar → Cem → Saime | 23 | 4 dk |
| 7 | Dokümandaki PATCH örneği ve Postman canlı gösterim | Saime | 2 | 4 dk |
| 8 | Yetkilendirme | Cem → Saime → Cem → Bahar | 22 | 3 dk |
| 9 | Bulunmayan kayıt ve HTTP standardı | Bahar → Cem → Saime → Cem → Pınar | 19 | 3 dk |
| 10 | Desteklenmeyen Accept ve hatada yan etki | Bahar → Saime | 7 | 3 dk |
| 11 | Beyaz kutu kapanışı: kod kapsama (önce %85,1 → sonra %92,4) | Bahar | – | 2 dk |
| 12 | Demo paneli: aynı testlerin arayüzden gösterimi | Cem, Pınar *(öneri)* | – | 2 dk |
| 13 | Sonuçlar, bulgular, önerilen düzeltmeler ve sorular | Pınar, Cem *(öneri)* | – | 3 dk |
| | **Toplam** | | **185** (136 rapor + 49 ek) | **~42 dk** |

> ⚠️ Sunuma ayrılan süre henüz bilinmiyor. Süre ~42 dakikadan kısaysa önce her blokta yalnızca ⭐ testler anlatılır, sonra ek testler (TC-65…TC-76) bir cümleye indirilir. Açılış ve kapanış konuşmacıları öneridir; ekip değiştirebilir.

## Konuşma sırası (adım adım)

Sunum baştan sona bu sırayla akar. Her adımda konuşan kişi önce varsa **📄 statik bulgusunu** apiDoc sayfasında gösterir, sonra **▶️ testlerini** tek tek açıp çalıştırır. Sonra söz bir sonraki kişiye geçer.

İşaretler (ayrıntısı "İşaretlerin anlamı" bölümünde): 📄 statik bulgu (apiDoc'ta göster) · ▶️ dinamik test (terminalde çalıştır) · ⭐ ayrıntılı anlat · ↻ tekrar eden hata, *"aynı hata burada da var"* de · (ek) sunum için eklenen test.

**Açılış – Saime** *(öneri)*: projenin amacı, yöntem (statik + dinamik), dört beklenti kaynağı.

**Blok 1 – Ortam, doküman ve kimlik doğrulama**

1. **Bahar**: 📄 apiDoc'ta S-01 (ping: başlık 200, örnek 201) → ▶️ ⭐ TC-01, ⭐ TC-02, TC-03, TC-04, ⭐ TC-38, TC-65 (ek)

**Blok 2 – Bir rezervasyonun yaşam döngüsü (mutlu yol)**

2. **Pınar**: 📄 apiDoc'ta S-16 (açıklama yarıda kalmış) → ▶️ ⭐ TC-15
3. **Bahar**: ▶️ TC-05, TC-10
4. **Cem**: ▶️ TC-24, TC-25
5. **Saime**: ▶️ TC-30, ⭐ TC-49
6. **Cem**: 📄 apiDoc'ta S-02 (silme: başlık 200, örnek 201), S-03 (silme yolu booking/1), S-04 (silmede "update" yazıyor) → ▶️ TC-34, TC-54
7. **Saime**: ▶️ ⭐ TC-68 (ek)

**Blok 3 – Arama filtreleri ve sınır değer analizi**

8. **Bahar**: 📄 apiDoc'ta S-18 (örnek yanıtlar farklı kayıtlar), S-19 (tarih tipi yazımı tutarsız) → ▶️ TC-06, TC-39, ⭐ TC-07, ⭐ TC-08, ↻ TC-56, ⭐ TC-09

**Blok 4 – Zorunlu alanlar**

9. **Pınar**: 📄 apiDoc'ta S-05 (additionalneeds zorunlu görünüyor) → ▶️ TC-43, TC-57, ↻ TC-18, ↻ TC-19, ⭐ TC-37
10. **Cem**: ▶️ ↻ TC-29, TC-58

**Blok 5 – Veri tipleri**

11. **Pınar**: ▶️ ⭐ TC-20, ↻ TC-21, ↻ TC-22, ↻ TC-59, ↻ TC-64, ⭐ TC-44, ⭐ TC-45, ⭐ TC-23
12. **Cem**: ▶️ ↻ TC-60, ↻ TC-61
13. **Saime**: ▶️ ↻ TC-32, ↻ TC-51, ↻ TC-62, ↻ TC-63

**Blok 6 – İstek ve yanıt formatları (JSON, XML, URL-encoded)**

14. **Bahar**: 📄 apiDoc'ta S-09 (Accept listesinde URL-encoded yok) → ▶️ TC-11, ⭐ TC-40, ⭐ TC-41
15. **Pınar**: 📄 apiDoc'ta S-10 (Content-Type listesinde URL-encoded yok), S-14 (örnek istek ve yanıtta farklı tarih) → ▶️ TC-16, TC-17, ↻ TC-42, TC-66 (ek), ↻ TC-73 (ek)
16. **Cem**: ▶️ TC-74 (ek), ⭐ TC-52
17. **Saime**: 📄 apiDoc'ta S-15 (örnek istekte Jim, yanıtta James) → ▶️ ↻ TC-53

**Blok 7 – Dokümandaki PATCH örneği ve Postman canlı gösterim**

18. **Saime**: 📄 apiDoc'ta S-06 (PATCH örneklerinde curl -X PUT), S-07 (PATCH bölümünde "PUT endpoint") → ▶️ ⭐ TC-31, ⭐ TC-50 → Postman'de TC-31 ↔ TC-50 canlı gösterim

**Blok 8 – Yetkilendirme**

19. **Cem**: 📄 apiDoc'ta S-11 (Authorization açıklaması bozuk), S-17 (PUT'ta yetki gerektiği yazmıyor) → ▶️ TC-26, TC-27
20. **Saime**: ▶️ TC-46, TC-47
21. **Cem**: ▶️ TC-35, TC-55, TC-67 (ek)
22. **Bahar**: 📄 apiDoc'ta S-12 (token açıklamasında PATCH yok) → ▶️ ⭐ TC-72 (ek)

**Blok 9 – Bulunmayan kayıt ve HTTP standardı**

23. **Bahar**: 📄 apiDoc'ta S-08 (id tipi String / Number) → ▶️ TC-12, TC-13, TC-71 (ek)
24. **Cem**: ▶️ ⭐ TC-28, ↻ TC-36
25. **Saime**: 📄 apiDoc'ta S-13 (hata yanıtları hiç belgelenmemiş) → ▶️ ↻ TC-33, ⭐ TC-48
26. **Cem**: ▶️ ↻ TC-69 (ek)
27. **Pınar**: ▶️ TC-70 (ek)

**Blok 10 – Desteklenmeyen Accept ve hatada yan etki**

28. **Bahar**: ▶️ ⭐ TC-14
29. **Saime**: ▶️ ↻ TC-75 (ek), ⭐ TC-76 (ek)

**Blok 11 – Bahar**: beyaz kutu kapanışı, kod kapsama önce %85,1 → sonra %92,4.

**Blok 12 – Cem, Pınar** *(öneri)*: demo paneli. Aynı testlerin arayüzden çalıştırılması (ayrıntı: "Demo paneli gösterimi" bölümü).

**Blok 13 – Pınar, Cem** *(öneri)*: sonuçlar (136 senaryo 74/59/3, 35 benzersiz bulgu), önerilen düzeltmeler, sorular.

Kişi başına test sayısı (rapor + ek): Bahar 22, Pınar 20, Cem 18, Saime 16.

## Kişi kişi: kim ne yapacak

Her kişi kendi sırası gelince yalnızca kendi satırlarını yapar. Satırlar sunumdaki sıraya göre dizilmiştir; bir bloktaki tam konuşma sırası, aşağıdaki "Bloklar" bölümünde o bloğun tablosundadır.

### Bahar

**Toplam:** 22 test (19 rapor + 3 ek), 47 senaryo.

| Ne zaman | Ne yapacak | Testler / bulgular |
|---|---|---|
| Blok 1 – Ortam, doküman ve kimlik doğrulama | apiDoc'ta S-01 göster; 6 testi çalıştır ve anlat | TC-01, TC-02, TC-03, TC-04, TC-38, TC-65 (ek) → B-K01 |
| Blok 2 – Bir rezervasyonun yaşam döngüsü (mutlu yol) | 2 testi çalıştır ve anlat | TC-05, TC-10 |
| Blok 3 – Arama filtreleri ve sınır değer analizi | apiDoc'ta S-18, S-19 göster; 6 testi çalıştır ve anlat | TC-06, TC-39, TC-07, TC-08, TC-56, TC-09 → B-D01, B-D02, B-K03, B-K04 |
| Blok 6 – İstek ve yanıt formatları (JSON, XML, URL-encoded) | apiDoc'ta S-09 göster; 3 testi çalıştır ve anlat | TC-11, TC-40, TC-41 → B-D06, B-D07 |
| Blok 8 – Yetkilendirme | apiDoc'ta S-12 göster; 1 testi çalıştır ve anlat | TC-72 (ek) → B-E01 |
| Blok 9 – Bulunmayan kayıt ve HTTP standardı | apiDoc'ta S-08 göster; 3 testi çalıştır ve anlat | TC-12, TC-13, TC-71 (ek) |
| Blok 10 – Desteklenmeyen Accept ve hatada yan etki | 1 testi çalıştır ve anlat | TC-14 → B-K05 |
| Blok 11 | Beyaz kutu kapanışı: kapsama raporu önce %85,1 → sonra %92,4 (sonuclar/kapsama_1… ve kapsama_2…) | – |

### Pınar

**Toplam:** 20 test (17 rapor + 3 ek), 49 senaryo.

| Ne zaman | Ne yapacak | Testler / bulgular |
|---|---|---|
| Blok 2 – Bir rezervasyonun yaşam döngüsü (mutlu yol) | apiDoc'ta S-16 göster; 1 testi çalıştır ve anlat | TC-15 |
| Blok 4 – Zorunlu alanlar | apiDoc'ta S-05 göster; 5 testi çalıştır ve anlat | TC-43, TC-57, TC-18, TC-19, TC-37 → B-D10, B-K03 |
| Blok 5 – Veri tipleri | 8 testi çalıştır ve anlat | TC-20, TC-21, TC-22, TC-59, TC-64, TC-44, TC-45, TC-23 → B-D03, B-D04, B-D05, B-K03, B-K06 |
| Blok 6 – İstek ve yanıt formatları (JSON, XML, URL-encoded) | apiDoc'ta S-10, S-14 göster; 5 testi çalıştır ve anlat | TC-16, TC-17, TC-42, TC-66 (ek), TC-73 (ek) → B-D06, B-D07 |
| Blok 9 – Bulunmayan kayıt ve HTTP standardı | 1 testi çalıştır ve anlat | TC-70 (ek) |
| Blok 12 | Demo paneli: arka yüz (Flask, testleri pytest ile çalıştırır) (öneri) | – |
| Blok 13 | Sonuçlar: 136 senaryo 74/59/3, 35 benzersiz bulgu (öneri) | – |

### Cem

**Toplam:** 18 test (15 rapor + 3 ek), 52 senaryo.

| Ne zaman | Ne yapacak | Testler / bulgular |
|---|---|---|
| Blok 2 – Bir rezervasyonun yaşam döngüsü (mutlu yol) | apiDoc'ta S-02, S-03, S-04 göster; 4 testi çalıştır ve anlat | TC-24, TC-25, TC-34, TC-54 |
| Blok 4 – Zorunlu alanlar | 2 testi çalıştır ve anlat | TC-29, TC-58 → B-D10 |
| Blok 5 – Veri tipleri | 2 testi çalıştır ve anlat | TC-60, TC-61 → B-D03, B-D04 |
| Blok 6 – İstek ve yanıt formatları (JSON, XML, URL-encoded) | 2 testi çalıştır ve anlat | TC-74 (ek), TC-52 → B-D07, B-D08 |
| Blok 8 – Yetkilendirme | apiDoc'ta S-11, S-17 göster; 5 testi çalıştır ve anlat | TC-26, TC-27, TC-35, TC-55, TC-67 (ek) |
| Blok 9 – Bulunmayan kayıt ve HTTP standardı | 3 testi çalıştır ve anlat | TC-28, TC-36, TC-69 (ek) → B-K02 |
| Blok 12 | Demo paneli: arayüz, kişi sekmeleri, Öne çıkanlar, bir testi canlı çalıştırma (öneri) | – |
| Blok 13 | Önerilen düzeltmeler (raporun Tablo 13'ü) ve soru-cevap yönetimi (öneri) | – |

### Saime

**Toplam:** 16 test (13 rapor + 3 ek), 37 senaryo.

| Ne zaman | Ne yapacak | Testler / bulgular |
|---|---|---|
| Açılış | Projenin amacı, yöntem (statik + dinamik), dört beklenti kaynağı (öneri) | – |
| Blok 2 – Bir rezervasyonun yaşam döngüsü (mutlu yol) | 3 testi çalıştır ve anlat | TC-30, TC-49, TC-68 (ek) → B-D09 |
| Blok 5 – Veri tipleri | 4 testi çalıştır ve anlat | TC-32, TC-51, TC-62, TC-63 → B-D03, B-D04 |
| Blok 6 – İstek ve yanıt formatları (JSON, XML, URL-encoded) | apiDoc'ta S-15 göster; 1 testi çalıştır ve anlat | TC-53 → B-D07 |
| Blok 7 – Dokümandaki PATCH örneği ve Postman canlı gösterim | apiDoc'ta S-06, S-07 göster; 2 testi çalıştır ve anlat; Postman'de canlı gösterim: TC-31 (PUT, 400) ↔ TC-50 (PATCH, 200) | TC-31, TC-50 → B-D11 |
| Blok 8 – Yetkilendirme | 2 testi çalıştır ve anlat | TC-46, TC-47 |
| Blok 9 – Bulunmayan kayıt ve HTTP standardı | apiDoc'ta S-13 göster; 2 testi çalıştır ve anlat | TC-33, TC-48 → B-H01, B-K02 |
| Blok 10 – Desteklenmeyen Accept ve hatada yan etki | 2 testi çalıştır ve anlat | TC-75 (ek), TC-76 (ek) → B-E02, B-K05 |

## Bloklar

> Komutlar, sanal ortam etkin (`source .venv/bin/activate`; Windows'ta `.venv\Scripts\activate`) ve API açıkken proje klasöründe çalıştırılır (bkz. `demo/BASLAT.md`). Bloklarda testler **terminalden** çalıştırılır; demo paneli yalnızca sonda (Blok 12) gösterilir.

### Blok 1 – Ortam, doküman ve kimlik doğrulama

**Neden bu sırada / bağlantı:** Her şeyin ön koşulu: API ayakta mı, doküman nerede, token nasıl alınır? Token alma (TC-02) ile başarısız giriş testleri (TC-03, 04, 38) ve auth karar tablosu (TC-65) aynı konudur, arka arkaya gösterilir.

**apiDoc'ta gösterilecek statik bulgular:** S-01 [Bahar] (ping: başlık 200, örnek 201)

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | ⭐ TC-01 | Bahar | API çalışıyor mu? Dokümandaki 201 ile karşılaştır | 1 PASS |  |
| 2 | ⭐ TC-02 | Bahar | Geçerli kullanıcıyla token | 1 PASS |  |
| 3 | TC-03 | Bahar | Yanlış bilgilerle token verilmiyor (eşdeğerlik sınıfları) | 4 PASS |  |
| 4 | TC-04 | Bahar | Eksik alanla token verilmiyor | 3 PASS |  |
| 5 | ⭐ TC-38 | Bahar | Ama başarısız giriş yine HTTP 200 dönüyor | 2 FAIL | B-K01 |
| 6 | TC-65 (ek) | Bahar | Karar tablosu: kullanıcı × şifre, 9 kural | 9 PASS |  |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-01 – Bahar.** Aç: `tests/test_01_ping_auth.py`, satır 23 (`test_ping_201_doner`)

   ```bash
   pytest -rA "tests/test_01_ping_auth.py::test_ping_201_doner"
   ```

2. **TC-02 – Bahar.** Aç: `tests/test_01_ping_auth.py`, satır 32 (`test_auth_gecerli_kimlik_token_doner`)

   ```bash
   pytest -rA "tests/test_01_ping_auth.py::test_auth_gecerli_kimlik_token_doner"
   ```

3. **TC-03 – Bahar.** Aç: `tests/test_01_ping_auth.py`, satır 44 (`test_auth_gecersiz_kimlik_token_uretmez`)

   ```bash
   pytest -rA "tests/test_01_ping_auth.py::test_auth_gecersiz_kimlik_token_uretmez"
   ```

4. **TC-04 – Bahar.** Aç: `tests/test_01_ping_auth.py`, satır 59 (`test_auth_eksik_alan_token_uretmez`)

   ```bash
   pytest -rA "tests/test_01_ping_auth.py::test_auth_eksik_alan_token_uretmez"
   ```

5. **TC-38 – Bahar.** Aç: `tests/test_01_ping_auth.py`, satır 72 (`test_auth_basarisiz_giris_4xx`)

   ```bash
   pytest -rA "tests/test_01_ping_auth.py::test_auth_basarisiz_giris_4xx"
   ```

6. **TC-65 (ek) – Bahar.** Aç: `tests/test_05_ek_teknikler.py`, satır 46 (`test_auth_karar_tablosu`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_auth_karar_tablosu"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest -m "ek or not ek" tests/test_01_ping_auth.py::test_ping_201_doner tests/test_01_ping_auth.py::test_auth_gecerli_kimlik_token_doner tests/test_01_ping_auth.py::test_auth_gecersiz_kimlik_token_uretmez tests/test_01_ping_auth.py::test_auth_eksik_alan_token_uretmez tests/test_01_ping_auth.py::test_auth_basarisiz_giris_4xx tests/test_05_ek_teknikler.py::test_auth_karar_tablosu
```

### Blok 2 – Bir rezervasyonun yaşam döngüsü (mutlu yol)

**Neden bu sırada / bağlantı:** Hocaya önce API'nin normalde nasıl çalıştığını göster: oluştur → oku → tam güncelle → kısmi güncelle → sil. Sonraki bloklardaki hatalar ancak bu normal akış görüldükten sonra anlaşılır. Kişiler sırayla birbirine devreder; en sonda TC-68 bütün döngüyü tek testte özetler.

**apiDoc'ta gösterilecek statik bulgular:** S-02 [Cem], S-03 [Cem], S-04 [Cem] (silme bölümündeki hatalar), S-16 [Pınar]

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | ⭐ TC-15 | Pınar | JSON ile oluşturma ve sonraki GET ile okuma | 1 PASS |  |
| 2 | TC-05 | Bahar | ID listesi | 1 PASS |  |
| 3 | TC-10 | Bahar | ID ile getirme (JSON şeması) | 1 PASS |  |
| 4 | TC-24 | Cem | PUT, Cookie token ile | 1 PASS |  |
| 5 | TC-25 | Cem | PUT, Basic Auth ile | 1 PASS |  |
| 6 | TC-30 | Saime | PATCH: yalnızca ad değişir | 1 PASS |  |
| 7 | ⭐ TC-49 | Saime | PATCH: her alan tek tek; tek tarih gönderilince diğeri bozuluyor | 4 PASS / 2 FAIL | B-D09 |
| 8 | TC-34 | Cem | DELETE (token) ve silme sonrası GET | 1 PASS |  |
| 9 | TC-54 | Cem | DELETE (Basic Auth) | 1 PASS |  |
| 10 | ⭐ TC-68 (ek) | Saime | Yaşam döngüsü tek testte: POST → PUT → PATCH → DELETE | 1 PASS |  |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-15 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 39 (`test_json_olusturma`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_json_olusturma"
   ```

2. **TC-05 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 32 (`test_tum_idler`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_tum_idler"
   ```

3. **TC-10 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 173 (`test_rezervasyon_json`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_rezervasyon_json"
   ```

4. **TC-24 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 88 (`test_put_cookie_token`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_cookie_token"
   ```

5. **TC-25 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 95 (`test_put_basic_auth`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_basic_auth"
   ```

6. **TC-30 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 260 (`test_patch_kismi`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_kismi"
   ```

7. **TC-49 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 272 (`test_patch_tek_opsiyonel_alan`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_tek_opsiyonel_alan"
   ```

8. **TC-34 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 414 (`test_delete_token`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_delete_token"
   ```

9. **TC-54 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 421 (`test_delete_basic_auth`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_delete_basic_auth"
   ```

10. **TC-68 (ek) – Saime.** Aç: `tests/test_05_ek_teknikler.py`, satır 132 (`test_yasam_dongusu`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_yasam_dongusu"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest -m "ek or not ek" tests/test_03_create_booking.py::test_json_olusturma tests/test_02_get_booking.py::test_tum_idler tests/test_02_get_booking.py::test_rezervasyon_json tests/test_04_update_delete.py::test_put_cookie_token tests/test_04_update_delete.py::test_put_basic_auth tests/test_04_update_delete.py::test_patch_kismi tests/test_04_update_delete.py::test_patch_tek_opsiyonel_alan tests/test_04_update_delete.py::test_delete_token tests/test_04_update_delete.py::test_delete_basic_auth tests/test_05_ek_teknikler.py::test_yasam_dongusu
```

### Blok 3 – Arama filtreleri ve sınır değer analizi

**Neden bu sırada / bağlantı:** Aynı filtre özelliğinin testleri: önce isim filtresi, sonra tarih filtrelerinin sınır değerleri (bir gün önce / eşit / bir gün sonra), en sonda iki filtrenin birlikte kullanımı ve hatalı tarih.

**apiDoc'ta gösterilecek statik bulgular:** S-18 [Bahar], S-19 [Bahar]

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | TC-06 | Bahar | İsim filtreleri | 3 PASS |  |
| 2 | TC-39 | Bahar | Eşleşmeyen filtre boş liste | 1 PASS |  |
| 3 | ⭐ TC-07 | Bahar | checkin sınır değerleri: eşit tarih dönmüyor | 2 PASS / 1 FAIL | B-D01 |
| 4 | ⭐ TC-08 | Bahar | checkout sınır değerleri: yön ters | 1 PASS / 2 FAIL | B-D02 |
| 5 | TC-56 | Bahar | İki tarih filtresi birlikte | 1 FAIL | B-D02 |
| 6 | ⭐ TC-09 | Bahar | Hatalı tarih formatı | 3 FAIL | B-K03, B-K04 |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-06 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 63 (`test_isim_filtresi`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_isim_filtresi"
   ```

2. **TC-39 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 81 (`test_eslesmeyen_filtre_bos_liste`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_eslesmeyen_filtre_bos_liste"
   ```

3. **TC-07 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 114 (`test_checkin_filtresi_sinir_degerleri`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_checkin_filtresi_sinir_degerleri"
   ```

4. **TC-08 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 126 (`test_checkout_filtresi_sinir_degerleri`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_checkout_filtresi_sinir_degerleri"
   ```

5. **TC-56 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 146 (`test_checkin_checkout_birlikte`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_checkin_checkout_birlikte"
   ```

6. **TC-09 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 158 (`test_gecersiz_tarih_filtresi_4xx`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_gecersiz_tarih_filtresi_4xx"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest tests/test_02_get_booking.py::test_isim_filtresi tests/test_02_get_booking.py::test_eslesmeyen_filtre_bos_liste tests/test_02_get_booking.py::test_checkin_filtresi_sinir_degerleri tests/test_02_get_booking.py::test_checkout_filtresi_sinir_degerleri tests/test_02_get_booking.py::test_checkin_checkout_birlikte tests/test_02_get_booking.py::test_gecersiz_tarih_filtresi_4xx
```

### Blok 4 – Zorunlu alanlar

**Neden bu sırada / bağlantı:** Aynı kuralın (dokümanda zorunlu görünen alan) POST ve PUT'taki karşılığı. additionalneeds bulgusu (B-D10) hem POST'ta (TC-37) hem PUT'ta (TC-29) görülür; arka arkaya gösterilir.

**apiDoc'ta gösterilecek statik bulgular:** S-05 [Pınar] (additionalneeds zorunlu görünüyor)

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | TC-43 | Pınar | Her zorunlu alan tek tek eksik (POST) | 6 PASS |  |
| 2 | TC-57 | Pınar | bookingdates nesnesi yok / boş / yanlış (POST) | 4 PASS |  |
| 3 | ⭐ TC-18 | Pınar | Eksik alanda durum kodu 500 | 1 FAIL | B-K03 |
| 4 | TC-19 | Pınar | Boş gövdede durum kodu 500 | 1 FAIL | B-K03 |
| 5 | ⭐ TC-37 | Pınar | additionalneeds olmadan POST başarılı | 1 FAIL | B-D10 |
| 6 | TC-29 | Cem | Her zorunlu alan tek tek eksik (PUT); additionalneeds yine geçiyor | 6 PASS / 1 FAIL | B-D10 |
| 7 | TC-58 | Cem | bookingdates yapısı (PUT) | 3 PASS |  |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-43 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 130 (`test_zorunlu_alan_eksik_kayit_olusmaz`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_zorunlu_alan_eksik_kayit_olusmaz"
   ```

2. **TC-57 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 237 (`test_bookingdates_yapisi`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_bookingdates_yapisi"
   ```

3. **TC-18 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 152 (`test_eksik_zorunlu_alan_4xx`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_eksik_zorunlu_alan_4xx"
   ```

4. **TC-19 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 162 (`test_bos_govde_4xx`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_bos_govde_4xx"
   ```

5. **TC-37 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 141 (`test_additionalneeds_eksik`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_additionalneeds_eksik"
   ```

6. **TC-29 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 179 (`test_put_eksik_alan_guncellemez`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_eksik_alan_guncellemez"
   ```

7. **TC-58 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 192 (`test_put_bookingdates_yapisi`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_bookingdates_yapisi"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest tests/test_03_create_booking.py::test_zorunlu_alan_eksik_kayit_olusmaz tests/test_03_create_booking.py::test_bookingdates_yapisi tests/test_03_create_booking.py::test_eksik_zorunlu_alan_4xx tests/test_03_create_booking.py::test_bos_govde_4xx tests/test_03_create_booking.py::test_additionalneeds_eksik tests/test_04_update_delete.py::test_put_eksik_alan_guncellemez tests/test_04_update_delete.py::test_put_bookingdates_yapisi
```

### Blok 5 – Veri tipleri

**Neden bu sırada / bağlantı:** Aynı hata (yanlış tip kabul ediliyor, kayıt bozuluyor: B-D03, B-D04) POST → PUT → PATCH sırasıyla üç işlemde gösterilir. Her işlemde önce 'reddedildi mi?', sonra 'kabul edildiyse yanıt bozuk mu?' testi gelir.

**apiDoc'ta gösterilecek statik bulgular:** –

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | ⭐ TC-20 | Pınar | totalprice="abc" kabul ediliyor | 1 FAIL | B-D03 |
| 2 | TC-21 | Pınar | depositpaid="no" kabul ediliyor | 1 FAIL | B-D03 |
| 3 | TC-22 | Pınar | Geçersiz tarih kabul ediliyor | 2 FAIL | B-D03 |
| 4 | TC-59 | Pınar | Diğer alanlarda yanlış tip | 2 PASS / 2 FAIL | B-D03 |
| 5 | ⭐ TC-64 | Pınar | Yanlış tipte 4xx yerine 500/200 | 4 FAIL | B-D03, B-K03 |
| 6 | ⭐ TC-44 | Pınar | Kabul edilen değer yanıtı bozuyor (null, 0NaN-aN-aN) | 2 PASS / 4 FAIL / 2 SKIP | B-D04 |
| 7 | ⭐ TC-45 | Pınar | 111.5 → 111 (değer korunmuyor) | 1 FAIL | B-D05 |
| 8 | ⭐ TC-23 | Pınar | checkout < checkin kabul ediliyor (iş kuralı) | 1 FAIL | B-K06 |
| 9 | TC-60 | Cem | PUT'ta yanlış tip | 1 PASS / 3 FAIL | B-D03 |
| 10 | TC-61 | Cem | PUT'ta yanıt şeması | 1 PASS / 2 FAIL / 1 SKIP | B-D04 |
| 11 | TC-32 | Saime | PATCH'te totalprice="abc" | 1 FAIL | B-D03 |
| 12 | TC-51 | Saime | PATCH'te yanıt şeması | 1 FAIL | B-D04 |
| 13 | TC-62 | Saime | PATCH'te diğer yanlış tipler | 4 FAIL | B-D03 |
| 14 | TC-63 | Saime | PATCH'te yanıt şeması | 1 PASS / 3 FAIL | B-D04 |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-20 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 171 (`test_totalprice_yanlis_tip`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_totalprice_yanlis_tip"
   ```

2. **TC-21 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 179 (`test_depositpaid_yanlis_tip`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_depositpaid_yanlis_tip"
   ```

3. **TC-22 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 187 (`test_gecersiz_checkin`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_gecersiz_checkin"
   ```

4. **TC-59 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 255 (`test_diger_alanlar_yanlis_tip`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_diger_alanlar_yanlis_tip"
   ```

5. **TC-64 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 271 (`test_yanlis_tip_durum_kodu_4xx`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_yanlis_tip_durum_kodu_4xx"
   ```

6. **TC-44 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 200 (`test_kabul_edilen_gecersiz_deger_semasi`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_kabul_edilen_gecersiz_deger_semasi"
   ```

7. **TC-45 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 114 (`test_ondalikli_totalprice`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_ondalikli_totalprice"
   ```

8. **TC-23 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 229 (`test_checkout_checkinden_once`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_checkout_checkinden_once"
   ```

9. **TC-60 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 232 (`test_put_yanlis_tip`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_yanlis_tip"
   ```

10. **TC-61 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 244 (`test_put_kabul_edilen_yanlis_tip_semasi`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_kabul_edilen_yanlis_tip_semasi"
   ```

11. **TC-32 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 349 (`test_patch_yanlis_tip`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_yanlis_tip"
   ```

12. **TC-51 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 359 (`test_patch_kabul_edilen_gecersiz_deger_semasi`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_kabul_edilen_gecersiz_deger_semasi"
   ```

13. **TC-62 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 373 (`test_patch_diger_yanlis_tipler`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_diger_yanlis_tipler"
   ```

14. **TC-63 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 383 (`test_patch_kabul_edilen_diger_tipler_semasi`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_kabul_edilen_diger_tipler_semasi"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest tests/test_03_create_booking.py::test_totalprice_yanlis_tip tests/test_03_create_booking.py::test_depositpaid_yanlis_tip tests/test_03_create_booking.py::test_gecersiz_checkin tests/test_03_create_booking.py::test_diger_alanlar_yanlis_tip tests/test_03_create_booking.py::test_yanlis_tip_durum_kodu_4xx tests/test_03_create_booking.py::test_kabul_edilen_gecersiz_deger_semasi tests/test_03_create_booking.py::test_ondalikli_totalprice tests/test_03_create_booking.py::test_checkout_checkinden_once tests/test_04_update_delete.py::test_put_yanlis_tip tests/test_04_update_delete.py::test_put_kabul_edilen_yanlis_tip_semasi tests/test_04_update_delete.py::test_patch_yanlis_tip tests/test_04_update_delete.py::test_patch_kabul_edilen_gecersiz_deger_semasi tests/test_04_update_delete.py::test_patch_diger_yanlis_tipler tests/test_04_update_delete.py::test_patch_kabul_edilen_diger_tipler_semasi
```

### Blok 6 – İstek ve yanıt formatları (JSON, XML, URL-encoded)

**Neden bu sırada / bağlantı:** Aynı format hatası (URL-encoded yanıt üretilemiyor: B-D07) GET → POST → PUT → PATCH'te arka arkaya görülür. XML'in Content-Type hatası (B-D06) ve XML/URL-encoded ile false değerinin true olması (B-D08) da bu bloktadır.

**apiDoc'ta gösterilecek statik bulgular:** S-09 [Bahar] (Accept listesi), S-10 [Pınar] (Content-Type listesi), S-14 [Pınar], S-15 [Saime] (örnek istek/yanıt uyuşmuyor)

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | TC-11 | Bahar | GET ile XML yanıt | 1 PASS |  |
| 2 | ⭐ TC-40 | Bahar | XML yanıtın Content-Type'ı text/html | 1 PASS / 1 FAIL | B-D06 |
| 3 | ⭐ TC-41 | Bahar | GET ile URL-encoded yanıt bozuk | 1 FAIL | B-D07 |
| 4 | TC-16 | Pınar | POST ile XML | 1 PASS |  |
| 5 | TC-17 | Pınar | POST ile URL-encoded istek (çalışıyor) | 1 PASS |  |
| 6 | TC-42 | Pınar | POST yanıtının Content-Type'ı | 1 PASS / 1 FAIL | B-D06 |
| 7 | TC-66 (ek) | Pınar | Karar tablosu: istek formatı × yanıt formatı | 6 PASS |  |
| 8 | TC-73 (ek) | Pınar | POST'ta URL-encoded yanıt da bozuk | 1 PASS / 1 FAIL | B-D07 |
| 9 | TC-74 (ek) | Cem | Accept: */* çalışıyor | 3 PASS |  |
| 10 | ⭐ TC-52 | Cem | PUT: XML'de false → true; URL-encoded istek işleniyor ama yanıt bozuk | 2 FAIL | B-D07, B-D08 |
| 11 | TC-53 | Saime | PATCH: XML çalışıyor; URL-encoded istek işleniyor ama yanıt bozuk | 1 PASS / 1 FAIL | B-D07 |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-11 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 185 (`test_rezervasyon_xml`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_rezervasyon_xml"
   ```

2. **TC-40 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 198 (`test_yanit_content_type`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_yanit_content_type"
   ```

3. **TC-41 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 213 (`test_rezervasyon_urlencoded`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_rezervasyon_urlencoded"
   ```

4. **TC-16 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 55 (`test_xml_olusturma`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_xml_olusturma"
   ```

5. **TC-17 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 74 (`test_urlencoded_olusturma`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_urlencoded_olusturma"
   ```

6. **TC-42 – Pınar.** Aç: `tests/test_03_create_booking.py`, satır 95 (`test_olusturma_content_type`)

   ```bash
   pytest -rA "tests/test_03_create_booking.py::test_olusturma_content_type"
   ```

7. **TC-66 (ek) – Pınar.** Aç: `tests/test_05_ek_teknikler.py`, satır 75 (`test_post_format_karar_tablosu`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_post_format_karar_tablosu"
   ```

8. **TC-73 (ek) – Pınar.** Aç: `tests/test_05_ek_teknikler.py`, satır 247 (`test_post_yanit_dallari`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_post_yanit_dallari"
   ```

9. **TC-74 (ek) – Cem.** Aç: `tests/test_05_ek_teknikler.py`, satır 271 (`test_her_tur_accept`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_her_tur_accept"
   ```

10. **TC-52 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 102 (`test_put_xml_ve_urlencoded`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_xml_ve_urlencoded"
   ```

11. **TC-53 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 321 (`test_patch_xml_ve_urlencoded`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_xml_ve_urlencoded"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest -m "ek or not ek" tests/test_02_get_booking.py::test_rezervasyon_xml tests/test_02_get_booking.py::test_yanit_content_type tests/test_02_get_booking.py::test_rezervasyon_urlencoded tests/test_03_create_booking.py::test_xml_olusturma tests/test_03_create_booking.py::test_urlencoded_olusturma tests/test_03_create_booking.py::test_olusturma_content_type tests/test_05_ek_teknikler.py::test_post_format_karar_tablosu tests/test_05_ek_teknikler.py::test_post_yanit_dallari tests/test_05_ek_teknikler.py::test_her_tur_accept tests/test_04_update_delete.py::test_put_xml_ve_urlencoded tests/test_04_update_delete.py::test_patch_xml_ve_urlencoded
```

### Blok 7 – Dokümandaki PATCH örneği ve Postman canlı gösterim

**Neden bu sırada / bağlantı:** Statik bulgu (dokümanda PATCH örneğinde PUT yazıyor) ile onu kanıtlayan dinamik testler tek blokta: önce apiDoc ekranı, sonra pytest, sonra aynı şey Postman'de canlı. Hocanın 'en az bir tutarsızlığı Postman'de göster' şartı burada karşılanır.

**apiDoc'ta gösterilecek statik bulgular:** S-06 [Saime] (curl -X PUT), S-07 [Saime] ("PUT endpoint")

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | ⭐ TC-31 | Saime | Dokümandaki örnek (PUT) → 400 | 1 FAIL | B-D11 |
| 2 | ⭐ TC-50 | Saime | Aynı gövde PATCH ile → 200 | 1 PASS |  |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-31 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 293 (`test_patch_dokuman_ornegi_put_yontemiyle`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_dokuman_ornegi_put_yontemiyle"
   ```

2. **TC-50 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 308 (`test_patch_ayni_govde_patch_yontemiyle`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_ayni_govde_patch_yontemiyle"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest tests/test_04_update_delete.py::test_patch_dokuman_ornegi_put_yontemiyle tests/test_04_update_delete.py::test_patch_ayni_govde_patch_yontemiyle
```

### Blok 8 – Yetkilendirme

**Neden bu sırada / bağlantı:** Bütün yetki testleri bir arada: önce PUT ve PATCH'te yetkisiz istek reddediliyor mu ve kayıt değişmiyor mu, sonra silme, sonra yetki karar tablosu, en sonda Basic başlığının büyük/küçük harf hatası (B-E01).

**apiDoc'ta gösterilecek statik bulgular:** S-11 [Cem] (bozuk Authorization), S-12 [Bahar] (token açıklamasında PATCH yok), S-17 [Cem] (PUT'ta yetki yazmıyor)

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | TC-26 | Cem | PUT, yetki yok → 403 | 1 PASS |  |
| 2 | TC-27 | Cem | PUT, geçersiz token → 403 | 1 PASS |  |
| 3 | TC-46 | Saime | Yetkisiz PUT/PATCH kaydı değiştirmiyor | 4 PASS |  |
| 4 | TC-47 | Saime | PATCH, yetki yok → 403 | 1 PASS |  |
| 5 | TC-35 | Cem | DELETE, yetki yok → 403 | 1 PASS |  |
| 6 | TC-55 | Cem | Yetkisiz DELETE kaydı silmiyor | 3 PASS |  |
| 7 | TC-67 (ek) | Cem | Karar tablosu: token × Basic, 9 kural | 9 PASS |  |
| 8 | ⭐ TC-72 (ek) | Bahar | basic / BASIC (küçük-büyük harf) reddediliyor | 2 FAIL | B-E01 |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-26 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 122 (`test_put_yetkisiz`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_yetkisiz"
   ```

2. **TC-27 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 130 (`test_put_gecersiz_token`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_gecersiz_token"
   ```

3. **TC-46 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 139 (`test_yetkisiz_guncelleme_kaydi_degistirmez`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_yetkisiz_guncelleme_kaydi_degistirmez"
   ```

4. **TC-47 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 341 (`test_patch_yetkisiz`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_yetkisiz"
   ```

5. **TC-35 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 428 (`test_delete_yetkisiz`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_delete_yetkisiz"
   ```

6. **TC-55 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 436 (`test_yetkisiz_silme_kaydi_silmez`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_yetkisiz_silme_kaydi_silmez"
   ```

7. **TC-67 (ek) – Cem.** Aç: `tests/test_05_ek_teknikler.py`, satır 101 (`test_put_yetki_karar_tablosu`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_put_yetki_karar_tablosu"
   ```

8. **TC-72 (ek) – Bahar.** Aç: `tests/test_05_ek_teknikler.py`, satır 233 (`test_basic_sema_buyuk_kucuk_harf`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_basic_sema_buyuk_kucuk_harf"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest -m "ek or not ek" tests/test_04_update_delete.py::test_put_yetkisiz tests/test_04_update_delete.py::test_put_gecersiz_token tests/test_04_update_delete.py::test_yetkisiz_guncelleme_kaydi_degistirmez tests/test_04_update_delete.py::test_patch_yetkisiz tests/test_04_update_delete.py::test_delete_yetkisiz tests/test_04_update_delete.py::test_yetkisiz_silme_kaydi_silmez tests/test_05_ek_teknikler.py::test_put_yetki_karar_tablosu tests/test_05_ek_teknikler.py::test_basic_sema_buyuk_kucuk_harf
```

### Blok 9 – Bulunmayan kayıt ve HTTP standardı

**Neden bu sırada / bağlantı:** Aynı durum (kayıt yok) her işlemde: GET doğru 404 dönüyor, PUT/PATCH/DELETE yanlışlıkla 405 dönüyor (B-K02) ve 405 yanıtında zorunlu Allow başlığı yok (B-H01). Durum geçiş testleri (silinmiş kayıt) aynı sorunu başka teknikle gösterir.

**apiDoc'ta gösterilecek statik bulgular:** S-08 [Bahar] (id tipi), S-13 [Saime] (hata yanıtları hiç belgelenmemiş)

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | TC-12 | Bahar | GET, bulunmayan ID → 404 | 1 PASS |  |
| 2 | TC-13 | Bahar | GET, ID=abc | 1 PASS |  |
| 3 | TC-71 (ek) | Bahar | Bilinmeyen yol → 404 | 2 PASS |  |
| 4 | ⭐ TC-28 | Cem | PUT, bulunmayan ID → 405 | 1 FAIL | B-K02 |
| 5 | TC-36 | Cem | DELETE, bulunmayan ID → 405 | 1 FAIL | B-K02 |
| 6 | TC-33 | Saime | PATCH, bulunmayan ID → 405 | 1 FAIL | B-K02 |
| 7 | ⭐ TC-48 | Saime | Bu üç 405 yanıtının hiçbirinde zorunlu Allow başlığı yok (RFC 9110 MUST) | 3 FAIL | B-H01 |
| 8 | TC-69 (ek) | Cem | Durum geçiş tablosu: silinmiş kayıtta 405 | 5 PASS / 3 FAIL | B-K02 |
| 9 | TC-70 (ek) | Pınar | Silinen ID tekrar kullanılmıyor | 1 PASS |  |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-12 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 226 (`test_olmayan_id_404`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_olmayan_id_404"
   ```

2. **TC-13 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 235 (`test_sayisal_olmayan_id_4xx`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_sayisal_olmayan_id_4xx"
   ```

3. **TC-71 (ek) – Bahar.** Aç: `tests/test_05_ek_teknikler.py`, satır 220 (`test_bilinmeyen_yol`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_bilinmeyen_yol"
   ```

4. **TC-28 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 157 (`test_put_olmayan_id_404`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_put_olmayan_id_404"
   ```

5. **TC-36 – Cem.** Aç: `tests/test_04_update_delete.py`, satır 447 (`test_delete_olmayan_id_404`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_delete_olmayan_id_404"
   ```

6. **TC-33 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 398 (`test_patch_olmayan_id_404`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_patch_olmayan_id_404"
   ```

7. **TC-48 – Saime.** Aç: `tests/test_04_update_delete.py`, satır 166 (`test_405_yanitinda_allow_basligi`)

   ```bash
   pytest -rA "tests/test_04_update_delete.py::test_405_yanitinda_allow_basligi"
   ```

8. **TC-69 (ek) – Cem.** Aç: `tests/test_05_ek_teknikler.py`, satır 176 (`test_durum_gecis_tablosu`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_durum_gecis_tablosu"
   ```

9. **TC-70 (ek) – Pınar.** Aç: `tests/test_05_ek_teknikler.py`, satır 205 (`test_silinen_id_yeniden_kullanilmaz`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_silinen_id_yeniden_kullanilmaz"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest -m "ek or not ek" tests/test_02_get_booking.py::test_olmayan_id_404 tests/test_02_get_booking.py::test_sayisal_olmayan_id_4xx tests/test_05_ek_teknikler.py::test_bilinmeyen_yol tests/test_04_update_delete.py::test_put_olmayan_id_404 tests/test_04_update_delete.py::test_delete_olmayan_id_404 tests/test_04_update_delete.py::test_patch_olmayan_id_404 tests/test_04_update_delete.py::test_405_yanitinda_allow_basligi tests/test_05_ek_teknikler.py::test_durum_gecis_tablosu tests/test_05_ek_teknikler.py::test_silinen_id_yeniden_kullanilmaz
```

### Blok 10 – Desteklenmeyen Accept ve hatada yan etki

**Neden bu sırada / bağlantı:** Aynı tetikleyici (desteklenmeyen Accept) önce okumada (418), sonra yazma işlemlerinde (418/500) ve en sonda en ciddi sonucu: API hata dediği halde kaydı değiştiriyor (B-E02). Sunumun en güçlü bulgusuyla biter.

**apiDoc'ta gösterilecek statik bulgular:** –

| Sıra | Test | Kim | Ne gösterir | Sonuç | Bulgu |
|---|---|---|---|---|---|
| 1 | ⭐ TC-14 | Bahar | GET, Accept: text/html → 418 | 1 FAIL | B-K05 |
| 2 | TC-75 (ek) | Saime | POST/PUT 418, PATCH 500 | 3 FAIL | B-K05 |
| 3 | ⭐ TC-76 (ek) | Saime | Hata dönüyor ama kayıt oluşuyor/değişiyor | 3 FAIL | B-E02 |

**Testleri tek tek açma ve çalıştırma (sunumdaki sırayla):**

1. **TC-14 – Bahar.** Aç: `tests/test_02_get_booking.py`, satır 244 (`test_desteklenmeyen_accept`)

   ```bash
   pytest -rA "tests/test_02_get_booking.py::test_desteklenmeyen_accept"
   ```

2. **TC-75 (ek) – Saime.** Aç: `tests/test_05_ek_teknikler.py`, satır 291 (`test_desteklenmeyen_accept_yazma`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_desteklenmeyen_accept_yazma"
   ```

3. **TC-76 (ek) – Saime.** Aç: `tests/test_05_ek_teknikler.py`, satır 307 (`test_hatada_yan_etki_yok`)

   ```bash
   pytest -rA -m ek "tests/test_05_ek_teknikler.py::test_hatada_yan_etki_yok"
   ```

Bloğun tamamı tek komutla (yalnızca prova ve yedek için; sunumda testler tek tek çalıştırılır):

```bash
pytest -m "ek or not ek" tests/test_02_get_booking.py::test_desteklenmeyen_accept tests/test_05_ek_teknikler.py::test_desteklenmeyen_accept_yazma tests/test_05_ek_teknikler.py::test_hatada_yan_etki_yok
```

## Postman canlı gösterim (Blok 7 içinde)

1. Postman'de koleksiyon açık, **Environment seçili değil**, `baseUrl = http://localhost:3001`.
2. "4 - Update ve Delete" klasöründe sırayla: hazırlık isteği → TC-24 → TC-31 (PUT, 400) → TC-50 (PATCH, 200).
3. İki yanıtı yan yana göster: aynı gövde, yalnızca yöntem farklı.
4. Yedek tutarsızlıklar (zaman kalırsa ya da hoca isterse): TC-07/esit (Blok 3), TC-37 (Blok 4), TC-20/TC-44 (Blok 5).

*(Tıklama tıklama adımlar Postman provasından sonra eklenecek.)*

## Demo paneli gösterimi (Blok 12)

Bütün testler terminalde gösterildikten sonra, aynı testlerin bir arayüzden de çalıştırılabildiği gösterilir. Panel yeni test yazmaz; aynı pytest testlerini çalıştırır ve sonucu ile HTTP kanıtını tarayıcıda gösterir.

**Hazırlık (sunumdan önce):** Flask kurulu olmalı (`pip install -r requirements.txt`). Üçüncü bir terminalde `python demo/app.py` çalıştırılır, tarayıcıda http://localhost:5000 açık bekletilir (bkz. `demo/BASLAT.md`, adım 4). Sağ üstte "API çalışıyor · localhost:3001" yazmalı.

**Gösterim (öneri, ~2 dk):**

1. Panelin ne olduğunu bir cümleyle söyle: *"Testleri terminal yerine tek tıkla çalıştırıp sonucu ve HTTP kanıtını yan yana gösteren arayüz."*
2. Kişi sekmelerini göster (Bahar / Pınar / Cem / Saime): her kişinin testleri ayrı listelenir. Ek testlerde "Ek" rozeti, her testte beklenti kaynağı rozeti (Doküman / Çıkarım / HTTP / Kalite) görünür.
3. **Öne çıkanlar** sekmesinden bir iki testi çalıştır; öneri: TC-31 (PUT, 400) ve ardından TC-50 (PATCH, 200). Sonuç ve HTTP kanıtı sağda görünür.
4. Filtreleri kısaca göster (test tekniği, beklenti kaynağı, arama kutusu).

⚠️ "Bölümü sırayla çalıştır" düğmesi sunumda kullanılmaz: bir kişinin bütün testlerini art arda çalıştırır ve uzun sürer.

## Yedek plan

| Sorun | Ne yapılır |
|---|---|
| Demo paneli çalışmıyor | Blok 12 atlanır; testler zaten terminalde gösterildi |
| Bir test terminalde beklenmedik sonuç veriyor | Kayıtlı sonuç gösterilir (aşağıdaki satır) ve sonraki teste geçilir |
| API başlamıyor | Kayıtlı sonuçlar gösterilir: `sonuclar/calistirma_20261125-175410/test_raporu.html` ve ek testler için `sonuclar/calistirma_20261210-124609/test_raporu.html` |
| Postman açılmıyor | Aynı istekler `python postman/newman_calistir.py --offline` ile çalıştırılır ya da `sonuclar/newman_calistirma_20261125-175412` gösterilir |
| Süre yetmiyor | Her blokta yalnızca ⭐ testler anlatılır; Blok 11 tek cümleye iner; Blok 12 (panel) atlanır |

## Hocanın sorabileceği sorular (taslak cevaplar)

- **Bir test FAIL olduysa doküman hatalı mı demek?** Her zaman değil. Her testin beklentisinin kaynağı işaretli: doküman, dokümandan çıkarım, HTTP standardı ya da kalite beklentisi. Örneğin bulunmayan kayıtta 404 beklentisi dokümanda yok; o FAIL bir API kalite bulgusu, doküman hatası değil.
- **Neden 59 FAIL var ama 35 bulgu?** Aynı hata birden fazla testte görülüyor. Örneğin yanlış tipin kabul edilmesi POST, PUT ve PATCH'te ayrı testlerle çıkıyor ama tek bulgu sayılıyor. 35, statik ve dinamik benzersiz bulguların toplamı; hepsi doküman hatası da değil.
- **Sınır değer analizini nerede kullandınız?** Tarih filtrelerinde: filtre tarihinin bir gün öncesi, kendisi ve bir gün sonrası (TC-07, TC-08).
- **Kara kutu mu beyaz kutu mu?** Rapordaki testler kara kutu, yalnızca dokümana bakıldı. Sunum için eklenen testlerde kaynak koda bakıp kod kapsamasını ölçtük (beyaz kutu); %85,1'den %92,4'e çıktı.
- **Neden %100 kapsama değil?** Kalan satırlara HTTP isteğiyle ulaşılamıyor; bir kısmı hiç çağrılmayan ölü kod (EK_TESTLER.md).
- **RFC 9110'a göre hangi kural zorunlu?** 405 yanıtında Allow başlığı zorunlu (§15.5.6); API bunu göndermiyor (TC-48). 400/404/406 gibi kodlar ise önerilen tasarım, zorunlu değil.
- **Testler tekrarlanabilir mi?** Aynı API sürümünde üç kez çalıştırıldı, 136 senaryonun hepsi aynı sonucu verdi; testler kendi kayıtlarını oluşturup sonunda siliyor.
- **Neden Postman ve pytest ikisi birden?** pytest ana otomasyon; Postman seçili hataları ikinci bir araçla ve görsel olarak doğruluyor. Newman doğrulama sayar, pytest senaryo sayar; sayılar karşılaştırılmaz.

## Prova kontrol listesi

- [ ] Ekip senaryoyu okudu ve onayladı (bu PR'a yorum olarak).
- [ ] Her kişi kendi bloklarındaki komutları kendi bilgisayarında çalıştırdı.
- [ ] Postman provası yapıldı (Blok 7) ve adımlar bu dosyaya eklendi.
- [ ] Sunumdan en az 2 gün önce tam prova yapıldı; süreler ölçülüp tabloya yazıldı.
