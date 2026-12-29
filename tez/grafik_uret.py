import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#334155"
plt.rcParams["axes.linewidth"] = 0.8

OUT = "tez/sekiller"

# ------------------------------------------------------------------
# 1) Şekil 2.1: Sistem Mimarisi Blok Şeması
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5.2), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.2)
ax.axis("off")

ax.text(5, 4.9, "Hibrit Ağ Gözlemci — Sistem Mimarisi Blok Şeması",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0f172a")

def box(x, y, w, h, title, sub, fc, ec="#1e293b", tc="white", sc="#e2e8f0"):
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
                                  facecolor=fc, edgecolor=ec, linewidth=1.3)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h*0.64, title, ha="center", va="center", fontsize=9.5, fontweight="bold", color=tc)
    ax.text(x + w/2, y + h*0.28, sub, ha="center", va="center", fontsize=7.8, color=sc)

# İstemci Çerçevesi
client_bg = patches.FancyBboxPatch((0.25, 0.35), 5.65, 4.2, boxstyle="round,pad=0.05,rounding_size=0.15",
                                   facecolor="#f8fafc", edgecolor="#64748b", linestyle="--", linewidth=1.2)
ax.add_patch(client_bg)
ax.text(3.07, 4.35, "İstemci Düğümü (Windows / Kali Linux — Python Standart Kütüphane)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color="#334155")

box(0.5, 2.95, 2.3, 1.1, "gozlemci.py", "Hibrit ICMP / HTTPS-443\nEWMA Eşik + Aksiyon", "#1d4ed8")
box(3.3, 2.95, 2.35, 1.1, "ag_verileri.db", "SQLite 3 (WAL Modu)\nolcumler + aksiyonlar", "#0f766e")
box(0.5, 0.75, 2.3, 1.1, "Ağ Geçidi Yönetimi", "SIMULASYON / GERCEK\nroute / ip route", "#b45309")
box(3.3, 0.75, 2.35, 1.1, "app.py + panel.html", "Yerel Web Paneli\nhttp://127.0.0.1:8080", "#4338ca")

# Bulut Çerçevesi
cloud_bg = patches.FancyBboxPatch((6.35, 0.35), 3.4, 4.2, boxstyle="round,pad=0.05,rounding_size=0.15",
                                  facecolor="#eff6ff", edgecolor="#2563eb", linestyle="--", linewidth=1.2)
ax.add_patch(cloud_bg)
ax.text(8.05, 4.35, "Cloudflare Bulut Katmanı", ha="center", va="center",
        fontsize=8.8, fontweight="bold", color="#1e40af")

box(6.65, 2.95, 2.8, 1.1, "Cloudflare Worker", "POST /ingest (Bearer)\nGET /son · GET /saglik", "#0369a1")
box(6.65, 0.75, 2.8, 1.1, "Cloudflare D1 (SQLite)", "Merkezi Çoklu Cihaz DB\nUNIQUE (cihaz, yerel_id)", "#0e7490")

# Oklar
arr = dict(arrowstyle="-|>", color="#1e293b", lw=1.4, mutation_scale=13)
ax.annotate("", xy=(3.28, 3.5), xytext=(2.82, 3.5), arrowprops=arr)
ax.text(3.05, 3.72, "Yaz", ha="center", fontsize=7.5, color="#334155")

ax.annotate("", xy=(1.65, 1.88), xytext=(1.65, 2.92), arrowprops=arr)
ax.text(1.12, 2.4, "Anomali\nAksiyonu", ha="center", fontsize=7.3, color="#334155")

ax.annotate("", xy=(4.47, 1.88), xytext=(4.47, 2.92), arrowprops=arr)
ax.text(5.1, 2.4, "Salt-Okunur\nSorgu", ha="center", fontsize=7.3, color="#334155")

ax.annotate("", xy=(6.62, 3.5), xytext=(5.68, 3.5), arrowprops=dict(arrowstyle="-|>", color="#2563eb", lw=1.6, mutation_scale=14))
ax.text(6.15, 3.82, "HTTPS\n60 sn", ha="center", fontsize=7.5, fontweight="bold", color="#1d4ed8")

ax.annotate("", xy=(8.05, 1.88), xytext=(8.05, 2.92), arrowprops=arr)
ax.text(8.72, 2.4, "Toplu\nINSERT", ha="center", fontsize=7.3, color="#334155")

plt.tight_layout()
plt.savefig(f"{OUT}/sekil_2_1_mimari.png", dpi=300)
plt.close()

# ------------------------------------------------------------------
# 2) Şekil 2.2: Hibrit Ölçüm ve EWMA Anomali Tespit Akış Şeması
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 4.4), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.4)
ax.axis("off")

ax.text(5, 4.15, "Hibrit Ölçüm (ICMP → HTTPS/443) ve EWMA Anomali Tespit Veri Akışı",
        ha="center", va="center", fontsize=12, fontweight="bold", color="#0f172a")

box(0.25, 2.6, 1.75, 1.0, "1. ICMP Ping", "1.1.1.1 yokla\n(1000 ms)", "#1d4ed8")
box(2.4, 2.6, 2.0, 1.0, "2. HTTPS/443", "ICMP engelliyse\nTCP RTT + TLS", "#7c3aed")
box(4.85, 2.6, 2.2, 1.0, "3. EWMA Eşik", "Eşik = max(80ms,\nμ + 3·σ)", "#0f766e")
box(7.5, 2.6, 2.25, 1.0, "4. Aksiyon Kararı", "KESINTI / GECIKME\nYUKSEK_KAYIP", "#b45309")

box(2.4, 0.65, 2.0, 0.95, "Kayıp (YOK)", "İkisi de başarısız\nArdışık sayaç +1", "#dc2626")
box(4.85, 0.65, 2.2, 0.95, "SQLite WAL Kayıt", "olcumler +\naksiyon_kayitlari", "#334155")
box(7.5, 0.65, 2.25, 0.95, "Bulut Kuyruğu", "Cloudflare D1\n(gonderildi=1)", "#0369a1")

ax.annotate("", xy=(2.38, 3.1), xytext=(2.02, 3.1), arrowprops=arr)
ax.text(2.2, 3.32, "Hata", ha="center", fontsize=7.5, color="#dc2626")

ax.annotate("", xy=(4.83, 3.1), xytext=(4.42, 3.1), arrowprops=arr)
ax.text(4.62, 3.32, "RTT", ha="center", fontsize=7.5, color="#0f766e")

ax.annotate("", xy=(7.48, 3.1), xytext=(7.07, 3.1), arrowprops=arr)
ax.text(7.27, 3.32, "Aşım", ha="center", fontsize=7.5, color="#b45309")

ax.annotate("", xy=(3.4, 1.62), xytext=(3.4, 2.58), arrowprops=arr)
ax.text(3.85, 2.1, "Başarısız", ha="center", fontsize=7.2, color="#dc2626")

ax.annotate("", xy=(5.95, 1.62), xytext=(5.95, 2.58), arrowprops=arr)
ax.annotate("", xy=(4.83, 1.12), xytext=(4.42, 1.12), arrowprops=arr)
ax.annotate("", xy=(7.48, 1.12), xytext=(7.07, 1.12), arrowprops=arr)
ax.annotate("", xy=(8.62, 1.62), xytext=(8.62, 2.58), arrowprops=arr)

plt.tight_layout()
plt.savefig(f"{OUT}/sekil_2_2_akis.png", dpi=300)
plt.close()

# ------------------------------------------------------------------
# 3) Şekil 4.1: Ölçüm Yöntemi Dağılımı + Windows vs Kali Ortalama RTT
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=300)

yontemler = ["HTTPS/443\n(26.532)", "ICMP\n(4.238)", "Kayıp / YOK\n(1.031)"]
sayilar = [26532, 4238, 1031]
renkler = ["#7c3aed", "#2563eb", "#dc2626"]
bars = ax1.bar(yontemler, sayilar, color=renkler, width=0.55)
ax1.set_title("Ölçüm Yöntemlerinin Dağılımı (n = 31.801)", fontsize=10.5, fontweight="bold")
ax1.set_ylabel("Ölçüm Sayısı")
ax1.grid(axis="y", linestyle="--", alpha=0.4)
for b in bars:
    h = b.get_height()
    ax1.text(b.get_x() + b.get_width()/2, h + 500, f"%{h/31801*100:.1f}", ha="center", fontsize=8.8, fontweight="bold")

cihazlar = ["Windows (Gökmen)\nn = 31.792", "Kali Linux (kali)\nn = 474"]
ort_rtt = [68.58, 72.95]
bars2 = ax2.bar(cihazlar, ort_rtt, color=["#0f766e", "#0369a1"], width=0.45)
ax2.set_title("Cloudflare D1 — Cihazlara Göre Ort. RTT", fontsize=10.5, fontweight="bold")
ax2.set_ylabel("Ortalama RTT (ms)")
ax2.set_ylim(0, 95)
ax2.grid(axis="y", linestyle="--", alpha=0.4)
for b in bars2:
    h = b.get_height()
    ax2.text(b.get_x() + b.get_width()/2, h + 2.2, f"{h:.2f} ms", ha="center", fontsize=9, fontweight="bold")

plt.tight_layout()
plt.savefig(f"{OUT}/sekil_4_1_yontem.png", dpi=300)
plt.close()

# ------------------------------------------------------------------
# 4) Şekil 4.2: Gerçek Zaman Serisi RTT ve EWMA Dinamik Eşik
# ------------------------------------------------------------------
con = sqlite3.connect("sistem/ag_verileri.db")
rows = con.execute(
    "SELECT id, rtt_ms, esik_ms, anomali, yontem FROM olcumler "
    "WHERE rtt_ms IS NOT NULL AND rtt_ms < 500 ORDER BY id DESC LIMIT 300"
).fetchall()
con.close()
rows.reverse()

x = list(range(len(rows)))
rtts = [r[1] for r in rows]
esikler = [r[2] if r[2] is not None else 80.0 for r in rows]
anom_x = [i for i, r in enumerate(rows) if r[3]]
anom_y = [r[1] for r in rows if r[3]]

fig, ax = plt.subplots(figsize=(10, 4.0), dpi=300)
ax.plot(x, rtts, color="#7c3aed", lw=1.2, label="Ölçülen RTT (HTTPS/443)")
ax.plot(x, esikler, color="#d97706", lw=1.4, linestyle="--", label="EWMA Dinamik Eşik (ms)")
if anom_x:
    ax.scatter(anom_x, anom_y, color="#dc2626", s=24, zorder=5, label=f"Tespit Edilen Anomali ({len(anom_x)})")
ax.set_title("Gerçek Saha Verisi — Son 300 Ölçümde RTT ve EWMA Dinamik Eşik Takibi", fontsize=11, fontweight="bold")
ax.set_xlabel("Ölçüm Sırası (5 sn aralık)")
ax.set_ylabel("Gecikme / RTT (ms)")
ax.grid(True, linestyle="--", alpha=0.35)
ax.legend(loc="upper right", fontsize=8.5)
plt.tight_layout()
plt.savefig(f"{OUT}/sekil_4_2_rtt_zaman.png", dpi=300)
plt.close()

# ------------------------------------------------------------------
# 5) Şekil 4.3: Tetiklenen Aksiyon Türlerinin Dağılımı (n = 87)
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 4.0), dpi=300)
nedenler = ["YUKSEK_GECIKME", "KESINTI", "YUKSEK_KAYIP"]
adetler = [53, 29, 5]
renk3 = ["#d97706", "#dc2626", "#7c3aed"]
bars3 = ax.bar(nedenler, adetler, color=renk3, width=0.5)
ax.set_title("Tetiklenen Aksiyon Türlerinin Dağılımı (Toplam = 87)", fontsize=11, fontweight="bold")
ax.set_ylabel("Aksiyon Sayısı")
ax.set_ylim(0, 65)
ax.grid(axis="y", linestyle="--", alpha=0.4)
for b in bars3:
    h = b.get_height()
    ax.text(b.get_x() + b.get_width()/2, h + 1.5, f"{h} (%{h/87*100:.1f})", ha="center", fontsize=9, fontweight="bold")

plt.tight_layout()
plt.savefig(f"{OUT}/sekil_4_3_aksiyon.png", dpi=300)
plt.close()

print("GRAFIKLER_OK")
