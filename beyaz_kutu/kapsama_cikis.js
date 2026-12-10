// Kod kapsama ölçümü için yardımcı (API koduna dokunmaz).
//
// Node.js kapsama verisini yalnızca süreç "düzgün" kapanırken (process.exit) diske yazar.
// Ctrl+C ile kapatılan bir süreçte veri kaybolabilir. Bu dosya API ile birlikte
// `node -r` seçeneğiyle yüklenir ve kapanışı düzgün hale getirir:
//   - Ctrl+C (SIGINT) ve SIGTERM geldiğinde process.exit(0) çağırır.
//   - KAPSAMA_DUR_DOSYASI ortam değişkeni verilmişse, o dosya oluşturulduğunda
//     API'yi kapatır (betikle otomatik ölçüm için: beyaz_kutu/kapsama_olc.py).
'use strict';
const fs = require('fs');

function kapat() {
  console.log('[kapsama] API kapatılıyor, kapsama verisi yazılıyor...');
  process.exit(0);
}

process.on('SIGINT', kapat);
process.on('SIGTERM', kapat);

const durDosyasi = process.env.KAPSAMA_DUR_DOSYASI;
if (durDosyasi) {
  setInterval(() => {
    if (fs.existsSync(durDosyasi)) kapat();
  }, 300).unref();
}
