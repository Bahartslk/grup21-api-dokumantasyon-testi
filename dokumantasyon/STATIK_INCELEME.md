# Statik dokümantasyon incelemesi

Bu bölüm dinamik testlerden **ayrıdır**. API'ye hiçbir istek gönderilmeden yalnızca doküman okundu.

- **Kaynak:** `apidoc_ham/api_data.json`. Erişim tarihi 25.11.2026, doküman üretim zamanı 11.06.2025 (bkz. `KAYNAK.md`).
- **Doğrulama:** Aşağıdaki her ifade bu dosyadaki alanla karşılaştırıldı.
- **Okuma yolu:** "Bölüm" sütunundaki yol `api_data.json` içinde şöyle okunur: endpoint adı → alan grubu → alan. Örneğin `DeleteBooking → parameter → id`.

**Bulgu türleri:**
- **Hata:** Dokümanda yanlış bilgi var.
- **Eksiklik:** Gerekli bilgi dokümanda hiç yok.
- **Tutarsızlık:** Dokümanın iki yeri birbiriyle çelişiyor.
- **Uyumsuzluk:** Doküman ile API davranışı çelişiyor. Bu tür ancak dinamik testle kanıtlanır, bu yüzden aşağıda yalnızca "ilgili test" olarak gösterilir.

| No | Bölüm | Dokümandaki mevcut ifade | Tür | Problem | Düzeltme önerisi | İlgili dinamik test |
|---|---|---|---|---|---|---|
| S-01 | HealthCheck → success | Grup başlığı `Success 200`, alan açıklaması "Default HTTP 201 response", örnek `HTTP/1.1 201 Created` | Tutarsızlık | Başlık 200, örnek 201 diyor | Başlığı `Success 201` yap | TC-01 |
| S-02 | DeleteBooking → success | Grup başlığı `Success 200`, açıklama "Default HTTP 201 response", örnek `HTTP/1.1 201 Created` | Tutarsızlık | Başlık 200, örnek 201 diyor | Başlığı `Success 201` yap. Silme için 200/204 tercih edilecekse bu bir **API değişikliği önerisidir** ve ayrı belirtilmelidir | TC-34, TC-54 |
| S-03 | DeleteBooking → `url` | `booking/1` | Hata | Endpoint yolu sabit bir ID gösteriyor. Diğer bölümlerde `booking/:id` kullanılıyor | `@api {delete} booking/:id DeleteBooking` | — |
| S-04 | DeleteBooking → parameter → id | "ID for the booking you want to update" | Hata (kopyala-yapıştır) | Silme işleminde "update" yazıyor | "ID for the booking you want to delete" | — |
| S-05 | CreateBooking → parameter → additionalneeds | `optional: false`, yani zorunlu gösteriliyor. URL-encoded örnek istek ve "URL Response" örneği bu alanı içermiyor | Tutarsızlık | Alan zorunlu görünüyor ama dokümanın kendi örneği bu alan olmadan istek gönderiyor | Alan gerçekten opsiyonelse `[additionalneeds]` olarak işaretle. Değilse örneği düzelt | TC-37, TC-17 |
| S-06 | PartialUpdateBooking → examples (JSON, XML, URLencoded) | Üç örnekte de `curl -X PUT` | Hata | Bölüm PATCH işlemini anlatıyor ama örnekler PUT kullanıyor | Üç örnekte `curl -X PATCH` | TC-31 ile TC-50 (karşılaştırmalı) |
| S-07 | PartialUpdateBooking → header → Cookie / Authorization | "...to access the PUT endpoint..." | Hata (kopyala-yapıştır) | PATCH bölümünde "PUT endpoint" yazıyor | "...to access the PATCH endpoint..." | — |
| S-08 | GetBooking → parameter → id ile Update/PartialUpdate/DeleteBooking → id | GetBooking'de `{String}`, diğer üç bölümde `{Number}` | Tutarsızlık | Aynı kimlik için farklı tip yazılmış | Hepsinde `{Number}` | TC-13 |
| S-09 | GetBooking, CreateBooking, UpdateBooking, PartialUpdateBooking → header → Accept | "Can be application/json or application/xml" | Tutarsızlık | Aynı bölümlerde "URL Response" örnekleri var ve PUT/PATCH URLencoded örnekleri `Accept: application/x-www-form-urlencoded` gönderiyor | Accept açıklamasına `application/x-www-form-urlencoded` ekle ya da URL örneklerini kaldır | TC-41, TC-52, TC-53 |
| S-10 | CreateBooking, UpdateBooking, PartialUpdateBooking → header → Content-Type | "Can be application/json or text/xml" | Tutarsızlık | Aynı bölümlerde `Content-Type: application/x-www-form-urlencoded` ile örnek var | Content-Type açıklamasına URL-encoded'ı ekle | TC-17, TC-52, TC-53 |
| S-11 | UpdateBooking, PartialUpdateBooking, DeleteBooking → header → Authorization | Varsayılan değer `Basic`; açıklama "YWRtaW46cGFzc3dvcmQxMjM=] Basic authorization header..." ile başlıyor | Hata (bozuk görüntü) | Değer ikiye bölünmüş ve açıklamanın başına `]` karakteri karışmış. Kaynak kodda `[Authorization=Basic YWRtaW46...]` yazıyor; varsayılan değerdeki boşluk apiDoc'un bu satırı yanlış ayrıştırmasına yol açıyor (bkz. `KAYNAK.md`) | Varsayılanı tırnak içinde ver ya da açıklamaya "Örnek: `Basic YWRtaW46cGFzc3dvcmQxMjM=`" yaz | — |
| S-12 | CreateToken → description | "Creates a new auth token to use for access to the PUT and DELETE /booking" | Eksiklik / tutarsızlık | PATCH de aynı Cookie/Authorization başlıklarını istiyor ama açıklamada yok | "...access to the PUT, PATCH and DELETE /booking/:id" | TC-50 (PATCH + Cookie token) |
| S-13 | Bütün endpoint'ler | Hiçbir bölümde `error` (`@apiError`) tanımı yok | Eksiklik | Geçersiz giriş, yetkisiz erişim, bulunmayan kayıt ve geçersiz veri tipinde ne döneceği belgelenmemiş | Her endpoint için en azından 400/403/404 benzeri hata yanıtlarını, API'nin **gerçek** davranışına göre belgele | TC-03, 04, 09, 12, 13, 14, 18, 19, 26, 27, 28, 33, 35, 36, 38, 47 |
| S-14 | CreateBooking ve UpdateBooking → URLencoded örneği / "URL Response" | İstekte `bookingdates[checkout]=2018-01-02`, aynı bölümün URL Response örneğinde `checkout=2019-01-01` | Tutarsızlık | Örnek yanıt, örnek isteğin sonucu olamaz | Örnek yanıttaki tarihi 2018-01-02 yap | TC-17 |
| S-15 | PartialUpdateBooking → URLencoded örneği / JSON Response | İstek `firstname=Jim&lastname=Brown`, JSON Response örneği `firstname: James` | Tutarsızlık | Örnek yanıt, URLencoded örnek isteğiyle uyuşmuyor | Örnekleri aynı veriyle ver | TC-53 |
| S-16 | CreateBooking → success → booking | "Object that contains" | Eksiklik | Açıklama yarıda kalmış | "Object that contains the booking details" | — |
| S-17 | UpdateBooking → description | "Updates a current booking" | Eksiklik | Yetkilendirmenin zorunlu olduğu yazmıyor. DeleteBooking'de "Requires an authorization token..." var. Cookie ve Authorization ayrı ayrı `optional` gösterildiği için ikisinin de gerekmediği anlamı çıkabiliyor | "Requires an authorization token (Cookie) or a Basic auth header" cümlesini ekle | TC-26, TC-46 |
| S-18 | GetBooking → JSON/XML Response ile URL Response | JSON/XML örneklerinde Sally / 2013-02-23; URL Response örneğinde Jim / 2018-01-01 | Tutarsızlık (düşük) | Aynı isteğin örnek yanıtları farklı kayıt gösteriyor | Örnekleri aynı kayıtla ver | — |
| S-19 | GetBookingIds → parameter | checkin/checkout tipi `date` (küçük harf); diğer bölümlerde `Date`. Yanıt alanı `object[]` / `object.bookingid` | Biçimsel (düşük) | Tip yazımı tutarsız; alan adı genel | `{Date}`; alanı `bookingids[]` gibi anlamlı bir adla ver | — |

## Daha önce listelenen olası problemlerin durumu

| Olası problem | Sonuç |
|---|---|
| PartialUpdateBooking'deki PATCH/PUT çelişkisi | **Doğrulandı.** S-06 (JSON, XML ve URLencoded örneklerinin üçü de PUT kullanıyor) |
| Ping ve DELETE'teki Success 200 / HTTP 201 çelişkisi | **Doğrulandı.** S-01, S-02 |
| DELETE URL'sinin booking/1 olması | **Doğrulandı.** S-03 |
| DELETE parametre açıklamasındaki "update" | **Doğrulandı.** S-04 |
| PATCH başlık açıklamalarında "PUT endpoint" | **Doğrulandı.** S-07 |
| CreateToken açıklamasında PATCH olmaması | **Doğrulandı.** S-12 |
| Authorization açıklamasının bozuk görünmesi | **Doğrulandı.** S-11 (kök neden kaynak kodda doğrulandı) |
| Eksik veya tamamlanmamış alan açıklamaları | **Doğrulandı.** S-16, S-17 |
| ID veri tipi farklılıkları | **Doğrulandı.** S-08 |
| Content-Type / Accept tutarsızlıkları | **Doğrulandı.** S-09, S-10 |
| Hata yanıtlarının belgelenmemesi | **Doğrulandı.** S-13 |
| URL-encoded örneklerinde istek/yanıt tarih farkı | **Doğrulandı.** S-14 |
| additionalneeds zorunlu mu, opsiyonel mi | **Doğrulandı.** CreateBooking ve UpdateBooking'de `optional: false`, PartialUpdateBooking'de `optional: true`. Örneklerle tutarsızlığı S-05'te |

## Kapsam ve sınırlar

- İnceleme `api_data.json` üzerinden yapıldı. apiDoc HTML'inin görsel düzeni (yazı tipi, rozet görünümü vb.) ayrıca değerlendirilmedi.
- "Uyumsuzluk" (doküman ile API davranışının çelişmesi) türündeki bulgular burada **kesinleşmez**. Bunlar ancak dinamik testler yerel API'ye karşı çalıştırıldığında kesinleşir. Örnekler: checkin/checkout filtre semantiği (TC-07, TC-08, TC-56) ve PATCH örneğinin PUT ile çalışmaması (TC-31).
- Düzeltme önerileri, API'nin mevcut davranışına uygun **doküman düzeltmeleridir**. API'nin değiştirilmesini öneren maddeler (S-02'deki 200/204 gibi) ayrıca "API değişikliği önerisi" olarak işaretlenmiştir.
