// Cloudflare Worker: gozlemci.py'den gelen ölçüm/aksiyon paketlerini D1'e yazar.
//
// POST /ingest      (Authorization: Bearer <API_TOKEN>)  -> paket kaydet
// GET  /son?cihaz=X (Authorization: Bearer <API_TOKEN>)  -> son 100 ölçüm + 20 aksiyon
// GET  /saglik                                            -> "ok"

const json = (veri, status = 200) =>
  new Response(JSON.stringify(veri), { status, headers: { "content-type": "application/json; charset=utf-8" } });

function yetkili(request, env) {
  const h = request.headers.get("authorization") || "";
  return env.API_TOKEN && h === `Bearer ${env.API_TOKEN}`;
}

async function ingest(request, env) {
  let p;
  try { p = await request.json(); } catch { return json({ hata: "gecersiz json" }, 400); }
  const cihaz = String(p.cihaz || "").slice(0, 100);
  if (!cihaz) return json({ hata: "cihaz gerekli" }, 400);
  const olcumler = Array.isArray(p.olcumler) ? p.olcumler.slice(0, 1000) : [];
  const aksiyonlar = Array.isArray(p.aksiyonlar) ? p.aksiyonlar.slice(0, 1000) : [];

  const o = env.DB.prepare(
    `INSERT OR IGNORE INTO olcumler (cihaz, yerel_id, zaman, yontem, hedef, basarili, rtt_ms, tls_ms, kayip_orani, esik_ms, anomali)
     VALUES (?,?,?,?,?,?,?,?,?,?,?)`);
  const a = env.DB.prepare(
    `INSERT OR IGNORE INTO aksiyon_kayitlari (cihaz, yerel_id, zaman, neden, mod, komut, sonuc, detay)
     VALUES (?,?,?,?,?,?,?,?)`);

  const ifadeler = [
    ...olcumler.map(r => o.bind(cihaz, r.id, r.zaman, r.yontem, r.hedef ?? null, r.basarili ? 1 : 0,
      r.rtt_ms ?? null, r.tls_ms ?? null, r.kayip_orani ?? null, r.esik_ms ?? null, r.anomali ? 1 : 0)),
    ...aksiyonlar.map(r => a.bind(cihaz, r.id, r.zaman, r.neden, r.mod, r.komut ?? null, r.sonuc, r.detay ?? null)),
  ];
  // Aynı paket tekrar gelirse (cihaz, yerel_id) UNIQUE olduğu için çift kayıt oluşmaz.
  for (let i = 0; i < ifadeler.length; i += 100) await env.DB.batch(ifadeler.slice(i, i + 100));
  return json({ ok: true, olcum: olcumler.length, aksiyon: aksiyonlar.length });
}

async function son(url, env) {
  const cihaz = url.searchParams.get("cihaz");
  const kosul = cihaz ? "WHERE cihaz = ?1" : "";
  const bagla = s => (cihaz ? s.bind(cihaz) : s);
  const [o, a] = await env.DB.batch([
    bagla(env.DB.prepare(`SELECT * FROM olcumler ${kosul} ORDER BY id DESC LIMIT 100`)),
    bagla(env.DB.prepare(`SELECT * FROM aksiyon_kayitlari ${kosul} ORDER BY id DESC LIMIT 20`)),
  ]);
  return json({ olcumler: o.results, aksiyonlar: a.results });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/saglik") return new Response("ok");
    if (!yetkili(request, env)) return json({ hata: "yetkisiz" }, 401);
    if (request.method === "POST" && url.pathname === "/ingest") return ingest(request, env);
    if (request.method === "GET" && url.pathname === "/son") return son(url, env);
    return json({ hata: "bulunamadi" }, 404);
  },
};
