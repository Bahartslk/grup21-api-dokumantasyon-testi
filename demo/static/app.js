/* Demo Test Paneli – ön yüz (#3)
 *
 * Ek kütüphane yok: düz JavaScript + fetch. Arka yüzle (demo/app.py) üç uç nokta üzerinden konuşur:
 *   GET  /api/durum     -> üst şeritteki API durumu
 *   GET  /api/testler   -> soldaki test listesi (136 rapor senaryosu + 49 ek senaryo)
 *   POST /api/calistir  -> seçilen testi çalıştırır; sonuç 3 sütunda gösterilir:
 *                          Dokümanda beklenen | API'de gerçekleşen | Sonuç
 *
 * Test seçili değilken sağ tarafta seçili sekmenin "bölüm özeti" görünür.
 * Sunucudan gelen metin hiçbir zaman innerHTML ile basılmaz (her şey textContent).
 */
"use strict";

// ------------------------------------------------------------------ sabitler

const KISILER = [
  { id: "bahar", ad: "Bahar", tam: "Bahar Toslak", konu: "Sağlık kontrolü, kimlik doğrulama ve sorgulama",
    rapor: { PASS: 22, FAIL: 12, SKIP: 0 }, ek: { PASS: 11, FAIL: 2, SKIP: 0 } },
  { id: "pinar", ad: "Pınar", tam: "Pınar Karadoğan", konu: "Rezervasyon oluşturma (POST)",
    rapor: { PASS: 18, FAIL: 20, SKIP: 2 }, ek: { PASS: 8, FAIL: 1, SKIP: 0 } },
  { id: "cem", ad: "Cem", tam: "Cem Söylemezoğlu", konu: "PUT ve DELETE",
    rapor: { PASS: 21, FAIL: 10, SKIP: 1 }, ek: { PASS: 17, FAIL: 3, SKIP: 0 } },
  { id: "saime", ad: "Saime", tam: "Saime Ayık", konu: "PATCH ve HTTP standardı",
    rapor: { PASS: 13, FAIL: 17, SKIP: 0 }, ek: { PASS: 1, FAIL: 6, SKIP: 0 } },
];
// Rapordaki referans sonuçlar (SUNUM_TEST_DAGILIMI.md); canlı sonuçla karşılaştırmak için
const PROJE_REFERANSI = { rapor: { PASS: 74, FAIL: 59, SKIP: 3 }, ek: { PASS: 37, FAIL: 12, SKIP: 0 } };

const SEKMELER = [
  { id: "tumu", ad: "Tümü" },
  ...KISILER,
  { id: "one-cikanlar", ad: "Öne çıkanlar" },
];

// Issue #3: sunumda hızlıca açılacak senaryolar (sırası korunur)
const ONE_CIKANLAR = [
  "TC-01", "TC-07/esit", "TC-08/bir_gun_once", "TC-20", "TC-31",
  "TC-50", "TC-37", "TC-41", "TC-48/PUT", "TC-34",
];

const KAYNAKLAR = [
  { anahtar: "doküman (doğrudan)", kisa: "Doküman", uzun: "Doğrudan doküman", sinif: "k-dokuman" },
  { anahtar: "dokümandan çıkarım", kisa: "Çıkarım", uzun: "Dokümandan çıkarım", sinif: "k-cikarim" },
  { anahtar: "http", kisa: "HTTP", uzun: "HTTP standardı", sinif: "k-http" },
  { anahtar: "kalite", kisa: "Kalite", uzun: "Kalite beklentisi", sinif: "k-kalite" },
];

// "teknik" alanı serbest metin; filtre için anahtar kelimeyle kategorilere ayrılır.
const TEKNIKLER = [
  { ad: "Pozitif test", eslesir: (t) => t.teknikKucuk.includes("pozitif") },
  { ad: "Negatif test", eslesir: (t) => t.teknikKucuk.includes("negatif") },
  { ad: "Eşdeğerlik bölümleme", eslesir: (t) => t.teknikKucuk.includes("eşdeğerlik") },
  { ad: "Sınır değer analizi", eslesir: (t) => t.teknikKucuk.includes("sınır değer") },
  { ad: "Yanıt şeması / yapısı", eslesir: (t) => /yanıt (şeması|yapısı)/.test(t.teknikKucuk) },
  { ad: "Header doğrulama", eslesir: (t) => t.teknikKucuk.includes("header") },
  { ad: "Doküman örneği doğrulama", eslesir: (t) => t.teknikKucuk.includes("doküman örneği") },
  { ad: "Yetkilendirme testi", eslesir: (t) => /yetki/.test(t.teknikKucuk + " " + t.ozellikKucuk) },
  { ad: "Karar tablosu", eslesir: (t) => t.teknikKucuk.includes("karar tablosu") },
  { ad: "Durum geçiş", eslesir: (t) => t.teknikKucuk.includes("durum geçiş") },
  { ad: "Beyaz kutu", eslesir: (t) => t.teknikKucuk.includes("beyaz kutu") },
];

const ENDPOINT_SIRASI = [
  "GET /ping", "POST /auth", "GET /booking", "GET /booking?firstname",
  "GET /booking?firstname&lastname", "GET /booking?checkin", "GET /booking?checkout",
  "GET /booking?checkin&checkout", "GET /booking/:id", "POST /booking",
  "PUT /booking/:id", "PATCH /booking/:id", "DELETE /booking/:id",
  "PUT|PATCH /booking/:id", "PUT|PATCH|DELETE /booking/:id",
];

// Kanıttaki adımlardan "asıl istek" olmayanlar: hazırlık ve sonradan yapılan kontroller
const YARDIMCI_ADIM = /^(hazırlık|işlem sonrası|sonraki get|etki kontrolü|silme sonrası)/i;

const DURUM_ARALIGI_MS = 5000;
const MESGUL_DENEME = 20;          // 409 MESGUL gelirse en fazla bu kadar dene
const MESGUL_BEKLEME_MS = 750;     // denemeler arası bekleme
const OLCEK_ANAHTARI = "grup21-panel-olcek";
const FILTRE_KIMLIKLERI = ["f-endpoint", "f-kaynak", "f-teknik", "f-grup", "f-bulgu"];

const IKON_CARPI = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="12" cy="12" r="9.5"/><path d="M9 9l6 6M15 9l-6 6"/></svg>';
const IKON_TIK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="M8 12.5l2.8 2.8L16.5 9.5"/></svg>';
const IKON_ATLA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="12" cy="12" r="9.5"/><path d="M8 12h8"/></svg>';

// ------------------------------------------------------------------ durum

const durum = {
  testler: [],
  sekme: "tumu",
  secili: null,             // seçili test_id; null ise bölüm özeti görünür
  sonuclar: new Map(),      // test_id -> son canlı sonuç (ya da {hata, mesaj})
  calisan: null,            // şu an çalışan test_id
  sirali: null,             // {sira, toplam} – "Bölümü sırayla çalıştır" sürüyorsa
  durdurIstendi: false,
  acikKumeler: new Set(),   // senaryoları açık olan testler (TC-29 gibi)
};

const $ = (id) => document.getElementById(id);

// ------------------------------------------------------------------ yardımcılar

/** el("div", {class: "x", onclick: f}, "metin", altEleman) */
function el(etiket, ozellikler, ...cocuklar) {
  const e = document.createElement(etiket);
  for (const [k, v] of Object.entries(ozellikler || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k === "class") e.className = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? "" : v);
  }
  for (const c of cocuklar.flat()) {
    if (c === undefined || c === null || c === false) continue;
    e.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return e;
}

/** Yalnızca bu dosyadaki sabit SVG ikonları için (sunucu verisi asla buradan geçmez) */
function ikon(svg) {
  const s = document.createElement("span");
  s.className = "ikon";
  s.innerHTML = svg;
  return s.firstChild;
}

const kucuk = (s) => String(s || "").toLocaleLowerCase("tr");

function kaynakBilgisi(kaynak) {
  const k = kucuk(kaynak);
  return KAYNAKLAR.find((x) => k.includes(x.anahtar)) || { kisa: kaynak || "?", uzun: kaynak || "?", sinif: "k-diger" };
}

/** Canlı sonucu tek sınıfa indirger: pass / fail / skip / hata / calisiyor / yok */
function sonucDurumu(id) {
  if (durum.calisan === id) return "calisiyor";
  const s = durum.sonuclar.get(id);
  if (!s) return "yok";
  if (s.hata) return "hata";
  return { PASS: "pass", FAIL: "fail", SKIP: "skip", ERROR: "fail" }[s.sonuc] || "hata";
}

function sonucHapi(id) {
  const d = sonucDurumu(id);
  if (d === "yok") return null;
  const metin = { pass: "PASS", fail: "FAIL", skip: "SKIP", hata: "HATA", calisiyor: "" }[d];
  return el("span", { class: `hap ${d}` }, metin);
}

function durumKoduSinifi(kod) {
  if (kod >= 200 && kod < 300) return "kod-2xx";
  if (kod >= 400 && kod < 500) return "kod-4xx";
  if (kod >= 500) return "kod-5xx";
  return "kod-diger";
}

function govdeBicimle(govde) {
  if (govde === undefined || govde === null || govde === "") return "";
  if (typeof govde !== "string") return JSON.stringify(govde, null, 2);
  const t = govde.trim();
  if (t.startsWith("{") || t.startsWith("[")) {
    try { return JSON.stringify(JSON.parse(t), null, 2); } catch { /* JSON değil */ }
  }
  return govde;
}

function asilAdimIndeksi(kanit) {
  if (!kanit || kanit.length === 0) return -1;
  const i = kanit.findIndex((k) => !YARDIMCI_ADIM.test((k.ozet || "").trim()));
  return i >= 0 ? i : kanit.length - 1;
}

/** "assert 405 == 404" -> {gelen: 405, beklenen: 404}; bulunamazsa null */
function kodKarsilastirmasi(aciklama) {
  const m = /assert (\d{3}) == (\d{3})\b/.exec(aciklama || "");
  return m ? { gelen: m[1], beklenen: m[2] } : null;
}

const bulguKodlari = (bulgu) => String(bulgu || "").split(/[,\s]+/).filter(Boolean);
const testBul = (id) => durum.testler.find((t) => t.test_id === id);
const kisiBul = (id) => KISILER.find((k) => k.id === id);

function say(testler) {
  const s = { PASS: 0, FAIL: 0, SKIP: 0, HATA: 0, YOK: 0 };
  for (const t of testler) {
    const d = sonucDurumu(t.test_id);
    if (d === "pass") s.PASS++;
    else if (d === "fail") s.FAIL++;
    else if (d === "skip") s.SKIP++;
    else if (d === "hata") s.HATA++;
    else s.YOK++;
  }
  return s;
}

/** Sayılardan renkli dağılım çubuğu */
function dagilimCubugu(s, sinif) {
  const parcalar = [["c-pass", s.PASS], ["c-fail", s.FAIL], ["c-skip", s.SKIP], ["c-hata", s.HATA || 0], ["c-bos", s.YOK || 0]];
  return el("div", { class: `cubuk ${sinif || ""}`, "aria-hidden": "true" },
    parcalar.filter(([, n]) => n > 0).map(([c, n]) => el("span", { class: c, style: `flex:${n}` })));
}

// ------------------------------------------------------------------ API durumu

async function apiDurumunuGuncelle() {
  const kutu = $("api-durum");
  const metin = $("api-durum-metin");
  try {
    const yanit = await fetch("/api/durum", { cache: "no-store" });
    const veri = await yanit.json();
    const adres = String(veri.base_url || "").replace(/^https?:\/\//, "");
    kutu.className = "api-durum " + (veri.api_calisiyor ? "acik" : "kapali");
    metin.textContent = veri.api_calisiyor ? `API çalışıyor · ${adres}` : `API kapalı · ${adres}`;
    kutu.title = veri.api_calisiyor ? "" : "Ayrı bir terminalde: cd ~/restful-booker && npm start";
  } catch {
    kutu.className = "api-durum kapali";
    metin.textContent = "Panel sunucusu kapalı";
    kutu.title = "Proje klasöründe: python demo/app.py";
  }
}

// ------------------------------------------------------------------ veri

async function testleriYukle() {
  try {
    const yanit = await fetch("/api/testler");
    const veri = await yanit.json();
    if (!yanit.ok) throw new Error(veri.mesaj || `HTTP ${yanit.status}`);
    durum.testler = veri.map((t) => {
      const [taban, ...senaryo] = t.test_id.split("/");
      const z = {
        ...t, taban, senaryo: senaryo.join("/"),
        teknikKucuk: kucuk(t.teknik), ozellikKucuk: kucuk(t.ozellik),
        kaynak: kaynakBilgisi(t.beklenti_kaynagi),
      };
      z.teknikler = TEKNIKLER.filter((x) => x.eslesir(z)).map((x) => x.ad);
      z.aramaMetni = kucuk([t.test_id, t.endpoint, t.ozellik, t.teknik, t.bulgu, t.beklenen, t.sorumlu, t.beklenti_kaynagi].join(" "));
      return z;
    });
  } catch (e) {
    $("liste").replaceChildren(el("div", { class: "hata-kutu" },
      el("strong", {}, "Test listesi alınamadı"), el("pre", {}, `${e.message}\nPanel sunucusu açık mı? (python demo/app.py)`)));
    return;
  }
  filtreSecenekleriniDoldur();
  hepsiniCiz();
}

function endpointSirasi(ep) {
  const i = ENDPOINT_SIRASI.indexOf(ep);
  return i >= 0 ? i : ENDPOINT_SIRASI.length;
}

function filtreSecenekleriniDoldur() {
  const endpointler = [...new Set(durum.testler.map((t) => t.endpoint))]
    .sort((a, b) => endpointSirasi(a) - endpointSirasi(b) || a.localeCompare(b, "tr"));
  $("f-endpoint").append(...endpointler.map((e) => el("option", { value: e }, e)));
  const kaynaklar = [...new Map(durum.testler.map((t) => [t.kaynak.kisa, t.kaynak.uzun]))];
  $("f-kaynak").append(...kaynaklar.map(([kisa, uzun]) => el("option", { value: kisa }, uzun)));
  $("f-teknik").append(...TEKNIKLER
    .filter((x) => durum.testler.some((t) => t.teknikler.includes(x.ad)))
    .map((x) => el("option", { value: x.ad }, x.ad)));
}

function sekmedekiTestler(sekme) {
  if (sekme === "tumu") return durum.testler;
  if (sekme === "one-cikanlar") return ONE_CIKANLAR.map(testBul).filter(Boolean);
  const kisi = kisiBul(sekme);
  return durum.testler.filter((t) => t.sorumlu === kisi.tam);
}

function aktifFiltreSayisi() {
  return FILTRE_KIMLIKLERI.filter((id) => ($(id).type === "checkbox" ? $(id).checked : $(id).value)).length;
}

function filtrelenmisTestler() {
  const ara = kucuk($("ara").value.trim());
  const ep = $("f-endpoint").value;
  const kaynak = $("f-kaynak").value;
  const teknik = $("f-teknik").value;
  const grup = $("f-grup").value;
  const bulgulu = $("f-bulgu").checked;
  return sekmedekiTestler(durum.sekme).filter((t) =>
    (!ara || t.aramaMetni.includes(ara)) &&
    (!ep || t.endpoint === ep) &&
    (!kaynak || t.kaynak.kisa === kaynak) &&
    (!teknik || t.teknikler.includes(teknik)) &&
    (!grup || (grup === "ek") === Boolean(t.ek)) &&
    (!bulgulu || Boolean(t.bulgu)));
}

// ------------------------------------------------------------------ çizim: üst ve sol

function hepsiniCiz() {
  sekmeleriCiz();
  listeyiCiz();
  sagiCiz();
  oturumuCiz();
}

function sekmeleriCiz() {
  $("sekmeler").replaceChildren(...SEKMELER.map((s) => el("button", {
    type: "button", role: "tab",
    class: "sekme" + (s.id === durum.sekme ? " aktif" : "") + (s.id === "one-cikanlar" ? " yildiz" : ""),
    "aria-selected": String(s.id === durum.sekme),
    onclick: () => sekmeSec(s.id),
  }, s.ad, el("span", { class: "sekme-sayi" }, sekmedekiTestler(s.id).length))));
}

function sekmeSec(id) {
  if (!SEKMELER.some((s) => s.id === id)) id = "tumu";
  if (durum.sirali) return;                       // sıralı çalıştırma sırasında sekme değişmez
  durum.sekme = id;
  durum.secili = null;                            // sekme değişince bölüm özeti görünür
  history.replaceState(null, "", id === "tumu" ? location.pathname : `#${id}`);
  hepsiniCiz();
}

function testSec(id) {
  durum.secili = id;
  const t = testBul(id);
  if (t && t.senaryo) durum.acikKumeler.add(t.taban);
  listeyiCiz();
  sagiCiz();
}

function ozeteDon() {
  durum.secili = null;
  listeyiCiz();
  sagiCiz();
}

/** Tek senaryolu test ya da öne çıkanlardaki bir senaryo için kart */
function tekKart(t, { endpointGoster } = {}) {
  return el("button", {
    type: "button", class: "kart" + (durum.secili === t.test_id ? " secili" : ""),
    "data-id": t.test_id,
    onclick: () => testSec(t.test_id),
    ondblclick: () => testiCalistir(t.test_id),
  },
  el("div", { class: "kart-ust" },
    el("span", { class: "kart-id" }, t.test_id),
    bulguKodlari(t.bulgu).map((b) => el("span", { class: "rozet bulgu" }, b)),
    t.ek ? el("span", { class: "rozet ek" }, "Ek") : null,
    el("span", { class: "kart-sag" }, sonucHapi(t.test_id))),
  el("div", { class: "kart-baslik" }, t.ozellik),
  endpointGoster ? el("div", { class: "kart-alt mono" }, t.endpoint) : null);
}

/** Birden çok senaryosu olan test (TC-29 gibi): başlık + ilerleme çubuğu + açılır senaryo listesi */
function kumeKarti(taban, senaryolar) {
  const ilk = senaryolar[0];
  const acik = durum.acikKumeler.has(taban) || Boolean($("ara").value.trim());
  const s = say(senaryolar);
  const calisan = senaryolar.length - s.YOK;
  const iceriyorSecili = senaryolar.some((t) => t.test_id === durum.secili);
  const bulgular = [...new Set(senaryolar.flatMap((t) => bulguKodlari(t.bulgu)))];

  const kapak = el("button", {
    type: "button", class: "kume-kapak", "aria-expanded": String(acik),
    onclick: () => {
      if (acik) durum.acikKumeler.delete(taban); else durum.acikKumeler.add(taban);
      listeyiCiz();
    },
  },
  el("div", { class: "kart-ust" },
    el("span", { class: "kart-id" }, taban),
    bulgular.map((b) => el("span", { class: "rozet bulgu" }, b)),
    ilk.ek ? el("span", { class: "rozet ek" }, "Ek") : null,
    el("span", { class: "kart-sag" },
      calisan > 0 ? el("span", { class: "kart-oran" }, `${s.PASS}/${senaryolar.length}`) : null,
      el("span", { class: "ac-kapa", "aria-hidden": "true" }, "▶"))),
  el("div", { class: "kart-baslik" }, ilk.ozellik, el("span", { class: "kart-alt" }, ` · ${senaryolar.length} senaryo`)),
  calisan > 0 ? dagilimCubugu(s) : null);

  return el("div", { class: "kart kume" + (acik ? " acik" : "") + (iceriyorSecili && !acik ? " secili" : "") },
    kapak,
    acik ? el("div", { class: "senaryolar" }, senaryolar.map((t) => el("button", {
      type: "button", class: "senaryo" + (durum.secili === t.test_id ? " secili" : ""),
      "data-id": t.test_id,
      onclick: () => testSec(t.test_id),
      ondblclick: () => testiCalistir(t.test_id),
    },
    el("span", {}, t.senaryo),
    el("span", { class: "kart-sag" },
      bulguKodlari(t.bulgu).map((b) => el("span", { class: "rozet bulgu" }, b)),
      sonucHapi(t.test_id))))) : null);
}

function listeyiCiz() {
  const liste = $("liste");
  const testler = filtrelenmisTestler();
  const n = aktifFiltreSayisi();
  $("filtre-sayisi").hidden = n === 0;
  $("filtre-sayisi").textContent = n;

  if (testler.length === 0) {
    liste.replaceChildren(el("p", { class: "bilgi" }, "Bu filtrelerle eşleşen test yok."));
    return;
  }

  if (durum.sekme === "one-cikanlar") {
    liste.replaceChildren(el("div", { class: "grup-baslik" }, "Sunumda öne çıkanlar", el("span", { class: "sayi" }, testler.length)),
      ...testler.map((t) => tekKart(t, { endpointGoster: true })));
    return;
  }

  const gruplar = new Map();   // endpoint -> taban -> senaryolar
  for (const t of testler) {
    if (!gruplar.has(t.endpoint)) gruplar.set(t.endpoint, new Map());
    const g = gruplar.get(t.endpoint);
    if (!g.has(t.taban)) g.set(t.taban, []);
    g.get(t.taban).push(t);
  }

  const parcalar = [];
  [...gruplar.entries()]
    .sort(([a], [b]) => endpointSirasi(a) - endpointSirasi(b) || a.localeCompare(b, "tr"))
    .forEach(([endpoint, tabanlar]) => {
      const sayi = [...tabanlar.values()].reduce((x, l) => x + l.length, 0);
      parcalar.push(el("div", { class: "grup-baslik" }, endpoint, el("span", { class: "sayi" }, sayi)));
      [...tabanlar.entries()]
        .sort(([a], [b]) => a.localeCompare(b, "tr", { numeric: true }))
        .forEach(([taban, senaryolar]) => {
          const tek = senaryolar.length === 1 && !senaryolar[0].senaryo;
          parcalar.push(tek ? tekKart(senaryolar[0]) : kumeKarti(taban, senaryolar));
        });
    });
  liste.replaceChildren(...parcalar);

  const secili = liste.querySelector(".kart.secili, .senaryo.secili");
  if (secili) secili.scrollIntoView({ block: "nearest" });
}

// ------------------------------------------------------------------ çizim: sağ taraf

function sagiCiz() {
  const alan = $("sonuc");
  const parcalar = [];
  if (durum.sirali) parcalar.push(siraliSerit());
  const t = testBul(durum.secili);
  parcalar.push(...(t ? testDetayi(t) : [bolumOzeti()]));
  alan.replaceChildren(...parcalar);
}

function siraliSerit() {
  return el("div", { class: "panel sirali-serit" },
    el("span", { class: "donen" }),
    el("span", {}, el("b", {}, "Bölüm sırayla çalışıyor: "), `${durum.sirali.sira} / ${durum.sirali.toplam}`),
    dagilimCubugu({ PASS: durum.sirali.sira, YOK: durum.sirali.toplam - durum.sirali.sira }, "ilerleme"),
    el("button", { type: "button", class: "ikincil", onclick: () => { durum.durdurIstendi = true; } },
      durum.durdurIstendi ? "Durduruluyor…" : "■ Durdur"));
}

// ---- test seçiliyken: başlık + 3 sütun

function testDetayi(t) {
  const son = durum.sonuclar.get(t.test_id);
  const calisiyor = durum.calisan === t.test_id;

  const baslik = el("div", { class: "panel test-baslik" },
    el("div", { class: "test-baslik-sol" },
      el("button", { type: "button", class: "metin-dugme geri", onclick: ozeteDon }, "← Bölüm özeti"),
      el("div", { class: "test-satir" },
        el("span", { class: "test-id" }, t.test_id),
        el("h1", { class: "test-ad" }, t.ozellik)),
      el("div", { class: "test-cipler" },
        el("span", { class: "cip mono" }, t.endpoint),
        el("span", { class: "cip" }, t.teknik),
        t.sorumlu ? el("span", { class: "cip" }, `Sunan: ${t.sorumlu}`) : null,
        t.ek ? el("span", { class: "rozet ek buyuk" }, "Ek · raporda yok, sunum için eklendi") : null)),
    el("button", {
      type: "button", class: "birincil",
      disabled: Boolean(durum.calisan),
      onclick: () => testiCalistir(t.test_id),
    }, calisiyor ? "Çalışıyor…" : [el("span", { class: "ucgen" }, "▶"), son ? "Tekrar çalıştır" : "Çalıştır"]));

  return [baslik, el("div", { class: "uc-sutun" }, beklenenSutunu(t, son), gerceklesenSutunu(son, calisiyor), sonucSutunu(t, son, calisiyor))];
}

function beklenenSutunu(t, son) {
  return el("div", { class: "panel sutun" },
    el("h2", { class: "sutun-baslik" }, "Dokümanda beklenen"),
    el("span", { class: `rozet ${t.kaynak.sinif}` }, t.kaynak.uzun),
    // Rozetle aynı metni ikinci kez yazma (ör. "Dokümandan çıkarım")
    kucuk(t.beklenti_kaynagi) !== kucuk(t.kaynak.uzun) ? el("div", { class: "kaynak-aciklama" }, t.beklenti_kaynagi) : null,
    el("p", { class: "beklenen" }, (son && !son.hata && son.beklenen) || t.beklenen),
    el("div", { class: "teknik-bilgi" }, el("strong", {}, "Test tekniği"), t.teknik));
}

function gerceklesenSutunu(son, calisiyor) {
  let icerik;
  let ust = null;
  if (calisiyor) {
    icerik = el("div", { class: "yukleniyor" }, el("span", { class: "donen" }), "Test yerel API'ye karşı çalışıyor…");
  } else if (!son) {
    icerik = el("p", { class: "soluk buyuk-metin" }, "Henüz çalıştırılmadı. ▶ Çalıştır'a basın; testin gönderdiği her HTTP isteği burada adım adım görünür.");
  } else if (son.hata) {
    icerik = el("div", { class: "hata-kutu" }, el("strong", {}, son.hata), el("pre", {}, son.mesaj));
  } else if (!son.kanit || son.kanit.length === 0) {
    icerik = el("p", { class: "soluk" }, "Bu senaryo HTTP isteği kaydetmedi.");
  } else {
    const asil = asilAdimIndeksi(son.kanit);
    ust = el("small", {}, `${son.kanit.length} HTTP adımı`);
    icerik = el("div", { class: "adimlar" }, son.kanit.map((k, i) => adimCiz(k, i, i === asil)));
  }
  return el("div", { class: "panel sutun" },
    el("h2", { class: "sutun-baslik" }, "API'de gerçekleşen", ust), icerik);
}

function basliklarTablosu(basliklar) {
  const g = Object.entries(basliklar || {});
  if (g.length === 0) return el("p", { class: "soluk" }, "(başlık yok)");
  return el("table", { class: "basliklar" }, el("tbody", {}, g.map(([k, v]) => el("tr", {}, el("th", {}, k), el("td", {}, v)))));
}

function adimCiz(k, i, asil) {
  const [yontem, ...yol] = String(k.istek || "").split(" ");
  const yanit = govdeBicimle(k.yanit_govdesi);
  const istek = govdeBicimle(k.istek_govdesi);
  const etiket = asil ? `Adım ${k.adim ?? i + 1} · ASIL İSTEK` : `Adım ${k.adim ?? i + 1}${k.ozet ? " · " + k.ozet : ""}`;
  return el("div", { class: "adim" + (asil ? " asil" : "") },
    el("div", { class: "adim-ust" },
      el("span", { class: "adim-etiket" }, etiket),
      el("span", { class: `yontem y-${kucuk(yontem)}` }, yontem),
      el("span", { class: "yol" }, yol.join(" ")),
      el("span", { class: `durum-kodu ${durumKoduSinifi(k.durum_kodu)}` }, k.durum_kodu ?? "—")),
    // Asıl istekte kanıt çoğu zaman gövdede ya da Content-Type'tadır (TC-37, TC-42):
    // bu yüzden asıl adımda istek gövdesi açık gelir ve yanıtın Content-Type'ı her zaman görünür.
    asil ? icerikTuruSatiri(k) : null,
    istek ? el("details", { class: "ayrinti", open: asil },
      el("summary", {}, asil ? "İstek gövdesi" : "İstek gövdesini göster"),
      el("pre", { class: "kod-blok" }, istek)) : null,
    el("details", { class: "ayrinti", open: asil },
      el("summary", {}, asil ? "Yanıt gövdesi" : "Yanıt gövdesini göster"),
      el("pre", { class: "kod-blok" + (asil && k.durum_kodu >= 400 ? " hatali" : "") }, yanit || "(boş)")),
    el("details", { class: "ayrinti" },
      el("summary", {}, "Tüm başlıklar"),
      el("div", { class: "govde-etiket" }, "İstek başlıkları"), basliklarTablosu(k.istek_basliklari),
      el("div", { class: "govde-etiket" }, "Yanıt başlıkları"), basliklarTablosu(k.yanit_basliklari)));
}

/** Asıl adım için her zaman görünen satır: istek Accept / Content-Type ve yanıt Content-Type */
function icerikTuruSatiri(k) {
  const bul = (b, ad) => Object.entries(b || {}).find(([x]) => x.toLowerCase() === ad.toLowerCase())?.[1];
  const parcalar = [
    ["İstek Accept", bul(k.istek_basliklari, "Accept")],
    ["İstek Content-Type", bul(k.istek_basliklari, "Content-Type")],
    ["Yanıt Content-Type", bul(k.yanit_basliklari, "Content-Type")],
  ].filter(([, v]) => v);
  if (parcalar.length === 0) return null;
  return el("div", { class: "icerik-turu" }, parcalar.map(([ad, v]) =>
    el("span", {}, el("span", { class: "soluk" }, `${ad}: `), el("code", {}, v))));
}

function sonucSutunu(t, son, calisiyor) {
  const parcalar = [];
  if (calisiyor) parcalar.push(el("div", { class: "karar bekliyor" }, el("span", { class: "donen" }), "Çalışıyor"));
  else if (!son) parcalar.push(el("div", { class: "karar bekliyor" }, "Çalıştırılmadı"));
  else if (son.hata) parcalar.push(el("div", { class: "karar fail" }, ikon(IKON_CARPI), "HATA"));
  else {
    const sinif = { PASS: "pass", FAIL: "fail", SKIP: "skip" }[son.sonuc] || "fail";
    const simge = { pass: IKON_TIK, fail: IKON_CARPI, skip: IKON_ATLA }[sinif];
    parcalar.push(el("div", { class: `karar ${sinif}` }, ikon(simge), son.sonuc));

    const asil = son.kanit && son.kanit[asilAdimIndeksi(son.kanit)];
    const kodlar = kodKarsilastirmasi(son.aciklama);
    if (kodlar) {
      parcalar.push(el("div", { class: "karsilastirma fail" }, `Beklenen ${kodlar.beklenen}`, el("br"), `Gelen ${kodlar.gelen}`));
    } else if (asil && asil.durum_kodu && sinif === "pass") {
      // FAIL'in nedeni durum kodu değilse (ör. TC-42'de Content-Type) kodu öne çıkarmak yanıltır
      parcalar.push(el("div", { class: `karsilastirma ${sinif}` }, `Gelen ${asil.durum_kodu}`));
    }

    const bulgular = bulguKodlari(t.bulgu);
    if (son.sonuc !== "PASS" && bulgular.length) {
      parcalar.push(el("div", { class: "bilgi-satiri" }, "Bulgu kodu:", bulgular.map((b) => el("span", { class: "rozet bulgu" }, b))));
    }
    if (son.aciklama) {
      parcalar.push(el("div", { class: "aciklama" },
        el("div", { class: "govde-etiket" }, son.sonuc === "SKIP" ? "Atlanma nedeni" : "Testin mesajı"),
        el("pre", {}, son.aciklama)));
    }
    if (son.hata_kaynagi) parcalar.push(el("p", { class: "aciklama" }, el("span", { class: "soluk" }, "Hata kaynağı: "), son.hata_kaynagi));
    if (son.notlar && son.notlar.length) parcalar.push(el("ul", { class: "notlar" }, son.notlar.map((n) => el("li", {}, n))));
    parcalar.push(el("div", { class: "sure" }, "Süre", el("span", { class: "mono" }, `${son.sure_ms} ms`)));
    if (son.sonuc_klasoru) parcalar.push(el("div", { class: "kucuk-not" }, `sonuclar/${son.sonuc_klasoru}`));
  }
  return el("div", { class: "panel sutun" }, el("h2", { class: "sutun-baslik" }, "Sonuç"), parcalar);
}

// ---- test seçili değilken: bölüm özeti

function bolumOzeti() {
  const testler = filtrelenmisTestler();
  const hepsi = sekmedekiTestler(durum.sekme);
  const kisi = kisiBul(durum.sekme);
  const rapor = hepsi.filter((t) => !t.ek);
  const ek = hepsi.filter((t) => t.ek);
  const testSayisi = new Set(rapor.map((t) => t.taban)).size;

  let baslik;
  let referans = null;
  if (kisi) {
    baslik = `${kisi.ad} · ${kisi.konu}`;
    referans = { rapor: kisi.rapor, ek: kisi.ek };
  } else if (durum.sekme === "one-cikanlar") {
    baslik = "Sunumda öne çıkanlar";
  } else {
    baslik = "Tüm proje";
    referans = PROJE_REFERANSI;
  }
  const altBaslik = durum.sekme === "one-cikanlar"
    ? `${hepsi.length} senaryo · her biri bir tekniği ya da bulguyu gösterir`
    : `${testSayisi} test · ${rapor.length} senaryo` + (ek.length ? ` + ${ek.length} ek senaryo` : "");

  const s = say(testler);
  const calisan = s.PASS + s.FAIL + s.SKIP;
  const filtreli = testler.length !== hepsi.length;

  // Bulgular: kod -> bulan senaryolar
  const bulgular = new Map();
  for (const t of hepsi) {
    for (const b of bulguKodlari(t.bulgu)) {
      if (!bulgular.has(b)) bulgular.set(b, []);
      bulgular.get(b).push(t);
    }
  }
  const siraliBulgular = [...bulgular.entries()].sort(([a], [b]) => a.localeCompare(b, "tr", { numeric: true }));
  // Rapordaki bulgular ile yalnızca ek testlerin bulduğu bulgular ayrı sayılır (sunumda "19 dinamik
  // bulgu" denirken ekranda farklı bir sayı görünüp karışıklık olmasın).
  const raporBulgusu = siraliBulgular.filter(([, l]) => l.some((t) => !t.ek)).length;
  const ekBulgusu = siraliBulgular.length - raporBulgusu;
  const bulguAciklamasi = [
    raporBulgusu ? `rapordaki testlerden ${raporBulgusu}` : null,
    ekBulgusu ? `yalnızca ek testlerden ${ekBulgusu} (${siraliBulgular.filter(([, l]) => l.every((t) => t.ek)).map(([k]) => k).join(", ")})` : null,
  ].filter(Boolean).join(" + ");

  return el("div", { class: "panel ozet" },
    el("div", { class: "ust-etiket" }, "Bölüm özeti · test seçilmedi"),
    el("h1", {}, baslik),
    el("p", { class: "alt-baslik" }, altBaslik),
    el("button", {
      type: "button", class: "birincil",
      disabled: Boolean(durum.calisan) || testler.length === 0,
      onclick: listeyiSiraylaCalistir,
    }, el("span", { class: "ucgen" }, "▶"), filtreli ? `Listedeki ${testler.length} senaryoyu sırayla çalıştır` : "Bölümü sırayla çalıştır"),

    el("hr", { class: "ayrac" }),
    el("div", { class: "sayilar" },
      el("span", { class: "sayi-ogesi pass" }, el("span", {}, `${s.PASS} PASS`)),
      el("span", { class: "sayi-ogesi fail" }, el("span", {}, `${s.FAIL} FAIL`)),
      el("span", { class: "sayi-ogesi skip" }, el("span", {}, `${s.SKIP} SKIP`)),
      s.YOK ? el("span", { class: "sayi-ogesi bos" }, el("span", {}, `${s.YOK} çalıştırılmadı`)) : null,
      calisan ? el("span", { class: "oran" }, `%${(100 * s.PASS / calisan).toLocaleString("tr", { maximumFractionDigits: 1 })} başarı`) : null),
    dagilimCubugu(s, "kalin"),
    el("p", { class: "ozet-not" },
      calisan === 0 ? "Sayılar bu oturumda canlı çalıştırılan senaryolardan hesaplanır." : `Bu oturumda ${filtreli ? "listedeki " : ""}${testler.length} senaryodan ${calisan + s.HATA} tanesi çalıştırıldı.`,
      referans ? ` Rapordaki sonuç: ${referans.rapor.PASS} PASS · ${referans.rapor.FAIL} FAIL · ${referans.rapor.SKIP} SKIP` +
        (ek.length ? `; ek testler: ${referans.ek.PASS} PASS · ${referans.ek.FAIL} FAIL.` : ".") : ""),

    siraliBulgular.length ? [
      el("hr", { class: "ayrac" }),
      el("h2", {}, `Tespit edilen bulgular (${siraliBulgular.length})`),
      el("p", { class: "bulgu-dokumu" }, bulguAciklamasi + ".",
        durum.sekme === "tumu" ? " Raporda 19 dinamik bulgu var; B-D12 (hata yanıtları hiç belgelenmemiş) tek bir teste bağlı olmadığı için bu listede yok." : null),
      el("div", { class: "bulgu-listesi" }, siraliBulgular.map(([kod, liste]) => el("div", { class: "bulgu-satiri" },
        el("span", { class: "rozet bulgu" }, kod),
        el("div", { class: "bulgu-testleri" }, liste.map((t) => el("button", {
          type: "button", class: "test-baglanti", title: t.ozellik, onclick: () => testSec(t.test_id),
        }, t.test_id))),
        el("span", { class: "bulgu-endpoint" }, [...new Set(liste.map((t) => t.endpoint))].join(", "))))),
      el("p", { class: "ozet-alt" }, "Bulgu açıklamaları: dokumantasyon/BULGULAR.md. Karşılaştırmayı görmek için soldan ya da buradan bir test seçin."),
    ] : el("p", { class: "ozet-alt" }, "Karşılaştırmayı görmek için soldaki listeden bir test seçin."));
}

// ------------------------------------------------------------------ alt şerit

function oturumuCiz() {
  const s = { PASS: 0, FAIL: 0, SKIP: 0, HATA: 0 };
  for (const v of durum.sonuclar.values()) {
    if (v.hata) s.HATA++;
    else if (v.sonuc in s) s[v.sonuc]++;
  }
  const toplam = durum.sonuclar.size;
  $("oturum").replaceChildren(toplam === 0 ? "Bu oturumda henüz test çalıştırılmadı." : el("span", {},
    `Bu oturumda ${toplam} senaryo: `,
    el("b", { class: "pass-metin" }, `${s.PASS} PASS`), " · ",
    el("b", { class: "fail-metin" }, `${s.FAIL} FAIL`), " · ",
    el("b", { class: "skip-metin" }, `${s.SKIP} SKIP`),
    s.HATA ? ` · ${s.HATA} hata` : ""));
  $("oturum-cubuk").replaceWith(Object.assign(dagilimCubugu(toplam ? s : { YOK: 1 }, "ince"), { id: "oturum-cubuk" }));
}

// ------------------------------------------------------------------ çalıştırma

async function testiCalistir(id) {
  if (durum.calisan) return null;
  durum.secili = id;
  durum.calisan = id;
  const t = testBul(id);
  if (t && t.senaryo) durum.acikKumeler.add(t.taban);
  listeyiCiz();
  sagiCiz();

  let sonuc;
  // Sunucu aynı anda tek test çalıştırır (409 MESGUL). Başka bir sekme ya da kişi test
  // çalıştırıyorsa hata göstermek yerine kısa aralıklarla yeniden denenir.
  for (let deneme = 1; ; deneme++) {
    try {
      const yanit = await fetch("/api/calistir", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ test_id: id }),
      });
      sonuc = await yanit.json().catch(() => ({ hata: `HTTP ${yanit.status}`, mesaj: "Yanıt JSON değil." }));
      if (!yanit.ok && !sonuc.hata) sonuc = { hata: `HTTP ${yanit.status}`, mesaj: JSON.stringify(sonuc) };
    } catch (e) {
      sonuc = { hata: "BAGLANTI", mesaj: `Panel sunucusuna ulaşılamadı: ${e.message}` };
    }
    if (sonuc.hata !== "MESGUL" || deneme >= MESGUL_DENEME) break;
    await new Promise((r) => setTimeout(r, MESGUL_BEKLEME_MS));
  }

  durum.sonuclar.set(id, sonuc);
  durum.calisan = null;
  listeyiCiz();
  sagiCiz();
  oturumuCiz();
  if (sonuc.hata === "API_KAPALI" || sonuc.hata === "BAGLANTI") apiDurumunuGuncelle();
  return sonuc;
}

async function listeyiSiraylaCalistir() {
  const testler = filtrelenmisTestler();
  if (testler.length === 0 || durum.calisan || durum.sirali) return;
  durum.sirali = { sira: 0, toplam: testler.length };
  durum.durdurIstendi = false;
  let durmaNedeni = null;
  for (const t of testler) {
    if (durum.durdurIstendi) break;
    durum.sirali.sira++;
    const sonuc = await testiCalistir(t.test_id);
    if (sonuc && (sonuc.hata === "API_KAPALI" || sonuc.hata === "BAGLANTI")) { durmaNedeni = sonuc; break; }
  }
  durum.sirali = null;
  durum.durdurIstendi = false;
  // Bitince özete dön; API kapandıysa hatayı gösteren test açık kalsın
  if (!durmaNedeni) durum.secili = null;
  listeyiCiz();
  sagiCiz();
}

// ------------------------------------------------------------------ yazı boyutu

function olcekUygula(olcek) {
  const v = Math.min(1.5, Math.max(0.7, Math.round(olcek * 10) / 10));
  document.documentElement.style.setProperty("--olcek", v);
  try { localStorage.setItem(OLCEK_ANAHTARI, String(v)); } catch { /* gizli mod */ }
  return v;
}

function olcekOku() {
  try { return parseFloat(localStorage.getItem(OLCEK_ANAHTARI)) || 1; } catch { return 1; }
}

// ------------------------------------------------------------------ başlangıç

function baslat() {
  let olcek = olcekUygula(olcekOku());
  $("buyut").addEventListener("click", () => { olcek = olcekUygula(olcek + 0.1); });
  $("kucult").addEventListener("click", () => { olcek = olcekUygula(olcek - 0.1); });

  $("filtre-dugmesi").addEventListener("click", () => {
    const panel = $("filtreler");
    panel.hidden = !panel.hidden;
    $("filtre-dugmesi").setAttribute("aria-expanded", String(!panel.hidden));
  });
  $("filtre-temizle").addEventListener("click", () => {
    for (const id of FILTRE_KIMLIKLERI) {
      if ($(id).type === "checkbox") $(id).checked = false; else $(id).value = "";
    }
    listeyiCiz();
    if (!durum.secili) sagiCiz();
  });
  const filtreDegisti = () => { listeyiCiz(); if (!durum.secili) sagiCiz(); };
  $("ara").addEventListener("input", filtreDegisti);
  for (const id of FILTRE_KIMLIKLERI) $(id).addEventListener("change", filtreDegisti);

  // Klavye: Esc -> bölüm özeti, Enter (listede) -> seçili testi çalıştır
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && durum.secili && !durum.sirali) ozeteDon();
  });

  durum.sekme = SEKMELER.some((s) => `#${s.id}` === location.hash) ? location.hash.slice(1) : "tumu";
  window.addEventListener("hashchange", () => sekmeSec(location.hash.slice(1)));

  sekmeleriCiz();
  apiDurumunuGuncelle();
  setInterval(apiDurumunuGuncelle, DURUM_ARALIGI_MS);
  testleriYukle();
}

baslat();
