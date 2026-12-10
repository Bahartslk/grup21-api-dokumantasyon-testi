# Benzersiz bulgular ve test eşleşmeleri

**Kanıt kaynağı:** Son nihai çalıştırma `sonuclar/calistirma_20261125-175410/` (pytest) ve `sonuclar/newman_calistirma_20261125-175412/` (Newman, maskeli, `--offline`).

**Test edilen sürüm:**
- API: Restful-Booker commit `619d03162c050baae7d22fdcf983a22f9da6faed`, yerel olarak `http://localhost:3001`.
- Doküman: `apidoc_ham/api_data.json`. Yerel `/apidoc` kopyasıyla SHA-256 değeri aynı.
- Önceki nihai çalıştırmalar (`calistirma_20261125-174349`, `-174442`) aynı sonuçları verdi. TC-52 ve TC-53'teki yanıt/etki ayrımı sonuç sayılarını değiştirmedi; yalnızca kanıtı genişletti.

> **Senaryo sayısı bulgu sayısı değildir.** Pytest 136 senaryodan 59'unu FAIL olarak raporladı. Bu FAIL'lerin hepsi aşağıdaki bulgulardan birine bağlanır. Birden fazla senaryo aynı kök nedeni gösterebilir; böyle bir durumda bulgu **bir kez** sayılır.
>
> **"Belgelenmemiş davranış" bir gözlemdir.** `sonuclar.json` içindeki `belgelenmemis_davranis` alanı yalnızca o davranışın dokümanda tanımlı olmadığını not eder. Bunların ortak sonucu tek bir doküman eksikliğidir (B-D12).

**Bulgu türleri:**

| Kısaltma | Anlamı |
|---|---|
| D-uyumsuzluk | Dokümanda doğrudan yazan davranışa aykırı |
| Ç-uyumsuzluk | Dokümandan çıkarılan beklentiye aykırı |
| Doküman hatası / eksikliği | Doküman yanlış ya da eksik |
| HTTP | RFC 9110'un zorunlu (MUST) kuralının ihlali |
| Kalite | Dokümanda olmayan API kalite problemi; doküman hatası değildir |

## 1. Dokümantasyonla ilgili dinamik bulgular

| ID | Tür | Doküman maddesi | Test ID'leri | Beklenen | Gerçekleşen | Önerilen düzeltme |
|---|---|---|---|---|---|---|
| B-D01 | D-uyumsuzluk | GetBookingIds → checkin: "greater than or equal" | TC-07/esit (FAIL); TC-07/bir_gun_once ve /bir_gun_sonra (PASS); Postman TC-07/esit | checkin = filtre tarihi olan kayıt döner | Dönmüyor. Önceki gün dönmüyor, sonraki gün dönüyor; yani bu biçimdeki tarihlerde filtre "büyük" gibi çalışıyor | API: tarihleri tarih olarak karşılaştırıp `$gte` kullanmak. Doküman (mevcut davranışa göre): "greater than" |
| B-D02 | D-uyumsuzluk | GetBookingIds → checkout: "greater than or equal" | TC-08/bir_gun_once ve /bir_gun_sonra (FAIL); TC-08/esit (PASS); TC-56 (FAIL, aynı kök neden); Postman TC-08 | Sınırdan önceki checkout dönmez, sonraki döner | Bir gün önceki **döndü**, bir gün sonraki **dönmedi**, eşit tarih döndü. İki filtre birlikte kullanıldığında (TC-56) iki koşulu da sağlayan kayıt dönmedi | API: `$gte` ve tarih karşılaştırması. Doküman mevcut davranışı anlatacaksa bunu açıkça yazmalı |
| B-D03 | Ç-uyumsuzluk | CreateBooking, UpdateBooking ve PartialUpdateBooking'deki tipler (Number, Boolean, String, Date) | POST: TC-20, TC-21, TC-22/*, TC-59/additionalneeds_sayi, TC-59/checkout_tarih_degil. PUT: TC-60/totalprice_abc, /depositpaid_no, /checkout_tarih_degil. PATCH: TC-32, TC-62/* | Tipe aykırı değer reddedilir (2xx dönmez) | HTTP 200 ile kabul ediliyor | API: tip doğrulaması. Doküman: hatalı tipte ne döneceği yazılmalı |
| B-D04 | D-uyumsuzluk | Success 200 alan tipleri | TC-44/totalprice_abc, /checkin_tarih_degil, /checkout_tarih_degil, /additionalneeds_sayi; TC-51; TC-61/totalprice_abc, /checkout_tarih_degil; TC-63/lastname_sayi, /checkin_tarih_degil, /bookingdates_metin; Postman TC-44 | Başarılı yanıt ve sonraki GET belgelenen tiplere uyar | `totalprice: null`, tarih `"0NaN-aN-aN"`, `lastname` ve `additionalneeds` sayı olarak dönüyor. Aynı değerler sonraki GET'te de okunuyor | API: geçersiz değeri reddetmek. Doküman: alan tiplerinin garantisini mevcut davranışa göre düzeltmek |
| B-D05 | Ç-uyumsuzluk (değer koruma) | CreateBooking → totalprice {Number} | TC-45 | 111.5 değişmeden saklanır | Yanıt ve GET'te 111. Değer hâlâ bir Number, yani **tip ihlali değil**, ondalık kısım kayboluyor | Doküman: tip "Integer" olarak belirtilmeli, ya da API ondalığı korumalı |
| B-D06 | Ç-uyumsuzluk | Accept: "Sets what format the response body is returned in" (application/xml) | TC-40/xml, TC-42/xml; Postman TC-40/xml | XML yanıtının Content-Type'ı application/xml veya text/xml | `text/html; charset=utf-8`. Gövde geçerli XML (TC-11 ve TC-16 PASS) | API: doğru Content-Type. Not: RFC 9110 §8.3 bunu "SHOULD" olarak ister, zorunlu değildir |
| B-D07 | D-uyumsuzluk | GetBooking, UpdateBooking, PartialUpdateBooking → "URL Response" örnekleri | TC-41; TC-52/urlencoded ve TC-53/urlencoded → `[yanıt]` kontrolü | `Accept: application/x-www-form-urlencoded` ile URL-encoded **yanıt** | HTTP **200** ve gövdede `formurlencoded is not a function` | API: yanıt üretimini düzeltmek, hata durumunda 5xx dönmek. **URL-encoded *istek* gövdesi ayrı bir konudur ve işleniyor:** POST'ta TC-17 PASS. PATCH'te bağımsız JSON GET güncellemenin uygulandığını gösterdi (TC-53/urlencoded `[etki]` uygun). PUT'ta `depositpaid` dışındaki bütün alanlar güncellendi (bkz. B-D08) |
| B-D08 | D-uyumsuzluk | UpdateBooking → XML ve URLencoded örnekleri; depositpaid {Boolean} | TC-52/xml (`[yanıt]` ve `[etki]`), TC-52/urlencoded (`[etki]`) | XML veya URL-encoded ile gönderilen `depositpaid=false` false olarak saklanır | Hem yanıtta hem bağımsız GET'te `true` (diğer alanlar doğru güncelleniyor) | API: metin olarak gelen "false" değerini Boolean'a doğru çevirmek |
| B-D09 | D-uyumsuzluk | PartialUpdateBooking → `bookingdates.checkin` / `checkout` ayrı ayrı opsiyonel | TC-49/yalniz_checkin, TC-49/yalniz_checkout (FAIL); diğer TC-49 parametreleri PASS | Yalnızca gönderilen tarih değişir | Gönderilmeyen tarih `"0NaN-aN-aN"` oluyor | API: iç içe nesneyi birleştirerek güncellemek. Doküman: bookingdates'in bütün olarak gönderilmesi gerektiği yazılmalı |
| B-D10 | Doküman hatası (S-05 ile aynı) | CreateBooking ve UpdateBooking → additionalneeds (`optional: false`) | TC-37, TC-29/additionalneeds; Postman TC-37 | Zorunlu alan eksikse istek başarılı olmaz | POST ve PUT HTTP 200 ile başarılı | Doküman: `[additionalneeds]` (opsiyonel) |
| B-D11 | Doküman hatası (S-06 ile aynı) | PartialUpdateBooking → örnekler `curl -X PUT` | TC-31 (FAIL, 400) ↔ TC-50 (PASS); Postman TC-31 ↔ TC-50 | Örnek çalışır | Örnekteki PUT yöntemi kısmi gövdeyle 400 alıyor; aynı gövde PATCH ile 200 alıyor | Doküman: `-X PATCH` |
| B-D12 | Doküman eksikliği (S-13 ile aynı) | Hiçbir endpoint'te hata yanıtı tanımlı değil | Belgelenmemiş davranış gözlenen bütün senaryolar, örneğin TC-03, 04, 09, 12, 13, 14, 18, 19, 23, 26, 27, 28, 33, 35, 36, 38, 47, 64 (PASS olanlar dahil) | Hata durumları belgelenir | Belgelenmemiş | Hata yanıtları API'nin **gerçek** davranışına göre belgelenmeli |

## 2. HTTP standardı (zorunlu kural)

| ID | Kural | Test ID'leri | Gerçekleşen | Öneri |
|---|---|---|---|---|
| B-H01 | RFC 9110 §15.5.6: 405 yanıtı `Allow` başlığı içermek **ZORUNDADIR** | TC-48/PUT, /PATCH, /DELETE; Postman TC-48 | 405 yanıtlarında `Allow` başlığı yok | API: `Allow` başlığı eklemek. Bulunmayan kayıt için 405 yerine 404 dönmek de bu sorunu ortadan kaldırır (bkz. B-K02) |

## 3. API kalite bulguları (doküman hatası değildir; dokümanda tanımlı değil)

| ID | Konu | Test ID'leri | Gerçekleşen | Kalite beklentisi |
|---|---|---|---|---|
| B-K01 | Başarısız kimlik doğrulama | TC-38/*; Postman TC-38 | HTTP 200 ve `{"reason":"Bad credentials"}`. Token üretilmiyor (TC-03 ve TC-04 PASS) | 4xx |
| B-K02 | Bulunmayan kayıt üzerinde PUT, PATCH ve DELETE | TC-28, TC-33, TC-36; Postman TC-28, TC-36 | 405 Method Not Allowed. GET aynı durumda 404 dönüyor (TC-12 PASS) | 404 |
| B-K03 | İstemci girdisi hatasında sunucu hatası | TC-09/tarih_degil, TC-18, TC-19, TC-64/firstname_sayi, TC-64/lastname_dizi; ayrıca TC-60/firstname_sayi kanıtında PUT 500 | HTTP 500 | 4xx (400) |
| B-K04 | Geçersiz tarih filtresinin sessizce kabul edilmesi | TC-09/farkli_bicim, TC-09/takvimde_olmayan_gun | HTTP 200 | 4xx |
| B-K05 | Desteklenmeyen Accept | TC-14; Postman TC-14 | HTTP 418 | RFC 9110 §12.5.1'deki iki seçenekten biri: 406 ya da desteklenen formatta 200 |
| B-K06 | checkout < checkin (iş kuralı) | TC-23 | HTTP 200 | 4xx. Bu bir iş kuralıdır; RFC ile ilgisi yoktur |

TC-64/additionalneeds_sayi ve TC-64/checkout_tarih_degil de FAIL oldu (HTTP 200). Bu iki senaryo B-D03'teki "geçersiz tipin kabul edilmesi" bulgusunun kalite tarafıdır; ayrı bir bulgu olarak sayılmaz.

## 4. Yorum notları

- **Filtrelerin mekanizması (B-D01, B-D02):** Kaynak kod `routes/index.js` filtre değerini `new Date(q).toISOString()` ile `"2036-06-01T00:00:00.000Z"` biçimine çeviriyor. checkin için `$gt`, checkout için `$lt` kullanıyor. LokiJS'in `gtHelper`/`ltHelper` fonksiyonları sayıya çevrilemeyen iki metni JS sözlük sırasıyla karşılaştırıyor (`node_modules/lokijs/src/lokijs.js`). Kayıttaki `"2036-06-01"` metni, kendi ISO zaman damgasından "küçük" sayılıyor. Bu yüzden:
  - checkin'de eşit tarih dışlanıyor.
  - checkout'ta eşit tarih dahil ediliyor; TC-08/esit'in PASS olmasının nedeni budur.

  Bu açıklama yalnızca test edilen `CCYY-MM-DD` biçimi için geçerlidir. Filtrenin her koşulda matematiksel olarak "≤" ya da ">" gibi çalıştığı iddia edilmez.
- **GET ile okuma kalıcılık kanıtı değildir.** API, LokiJS veritabanını (`new loki('booking.db')`) kaydetme ayarı olmadan açıyor ve veriyi bellekte tutuyor. Testlerdeki sonraki GET yalnızca verinin çalışan API sürecinde okunabildiğini gösterir.
- **Belgelenmemiş durum kodları:** 404, 405, 418 ve 500 gibi kodlar dokümanda olmadığı için doküman sözleşmesinin ihlali sayılmaz. Bunlar kalite bulgularıdır (B-K01…B-K06). Dokümanda eksik olan şey hata davranışının hiç belgelenmemesidir (B-D12).
- **RFC 9110:**
  - Zorunlu (MUST) kural yalnızca B-H01'dir.
  - Content-Type (§8.3) bir "SHOULD"dur.
  - 400, 404 ve 406 uygun kodlardır ama zorunlu değildir.

## 5. Statik bulgularla ilişki

| Statik bulgu | Dinamik karşılığı |
|---|---|
| S-05 | B-D10 |
| S-06 | B-D11 |
| S-13 | B-D12 |
| S-09 (Accept listesi ile URL Response örneklerinin çelişmesi) | B-D07'deki URL-encoded yanıt sorunuyla aynı bölgede, ama ayrı konu: S-09 doküman içi çelişki, B-D07 API davranışı |

Diğer statik bulgular yalnızca statik incelemede yer alır: S-01…S-04, S-07, S-08, S-10, S-11, S-12, S-14…S-19.

## 6. Sayım özeti

| Ölçü | Değer | Kaynak |
|---|---|---|
| Toplam senaryo / FAIL senaryo | 136 / 59 | `sonuclar.json` → `meta` |
| Belgelenmemiş davranış gözlenen senaryo | 49 | `meta.belgelenmemis_davranis_gozlenen_senaryo` |
| Benzersiz dinamik bulgu | 19: B-D01…B-D12 (12), B-H01 (1), B-K01…B-K06 (6) | Bu tablo |
| Statik bulgu | 19 (S-01…S-19). Bunlardan 3'ü dinamik bulgularla örtüşüyor | `STATIK_INCELEME.md` |
| Benzersiz bulgu (statik ve dinamik birleşik) | 35 = 19 + 19 − 3 | Bu tablo |
