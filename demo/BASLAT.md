# Sunum günü: başlatma kontrol listesi

Bu sayfa **kurulum yapılmış** bir bilgisayar içindir. Kurulum yapılmadıysa önce README → "İlk kez kurulum" bölümünü uygulayın (yaklaşık 10 dakika, internet gerekir).

Sunumda **internet gerekmez**. API, pytest ve Newman yalnızca bilgisayarın kendisinde çalışır. Bu, 10.12.2026'da Windows 11'de denendi: pytest ve Newman sonuçları raporla aynı çıktı.

> ⚠️ **Windows PowerShell'de `curl` yazmayın.** Orada `curl`, `Invoke-WebRequest` komutunun takma adıdır ve `-i` gibi seçenekleri anlamaz. Her zaman **`curl.exe`** yazın.

---

## 1. API'yi başlat (Terminal 1, açık kalacak)

| Windows (PowerShell) | macOS (Terminal) |
|---|---|
| `cd $HOME\restful-booker; npm start` | `cd ~/restful-booker && npm start` |

Durdurmak için aynı terminalde **Ctrl+C**.

> API verileri yalnızca bellekte tutar. API kapatılıp yeniden açılınca bütün kayıtlar silinir ve 10 yeni örnek kayıt oluşur. Bu normaldir, testler kendi kayıtlarını kendileri oluşturur.

## 2. API çalışıyor mu? (Terminal 2)

| Windows (PowerShell) | macOS (Terminal) |
|---|---|
| `curl.exe -i http://localhost:3001/ping` | `curl -i http://localhost:3001/ping` |

Beklenen ilk satır: **`HTTP/1.1 201 Created`**

Dokümanı tarayıcıda açın (sunumdaki "doküman ekranı" budur): http://localhost:3001/apidoc/index.html

## 3. Proje klasörüne geç ve sanal ortamı etkinleştir (Terminal 2)

| Windows (PowerShell) | macOS (Terminal) |
|---|---|
| `cd $HOME\grup21-api-dokumantasyon-testi` | `cd ~/grup21-api-dokumantasyon-testi` |
| `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |

Satırın başında `(.venv)` görünmeli. Windows'ta "running scripts is disabled" hatası alırsanız bir kez şunu çalıştırın:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Sonra `Activate.ps1` komutunu tekrar çalıştırın.

## 4. Demo panelini başlat (Terminal 3)

Üçüncü bir PowerShell penceresi açın; API ve test pencereleri açık kalsın. Sırayla:

```powershell
cd $HOME\grup21-api-dokumantasyon-testi
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
python demo/app.py
```

(macOS: `cd ~/grup21-api-dokumantasyon-testi`, `source .venv/bin/activate`, `python demo/app.py`)

`Demo paneli: http://localhost:5000` satırı görününce tarayıcıda **http://localhost:5000** adresini açın. Bu pencere sunum boyunca açık kalır.

- Kırmızı `WARNING: This is a development server...` satırı **hata değildir**; Flask bunu her zaman yazar. Panel yalnızca bu bilgisayarda çalışır.
- Sağ üstte **"API çalışıyor · localhost:3001"** yazmalı. Yazmıyorsa 1. penceredeki API kapanmıştır: `npm start` ile yeniden başlatın.
- Üstteki sekmelerden kendi adınızı seçin: yalnızca sizin testleriniz listelenir. Bir teste tıklayıp **Çalıştır** deyin; sonuç ve HTTP kanıtı sağda görünür.
- **"Bölümü sırayla çalıştır"** bütün bölümü tek tuşla çalıştırır (Bahar'ın 47 senaryosu yaklaşık 50 saniye sürer).
- Panel aynı anda tek test çalıştırır; bir test sürerken başka bir test başlatılırsa "başka bir test çalışıyor" uyarısı çıkar, bitmesini bekleyin.
- Flask kurulu değilse (`ModuleNotFoundError: No module named 'flask'`): `pip install -r requirements.txt`

## 5. Postman'i aç

Postman → **Import** → `postman/Restful-Booker_Dokumantasyon_Testi.postman_collection.json`. Koleksiyonun `baseUrl` değişkeni `http://localhost:3001` olmalı.

---

## Panel çalışmazsa: testleri komut satırından çalıştırın

Terminal 2'de (sanal ortam etkinken):

| Ne | Komut |
|---|---|
| Bir test (bütün parametreleri) | `pytest -k test_checkin_filtresi_sinir_degerleri` |
| Tek bir senaryo | `pytest "tests/test_02_get_booking.py::test_checkin_filtresi_sinir_degerleri[esit]"` |
| HTTP istek ve yanıtını görerek | `pytest -rA -k test_ping` |
| Bütün rapor testleri | `pytest` → **136 senaryo: 74 PASS / 59 FAIL / 3 SKIP** |
| Ek testler (karar tablosu, durum geçiş, beyaz kutu) | `pytest -m ek` → **49 senaryo: 37 PASS / 12 FAIL** |
| Postman koleksiyonu (Newman) | `python postman/newman_calistir.py --offline` → **38 istek, 60 kontrol, 20 başarısız** |

Her kişinin hangi testleri çalıştıracağı: `SUNUM_TEST_DAGILIMI.md`.

## Kapsama raporu (Bahar, kapanış)

Hazır raporları tarayıcıda açın:

| Windows (PowerShell) | macOS (Terminal) |
|---|---|
| `start sonuclar\kapsama_1_rapor_136\index.html` | `open sonuclar/kapsama_1_rapor_136/index.html` |
| `start sonuclar\kapsama_2_ek_testlerle_185\index.html` | `open sonuclar/kapsama_2_ek_testlerle_185/index.html` |

Canlı ölçüm için önce Terminal 1'deki API'yi **Ctrl+C** ile kapatın (betik API'yi kendisi başlatır), sonra `python beyaz_kutu/kapsama_olc.py` çalıştırın.

## Sık karşılaşılan sorunlar

| Belirti | Çözüm |
|---|---|
| `API'ye ulaşılamıyor ... Testler çalıştırılmadı` | Terminal 1'de API açık mı? 2. adımı tekrarlayın |
| `EADDRINUSE: address already in use :::3001` | API zaten açık (başka bir pencerede). Onu kullanın ya da o pencerede Ctrl+C |
| `pytest` bulunamadı | Sanal ortam etkin değil: 3. adım |
| Newman: `ENOTCACHED` | Newman önbellekte yok. İnternet varken bir kez `npx --yes newman@6.2.3 --version` çalıştırın |
| Sonuçlar raporla farklı | API'yi yeniden başlatın (Ctrl+C, `npm start`) ve testi tekrar çalıştırın. Restful-Booker commit'i `619d031` olmalı: `cd ~/restful-booker` sonra `git log --oneline -1` |
