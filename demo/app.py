"""Demo Test Paneli – arka yüz (Flask).

Tarayıcı (demo/static/)  ──HTTP──>  bu sunucu  ──pytest──>  yerel Restful-Booker API

Panel yeni test yazmaz. Mevcut pytest testlerini tek tek çalıştırır ve tests/conftest.py'nin
zaten ürettiği sonucu ve HTTP kanıtını (maskelenmiş istek/yanıt) tarayıcıya verir.

Çalıştırma (proje kök klasöründe, sanal ortam etkinken; API ayrı bir terminalde açık olmalı):
    python demo/app.py
Sonra tarayıcıda: http://localhost:5000

Uç noktalar:
    GET  /api/durum      -> {"api_calisiyor": true, "base_url": "http://localhost:3001"}
    GET  /api/testler    -> test listesi (rapordaki 136 senaryo + "ek" etiketli sunum testleri)
    POST /api/calistir   -> gövde {"test_id": "TC-07/esit"}; testi çalıştırır, sonucu ve kanıtı döndürür

Hatalar 500 yerine açıklamalı JSON döner: {"hata": "<kod>", "mesaj": "<açıklama>"}.
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import requests
from flask import Flask, jsonify, request, send_from_directory

DEMO_KLASORU = Path(__file__).resolve().parent
PROJE_KLASORU = DEMO_KLASORU.parent
STATIK_KLASOR = DEMO_KLASORU / "static"
REFERANS_SONUCLAR = PROJE_KLASORU / "sonuclar" / "calistirma_20261125-175410" / "sonuclar.json"
TEST_DAGILIMI = DEMO_KLASORU / "test_dagilimi.json"

BASE_URL = os.environ.get("RB_BASE_URL", "http://localhost:3001").rstrip("/")
PING_ZAMAN_ASIMI = 3      # saniye
PYTEST_ZAMAN_ASIMI = 120  # saniye; tek bir senaryo normalde 1 saniyenin altında biter
LISTE_ALANLARI = ("test_id", "endpoint", "ozellik", "teknik", "beklenti_kaynagi", "beklenen")
# pytest.ini varsayılan olarak ek testleri atlar (-m "not ek"). Bu seçim her ikisini de kapsar;
# tek bir test yolu verildiği için başka test çalışmaz.
MARKER_SECIMI = "ek or not ek"
SONUC_SATIRI = "Sonuç dosyaları (JSON/CSV/HTML):"  # tests/conftest.py -> pytest_terminal_summary

app = Flask(__name__, static_folder=None)
app.json.ensure_ascii = False  # Türkçe karakterler ü gibi kaçış kodu olmadan görünsün
_calistirma_kilidi = threading.Lock()  # aynı anda yalnızca bir test çalışır
_test_listesi = None                   # ilk istekte bir kez oluşturulur


def hata(kod, mesaj, http_kodu):
    return jsonify({"hata": kod, "mesaj": mesaj}), http_kodu


def api_calisiyor_mu():
    try:
        requests.get(f"{BASE_URL}/ping", timeout=PING_ZAMAN_ASIMI)
        return True
    except requests.RequestException:
        return False


def _cocuk_ortami(ek_yol=None):
    """Alt süreç (pytest) için ortam: Windows'ta Türkçe karakterler bozulmasın diye UTF-8."""
    ortam = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "RB_BASE_URL": BASE_URL}
    if ek_yol:
        ortam["PYTHONPATH"] = os.pathsep.join(filter(None, [str(ek_yol), os.environ.get("PYTHONPATH")]))
    return ortam


def _ek_testleri_topla():
    """Ek testlerin (ve referans dosyada olmayan diğer testlerin) bilgisini pytest'in toplama
    adımından alır. Testler çalıştırılmaz; API'nin açık olması gerekmez."""
    with tempfile.TemporaryDirectory() as gecici:
        cikti = Path(gecici) / "testler.json"
        komut = [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider",
                 "-m", MARKER_SECIMI, "-p", "toplayici", f"--demo-cikti={cikti}"]
        sonuc = subprocess.run(komut, cwd=PROJE_KLASORU, env=_cocuk_ortami(DEMO_KLASORU),
                               capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=PYTEST_ZAMAN_ASIMI)
        if not cikti.exists():
            raise RuntimeError("pytest test toplama başarısız:\n" + (sonuc.stdout + sonuc.stderr)[-1500:])
        return json.loads(cikti.read_text(encoding="utf-8"))


def test_listesi():
    """Rapordaki 136 senaryo referans sonuç dosyasından, ek testler pytest toplamasından okunur.
    Her teste demo/test_dagilimi.json'dan sorumlu, bulgu ve ek bilgisi eklenir."""
    global _test_listesi
    if _test_listesi is not None:
        return _test_listesi

    referans = json.loads(REFERANS_SONUCLAR.read_text(encoding="utf-8"))["testler"]
    dagilim = json.loads(TEST_DAGILIMI.read_text(encoding="utf-8"))

    liste = []
    for t in referans:
        liste.append({**{a: t[a] for a in LISTE_ALANLARI},
                      "test_fonksiyonu": t["test_fonksiyonu"], "ek": False})
    bilinen = {t["test_id"] for t in liste}
    for t in _ek_testleri_topla():
        if t["test_id"] not in bilinen:
            liste.append(t)

    for t in liste:
        d = dagilim.get(t["test_id"], {})
        t["sorumlu"] = d.get("sorumlu", "")
        t["bulgu"] = d.get("bulgu", "")
        t["ek"] = bool(d.get("ek", t["ek"]))

    _test_listesi = liste
    return liste


def _sonuc_dosyasi(cikti):
    """pytest çıktısındaki 'Sonuç dosyaları: <klasör>' satırından bu çalıştırmanın klasörünü bulur.
    Satır yoksa en son değişen calistirma_* klasörüne bakılır."""
    for satir in reversed(cikti.splitlines()):
        if SONUC_SATIRI in satir:
            dosya = Path(satir.split(SONUC_SATIRI, 1)[1].strip()) / "sonuclar.json"
            if dosya.exists():
                return dosya
    adaylar = sorted((PROJE_KLASORU / "sonuclar").glob("calistirma_*/sonuclar.json"),
                     key=lambda p: p.stat().st_mtime, reverse=True)
    return adaylar[0] if adaylar else None


# ---------------------------------------------------------------- uç noktalar

@app.get("/api/durum")
def durum():
    return jsonify({"api_calisiyor": api_calisiyor_mu(), "base_url": BASE_URL})


@app.get("/api/testler")
def testler():
    try:
        liste = test_listesi()
    except Exception as e:  # dosya eksik, pytest toplama hatası vb.
        return hata("TEST_LISTESI_OKUNAMADI", f"Test listesi oluşturulamadı: {e}", 500)
    return jsonify([{k: v for k, v in t.items() if k != "test_fonksiyonu"} for t in liste])


@app.post("/api/calistir")
def calistir():
    govde = request.get_json(silent=True) or {}
    test_id = str(govde.get("test_id", "")).strip()
    if not test_id:
        return hata("TEST_ID_EKSIK", 'İstek gövdesinde test_id yok. Örnek: {"test_id": "TC-07/esit"}', 400)

    try:
        bilgi = next((t for t in test_listesi() if t["test_id"] == test_id), None)
    except Exception as e:
        return hata("TEST_LISTESI_OKUNAMADI", f"Test listesi oluşturulamadı: {e}", 500)
    if bilgi is None:
        return hata("TEST_BULUNAMADI", f"'{test_id}' adında bir test yok. Liste için GET /api/testler.", 404)

    if not api_calisiyor_mu():
        return hata("API_KAPALI", f"Restful-Booker API'ye ulaşılamıyor ({BASE_URL}). "
                                  "Ayrı bir terminalde API'yi başlatın: cd restful-booker && npm start", 503)

    if not _calistirma_kilidi.acquire(blocking=False):
        return hata("MESGUL", "Şu anda başka bir test çalışıyor. Bitince tekrar deneyin.", 409)
    # Sonuç dosyası da kilit içinde okunur: art arda iki çalıştırma aynı saniyeye denk gelirse
    # conftest aynı klasör adını üretir ve ikincisi birincinin dosyasının üzerine yazar.
    try:
        komut = [sys.executable, "-m", "pytest", bilgi["test_fonksiyonu"], "-q",
                 "-p", "no:cacheprovider", "-m", MARKER_SECIMI]
        baslangic = time.perf_counter()
        try:
            sonuc = subprocess.run(komut, cwd=PROJE_KLASORU, env=_cocuk_ortami(),
                                   capture_output=True, text=True, encoding="utf-8", errors="replace",
                                   timeout=PYTEST_ZAMAN_ASIMI)
        except subprocess.TimeoutExpired:
            return hata("ZAMAN_ASIMI", f"Test {PYTEST_ZAMAN_ASIMI} saniyede bitmedi.", 504)
        sure_ms = round((time.perf_counter() - baslangic) * 1000)

        cikti = sonuc.stdout + sonuc.stderr
        dosya = _sonuc_dosyasi(cikti)
        kayit = None
        if dosya:
            kayit = next((t for t in json.loads(dosya.read_text(encoding="utf-8"))["testler"]
                          if t["test_id"] == test_id), None)
    finally:
        _calistirma_kilidi.release()

    if kayit is None:
        return hata("SONUC_OKUNAMADI", f"pytest çalıştı (çıkış kodu {sonuc.returncode}) ama bu testin "
                                       f"sonucu bulunamadı. pytest çıktısının sonu:\n{cikti[-1500:]}", 502)

    return jsonify({
        "test_id": test_id,
        "sonuc": kayit["sonuc"],
        "hata_kaynagi": kayit["hata_kaynagi"],
        "aciklama": kayit["aciklama"],
        "beklenen": kayit["beklenen"],
        "sure_ms": sure_ms,
        "kanit": kayit["kanit"],
        "notlar": kayit.get("notlar", []),
        "sonuc_klasoru": dosya.parent.name,
    })


# ---------------------------------------------------------------- ön yüz (demo/static/)

@app.get("/")
def ana_sayfa():
    if not (STATIK_KLASOR / "index.html").exists():
        return ("<p>Ön yüz (demo/static/index.html) henüz eklenmedi. Arka yüz çalışıyor: "
                "<a href='/api/durum'>/api/durum</a> · <a href='/api/testler'>/api/testler</a></p>")
    return send_from_directory(STATIK_KLASOR, "index.html")


@app.get("/<path:dosya>")
def statik(dosya):
    return send_from_directory(STATIK_KLASOR, dosya)


if __name__ == "__main__":
    print(f"Demo paneli: http://localhost:5000  (hedef API: {BASE_URL})")
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)
