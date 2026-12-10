"""Postman koleksiyonunu Newman ile çalıştırır ve sonuçları MASKELENMİŞ olarak kaydeder.

Kullanım (Grup21_Proje_Kodlari klasöründe):
    python postman/newman_calistir.py              # önbellekte yoksa Newman 6.2.3 indirilir
    python postman/newman_calistir.py --offline    # yalnızca npm önbelleği (internet gerekmez)
    python postman/newman_calistir.py --base-url https://restful-booker.herokuapp.com

Newman'ın ham JSON çıktısında token, Cookie ve Authorization değerleri açık yazılır. Bu betik ham çıktıyı
geçici bir klasöre yazar, maskeler, sonuclar/newman_calistirma_<zaman>/ altına kaydeder ve ham dosyayı siler.
Yalnızca Python standart kütüphanesini kullanır.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

NEWMAN = "newman@6.2.3"
PROJE = Path(__file__).resolve().parent.parent
KOLEKSIYON = PROJE / "postman" / "Restful-Booker_Dokumantasyon_Testi.postman_collection.json"
GIZLI_ANAHTARLAR = {"token", "password", "authorization", "cookie", "set-cookie"}

DESENLER = [
    (re.compile(r"(Basic\s+)[A-Za-z0-9+/=]{8,}"), r"\1***"),
    (re.compile(r"(token=)[^;&\s\"']+"), r"\1***"),
    (re.compile(r'("(?:token|password)"\s*:\s*")[^"]*(")'), r"\1***\2"),
    (re.compile(r"(password=)[^&\s\"']+"), r"\1***"),
]


def metni_maskele(metin, gizli_degerler):
    for desen, yerine in DESENLER:
        metin = desen.sub(yerine, metin)
    for deger in gizli_degerler:
        metin = metin.replace(deger, "***")
    return metin


def gizli_degerleri_bul(veri, bulunan):
    """Koleksiyon/ortam değişkenlerindeki token ve parola değerlerini toplar (her yerde maskelenmeleri için)."""
    if isinstance(veri, dict):
        if str(veri.get("key", "")).lower() in {"token", "password"} and isinstance(veri.get("value"), str) \
                and len(veri["value"]) >= 6:
            bulunan.add(veri["value"])
        for v in veri.values():
            gizli_degerleri_bul(v, bulunan)
    elif isinstance(veri, list):
        for v in veri:
            gizli_degerleri_bul(v, bulunan)
    return bulunan


def maskele(veri, gizli):
    """JSON yapısını dolaşır: gizli başlık/değişken değerlerini ve metin içindeki kimlik bilgilerini maskeler.
    Yanıt gövdeleri (Buffer) okunabilir metne çevrilir; kanıt korunur."""
    if isinstance(veri, dict):
        if veri.get("type") == "Buffer" and isinstance(veri.get("data"), list):
            metin = bytes(veri["data"]).decode("utf-8", "replace")
            return {"type": "metin (maskelendi)", "data": metni_maskele(metin, gizli)}
        if str(veri.get("key", "")).lower() in GIZLI_ANAHTARLAR and isinstance(veri.get("value"), str):
            return {**{k: maskele(v, gizli) for k, v in veri.items() if k != "value"}, "value": "***"}
        return {k: maskele(v, gizli) for k, v in veri.items()}
    if isinstance(veri, list):
        return [maskele(v, gizli) for v in veri]
    if isinstance(veri, str):
        return metni_maskele(veri, gizli)
    return veri


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--offline", action="store_true", help="Newman'ı yalnızca npm önbelleğinden çalıştır")
    ap.add_argument("--base-url", help="Koleksiyondaki baseUrl yerine kullanılacak adres")
    arg = ap.parse_args()

    zaman = datetime.now().strftime("%Y%m%d-%H%M%S")
    hedef = PROJE / "sonuclar" / f"newman_calistirma_{zaman}"
    hedef.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as gecici:
        ham = Path(gecici) / "ham.json"
        # Windows'ta npx'in dosyası "npx.cmd"dir; shutil.which iki sistemde de doğru dosyayı bulur.
        npx = shutil.which("npx")
        if npx is None:
            sys.exit("npx bulunamadı. Node.js kurulu olmalı (https://nodejs.org).")
        komut = [npx, "--yes"] + (["--offline"] if arg.offline else []) + [
            NEWMAN, "run", str(KOLEKSIYON), "--reporters", "cli,json", "--reporter-json-export", str(ham),
            "--color", "off"]
        if arg.base_url:
            komut += ["--env-var", f"baseUrl={arg.base_url}"]
        print("Komut:", " ".join(komut), flush=True)
        islem = subprocess.run(komut, cwd=PROJE, capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
        if not ham.exists():
            sys.stdout.write(islem.stdout + islem.stderr)
            print("Newman JSON çıktısı üretilmedi; ham çıktı yukarıda.", file=sys.stderr)
            return islem.returncode or 1
        veri = json.loads(ham.read_text(encoding="utf-8"))
    # with bloğu bitince ham (maskelenmemiş) dosya geçici klasörle birlikte silinir

    gizli = gizli_degerleri_bul(veri, set())
    maskeli = maskele(veri, gizli)
    terminal = metni_maskele(islem.stdout + islem.stderr, gizli)
    (hedef / "newman_sonuc.json").write_text(json.dumps(maskeli, ensure_ascii=False, indent=1), encoding="utf-8")
    (hedef / "newman_terminal_ciktisi.txt").write_text(terminal, encoding="utf-8")
    sys.stdout.write(terminal)

    run = maskeli["run"]
    ozet = {
        "zaman": zaman,
        "komut": " ".join(komut).replace(str(PROJE) + os.sep, "").replace(str(ham), "<geçici dosya; maskelendikten sonra silindi>"),
        "newman": NEWMAN,
        "baseUrl": arg.base_url or "koleksiyon varsayılanı",
        "istek_sayisi": run["stats"]["requests"]["total"],
        "assertion_toplam": run["stats"]["assertions"]["total"],
        "assertion_basarisiz": run["stats"]["assertions"]["failed"],
        "atlanan_assertion": sum(1 for e in run["executions"] for a in e.get("assertions", []) if a.get("skipped")),
        "not": "Newman 'assertion' sayar; pytest 'senaryo' sayar. İki sayı doğrudan karşılaştırılmaz.",
    }
    (hedef / "calistirma_bilgisi.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")

    # Son kontrol: kaydedilen dosyalarda bilinen gizli değer kaldı mı?
    sizinti = [d.name for d in hedef.iterdir()
               if any(g in d.read_text(encoding="utf-8") for g in gizli | {"YWRtaW46cGFzc3dvcmQxMjM=", "password123"})]
    print(f"\nSonuçlar: {hedef}")
    print("Maskeleme kontrolü:", "TEMİZ" if not sizinti else f"SIZINTI VAR: {sizinti}")
    return islem.returncode


if __name__ == "__main__":
    sys.exit(main())
