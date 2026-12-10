"""Demo paneli için pytest eklentisi: testleri ÇALIŞTIRMADAN toplar ve her senaryonun
@pytest.mark.tc bilgisini JSON olarak yazar.

Neden gerekli? Referans sonuç dosyası (sonuclar/calistirma_20261125-175410/sonuclar.json) yalnızca
rapordaki 136 senaryoyu içerir. Sunum için eklenen ek testlerin (TC-65…TC-76, "ek" marker'ı)
bilgisi orada yoktur; panel bu bilgiyi buradan alır.

Kullanım (demo/app.py bunu kendisi çağırır):
    python -m pytest --collect-only -q -m "ek or not ek" -p toplayici --demo-cikti=<dosya>
    (demo klasörü PYTHONPATH'e eklenmiş olmalı)
"""
import json


def pytest_addoption(parser):
    parser.addoption("--demo-cikti", default=None, help="Toplanan test bilgisinin yazılacağı JSON dosyası")


def pytest_collection_finish(session):
    hedef = session.config.getoption("--demo-cikti")
    if not hedef:
        return
    from conftest import KAYNAKLAR, _test_id  # tests/conftest.py; ID ve kaynak adları aynı kalsın

    testler = []
    for item in session.items:
        m = item.get_closest_marker("tc")
        if m is None:
            continue
        b = m.kwargs
        testler.append({
            "test_id": _test_id(item),
            "endpoint": b["endpoint"],
            "ozellik": b["ozellik"],
            "teknik": b["teknik"],
            "beklenti_kaynagi": KAYNAKLAR[b["kaynak"]],
            "beklenen": b["beklenen"],
            "test_fonksiyonu": item.nodeid,
            "ek": item.get_closest_marker("ek") is not None,
        })
    with open(hedef, "w", encoding="utf-8") as f:
        json.dump(testler, f, ensure_ascii=False, indent=1)
