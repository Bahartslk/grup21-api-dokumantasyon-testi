"""EK TESTLER (sunum için): karar tablosu, durum geçiş ve beyaz kutu teknikleri.

Bu dosyadaki testler teslim edilen raporun 136 senaryosuna DAHİL DEĞİLDİR. Raporun sayılarını
değiştirmemek için varsayılan çalıştırmada atlanır (pytest.ini: -m "not ek").
    pytest -m ek                # yalnızca ek testler
    pytest -m "ek or not ek"    # hepsi

- Karar tablosu (TC-65…TC-67): birden fazla koşulun her kombinasyonu ayrı bir kural olarak denenir.
- Durum geçiş (TC-68…TC-70): rezervasyonun yaşam döngüsü (Yok → Var → Silinmiş) ve her durumda
  hangi işlemin ne döndürmesi gerektiği.
- Beyaz kutu (TC-71…TC-76): API'nin kaynak kodu (routes/index.js, helpers/parser.js, app.js) okunarak
  ve kod kapsama ölçümüyle (beyaz_kutu/kapsama_olc.py) bulunan, mevcut testlerin hiç çalıştırmadığı
  dallar. Ayrıntı: beyaz_kutu/BEYAZ_KUTU_TESTI.md
"""
import pytest
import requests

from conftest import (BASE_URL, BASIC_AUTH, GECERSIZ_BASIC_AUTH, JSON_BASLIK, KULLANICI, ZAMAN_ASIMI,
                      benzersiz, icerik_turu, json_govde, json_veya_none, ornek_rezervasyon,
                      rezervasyon_olustur, rezervasyonu_dogrula, silindi_olarak_isaretle, temizlige_ekle,
                      urlencoded_alanlari, urlencoded_olustur, xml_olustur, _olusan_id)

pytestmark = pytest.mark.ek

DESTEKLENEN_TURLER = {"application/json", "application/xml", "text/xml"}


def _istek(kayit, yontem, yol, ozet="", **kw):
    return kayit.yanit(requests.request(yontem, f"{BASE_URL}{yol}", timeout=ZAMAN_ASIMI, **kw), ozet)


def _guncel(kayit, bid):
    """Bağımsız GET ile kaydın son halini okur (yanıta güvenmeden doğrulamak için)."""
    r = _istek(kayit, "GET", f"/booking/{bid}", "doğrulama: bağımsız GET", headers={"Accept": "application/json"})
    return r.status_code, json_veya_none(r)


def _soyada_gore_idler(kayit, soyad):
    r = _istek(kayit, "GET", "/booking", "doğrulama: soyada göre kayıtlar", params={"lastname": soyad})
    return {x["bookingid"] for x in json_govde(r)}


# =================================================================== KARAR TABLOSU
# TC-65: POST /auth. Koşullar: kullanıcı adı (doğru/yanlış/yok) × şifre (doğru/yanlış/yok) = 9 kural.
# Eylem: yalnızca iki koşul da "doğru" iken token üretilir.
@pytest.mark.tc(id="TC-65", endpoint="POST /auth", ozellik="Kimlik doğrulama karar tablosu (3×3 = 9 kural)",
                kaynak="DOKUMAN", belgeli=True, teknik="Karar tablosu",
                beklenen="Yalnızca username=admin VE password=password123 kuralında token üretilir; diğer 8 kuralda "
                         "token üretilmez. (Başarısız girişteki durum kodu TC-38'de ayrıca test edildi: B-K01)")
@pytest.mark.parametrize("kullanici", ["dogru", "yanlis", "yok"])
@pytest.mark.parametrize("sifre", ["dogru", "yanlis", "yok"])
def test_auth_karar_tablosu(kayit, kullanici, sifre):
    govde = {}
    for alan, durum in (("username", kullanici), ("password", sifre)):
        if durum == "dogru":
            govde[alan] = KULLANICI[alan]
        elif durum == "yanlis":
            govde[alan] = "yanlis_deger"
    r = _istek(kayit, "POST", "/auth", json=govde)
    veri = json_veya_none(r)
    token_var = isinstance(veri, dict) and isinstance(veri.get("token"), str) and bool(veri["token"])
    beklenen_token = kullanici == "dogru" and sifre == "dogru"
    assert token_var == beklenen_token, \
        f"kullanıcı={kullanici}, şifre={sifre}: token {'üretildi' if token_var else 'üretilmedi'} (yanıt: {r.text[:80]!r})"


# TC-66: POST /booking. Koşullar: istek formatı (Content-Type) × yanıt formatı (Accept) = 6 kural.
IstekFormati = {
    "json": ("application/json", lambda g: {"json": g}),
    "xml": ("text/xml", lambda g: {"data": xml_olustur(g)}),
    "urlencoded": ("application/x-www-form-urlencoded", lambda g: {"data": urlencoded_olustur(g)}),
}


@pytest.mark.tc(id="TC-66", endpoint="POST /booking", ozellik="İstek formatı × yanıt formatı karar tablosu (3×2 = 6 kural)",
                kaynak="DOKUMAN", belgeli=True, teknik="Karar tablosu",
                beklenen="Doküman JSON, XML ve URL-encoded istek örnekleri ile JSON ve XML yanıt örnekleri veriyor. "
                         "Her kombinasyonda HTTP 200, yanıtta yeni bookingid ve bağımsız GET'te gönderilen kayıt")
@pytest.mark.parametrize("accept", ["application/json", "application/xml"], ids=["yanit_json", "yanit_xml"])
@pytest.mark.parametrize("istek", ["json", "xml", "urlencoded"], ids=lambda x: f"istek_{x}")
def test_post_format_karar_tablosu(kayit, istek, accept):
    govde = ornek_rezervasyon()
    content_type, govde_hazirla = IstekFormati[istek]
    r = _istek(kayit, "POST", "/booking", headers={"Content-Type": content_type, "Accept": accept},
               **govde_hazirla(govde))
    bid = _olusan_id(r) if r.status_code == 200 else None
    temizlige_ekle(bid)
    assert r.status_code == 200, f"HTTP {r.status_code}: {r.text[:80]!r}"
    assert bid is not None, f"Yanıttan bookingid okunamadı: {r.text[:120]!r}"
    kod, kayitli = _guncel(kayit, bid)
    assert kod == 200, f"Oluşturulan kayıt GET ile okunamadı (HTTP {kod})"
    assert (kayitli["firstname"], kayitli["lastname"]) == (govde["firstname"], govde["lastname"]), \
        f"Kayıt farklı saklandı: {kayitli}"


# TC-67: PUT /booking/:id. Koşullar: Cookie token (geçerli/geçersiz/yok) × Basic (doğru/yanlış/yok) = 9 kural.
TOKEN_DURUMLARI = ["gecerli", "gecersiz", "yok"]
BASIC_DURUMLARI = ["dogru", "yanlis", "yok"]


@pytest.mark.tc(id="TC-67", endpoint="PUT /booking/:id", ozellik="Yetkilendirme karar tablosu (3×3 = 9 kural)",
                kaynak="DOKUMAN", belgeli=True, teknik="Karar tablosu, yetkilendirme",
                beklenen="Doküman Cookie token ile Basic Authorization'ı birbirinin alternatifi olarak tanımlıyor: "
                         "ikisinden en az biri geçerliyse HTTP 200 ve güncelleme uygulanır; ikisi de geçersiz/yoksa "
                         "istek reddedilir (2xx değil) ve kayıt değişmez")
@pytest.mark.parametrize("basic", BASIC_DURUMLARI, ids=lambda x: f"basic_{x}")
@pytest.mark.parametrize("token_durumu", TOKEN_DURUMLARI, ids=lambda x: f"token_{x}")
def test_put_yetki_karar_tablosu(kayit, yeni_rezervasyon, token, token_durumu, basic):
    bid, eski = yeni_rezervasyon
    basliklar = dict(JSON_BASLIK)
    if token_durumu == "gecerli":
        basliklar["Cookie"] = f"token={token}"
    elif token_durumu == "gecersiz":
        basliklar["Cookie"] = "token=gecersiz123"
    if basic == "dogru":
        basliklar["Authorization"] = BASIC_AUTH
    elif basic == "yanlis":
        basliklar["Authorization"] = GECERSIZ_BASIC_AUTH
    yeni = ornek_rezervasyon(firstname=benzersiz("Karar"))
    r = _istek(kayit, "PUT", f"/booking/{bid}", headers=basliklar, json=yeni)
    izinli = token_durumu == "gecerli" or basic == "dogru"
    _, kayitli = _guncel(kayit, bid)
    if izinli:
        assert r.status_code == 200, f"İzinli kural reddedildi: HTTP {r.status_code}"
        assert kayitli["firstname"] == yeni["firstname"], "HTTP 200 döndü ama kayıt güncellenmedi"
    else:
        assert not 200 <= r.status_code < 300, f"Yetkisiz kural kabul edildi: HTTP {r.status_code}"
        assert kayitli["firstname"] == eski["firstname"], "İstek reddedildi ama kayıt yine de değişti"


# =================================================================== DURUM GEÇİŞ
@pytest.mark.tc(id="TC-68", endpoint="POST, GET, PUT, PATCH, DELETE /booking", ozellik="Yaşam döngüsü: geçerli geçiş yolu",
                kaynak="DOKUMAN", belgeli=True, teknik="Durum geçiş",
                beklenen="Yok -POST-> Var -PUT-> Var -PATCH-> Var -DELETE-> Silinmiş. Her geçişte belgelenen başarı "
                         "kodu (POST/PUT/PATCH 200, DELETE 201) ve her geçişten sonra bağımsız GET kaydın yeni durumunu "
                         "göstermeli (silindikten sonra 404)")
def test_yasam_dongusu(kayit, auth_headers):
    ilk = ornek_rezervasyon()
    r = _istek(kayit, "POST", "/booking", "1) Yok -> Var (POST)", headers=JSON_BASLIK, json=ilk)
    bid = _olusan_id(r) if r.status_code == 200 else None
    temizlige_ekle(bid)
    assert bid is not None, f"POST başarısız: HTTP {r.status_code}"
    kod, k = _guncel(kayit, bid)
    assert kod == 200 and k["firstname"] == ilk["firstname"], "Var durumunda GET kaydı göstermedi"

    tam = ornek_rezervasyon(firstname=benzersiz("Put"))
    r = _istek(kayit, "PUT", f"/booking/{bid}", "2) Var -> Var (PUT)", headers={**JSON_BASLIK, **auth_headers}, json=tam)
    assert r.status_code == 200, f"PUT HTTP {r.status_code}"
    assert _guncel(kayit, bid)[1]["firstname"] == tam["firstname"], "PUT sonrası GET eski değeri gösterdi"

    kismi = {"lastname": benzersiz("Patch")}
    r = _istek(kayit, "PATCH", f"/booking/{bid}", "3) Var -> Var (PATCH)", headers={**JSON_BASLIK, **auth_headers}, json=kismi)
    assert r.status_code == 200, f"PATCH HTTP {r.status_code}"
    son = _guncel(kayit, bid)[1]
    assert (son["firstname"], son["lastname"]) == (tam["firstname"], kismi["lastname"]), f"PATCH sonrası kayıt: {son}"

    r = _istek(kayit, "DELETE", f"/booking/{bid}", "4) Var -> Silinmiş (DELETE)", headers=auth_headers)
    assert r.status_code == 201, f"DELETE HTTP {r.status_code} (doküman 201 Created gösteriyor)"
    silindi_olarak_isaretle(bid)
    assert _guncel(kayit, bid)[0] == 404, "Silinmiş durumda GET hâlâ kaydı döndürüyor"


DURUM_TABLOSU = [
    # (başlangıç durumu, olay, beklenen kod aralığı, olaydan sonraki durum)
    pytest.param("Var", "GET", (200, 200), "Var", id="Var-GET"),
    pytest.param("Var", "PUT", (200, 200), "Var", id="Var-PUT"),
    pytest.param("Var", "PATCH", (200, 200), "Var", id="Var-PATCH"),
    pytest.param("Var", "DELETE", (200, 299), "Silinmis", id="Var-DELETE"),
    pytest.param("Silinmis", "GET", (404, 404), "Silinmis", id="Silinmis-GET"),
    pytest.param("Silinmis", "PUT", (404, 404), "Silinmis", id="Silinmis-PUT"),
    pytest.param("Silinmis", "PATCH", (404, 404), "Silinmis", id="Silinmis-PATCH"),
    pytest.param("Silinmis", "DELETE", (404, 404), "Silinmis", id="Silinmis-DELETE"),
]


@pytest.mark.tc(id="TC-69", endpoint="GET, PUT, PATCH, DELETE /booking/:id", ozellik="Durum geçiş tablosu (2 durum × 4 olay)",
                kaynak="KALITE", belgeli=False, teknik="Durum geçiş",
                beklenen="Var durumunda GET/PUT/PATCH 200 ve kayıt Var kalır, DELETE 2xx ve kayıt Silinmiş olur. "
                         "Silinmiş durumda her olay 404 döner (GET gibi) ve kayıt geri gelmez. Doküman Silinmiş durumdaki "
                         "davranışı tanımlamıyor (B-D12)")
@pytest.mark.parametrize("durum, olay, kod_araligi, sonraki", DURUM_TABLOSU)
def test_durum_gecis_tablosu(kayit, yeni_rezervasyon, auth_headers, durum, olay, kod_araligi, sonraki):
    bid, _ = yeni_rezervasyon
    if durum == "Silinmis":
        r = _istek(kayit, "DELETE", f"/booking/{bid}", "hazırlık: kaydı Silinmiş durumuna getirme", headers=auth_headers)
        if not 200 <= r.status_code < 300:
            pytest.fail(f"Hazırlık başarısız: kayıt silinemedi (HTTP {r.status_code})", pytrace=False)
        silindi_olarak_isaretle(bid)
    basliklar = {**JSON_BASLIK, **auth_headers}
    govde = {"PUT": ornek_rezervasyon(), "PATCH": {"firstname": benzersiz("Durum")}}.get(olay)
    r = _istek(kayit, olay, f"/booking/{bid}", f"olay: {olay} ({durum} durumunda)", headers=basliklar, json=govde)
    if olay == "DELETE" and durum == "Var":
        silindi_olarak_isaretle(bid)
    alt, ust = kod_araligi
    sonraki_get = _guncel(kayit, bid)[0]
    gercek_durum = "Var" if sonraki_get == 200 else "Silinmis" if sonraki_get == 404 else f"bilinmiyor({sonraki_get})"
    hatalar = []
    if not alt <= r.status_code <= ust:
        hatalar.append(f"{durum} durumunda {olay}: HTTP {r.status_code} (beklenen {alt if alt == ust else f'{alt}-{ust}'})")
    if gercek_durum != sonraki:
        hatalar.append(f"olaydan sonraki durum {gercek_durum} (beklenen {sonraki})")
    assert not hatalar, "; ".join(hatalar)


@pytest.mark.tc(id="TC-70", endpoint="POST, DELETE /booking", ozellik="Silinmiş durum kalıcıdır: ID yeniden kullanılmaz",
                kaynak="KALITE", belgeli=False, teknik="Durum geçiş",
                beklenen="Silinen kaydın ID'si yeni bir kayda verilmez (Silinmiş → Var geçişi yoktur): sonraki POST farklı "
                         "bir ID alır ve silinen ID'ye GET 404 dönmeye devam eder")
def test_silinen_id_yeniden_kullanilmaz(kayit, auth_headers):
    bid1, _ = rezervasyon_olustur(kayit=kayit)
    r = _istek(kayit, "DELETE", f"/booking/{bid1}", "kaydı silme", headers=auth_headers)
    assert 200 <= r.status_code < 300, f"DELETE HTTP {r.status_code}"
    silindi_olarak_isaretle(bid1)
    bid2, _ = rezervasyon_olustur(kayit=kayit)
    assert bid2 != bid1, f"Silinen ID ({bid1}) yeni kayda verildi"
    assert _guncel(kayit, bid1)[0] == 404, f"Silinen ID {bid1} yeniden okunabiliyor"


# =================================================================== BEYAZ KUTU
@pytest.mark.tc(id="TC-71", endpoint="Tanımsız yollar", ozellik="Bilinmeyen yol (app.js 404 dalı)",
                kaynak="KALITE", belgeli=False, teknik="Beyaz kutu (dal kapsama)",
                beklenen="app.js'teki 'catch 404' ara katmanı: tanımlı olmayan yol HTTP 404 döner. Kapsama ölçümünde "
                         "bu dal mevcut 136 senaryoda hiç çalışmamıştı (app.js satır 22-24)")
@pytest.mark.parametrize("yontem, yol", [
    pytest.param("GET", "/olmayan-yol", id="GET_olmayan_yol"),
    pytest.param("POST", "/bookings", id="POST_yanlis_yazilmis_yol"),
])
def test_bilinmeyen_yol(kayit, yontem, yol):
    r = _istek(kayit, yontem, yol, json={} if yontem == "POST" else None)
    assert r.status_code == 404, f"HTTP {r.status_code}"


@pytest.mark.tc(id="TC-72", endpoint="PUT /booking/:id", ozellik="Basic şema adının büyük/küçük harfi",
                kaynak="KALITE", belgeli=False, teknik="Beyaz kutu (kod incelemesi)",
                beklenen="RFC 9110 §11.1: kimlik doğrulama şeması büyük/küçük harfe duyarsızdır ('basic' = 'Basic'). "
                         "Kod başlığı tam metin olarak karşılaştırıyor (routes/index.js: authorization == 'Basic ...'); "
                         "aynı kimlik bilgisiyle HTTP 200 beklenir")
@pytest.mark.parametrize("sema", ["basic", "BASIC"])
def test_basic_sema_buyuk_kucuk_harf(kayit, yeni_rezervasyon, sema):
    bid, _ = yeni_rezervasyon
    yetki = BASIC_AUTH.replace("Basic", sema, 1)
    r = _istek(kayit, "PUT", f"/booking/{bid}", headers={**JSON_BASLIK, "Authorization": yetki},
               json=ornek_rezervasyon())
    assert r.status_code == 200, f"Authorization: {sema} <kimlik> -> HTTP {r.status_code}"


@pytest.mark.tc(id="TC-73", endpoint="POST /booking", ozellik="POST yanıt formatı dalları (parser.bookingWithId)",
                kaynak="KALITE", belgeli=False, teknik="Beyaz kutu (dal kapsama)",
                beklenen="parser.js'teki bookingWithId switch'inin mevcut testlerin çalıştırmadığı iki dalı: '*/*' için "
                         "HTTP 200 ve JSON gövde; 'application/x-www-form-urlencoded' için ya HTTP 200 ve bookingid içeren "
                         "URL-encoded gövde ya da 406. Hata mesajı 200 ile dönmemeli")
@pytest.mark.parametrize("accept", ["*/*", "application/x-www-form-urlencoded"], ids=["her_tur", "urlencoded"])
def test_post_yanit_dallari(kayit, accept):
    govde = ornek_rezervasyon()
    r = _istek(kayit, "POST", "/booking", headers={"Content-Type": "application/json", "Accept": accept}, json=govde)
    temizlige_ekle(_olusan_id(r))
    for bid in _soyada_gore_idler(kayit, govde["lastname"]):
        temizlige_ekle(bid)
    if accept == "*/*":
        assert r.status_code == 200, f"HTTP {r.status_code}"
        veri = json_veya_none(r)
        assert isinstance(veri, dict) and "bookingid" in veri, f"JSON gövde beklenirken: {r.text[:80]!r}"
    else:
        if r.status_code == 406:
            return
        alanlar = urlencoded_alanlari(r.text) if r.status_code == 200 else {}
        assert r.status_code == 200 and "bookingid" in alanlar, \
            f"HTTP {r.status_code}, gövde {r.text[:80]!r} (URL-encoded yanıt üretilemedi)"


@pytest.mark.tc(id="TC-74", endpoint="GET, PUT, PATCH /booking/:id", ozellik="Accept: */* dalı (parser.booking)",
                kaynak="HTTP", belgeli=False, teknik="Beyaz kutu (dal kapsama)",
                beklenen="Accept: */* 'her tür kabul' anlamına gelir (RFC 9110 §12.5.1). parser.js'teki '*/*' dalı: HTTP "
                         "200 ve geçerli JSON rezervasyon. Kapsama ölçümünde bu dal hiç çalışmamıştı (parser.js satır 44)")
@pytest.mark.parametrize("yontem", ["GET", "PUT", "PATCH"])
def test_her_tur_accept(kayit, yeni_rezervasyon, auth_headers, yontem):
    bid, _ = yeni_rezervasyon
    govde = {"PUT": ornek_rezervasyon(), "PATCH": {"firstname": benzersiz("Her")}}.get(yontem)
    r = _istek(kayit, yontem, f"/booking/{bid}", headers={**auth_headers, "Accept": "*/*"}, json=govde)
    assert r.status_code == 200, f"HTTP {r.status_code}"
    hatalar = rezervasyonu_dogrula(json_govde(r), additionalneeds_zorunlu=False)
    assert not hatalar, "; ".join(hatalar)


def _desteklenmeyen_accept_istegi(kayit, yontem, bid, auth_headers, govde):
    basliklar = {**auth_headers, "Accept": "text/html"}
    yol = "/booking" if yontem == "POST" else f"/booking/{bid}"
    return _istek(kayit, yontem, yol, f"{yontem}, Accept: text/html", headers=basliklar, json=govde)


@pytest.mark.tc(id="TC-75", endpoint="POST, PUT, PATCH /booking", ozellik="Desteklenmeyen Accept dalı: yazma işlemleri",
                kaynak="KALITE", belgeli=False, teknik="Beyaz kutu (dal kapsama)",
                beklenen="TC-14 ile aynı beklenti (RFC 9110 §12.5.1): 406 ya da desteklenen formatta 200. Kodda bu dal "
                         "POST/PUT'ta 418, PATCH'te 500 döndürüyor (routes/index.js satır 312, 446, 571)")
@pytest.mark.parametrize("yontem", ["POST", "PUT", "PATCH"])
def test_desteklenmeyen_accept_yazma(kayit, yeni_rezervasyon, auth_headers, yontem):
    bid, _ = yeni_rezervasyon
    govde = ornek_rezervasyon() if yontem in ("POST", "PUT") else {"firstname": benzersiz("Accept")}
    r = _desteklenmeyen_accept_istegi(kayit, yontem, bid, auth_headers, govde)
    if yontem == "POST":
        for x in _soyada_gore_idler(kayit, govde["lastname"]):
            temizlige_ekle(x)
    uygun = r.status_code == 406 or (r.status_code == 200 and icerik_turu(r) in DESTEKLENEN_TURLER)
    assert uygun, f"{yontem}: HTTP {r.status_code}, Content-Type {r.headers.get('Content-Type')!r}"


@pytest.mark.tc(id="TC-76", endpoint="POST, PUT, PATCH /booking", ozellik="Hata dönen istekte yan etki olmaması",
                kaynak="KALITE", belgeli=False, teknik="Beyaz kutu (kod incelemesi)",
                beklenen="Kodda kayıt önce oluşturuluyor/güncelleniyor, yanıt formatı sonra kontrol ediliyor. Bir istek "
                         "hata koduyla (2xx dışı) reddedildiyse sunucudaki veri değişmemeli: POST kayıt oluşturmamalı, "
                         "PUT/PATCH kaydı güncellememeli")
@pytest.mark.parametrize("yontem", ["POST", "PUT", "PATCH"])
def test_hatada_yan_etki_yok(kayit, yeni_rezervasyon, auth_headers, yontem):
    bid, eski = yeni_rezervasyon
    if yontem == "POST":
        govde = ornek_rezervasyon()
        once = _soyada_gore_idler(kayit, govde["lastname"])
    else:
        govde = ornek_rezervasyon(firstname=benzersiz("YanEtki")) if yontem == "PUT" else {"firstname": benzersiz("YanEtki")}
    r = _desteklenmeyen_accept_istegi(kayit, yontem, bid, auth_headers, govde)
    if 200 <= r.status_code < 300:
        pytest.skip(f"İstek reddedilmedi (HTTP {r.status_code}); yan etki kontrolü bu koşulda uygulanamaz")
    if yontem == "POST":
        sonra = _soyada_gore_idler(kayit, govde["lastname"])
        for x in sonra:
            temizlige_ekle(x)
        assert sonra == once, f"HTTP {r.status_code} döndü ama yeni kayıt oluşturuldu: {sorted(sonra - once)}"
    else:
        _, kayitli = _guncel(kayit, bid)
        assert kayitli["firstname"] == eski["firstname"], \
            f"HTTP {r.status_code} döndü ama kayıt güncellendi: firstname {eski['firstname']!r} -> {kayitli['firstname']!r}"
