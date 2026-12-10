# Ek Testler: Karar Tablosu, Durum Geçiş ve Beyaz Kutu

> Bu testler **sunum için** eklendi ve teslim edilen rapordaki 136 senaryoya **dahil değildir**. Rapordaki sayılar değişmez.
> Sunumda şöyle söylenir: *"Raporda 136 senaryo var. Sunum için derste işlenen üç tekniği daha uyguladık."*

| | Rapor (teslim edildi) | Ek testler | Toplam |
|---|---|---|---|
| Test fonksiyonu | 64 | 12 (TC-65…TC-76) | 76 |
| Senaryo | 136 | 49 | 185 |
| PASS / FAIL / SKIP | 74 / 59 / 3 | 37 / 12 / 0 | 111 / 71 / 3 |
| Dal kapsaması (API kodu) | %85,1 | | **%92,4** |

Kod: [`tests/test_05_ek_teknikler.py`](tests/test_05_ek_teknikler.py). Çalıştırma kanıtı (JSON, CSV, HTML rapor; her senaryonun istek ve yanıtı): [`sonuclar/calistirma_20261210-124609/`](sonuclar/calistirma_20261210-124609/). Varsayılan `pytest` komutu ek testleri atlar (`pytest.ini` içindeki `-m "not ek"` ayarı).

```bash
pytest -m ek                 # yalnızca ek testler (49 senaryo)
pytest -m "ek or not ek"     # hepsi (185 senaryo)
```

---

## 1. Karar tablosu

Birden fazla koşul bir sonucu birlikte belirliyorsa, koşulların **her kombinasyonu** ayrı bir kural olarak denenir. Eşdeğerlik bölümleme koşulları tek tek ele alır; karar tablosu ise birlikte ele alır.

### TC-65: POST /auth (3 × 3 = 9 kural)
| | şifre doğru | şifre yanlış | şifre yok |
|---|---|---|---|
| **kullanıcı doğru** | ✅ token | ❌ token yok | ❌ token yok |
| **kullanıcı yanlış** | ❌ | ❌ | ❌ |
| **kullanıcı yok** | ❌ | ❌ | ❌ |

Sonuç: 9/9 PASS. Başarısız girişte durum kodunun 200 olması zaten B-K01 bulgusu, burada yeniden sayılmadı.

### TC-66: POST /booking, istek formatı × yanıt formatı (3 × 2 = 6 kural)
İstek formatı JSON, XML veya URL-encoded; yanıt formatı JSON veya XML. Her kuralda 200, yeni `bookingid` ve bağımsız GET'te aynı kayıt beklenir. Sonuç: 6/6 PASS.

### TC-67: PUT /booking/:id yetkilendirme (3 × 3 = 9 kural)
| | Basic doğru | Basic yanlış | Basic yok |
|---|---|---|---|
| **token geçerli** | ✅ 200 | ✅ 200 | ✅ 200 |
| **token geçersiz** | ✅ 200 | ❌ red | ❌ red |
| **token yok** | ✅ 200 | ❌ red | ❌ red |

Doküman token ile Basic'i birbirinin **alternatifi** olarak tanımlıyor; yani biri geçerliyse yeterli. Reddedilen kurallarda kaydın değişmediği GET ile ayrıca kontrol edilir. Sonuç: 9/9 PASS.

---

## 2. Durum geçiş

Bir rezervasyonun yaşam döngüsü: **Yok → Var → Silinmiş.** Her durumda hangi işlemin ne döndürmesi gerektiği ve işlemden sonra kaydın hangi duruma geçtiği test edilir.

```
        POST            PUT / PATCH / GET (Var kalır)
  Yok ────────► Var ◄──────┐
                 │ └───────┘
                 │ DELETE
                 ▼
             Silinmiş ── her işlem 404 (Silinmiş kalır, geri dönüş yok)
```

| Test | Ne yapar | Sonuç |
|---|---|---|
| **TC-68** Yaşam döngüsü | POST → PUT → PATCH → DELETE; her geçişten sonra GET ile yeni durum kontrolü | PASS |
| **TC-69** Durum geçiş tablosu | 2 durum × 4 olay = 8 kural | 5 PASS, 3 FAIL |
| **TC-70** Silinmiş durum kalıcı | Silinen ID yeni kayda verilmiyor | PASS |

TC-69'daki 3 FAIL: Silinmiş durumda PUT, PATCH ve DELETE 404 yerine **405** dönüyor (GET 404 dönüyor). Bu, rapordaki **B-K02** bulgusunun durum geçiş tekniğiyle yeniden görülmesidir; yeni bulgu sayılmaz.

---

## 3. Beyaz kutu (kod kapsama)

Rapordaki testler **kara kutu** yaklaşımıyla, yalnızca dokümana bakılarak tasarlandı. Beyaz kutu testinde ise API'nin **kaynak koduna** bakılır:
1. Mevcut testler kodun hangi satırlarını ve dallarını çalıştırıyor? (**kod kapsama ölçümü**)
2. Hiç çalışmayan dallar için yeni testler yazılır.
3. Kod okunurken fark edilen hatalı mantık test edilir (**kod incelemesi**).

### Ölçüm nasıl yapılır
API, kod kapsama aracı **c8** ile başlatılır (API'nin koduna dokunulmaz). Testler çalışır, API kapanınca araç bir HTML rapor üretir.

```bash
# Önce: normal çalışan API'yi kapatın (Ctrl+C). Restful-Booker ~/restful-booker klasöründe olmalı.
python beyaz_kutu/kapsama_olc.py                    # rapordaki 136 senaryo
python beyaz_kutu/kapsama_olc.py -m "ek or not ek"  # 185 senaryo
```
Restful-Booker başka bir klasördeyse: `RB_KLASOR=/yol/restful-booker python beyaz_kutu/kapsama_olc.py`. Rapor `sonuclar/kapsama_<tarih>/index.html` dosyasına yazılır. Bu dosya tarayıcıda açılır: **yeşil** satır çalışmış, **kırmızı** satır hiç çalışmamış, **sarı** satırda bir dal hiç denenmemiş demektir.

### Sonuç: önce ve sonra
Hazır raporlar depoda: [`sonuclar/kapsama_1_rapor_136/index.html`](sonuclar/kapsama_1_rapor_136/index.html) (önce) ve [`sonuclar/kapsama_2_ek_testlerle_185/index.html`](sonuclar/kapsama_2_ek_testlerle_185/index.html) (sonra).

| Dosya | Dal kapsaması: 136 senaryo | 185 senaryo | Ne değişti |
|---|---|---|---|
| `helpers/parser.js` (yanıt formatı) | %73,7 | **%100** | `*/*`, URL-encoded POST yanıtı ve hata (`catch`) dalları |
| `routes/index.js` (endpoint'ler) | %90,6 | **%95,5** | Desteklenmeyen Accept dalları (PUT, PATCH, POST) |
| `app.js` (404 ve hata yakalama) | satır %91,1 | satır %97,8 | Bilinmeyen yol (404) dalı |
| `models/booking.js` (veritabanı) | %57,1 | %57,1 | Değişmedi (aşağıda açıklandı) |
| **Toplam** | **%85,1** | **%92,4** | |

### Neden %100 değil? (Hoca sorabilir)
Kırmızı kalan satırlar **HTTP isteğiyle ulaşılamayan** kodlardır:
- `models/booking.js` içindeki `catch` blokları: Bellek içi veritabanı (LokiJS) hata fırlatmadığı için hiç çalışmaz.
- `deleteAll` fonksiyonu: Hiçbir endpoint bu fonksiyonu çağırmıyor (**ölü kod**).
- `delete` fonksiyonundaki "kayıt yok" dalı: Endpoint kaydın varlığını önceden kontrol ettiği için bu dala hiç girilmez.
- `routes/index.js` satır 113 (`GET /booking` → 418): `parser.bookingids` her zaman bir dizi döndürür, boş olsa bile. Bu yüzden `if(!booking)` koşulu hiçbir zaman doğru olmaz (**ölü kod**).
- `app.js` satır 41 (production hata yakalayıcısı): Uygulama varsayılan olarak "development" modunda çalıştığı için hatayı önce development yakalayıcısı alır.

Kara kutu testi bunları bulamaz. Ulaşılamayan kodu göstermek beyaz kutu testinin kendi çıktısıdır.

### Beyaz kutu testleri
| Test | Yöntem | Ne bulundu | Sonuç |
|---|---|---|---|
| **TC-71** Bilinmeyen yol | Dal kapsama (`app.js` 22-24 hiç çalışmamıştı) | 404 dönüyor | 2/2 PASS |
| **TC-72** Basic şema adının büyük/küçük harfi | Kod incelemesi: `authorization == 'Basic ...'` tam metin karşılaştırması | `basic` ve `BASIC` ile 403. RFC 9110 §11.1'e göre şema adı büyük/küçük harfe duyarsızdır | 2/2 FAIL → **B-E01** |
| **TC-73** POST yanıt formatı dalları | Dal kapsama (`bookingWithId` switch) | `*/*` çalışıyor. URL-encoded'da 200 ile `formurlencoded is not a function` dönüyor | 1 PASS, 1 FAIL → B-D07'nin POST'ta da olduğu görüldü |
| **TC-74** `Accept: */*` | Dal kapsama (`parser.js` 44) | GET, PUT ve PATCH'te JSON dönüyor | 3/3 PASS |
| **TC-75** Desteklenmeyen Accept (yazma işlemleri) | Dal kapsama (`index.js` 312, 446, 571) | POST ve PUT 418, **PATCH 500** dönüyor; aynı durumda tutarsız kodlar | 3/3 FAIL → B-K05'in yazma işlemlerinde de olduğu görüldü |
| **TC-76** Hata dönen istekte yan etki | Kod incelemesi: kayıt önce yazılıyor, yanıt formatı sonra kontrol ediliyor | 418/500 dönmesine rağmen POST kayıt **oluşturuyor**, PUT/PATCH kaydı **güncelliyor** | 3/3 FAIL → **B-E02** |

---

## 4. Ek testlerin bulduğu yeni bulgular

| Kod | Kaynak | Bulgu | Test | Öneri |
|---|---|---|---|---|
| **B-E01** | KALITE (RFC 9110 §11.1) | `Authorization: basic …` (küçük harf) reddediliyor. Kod başlığı tam metin olarak karşılaştırıyor ve kimlik bilgisini çözümlemiyor | TC-72 | Şema adını büyük/küçük harfe duyarsız karşılaştırmak ve Base64 bilgisini çözerek doğrulamak |
| **B-E02** | KALITE | İstek hata koduyla (418/500) reddedildiği halde veri değişiyor. İstemci "başarısız oldu" sanıp isteği tekrarlarsa çift kayıt oluşur | TC-76 | Yanıt formatını kayıttan **önce** kontrol etmek; desteklenmeyen Accept'te 406 dönmek |

Diğer FAIL'ler yeni bulgu değildir; rapordaki bulguların başka endpoint'lerde de görüldüğünü gösterir (TC-69 → B-K02, TC-73 → B-D07, TC-75 → B-K05).

---

## 5. Sunumda kim neyi gösterecek

Her kişi 3 test gösteriyor. Zorluk dengelendi: Pınar'ın demo paneli işi ağır olduğu için onun testleri kısa tutuldu, kapsama ölçümünün canlı gösterimi Bahar'da.

| Kişi | Testler | Teknikler | Zorluk |
|---|---|---|---|
| **Bahar** | TC-65, TC-71, TC-72 + **kapsama raporunu canlı gösterme** (önce/sonra) | Karar tablosu, beyaz kutu | Orta-zor (kapsama raporunu anlatmak) |
| **Pınar** | TC-66, TC-70, TC-73 | Karar tablosu, durum geçiş, beyaz kutu | Orta |
| **Cem** | TC-67, TC-69, TC-74 | Karar tablosu, durum geçiş, beyaz kutu | Orta |
| **Saime** | TC-68, TC-75, TC-76 | Durum geçiş, beyaz kutu | Orta-zor (TC-76 yan etki bulgusunu anlatmak) |

Kişi başı ek süre yaklaşık 2–3 dakika. Önerilen sıra: kendi rapor testleri → kendi ek testleri. Bahar en sonda kapsama raporunu açar ve "136 senaryo kodun %85'ini, 185 senaryo %92'sini çalıştırıyor" diyerek kapanışı yapar.
