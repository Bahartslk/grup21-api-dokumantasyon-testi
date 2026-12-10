# Restful-Booker API Dokümantasyon Testi (Grup 21)

Pınar Karadoğan (230290009) · Bahar Toslak (230290065) · Cem Söylemezoğlu (230290053) · Saime Ayık (230290027)

> **YMÜ 415 Yazılım Geçerleme ve Sınama – Proje: API Dokümantasyon Testi**
>
> - 📄 Proje raporu: [`rapor/Grup21_API_Dokumantasyon_Testi_Rapor.pdf`](rapor/Grup21_API_Dokumantasyon_Testi_Rapor.pdf) (Word: [`.docx`](rapor/Grup21_API_Dokumantasyon_Testi_Rapor.docx))
> - 🎯 Sıradaki iş: **canlı sunum demosu.** Görev dağılımı bu deponun **Issues** sekmesinde.
> - 🎤 Sunumda kim hangi testleri canlı çalıştıracak: [`SUNUM_TEST_DAGILIMI.md`](SUNUM_TEST_DAGILIMI.md) (136 senaryonun tamamı, teknik bazında)
> - ➕ Sunum için eklenen **karar tablosu, durum geçiş ve beyaz kutu (kod kapsama)** testleri: [`EK_TESTLER.md`](EK_TESTLER.md) (raporun 136 senaryosuna dahil değil; `pytest -m ek` ile çalışır)

Bu projede Restful-Booker REST API'sinin **apiDoc dokümantasyonunda yazanları** API'nin **gerçek davranışıyla** karşılaştırıyoruz. İki yöntem kullanıyoruz:

- **Statik inceleme:** Doküman, API çalıştırılmadan okunur.
- **Dinamik testler:** pytest testleri ve Postman/Newman koleksiyonu yerel API'ye karşı çalıştırılır.

## Canlı sunum (kurulum tamamlandıktan sonra)

> 🪟 **Windows kullanıyorsanız** ve sunum günü tek sayfalık kontrol listesi için: [`demo/BASLAT.md`](demo/BASLAT.md). Aşağıdaki komutlar macOS içindir. Windows PowerShell'de `curl` yerine `curl.exe` yazılmalıdır.

İnternet bağlantısı gerekmez. Paket kurulumu yapılmaz. Üç terminal kullanılır.

**Terminal 1 – API'yi başlatın.** Durdurmak için Ctrl+C.

```bash
cd ~/restful-booker && npm start
```

**Terminal 2 – API'nin çalıştığını kontrol edin.** Beklenen yanıt `HTTP/1.1 201 Created`.

```bash
curl -i http://localhost:3001/ping
```

**Terminal 2 – Sanal ortamı etkinleştirin:**

```bash
cd ~/Desktop/api_test/Grup21_Proje_Kodlari && source .venv/bin/activate
```

**Terminal 2 – Testleri çalıştırın.** Önce sınır değer testi gösterilebilir, sonra bütün testler çalıştırılır:

```bash
pytest tests/test_02_get_booking.py -k "checkin or checkout"
```

```bash
pytest
```

**Terminal 3 – Demo panelini başlatın (isteğe bağlı).** Testleri tarayıcıdan tek tek ya da kişi bölümü olarak çalıştırır; sonucu ve HTTP kanıtını gösterir. Sanal ortam bu terminalde de etkin olmalı:

```bash
python demo/app.py
```

Ardından tarayıcıda http://localhost:5000 açılır. Ayrıntılar: [`demo/BASLAT.md`](demo/BASLAT.md) → "4. Demo panelini başlat". Panel çalışmazsa aynı testler Terminal 2'deki komutlarla çalıştırılır.

**Terminal 2 – Newman'ı çevrimdışı çalıştırın.** Npm önbelleği kullanılır:

```bash
python postman/newman_calistir.py --offline
```

**Gösterilecek dosyalar:**

| Ne | Nerede |
|---|---|
| Doküman | `dokumantasyon/API_DOKUMANTASYONU.md` ya da http://localhost:3001/apidoc/index.html |
| Statik bulgular | `dokumantasyon/STATIK_INCELEME.md` |
| Benzersiz bulgular ve test eşleşmesi | `dokumantasyon/BULGULAR.md` |
| Test kodu | `tests/conftest.py` (marker, beklenti kaynağı, hook) ve örnek olarak `tests/test_02_get_booking.py` → TC-07 |
| HTML rapor | `sonuclar/calistirma_<zaman>/test_raporu.html` (yol pytest çıktısının sonunda yazar) |

**Postman'de gösterilecek istekler:** TC-01, TC-02, TC-15, TC-07/esit, TC-08, TC-20/TC-44, TC-11/TC-40 (XML Content-Type), TC-37, TC-31 ↔ TC-50 karşılaştırması, TC-34 (silme ve silme sonrası GET).

## Sonuçlar nasıl yorumlanır

Raporlarda dört kavram birbirinden ayrı tutulur:

1. **Sonuç (`sonuc`):** pytest'in kendi sonucu, yani PASS, FAIL, SKIP ya da ERROR (hazırlık hatası).
2. **Hata kaynağı (`hata_kaynagi`):**
   - "Beklenti karşılanmadı (assertion)"
   - "Test kodu hatası": KeyError gibi beklenmeyen istisnalar. **Bulgu değildir.**
   - "Bağlantı/ortam hatası"
   - "Hazırlık hatası"
   - "Atlandı"
   - Teardown hatası ayrı bir alanda (`teardown_hatasi`) tutulur. pytest terminal özetiyle aynı sayım `meta.pytest_ozeti` alanındadır.
3. **Beklentinin kaynağı (`beklenti_kaynagi`):** Doküman, dokümandan çıkarım, HTTP standardı (zorunlu kural) ya da kalite beklentisi.
4. **Bulgu:** Bir FAIL yalnızca *olası* bir bulgudur (`olasi_bulgu_turu`). Kesin sınıflandırma ve aynı kök nedene bağlı senaryoların birleştirilmesi `dokumantasyon/BULGULAR.md` dosyasındadır.
   - **Senaryo sayısı bulgu sayısı değildir.**
   - **Kalite** testlerindeki FAIL'ler doküman hatası değildir.
   - `belgelenmemis_davranis` alanı bir gözlemdir; bunların ortak sonucu tek bir doküman eksikliğidir (B-D12).

**Başarısız testler beklenir.** Projenin amacı gerçek uyumsuzlukları göstermektir. Test beklentileri gözlenen davranışa göre değiştirilmez.

## Doğrulanmış ortam (25.11.2026)

| Bileşen | Sürüm | Konum |
|---|---|---|
| macOS / işlemci | 26.6.2 / Apple M2 (arm64) | — |
| Python | 3.15.2 | `/opt/homebrew/bin/python3` (Homebrew) |
| pytest / requests / pytest-html | 9.2.0 / 2.34.2 / 4.2.0 | `Grup21_Proje_Kodlari/.venv` |
| Node.js / npm | 24.18.0 / 11.16.0 | sistemde kurulu |
| Restful-Booker | commit `619d03162c050baae7d22fdcf983a22f9da6faed`, Express 5.3.0 | `~/restful-booker` |
| Newman | 6.2.3 | npm önbelleği (`npx`); sistem geneline kurulmadı |
| Postman masaüstü | 12.38.3 (arm64, resmî imzalı; ilk açılışta oturum ekranı gelir) | `/Applications/Postman.app` |

## İlk kez kurulum

Bu adımlar yalnızca bir kez yapılır ve internet bağlantısı gerektirir. Teslim paketinde `.venv` klasörü bulunmaz; sanal ortam aşağıdaki 1. adımla yeniden oluşturulur.

**1. Python sanal ortamı ve paketler** (`Grup21_Proje_Kodlari` klasöründe):

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate && python -m pip install -r requirements.txt
```

**2. Restful-Booker.** Yalnızca test edilen commit indirilir (yaklaşık 2,5 MB):

```bash
mkdir ~/restful-booker && cd ~/restful-booker && git init -q && git remote add origin https://github.com/mwinteringham/restful-booker.git && git fetch --depth 1 origin 619d03162c050baae7d22fdcf983a22f9da6faed && git checkout FETCH_HEAD
```

**3. API bağımlılıkları.** `package-lock.json` dosyasına göre tekrarlanabilir kurulum yapılır; test araçları kurulmaz (yaklaşık 28 MB):

```bash
cd ~/restful-booker && npm ci --omit=dev
```

**4. Newman'ı önbelleğe almak** (yaklaşık 62 MB). Bu komut bir kez internetle çalıştırılır; sonraki çalıştırmalar `--offline` ile yapılabilir:

```bash
npx --yes newman@6.2.3 --version
```

### Windows (PowerShell) karşılıkları

10.12.2026'da Windows 11, Python 3.14 ve Node 24 ile denendi. pytest ve Newman sonuçları raporla aynı çıktı.

| Adım | macOS | Windows (PowerShell) |
|---|---|---|
| Sanal ortam | `python3 -m venv .venv` | `py -m venv .venv` |
| Etkinleştirme | `source .venv/bin/activate` | `.\.venv\Scripts\Activate.ps1` |
| Paketler | `python -m pip install -r requirements.txt` | aynı |
| Restful-Booker klasörü | `mkdir ~/restful-booker && cd ~/restful-booker` | `mkdir $HOME
estful-booker; cd $HOME
estful-booker` |
| git ve npm komutları (2–4. adım) | `&&` ile zincir | aynı komutlar; `&&` yerine `;` ya da komutları tek tek çalıştırın |
| Ping kontrolü | `curl -i http://localhost:3001/ping` | `curl.exe -i http://localhost:3001/ping` |
| Ortam değişkeni | `RB_TEMIZLIK=0 pytest` | `$env:RB_TEMIZLIK="0"; pytest` |
| HTML raporu açma | `open "$(ls -td sonuclar/calistirma_* \| head -1)/test_raporu.html"` | `start (Get-ChildItem sonuclar\calistirma_* \| Sort-Object Name \| Select-Object -Last 1).FullName	est_raporu.html` |

`Activate.ps1` "running scripts is disabled" hatası verirse bir kez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` çalıştırın.

## Günlük çalıştırma

**API'yi başlatma ve durdurma:**
- `cd ~/restful-booker && npm start` komutu `package.json` dosyasındaki `cross-env SEED=true node ./bin/www` betiğini çalıştırır.
- API 3001 portunda açılır ve 10 rastgele örnek kayıt oluşturur.
- Durdurmak için aynı terminalde Ctrl+C kullanılır.
- Veriler yalnızca bellekte tutulur; API yeniden başlatılınca test verileri ve örnek kayıtlar yeniden oluşur.

**Sanal ortam:** Her yeni terminalde `source .venv/bin/activate` komutunu çalıştırın.

**Bütün testler:**

```bash
pytest
```

**Bir test dosyası:**

```bash
pytest tests/test_03_create_booking.py
```

**Bir test fonksiyonu (bütün parametreleri):**

```bash
pytest tests/test_02_get_booking.py::test_checkin_filtresi_sinir_degerleri
```

**Tek bir parametre:**

```bash
pytest "tests/test_02_get_booking.py::test_checkin_filtresi_sinir_degerleri[esit]"
```

**HTTP istek ve yanıt kanıtlarını terminalde görmek için:**

```bash
pytest -rA tests/test_01_ping_auth.py
```

**Hedef adres:** Varsayılan `http://localhost:3001`'dir. Değiştirmek için `RB_BASE_URL` ortam değişkeni kullanılır. Canlı paylaşımlı sunucu sunumda önerilmez.

**Test verisi:**
- Testler yalnızca kendi oluşturdukları kayıtları siler; seed kayıtlarına dokunmaz.
- Silinemeyen bir kayıt kalırsa terminalde "UYARI" yazar ve `meta.temizlik.silinemeyen` alanında listelenir.
- Kayıtları silmeden bırakmak için:

```bash
RB_TEMIZLIK=0 pytest
```

**Sonuç dosyaları:** Her pytest çalıştırması `sonuclar/calistirma_YYYYMMDD-HHMMSS/` klasörüne yazılır; eski sonuçların üzerine yazılmaz.

| Dosya | İçerik |
|---|---|
| `sonuclar.json` | Bütün alanlar, maskeli HTTP kanıtları, `meta` (sayımlar, ortam, temizlik) |
| `sonuclar.csv` | `;` ayraçlı özet tablo; Excel'de açılabilir |
| `test_raporu.html` | pytest-html raporu: "Test ID", "Beklenti kaynağı" ve "Hata kaynağı" sütunları ile her senaryonun "HTTP kanıtı" bölümü |

HTML raporunu açmak için:

```bash
open "$(ls -td sonuclar/calistirma_* | head -1)/test_raporu.html"
```

`-k` ile ya da tek dosya seçilerek yapılan çalıştırmalar kısmi sonuç üretir.

## Postman ve Newman

**Postman uygulaması** (`/Applications/Postman.app`, 12.38.3):
0. İlk açılışta bir oturum ekranı gelir. Hesapla giriş yapın, ya da "Continue without an account" seçeneğini deneyin. Hesapsız modda koleksiyon içe aktarma ve Collection Runner'ın kullanılabilir olduğu **doğrulanmadı**. Kullanılamıyorsa hesapla giriş gerekir.
1. **Import** → `postman/Restful-Booker_Dokumantasyon_Testi.postman_collection.json`.
2. Koleksiyonun **Variables** sekmesinde `baseUrl = http://localhost:3001` olduğunu kontrol edin.
3. Hiçbir **Environment** seçmeyin. Ortamda `bookingId` ya da `token` tanımlıysa istekler güvenlik nedeniyle gönderilmez.
4. Klasörler sırayla çalıştırılabilir; ayrıca tek tek istekler gösterilebilir.

**Koruma:**
- Her klasörün hazırlık isteği eski `bookingId` ve `silinmisId` değerlerini siler.
- Ön koşul değişkeni yoksa istek **hiç gönderilmez** (`pm.execution.skipRequest`). Postman konsolunda "HAZIRLIK EKSİK" uyarısı görünür.
- Bu sayede tek başına çalıştırılan bir PUT, PATCH ya da DELETE başka bir kaydı hedeflemez.
- Son istek, yalnızca koleksiyonun kendi oluşturduğu kayıtları siler ve sonucu doğrular.

**Newman:** `postman/newman_calistir.py` betiği Newman 6.2.3'ü `npx` ile çalıştırır. Ham JSON çıktısını geçici bir klasörde maskeler (token, parola, Cookie, Authorization ve Basic değerleri) ve `sonuclar/newman_calistirma_<zaman>/` klasörüne kaydeder. Ham dosya silinir.

Normal çalıştırma:

```bash
python postman/newman_calistir.py
```

İnternetsiz çalıştırma (yalnızca npm önbelleği):

```bash
python postman/newman_calistir.py --offline
```

**Sayım farkı:** Newman "assertion" sayar, pytest "senaryo" sayar. İki sayı doğrudan karşılaştırılmaz.

## Klasörler

| Klasör / dosya | İçerik |
|---|---|
| `tests/` | pytest + requests testleri (64 test fonksiyonu, parametrelerle 136 senaryo) |
| `postman/` | Postman koleksiyonu (30 istek: 26 test, 3 hazırlık, 1 temizlik) ve `newman_calistir.py` |
| `dokumantasyon/` | Doküman kopyası (`apidoc_ham/`, `API_DOKUMANTASYONU.md`), `KAYNAK.md`, `STATIK_INCELEME.md`, `IZLENEBILIRLIK.md`, `BULGULAR.md` |
| `demo/` | Demo test paneli (`app.py` Flask arka yüzü, `static/` arayüz), sunum günü kontrol listesi `BASLAT.md` ve test sorumluları `test_dagilimi.json` |
| `beyaz_kutu/` | Kod kapsama ölçümü: `kapsama_olc.py` (API'yi c8 ile başlatıp testleri çalıştırır) ve `kapsama_cikis.js` |
| `rapor/` | Teslim edilen proje raporu (PDF ve Word) |
| `sonuclar/` | Raporda kullanılan nihai çalıştırma sonuçları; açıklama için bkz. `sonuclar/SONUCLAR_HAKKINDA.md` |
