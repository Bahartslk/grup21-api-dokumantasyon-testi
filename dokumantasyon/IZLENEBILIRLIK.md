# Dokümantasyon gereksinimleri → test izlenebilirlik tablosu

**Kaynak:** `apidoc_ham/api_data.json` (bkz. `API_DOKUMANTASYONU.md`). "P" sütunu, senaryonun Postman koleksiyonunda da bulunduğunu gösterir. Sonuçlar ve bulgu eşleşmesi için bkz. `BULGULAR.md`.

**Beklenti kaynağı kısaltmaları:**

| Kısaltma | Anlamı |
|---|---|
| D | Doğrudan dokümanda yazan davranış |
| Ç | Dokümandan çıkarılan beklenti |
| H | RFC 9110'un zorunlu (MUST) kuralı |
| K | Dokümanda olmayan kalite beklentisi |

> **Bir test ID'sinin tabloda bulunması tek başına kapsam kanıtı değildir.** "Nasıl doğrulanıyor" sütunu, testin gereksinimi gerçekten neyle kontrol ettiğini yazar.

## 1. Doküman gereksinimleri (D / Ç)

### 1.1 Ping ve CreateToken

| No | Gereksinim | Testler | Nasıl doğrulanıyor | Kaynak | P |
|---|---|---|---|---|---|
| R-01 | Ping 201 döner (örnek yanıt) | TC-01 | Durum kodu | D | P |
| R-02 | Geçerli kimlik → 200 + `token` {String} | TC-02 | Durum kodu, token tipi ve boş olmama, Content-Type | D (Content-Type: Ç) | P |
| R-03 | `username` / `password` zorunlu {String} | TC-04/*, TC-03/sifre_string_degil | Yanıtta token olmaması | Ç | — |
| R-04 | Token yalnızca geçerli kimlikle verilir | TC-03/* (4 geçersiz sınıf) | Yanıtta token olmaması | Ç | P |

### 1.2 GetBookingIds (GET /booking)

| No | Gereksinim | Testler | Nasıl doğrulanıyor | Kaynak | P |
|---|---|---|---|---|---|
| R-05 | `[{bookingid: Number}]`, benzersiz ID'ler | TC-05 | Dizi yapısı, tip, benzersizlik, hazırlık kaydının listede olması | D | P |
| R-06 | `firstname`, `lastname` filtreleri (tek başına ve birlikte, Example 2) | TC-06/* (A/B/C sınıfları), TC-39 | Dönmesi gerekenler var, dönmemesi gerekenler yok; eşleşmeyen filtre boş liste döner | D / Ç | P |
| R-07 | `checkin` ≥ filtre tarihi | TC-07/bir_gun_once, /esit, /bir_gun_sonra | Sınır değer analizi: D-1 dönmez, D ve D+1 döner | D | P (esit) |
| R-08 | `checkout` ≥ filtre tarihi | TC-08/bir_gun_once, /esit, /bir_gun_sonra | Sınır değer analizi | D | P (bir_gun_sonra) |
| R-09 | checkin + checkout birlikte (Example 3) | TC-56 | Uygun kayıt döner, uygun olmayan dönmez | D | — |

### 1.3 GetBooking (GET /booking/:id)

| No | Gereksinim | Testler | Nasıl doğrulanıyor | Kaynak | P |
|---|---|---|---|---|---|
| R-10 | JSON yanıtı: 8 alan, tipleri, gerçek takvim tarihi | TC-10 | Şema ve değerler | D | P |
| R-11 | XML yanıtı (`<booking>`) | TC-11 | Alanlar, metin tipleri, değerler | D | P |
| R-12 | URL-encoded yanıtı ("URL Response" örneği) | TC-41 | Ayrıştırılan alanlar ve değerler | D | — |
| R-13 | Accept → yanıt formatı → Content-Type | TC-40/json, /xml | Content-Type başlığı | Ç | P |
| R-14 | `id` path parametresi (GetBooking'de String, diğer bölümlerde Number: S-08) | TC-10, TC-13 ve bütün PUT/PATCH/DELETE testleri | — | D | P |

### 1.4 CreateBooking (POST /booking)

| No | Gereksinim | Testler | Nasıl doğrulanıyor | Kaynak | P |
|---|---|---|---|---|---|
| R-15 | JSON istek → 200, `{bookingid, booking}` | TC-15 | Şema, değerler, sonraki GET ile okuma | D | P |
| R-16 | XML istek (`Content-Type: text/xml`) → `<created-booking>` | TC-16 | Alanlar, değerler, sonraki GET | D | — |
| R-17 | URL-encoded istek (örnek) | TC-17 | Değerler, sonraki GET | D | — |
| R-18 | Yanıt Content-Type (Accept json/xml) | TC-42/json, /xml | Content-Type başlığı | Ç | — |
| R-19 | 6 zorunlu alan, her biri ayrı ayrı | TC-43/* | Başarılı (2xx) olmamalı | Ç | — |
| R-20 | bookingdates {Object}: nesne yok, boş, metin, dizi | TC-57/* | Başarılı (2xx) olmamalı | Ç | — |
| R-21 | `additionalneeds` zorunlu (`optional: false`) | TC-37 | Başarılı (2xx) olmamalı | Ç | P |
| R-22 | Tipler: totalprice {Number}, depositpaid {Boolean}, checkin {Date} | TC-20, TC-21, TC-22/* | Reddedilmeli: 2xx olmamalı | Ç | P |
| R-23 | Tipler: firstname, lastname, additionalneeds {String}, checkout {Date} | TC-59/* | Reddedilmeli: 2xx olmamalı | Ç | — |
| R-24 | Geçersiz değer kabul edilirse Success 200 tipleri korunur | TC-44/* (8 temsilci) | Yanıt şeması ve sonraki GET şeması; reddedilirse SKIP | D | P |
| R-25 | Number tipinin geçerli sınıfı (ondalık) | TC-45 | Değerin korunması | Ç | — |

### 1.5 UpdateBooking (PUT /booking/:id)

| No | Gereksinim | Testler | Nasıl doğrulanıyor | Kaynak | P |
|---|---|---|---|---|---|
| R-26 | Cookie token / Basic Auth ile tam güncelleme | TC-24 / TC-25 | Şema, bütün alanlar, sonraki GET | D | P (TC-24) |
| R-27 | XML ve URL-encoded örnekleri | TC-52/xml, /urlencoded | İki ayrı kontrol: `[yanıt]` istenen formatta doğru alanlar; `[etki]` bağımsız JSON GET ile güncellemenin uygulanması (biri başarısız olsa da diğeri çalışır) | D | — |
| R-28 | Bütün alanlar zorunlu (7 alan ayrı ayrı) | TC-29/* | 2xx olmamalı ve kayıt değişmemeli | Ç | — |
| R-29 | bookingdates: nesne yok, boş, metin | TC-58/* | 2xx olmamalı ve kayıt değişmemeli | Ç | — |
| R-30 | Tipler (4 temsilci) | TC-60/* | 2xx olmamalı ve kayıt değişmemeli | Ç | — |
| R-31 | Kabul edilirse Success 200 tipleri | TC-61/* | Yanıt ve GET şeması; reddedilirse SKIP | D | — |

### 1.6 PartialUpdateBooking (PATCH /booking/:id)

| No | Gereksinim | Testler | Nasıl doğrulanıyor | Kaynak | P |
|---|---|---|---|---|---|
| R-32 | Kısmi güncelleme; gönderilmeyen alanlar korunur | TC-30, TC-49/* (6 opsiyonel alan) | Bütün alanlar, sonraki GET | D | — |
| R-33 | JSON örneği (PUT ile yazılmış, S-06) | TC-31 (örnekteki yöntem) ↔ TC-50 (PATCH) | Durum kodu; TC-50'de değerler | D | P |
| R-34 | XML ve URL-encoded örnekleri | TC-53/xml, /urlencoded | `[yanıt]` ve `[etki]` (bağımsız JSON GET) ayrı ayrı | D | — |
| R-35 | Tipler | TC-32 (totalprice), TC-62/* (4 temsilci) | Reddedilmeli: 2xx olmamalı | Ç | — |
| R-36 | Kabul edilirse Success 200 tipleri | TC-51, TC-63/* | Yanıt ve GET şeması; reddedilirse SKIP | D | — |

### 1.7 DeleteBooking ve yetkilendirme

| No | Gereksinim | Testler | Nasıl doğrulanıyor | Kaynak | P |
|---|---|---|---|---|---|
| R-37 | DELETE + Cookie (Example 1) / + Basic (Example 2) → 201 | TC-34 / TC-54 | Durum kodu; sonraki GET 2xx dönmemeli | D (GET: Ç) | P (TC-34) |
| R-38 | Güncelleme ve silme yetki ister (Cookie veya Basic) | TC-46/* (PUT ve PATCH), TC-55/* (DELETE) | Yetkisiz istekten sonra kaydın GET ile değişmemiş ya da hâlâ var olması | Ç | P (TC-46/put_yetki_yok) |
| R-39 | PATCH için Cookie token (CreateToken açıklamasında PATCH yok: S-12) | TC-50 | Durum kodu ve değerler | D | P |

## 2. HTTP standardı (H, zorunlu kural)

| No | Kural | Testler | P |
|---|---|---|---|
| H-01 | RFC 9110 §15.5.6: 405 yanıtında `Allow` başlığı zorunludur | TC-48/PUT, /PATCH, /DELETE (405 dönmezse SKIP) | P |

## 3. Kalite beklentileri (K, dokümanda yok; doküman hatası sayılmaz)

| No | Beklenti | Testler | P |
|---|---|---|---|
| K-01 | Başarısız kimlik doğrulama 4xx döner | TC-38/* | P |
| K-02 | Hatalı veya takvimde olmayan tarih filtresi 4xx döner | TC-09/* | — |
| K-03 | Bulunmayan kayıt 404 döner | TC-12, TC-28, TC-33, TC-36 | P (TC-28, TC-36) |
| K-04 | Sayısal olmayan ID 4xx döner | TC-13 | — |
| K-05 | Desteklenmeyen Accept için 406 ya da desteklenen formatta 200 (RFC 9110 §12.5.1) | TC-14 | P |
| K-06 | Eksik alan, boş gövde veya yanlış tipte 4xx döner (5xx değil) | TC-18, TC-19, TC-64/* | P (TC-18) |
| K-07 | checkout < checkin reddedilir (iş kuralı) | TC-23 | — |
| K-08 | Yetkisiz istekte 401 ya da 403 döner | TC-26, TC-27, TC-35, TC-47 | P (TC-26) |

## 4. Doküman örnekleri → test

| Doküman örneği | Test | Birebir mi? |
|---|---|---|
| CreateToken Example 1 | TC-02 | Gövde ve başlıklar aynı; istemci requests |
| GetBookingIds Example 1 / 2 / 3 | TC-05 / TC-06 / TC-56 | Filtre değerleri test kayıtlarına göre değiştirildi |
| GetBooking Example 1 | TC-10, TC-11, TC-41 | ID test kaydı; Accept başlığı eklendi |
| CreateBooking JSON / XML / URLencoded | TC-15 / TC-16 / TC-17 | Soyadı benzersiz yapıldı |
| UpdateBooking JSON / XML / URLencoded | TC-24 / TC-52/xml / TC-52/urlencoded | ID ve token test için; değerler farklı |
| PartialUpdateBooking JSON | TC-31 (PUT), TC-50 (PATCH) | **Birebir değil.** ID, token ve istemci değişti; yöntem, başlıklar ve gövde aynı |
| PartialUpdateBooking XML / URLencoded | TC-53/* | Yöntem PATCH olarak kullanıldı (örnekte PUT, S-06) |
| DeleteBooking Example 1 / 2 | TC-34 / TC-54 | ID ve token test için |

## 5. Uygulanan test teknikleri

| Teknik | Nerede |
|---|---|
| Statik doküman incelemesi | `STATIK_INCELEME.md` (S-01…S-19) |
| Dinamik kara kutu API testi | Bütün `tests/` ve Postman. Beklentiler kaynak koddan türetilmedi; kaynak kod yalnızca kök neden açıklamasında kullanıldı (`BULGULAR.md` §4) |
| Pozitif / negatif test | Her endpoint (örn. TC-15 ↔ TC-43, TC-24 ↔ TC-26) |
| Eşdeğerlik bölümleme | TC-03, 04, 06, 09, 22, 43, 57, 58, 59, 60, 62, 64 (geçersiz sınıflar); TC-45, TC-49 (geçerli sınıflar); TC-46, TC-55 (yetkisiz istek sınıfları) |
| Sınır değer analizi | TC-07, TC-08 (D-1 / D / D+1) |
| Yanıt şeması doğrulama | `rezervasyon_semasi_hatalari`, `metin_rezervasyon_hatalari` (conftest.py); kabul edilen geçersiz değerler için TC-44, 51, 61, 63 |
| Header doğrulama | TC-02, 40, 42 (Content-Type); TC-48 (Allow) |
| Doküman örneklerinin doğrulanması | Bölüm 4 |

## 6. Bilinçli olarak test edilmeyenler ve sınırlar

| Konu | Neden |
|---|---|
| POST/PUT yanıtının `Accept: application/x-www-form-urlencoded` ile alınması (CreateBooking'deki URL Response) | URL-encoded yanıt üretimi GET, PUT ve PATCH'te zaten bozuk (B-D07). Aynı kök nedeni POST'ta tekrar test etmek yeni bilgi vermez |
| Dokümante edilmemiş endpoint/yöntem keşfi, performans, güvenlik | Proje kapsamı dışında |
| Hata mesajı metinleri | Doküman hiçbir hata gövdesi tanımlamıyor (S-13) |
| Disk kalıcılığı | API veriyi bellekte tutuyor; sonraki GET yalnızca süreç içindeki okunabilirliği gösterir |
