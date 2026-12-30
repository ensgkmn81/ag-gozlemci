"""Ortak yardımcılar: ayar yükleme ve SQLite (WAL) bağlantısı.

gozlemci.py (yazar) ve app.py (okur) bu modülü paylaşır.
Yalnızca Python standart kütüphanesi kullanılır.
"""
import copy
import json
import os
import socket
import sqlite3
from datetime import datetime

KOK = os.path.dirname(os.path.abspath(__file__))
AYAR_DOSYASI = os.path.join(KOK, "ayarlar.json")

VARSAYILAN_AYARLAR = {
    "cihaz_adi": "",                 # boşsa bilgisayar adı kullanılır
    "veritabani": "ag_verileri.db",
    "log_klasoru": "logs",
    "kilit_portu": 47811,            # aynı anda iki gozlemci çalışmasın
    "olcum": {
        "aralik_sn": 5,
        "icmp_hedef": "1.1.1.1",
        "icmp_zaman_asimi_ms": 1000,
        "https_hedef": "1.1.1.1",
        "https_port": 443,
        "https_sni": "one.one.one.one",
        "https_zaman_asimi_ms": 2000,
        "tls_el_sikisma": True,      # TCP'ye ek olarak TLS el sıkışma süresini de ölç
        "icmp_gecis_hata_sayisi": 2, # art arda bu kadar ICMP hatası + HTTPS başarılı => HTTPS moduna geç
        "icmp_tekrar_kontrol_sn": 300  # HTTPS modundayken ICMP açıldı mı diye bu aralıkla dene
    },
    "anomali": {
        "ewma_alfa": 0.1,
        "sigma_katsayi": 3.0,
        "tavan_katsayi": 3.0,
        "min_esik_ms": 80,
        "isinma_ornek_sayisi": 20,
        "isinma_esik_ms": 300,
        "ardisik_anomali": 3,
        "ardisik_kayip": 3,
        "kayip_pencere": 20,
        "kayip_orani_esik": 0.3
    },
    "aksiyon": {
        "mod": "SIMULASYON",         # SIMULASYON | GERCEK
        "bekleme_sn": 300,           # iki aksiyon arası en az süre
        "birincil_gateway": "",      # boşsa otomatik bulunur
        "yedek_gateway": "",         # örn. "192.168.1.254"
        "arayuz": ""                 # Linux: "wlan0", Windows: arayüz indeksi (örn. "12")
    },
    "cloudflare": {
        "etkin": False,
        "url": "",                   # örn. "https://ag-gozlemci.<hesap>.workers.dev/ingest"
        "token": "",
        "gonderim_aralik_sn": 60,
        "paket_boyutu": 200
    },
    "panel": {
        "host": "127.0.0.1",
        "port": 8080
    },
    "saklama_gun": 30
}


def _birlestir(hedef, kaynak):
    for k, v in kaynak.items():
        if isinstance(v, dict) and isinstance(hedef.get(k), dict):
            _birlestir(hedef[k], v)
        else:
            hedef[k] = v
    return hedef


def ayarlari_yukle():
    ayar = copy.deepcopy(VARSAYILAN_AYARLAR)
    if os.path.exists(AYAR_DOSYASI):
        with open(AYAR_DOSYASI, "r", encoding="utf-8") as f:
            _birlestir(ayar, json.load(f))
    if not ayar["cihaz_adi"]:
        ayar["cihaz_adi"] = socket.gethostname()
    if not os.path.isabs(ayar["veritabani"]):
        ayar["veritabani"] = os.path.join(KOK, ayar["veritabani"])
    if not os.path.isabs(ayar["log_klasoru"]):
        ayar["log_klasoru"] = os.path.join(KOK, ayar["log_klasoru"])
    return ayar


def simdi_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")


SEMA = """
CREATE TABLE IF NOT EXISTS olcumler (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ts          REAL    NOT NULL,
    zaman       TEXT    NOT NULL,
    yontem      TEXT    NOT NULL,          -- ICMP | HTTPS | YOK
    hedef       TEXT,
    basarili    INTEGER NOT NULL,
    rtt_ms      REAL,
    tls_ms      REAL,
    kayip_orani REAL,
    esik_ms     REAL,
    anomali     INTEGER NOT NULL DEFAULT 0,
    gonderildi  INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS ix_olcumler_ts ON olcumler(ts);
CREATE INDEX IF NOT EXISTS ix_olcumler_gonderim ON olcumler(gonderildi, id);

CREATE TABLE IF NOT EXISTS aksiyon_kayitlari (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ts          REAL    NOT NULL,
    zaman       TEXT    NOT NULL,
    neden       TEXT    NOT NULL,          -- KESINTI | YUKSEK_GECIKME | YUKSEK_KAYIP
    mod         TEXT    NOT NULL,          -- SIMULASYON | GERCEK
    komut       TEXT,
    sonuc       TEXT    NOT NULL,          -- SIMULE | BASARILI | HATA | ATLANDI
    detay       TEXT,
    gonderildi  INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS ix_aksiyon_ts ON aksiyon_kayitlari(ts);
CREATE INDEX IF NOT EXISTS ix_aksiyon_gonderim ON aksiyon_kayitlari(gonderildi, id);

CREATE TABLE IF NOT EXISTS durum (
    anahtar     TEXT PRIMARY KEY,
    deger       TEXT,
    guncelleme  REAL
);
"""


def baglan(yol):
    """WAL modunda, düşük kaynaklı bir SQLite bağlantısı açar ve şemayı hazırlar."""
    con = sqlite3.connect(yol, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    con.execute("PRAGMA busy_timeout=10000")
    con.execute("PRAGMA cache_size=-2000")   # ~2 MB önbellek
    con.execute("PRAGMA temp_store=MEMORY")
    con.executescript(SEMA)
    return con
