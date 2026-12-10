"""POST /booking (CreateBooking): pozitif senaryolar, zorunlu alanlar ve veri tipleri.

Doküman: dokumantasyon/API_DOKUMANTASYONU.md -> CreateBooking

Geçersiz veri için üç konu ayrı ayrı test edilir:
  1) Durum kodu: değer reddedildi mi?                    (TC-20, TC-21, TC-22)
  2) Değer kabul edildiyse başarılı yanıt şeması uygun mu? (TC-44)
  3) İşlemin gerçek etkisi: ne kaydedildi?               (TC-44'te GET ile okunur ve kanıta yazılır)
"""
import pytest
import requests

from conftest import (BASE_URL, JSON_BASLIK, ZAMAN_ASIMI, alan_cikar, basarili_mi, duzlestir, farklar, icerik_turu,
                      json_govde, json_veya_none, metin_rezervasyon_hatalari, ornek_rezervasyon,
                      rezervasyon_semasi_hatalari, rezervasyonu_dogrula, sayi_mi, xml_alanlari, xml_olustur)


def _post_json(kayit, govde, ozet=""):
    return kayit.yanit(requests.post(f"{BASE_URL}/booking", json=govde, headers=JSON_BASLIK,
                                     timeout=ZAMAN_ASIMI), ozet)


def _getir_json(kayit, bid):
    return kayit.yanit(requests.get(f"{BASE_URL}/booking/{bid}", headers={"Accept": "application/json"},
                                    timeout=ZAMAN_ASIMI), "sonraki GET ile okuma")


def _red_mesaji(r, alan):
    """Değer kabul edildiyse gerçek yanıttan okunan değeri mesaja ekler."""
    if not basarili_mi(r):
        return f"Değer reddedildi ama beklenmeyen biçimde (HTTP {r.status_code})"
    veri = json_veya_none(r)
    booking = veri.get("booking") if isinstance(veri, dict) else None
    deger = duzlestir(booking).get(alan, "<yok>") if isinstance(booking, dict) else "<okunamadı>"
    return f"Değer kabul edildi (HTTP {r.status_code}); yanıttaki {alan} = {deger!r}"


# ------------------------------------------------------------------ pozitif
@pytest.mark.tc(id="TC-15", endpoint="POST /booking", ozellik="Geçerli JSON ile oluşturma",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, yanıt şeması doğrulama",
                beklenen="HTTP 200; Number 'bookingid'; 'booking' nesnesi şemaya uygun ve gönderilenle aynı; "
                         "kayıt sonraki GET ile aynı değerlerle okunur (API bellek içi veritabanı kullanır; disk kalıcılığı test edilmez)")
def test_json_olusturma(kayit):
    govde = ornek_rezervasyon()
    r = _post_json(kayit, govde)
    assert r.status_code == 200
    veri = json_govde(r)
    assert sayi_mi(veri.get("bookingid")), f"bookingid Number değil: {veri.get('bookingid')!r}"
    rezervasyonu_dogrula(veri.get("booking"), beklenen=govde, onek="booking.")
    g = _getir_json(kayit, veri["bookingid"])
    assert g.status_code == 200, f"Oluşturulan kayıt GET ile okunamadı (HTTP {g.status_code})"
    rezervasyonu_dogrula(json_govde(g), beklenen=govde)


@pytest.mark.tc(id="TC-16", endpoint="POST /booking", ozellik="Geçerli XML ile oluşturma (text/xml)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, yanıt yapısı doğrulama",
                beklenen="HTTP 200; kök <created-booking>; sayısal <bookingid>; <booking> altındaki bütün alanlar "
                         "gönderilenle aynı; kayıt GET ile aynı değerlerle okunur")
def test_xml_olusturma(kayit):
    govde = ornek_rezervasyon()
    r = kayit.yanit(requests.post(f"{BASE_URL}/booking", data=xml_olustur(govde), timeout=ZAMAN_ASIMI,
                                  headers={"Content-Type": "text/xml", "Accept": "application/xml"}))
    assert r.status_code == 200
    alanlar = xml_alanlari(r.text, "created-booking")
    assert alanlar.get("bookingid", "").isdigit(), f"bookingid sayı değil: {alanlar.get('bookingid')!r}"
    hatalar = metin_rezervasyon_hatalari(alanlar, onek="booking.") + \
        farklar(alanlar, duzlestir(govde, onek="booking.", metne=True))
    assert not hatalar, "; ".join(hatalar)
    g = _getir_json(kayit, alanlar["bookingid"])
    assert g.status_code == 200, f"Oluşturulan kayıt GET ile okunamadı (HTTP {g.status_code})"
    rezervasyonu_dogrula(json_govde(g), beklenen=govde)


@pytest.mark.tc(id="TC-17", endpoint="POST /booking", ozellik="URL-encoded ile oluşturma (doküman örneği)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, doküman örneği doğrulama",
                beklenen="Dokümandaki URL-encoded örnek gövdeyle (yalnızca soyadı benzersiz) HTTP 200 ve gönderilen "
                         "bütün alanlar doğru tiple kaydedilmiş. Örnek additionalneeds göndermediği için bu alan "
                         "aranmaz (bkz. TC-37, S-05)")
def test_urlencoded_olusturma(kayit):
    govde = ornek_rezervasyon(bookingdates={"checkin": "2018-01-01", "checkout": "2018-01-02"})
    del govde["additionalneeds"]
    data = (f"firstname=Jim&lastname={govde['lastname']}&totalprice=111&depositpaid=true"
            "&bookingdates%5Bcheckin%5D=2018-01-01&bookingdates%5Bcheckout%5D=2018-01-02")
    r = kayit.yanit(requests.post(f"{BASE_URL}/booking", data=data, timeout=ZAMAN_ASIMI,
                                  headers={"Content-Type": "application/x-www-form-urlencoded",
                                           "Accept": "application/json"}))
    assert r.status_code == 200
    veri = json_govde(r)
    rezervasyonu_dogrula(veri.get("booking"), beklenen=govde, onek="booking.", additionalneeds_zorunlu=False)
    g = _getir_json(kayit, veri["bookingid"])
    assert g.status_code == 200
    rezervasyonu_dogrula(json_govde(g), beklenen=govde, additionalneeds_zorunlu=False)


@pytest.mark.tc(id="TC-42", endpoint="POST /booking", ozellik="Yanıt Content-Type başlığı",
                kaynak="CIKARIM", belgeli=True, teknik="Pozitif, header doğrulama",
                beklenen="Accept yanıt formatını belirler (doküman). Content-Type bu formatı bildirmeli: "
                         "json -> application/json, xml -> application/xml veya text/xml (RFC 9110 §8.3)")
@pytest.mark.parametrize("format_, kabul_edilenler", [
    pytest.param("json", {"application/json"}, id="json"),
    pytest.param("xml", {"application/xml", "text/xml"}, id="xml"),
])
def test_olusturma_content_type(kayit, format_, kabul_edilenler):
    govde = ornek_rezervasyon()
    if format_ == "json":
        r = _post_json(kayit, govde)
    else:
        r = kayit.yanit(requests.post(f"{BASE_URL}/booking", data=xml_olustur(govde), timeout=ZAMAN_ASIMI,
                                      headers={"Content-Type": "text/xml", "Accept": "application/xml"}))
    assert r.status_code == 200
    assert icerik_turu(r) in kabul_edilenler, f"Content-Type: {r.headers.get('Content-Type')!r}"


@pytest.mark.tc(id="TC-45", endpoint="POST /booking", ozellik="Ondalıklı totalprice (geçerli Number sınıfı)",
                kaynak="CIKARIM", belgeli=True, teknik="Pozitif, eşdeğerlik bölümleme (geçerli sınıf)",
                beklenen="totalprice tipi {Number}; ondalıklı sayı da Number'dır. HTTP 200 ve 111.5 değişmeden "
                         "kaydedilmeli (yanıtta ve GET'te)")
def test_ondalikli_totalprice(kayit):
    govde = ornek_rezervasyon(totalprice=111.5)
    r = _post_json(kayit, govde)
    assert r.status_code == 200
    veri = json_govde(r)
    g = _getir_json(kayit, veri["bookingid"])
    kaydedilen = json_govde(g).get("totalprice") if g.status_code == 200 else "<okunamadı>"
    assert veri["booking"].get("totalprice") == 111.5 and kaydedilen == 111.5, \
        f"Yanıttaki totalprice={veri['booking'].get('totalprice')!r}, GET ile okunan={kaydedilen!r}"


# ------------------------------------------------------------------ zorunlu alanlar
@pytest.mark.tc(id="TC-43", endpoint="POST /booking", ozellik="Zorunlu alan eksikken kayıt oluşmaması",
                kaynak="CIKARIM", belgeli=True, teknik="Negatif, eşdeğerlik bölümleme (her zorunlu alan ayrı)",
                beklenen="Doküman bu alanları zorunlu gösteriyor (optional değil). Alan eksikse istek "
                         "başarılı (2xx) olmamalı. Hangi kodun döneceği dokümanda yok")
@pytest.mark.parametrize("alan", ["firstname", "lastname", "totalprice", "depositpaid",
                                  "bookingdates.checkin", "bookingdates.checkout"])
def test_zorunlu_alan_eksik_kayit_olusmaz(kayit, alan):
    r = _post_json(kayit, alan_cikar(ornek_rezervasyon(), alan))
    assert not basarili_mi(r), f"'{alan}' olmadan kayıt oluşturuldu (HTTP {r.status_code})"


@pytest.mark.tc(id="TC-37", endpoint="POST /booking", ozellik="additionalneeds alanı olmadan oluşturma",
                kaynak="CIKARIM", belgeli=True, teknik="Negatif",
                beklenen="api_data.json'da CreateBooking -> additionalneeds 'optional: false' (zorunlu). Alan eksikse "
                         "istek başarılı (2xx) olmamalı. Diğer zorunlu alanlarla aynı kural (TC-43)")
def test_additionalneeds_eksik(kayit):
    govde = ornek_rezervasyon()
    del govde["additionalneeds"]
    r = _post_json(kayit, govde)
    assert not basarili_mi(r), f"Dokümanda zorunlu görünen alan olmadan kayıt oluşturuldu (HTTP {r.status_code})"


@pytest.mark.tc(id="TC-18", endpoint="POST /booking", ozellik="Zorunlu alan eksik (firstname): durum kodu",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="4xx istemci hatası. Doküman hata durumunu tanımlamıyor; 5xx sunucu hatası olmamalı")
def test_eksik_zorunlu_alan_4xx(kayit):
    govde = ornek_rezervasyon()
    del govde["firstname"]
    r = _post_json(kayit, govde)
    assert 400 <= r.status_code < 500, f"HTTP {r.status_code}"


@pytest.mark.tc(id="TC-19", endpoint="POST /booking", ozellik="Boş gövde: durum kodu",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="4xx istemci hatası (5xx sunucu hatası olmamalı)")
def test_bos_govde_4xx(kayit):
    r = _post_json(kayit, {})
    assert 400 <= r.status_code < 500, f"HTTP {r.status_code}"


# ------------------------------------------------------------------ veri tipleri
@pytest.mark.tc(id="TC-20", endpoint="POST /booking", ozellik="Yanlış veri tipi: totalprice=\"abc\"",
                kaynak="CIKARIM", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (geçersiz tip)",
                beklenen="Doküman tipi {Number}; String değer reddedilmeli: istek başarılı (2xx) olmamalı. Hangi kodun döneceği dokümanda yok; 4xx/5xx ayrımı kalite testlerindedir (TC-18, TC-19, TC-64)")
def test_totalprice_yanlis_tip(kayit):
    r = _post_json(kayit, ornek_rezervasyon(totalprice="abc"))
    assert not basarili_mi(r), _red_mesaji(r, "totalprice")


@pytest.mark.tc(id="TC-21", endpoint="POST /booking", ozellik="Yanlış veri tipi: depositpaid=\"no\"",
                kaynak="CIKARIM", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (geçersiz tip)",
                beklenen="Doküman tipi {Boolean}; String değer reddedilmeli: istek başarılı (2xx) olmamalı. Hangi kodun döneceği dokümanda yok; 4xx/5xx ayrımı kalite testlerindedir (TC-18, TC-19, TC-64)")
def test_depositpaid_yanlis_tip(kayit):
    r = _post_json(kayit, ornek_rezervasyon(depositpaid="no"))
    assert not basarili_mi(r), _red_mesaji(r, "depositpaid")


@pytest.mark.tc(id="TC-22", endpoint="POST /booking", ozellik="Geçersiz checkin tarihi",
                kaynak="CIKARIM", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (geçersiz tarih sınıfları)",
                beklenen="Doküman tipi {Date}; tarih olmayan değer ve takvimde olmayan gün reddedilmeli: istek başarılı "
                         "(2xx) olmamalı. Hangi kodun döneceği dokümanda yok; 4xx/5xx ayrımı kalite testlerindedir (TC-18, TC-19, TC-64)")
@pytest.mark.parametrize("deger", [
    pytest.param("not-a-date", id="tarih_degil"),
    pytest.param("2019-02-30", id="takvimde_olmayan_gun"),
])
def test_gecersiz_checkin(kayit, deger):
    r = _post_json(kayit, ornek_rezervasyon(bookingdates={"checkin": deger, "checkout": "2019-03-15"}))
    assert not basarili_mi(r), _red_mesaji(r, "bookingdates.checkin")


@pytest.mark.tc(id="TC-44", endpoint="POST /booking", ozellik="Geçersiz değer kabul edilirse başarılı yanıt şeması",
                kaynak="DOKUMAN", belgeli=True, teknik="Negatif, yanıt şeması doğrulama",
                beklenen="API değeri reddederse kontrol uygulanamaz (SKIP). Kabul ederse (2xx), hem POST yanıtı hem "
                         "GET ile okunan kayıt dokümandaki Success 200 tiplerine uymalı (Number, Boolean, gerçek tarih)")
@pytest.mark.parametrize("degisiklik", [
    pytest.param({"totalprice": "abc"}, id="totalprice_abc"),
    pytest.param({"depositpaid": "no"}, id="depositpaid_no"),
    pytest.param({"bookingdates": {"checkin": "not-a-date", "checkout": "2019-03-15"}}, id="checkin_tarih_degil"),
    pytest.param({"bookingdates": {"checkin": "2019-02-30", "checkout": "2019-03-15"}}, id="checkin_takvimde_yok"),
    pytest.param({"firstname": 123}, id="firstname_sayi"),
    pytest.param({"lastname": ["Brown"]}, id="lastname_dizi"),
    pytest.param({"additionalneeds": 123}, id="additionalneeds_sayi"),
    pytest.param({"bookingdates": {"checkin": "2019-01-01", "checkout": "not-a-date"}}, id="checkout_tarih_degil"),
])
def test_kabul_edilen_gecersiz_deger_semasi(kayit, degisiklik):
    r = _post_json(kayit, ornek_rezervasyon(**degisiklik))
    if not basarili_mi(r):
        pytest.skip(f"API değeri reddetti (HTTP {r.status_code}); başarılı yanıt şeması kontrolü uygulanamaz")
    veri = json_govde(r)
    hatalar = rezervasyon_semasi_hatalari(veri.get("booking"), onek="POST yanıtı booking.")
    g = _getir_json(kayit, veri.get("bookingid"))
    if g.status_code == 200:
        kayit.not_ekle(f"Gönderilen: {degisiklik} -> kaydedilen (GET): {duzlestir(json_govde(g))}")
        hatalar += rezervasyon_semasi_hatalari(json_govde(g), onek="GET ")
    else:
        hatalar.append(f"Kabul edilen kayıt GET ile okunamadı (HTTP {g.status_code})")
    assert not hatalar, "; ".join(hatalar)


@pytest.mark.tc(id="TC-23", endpoint="POST /booking", ozellik="Mantıksız tarih: checkout < checkin",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="4xx. Bu bir iş kuralı beklentisidir: dokümanda yazmıyor ve RFC 9110 ile ilgisi yoktur")
def test_checkout_checkinden_once(kayit):
    r = _post_json(kayit, ornek_rezervasyon(bookingdates={"checkin": "2019-01-10", "checkout": "2019-01-01"}))
    assert 400 <= r.status_code < 500, f"HTTP {r.status_code}"

# ------------------------------------------------------------------ bookingdates yapısı ve diğer veri tipleri
@pytest.mark.tc(id="TC-57", endpoint="POST /booking", ozellik="bookingdates nesnesi yok, boş veya yanlış yapıda",
                kaynak="CIKARIM", belgeli=True, teknik="Negatif, eşdeğerlik bölümleme (geçersiz yapı sınıfları)",
                beklenen="bookingdates.checkin ve checkout dokümanda zorunlu, bookingdates {Object}. Nesne yoksa, boşsa "
                         "veya nesne değilse istek başarılı (2xx) olmamalı. (Alt alanların tek tek eksikliği: TC-43)")
@pytest.mark.parametrize("deger", [
    pytest.param(None, id="nesne_yok"),
    pytest.param({}, id="bos_nesne"),
    pytest.param("2018-01-01", id="metin"),
    pytest.param(["2018-01-01", "2019-01-01"], id="dizi"),
])
def test_bookingdates_yapisi(kayit, deger):
    govde = ornek_rezervasyon(bookingdates=deger)
    if deger is None:
        del govde["bookingdates"]
    r = _post_json(kayit, govde)
    assert not basarili_mi(r), f"Geçersiz bookingdates ({deger!r}) ile kayıt oluşturuldu (HTTP {r.status_code})"


@pytest.mark.tc(id="TC-59", endpoint="POST /booking", ozellik="Diğer alanlarda yanlış veri tipi",
                kaynak="CIKARIM", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (geçersiz tip, alan başına bir temsilci)",
                beklenen="firstname, lastname, additionalneeds {String}; checkout {Date}. Aykırı tipteki değer "
                         "reddedilmeli: istek başarılı (2xx) olmamalı. Kabul edilirse şema kontrolü: TC-44. Hangi kodun döneceği dokümanda yok; 4xx/5xx ayrımı kalite testlerindedir (TC-18, TC-19, TC-64)")
@pytest.mark.parametrize("degisiklik, alan", [
    pytest.param({"firstname": 123}, "firstname", id="firstname_sayi"),
    pytest.param({"lastname": ["Brown"]}, "lastname", id="lastname_dizi"),
    pytest.param({"additionalneeds": 123}, "additionalneeds", id="additionalneeds_sayi"),
    pytest.param({"bookingdates": {"checkin": "2019-01-01", "checkout": "not-a-date"}}, "bookingdates.checkout",
                 id="checkout_tarih_degil"),
])
def test_diger_alanlar_yanlis_tip(kayit, degisiklik, alan):
    r = _post_json(kayit, ornek_rezervasyon(**degisiklik))
    assert not basarili_mi(r), _red_mesaji(r, alan)


@pytest.mark.tc(id="TC-64", endpoint="POST /booking", ozellik="Yanlış veri tipinde durum kodu (4xx, 5xx değil)",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="Geçersiz istemci girdisi 4xx ile reddedilmeli; 5xx sunucu hatası olmamalı (RFC 9110'da 400 uygun "
                         "koddur, zorunlu değildir; doküman hata yanıtı tanımlamıyor). Aynı girdiler: TC-59")
@pytest.mark.parametrize("degisiklik", [
    pytest.param({"firstname": 123}, id="firstname_sayi"),
    pytest.param({"lastname": ["Brown"]}, id="lastname_dizi"),
    pytest.param({"additionalneeds": 123}, id="additionalneeds_sayi"),
    pytest.param({"bookingdates": {"checkin": "2019-01-01", "checkout": "not-a-date"}}, id="checkout_tarih_degil"),
])
def test_yanlis_tip_durum_kodu_4xx(kayit, degisiklik):
    r = _post_json(kayit, ornek_rezervasyon(**degisiklik))
    assert 400 <= r.status_code < 500, f"HTTP {r.status_code}"
