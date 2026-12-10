"""Ping (HealthCheck) ve Auth (CreateToken).

Doküman: dokumantasyon/API_DOKUMANTASYONU.md -> HealthCheck, CreateToken
Kimlik doğrulama yalnızca durum koduna bakılarak değerlendirilmez. Token'ın üretilip
üretilmediği (TC-02, TC-03, TC-04) ile hangi durum kodunun döndüğü (TC-38) ayrı
senaryolardır, çünkü beklentilerin kaynakları farklıdır.
"""
import pytest
import requests

from conftest import BASE_URL, KULLANICI, ZAMAN_ASIMI, icerik_turu, json_govde, json_veya_none


def _auth(kayit, govde):
    return kayit.yanit(requests.post(f"{BASE_URL}/auth", json=govde, timeout=ZAMAN_ASIMI))


def _token_var_mi(r):
    veri = json_veya_none(r)
    return isinstance(veri, dict) and "token" in veri


@pytest.mark.tc(id="TC-01", endpoint="GET /ping", ozellik="Sağlık kontrolü",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif",
                beklenen="HTTP 201 (dokümandaki örnek yanıt 'HTTP/1.1 201 Created'). "
                         "Aynı bölümün başlığı 'Success 200' diyor; bu çelişki statik bulgu S-01")
def test_ping_201_doner(kayit):
    r = kayit.yanit(requests.get(f"{BASE_URL}/ping", timeout=ZAMAN_ASIMI))
    assert r.status_code == 201


@pytest.mark.tc(id="TC-02", endpoint="POST /auth", ozellik="Geçerli kimlik bilgisiyle token alma",
                kaynak="DOKUMAN", belgeli=True, teknik="Pozitif, yanıt yapısı",
                beklenen="[DOKÜMAN] HTTP 200 ve gövdede boş olmayan String 'token' alanı (Success 200: token {String}). "
                         "[ÇIKARIM] Yanıt örneği JSON olduğundan Content-Type application/json")
def test_auth_gecerli_kimlik_token_doner(kayit):
    r = _auth(kayit, KULLANICI)
    assert r.status_code == 200
    assert icerik_turu(r) == "application/json", f"Content-Type: {r.headers.get('Content-Type')!r}"
    token = json_govde(r).get("token")
    assert isinstance(token, str) and token.strip(), f"token alanı boş veya String değil: {token!r}"


@pytest.mark.tc(id="TC-03", endpoint="POST /auth", ozellik="Geçersiz kimlik bilgisiyle token üretilmemesi",
                kaynak="CIKARIM", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (geçersiz sınıflar)",
                beklenen="Yanıtta 'token' alanı OLMAMALI. Doküman token'ı yalnızca geçerli kimlik bilgisi için "
                         "tanımlıyor; hatalı girişte ne döneceği belgelenmemiş")
@pytest.mark.parametrize("govde", [
    pytest.param({"username": "admin", "password": "yanlis"}, id="yanlis_sifre"),
    pytest.param({"username": "yanlis", "password": "password123"}, id="yanlis_kullanici"),
    pytest.param({"username": "", "password": ""}, id="bos_degerler"),
    pytest.param({"username": "admin", "password": 123}, id="sifre_string_degil"),
])
def test_auth_gecersiz_kimlik_token_uretmez(kayit, govde):
    r = _auth(kayit, govde)
    assert not _token_var_mi(r), "Geçersiz kimlik bilgisiyle token üretildi"


@pytest.mark.tc(id="TC-04", endpoint="POST /auth", ozellik="Eksik alanla token üretilmemesi",
                kaynak="CIKARIM", belgeli=False, teknik="Negatif, eşdeğerlik bölümleme (eksik alan)",
                beklenen="Yanıtta 'token' alanı OLMAMALI (username ve password dokümanda zorunlu)")
@pytest.mark.parametrize("govde", [
    pytest.param({}, id="bos_govde"),
    pytest.param({"password": "password123"}, id="username_yok"),
    pytest.param({"username": "admin"}, id="password_yok"),
])
def test_auth_eksik_alan_token_uretmez(kayit, govde):
    r = _auth(kayit, govde)
    assert not _token_var_mi(r), "Eksik alanla token üretildi"


@pytest.mark.tc(id="TC-38", endpoint="POST /auth", ozellik="Başarısız kimlik doğrulamanın durum kodu",
                kaynak="KALITE", belgeli=False, teknik="Negatif",
                beklenen="4xx istemci hatası. Hangi kodun döneceği dokümanda yok. RFC 9110'a göre 2xx 'istek kabul "
                         "edildi' demektir. 401 özellikle beklenmiyor, çünkü 401 WWW-Authenticate başlığı gerektirir")
@pytest.mark.parametrize("govde", [
    pytest.param({"username": "admin", "password": "yanlis"}, id="yanlis_sifre"),
    pytest.param({}, id="bos_govde"),
])
def test_auth_basarisiz_giris_4xx(kayit, govde):
    r = _auth(kayit, govde)
    assert 400 <= r.status_code < 500, f"Başarısız kimlik doğrulama HTTP {r.status_code} döndü: {r.text[:100]!r}"
