# Sonuç klasörleri

Bu klasörde yalnızca raporda kullanılan nihai çalıştırmalar bulunur. Hepsi 25.11.2026 tarihinde, Restful-Booker commit `619d031` üzerinden kurulan yerel API'ye (`http://localhost:3001`) karşı yapılmıştır.

| Klasör | İçerik | Sonuç |
|---|---|---|
| `calistirma_20261125-174349` | Nihai pytest çalıştırması 1 | 136 senaryo: 74 PASS / 59 FAIL / 0 ERROR / 3 SKIP |
| `calistirma_20261125-174442` | Nihai pytest çalıştırması 2 (tekrarlanabilirlik) | Aynı sonuç |
| `calistirma_20261125-175410` | **Son nihai pytest çalıştırması** (raporun Tablo 7 ve Tablo 8'i) | Aynı sonuç |
| `newman_calistirma_20261125-174359` | Önceki nihai Newman çalıştırması (maskeli, `--offline`) | – |
| `newman_calistirma_20261125-175412` | **Son nihai Newman çalıştırması** (raporun Tablo 9'u) | 38 istek, 60 assertion, 20 başarısız |

Her pytest klasöründe `sonuclar.json` (maskeli HTTP kanıtları dahil), `sonuclar.csv`, `test_raporu.html`, terminal çıktısı ve ortam bilgisi bulunur. Newman çıktılarında token, parola, Cookie ve Authorization değerleri maskelenmiştir.

Geliştirme sırasında yapılan ara ve deneme çalıştırmaları teslim paketine eklenmemiştir.
