"""PUT (UpdateBooking), PATCH (PartialUpdateBooking) ve DELETE (DeleteBooking).

Doküman: dokumantasyon/API_DOKUMANTASYONU.md -> UpdateBooking, PartialUpdateBooking, DeleteBooking

- Testler yalnızca kendi oluşturdukları kayıtları günceller veya siler (yeni_rezervasyon fixture'ı).
- "Bulunmayan ID" sabit bir sayı değildir. Test kendi kaydını oluşturup siler (olmayan_id fixture'ı).
- Her güncelleme ve silme işleminden sonra sonuç GET ile ayrıca doğrulanır. Yalnızca yanıta güvenilmez.
"""
import pytest
import requests

from conftest import (BASE_URL, BASIC_AUTH, GECERSIZ_BASIC_AUTH, JSON_BASLIK, ZAMAN_ASIMI, alan_cikar, basarili_mi,
                      duzlestir, farklar, json_govde, json_veya_none, metin_rezervasyon_hatalari,
                      ornek_rezervasyon, rezervasyon_semasi_hatalari, rezervasyonu_dogrula,
                      urlencoded_alanlari, urlencoded_olustur, xml_alanlari, xml_olustur)

YETKISIZ_BASLIKLAR = {
    "yetki_yok": {},
    "gecersiz_token": {"Cookie": "token=gecersiz123"},
    "gecersiz_basic": {"Authorization": GECERSIZ_BASIC_AUTH},
}
# Dokümandaki PartialUpdateBooking JSON örneğinin gövdesi
DOKUMAN_KISMI_GOVDE = {"firstname": "James", "lastname": "Brown"}


def _istek(kayit, yontem, bid, ozet="", **kw):
    return kayit.yanit(requests.request(yontem, f"{BASE_URL}/booking/{bid}", timeout=ZAMAN_ASIMI, **kw), ozet)


def _guncel_kayit(kayit, bid):
    """İşlemden sonra kaydın gerçekte ne durumda olduğunu GET ile okur."""
    g = _istek(kayit, "GET", bid, "işlem sonrası durum (GET)", headers={"Accept": "application/json"})
    assert g.status_code == 200, f"Kayıt GET ile okunamadı (HTTP {g.status_code})"
    return json_govde(g)


def _yeni_degerler():
    """Tam güncelleme için bütün alanları ilk kayıttan farklı değerler."""
    return ornek_rezervasyon(firstname="James", totalprice=222, depositpaid=False,
                             bookingdates={"checkin": "2020-02-02", "checkout": "2020-02-05"},
                             additionalneeds="Lunch")


def _birlestir(govde, kismi):
    """Kısmi güncellemeden sonra beklenen kayıt: gönderilen alanlar değişir, diğerleri korunur."""
    sonuc = {**govde, **{k: v for k, v in kismi.items() if k != "bookingdates"}}
    if "bookingdates" in kismi:
        sonuc["bookingdates"] = {**govde["bookingdates"], **kismi["bookingdates"]}
    return sonuc


def _bicimli_guncelleme_hatalari(kayit, bid, r, format_, beklenen):
    """XML / URL-encoded güncellemede iki konu AYRI kontrol edilir; biri başarısız olsa da diğeri çalışır:
    1) Yanıt: API istenen formatta, doğru değerlerle yanıt üretebiliyor mu?
    2) Etki: API istek gövdesini işleyip kaydı gerçekten güncelledi mi? (bağımsız JSON GET ile)"""
    yanit = []
    if r.status_code != 200:
        yanit.append(f"HTTP {r.status_code}")
    else:
        try:
            alanlar = xml_alanlari(r.text, "booking") if format_ == "xml" else urlencoded_alanlari(r.text)
            if not set(duzlestir(beklenen)) & set(alanlar):
                yanit = [f"yanıt beklenen formatta bir rezervasyon değil: {r.text[:80]!r}"]
            else:
                yanit = metin_rezervasyon_hatalari(alanlar) + farklar(alanlar, duzlestir(beklenen, metne=True))
        except (AssertionError, pytest.fail.Exception) as hata:
            yanit = [str(hata)]
    g = _istek(kayit, "GET", bid, "etki kontrolü (bağımsız JSON GET)", headers={"Accept": "application/json"})
    veri = json_veya_none(g)
    if g.status_code != 200 or not isinstance(veri, dict):
        etki = [f"GET HTTP {g.status_code}"]
    else:
        etki = rezervasyon_semasi_hatalari(veri) + farklar(duzlestir(veri), duzlestir(beklenen))
    kayit.not_ekle(f"Yanıt kontrolü: {'uygun' if not yanit else 'HATALI'}; "
                   f"etki kontrolü (GET): {'uygun' if not etki else 'HATALI'}")
    return [f"[yanıt] {h}" for h in yanit] + [f"[etki/GET] {h}" for h in etki]


# ================================================================== PUT
def _tam_guncelleme(kayit, bid, yetki_basligi):
    yeni = _yeni_degerler()
    r = _istek(kayit, "PUT", bid, json=yeni, headers={**JSON_BASLIK, **yetki_basligi})
    assert r.status_code == 200
    rezervasyonu_dogrula(json_govde(r), beklenen=yeni)
    rezervasyonu_dogrula(_guncel_kayit(kayit, bid), beklenen=yeni)


@pytest.mark.tc(id="TC-24", endpoint="PUT /booking/:id", ozellik="Cookie token ile tam güncelleme",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, yanıt şeması doğrulama",
                beklenen="HTTP 200; yanıt Success 200 şemasına uygun ve bütün alanlar yeni değerlerde; GET aynı değerleri döndürür")
def test_put_cookie_token(kayit, token, yeni_rezervasyon):
    _tam_guncelleme(kayit, yeni_rezervasyon[0], {"Cookie": f"token={token}"})


@pytest.mark.tc(id="TC-25", endpoint="PUT /booking/:id", ozellik="Basic Auth ile tam güncelleme",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, yanıt şeması doğrulama",
                beklenen="HTTP 200; yanıt Success 200 şemasına uygun ve bütün alanlar yeni değerlerde; GET aynı değerleri döndürür")
def test_put_basic_auth(kayit, yeni_rezervasyon):
    _tam_guncelleme(kayit, yeni_rezervasyon[0], {"Authorization": BASIC_AUTH})


@pytest.mark.tc(id="TC-52", endpoint="PUT /booking/:id", ozellik="XML ve URL-encoded ile tam güncelleme (doküman örnekleri)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, doküman örneği doğrulama",
                beklenen="Dokümandaki XML/URLencoded örnek başlıklarıyla iki ayrı kontrol: [yanıt] HTTP 200 ve istenen "
                         "formatta bütün alanlar gönderilen değerlerde (depositpaid=false dahil); [etki] bağımsız JSON GET "
                         "ile kayıt gerçekten güncellenmiş. Biri başarısız olsa da diğeri çalışır ve ayrı raporlanır")
@pytest.mark.parametrize("format_", ["xml", "urlencoded"])
def test_put_xml_ve_urlencoded(kayit, yeni_rezervasyon, format_):
    bid, _ = yeni_rezervasyon
    yeni = _yeni_degerler()
    if format_ == "xml":
        veri, tur = xml_olustur(yeni), "text/xml"
        basliklar = {"Content-Type": tur, "Accept": "application/xml", "Authorization": BASIC_AUTH}
    else:
        veri, tur = urlencoded_olustur(yeni), "application/x-www-form-urlencoded"
        basliklar = {"Content-Type": tur, "Accept": tur, "Authorization": BASIC_AUTH}
    r = _istek(kayit, "PUT", bid, data=veri, headers=basliklar)
    hatalar = _bicimli_guncelleme_hatalari(kayit, bid, r, format_, yeni)
    assert not hatalar, "; ".join(hatalar)


@pytest.mark.tc(id="TC-26", endpoint="PUT /booking/:id", ozellik="Yetkisiz güncelleme (yetki başlığı yok): durum kodu",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="401 veya 403 (RFC 9110'da bu durum için uygun kodlar; doküman hata yanıtı tanımlamıyor)")
def test_put_yetkisiz(kayit, yeni_rezervasyon):
    r = _istek(kayit, "PUT", yeni_rezervasyon[0], json=_yeni_degerler(), headers=JSON_BASLIK)
    assert r.status_code in (401, 403), f"HTTP {r.status_code}"


@pytest.mark.tc(id="TC-27", endpoint="PUT /booking/:id", ozellik="Geçersiz token ile güncelleme: durum kodu",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="401 veya 403 (doküman hata yanıtı tanımlamıyor)")
def test_put_gecersiz_token(kayit, yeni_rezervasyon):
    r = _istek(kayit, "PUT", yeni_rezervasyon[0], json=_yeni_degerler(),
               headers={**JSON_BASLIK, **YETKISIZ_BASLIKLAR["gecersiz_token"]})
    assert r.status_code in (401, 403), f"HTTP {r.status_code}"


@pytest.mark.tc(id="TC-46", endpoint="PUT|PATCH /booking/:id", ozellik="Yetkisiz güncelleme kaydı değiştirmemeli",
                kaynak="CIKARIM", belgeli=True, teknik="Negatif, eşdeğerlik bölümleme (yetkisiz istek sınıfları)",
                beklenen="Doküman güncellemeyi token (Cookie) veya Basic Auth'a bağlıyor (CreateToken, UpdateBooking "
                         "başlıkları). Yetkisiz istekten sonra GET ile okunan kayıt ilk haliyle aynı olmalı")
@pytest.mark.parametrize("yontem, yetki", [
    pytest.param("PUT", "yetki_yok", id="put_yetki_yok"),
    pytest.param("PUT", "gecersiz_token", id="put_gecersiz_token"),
    pytest.param("PUT", "gecersiz_basic", id="put_gecersiz_basic"),
    pytest.param("PATCH", "yetki_yok", id="patch_yetki_yok"),
])
def test_yetkisiz_guncelleme_kaydi_degistirmez(kayit, yeni_rezervasyon, yontem, yetki):
    bid, govde = yeni_rezervasyon
    gonderilen = _yeni_degerler() if yontem == "PUT" else {"firstname": "Yetkisiz"}
    _istek(kayit, yontem, bid, "yetkisiz güncelleme denemesi", json=gonderilen,
           headers={**JSON_BASLIK, **YETKISIZ_BASLIKLAR[yetki]})
    rezervasyonu_dogrula(_guncel_kayit(kayit, bid), beklenen=govde)


@pytest.mark.tc(id="TC-28", endpoint="PUT /booking/:id", ozellik="Bulunmayan ID'yi güncelleme",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="HTTP 404 (RFC 9110'da uygun kod; zorunlu değil, doküman tanımlamıyor). "
                         "Ön koşul: ID test tarafından oluşturulup silindi")
def test_put_olmayan_id_404(kayit, auth_headers, olmayan_id):
    r = _istek(kayit, "PUT", olmayan_id, json=ornek_rezervasyon(), headers=auth_headers)
    assert r.status_code == 404, f"HTTP {r.status_code}"


@pytest.mark.tc(id="TC-48", endpoint="PUT|PATCH|DELETE /booking/:id", ozellik="405 yanıtında Allow başlığı",
                kaynak="HTTP", belgeli=False, teknik="Negatif, header doğrulama",
                beklenen="RFC 9110 §15.5.6: 405 yanıtı Allow başlığı içermek ZORUNDADIR (MUST). API 405 dönmezse "
                         "kural uygulanmaz (SKIP)")
@pytest.mark.parametrize("yontem", ["PUT", "PATCH", "DELETE"])
def test_405_yanitinda_allow_basligi(kayit, olmayan_id, yontem):
    govde = {"PUT": ornek_rezervasyon(), "PATCH": {"firstname": "X"}}.get(yontem)
    r = _istek(kayit, yontem, olmayan_id, json=govde, headers={**JSON_BASLIK, "Authorization": BASIC_AUTH})
    if r.status_code != 405:
        pytest.skip(f"HTTP {r.status_code} döndü (405 değil); Allow kuralı uygulanmaz")
    assert "Allow" in r.headers, "405 yanıtında Allow başlığı yok"


@pytest.mark.tc(id="TC-29", endpoint="PUT /booking/:id", ozellik="Zorunlu alan eksikken tam güncelleme yapılmaması",
                kaynak="CIKARIM", belgeli=True, teknik="Negatif, eşdeğerlik bölümleme (her zorunlu alan ayrı)",
                beklenen="UpdateBooking'de bütün alanlar zorunlu. Alan eksikse istek başarılı (2xx) olmamalı ve "
                         "GET ile okunan kayıt değişmemiş olmalı")
@pytest.mark.parametrize("alan", ["firstname", "lastname", "totalprice", "depositpaid",
                                  "bookingdates.checkin", "bookingdates.checkout", "additionalneeds"])
def test_put_eksik_alan_guncellemez(kayit, auth_headers, yeni_rezervasyon, alan):
    bid, govde = yeni_rezervasyon
    r = _istek(kayit, "PUT", bid, json=alan_cikar(_yeni_degerler(), alan), headers=auth_headers)
    assert not basarili_mi(r), f"'{alan}' olmadan PUT başarılı oldu (HTTP {r.status_code})"
    rezervasyonu_dogrula(_guncel_kayit(kayit, bid), beklenen=govde)


@pytest.mark.tc(id="TC-58", endpoint="PUT /booking/:id", ozellik="bookingdates nesnesi yok, boş veya yanlış yapıda",
                kaynak="CIKARIM", belgeli=True, teknik="Negatif, eşdeğerlik bölümleme (geçersiz yapı sınıfları)",
                beklenen="UpdateBooking'de bookingdates.checkin/checkout zorunlu. Nesne yoksa, boşsa veya nesne değilse "
                         "istek başarılı (2xx) olmamalı ve kayıt değişmemeli (alt alanların tek tek eksikliği: TC-29)")
@pytest.mark.parametrize("deger", [
    pytest.param(None, id="nesne_yok"),
    pytest.param({}, id="bos_nesne"),
    pytest.param("2020-02-02", id="metin"),
])
def test_put_bookingdates_yapisi(kayit, auth_headers, yeni_rezervasyon, deger):
    bid, govde = yeni_rezervasyon
    gonderilen = _yeni_degerler()
    if deger is None:
        del gonderilen["bookingdates"]
    else:
        gonderilen["bookingdates"] = deger
    r = _istek(kayit, "PUT", bid, json=gonderilen, headers=auth_headers)
    assert not basarili_mi(r), f"Geçersiz bookingdates ({deger!r}) ile PUT başarılı oldu (HTTP {r.status_code})"
    rezervasyonu_dogrula(_guncel_kayit(kayit, bid), beklenen=govde)


# PUT ve PATCH için yanlış tip temsilcileri (eşdeğerlik bölümleme: alan başına bir geçersiz sınıf)
PUT_TIP_IHLALLERI = [
    pytest.param({"totalprice": "abc"}, id="totalprice_abc"),
    pytest.param({"depositpaid": "no"}, id="depositpaid_no"),
    pytest.param({"firstname": 123}, id="firstname_sayi"),
    pytest.param({"bookingdates": {"checkin": "2020-02-02", "checkout": "not-a-date"}}, id="checkout_tarih_degil"),
]
PATCH_TIP_IHLALLERI = [
    pytest.param({"depositpaid": "no"}, id="depositpaid_no"),
    pytest.param({"lastname": 123}, id="lastname_sayi"),
    pytest.param({"bookingdates": {"checkin": "not-a-date", "checkout": "2019-01-01"}}, id="checkin_tarih_degil"),
    pytest.param({"bookingdates": "2018-01-01"}, id="bookingdates_metin"),
]


def _put_tip_govdesi(degisiklik):
    return {**_yeni_degerler(), **degisiklik}


@pytest.mark.tc(id="TC-60", endpoint="PUT /booking/:id", ozellik="Yanlış veri tipiyle tam güncelleme: durum kodu",
                kaynak="CIKARIM", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (geçersiz tip)",
                beklenen="UpdateBooking alan tipleri (Number, Boolean, String, Date). Aykırı değer reddedilmeli: istek "
                         "başarılı (2xx) olmamalı ve kayıt değişmemeli. Kabul edilirse şema kontrolü: TC-61. Hangi kodun döneceği dokümanda yok; 4xx/5xx ayrımı kalite testlerindedir (TC-18, TC-19, TC-64)")
@pytest.mark.parametrize("degisiklik", PUT_TIP_IHLALLERI)
def test_put_yanlis_tip(kayit, auth_headers, yeni_rezervasyon, degisiklik):
    bid, govde = yeni_rezervasyon
    r = _istek(kayit, "PUT", bid, json=_put_tip_govdesi(degisiklik), headers=auth_headers)
    assert not basarili_mi(r), f"Değer kabul edildi (HTTP {r.status_code}); yanıt: {r.text[:200]}"
    rezervasyonu_dogrula(_guncel_kayit(kayit, bid), beklenen=govde)


@pytest.mark.tc(id="TC-61", endpoint="PUT /booking/:id", ozellik="Yanlış tip kabul edilirse başarılı yanıt şeması",
                kaynak="DOKUMAN", belgeli=True, teknik="Negatif, yanıt şeması doğrulama",
                beklenen="API reddederse kontrol uygulanamaz (SKIP). Kabul ederse yanıt ve sonraki GET Success 200 "
                         "tiplerine uymalı")
@pytest.mark.parametrize("degisiklik", PUT_TIP_IHLALLERI)
def test_put_kabul_edilen_yanlis_tip_semasi(kayit, auth_headers, yeni_rezervasyon, degisiklik):
    bid, _ = yeni_rezervasyon
    r = _istek(kayit, "PUT", bid, json=_put_tip_govdesi(degisiklik), headers=auth_headers)
    if not basarili_mi(r):
        pytest.skip(f"API değeri reddetti (HTTP {r.status_code}); başarılı yanıt şeması kontrolü uygulanamaz")
    hatalar = rezervasyon_semasi_hatalari(json_veya_none(r), onek="PUT yanıtı ")
    hatalar += rezervasyon_semasi_hatalari(_guncel_kayit(kayit, bid), onek="GET ")
    assert not hatalar, "; ".join(hatalar)


# ================================================================== PATCH
@pytest.mark.tc(id="TC-30", endpoint="PATCH /booking/:id", ozellik="Kısmi güncelleme (firstname)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, yanıt şeması doğrulama",
                beklenen="HTTP 200; firstname değişmiş, gönderilmeyen bütün alanlar korunmuş; GET aynı sonucu verir")
def test_patch_kismi(kayit, auth_headers, yeni_rezervasyon):
    bid, govde = yeni_rezervasyon
    beklenen = _birlestir(govde, {"firstname": "Ayse"})
    r = _istek(kayit, "PATCH", bid, json={"firstname": "Ayse"}, headers=auth_headers)
    assert r.status_code == 200
    rezervasyonu_dogrula(json_govde(r), beklenen=beklenen)
    rezervasyonu_dogrula(_guncel_kayit(kayit, bid), beklenen=beklenen)


@pytest.mark.tc(id="TC-49", endpoint="PATCH /booking/:id", ozellik="Her opsiyonel alanın tek başına güncellenmesi",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, eşdeğerlik bölümleme",
                beklenen="PartialUpdateBooking'de her alan ayrı ayrı opsiyonel (bookingdates.checkin ve checkout dahil). "
                         "Yalnızca gönderilen alan değişmeli, diğerleri korunmalı; GET aynı sonucu verir")
@pytest.mark.parametrize("kismi", [
    pytest.param({"lastname": "Yenisoyad"}, id="lastname"),
    pytest.param({"totalprice": 333}, id="totalprice"),
    pytest.param({"depositpaid": False}, id="depositpaid"),
    pytest.param({"additionalneeds": "Dinner"}, id="additionalneeds"),
    pytest.param({"bookingdates": {"checkin": "2018-06-01"}}, id="yalniz_checkin"),
    pytest.param({"bookingdates": {"checkout": "2019-06-01"}}, id="yalniz_checkout"),
])
def test_patch_tek_opsiyonel_alan(kayit, auth_headers, yeni_rezervasyon, kismi):
    bid, govde = yeni_rezervasyon
    beklenen = _birlestir(govde, kismi)
    r = _istek(kayit, "PATCH", bid, json=kismi, headers=auth_headers)
    assert r.status_code == 200
    rezervasyonu_dogrula(json_govde(r), beklenen=beklenen)
    rezervasyonu_dogrula(_guncel_kayit(kayit, bid), beklenen=beklenen)


@pytest.mark.tc(id="TC-31", endpoint="PATCH /booking/:id", ozellik="Doküman örneği: kısmi gövde + örnekteki yöntem (PUT)",
                kaynak="DOKUMAN", belgeli=True, teknik="Doküman örneği doğrulama (uyarlanmış)",
                beklenen="Dokümandaki PartialUpdateBooking JSON örneği başarılı kısmi güncelleme gösteriyor -> HTTP 200. "
                         "Birebir çalıştırma DEĞİLDİR: ID (/booking/1 yerine test kaydı), token (abc123 yerine "
                         "geçerli token) ve istemci (curl yerine requests) değiştirildi. Yöntem (PUT), başlıklar ve "
                         "gövde örnektekiyle aynı. Karşılaştırma: TC-50 (aynı gövde, PATCH)")
def test_patch_dokuman_ornegi_put_yontemiyle(kayit, token, yeni_rezervasyon):
    kayit.not_ekle("Dokümandaki örnek: curl -X PUT .../booking/1 -H 'Content-Type: application/json' "
                   "-H 'Accept: application/json' -H 'Cookie: token=abc123' "
                   "-d '{\"firstname\":\"James\",\"lastname\":\"Brown\"}'")
    r = _istek(kayit, "PUT", yeni_rezervasyon[0], "doküman örneği (yöntem PUT)", json=DOKUMAN_KISMI_GOVDE,
               headers={**JSON_BASLIK, "Cookie": f"token={token}"})
    assert r.status_code == 200, f"Doküman örneğindeki yöntemle (PUT) kısmi gövde HTTP {r.status_code} döndü"


@pytest.mark.tc(id="TC-50", endpoint="PATCH /booking/:id", ozellik="Aynı kısmi gövde doğru yöntemle (PATCH)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, karşılaştırmalı doğrulama",
                beklenen="TC-31 ile aynı gövde ve başlıklar, yöntem PATCH: HTTP 200; firstname/lastname güncel, "
                         "diğer alanlar korunmuş")
def test_patch_ayni_govde_patch_yontemiyle(kayit, token, yeni_rezervasyon):
    bid, govde = yeni_rezervasyon
    beklenen = _birlestir(govde, DOKUMAN_KISMI_GOVDE)
    r = _istek(kayit, "PATCH", bid, "aynı gövde, yöntem PATCH", json=DOKUMAN_KISMI_GOVDE,
               headers={**JSON_BASLIK, "Cookie": f"token={token}"})
    assert r.status_code == 200
    rezervasyonu_dogrula(json_govde(r), beklenen=beklenen)


@pytest.mark.tc(id="TC-53", endpoint="PATCH /booking/:id", ozellik="XML ve URL-encoded ile kısmi güncelleme (doküman örnekleri)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, doküman örneği doğrulama",
                beklenen="Dokümandaki XML/URLencoded örnek gövde ve başlıklarıyla (yöntem PATCH) iki ayrı kontrol: "
                         "[yanıt] HTTP 200 ve istenen formatta; [etki] bağımsız JSON GET ile gönderilen alanlar güncel, "
                         "diğerleri korunmuş. Biri başarısız olsa da diğeri çalışır ve ayrı raporlanır")
@pytest.mark.parametrize("format_", ["xml", "urlencoded"])
def test_patch_xml_ve_urlencoded(kayit, yeni_rezervasyon, format_):
    bid, govde = yeni_rezervasyon
    if format_ == "xml":
        kismi = {"firstname": "James", "lastname": "Brown"}
        veri, basliklar = xml_olustur(kismi), {"Content-Type": "text/xml", "Accept": "application/xml"}
    else:
        kismi = {"firstname": "Jim", "lastname": "Brown"}
        tur = "application/x-www-form-urlencoded"
        veri, basliklar = urlencoded_olustur(kismi), {"Content-Type": tur, "Accept": tur}
    r = _istek(kayit, "PATCH", bid, data=veri, headers={**basliklar, "Authorization": BASIC_AUTH})
    hatalar = _bicimli_guncelleme_hatalari(kayit, bid, r, format_, _birlestir(govde, kismi))
    assert not hatalar, "; ".join(hatalar)


@pytest.mark.tc(id="TC-47", endpoint="PATCH /booking/:id", ozellik="Yetkisiz kısmi güncelleme: durum kodu",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="401 veya 403 (doküman hata yanıtı tanımlamıyor)")
def test_patch_yetkisiz(kayit, yeni_rezervasyon):
    r = _istek(kayit, "PATCH", yeni_rezervasyon[0], json={"firstname": "Yetkisiz"}, headers=JSON_BASLIK)
    assert r.status_code in (401, 403), f"HTTP {r.status_code}"


@pytest.mark.tc(id="TC-32", endpoint="PATCH /booking/:id", ozellik="Yanlış veri tipi: totalprice=\"abc\"",
                kaynak="CIKARIM", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (geçersiz tip)",
                beklenen="Doküman tipi {Number}; String değer reddedilmeli: istek başarılı (2xx) olmamalı. Hangi kodun döneceği dokümanda yok; 4xx/5xx ayrımı kalite testlerindedir (TC-18, TC-19, TC-64)")
def test_patch_yanlis_tip(kayit, auth_headers, yeni_rezervasyon):
    r = _istek(kayit, "PATCH", yeni_rezervasyon[0], json={"totalprice": "abc"}, headers=auth_headers)
    veri = json_veya_none(r)
    gelen = veri.get("totalprice", "<yok>") if isinstance(veri, dict) else "<okunamadı>"
    assert not basarili_mi(r), f"Değer kabul edildi (HTTP {r.status_code}); yanıttaki totalprice = {gelen!r}"


@pytest.mark.tc(id="TC-51", endpoint="PATCH /booking/:id", ozellik="Geçersiz değer kabul edilirse başarılı yanıt şeması",
                kaynak="DOKUMAN", belgeli=True, teknik="Negatif, yanıt şeması doğrulama",
                beklenen="API reddederse kontrol uygulanamaz (SKIP). Kabul ederse yanıt ve GET ile okunan kayıt "
                         "Success 200 tiplerine uymalı (totalprice {Number})")
def test_patch_kabul_edilen_gecersiz_deger_semasi(kayit, auth_headers, yeni_rezervasyon):
    bid, _ = yeni_rezervasyon
    r = _istek(kayit, "PATCH", bid, json={"totalprice": "abc"}, headers=auth_headers)
    if not basarili_mi(r):
        pytest.skip(f"API değeri reddetti (HTTP {r.status_code}); başarılı yanıt şeması kontrolü uygulanamaz")
    hatalar = rezervasyon_semasi_hatalari(json_govde(r), onek="PATCH yanıtı ")
    hatalar += rezervasyon_semasi_hatalari(_guncel_kayit(kayit, bid), onek="GET ")
    assert not hatalar, "; ".join(hatalar)


@pytest.mark.tc(id="TC-62", endpoint="PATCH /booking/:id", ozellik="Diğer alanlarda yanlış veri tipi: durum kodu",
                kaynak="CIKARIM", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (geçersiz tip)",
                beklenen="PartialUpdateBooking alan tipleri (Boolean, String, Date; bookingdates nesne). Aykırı değer "
                         "reddedilmeli: istek başarılı (2xx) olmamalı. totalprice için: TC-32. Hangi kodun döneceği dokümanda yok; 4xx/5xx ayrımı kalite testlerindedir (TC-18, TC-19, TC-64)")
@pytest.mark.parametrize("kismi", PATCH_TIP_IHLALLERI)
def test_patch_diger_yanlis_tipler(kayit, auth_headers, yeni_rezervasyon, kismi):
    r = _istek(kayit, "PATCH", yeni_rezervasyon[0], json=kismi, headers=auth_headers)
    assert not basarili_mi(r), f"Değer kabul edildi (HTTP {r.status_code}); yanıt: {r.text[:200]}"


@pytest.mark.tc(id="TC-63", endpoint="PATCH /booking/:id", ozellik="Diğer yanlış tipler kabul edilirse yanıt şeması",
                kaynak="DOKUMAN", belgeli=True, teknik="Negatif, yanıt şeması doğrulama",
                beklenen="API reddederse SKIP. Kabul ederse PATCH yanıtı ve sonraki GET Success 200 tiplerine uymalı "
                         "(totalprice için: TC-51)")
@pytest.mark.parametrize("kismi", PATCH_TIP_IHLALLERI)
def test_patch_kabul_edilen_diger_tipler_semasi(kayit, auth_headers, yeni_rezervasyon, kismi):
    bid, _ = yeni_rezervasyon
    r = _istek(kayit, "PATCH", bid, json=kismi, headers=auth_headers)
    if not basarili_mi(r):
        pytest.skip(f"API değeri reddetti (HTTP {r.status_code}); başarılı yanıt şeması kontrolü uygulanamaz")
    hatalar = rezervasyon_semasi_hatalari(json_veya_none(r), onek="PATCH yanıtı ")
    hatalar += rezervasyon_semasi_hatalari(_guncel_kayit(kayit, bid), onek="GET ")
    assert not hatalar, "; ".join(hatalar)


@pytest.mark.tc(id="TC-33", endpoint="PATCH /booking/:id", ozellik="Bulunmayan ID'yi kısmi güncelleme",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="HTTP 404 (uygun kod; zorunlu değil, doküman tanımlamıyor)")
def test_patch_olmayan_id_404(kayit, auth_headers, olmayan_id):
    r = _istek(kayit, "PATCH", olmayan_id, json={"firstname": "X"}, headers=auth_headers)
    assert r.status_code == 404, f"HTTP {r.status_code}"


# ================================================================== DELETE
def _sil_ve_dogrula(kayit, bid, yetki_basligi):
    r = _istek(kayit, "DELETE", bid, headers={"Content-Type": "application/json", **yetki_basligi})
    assert r.status_code == 201, f"DELETE HTTP {r.status_code} döndü (doküman: 201 Created)"
    g = _istek(kayit, "GET", bid, "silme sonrası kontrol (GET)", headers={"Accept": "application/json"})
    assert not basarili_mi(g), f"Silinen kayıt hâlâ okunabiliyor (HTTP {g.status_code})"


@pytest.mark.tc(id="TC-34", endpoint="DELETE /booking/:id", ozellik="Cookie token ile silme (Example 1)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif",
                beklenen="[DOKÜMAN] HTTP 201. [ÇIKARIM] Ardından GET 2xx dönmemeli (kayıt silinmiş)")
def test_delete_token(kayit, token, yeni_rezervasyon):
    _sil_ve_dogrula(kayit, yeni_rezervasyon[0], {"Cookie": f"token={token}"})


@pytest.mark.tc(id="TC-54", endpoint="DELETE /booking/:id", ozellik="Basic Auth ile silme (Example 2)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif",
                beklenen="[DOKÜMAN] HTTP 201. [ÇIKARIM] Ardından GET 2xx dönmemeli (kayıt silinmiş)")
def test_delete_basic_auth(kayit, yeni_rezervasyon):
    _sil_ve_dogrula(kayit, yeni_rezervasyon[0], {"Authorization": BASIC_AUTH})


@pytest.mark.tc(id="TC-35", endpoint="DELETE /booking/:id", ozellik="Yetkisiz silme: durum kodu",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="401 veya 403 (doküman hata yanıtı tanımlamıyor)")
def test_delete_yetkisiz(kayit, yeni_rezervasyon):
    r = _istek(kayit, "DELETE", yeni_rezervasyon[0])
    assert r.status_code in (401, 403), f"HTTP {r.status_code}"


@pytest.mark.tc(id="TC-55", endpoint="DELETE /booking/:id", ozellik="Yetkisiz silme kaydı silmemeli",
                kaynak="CIKARIM", belgeli=True, teknik="Negatif, eşdeğerlik bölümleme (yetkisiz istek sınıfları)",
                beklenen="Doküman silmeyi token veya Basic Auth'a bağlıyor ('Requires an authorization token'). "
                         "Yetkisiz istekten sonra kayıt GET ile aynen okunabilmeli")
@pytest.mark.parametrize("yetki", ["yetki_yok", "gecersiz_token", "gecersiz_basic"])
def test_yetkisiz_silme_kaydi_silmez(kayit, yeni_rezervasyon, yetki):
    bid, govde = yeni_rezervasyon
    _istek(kayit, "DELETE", bid, "yetkisiz silme denemesi", headers=YETKISIZ_BASLIKLAR[yetki])
    rezervasyonu_dogrula(_guncel_kayit(kayit, bid), beklenen=govde)


@pytest.mark.tc(id="TC-36", endpoint="DELETE /booking/:id", ozellik="Bulunmayan ID'yi silme",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="HTTP 404 (uygun kod; zorunlu değil, doküman tanımlamıyor). Ön koşul: ID test tarafından "
                         "oluşturulup silindi")
def test_delete_olmayan_id_404(kayit, olmayan_id):
    r = _istek(kayit, "DELETE", olmayan_id, headers={"Authorization": BASIC_AUTH})
    assert r.status_code == 404, f"HTTP {r.status_code}"
