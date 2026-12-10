"""GET /booking (GetBookingIds) ve GET /booking/:id (GetBooking).

Doküman: dokumantasyon/API_DOKUMANTASYONU.md -> GetBookingIds, GetBooking
Filtre testleri yalnızca bu testin oluşturduğu kayıtları değerlendirir. Paylaşımlı API'deki
diğer kayıtlar sonucu etkilemez.
"""
from datetime import date, timedelta

import pytest
import requests

from conftest import (BASE_URL, ZAMAN_ASIMI, benzersiz, duzlestir, farklar, icerik_turu, json_govde,
                      metin_rezervasyon_hatalari, ornek_rezervasyon, rezervasyon_olustur,
                      rezervasyonu_dogrula, sayi_mi, urlencoded_alanlari, xml_alanlari)


def _gun(tarih, fark):
    return (date.fromisoformat(tarih) + timedelta(days=fark)).isoformat()


def _id_listesi(kayit, params, ozet=""):
    r = kayit.yanit(requests.get(f"{BASE_URL}/booking", params=params, timeout=ZAMAN_ASIMI), ozet)
    assert r.status_code == 200, f"Liste isteği HTTP {r.status_code} döndü"
    return {x["bookingid"] for x in json_govde(r)}


def _getir(kayit, bid, accept):
    return kayit.yanit(requests.get(f"{BASE_URL}/booking/{bid}", headers={"Accept": accept}, timeout=ZAMAN_ASIMI))


# ------------------------------------------------------------------ GetBookingIds
@pytest.mark.tc(id="TC-05", endpoint="GET /booking", ozellik="Tüm rezervasyon ID'lerini listeleme",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, yanıt yapısı",
                beklenen="HTTP 200; JSON dizi; her eleman Number 'bookingid' içeren nesne; ID'ler benzersiz "
                         "('unique booking IDs'); hazırlıkta oluşturulan kaydın ID'si listede")
def test_tum_idler(kayit, yeni_rezervasyon):
    bid, _ = yeni_rezervasyon
    r = kayit.yanit(requests.get(f"{BASE_URL}/booking", timeout=ZAMAN_ASIMI))
    assert r.status_code == 200
    veri = json_govde(r)
    assert isinstance(veri, list), f"Yanıt dizi değil: {type(veri).__name__}"
    hatali = [x for x in veri if not (isinstance(x, dict) and sayi_mi(x.get("bookingid")))]
    assert not hatali, f"Number 'bookingid' içermeyen elemanlar: {hatali[:5]}"
    idler = [x["bookingid"] for x in veri]
    assert len(idler) == len(set(idler)), "Listede tekrar eden ID var"
    assert bid in idler, f"Oluşturulan kayıt (id={bid}) listede yok"


@pytest.fixture
def isim_kayitlari(kayit):
    """Eşdeğerlik sınıfları için üç kayıt: A(ad1, soyad1), B(ad1, soyad2), C(ad2, soyad1)."""
    ad1, ad2, soyad1, soyad2 = benzersiz("Ad"), benzersiz("Ad"), benzersiz("Soyad"), benzersiz("Soyad")
    kayitlar = {
        "A": rezervasyon_olustur(ornek_rezervasyon(firstname=ad1, lastname=soyad1), kayit)[0],
        "B": rezervasyon_olustur(ornek_rezervasyon(firstname=ad1, lastname=soyad2), kayit)[0],
        "C": rezervasyon_olustur(ornek_rezervasyon(firstname=ad2, lastname=soyad1), kayit)[0],
    }
    kayit.not_ekle(f"Hazırlık: A={kayitlar['A']} ({ad1}/{soyad1}), B={kayitlar['B']} ({ad1}/{soyad2}), "
                   f"C={kayitlar['C']} ({ad2}/{soyad1})")
    return {"firstname": ad1, "lastname": soyad1, **kayitlar}


@pytest.mark.tc(id="TC-06", endpoint="GET /booking?firstname&lastname", ozellik="İsim filtreleri (tek başına ve birlikte)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, eşdeğerlik bölümleme",
                beklenen="'Return bookings with a specific firstname/lastname': eşleşen kayıtlar dönmeli, "
                         "eşleşmeyenler dönmemeli")
@pytest.mark.parametrize("filtre, donmeli, donmemeli", [
    pytest.param(("firstname",), {"A", "B"}, {"C"}, id="yalniz_firstname"),
    pytest.param(("lastname",), {"A", "C"}, {"B"}, id="yalniz_lastname"),
    pytest.param(("firstname", "lastname"), {"A"}, {"B", "C"}, id="firstname_ve_lastname"),
])
def test_isim_filtresi(kayit, isim_kayitlari, filtre, donmeli, donmemeli):
    k = isim_kayitlari
    idler = _id_listesi(kayit, {alan: k[alan] for alan in filtre})
    donmeyen = sorted(h for h in donmeli if k[h] not in idler)
    fazladan = sorted(h for h in donmemeli if k[h] in idler)
    assert not donmeyen and not fazladan, \
        f"Dönmesi gerekip dönmeyen: {donmeyen}; dönmemesi gerekip dönen: {fazladan}"


@pytest.mark.tc(id="TC-39", endpoint="GET /booking?firstname", ozellik="Hiçbir kayıtla eşleşmeyen filtre",
                kaynak="CIKARIM", belgeli=True, teknik="Negatif, eşdeğerlik bölümleme",
                beklenen="HTTP 200 ve boş dizi [] (filtre yalnızca eşleşen kayıtları döndürür)")
def test_eslesmeyen_filtre_bos_liste(kayit):
    r = kayit.yanit(requests.get(f"{BASE_URL}/booking", params={"firstname": benzersiz("Yok")}, timeout=ZAMAN_ASIMI))
    assert r.status_code == 200
    assert json_govde(r) == [], f"Eşleşmeyen filtre boş liste döndürmedi: {r.text[:200]}"


# --- Sınır değer analizi: checkin ve checkout filtreleri ('greater than or equal')
CHECKIN_SINIRI = "2035-05-10"
CHECKOUT_SINIRI = "2036-06-01"
SINIR_NOKTALARI = [
    pytest.param(-1, False, id="bir_gun_once"),
    pytest.param(0, True, id="esit"),
    pytest.param(1, True, id="bir_gun_sonra"),
]


@pytest.fixture(scope="module")
def checkin_kayitlari():
    """checkin = sınır-1, sınır, sınır+1 olan üç kayıt."""
    return {fark: rezervasyon_olustur(ornek_rezervasyon(bookingdates={
        "checkin": _gun(CHECKIN_SINIRI, fark), "checkout": _gun(CHECKIN_SINIRI, 30)}))[0] for fark in (-1, 0, 1)}


@pytest.fixture(scope="module")
def checkout_kayitlari():
    """checkout = sınır-1, sınır, sınır+1 olan üç kayıt."""
    return {fark: rezervasyon_olustur(ornek_rezervasyon(bookingdates={
        "checkin": _gun(CHECKOUT_SINIRI, -30), "checkout": _gun(CHECKOUT_SINIRI, fark)}))[0] for fark in (-1, 0, 1)}


@pytest.mark.tc(id="TC-07", endpoint="GET /booking?checkin", ozellik="checkin filtresi sınır değerleri",
                kaynak="DOKUMAN", belgeli=True, teknik="Sınır değer analizi",
                beklenen=f"'checkin date greater than or equal to the set checkin date'. Filtre {CHECKIN_SINIRI}: "
                         "checkin bir gün önce -> DÖNMEMELİ, eşit -> DÖNMELİ, bir gün sonra -> DÖNMELİ")
@pytest.mark.parametrize("fark, donmeli", SINIR_NOKTALARI)
def test_checkin_filtresi_sinir_degerleri(kayit, checkin_kayitlari, fark, donmeli):
    bid, tarih = checkin_kayitlari[fark], _gun(CHECKIN_SINIRI, fark)
    kayit.not_ekle(f"Kayıt id={bid}, checkin={tarih}; filtre checkin={CHECKIN_SINIRI}")
    dondu = bid in _id_listesi(kayit, {"checkin": CHECKIN_SINIRI})
    assert dondu == donmeli, f"checkin={tarih} olan kayıt {'dönmedi' if donmeli else 'döndü'} (filtre {CHECKIN_SINIRI}, doküman: >=)"


@pytest.mark.tc(id="TC-08", endpoint="GET /booking?checkout", ozellik="checkout filtresi sınır değerleri",
                kaynak="DOKUMAN", belgeli=True, teknik="Sınır değer analizi",
                beklenen=f"'checkout date greater than or equal to the set checkout date'. Filtre {CHECKOUT_SINIRI}: "
                         "checkout bir gün önce -> DÖNMEMELİ, eşit -> DÖNMELİ, bir gün sonra -> DÖNMELİ")
@pytest.mark.parametrize("fark, donmeli", SINIR_NOKTALARI)
def test_checkout_filtresi_sinir_degerleri(kayit, checkout_kayitlari, fark, donmeli):
    bid, tarih = checkout_kayitlari[fark], _gun(CHECKOUT_SINIRI, fark)
    kayit.not_ekle(f"Kayıt id={bid}, checkout={tarih}; filtre checkout={CHECKOUT_SINIRI}")
    dondu = bid in _id_listesi(kayit, {"checkout": CHECKOUT_SINIRI})
    assert dondu == donmeli, f"checkout={tarih} olan kayıt {'dönmedi' if donmeli else 'döndü'} (filtre {CHECKOUT_SINIRI}, doküman: >=)"


@pytest.fixture
def tarih_araligi_kayitlari(kayit):
    """Birlikte filtre için: 'uygun' iki koşulu da sağlar, 'checkin_erken' yalnızca checkout koşulunu sağlar."""
    uygun = rezervasyon_olustur(ornek_rezervasyon(bookingdates={"checkin": "2037-03-10", "checkout": "2037-03-20"}), kayit)[0]
    erken = rezervasyon_olustur(ornek_rezervasyon(bookingdates={"checkin": "2037-02-20", "checkout": "2037-03-20"}), kayit)[0]
    return uygun, erken


@pytest.mark.tc(id="TC-56", endpoint="GET /booking?checkin&checkout", ozellik="checkin ve checkout birlikte (Example 3)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif/negatif, eşdeğerlik bölümleme",
                beklenen="Filtre checkin=2037-03-01&checkout=2037-03-15: iki koşulu da sağlayan kayıt (03-10/03-20) "
                         "DÖNMELİ; checkin koşulunu sağlamayan kayıt (02-20/03-20) DÖNMEMELİ")
def test_checkin_checkout_birlikte(kayit, tarih_araligi_kayitlari):
    uygun, erken = tarih_araligi_kayitlari
    idler = _id_listesi(kayit, {"checkin": "2037-03-01", "checkout": "2037-03-15"})
    assert uygun in idler and erken not in idler, \
        f"İki koşulu sağlayan kayıt {'döndü' if uygun in idler else 'DÖNMEDİ'}; " \
        f"checkin koşulunu sağlamayan kayıt {'DÖNDÜ' if erken in idler else 'dönmedi'}"


@pytest.mark.tc(id="TC-09", endpoint="GET /booking?checkin", ozellik="Geçersiz tarih ile filtreleme",
                kaynak="KALITE", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (geçersiz tarih sınıfları)",
                beklenen="Doküman yalnızca 'Format must be CCYY-MM-DD' diyor; aykırı değerde ne olacağı yazmıyor. "
                         "Kalite beklentisi: 4xx istemci hatası (5xx sunucu hatası değil)")
@pytest.mark.parametrize("deger", [
    pytest.param("abc", id="tarih_degil"),
    pytest.param("10-05-2035", id="farkli_bicim"),
    pytest.param("2035-02-30", id="takvimde_olmayan_gun"),
])
def test_gecersiz_tarih_filtresi_4xx(kayit, deger):
    r = kayit.yanit(requests.get(f"{BASE_URL}/booking", params={"checkin": deger}, timeout=ZAMAN_ASIMI))
    assert 400 <= r.status_code < 500, f"checkin={deger!r} için HTTP {r.status_code}"


# ------------------------------------------------------------------ GetBooking
@pytest.mark.tc(id="TC-10", endpoint="GET /booking/:id", ozellik="Var olan rezervasyonu JSON alma",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, yanıt şeması doğrulama",
                beklenen="HTTP 200; Success 200 alanlarının hepsi (firstname, lastname String; totalprice Number; "
                         "depositpaid Boolean; bookingdates.checkin/checkout gerçek tarih; additionalneeds String) "
                         "ve değerler gönderilenle aynı")
def test_rezervasyon_json(kayit, yeni_rezervasyon):
    bid, govde = yeni_rezervasyon
    r = _getir(kayit, bid, "application/json")
    assert r.status_code == 200
    rezervasyonu_dogrula(json_govde(r), beklenen=govde)


@pytest.mark.tc(id="TC-11", endpoint="GET /booking/:id", ozellik="Var olan rezervasyonu XML alma",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, yanıt yapısı doğrulama",
                beklenen="HTTP 200; kök <booking>; dokümandaki XML örneğindeki bütün alanlar mevcut, tipleri uygun "
                         "ve değerler gönderilenle aynı")
def test_rezervasyon_xml(kayit, yeni_rezervasyon):
    bid, govde = yeni_rezervasyon
    r = _getir(kayit, bid, "application/xml")
    assert r.status_code == 200
    alanlar = xml_alanlari(r.text, "booking")
    hatalar = metin_rezervasyon_hatalari(alanlar) + farklar(alanlar, duzlestir(govde, metne=True))
    assert not hatalar, "; ".join(hatalar)


@pytest.mark.tc(id="TC-40", endpoint="GET /booking/:id", ozellik="Yanıt Content-Type başlığı",
                kaynak="CIKARIM", belgeli=True, teknik="Pozitif, header doğrulama",
                beklenen="Accept başlığı 'yanıt gövdesinin formatını' belirler (doküman). Content-Type bu formatı "
                         "bildirmeli: json -> application/json, xml -> application/xml veya text/xml (RFC 9110 §8.3)")
@pytest.mark.parametrize("accept, kabul_edilenler", [
    pytest.param("application/json", {"application/json"}, id="json"),
    pytest.param("application/xml", {"application/xml", "text/xml"}, id="xml"),
])
def test_yanit_content_type(kayit, yeni_rezervasyon, accept, kabul_edilenler):
    bid, _ = yeni_rezervasyon
    r = _getir(kayit, bid, accept)
    assert r.status_code == 200
    assert icerik_turu(r) in kabul_edilenler, f"Accept: {accept} -> Content-Type: {r.headers.get('Content-Type')!r}"


@pytest.mark.tc(id="TC-41", endpoint="GET /booking/:id", ozellik="URL-encoded yanıt (dokümandaki 'URL Response' örneği)",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, doküman örneği doğrulama",
                beklenen="Accept: application/x-www-form-urlencoded ile HTTP 200 ve örnekteki alanları içeren "
                         "URL-encoded gövde. Accept açıklaması bu formatı listelemiyor (statik bulgu S-09)")
def test_rezervasyon_urlencoded(kayit, yeni_rezervasyon):
    bid, govde = yeni_rezervasyon
    r = _getir(kayit, bid, "application/x-www-form-urlencoded")
    assert r.status_code == 200
    alanlar = urlencoded_alanlari(r.text)
    hatalar = metin_rezervasyon_hatalari(alanlar) + farklar(alanlar, duzlestir(govde, metne=True))
    assert not hatalar, "; ".join(hatalar)


@pytest.mark.tc(id="TC-12", endpoint="GET /booking/:id", ozellik="Bulunmayan ID ile sorgu",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="HTTP 404 (RFC 9110'da uygun kod; doküman hata yanıtı tanımlamıyor, zorunlu değil). "
                         "Ön koşul: ID test tarafından oluşturulup silindi")
def test_olmayan_id_404(kayit, olmayan_id):
    r = _getir(kayit, olmayan_id, "application/json")
    assert r.status_code == 404


@pytest.mark.tc(id="TC-13", endpoint="GET /booking/:id", ozellik="Sayısal olmayan ID (abc)",
                kaynak="KALITE", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme",
                beklenen="4xx istemci hatası (400 veya 404 uygundur; doküman bu durumu tanımlamıyor. "
                         "GetBooking id tipini String, diğer bölümler Number veriyor: statik bulgu S-08)")
def test_sayisal_olmayan_id_4xx(kayit):
    r = _getir(kayit, "abc", "application/json")
    assert 400 <= r.status_code < 500, f"HTTP {r.status_code}"


@pytest.mark.tc(id="TC-14", endpoint="GET /booking/:id", ozellik="Desteklenmeyen Accept (text/html)",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="RFC 9110 §12.5.1 iki davranışa izin verir: 406 Not Acceptable YA DA Accept'i yok sayıp "
                         "desteklenen bir formatta 200. 406 tek başına zorunlu değildir")
def test_desteklenmeyen_accept(kayit, yeni_rezervasyon):
    bid, _ = yeni_rezervasyon
    r = _getir(kayit, bid, "text/html")
    uygun = r.status_code == 406 or (
        r.status_code == 200 and icerik_turu(r) in {"application/json", "application/xml", "text/xml"})
    assert uygun, f"HTTP {r.status_code}, Content-Type {r.headers.get('Content-Type')!r}"
