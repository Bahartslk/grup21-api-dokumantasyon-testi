"""Beyaz kutu: pytest testlerinin Restful-Booker kodunun ne kadarını çalıştırdığını ölçer.

Ne yapar?
  1. Restful-Booker API'sini c8 kod kapsama aracıyla başlatır (API koduna dokunmaz).
  2. API hazır olunca pytest'i çalıştırır (verilen argümanlarla).
  3. API'yi düzgün kapatır; c8 kapsama raporunu üretir.

Kullanım (proje klasöründe, sanal ortam etkinken; 3001 portunda başka API çalışmamalı):
  python beyaz_kutu/kapsama_olc.py                 # rapordaki 136 senaryo
  python beyaz_kutu/kapsama_olc.py -m ek           # yalnızca ek testler (karar/durum/beyaz kutu)
  python beyaz_kutu/kapsama_olc.py -m "ek or not ek"   # hepsi

Restful-Booker klasörü varsayılan olarak ~/restful-booker'dır; değiştirmek için
RB_KLASOR ortam değişkeni kullanılır. c8 ilk çalıştırmada npx ile indirilir (internet gerekir).

Çıktı: sonuclar/kapsama_<tarih-saat>/index.html (tarayıcıda açılır: yeşil = çalışan satır,
kırmızı = hiç çalışmayan satır, sarı = dallarından biri hiç denenmemiş satır).
"""
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

PROJE = Path(__file__).resolve().parent.parent
RB = Path(os.environ.get("RB_KLASOR", Path.home() / "restful-booker")).resolve()
C8 = "c8@10.1.3"
PORT_URL = "http://localhost:3001/ping"


def api_hazir_mi():
    try:
        with urllib.request.urlopen(PORT_URL, timeout=1) as r:
            return r.status in (200, 201)
    except Exception:
        return False


def main():
    if not (RB / "bin" / "www").exists():
        sys.exit(f"Restful-Booker bulunamadı: {RB}  (RB_KLASOR ile doğru klasörü verin)")
    if api_hazir_mi():
        sys.exit("3001 portunda zaten bir API çalışıyor. Önce onu kapatın (Ctrl+C), sonra tekrar deneyin.")
    npx = shutil.which("npx")
    if not npx:
        sys.exit("npx bulunamadı. Node.js kurulu olmalı.")

    zaman = datetime.now().strftime("%Y%m%d-%H%M%S")
    rapor = PROJE / "sonuclar" / f"kapsama_{zaman}"
    dur = rapor.parent / f".kapsama_dur_{zaman}"
    ortam = dict(os.environ, SEED="true", KAPSAMA_DUR_DOSYASI=str(dur))

    komut = [npx, "--yes", C8,
             "--reporter=html", "--reporter=text", "--reporter=json-summary",
             f"--reports-dir={rapor}",
             "--include=routes/**", "--include=helpers/**", "--include=models/**", "--include=app.js",
             "node", "-r", str(PROJE / "beyaz_kutu" / "kapsama_cikis.js"), "./bin/www"]
    # API her isteği günlüğe yazar. Çıktı bir dosyaya yönlendirilir; boru (pipe) kullanılsaydı
    # ara bellek dolunca API donardı.
    rapor.mkdir(parents=True, exist_ok=True)
    gunluk_yolu = rapor / "api_gunlugu.txt"
    gunluk = open(gunluk_yolu, "w", encoding="utf-8")
    print(f"[kapsama] API c8 ile başlatılıyor ({RB}) ...")
    api = subprocess.Popen(komut, cwd=RB, env=ortam, stdout=gunluk, stderr=subprocess.STDOUT)

    for _ in range(240):
        if api_hazir_mi():
            break
        if api.poll() is not None:
            gunluk.close()
            print(gunluk_yolu.read_text(encoding="utf-8", errors="replace"))
            sys.exit("API başlatılamadı.")
        time.sleep(0.5)
    else:
        api.kill()
        sys.exit("API 120 saniyede açılmadı (c8 ilk çalıştırmada indiriliyor olabilir; tekrar deneyin).")

    print("[kapsama] API hazır. pytest çalışıyor ...")
    pytest_kodu = subprocess.call([sys.executable, "-m", "pytest", *sys.argv[1:]], cwd=PROJE)

    dur.parent.mkdir(parents=True, exist_ok=True)
    dur.write_text("dur")
    try:
        api.wait(timeout=120)
    finally:
        dur.unlink(missing_ok=True)
        gunluk.close()

    # c8'in metin tablosu günlüğün sonundadır
    satirlar = gunluk_yolu.read_text(encoding="utf-8", errors="replace").splitlines()
    bas = next((i for i, s in enumerate(satirlar) if s.startswith("-------")), None)
    if bas is not None:
        print("\n".join(satirlar[bas:]))
    print(f"\n[kapsama] pytest çıkış kodu: {pytest_kodu} (1 = bazı testler FAIL; bu projede beklenir)")
    print(f"[kapsama] HTML rapor: {rapor / 'index.html'}")


if __name__ == "__main__":
    main()
