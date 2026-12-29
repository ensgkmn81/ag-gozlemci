"""app.py - Yerel panel (arayüz).

gozlemci.py'den bağımsız ayrı bir süreçtir; ag_verileri.db'yi yalnızca OKUR.
SQLite WAL modu sayesinde gözlemci yazarken panel okuması onu bloklamaz.
Yalnızca standart kütüphane kullanır (Flask vb. kurulum gerekmez).

Kullanım:  python app.py   ->  http://127.0.0.1:8080
"""
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from ortak import KOK, ayarlari_yukle, baglan

AYAR = ayarlari_yukle()
PANEL_HTML = os.path.join(KOK, "static", "panel.html")


def _sayi(qs, ad, varsayilan, en_az, en_cok):
    try:
        return max(en_az, min(en_cok, int(qs.get(ad, [varsayilan])[0])))
    except ValueError:
        return varsayilan


def api_durum(con, qs):
    satir = con.execute("SELECT deger, guncelleme FROM durum WHERE anahtar='gozlemci'").fetchone()
    durum = json.loads(satir["deger"]) if satir else {}
    nabiz = satir["guncelleme"] if satir else None
    aralik = durum.get("aralik_sn", 5)
    durum["gozlemci_calisiyor"] = bool(nabiz and time.time() - nabiz < max(30, aralik * 4))
    durum["son_nabiz"] = nabiz

    bir_saat = time.time() - 3600
    ist = con.execute(
        "SELECT COUNT(*) n, SUM(basarili=0) kayip, AVG(rtt_ms) ort, MIN(rtt_ms) mn, MAX(rtt_ms) mx, "
        "SUM(yontem='ICMP') icmp, SUM(yontem='HTTPS') https, SUM(anomali) anomali "
        "FROM olcumler WHERE ts >= ?", (bir_saat,)).fetchone()
    durum["son_1_saat"] = dict(ist)
    durum["gonderilmemis"] = con.execute(
        "SELECT (SELECT COUNT(*) FROM olcumler WHERE gonderildi=0) + "
        "(SELECT COUNT(*) FROM aksiyon_kayitlari WHERE gonderildi=0)").fetchone()[0]
    durum["cloudflare_etkin"] = bool(AYAR["cloudflare"]["etkin"] and AYAR["cloudflare"]["url"])
    return durum


def api_olcumler(con, qs):
    dakika = _sayi(qs, "dakika", 60, 1, 7 * 24 * 60)
    baslangic = time.time() - dakika * 60
    toplam = con.execute(
        "SELECT COUNT(*) FROM olcumler WHERE ts >= ?", (baslangic,)).fetchone()[0]
    if not toplam:
        return []

    adim = max(1, (toplam + 1499) // 1500)
    satirlar = con.execute(
        "WITH sirali AS ("
        "SELECT ts, yontem, basarili, rtt_ms, tls_ms, esik_ms, anomali, kayip_orani, "
        "ROW_NUMBER() OVER (ORDER BY ts, id) AS sira, COUNT(*) OVER () AS toplam "
        "FROM olcumler WHERE ts >= ?"
        ") "
        "SELECT ts, yontem, basarili, rtt_ms, tls_ms, esik_ms, anomali, kayip_orani "
        "FROM sirali WHERE (sira - 1) % ? = 0 OR sira = toplam ORDER BY ts",
        (baslangic, adim)).fetchall()
    return [dict(r) for r in satirlar]


def api_aksiyonlar(con, qs):
    limit = _sayi(qs, "limit", 50, 1, 500)
    return [dict(r) for r in con.execute(
        "SELECT zaman, neden, mod, komut, sonuc, detay FROM aksiyon_kayitlari ORDER BY id DESC LIMIT ?",
        (limit,)).fetchall()]


ROTALAR = {"/api/durum": api_durum, "/api/olcumler": api_olcumler, "/api/aksiyonlar": api_aksiyonlar}


class Isleyici(BaseHTTPRequestHandler):
    server_version = "AgPanel/1.0"

    def _gonder(self, kod, govde, tur):
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            with open(PANEL_HTML, "rb") as f:
                return self._gonder(200, f.read(), "text/html; charset=utf-8")
        fn = ROTALAR.get(u.path)
        if not fn:
            return self._gonder(404, b'{"hata":"bulunamadi"}', "application/json")
        try:
            con = baglan(AYAR["veritabani"])
            try:
                veri = fn(con, parse_qs(u.query))
            finally:
                con.close()
            self._gonder(200, json.dumps(veri, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
        except Exception as e:
            self._gonder(500, json.dumps({"hata": str(e)}).encode("utf-8"), "application/json")

    def log_message(self, *args):   # konsolu/log'u istek satırlarıyla doldurma
        pass


def main():
    host, port = AYAR["panel"]["host"], AYAR["panel"]["port"]
    sunucu = ThreadingHTTPServer((host, port), Isleyici)
    sunucu.daemon_threads = True
    if sys.stdout is not None:
        print(f"Panel: http://{host}:{port}  (durdurmak için Ctrl+C)")
    try:
        sunucu.serve_forever(poll_interval=1.0)
    except KeyboardInterrupt:
        pass
    finally:
        sunucu.server_close()


if __name__ == "__main__":
    main()
