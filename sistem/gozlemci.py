"""gozlemci.py - Ağ gecikmesi (RTT) / paket kaybı gözlemcisi.

* Hibrit ölçüm: önce ICMP (ping) ile 1.1.1.1 yoklanır; ICMP engelliyse
  (ör. eduroam) otomatik olarak HTTPS/443 üzerinden RTT ölçülür ve belirli
  aralıklarla ICMP'nin yeniden açılıp açılmadığı denenir.
* Dinamik eşik (EWMA ortalama + k*sigma) ve ardışık hata takibi ile anomali tespiti.
* Anomalide SIMULASYON (varsayılan) veya GERCEK modda gateway aksiyonu.
* Her şey ag_verileri.db'ye (WAL) yazılır, arka plan iş parçacığı Cloudflare'e kuyruklu gönderir.

Kullanım:
    python gozlemci.py          # sürekli çalış (servis/görev olarak)
    python gozlemci.py --test   # tek seferlik ICMP + HTTPS testi yap ve çık
"""
import argparse
import collections
import json
import logging
import logging.handlers
import math
import os
import platform
import re
import signal
import socket
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

from ortak import ayarlari_yukle, baglan, simdi_iso

WINDOWS = platform.system() == "Windows"
PENCERESIZ = 0x08000000 if WINDOWS else 0   # CREATE_NO_WINDOW: ping penceresi açılmasın
log = logging.getLogger("gozlemci")
dur_olayi = threading.Event()


# --------------------------------------------------------------------------- #
# Yardımcılar
# --------------------------------------------------------------------------- #
def komut_calistir(args, zaman_asimi_sn):
    p = subprocess.run(
        args,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=zaman_asimi_sn,
        creationflags=PENCERESIZ,
    )
    kodlama = "oem" if WINDOWS else "utf-8"
    return p.returncode, p.stdout.decode(kodlama, errors="ignore")


def oncelik_dusur():
    """Süreci düşük öncelikli yap (CPU'yu kullanıcıdan çalmasın)."""
    try:
        if WINDOWS:
            import ctypes
            BELOW_NORMAL_PRIORITY_CLASS = 0x00004000
            k32 = ctypes.windll.kernel32
            k32.SetPriorityClass(k32.GetCurrentProcess(), BELOW_NORMAL_PRIORITY_CLASS)
        else:
            os.nice(10)
    except Exception:  # pragma: no cover
        pass


def log_kur(klasor):
    os.makedirs(klasor, exist_ok=True)
    log.setLevel(logging.INFO)
    bicim = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    dosya = logging.handlers.RotatingFileHandler(
        os.path.join(klasor, "gozlemci.log"), maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    dosya.setFormatter(bicim)
    log.addHandler(dosya)
    if sys.stderr is not None:   # pythonw ile çalışırken stderr yoktur
        konsol = logging.StreamHandler()
        konsol.setFormatter(bicim)
        log.addHandler(konsol)


# --------------------------------------------------------------------------- #
# Ölçüm yöntemleri
# --------------------------------------------------------------------------- #
_RTT_DESENI = re.compile(r"[=<]\s*(\d+(?:[.,]\d+)?)\s*ms", re.IGNORECASE)


def icmp_olc(hedef, zaman_asimi_ms):
    """Sistem ping komutuyla tek ICMP yoklaması. Yönetici yetkisi gerekmez.
    Dönüş: (basarili, rtt_ms)"""
    if WINDOWS:
        args = ["ping", "-n", "1", "-w", str(int(zaman_asimi_ms)), hedef]
    else:
        args = ["ping", "-n", "-c", "1", "-W", str(max(1, math.ceil(zaman_asimi_ms / 1000))), hedef]
    t0 = time.perf_counter()
    try:
        kod, cikti = komut_calistir(args, zaman_asimi_ms / 1000 + 3)
    except (subprocess.TimeoutExpired, OSError) as e:
        log.debug("ICMP hata: %s", e)
        return False, None
    gecen = (time.perf_counter() - t0) * 1000
    # Windows "Hedef ana bilgisayara ulaşılamıyor" durumunda da 0 dönebilir; TTL kontrolü şart.
    if kod != 0 or "TTL=" not in cikti.upper():
        return False, None
    m = _RTT_DESENI.search(cikti)
    rtt = float(m.group(1).replace(",", ".")) if m else gecen
    return True, rtt


_TLS_BAGLAMI = None


def https_olc(hedef, port, sni, zaman_asimi_ms, tls_olc=True):
    """TCP/443 bağlantı kurulum süresi = 1 RTT (ICMP'ye en yakın değer).
    İsteğe bağlı olarak TLS el sıkışma süresini de ölçer.
    Dönüş: (basarili, rtt_ms, tls_ms)"""
    global _TLS_BAGLAMI
    zaman_asimi = zaman_asimi_ms / 1000
    t0 = time.perf_counter()
    try:
        s = socket.create_connection((hedef, port), timeout=zaman_asimi)
    except OSError as e:
        log.debug("HTTPS/TCP hata: %s", e)
        return False, None, None
    rtt = (time.perf_counter() - t0) * 1000
    tls_ms = None
    try:
        if tls_olc:
            if _TLS_BAGLAMI is None:
                _TLS_BAGLAMI = ssl.create_default_context()
            t1 = time.perf_counter()
            try:
                ss = _TLS_BAGLAMI.wrap_socket(s, server_hostname=sni)
                tls_ms = (time.perf_counter() - t1) * 1000
                ss.close()
            except (ssl.SSLError, OSError) as e:
                # Kurum ağlarında TLS araya girme (proxy) olabilir; TCP RTT yine geçerlidir.
                log.debug("TLS el sıkışma hatası: %s", e)
    finally:
        try:
            s.close()
        except OSError:
            pass
    return True, rtt, tls_ms


def yerel_ip_bul(hedef="1.1.1.1", port=443):
    """Dış hedefe giden yerel çıkış IP'sini döndürür (ağ paketi göndermez)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect((hedef, port))
            return s.getsockname()[0]
    except OSError:
        return ""


class HibritOlcer:
    """ICMP -> HTTPS otomatik geçişli ölçer."""

    def __init__(self, a):
        self.a = a
        self.mod = "ICMP"
        self.icmp_hata = 0
        self.son_icmp_deneme = 0.0
        self.son_yerel_ip = yerel_ip_bul(a["icmp_hedef"], a["https_port"])

    def _ag_degisimi_kontrol(self):
        a = self.a
        yeni_ip = yerel_ip_bul(a["icmp_hedef"], a["https_port"])
        if yeni_ip != self.son_yerel_ip:
            onceki = self.son_yerel_ip or "-"
            self.son_yerel_ip = yeni_ip
            if yeni_ip:
                onceki_mod = self.mod
                self.mod = "ICMP"
                self.icmp_hata = 0
                if onceki_mod != "ICMP":
                    log.info("Ağ değişikliği algılandı (%s -> %s). İlk ölçüm ICMP ile yapılacak.", onceki, yeni_ip)
                else:
                    log.debug("Ağ değişikliği algılandı (%s -> %s). ICMP hata sayacı sıfırlandı.", onceki, yeni_ip)

    def olc(self):
        self._ag_degisimi_kontrol()
        a = self.a
        if self.mod == "ICMP":
            ok, rtt = icmp_olc(a["icmp_hedef"], a["icmp_zaman_asimi_ms"])
            self.son_icmp_deneme = time.time()
            if ok:
                self.icmp_hata = 0
                return {"yontem": "ICMP", "hedef": a["icmp_hedef"], "basarili": True, "rtt_ms": rtt, "tls_ms": None}
            self.icmp_hata += 1
            ok2, rtt2, tls = https_olc(a["https_hedef"], a["https_port"], a["https_sni"],
                                       a["https_zaman_asimi_ms"], a["tls_el_sikisma"])
            if ok2 and self.icmp_hata >= a["icmp_gecis_hata_sayisi"]:
                self.mod = "HTTPS"
                log.warning("ICMP yanıt vermiyor (muhtemelen engelli). HTTPS/%s moduna geçildi.", a["https_port"])
            if ok2:
                return {"yontem": "HTTPS", "hedef": a["https_hedef"], "basarili": True, "rtt_ms": rtt2, "tls_ms": tls}
            return {"yontem": "YOK", "hedef": a["icmp_hedef"], "basarili": False, "rtt_ms": None, "tls_ms": None}

        # HTTPS modu: periyodik olarak ICMP açıldı mı kontrol et
        if time.time() - self.son_icmp_deneme >= a["icmp_tekrar_kontrol_sn"]:
            self.son_icmp_deneme = time.time()
            ok, rtt = icmp_olc(a["icmp_hedef"], a["icmp_zaman_asimi_ms"])
            if ok:
                self.mod = "ICMP"
                self.icmp_hata = 0
                log.info("ICMP yeniden yanıt veriyor. ICMP moduna dönüldü.")
                return {"yontem": "ICMP", "hedef": a["icmp_hedef"], "basarili": True, "rtt_ms": rtt, "tls_ms": None}
        ok, rtt, tls = https_olc(a["https_hedef"], a["https_port"], a["https_sni"],
                                 a["https_zaman_asimi_ms"], a["tls_el_sikisma"])
        if ok:
            return {"yontem": "HTTPS", "hedef": a["https_hedef"], "basarili": True, "rtt_ms": rtt, "tls_ms": tls}
        # HTTPS de başarısızsa bir de ICMP dene (tam kesinti mi yoksa sadece 443 mü?)
        ok, rtt = icmp_olc(a["icmp_hedef"], a["icmp_zaman_asimi_ms"])
        if ok:
            self.mod = "ICMP"
            self.icmp_hata = 0
            return {"yontem": "ICMP", "hedef": a["icmp_hedef"], "basarili": True, "rtt_ms": rtt, "tls_ms": None}
        return {"yontem": "YOK", "hedef": a["https_hedef"], "basarili": False, "rtt_ms": None, "tls_ms": None}


# --------------------------------------------------------------------------- #
# Anomali tespiti
# --------------------------------------------------------------------------- #
class _Istatistik:
    def __init__(self):
        self.n = 0
        self.ort = None
        self.var = 0.0

    def ekle(self, x, alfa):
        self.n += 1
        if self.ort is None:
            self.ort = x
            return
        fark = x - self.ort
        self.ort += alfa * fark
        self.var = (1 - alfa) * (self.var + alfa * fark * fark)


class AnomaliDedektoru:
    """EWMA tabanlı dinamik eşik + ardışık anomali/kayıp + kayan pencere kayıp oranı.
    ICMP ve HTTPS RTT'leri farklı olabileceği için her yöntemin istatistiği ayrı tutulur."""

    def __init__(self, a):
        self.a = a
        self.ist = collections.defaultdict(_Istatistik)
        self.pencere = collections.deque(maxlen=a["kayip_pencere"])
        self.ardisik_anomali = 0
        self.ardisik_kayip = 0

    def esik(self, yontem):
        a, s = self.a, self.ist[yontem]
        if s.n < a["isinma_ornek_sayisi"]:
            return float(a["isinma_esik_ms"])
        min_esik = float(a["min_esik_ms"])
        dinamik = max(min_esik, s.ort + a["sigma_katsayi"] * math.sqrt(s.var))
        tavan_k = float(a.get("tavan_katsayi", 0) or 0)
        if tavan_k > 0:
            tavan = max(min_esik, tavan_k * s.ort)
            return min(dinamik, tavan)
        return dinamik

    def guncelle(self, olcum):
        """Dönüş: (esik_ms, anomali, kayip_orani, tetik_nedeni|None)"""
        a = self.a
        basarili = olcum["basarili"]
        self.pencere.append(0 if basarili else 1)
        kayip_orani = sum(self.pencere) / len(self.pencere)
        neden = None
        esik = None

        if not basarili:
            anomali = True
            self.ardisik_kayip += 1
            if self.ardisik_kayip >= a["ardisik_kayip"]:
                neden = "KESINTI"
        else:
            self.ardisik_kayip = 0
            yontem, rtt = olcum["yontem"], olcum["rtt_ms"]
            esik = self.esik(yontem)
            anomali = rtt > esik
            s = self.ist[yontem]
            if anomali:
                self.ardisik_anomali += 1
                if s.n < a["isinma_ornek_sayisi"]:
                    s.ekle(rtt, a["ewma_alfa"])
            else:
                self.ardisik_anomali = 0
                s.ekle(rtt, a["ewma_alfa"])   # temel çizgiyi anomalilerle kirletme
            if self.ardisik_anomali >= a["ardisik_anomali"]:
                neden = "YUKSEK_GECIKME"

        if (neden is None and len(self.pencere) == self.pencere.maxlen
                and kayip_orani >= a["kayip_orani_esik"]):
            neden = "YUKSEK_KAYIP"
        return esik, anomali, kayip_orani, neden

    def sifirla(self):
        self.ardisik_anomali = 0
        self.ardisik_kayip = 0
        self.pencere.clear()


# --------------------------------------------------------------------------- #
# Otonom gateway aksiyonu
# --------------------------------------------------------------------------- #
def varsayilan_gateway_bul():
    try:
        if WINDOWS:
            _, cikti = komut_calistir(["route", "print", "-4", "0.0.0.0"], 10)
            m = re.search(r"^\s*0\.0\.0\.0\s+0\.0\.0\.0\s+(\d+\.\d+\.\d+\.\d+)", cikti, re.M)
        else:
            _, cikti = komut_calistir(["ip", "route", "show", "default"], 10)
            m = re.search(r"default via (\d+\.\d+\.\d+\.\d+)", cikti)
        return m.group(1) if m else ""
    except Exception as e:
        log.debug("Gateway bulunamadı: %s", e)
        return ""


class AksiyonYoneticisi:
    def __init__(self, a, con):
        self.a = a
        self.con = con
        self.mod = a["mod"].upper()
        if self.mod not in ("SIMULASYON", "GERCEK"):
            self.mod = "SIMULASYON"
        self.birincil = a["birincil_gateway"] or varsayilan_gateway_bul()
        self.yedek = a["yedek_gateway"]
        self.aktif = self.birincil
        self.son_aksiyon = 0.0
        log.info("Aksiyon modu=%s birincil_gw=%s yedek_gw=%s", self.mod, self.birincil or "-", self.yedek or "-")

    def _komut(self, gw):
        if WINDOWS:
            k = ["route", "change", "0.0.0.0", "mask", "0.0.0.0", gw]
            if self.a["arayuz"]:
                k += ["if", str(self.a["arayuz"])]
        else:
            k = ["ip", "route", "replace", "default", "via", gw]
            if self.a["arayuz"]:
                k += ["dev", self.a["arayuz"]]
        return k

    def tetikle(self, neden, detay):
        simdi = time.time()
        if simdi - self.son_aksiyon < self.a["bekleme_sn"]:
            return False
        self.son_aksiyon = simdi
        komut_str = None
        if not (self.birincil and self.yedek):
            sonuc = "ATLANDI"
            detay += " | yedek_gateway tanımlı değil"
        else:
            hedef_gw = self.yedek if self.aktif == self.birincil else self.birincil
            komut = self._komut(hedef_gw)
            komut_str = " ".join(komut)
            if self.mod == "GERCEK":
                try:
                    kod, cikti = komut_calistir(komut, 15)
                    sonuc = "BASARILI" if kod == 0 else "HATA"
                    if kod == 0:
                        self.aktif = hedef_gw
                    detay += " | " + cikti.strip()[:300]
                except Exception as e:
                    sonuc = "HATA"
                    detay += f" | {e}"
            else:
                sonuc = "SIMULE"
                self.aktif = hedef_gw   # simülasyonda da sırayla birincil/yedek arasında gidip gelsin
        self.con.execute(
            "INSERT INTO aksiyon_kayitlari(ts, zaman, neden, mod, komut, sonuc, detay) VALUES (?,?,?,?,?,?,?)",
            (simdi, simdi_iso(), neden, self.mod, komut_str, sonuc, detay))
        self.con.commit()
        log.warning("AKSIYON neden=%s mod=%s sonuc=%s komut=%s", neden, self.mod, sonuc, komut_str)
        return True


# --------------------------------------------------------------------------- #
# Cloudflare'e kuyruklu gönderim
# --------------------------------------------------------------------------- #
class BulutGonderici(threading.Thread):
    OLCUM_ALANLARI = "id, zaman, yontem, hedef, basarili, rtt_ms, tls_ms, kayip_orani, esik_ms, anomali"
    AKSIYON_ALANLARI = "id, zaman, neden, mod, komut, sonuc, detay"

    def __init__(self, ayar):
        super().__init__(name="BulutGonderici", daemon=True)
        self.db = ayar["veritabani"]
        self.cihaz = ayar["cihaz_adi"]
        self.c = ayar["cloudflare"]

    def run(self):
        con = baglan(self.db)
        aralik = self.c["gonderim_aralik_sn"]
        bekle = 10
        while not dur_olayi.wait(bekle):
            try:
                # Kuyruk boşalana kadar paket paket gönder
                while self._gonder(con) and not dur_olayi.is_set():
                    pass
                bekle = aralik
            except Exception as e:
                bekle = min(max(bekle, aralik) * 2, 900)   # üstel geri çekilme
                log.warning("Cloudflare gönderimi başarısız (%s). %d sn sonra tekrar.", e, bekle)
        con.close()

    def _gonder(self, con):
        n = self.c["paket_boyutu"]
        olc = con.execute(f"SELECT {self.OLCUM_ALANLARI} FROM olcumler WHERE gonderildi=0 ORDER BY id LIMIT ?", (n,)).fetchall()
        aks = con.execute(f"SELECT {self.AKSIYON_ALANLARI} FROM aksiyon_kayitlari WHERE gonderildi=0 ORDER BY id LIMIT ?", (n,)).fetchall()
        if not olc and not aks:
            return False
        govde = json.dumps({
            "cihaz": self.cihaz,
            "olcumler": [dict(r) for r in olc],
            "aksiyonlar": [dict(r) for r in aks],
        }).encode("utf-8")
        istek = urllib.request.Request(self.c["url"], data=govde, method="POST", headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + self.c["token"],
            "User-Agent": "ag-gozlemci/1.0",
        })
        with urllib.request.urlopen(istek, timeout=20) as yanit:
            if yanit.status // 100 != 2:
                raise RuntimeError(f"HTTP {yanit.status}")
        for tablo, satirlar in (("olcumler", olc), ("aksiyon_kayitlari", aks)):
            if satirlar:
                ids = [r["id"] for r in satirlar]
                con.execute(f"UPDATE {tablo} SET gonderildi=1 WHERE id IN ({','.join('?' * len(ids))})", ids)
        con.commit()
        log.info("Cloudflare'e gönderildi: %d ölçüm, %d aksiyon", len(olc), len(aks))
        return len(olc) == n or len(aks) == n


# --------------------------------------------------------------------------- #
# Ana döngü
# --------------------------------------------------------------------------- #
def tek_ornek_kilidi(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", port))
        s.listen(1)
    except OSError:
        return None
    return s


def durum_yaz(con, veri):
    con.execute("INSERT INTO durum(anahtar, deger, guncelleme) VALUES('gozlemci', ?, ?) "
                "ON CONFLICT(anahtar) DO UPDATE SET deger=excluded.deger, guncelleme=excluded.guncelleme",
                (json.dumps(veri, ensure_ascii=False), time.time()))


def calis(ayar):
    kilit = tek_ornek_kilidi(ayar["kilit_portu"])
    if kilit is None:
        log.error("Başka bir gozlemci zaten çalışıyor (port %s). Çıkılıyor.", ayar["kilit_portu"])
        return 1

    oncelik_dusur()
    con = baglan(ayar["veritabani"])
    olcer = HibritOlcer(ayar["olcum"])
    dedektor = AnomaliDedektoru(ayar["anomali"])
    aksiyon = AksiyonYoneticisi(ayar["aksiyon"], con)

    c = ayar["cloudflare"]
    if c["etkin"] and c["url"]:
        BulutGonderici(ayar).start()
        log.info("Cloudflare gönderimi etkin: %s", c["url"])
    else:
        log.info("Cloudflare gönderimi kapalı (ayarlar.json > cloudflare).")

    aralik = ayar["olcum"]["aralik_sn"]
    son_temizlik = 0.0
    log.info("Gözlemci başladı. Cihaz=%s aralık=%ss", ayar["cihaz_adi"], aralik)

    while not dur_olayi.is_set():
        dongu_basi = time.monotonic()
        try:
            o = olcer.olc()
            esik, anomali, kayip_orani, neden = dedektor.guncelle(o)
            ts = time.time()
            con.execute(
                "INSERT INTO olcumler(ts, zaman, yontem, hedef, basarili, rtt_ms, tls_ms, kayip_orani, esik_ms, anomali) "
                "VALUES (?,?,?,?,?,?,?,?,?,?)",
                (ts, simdi_iso(), o["yontem"], o["hedef"], int(o["basarili"]), o["rtt_ms"], o["tls_ms"],
                 kayip_orani, esik, int(anomali)))
            durum_yaz(con, {
                "olcum_modu": olcer.mod, "son_yontem": o["yontem"], "son_rtt_ms": o["rtt_ms"],
                "esik_ms": esik, "kayip_orani": kayip_orani, "aksiyon_modu": aksiyon.mod,
                "aktif_gateway": aksiyon.aktif, "birincil_gateway": aksiyon.birincil,
                "yedek_gateway": aksiyon.yedek, "cihaz": ayar["cihaz_adi"], "aralik_sn": aralik,
            })
            con.commit()

            if neden:
                detay = (f"yontem={o['yontem']} rtt={o['rtt_ms']} esik={esik} "
                         f"kayip_orani={kayip_orani:.2f}")
                if aksiyon.tetikle(neden, detay):
                    dedektor.sifirla()

            if ts - son_temizlik > 3600:   # saatte bir eski kayıtları temizle
                son_temizlik = ts
                sinir = ts - ayar["saklama_gun"] * 86400
                con.execute("DELETE FROM olcumler WHERE ts < ?", (sinir,))
                con.execute("DELETE FROM aksiyon_kayitlari WHERE ts < ?", (sinir,))
                con.commit()
        except Exception:
            log.exception("Döngü hatası")
        kalan = aralik - (time.monotonic() - dongu_basi)
        dur_olayi.wait(max(0.1, kalan))

    con.close()
    kilit.close()
    log.info("Gözlemci durduruldu.")
    return 0


def test_et(ayar):
    a = ayar["olcum"]
    print(f"ICMP  -> {a['icmp_hedef']} : ", end="", flush=True)
    ok, rtt = icmp_olc(a["icmp_hedef"], a["icmp_zaman_asimi_ms"])
    print(f"{rtt:.1f} ms" if ok else "YANIT YOK (engelli olabilir)")
    print(f"HTTPS -> {a['https_hedef']}:{a['https_port']} : ", end="", flush=True)
    ok, rtt, tls = https_olc(a["https_hedef"], a["https_port"], a["https_sni"], a["https_zaman_asimi_ms"], a["tls_el_sikisma"])
    if ok:
        print(f"TCP RTT {rtt:.1f} ms" + (f", TLS el sıkışma {tls:.1f} ms" if tls is not None else ", TLS ölçülemedi"))
    else:
        print("BAĞLANTI YOK")
    print("Varsayılan gateway:", varsayilan_gateway_bul() or "bulunamadı")
    return 0


def main():
    p = argparse.ArgumentParser(description="Ağ RTT / paket kaybı gözlemcisi")
    p.add_argument("--test", action="store_true", help="tek seferlik ölçüm testi yap ve çık")
    args = p.parse_args()
    ayar = ayarlari_yukle()
    if args.test:
        return test_et(ayar)
    log_kur(ayar["log_klasoru"])
    for sinyal in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sinyal, lambda *_: dur_olayi.set())
        except (ValueError, OSError):
            pass
    return calis(ayar)


if __name__ == "__main__":
    sys.exit(main())
