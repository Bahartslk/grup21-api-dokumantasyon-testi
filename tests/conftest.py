"""
Restful-Booker API Dokümantasyon Testi: ortak ayarlar, yardımcı fonksiyonlar ve sonuç kaydı.

Projede birbirinden ayrı tutulan dört kavram vardır:

1) Testin çalışma sonucu (pytest'in ürettiği sonuç)
   PASS : beklenti karşılandı
   FAIL : beklenti karşılanmadı (assert başarısız)
   ERROR: test hazırlığı (setup) başarısız oldu. Bu bir bulgu değildir.
   SKIP : kontrol bu durumda uygulanamadı (ör. API değeri reddettiği için başarılı
          yanıt şeması kontrol edilemedi)

2) Beklenen sonucun kaynağı (test oracle): @pytest.mark.tc(kaynak=...)
   DOKUMAN : doğrudan dokümanda yazan davranış
   CIKARIM : dokümandan mantıksal olarak çıkarılan beklenti
   HTTP    : HTTP standardının (RFC 9110) ZORUNLU ("MUST") kuralı
   KALITE  : ekibin API tasarım/kalite beklentisi. RFC'deki öneriler de buradadır ve
             zorunlu değildir.

3) Hata kaynağı (rapordaki "hata_kaynagi" alanı; pytest sonucunu değiştirmez)
   - Yalnızca assertion başarısızlığı "beklenti karşılanmadı" sayılır.
   - KeyError gibi beklenmeyen istisnalar "test kodu hatası", requests hataları "bağlantı/ortam hatası"dır;
     bunlar bulgu değildir.
   - Teardown hatası ayrı alanda ("teardown_hatasi") tutulur; pytest bunu ayrıca ERROR sayar.

4) Bulgu türü
   - Beklenti karşılanmadığında OLASI bulgu türü beklentinin kaynağına bağlıdır (bkz. FAIL_ANLAMI).
     Kesin sınıflandırma ve aynı kök nedene bağlı senaryoların birleştirilmesi
     dokumantasyon/BULGULAR.md dosyasındadır. Senaryo sayısı bulgu sayısı değildir.
   - belgeli=False senaryolar "belgelenmemiş davranış" gözlemidir; ilgili doküman eksikliği
     BULGULAR.md'de tek bulgu olarak sayılır.
   - Doküman içi tutarsızlıklar ve hatalar statik incelemededir (dokumantasyon/STATIK_INCELEME.md).

Hedef API adresi RB_BASE_URL ortam değişkeniyle değiştirilebilir (varsayılan: yerel kurulum):
    RB_BASE_URL=https://restful-booker.herokuapp.com pytest
Testlerin oluşturduğu kayıtlar oturum sonunda silinir. Silinmesin istenirse: RB_TEMIZLIK=0 pytest
"""
import base64
import csv
import json
import os
import platform
import re
import uuid
import xml.etree.ElementTree as ET
from datetime import date, datetime
from html import escape as html_escape
from pathlib import Path
from urllib.parse import parse_qs, urlencode
from xml.sax.saxutils import escape as xml_escape

import pytest
import requests

# ------------------------------------------------------------------ ayarlar
BASE_URL = os.environ.get("RB_BASE_URL", "http://localhost:3001").rstrip("/")
ZAMAN_ASIMI = 15
TEMIZLIK = os.environ.get("RB_TEMIZLIK", "1") != "0"

KULLANICI = {"username": "admin", "password": "password123"}  # dokümandaki varsayılan değerler
BASIC_AUTH = "Basic " + base64.b64encode(b"admin:password123").decode()  # dokümandaki örnekle aynı
GECERSIZ_BASIC_AUTH = "Basic " + base64.b64encode(b"admin:yanlis").decode()
JSON_BASLIK = {"Content-Type": "application/json", "Accept": "application/json"}

SONUC_KLASORU = Path(__file__).resolve().parent.parent / "sonuclar"
CALISMA_KLASORU = SONUC_KLASORU / ("calistirma_" + datetime.now().strftime("%Y%m%d-%H%M%S"))

KAYNAKLAR = {
    "DOKUMAN": "Doküman (doğrudan)",
    "CIKARIM": "Dokümandan çıkarım",
    "HTTP": "HTTP standardı (RFC 9110, zorunlu)",
    "KALITE": "API kalite beklentisi (dokümanda yok)",
}
# Beklenti karşılanmadığında OLASI bulgu türü. Kesin sınıflandırma kanıtla yapılır: dokumantasyon/BULGULAR.md
FAIL_ANLAMI = {
    "DOKUMAN": "Olası doküman–API uyumsuzluğu",
    "CIKARIM": "Olası doküman–API uyumsuzluğu (dokümandan çıkarılan beklenti)",
    "HTTP": "Olası HTTP standardı (MUST) ihlali",
    "KALITE": "Olası API kalite/sağlamlık problemi (doküman hatası değildir)",
}
TC_ALANLARI = ("id", "endpoint", "ozellik", "kaynak", "belgeli", "beklenen", "teknik")

_SONUCLAR = {}            # nodeid -> sonuç kaydı
_OLUSTURULAN_IDLER = set()  # bu oturumun oluşturduğu ve henüz silinmemiş rezervasyonlar
_SILINEN_IDLER = set()      # bu oturumun oluşturduğu ve testin kendisinin başarıyla sildiği rezervasyonlar
_TEMIZLIK_OZETI = {}


# ------------------------------------------------------------------ küçük yardımcılar
def benzersiz(onek):
    """Paylaşımlı API'de başka kayıtlarla karışmayan benzersiz metin."""
    return onek + uuid.uuid4().hex[:8]


def ornek_rezervasyon(**degisiklik):
    """Dokümandaki örnek gövde (CreateBooking); soyadı benzersizdir."""
    govde = {
        "firstname": "Jim",
        "lastname": benzersiz("Test"),
        "totalprice": 111,
        "depositpaid": True,
        "bookingdates": {"checkin": "2018-01-01", "checkout": "2019-01-01"},
        "additionalneeds": "Breakfast",
    }
    govde.update(degisiklik)
    return govde


def alan_cikar(govde, alan):
    """Gövdenin kopyasından bir alanı çıkarır; 'bookingdates.checkin' gibi iç içe alanları da destekler."""
    kopya = {**govde, "bookingdates": dict(govde["bookingdates"])}
    if "." in alan:
        ust, alt = alan.split(".")
        del kopya[ust][alt]
    else:
        del kopya[alan]
    return kopya


def icerik_turu(r):
    """Yanıtın Content-Type değeri, parametresiz ve küçük harfli (ör. 'application/json')."""
    return r.headers.get("Content-Type", "").split(";")[0].strip().lower()


def json_veya_none(r):
    try:
        return r.json()
    except ValueError:
        return None


def json_govde(r):
    """Yanıtı JSON olarak çözer; JSON değilse anlaşılır bir mesajla testi başarısız yapar."""
    veri = json_veya_none(r)
    if veri is None:
        pytest.fail(f"Yanıt gövdesi JSON değil (HTTP {r.status_code}): {r.text[:200]!r}", pytrace=False)
    return veri


def basarili_mi(r):
    return 200 <= r.status_code < 300


TARIH_DESENI = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def gecerli_tarih_mi(deger):
    """Doküman biçimi CCYY-MM-DD ve gerçek bir takvim günü mü? (ör. '2019-02-30' -> False)"""
    if not isinstance(deger, str) or not TARIH_DESENI.match(deger):
        return False
    try:
        date.fromisoformat(deger)
        return True
    except ValueError:
        return False


def sayi_mi(deger):
    """Dokümandaki {Number} tipi: int veya float (bool hariç)."""
    return isinstance(deger, (int, float)) and not isinstance(deger, bool)


# ------------------------------------------------------------------ yanıt doğrulama
def duzlestir(veri, onek="", metne=False):
    """{'bookingdates': {'checkin': ..}} -> {'bookingdates.checkin': ..}.
    metne=True ise değerler XML/URL-encoded karşılaştırması için metne çevrilir (True -> 'true')."""
    sonuc = {}
    for anahtar, deger in veri.items():
        if isinstance(deger, dict):
            sonuc.update(duzlestir(deger, f"{onek}{anahtar}.", metne))
        elif metne and isinstance(deger, bool):
            sonuc[onek + anahtar] = "true" if deger else "false"
        else:
            sonuc[onek + anahtar] = str(deger) if metne else deger
    return sonuc


def farklar(gercek, beklenen):
    """İki düz sözlükteki farklı değerler (beklenen'deki her alan için)."""
    return [f"{k}: beklenen {v!r}, gelen {gercek.get(k, '<yok>')!r}"
            for k, v in beklenen.items() if gercek.get(k, "<yok>") != v]


def rezervasyon_semasi_hatalari(veri, onek="", additionalneeds_zorunlu=True):
    """JSON rezervasyon nesnesini dokümandaki 'Success 200' alan listesine göre kontrol eder.
    Boş liste = uygun. Fazladan alanlar hata sayılmaz (doküman yasaklamıyor)."""
    if not isinstance(veri, dict):
        return [f"{onek or 'yanıt'} bir JSON nesnesi değil: {veri!r}"]
    hatalar = []
    metin_alanlari = ["firstname", "lastname"] + (["additionalneeds"] if additionalneeds_zorunlu else [])
    for alan in metin_alanlari:
        if not isinstance(veri.get(alan), str):
            hatalar.append(f"{onek}{alan} String değil/yok: {veri.get(alan, '<yok>')!r}")
    if not sayi_mi(veri.get("totalprice")):
        hatalar.append(f"{onek}totalprice Number değil/yok: {veri.get('totalprice', '<yok>')!r}")
    if not isinstance(veri.get("depositpaid"), bool):
        hatalar.append(f"{onek}depositpaid Boolean değil/yok: {veri.get('depositpaid', '<yok>')!r}")
    tarihler = veri.get("bookingdates")
    if not isinstance(tarihler, dict):
        hatalar.append(f"{onek}bookingdates nesne değil/yok: {tarihler!r}")
    else:
        for alan in ("checkin", "checkout"):
            if not gecerli_tarih_mi(tarihler.get(alan)):
                hatalar.append(f"{onek}bookingdates.{alan} geçerli bir CCYY-MM-DD takvim tarihi değil: "
                               f"{tarihler.get(alan, '<yok>')!r}")
    return hatalar


def rezervasyonu_dogrula(veri, beklenen=None, onek="", additionalneeds_zorunlu=True):
    """Şema (alanlar, tipler, gerçek takvim tarihleri) ve isteğe bağlı olarak değer karşılaştırması."""
    hatalar = rezervasyon_semasi_hatalari(veri, onek, additionalneeds_zorunlu)
    if beklenen is not None and isinstance(veri, dict):
        hatalar += [onek + f for f in farklar(duzlestir(veri), duzlestir(beklenen))]
    assert not hatalar, "; ".join(hatalar)


def metin_rezervasyon_hatalari(alanlar, onek="", additionalneeds_zorunlu=True):
    """XML veya URL-encoded yanıttan çıkarılan düz metin alanlarını kontrol eder."""
    gerekli = ["firstname", "lastname", "totalprice", "depositpaid",
               "bookingdates.checkin", "bookingdates.checkout"]
    if additionalneeds_zorunlu:
        gerekli.append("additionalneeds")
    hatalar = [f"{onek}{a} alanı yok" for a in gerekli if onek + a not in alanlar]
    fiyat = alanlar.get(onek + "totalprice")
    if fiyat is not None and not re.fullmatch(r"-?\d+(\.\d+)?", fiyat):
        hatalar.append(f"{onek}totalprice sayı değil: {fiyat!r}")
    depozito = alanlar.get(onek + "depositpaid")
    if depozito is not None and depozito not in ("true", "false"):
        hatalar.append(f"{onek}depositpaid true/false değil: {depozito!r}")
    for alan in ("bookingdates.checkin", "bookingdates.checkout"):
        if onek + alan in alanlar and not gecerli_tarih_mi(alanlar[onek + alan]):
            hatalar.append(f"{onek}{alan} geçerli bir takvim tarihi değil: {alanlar[onek + alan]!r}")
    return hatalar


def xml_alanlari(metin, kok_etiketi):
    """XML yanıtını düz {'bookingdates.checkin': '...'} sözlüğüne çevirir; kök etiketini kontrol eder."""
    try:
        kok = ET.fromstring(metin)
    except ET.ParseError as hata:
        pytest.fail(f"Yanıt geçerli XML değil ({hata}): {metin[:200]!r}", pytrace=False)
    assert kok.tag == kok_etiketi, f"XML kök etiketi {kok.tag!r}, beklenen {kok_etiketi!r}"

    def gez(eleman, onek=""):
        sonuc = {}
        for cocuk in eleman:
            yol = onek + cocuk.tag
            sonuc.update(gez(cocuk, yol + ".") if len(cocuk) else {yol: cocuk.text or ""})
        return sonuc

    return gez(kok)


def urlencoded_alanlari(metin):
    """'bookingdates%5Bcheckin%5D=..' biçimini {'bookingdates.checkin': '..'} sözlüğüne çevirir."""
    return {k.replace("][", ".").replace("[", ".").replace("]", ""): v[0]
            for k, v in parse_qs(metin, keep_blank_values=True).items()}


def xml_olustur(govde, kok="booking"):
    """Sözlükten dokümandaki biçimde XML gövdesi üretir."""
    def eleman(ad, deger):
        if isinstance(deger, dict):
            return f"<{ad}>" + "".join(eleman(k, v) for k, v in deger.items()) + f"</{ad}>"
        if isinstance(deger, bool):
            deger = "true" if deger else "false"
        return f"<{ad}>{xml_escape(str(deger))}</{ad}>"
    return eleman(kok, govde)


def urlencoded_olustur(govde):
    """Sözlükten dokümandaki biçimde URL-encoded gövde üretir (bookingdates[checkin]=...)."""
    alanlar = duzlestir(govde, metne=True)
    return urlencode({re.sub(r"\.(\w+)", r"[\1]", k): v for k, v in alanlar.items()})


# ------------------------------------------------------------------ HTTP kanıt kaydı
KANIT_LIMITI = 3000
ONEMLI_ISTEK_BASLIKLARI = {"content-type", "accept", "authorization", "cookie"}
ONEMLI_YANIT_BASLIKLARI = {"content-type", "allow", "www-authenticate", "location"}


def _maskele(metin):
    """Parola ve token değerlerini kanıtlarda gizler."""
    metin = re.sub(r'("(?:password|token)"\s*:\s*")[^"]*(")', r"\1***\2", metin)
    metin = re.sub(r"(<password>)[^<]*(</password>)", r"\1***\2", metin)
    metin = re.sub(r"\b(password|token)=[^&;\s]*", r"\1=***", metin)
    return metin


def _baslik_maskele(ad, deger):
    if ad.lower() == "authorization":
        return deger.split(" ")[0] + " ***"
    return _maskele(deger) if ad.lower() == "cookie" else deger


def _kisalt(metin):
    if len(metin) <= KANIT_LIMITI:
        return metin
    return metin[:KANIT_LIMITI] + f" ... [toplam {len(metin)} karakter, ilk {KANIT_LIMITI} karakter kaydedildi]"


def _olusan_id(r):
    """POST /booking yanıtından oluşan rezervasyon ID'sini (JSON/XML/URL-encoded) okur."""
    try:
        if "json" in icerik_turu(r):
            return int(r.json()["bookingid"])
        if r.text.lstrip().startswith("<"):
            return int(ET.fromstring(r.text).findtext("bookingid"))
        return int(parse_qs(r.text)["bookingid"][0])
    except (ValueError, KeyError, TypeError, ET.ParseError):
        return None


def temizlige_ekle(bookingid):
    if bookingid is not None:
        _OLUSTURULAN_IDLER.add(int(bookingid))


def silindi_olarak_isaretle(bookingid):
    """Yalnızca bu oturumun oluşturduğu kayıtlar için: test kaydı kendisi sildi."""
    if str(bookingid).isdigit() and int(bookingid) in _OLUSTURULAN_IDLER:
        _OLUSTURULAN_IDLER.discard(int(bookingid))
        _SILINEN_IDLER.add(int(bookingid))


class Kayit:
    """Bir senaryodaki bütün HTTP isteklerini/yanıtlarını kanıt olarak saklar (maskeli)."""

    def __init__(self):
        self.adimlar = []
        self.notlar = []

    def yanit(self, r, ozet=""):
        istek = r.request
        govde = istek.body.decode("utf-8", "replace") if isinstance(istek.body, bytes) else (istek.body or "")
        self.adimlar.append({
            "adim": len(self.adimlar) + 1,
            "ozet": ozet,
            "istek": f"{istek.method} {istek.url.replace(BASE_URL, '')}",
            "istek_basliklari": {k: _baslik_maskele(k, v) for k, v in istek.headers.items()
                                 if k.lower() in ONEMLI_ISTEK_BASLIKLARI},
            "istek_govdesi": _kisalt(_maskele(govde)),
            "durum_kodu": r.status_code,
            "yanit_basliklari": {k: v for k, v in r.headers.items() if k.lower() in ONEMLI_YANIT_BASLIKLARI},
            "yanit_govdesi": _kisalt(_maskele(r.text)),
        })
        # Testin oluşturduğu kayıtları oturum sonunda silmek için not al
        yol = istek.path_url.split("?")[0]
        if istek.method == "POST" and yol == "/booking" and r.status_code == 200:
            temizlige_ekle(_olusan_id(r))
        # Testin kendi oluşturduğu bir kaydı başarıyla silmesi: temizlikte "silinemedi" sayılmasın
        if istek.method == "DELETE" and basarili_mi(r) and yol.startswith("/booking/"):
            silindi_olarak_isaretle(yol.rsplit("/", 1)[1])
        return r

    def not_ekle(self, metin):
        self.notlar.append(metin)

    def metin(self):
        satirlar = [f"NOT: {n}" for n in self.notlar]
        for a in self.adimlar:
            satirlar.append(f"[{a['adim']}] {a['istek']}" + (f"   ({a['ozet']})" if a["ozet"] else ""))
            satirlar.append(f"    İstek başlıkları: {a['istek_basliklari']}")
            if a["istek_govdesi"]:
                satirlar.append(f"    İstek gövdesi  : {a['istek_govdesi']}")
            satirlar.append(f"    -> HTTP {a['durum_kodu']}  Yanıt başlıkları: {a['yanit_basliklari']}")
            satirlar.append(f"    Yanıt gövdesi  : {a['yanit_govdesi']}")
        return "\n".join(satirlar)


# ------------------------------------------------------------------ fixture'lar
@pytest.fixture(scope="session")
def base():
    return BASE_URL


@pytest.fixture
def kayit(request):
    k = Kayit()
    request.node._kayit = k
    return k


@pytest.fixture
def json_headers():
    return dict(JSON_BASLIK)


@pytest.fixture
def auth_headers():
    return {**JSON_BASLIK, "Authorization": BASIC_AUTH}


@pytest.fixture(scope="session", autouse=True)
def _api_erisilebilir_ve_temizlik():
    """Oturum başı: API'ye hiç ulaşılamıyorsa testleri çalıştırmadan durdurur (yanlış FAIL üretmemek için).
    Oturum sonu: yalnızca bu oturumda oluşturulan rezervasyonları siler. Hatalar test sonucunu değiştirmez."""
    try:
        requests.get(f"{BASE_URL}/ping", timeout=ZAMAN_ASIMI)
    except requests.RequestException as hata:
        pytest.exit(f"API'ye ulaşılamıyor ({BASE_URL}): {hata}. Testler çalıştırılmadı.", returncode=3)
    yield
    _TEMIZLIK_OZETI.update({"olusturulan_kayit": len(_OLUSTURULAN_IDLER | _SILINEN_IDLER),
                            "testlerin_kendisinin_sildigi": sorted(_SILINEN_IDLER)})
    if not TEMIZLIK:
        _TEMIZLIK_OZETI.update({"durum": "kapalı (RB_TEMIZLIK=0)", "birakilan_kayitlar": sorted(_OLUSTURULAN_IDLER)})
        return
    silinen, zaten_yok, silinemeyen = [], [], []
    for bid in sorted(_OLUSTURULAN_IDLER):
        try:
            kod = requests.delete(f"{BASE_URL}/booking/{bid}", headers={"Authorization": BASIC_AUTH},
                                  timeout=ZAMAN_ASIMI).status_code
            if 200 <= kod < 300:
                silinen.append(bid)
                continue
            # Silme başarısızsa kaydın hâlâ var olup olmadığını GET ile kontrol et
            get_kodu = requests.get(f"{BASE_URL}/booking/{bid}", headers={"Accept": "application/json"},
                                    timeout=ZAMAN_ASIMI).status_code
            if get_kodu == 404:
                zaten_yok.append({"id": bid, "delete": kod, "get": get_kodu})
            else:
                silinemeyen.append({"id": bid, "delete": kod, "get": get_kodu,
                                    "neden": "DELETE başarısız ve kayıt GET ile hâlâ okunabiliyor"})
        except requests.RequestException as hata:
            silinemeyen.append({"id": bid, "neden": f"bağlantı hatası: {hata.__class__.__name__}"})
    _TEMIZLIK_OZETI.update({"durum": "yapıldı" if not silinemeyen else "SORUNLU",
                            "silinen": len(silinen), "zaten_bulunmayan": zaten_yok,
                            "silinemeyen": silinemeyen})


@pytest.fixture(scope="session")
def token():
    """Dokümandaki kimlik bilgileriyle token alır ve geçerliliğini kontrol eder (hazırlık adımı)."""
    r = requests.post(f"{BASE_URL}/auth", json=KULLANICI, timeout=ZAMAN_ASIMI)
    veri = json_veya_none(r)
    deger = veri.get("token") if isinstance(veri, dict) else None
    if r.status_code != 200 or not isinstance(deger, str) or not deger.strip():
        pytest.fail(f"Hazırlık başarısız: geçerli token alınamadı (HTTP {r.status_code})", pytrace=False)
    return deger


def rezervasyon_olustur(govde=None, kayit=None):
    """HAZIRLIK adımı: JSON ile rezervasyon oluşturur ve (id, gövde) döndürür.
    Yalnızca fixture'lardan çağrılır; başarısız olursa test ERROR olur ve bulgu sayılmaz."""
    govde = govde or ornek_rezervasyon()
    r = requests.post(f"{BASE_URL}/booking", json=govde, headers=JSON_BASLIK, timeout=ZAMAN_ASIMI)
    if kayit is not None:
        kayit.yanit(r, "hazırlık: rezervasyon oluşturma")
    bid = _olusan_id(r) if r.status_code == 200 else None
    if bid is None:
        pytest.fail(f"Hazırlık başarısız: rezervasyon oluşturulamadı (HTTP {r.status_code})", pytrace=False)
    temizlige_ekle(bid)
    return bid, govde


@pytest.fixture
def yeni_rezervasyon(kayit):
    """Test için yeni bir rezervasyon oluşturur: (id, gönderilen gövde)."""
    return rezervasyon_olustur(kayit=kayit)


@pytest.fixture
def olmayan_id(kayit):
    """Kesin olarak bulunmayan bir ID: test kendi kaydını oluşturup siler.
    (Sabit 99999999 gibi bir değerin var olmadığı garanti edilemez.)"""
    bid, _ = rezervasyon_olustur(kayit=kayit)
    r = kayit.yanit(requests.delete(f"{BASE_URL}/booking/{bid}", headers={"Authorization": BASIC_AUTH},
                                    timeout=ZAMAN_ASIMI), "hazırlık: kaydı silerek bulunmayan ID elde etme")
    if not basarili_mi(r):
        pytest.fail(f"Hazırlık başarısız: kayıt silinemedi (HTTP {r.status_code})", pytrace=False)
    return bid


# ------------------------------------------------------------------ marker ve sonuç kaydı
@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    config.addinivalue_line(
        "markers", "tc(id, endpoint, ozellik, kaynak, belgeli, beklenen, teknik): test senaryosu bilgisi")
    # pytest-html kuruluysa ve --html verilmemişse HTML raporu bu çalıştırmanın klasörüne yazılır.
    if hasattr(config.option, "htmlpath") and not config.option.htmlpath and not config.option.collectonly:
        config.option.htmlpath = str(CALISMA_KLASORU / "test_raporu.html")
        config.option.self_contained_html = True


def _test_id(item):
    """Parametrize edilmiş testlerde ID benzersizdir: TC-07/esit, TC-07/bir_gun_once ..."""
    temel = item.get_closest_marker("tc").kwargs["id"]
    return f"{temel}/{item.callspec.id}" if hasattr(item, "callspec") else temel


def pytest_collection_modifyitems(config, items):
    """Marker bilgilerinin eksiksiz ve test ID'lerinin benzersiz olduğunu toplama sırasında denetler."""
    sorunlar, gorulen = [], {}
    for item in items:
        m = item.get_closest_marker("tc")
        if m is None:
            sorunlar.append(f"{item.nodeid}: @pytest.mark.tc yok")
            continue
        eksik = [a for a in TC_ALANLARI if a not in m.kwargs]
        if eksik:
            sorunlar.append(f"{item.nodeid}: eksik marker alanı {eksik}")
        if m.kwargs.get("kaynak") not in KAYNAKLAR:
            sorunlar.append(f"{item.nodeid}: geçersiz kaynak {m.kwargs.get('kaynak')!r}")
        tid = _test_id(item) if "id" in m.kwargs else None
        if tid in gorulen:
            sorunlar.append(f"{item.nodeid}: test ID {tid} tekrar ediyor ({gorulen[tid]})")
        gorulen[tid] = item.nodeid
    if sorunlar:
        raise pytest.UsageError("Test senaryosu bilgisi hatalı:\n  " + "\n  ".join(sorunlar))


def _hata_mesaji(call):
    if call.excinfo is None:
        return ""
    return call.excinfo.exconly().replace("\n", " ")[:600]


def _hata_kaynagi(call):
    """Call aşamasındaki başarısızlığın kaynağı. Pytest'in sonucunu değiştirmez; yalnızca raporda gösterilir.
    Yalnızca assertion (veya testin kendi pytest.fail kontrolü) "beklenti karşılanmadı" sayılır.
    KeyError, AttributeError gibi beklenmeyen istisnalar test kodu hatasıdır, bulgu değildir."""
    if call.excinfo.errisinstance((AssertionError, pytest.fail.Exception)):
        return "BEKLENTI"
    if call.excinfo.errisinstance(requests.RequestException):
        return "ORTAM"
    return "TEST_KODU"


HATA_KAYNAKLARI = {
    "BEKLENTI": "Beklenti karşılanmadı (assertion)",
    "ORTAM": "Bağlantı/ortam hatası (bulgu değildir)",
    "TEST_KODU": "Test kodu hatası (beklenmeyen istisna; bulgu değildir)",
    "HAZIRLIK": "Hazırlık (setup) hatası (bulgu değildir)",
    "ATLANDI": "Atlandı (kontrol bu koşulda uygulanamadı)",
}


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    m = item.get_closest_marker("tc")
    if m is None:
        return
    bilgi = m.kwargs
    rep.test_id, rep.kaynak, rep.hata_kaynagi = _test_id(item), bilgi["kaynak"], ""
    kayit = _SONUCLAR.setdefault(item.nodeid, {
        "test_id": rep.test_id,
        "endpoint": bilgi["endpoint"],
        "ozellik": bilgi["ozellik"],
        "teknik": bilgi["teknik"],
        "beklenti_kaynagi": KAYNAKLAR[bilgi["kaynak"]],
        "dokumanda": "Belgeli" if bilgi["belgeli"] else "Belgelenmemiş",
        "beklenen": bilgi["beklenen"],
        "sonuc": "",               # pytest'in setup/call sonucu: PASS, FAIL, SKIP veya ERROR (setup)
        "hata_kaynagi": "",        # sonucun nedeni (bkz. HATA_KAYNAKLARI)
        "olasi_bulgu_turu": "",    # yalnızca beklenti karşılanmadıysa; kesin bulgu BULGULAR.md'de
        "teardown_hatasi": "",     # call sonucundan bağımsız; pytest bunu ayrıca ERROR sayar
        "belgelenmemis_davranis": "" if bilgi["belgeli"] else "Evet (gözlem; benzersiz bulgu değildir)",
        "aciklama": "",
        "test_fonksiyonu": item.nodeid,
        "kanit": [],
        "notlar": [],
    })

    if rep.when == "setup" and rep.failed:
        kayit["sonuc"], kayit["hata_kaynagi"] = "ERROR", HATA_KAYNAKLARI["HAZIRLIK"]
        kayit["aciklama"] = _hata_mesaji(call)
    elif rep.skipped and rep.when in ("setup", "call"):
        kayit["sonuc"], kayit["hata_kaynagi"] = "SKIP", HATA_KAYNAKLARI["ATLANDI"]
        kayit["aciklama"] = rep.longrepr[2] if isinstance(rep.longrepr, tuple) else str(rep.longrepr)
    elif rep.when == "call":
        if rep.passed:
            kayit["sonuc"] = "PASS"
        else:
            neden = _hata_kaynagi(call)
            kayit["sonuc"], kayit["hata_kaynagi"] = "FAIL", HATA_KAYNAKLARI[neden]
            kayit["olasi_bulgu_turu"] = FAIL_ANLAMI[bilgi["kaynak"]] if neden == "BEKLENTI" else ""
            kayit["aciklama"] = _hata_mesaji(call)
    elif rep.when == "teardown" and rep.failed:
        kayit["teardown_hatasi"] = _hata_mesaji(call)
    rep.hata_kaynagi = ("Teardown hatası" if rep.when == "teardown" and rep.failed
                        else kayit["hata_kaynagi"] if rep.when != "teardown" else "")

    k = getattr(item, "_kayit", None)
    if k is not None:
        kayit["kanit"], kayit["notlar"] = k.adimlar, k.notlar
        if rep.when == "call" and (k.adimlar or k.notlar):
            rep.sections.append(("HTTP kanıtı", k.metin()))  # terminalde (-rA) ve HTML raporda görünür


@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_header(cells):
    cells.insert(1, "<th>Test ID</th>")
    cells.insert(2, "<th>Beklenti kaynağı</th>")
    cells.insert(3, "<th>Hata kaynağı</th>")


@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_row(report, cells):
    cells.insert(1, f"<td>{html_escape(getattr(report, 'test_id', ''))}</td>")
    cells.insert(2, f"<td>{html_escape(KAYNAKLAR.get(getattr(report, 'kaynak', ''), ''))}</td>")
    cells.insert(3, f"<td>{html_escape(getattr(report, 'hata_kaynagi', ''))}</td>")


def _sira(test_id):
    sayi = re.search(r"\d+", test_id)
    return (int(sayi.group()) if sayi else 0, test_id)


def _say(kayitlar, alan):
    sayac = {}
    for k in kayitlar:
        if k[alan]:
            sayac[k[alan]] = sayac.get(k[alan], 0) + 1
    return sayac


@pytest.hookimpl(tryfirst=True)
def pytest_sessionfinish(session, exitstatus):
    """Sonuçları her çalıştırma için AYRI bir klasöre yazar; eski sonuçların üzerine yazmaz."""
    if not _SONUCLAR:
        return
    CALISMA_KLASORU.mkdir(parents=True, exist_ok=True)
    kayitlar = sorted(_SONUCLAR.values(), key=lambda k: _sira(k["test_id"]))
    sayac = {s: sum(k["sonuc"] == s for k in kayitlar) for s in ("PASS", "FAIL", "ERROR", "SKIP")}
    teardown = sum(bool(k["teardown_hatasi"]) for k in kayitlar)
    kaynak_sonuc = {}
    for k in kayitlar:
        satir = kaynak_sonuc.setdefault(k["beklenti_kaynagi"], {s: 0 for s in sayac})
        if k["sonuc"] in satir:
            satir[k["sonuc"]] += 1
    meta = {
        "hedef_api": BASE_URL,
        "calisma_zamani": datetime.now().isoformat(timespec="seconds"),
        "komut_argumanlari": list(session.config.invocation_params.args),
        "ortam": {"python": platform.python_version(), "pytest": pytest.__version__,
                  "requests": requests.__version__, "isletim_sistemi": platform.platform()},
        "toplam_senaryo": len(kayitlar),
        "senaryo_sonuclari": sayac,
        "teardown_hatasi_olan_senaryo": teardown,
        # pytest terminal özetiyle aynı sayım: teardown hatası ayrıca "error" sayılır
        "pytest_ozeti": {"passed": sayac["PASS"], "failed": sayac["FAIL"], "skipped": sayac["SKIP"],
                         "error": sayac["ERROR"] + teardown},
        "hata_kaynagi_dagilimi": _say(kayitlar, "hata_kaynagi"),
        "kaynak_ve_sonuc": kaynak_sonuc,
        "olasi_bulgu_turu_dagilimi_senaryo": _say(kayitlar, "olasi_bulgu_turu"),
        "belgelenmemis_davranis_gozlenen_senaryo": sum(bool(k["belgelenmemis_davranis"]) for k in kayitlar),
        "temizlik": _TEMIZLIK_OZETI or {"durum": "çalışmadı"},
        "notlar": [
            "Sayılar SENARYO sayısıdır; benzersiz bulgu sayısı değildir. Benzersiz bulgular ve test eşleşmeleri: "
            "dokumantasyon/BULGULAR.md",
            "Toplam yalnızca bu çalıştırmada seçilen testleri kapsar (-k veya dosya seçimi kısmi sonuç verir).",
        ],
    }
    (CALISMA_KLASORU / "sonuclar.json").write_text(
        json.dumps({"meta": meta, "testler": kayitlar}, ensure_ascii=False, indent=2), encoding="utf-8")
    csv_alanlari = [a for a in kayitlar[0] if a not in ("kanit", "notlar")] + ["kanit_ozeti"]
    with open(CALISMA_KLASORU / "sonuclar.csv", "w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.DictWriter(f, fieldnames=csv_alanlari, delimiter=";", extrasaction="ignore")
        yazici.writeheader()
        for k in kayitlar:
            ozet = " || ".join(f"{a['istek']} -> {a['durum_kodu']}" for a in k["kanit"])
            yazici.writerow({**k, "kanit_ozeti": ozet})


def pytest_terminal_summary(terminalreporter):
    if not _SONUCLAR:
        return
    terminalreporter.write_line(f"Sonuç dosyaları (JSON/CSV/HTML): {CALISMA_KLASORU}")
    kodu = [k["test_id"] for k in _SONUCLAR.values() if k["hata_kaynagi"] == HATA_KAYNAKLARI["TEST_KODU"]]
    if kodu:
        terminalreporter.write_line(f"UYARI: test kodu hatası (bulgu değil): {', '.join(kodu)}", yellow=True)
    if _TEMIZLIK_OZETI.get("silinemeyen"):
        terminalreporter.write_line(f"UYARI: silinemeyen test kayıtları: {_TEMIZLIK_OZETI['silinemeyen']}", yellow=True)
