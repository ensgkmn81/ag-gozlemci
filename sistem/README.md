# Ağ Gözlemci (gozlemci.py + app.py + SQLite + Cloudflare)

İstemci bilgisayarda arka planda çalışıp ağ gecikmesini (RTT) ve paket kaybını izler,
anomali/kesintide gateway aksiyonu üretir, her şeyi `ag_verileri.db`'ye yazar ve Cloudflare'e raporlar.
**Yalnızca Python standart kütüphanesi** kullanılır — `pip install` gerekmez.

## Dosyalar
| Dosya | Görev |
|---|---|
| `gozlemci.py` | Ölçüm + anomali + aksiyon döngüsü, Cloudflare gönderici (arka plan iş parçacığı) |
| `app.py` + `static/panel.html` | Yerel panel (http://127.0.0.1:8080), DB'yi sadece okur |
| `ortak.py` | Ayar yükleme, SQLite şeması (WAL) |
| `ayarlar.json` | Tüm ayarlar |
| `cloudflare/` | Worker (`src/index.js`), D1 şeması (`schema.sql`), `wrangler.toml` |
| `kurulum/` | Windows Görev Zamanlayıcı ve Linux systemd kurulum betikleri |

## Hibrit ölçüm (ICMP → HTTPS/443)
1. Her turda önce `ping` ile `1.1.1.1` yoklanır (yönetici yetkisi gerekmez).
2. ICMP yanıt vermezse aynı turda HTTPS/443'e TCP bağlantısı kurulur; **bağlantı kurulum süresi = 1 RTT**
   (ping'e en yakın değer). TLS el sıkışma süresi ayrıca `tls_ms` olarak kaydedilir.
3. Art arda `icmp_gecis_hata_sayisi` kez ICMP düşüp HTTPS çalışıyorsa **HTTPS moduna** geçilir (eduroam vb.).
4. HTTPS modunda her `icmp_tekrar_kontrol_sn` saniyede bir ICMP yeniden denenir; açıldıysa ICMP'ye dönülür.
5. İkisi de başarısızsa ölçüm `YOK` / kayıp olarak işlenir.

ICMP ve HTTPS RTT'leri farklı olabileceğinden dinamik eşik istatistikleri her yöntem için ayrı tutulur.

## Anomali ve aksiyon
- Dinamik eşik: `max(min_esik_ms, EWMA_ortalama + sigma_katsayi × EWMA_std)`
  (ilk `isinma_ornek_sayisi` örnekte sabit `isinma_esik_ms`).
- Tetikleyiciler: `KESINTI` (art arda kayıp), `YUKSEK_GECIKME` (art arda eşik aşımı),
  `YUKSEK_KAYIP` (kayan penceredeki kayıp oranı).
- Aksiyon: varsayılan gateway ↔ `yedek_gateway` arasında geçiş.
  - `SIMULASYON` (varsayılan): komut sadece `aksiyon_kayitlari` tablosuna yazılır, çalıştırılmaz.
  - `GERCEK`: `route change ...` (Windows) / `ip route replace ...` (Linux) çalıştırılır — **yönetici/root gerekir**.
- İki aksiyon arasında en az `bekleme_sn` beklenir. `yedek_gateway` boşsa aksiyon `ATLANDI` olarak kaydedilir.

## Hızlı başlangıç (Windows)
```powershell
python gozlemci.py --test     # ICMP ve HTTPS tek seferlik test
python gozlemci.py            # elle çalıştır (Ctrl+C ile durur)
python app.py                 # ayrı terminalde panel -> http://127.0.0.1:8080
```
Açılışta otomatik, penceresiz ve düşük öncelikli çalışması için:
```powershell
powershell -ExecutionPolicy Bypass -File kurulum\windows_kur.ps1            # SIMULASYON için yeterli
powershell -ExecutionPolicy Bypass -File kurulum\windows_kur.ps1 -Yonetici  # GERCEK mod (yönetici PowerShell)
powershell -ExecutionPolicy Bypass -File kurulum\windows_kaldir.ps1         # kaldırma
```
Log: `logs\gozlemci.log` (1 MB × 3 dosya, döner).

## Linux
```bash
sudo ./kurulum/linux_kur.sh            # systemd servisleri (Nice, CPUQuota=5%, MemoryMax)
sudo ./kurulum/linux_kur.sh --gercek   # GERCEK mod için CAP_NET_ADMIN
```

## Cloudflare
```bash
cd cloudflare
npx wrangler d1 create ag-gozlemci-db                  # database_id'yi wrangler.toml'a yaz
npx wrangler d1 execute ag-gozlemci-db --remote --file=schema.sql
npx wrangler secret put API_TOKEN                      # uzun rastgele bir değer
npx wrangler deploy
```
Sonra `ayarlar.json`:
```json
"cloudflare": { "etkin": true, "url": "https://ag-gozlemci.<hesap>.workers.dev/ingest", "token": "<API_TOKEN>" }
```
Kayıtlar `gonderildi=0` olarak kuyrukta bekler; gönderim başarısız olursa üstel geri çekilmeyle tekrar denenir.
Worker `(cihaz, yerel_id)` UNIQUE olduğu için tekrar gönderimler çift kayıt oluşturmaz.
Kontrol: `GET /son?cihaz=<ad>` (aynı Bearer token ile).

## Kaynak tüketimi
5 sn aralıkla tur başına bir `ping` süreci veya bir TCP bağlantısı; arada uyku. Süreç düşük öncelikli
(Windows: BELOW_NORMAL, Linux: nice 10), SQLite WAL + `synchronous=NORMAL`, ~2 MB önbellek.
Eski kayıtlar `saklama_gun` sonra silinir.
