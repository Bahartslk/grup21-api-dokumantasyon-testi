# Test edilen dokümantasyonun kaynağı ve sürümü

## 1. Dokümantasyon (test referansı / oracle)

| Bilgi | Değer | Doğrulama |
|---|---|---|
| Kaynak adres | https://restful-booker.herokuapp.com/apidoc/index.html | — |
| Ham veri | https://restful-booker.herokuapp.com/apidoc/api_data.json ve `api_project.json` | İndirildi |
| Erişim tarihi | 25.11.2026 | İndirme anı |
| Dokümanın üretim zamanı | `2025-06-11T20:24:26.733Z` (`api_project.json` → `generator.time`) | Dosyada yazıyor |
| Üreten araç | apiDoc 0.25.0 | Dosyada yazıyor |
| Doküman proje sürümü | `1.0.0` (bütün endpoint'lerde `version: 1.0.0`) | Dosyada yazıyor |
| SHA-256 `api_data.json` | `1ae02a5ffa12b66b3b3d85fc4564da40566821f5118e8f8b9411dbfd1628b13b` | `shasum -a 256` |
| SHA-256 `api_project.json` | `e061624f6f1a820638494605a6c3c06d62a75eda96e848bcd837beefd0f27ff0` | `shasum -a 256` |

Dosyalar:

- `apidoc_ham/api_data.json`: Dokümanın tamamı. Bütün endpoint'ler, alanlar, `optional` bilgisi ve örnekler bu dosyada. Dosyada değişiklik yapılmadı.
- `apidoc_ham/api_project.json`: Proje ve üretim bilgisi. Dosyada değişiklik yapılmadı.
- `API_DOKUMANTASYONU.md`: `api_data.json` dosyasından alan alan üretilmiş okunabilir kopya. Sunum sırasında internet bağlantısı olmadan açılabilir.

**Kapsam notu:** apiDoc HTML sayfası (`index.html`) yalnızca bir görüntüleyicidir. İçeriğin tamamı `api_data.json` dosyasındadır. JSON, XML ve URL-encoded örneklerinin tamamı bu dosyada **bulunuyor** ve `API_DOKUMANTASYONU.md` dosyasına da aktarıldı. Bu yüzden önceki "Markdown kopyasında XML/URL-encoded örnekleri eksik olabilir" çekincesi bu kopya için geçerli değildir.

**Yerel kopya:** Yerel kurulumda aynı doküman `http://localhost:3001/apidoc/index.html` adresinden de açılır, çünkü repodaki `public/` klasöründen sunulur. 25.11.2026'da yerel kurulum yapıldıktan sonra yerel `public/apidoc/api_data.json` ve `api_project.json` dosyalarının bu klasördeki kopyalarla **SHA-256 düzeyinde aynı** olduğu doğrulandı (bkz. 2. bölüm, "Yerel test ortamı" satırı).

## 2. Test edilen API'nin sürümü (kaynak kod)

Bu bölümdeki bilgiler GitHub API'si ve `raw.githubusercontent.com` üzerinden **salt okunur** olarak kontrol edildi. Depo klonlanmadı.

| Rapordaki iddia | Durum | Kanıt |
|---|---|---|
| Commit `619d031` | **Doğrulandı.** Tam SHA `619d03162c050baae7d22fdcf983a22f9da6faed`, tarih 23.10.2026, mesaj "Updated dockerfile node version" | GitHub API `repos/mwinteringham/restful-booker/commits/619d031` |
| Express 5 | **Doğrulandı.** `package.json` içinde `"express": "5.3.0"` | `package.json` (commit 619d031) |
| Node.js 22 | **Doğrulanamadı.** Depodaki `Dockerfile` `FROM node:24` kullanıyor. Önceki sonuçların üretildiği makinedeki Node sürümüne ait bir kayıt yok. | `Dockerfile` (commit 619d031) |
| Yerel test ortamı (25.11.2026) | **Doğrulandı.** `~/restful-booker` klasörüne commit 619d031 sığ olarak indirildi, `npm ci --omit=dev` ile kuruldu (Express 5.3.0, lokijs 1.5.12) ve Node 24.18.0 ile `npm start` çalıştırıldı. Yerel `public/apidoc/api_data.json` ve `api_project.json` bu klasördeki kopyalarla **SHA-256 düzeyinde aynı** | `sonuclar/calistirma_20261125-174349/calistirma_bilgisi.txt` |
| Sonuçların bu commit ile üretildiği | **Doğrulanamadı.** `sonuclar/` dosyalarında commit bilgisi yok, yalnızca `hedef_api: http://localhost:3001` var. | `sonuclar/sonuclar.json` → `meta` |
| checkin filtresi `$gt`, checkout filtresi `$lt` kullanıyor | **Doğrulandı (kaynak kodda).** `routes/index.js` içinde `query["bookingdates.checkin"] = {$gt: new Date(req.query.checkin).toISOString()}` ve `query["bookingdates.checkout"] = {$lt: ...}` satırları var. | `routes/index.js` (commit 619d031) |

**Not:** Kaynak kod yalnızca rapordaki iddiaları doğrulamak ve kök neden açıklamak için okundu. Testlerin beklenen sonuçları kaynak koddan **türetilmedi**. Testler kara kutu olarak yazıldı ve beklentiler dokümandan, HTTP standardından ya da açıkça belirtilen kalite beklentilerinden geliyor (bkz. `IZLENEBILIRLIK.md`).

**Kaynak koddan doğrulanan diğer gözlemler** (yalnızca açıklama amaçlı, test oracle'ı değildir):

- Doküman ile kaynak kodun apiDoc yorumları nokta kontrolünde uyumlu çıktı:
  - DELETE `@api {delete} booking/1`
  - `[Authorization=Basic YWRtaW46cGFzc3dvcmQxMjM=]`: Varsayılan değerdeki boşluk apiDoc'un bu satırı bozuk göstermesine yol açıyor.
  - CreateBooking'deki `additionalneeds` köşeli parantezsiz, yani zorunlu olarak yazılmış.
- Doğrulama kuralları (`helpers/validationrules.js`) `additionalneeds` dışındaki 6 alanda `presence: true` istiyor.
