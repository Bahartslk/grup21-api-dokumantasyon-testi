# Sonuç klasörleri

Bu klasörde yalnızca raporda kullanılan nihai çalıştırmalar bulunur. Hepsi 25.11.2026 tarihinde, Restful-Booker commit `619d031` üzerinden kurulan yerel API'ye (`http://localhost:3001`) karşı yapılmıştır.

| Klasör | İçerik | Sonuç |
|---|---|---|
| `calistirma_20261125-174349` | Nihai pytest çalıştırması 1 | 136 senaryo: 74 PASS / 59 FAIL / 0 ERROR / 3 SKIP |
| `calistirma_20261125-174442` | Nihai pytest çalıştırması 2 (tekrarlanabilirlik) | Aynı sonuç |
| `calistirma_20261125-175410` | **Son nihai pytest çalıştırması** (raporun Tablo 7 ve Tablo 8'i) | Aynı sonuç |
| `newman_calistirma_20261125-174359` | Önceki nihai Newman çalıştırması (maskeli, `--offline`) | – |
| `newman_calistirma_20261125-175412` | **Son nihai Newman çalıştırması** (raporun Tablo 9'u) | 38 istek, 60 assertion, 20 başarısız |
| `calistirma_20261210-124609` | **Ek testler** (`pytest -m ek`, raporda yok; bkz. `EK_TESTLER.md`). Windows 11, yeni başlatılmış yerel API | 49 senaryo: 37 PASS / 12 FAIL / 0 ERROR / 0 SKIP |
| `kapsama_1_rapor_136` | Kod kapsama raporu: rapordaki 136 senaryo (`beyaz_kutu/kapsama_olc.py`) | Dal kapsaması %85,1 |
| `kapsama_2_ek_testlerle_185` | Kod kapsama raporu: 136 + 49 ek senaryo | Dal kapsaması %92,4 |

Her pytest klasöründe `sonuclar.json` (maskeli HTTP kanıtları dahil), `sonuclar.csv`, `test_raporu.html`, terminal çıktısı ve ortam bilgisi bulunur. Newman çıktılarında token, parola, Cookie ve Authorization değerleri maskelenmiştir.

Geliştirme sırasında yapılan ara ve deneme çalıştırmaları teslim paketine eklenmemiştir.
