# Sunum test dağılımı (Grup 21)

Sunumda her ekip üyesi **kendi bölümündeki testleri** demo panelinden (ve gerektiğinde Postman'den) canlı çalıştırır.

> ✅ **Demo paneli hazır** (#2 arka yüz, #3 arayüz): `python demo/app.py` → http://localhost:5000. Başlatma adımları: [`demo/BASLAT.md`](demo/BASLAT.md) → "4. Demo panelini başlat". Panel sunumda çalışmazsa aynı testler komut satırından çalıştırılır: aynı dosyada "Panel çalışmazsa" tablosu.

Dört bölüm birlikte projedeki **64 testin 136 senaryosunun tamamını** ve derste anlatılan, projede uygulanan bütün test tekniklerini kapsar.

> Kaynak: son nihai çalıştırma `sonuclar/calistirma_20261125-175410/sonuclar.json`. "Beklenen sonuç" sütunu o çalıştırmada alınan sonuçtur; canlı çalıştırmada da aynısı görülmelidir. Bulgu kodlarının açıklaması `dokumantasyon/BULGULAR.md` ve raporun Tablo 11–13'tedir. Bu tablo `demo/test_dagilimi.json` ile aynı bilgiyi içerir; panel sorumlu ve bulgu bilgisini oradan okur.

## Özet

| Kişi | Bölüm | Test | Senaryo | PASS | FAIL | SKIP | Issue |
|---|---|---|---|---|---|---|---|
| **Bahar Toslak** | Sağlık kontrolü, kimlik doğrulama ve rezervasyon sorgulama | 19 | 34 | 22 | 12 | 0 | #1 |
| **Pınar Karadoğan** | Rezervasyon oluşturma (POST /booking) | 17 | 40 | 18 | 20 | 2 | #2 |
| **Cem Söylemezoğlu** | Tam güncelleme (PUT) ve silme (DELETE) | 15 | 32 | 21 | 10 | 1 | #3 |
| **Saime Ayık** | Kısmi güncelleme (PATCH) ve HTTP standardı | 13 | 30 | 13 | 17 | 0 | #4 |
| **Toplam** | | 64 | 136 | 74 | 59 | 3 | |

## Ek testler: karar tablosu, durum geçiş, beyaz kutu (raporda yok)

Derste işlenen ama raporda olmayan üç teknik için sunuma özel **12 test (49 senaryo)** eklendi. Ayrıntılar, kapsama sonuçları ve yeni bulgular (B-E01, B-E02): [`EK_TESTLER.md`](EK_TESTLER.md).

| Kişi | Ek testler | Teknikler | Senaryo | PASS / FAIL |
|---|---|---|---|---|
| **Bahar Toslak** | TC-65 auth karar tablosu, TC-71 bilinmeyen yol, TC-72 Basic büyük/küçük harf + **kapsama raporu (önce/sonra)** | Karar tablosu, beyaz kutu | 13 | 11 / 2 |
| **Pınar Karadoğan** | TC-66 POST format karar tablosu, TC-70 silinen ID, TC-73 POST yanıt dalları | Karar tablosu, durum geçiş, beyaz kutu | 9 | 8 / 1 |
| **Cem Söylemezoğlu** | TC-67 PUT yetki karar tablosu, TC-69 durum geçiş tablosu, TC-74 `Accept: */*` | Karar tablosu, durum geçiş, beyaz kutu | 20 | 17 / 3 |
| **Saime Ayık** | TC-68 yaşam döngüsü, TC-75 desteklenmeyen Accept, TC-76 hatada yan etki | Durum geçiş, beyaz kutu | 7 | 1 / 6 |
| **Toplam** | 12 test | | 49 | 37 / 12 |

Sunumda ek testler, kişinin rapordaki testlerinden **sonra** gösterilir ve "raporda yok, sunum için ekledik" diye açıkça belirtilir. Panelde bu testler "Ek" etiketiyle ayrı görünür (`demo/test_dagilimi.json` içinde `"ek": true`).

## Test teknikleri kimde?

Hoca bir tekniği sorduğunda o satırdaki kişi örnek testi canlı çalıştırır. Sayılar o tekniği kullanan **test** sayısıdır.

| Teknik | Bahar | Pınar | Cem | Saime | Gösterilecek örnek |
|---|---|---|---|---|---|
| Pozitif test | 9 | 5 | 5 | 4 | TC-15 (geçerli JSON ile kayıt oluşturma) |
| Negatif test | 8 | 12 | 10 | 8 | TC-12 (bulunmayan ID → 404) |
| Eşdeğerlik bölümleme | 7 | 7 | 4 | 4 | TC-43 (her zorunlu alanın ayrı ayrı eksikliği) |
| Sınır değer analizi | 2 | – | – | – | TC-07 ve TC-08 (tarih filtresinde D-1, D, D+1) |
| Yanıt yapısı / şema / veri tipi doğrulama | 4 | 3 | 3 | 3 | TC-44 (totalprice="abc" → null kaydediliyor) |
| Başlık (header) doğrulama | 1 | 1 | – | 1 | TC-48 (405 yanıtında Allow başlığı yok) |
| Doküman örneği doğrulama | 1 | 1 | 1 | 3 | TC-31 ↔ TC-50 (dokümandaki PATCH örneği PUT ile 400) |
| Yetkilendirme testi | 3 | – | 8 | 2 | TC-46 (yetkisiz güncelleme kaydı değiştirmiyor) |
| Statik test (doküman API çalıştırılmadan incelendi) | ✓ | ✓ | ✓ | ✓ | apiDoc sayfasında her kişi kendi endpoint'lerinin S-xx bulgularını gösterir |
| Dinamik test / kara kutu testi | ✓ | ✓ | ✓ | ✓ | Bütün testler: beklenti koddan değil dokümandan türetildi |
| Tekrarlanabilirlik | – | – | – | – | Ortak: aynı 136 senaryo üç çalıştırmada aynı sonucu verdi (rapor Tablo 15) |

## Bahar Toslak – Sağlık kontrolü, kimlik doğrulama ve rezervasyon sorgulama (#1)

**Kapsam:** GET /ping · POST /auth · GET /booking (filtreler) · GET /booking/:id  
**Senaryo:** 34 · **Statik bulgular (apiDoc sayfasında göster):** S-01 (ping: 200/201 çelişkisi), S-08 (id tipi String/Number), S-09 (Accept listesi), S-12 (token açıklamasında PATCH yok), S-18, S-19

| Test | Endpoint | Ne test ediliyor | Teknik | Senaryo | Beklenen sonuç | Bulgu |
|---|---|---|---|---|---|---|
| TC-01 | `GET /ping` | Sağlık kontrolü | Pozitif | 1 | 1 PASS |  |
| TC-02 | `POST /auth` | Geçerli kimlik bilgisiyle token alma | Pozitif, yanıt yapısı | 1 | 1 PASS |  |
| TC-03 | `POST /auth` | Geçersiz kimlik bilgisiyle token üretilmemesi | Negatif, eşdeğerlik bölümleme (geçersiz sınıflar) | 4 | 4 PASS |  |
| TC-04 | `POST /auth` | Eksik alanla token üretilmemesi | Negatif, eşdeğerlik bölümleme (eksik alan) | 3 | 3 PASS |  |
| TC-05 | `GET /booking` | Tüm rezervasyon ID'lerini listeleme | Pozitif, yanıt yapısı | 1 | 1 PASS |  |
| TC-06 | `GET /booking?firstname&lastname` | İsim filtreleri (tek başına ve birlikte) | Pozitif, eşdeğerlik bölümleme | 3 | 3 PASS |  |
| TC-07 | `GET /booking?checkin` | checkin filtresi sınır değerleri | Sınır değer analizi | 3 | 2 PASS, 1 FAIL (FAIL: esit) | B-D01 |
| TC-08 | `GET /booking?checkout` | checkout filtresi sınır değerleri | Sınır değer analizi | 3 | 1 PASS, 2 FAIL (FAIL: bir_gun_once, bir_gun_sonra) | B-D02 |
| TC-09 | `GET /booking?checkin` | Geçersiz tarih ile filtreleme | Negatif, eşdeğerlik bölümleme (geçersiz tarih sınıfları) | 3 | 3 FAIL | B-K03, B-K04 |
| TC-10 | `GET /booking/:id` | Var olan rezervasyonu JSON alma | Pozitif, yanıt şeması doğrulama | 1 | 1 PASS |  |
| TC-11 | `GET /booking/:id` | Var olan rezervasyonu XML alma | Pozitif, yanıt yapısı doğrulama | 1 | 1 PASS |  |
| TC-12 | `GET /booking/:id` | Bulunmayan ID ile sorgu | Negatif | 1 | 1 PASS |  |
| TC-13 | `GET /booking/:id` | Sayısal olmayan ID (abc) | Negatif, eşdeğerlik bölümleme | 1 | 1 PASS |  |
| TC-14 | `GET /booking/:id` | Desteklenmeyen Accept (text/html) | Negatif | 1 | 1 FAIL | B-K05 |
| TC-38 | `POST /auth` | Başarısız kimlik doğrulamanın durum kodu | Negatif | 2 | 2 FAIL | B-K01 |
| TC-39 | `GET /booking?firstname` | Hiçbir kayıtla eşleşmeyen filtre | Negatif, eşdeğerlik bölümleme | 1 | 1 PASS |  |
| TC-40 | `GET /booking/:id` | Yanıt Content-Type başlığı | Pozitif, header doğrulama | 2 | 1 PASS, 1 FAIL (FAIL: xml) | B-D06 |
| TC-41 | `GET /booking/:id` | URL-encoded yanıt (dokümandaki 'URL Response' örneği) | Pozitif, doküman örneği doğrulama | 1 | 1 FAIL | B-D07 |
| TC-56 | `GET /booking?checkin&checkout` | checkin ve checkout birlikte (Example 3) | Pozitif/negatif, eşdeğerlik bölümleme | 1 | 1 FAIL | B-D02 |

## Pınar Karadoğan – Rezervasyon oluşturma (POST /booking) (#2)

**Kapsam:** POST /booking: formatlar, zorunlu alanlar, veri tipleri, yanıt şeması  
**Senaryo:** 40 · **Statik bulgular (apiDoc sayfasında göster):** S-05 (additionalneeds zorunlu görünüyor), S-10 (Content-Type listesi), S-14 (örnek istek/yanıt tarihi), S-16 (yarım açıklama)

| Test | Endpoint | Ne test ediliyor | Teknik | Senaryo | Beklenen sonuç | Bulgu |
|---|---|---|---|---|---|---|
| TC-15 | `POST /booking` | Geçerli JSON ile oluşturma | Pozitif, yanıt şeması doğrulama | 1 | 1 PASS |  |
| TC-16 | `POST /booking` | Geçerli XML ile oluşturma (text/xml) | Pozitif, yanıt yapısı doğrulama | 1 | 1 PASS |  |
| TC-17 | `POST /booking` | URL-encoded ile oluşturma (doküman örneği) | Pozitif, doküman örneği doğrulama | 1 | 1 PASS |  |
| TC-18 | `POST /booking` | Zorunlu alan eksik (firstname): durum kodu | Negatif | 1 | 1 FAIL | B-K03 |
| TC-19 | `POST /booking` | Boş gövde: durum kodu | Negatif | 1 | 1 FAIL | B-K03 |
| TC-20 | `POST /booking` | Yanlış veri tipi: totalprice="abc" | Negatif, eşdeğerlik bölümleme (geçersiz tip) | 1 | 1 FAIL | B-D03 |
| TC-21 | `POST /booking` | Yanlış veri tipi: depositpaid="no" | Negatif, eşdeğerlik bölümleme (geçersiz tip) | 1 | 1 FAIL | B-D03 |
| TC-22 | `POST /booking` | Geçersiz checkin tarihi | Negatif, eşdeğerlik bölümleme (geçersiz tarih sınıfları) | 2 | 2 FAIL | B-D03 |
| TC-23 | `POST /booking` | Mantıksız tarih: checkout < checkin | Negatif | 1 | 1 FAIL | B-K06 |
| TC-37 | `POST /booking` | additionalneeds alanı olmadan oluşturma | Negatif | 1 | 1 FAIL | B-D10 |
| TC-42 | `POST /booking` | Yanıt Content-Type başlığı | Pozitif, header doğrulama | 2 | 1 PASS, 1 FAIL (FAIL: xml) | B-D06 |
| TC-43 | `POST /booking` | Zorunlu alan eksikken kayıt oluşmaması | Negatif, eşdeğerlik bölümleme (her zorunlu alan ayrı) | 6 | 6 PASS |  |
| TC-44 | `POST /booking` | Geçersiz değer kabul edilirse başarılı yanıt şeması | Negatif, yanıt şeması doğrulama | 8 | 2 PASS, 4 FAIL, 2 SKIP (FAIL: additionalneeds_sayi, checkin_tarih_degil, checkout_tarih_degil, totalprice_abc) | B-D04 |
| TC-45 | `POST /booking` | Ondalıklı totalprice (geçerli Number sınıfı) | Pozitif, eşdeğerlik bölümleme (geçerli sınıf) | 1 | 1 FAIL | B-D05 |
| TC-57 | `POST /booking` | bookingdates nesnesi yok, boş veya yanlış yapıda | Negatif, eşdeğerlik bölümleme (geçersiz yapı sınıfları) | 4 | 4 PASS |  |
| TC-59 | `POST /booking` | Diğer alanlarda yanlış veri tipi | Negatif, eşdeğerlik bölümleme (geçersiz tip, alan başına bir temsilci) | 4 | 2 PASS, 2 FAIL (FAIL: additionalneeds_sayi, checkout_tarih_degil) | B-D03 |
| TC-64 | `POST /booking` | Yanlış veri tipinde durum kodu (4xx, 5xx değil) | Negatif | 4 | 4 FAIL | B-D03, B-K03 |

## Cem Söylemezoğlu – Tam güncelleme (PUT) ve silme (DELETE) (#3)

**Kapsam:** PUT /booking/:id · DELETE /booking/:id: yetkilendirme, zorunlu alanlar, veri tipleri, silme  
**Senaryo:** 32 · **Statik bulgular (apiDoc sayfasında göster):** S-02 (silme: 200/201 çelişkisi), S-03 (yol booking/1), S-04 (silmede "update"), S-11 (bozuk Authorization), S-17 (PUT için yetki yazmıyor)

| Test | Endpoint | Ne test ediliyor | Teknik | Senaryo | Beklenen sonuç | Bulgu |
|---|---|---|---|---|---|---|
| TC-24 | `PUT /booking/:id` | Cookie token ile tam güncelleme | Pozitif, yanıt şeması doğrulama | 1 | 1 PASS |  |
| TC-25 | `PUT /booking/:id` | Basic Auth ile tam güncelleme | Pozitif, yanıt şeması doğrulama | 1 | 1 PASS |  |
| TC-26 | `PUT /booking/:id` | Yetkisiz güncelleme (yetki başlığı yok): durum kodu | Negatif | 1 | 1 PASS |  |
| TC-27 | `PUT /booking/:id` | Geçersiz token ile güncelleme: durum kodu | Negatif | 1 | 1 PASS |  |
| TC-28 | `PUT /booking/:id` | Bulunmayan ID'yi güncelleme | Negatif | 1 | 1 FAIL | B-K02 |
| TC-29 | `PUT /booking/:id` | Zorunlu alan eksikken tam güncelleme yapılmaması | Negatif, eşdeğerlik bölümleme (her zorunlu alan ayrı) | 7 | 6 PASS, 1 FAIL (FAIL: additionalneeds) | B-D10 |
| TC-34 | `DELETE /booking/:id` | Cookie token ile silme (Example 1) | Pozitif | 1 | 1 PASS |  |
| TC-35 | `DELETE /booking/:id` | Yetkisiz silme: durum kodu | Negatif | 1 | 1 PASS |  |
| TC-36 | `DELETE /booking/:id` | Bulunmayan ID'yi silme | Negatif | 1 | 1 FAIL | B-K02 |
| TC-52 | `PUT /booking/:id` | XML ve URL-encoded ile tam güncelleme (doküman örnekleri) | Pozitif, doküman örneği doğrulama | 2 | 2 FAIL | B-D07, B-D08, B-D08 |
| TC-54 | `DELETE /booking/:id` | Basic Auth ile silme (Example 2) | Pozitif | 1 | 1 PASS |  |
| TC-55 | `DELETE /booking/:id` | Yetkisiz silme kaydı silmemeli | Negatif, eşdeğerlik bölümleme (yetkisiz istek sınıfları) | 3 | 3 PASS |  |
| TC-58 | `PUT /booking/:id` | bookingdates nesnesi yok, boş veya yanlış yapıda | Negatif, eşdeğerlik bölümleme (geçersiz yapı sınıfları) | 3 | 3 PASS |  |
| TC-60 | `PUT /booking/:id` | Yanlış veri tipiyle tam güncelleme: durum kodu | Negatif, eşdeğerlik bölümleme (geçersiz tip) | 4 | 1 PASS, 3 FAIL (FAIL: checkout_tarih_degil, depositpaid_no, totalprice_abc) | B-D03 |
| TC-61 | `PUT /booking/:id` | Yanlış tip kabul edilirse başarılı yanıt şeması | Negatif, yanıt şeması doğrulama | 4 | 1 PASS, 2 FAIL, 1 SKIP (FAIL: checkout_tarih_degil, totalprice_abc) | B-D04 |

## Saime Ayık – Kısmi güncelleme (PATCH) ve HTTP standardı (#4)

**Kapsam:** PATCH /booking/:id · 405 yanıtında Allow başlığı (RFC 9110 MUST) · Postman canlı tutarsızlık  
**Senaryo:** 30 · **Statik bulgular (apiDoc sayfasında göster):** S-06 (PATCH örneklerinde curl -X PUT), S-07 ("PUT endpoint"), S-15 (örnek istek/yanıt uyuşmuyor), S-13 (hata yanıtları hiç belgelenmemiş)

| Test | Endpoint | Ne test ediliyor | Teknik | Senaryo | Beklenen sonuç | Bulgu |
|---|---|---|---|---|---|---|
| TC-30 | `PATCH /booking/:id` | Kısmi güncelleme (firstname) | Pozitif, yanıt şeması doğrulama | 1 | 1 PASS |  |
| TC-31 | `PATCH /booking/:id` | Doküman örneği: kısmi gövde + örnekteki yöntem (PUT) | Doküman örneği doğrulama (uyarlanmış) | 1 | 1 FAIL | B-D11 |
| TC-32 | `PATCH /booking/:id` | Yanlış veri tipi: totalprice="abc" | Negatif, eşdeğerlik bölümleme (geçersiz tip) | 1 | 1 FAIL | B-D03 |
| TC-33 | `PATCH /booking/:id` | Bulunmayan ID'yi kısmi güncelleme | Negatif | 1 | 1 FAIL | B-K02 |
| TC-46 | `PUT\|PATCH /booking/:id` | Yetkisiz güncelleme kaydı değiştirmemeli | Negatif, eşdeğerlik bölümleme (yetkisiz istek sınıfları) | 4 | 4 PASS |  |
| TC-47 | `PATCH /booking/:id` | Yetkisiz kısmi güncelleme: durum kodu | Negatif | 1 | 1 PASS |  |
| TC-48 | `PUT\|PATCH\|DELETE /booking/:id` | 405 yanıtında Allow başlığı | Negatif, header doğrulama | 3 | 3 FAIL | B-H01 |
| TC-49 | `PATCH /booking/:id` | Her opsiyonel alanın tek başına güncellenmesi | Pozitif, eşdeğerlik bölümleme | 6 | 4 PASS, 2 FAIL (FAIL: yalniz_checkin, yalniz_checkout) | B-D09 |
| TC-50 | `PATCH /booking/:id` | Aynı kısmi gövde doğru yöntemle (PATCH) | Pozitif, karşılaştırmalı doğrulama | 1 | 1 PASS |  |
| TC-51 | `PATCH /booking/:id` | Geçersiz değer kabul edilirse başarılı yanıt şeması | Negatif, yanıt şeması doğrulama | 1 | 1 FAIL | B-D04 |
| TC-53 | `PATCH /booking/:id` | XML ve URL-encoded ile kısmi güncelleme (doküman örnekleri) | Pozitif, doküman örneği doğrulama | 2 | 1 PASS, 1 FAIL (FAIL: urlencoded) | B-D07 |
| TC-62 | `PATCH /booking/:id` | Diğer alanlarda yanlış veri tipi: durum kodu | Negatif, eşdeğerlik bölümleme (geçersiz tip) | 4 | 4 FAIL | B-D03 |
| TC-63 | `PATCH /booking/:id` | Diğer yanlış tipler kabul edilirse yanıt şeması | Negatif, yanıt şeması doğrulama | 4 | 1 PASS, 3 FAIL (FAIL: bookingdates_metin, checkin_tarih_degil, lastname_sayi) | B-D04 |

## Sunumda her kişinin akışı (önerilen, kişi başı ~4–5 dk)

1. **Doküman:** apiDoc sayfasında kendi endpoint'ini aç; dokümanın ne vaat ettiğini (parametre, zorunlu alan, durum kodu) ve statik bulgularını göster.
2. **Pozitif test:** bir PASS testi çalıştır ("doküman doğru söylüyor").
3. **Teknik:** bölümündeki öne çıkan tekniği göster (sınır değer, eşdeğerlik, yetkilendirme, veri tipi...).
4. **Tutarsızlık:** bir FAIL testi çalıştır; panelde "dokümanda beklenen – API'de gerçekleşen – sonuç" sütunlarını ve bulgu kodunu göster; Tablo 13'teki önerilen düzeltmeyi söyle.
5. Hoca isterse bölümündeki herhangi bir testi listeden seçip çalıştır.

Not: FAIL her zaman dokümantasyon hatası demek değildir. Beklenti kaynağı "Kalite" olan FAIL'ler API kalite bulgusudur (B-K), "HTTP" olanlar RFC 9110 ihlalidir (B-H).
