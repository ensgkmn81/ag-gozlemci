import os
import docx
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc = Document()

# Sayfa kenar boşlukları (Düzce Üniv. Tez Yazım Kılavuzu: Sol 3.5 cm, Sağ/Üst/Alt 2.5 cm)
for sec in doc.sections:
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(3.5)
    sec.right_margin = Cm(2.5)

# Varsayılan stil: Times New Roman 12 pt, 1.5 satır aralığı
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)

def add_page_number(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)

add_page_number(doc.sections[0])

def h1(text, page_break=True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    return p

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p

def h3(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.bold = True
    r.italic = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p

def body(text, bold_prefix=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p

def add_figure(img_path, caption, width_in=5.8):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.add_run().add_picture(img_path, width=Inches(width_in))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(10)
    rc = p_cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(10.5)

def add_table(caption, headers, rows):
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    rc = p_cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(10.5)
    rc.bold = True

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = tbl.rows[0].cells[i]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.rows[r_idx + 1].cells[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

# ==============================================================================
# KAPAK SAYFASI
# ==============================================================================
if os.path.exists("tez/sekiller/duzce_logo.png"):
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.add_run().add_picture("tez/sekiller/duzce_logo.png", width=Inches(5.4))

def cover_line(text, size=12, bold=False, space_before=6, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.bold = bold
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)

cover_line("2026-2027 AKADEMİK YILI\nGÜZ DÖNEMİ", 12, True, 24, 18)
cover_line("BM401 BİLGİSAYAR MÜHENDİSLİĞİ PROJE TASARIMI", 13, False, 12, 18)
cover_line("Ders Sorumlusu:", 12, True, 12, 2)
cover_line("Dr. Öğr. Üyesi Büşra TAKGİL", 12, False, 0, 28)
cover_line(
    "HİBRİT AĞ GECİKMESİ İZLEME, EWMA TABANLI DİNAMİK\n"
    "ANOMALİ TESPİTİ VE OTOMATİK AĞ GEÇİDİ YÖNLENDİRME SİSTEMİ",
    14, True, 16, 48
)
cover_line("Hazırlayan:", 12, True, 24, 2)
cover_line("Enes GÖKMEN", 12, False, 0, 12)
cover_line("Öğrenci No:", 12, True, 6, 2)
cover_line("231002011", 12, False, 0, 6)

# ==============================================================================
# BEYAN
# ==============================================================================
h1("BEYAN")
body(
    "Bu tez çalışmasının kendi çalışmam olduğunu, tezin planlanmasından yazımına kadar "
    "bütün aşamalarda etik dışı davranışımın olmadığını, bu tezdeki bütün bilgileri akademik "
    "ve etik kurallar içinde elde ettiğimi, bu tez çalışmasıyla elde edilmeyen bütün bilgi ve "
    "yorumlara kaynak gösterdiğimi ve bu kaynakları da kaynaklar listesine aldığımı, yine bu "
    "tezin çalışılması ve yazımı sırasında patent ve telif haklarını ihlal edici bir davranışımın "
    "olmadığını beyan ederim."
)
p_sig = doc.add_paragraph()
p_sig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p_sig.paragraph_format.space_before = Pt(36)
r = p_sig.add_run("29 Aralık 2026\n\n(İmza)\nEnes GÖKMEN")
r.font.name = "Times New Roman"
r.font.size = Pt(12)

# ==============================================================================
# ÜRETKEN YAPAY ZEKA KULLANIM BEYANI
# ==============================================================================
h1("ÜRETKEN YAPAY ZEKA KULLANIM BEYANI")
body(
    "Bu tez çalışmasını hazırlarken üretken yapay zekâ araçlarından (Gemini) destek aldığımı "
    "beyan ederim. Tezimin hazırlığı aşamasında üretken yapay zekâ programlarından; akademik "
    "ifade düzenleme, İngilizce özet (Abstract) kontrolü, yazılım hata ayıklama ve belge "
    "biçimlendirme desteği aldım. Üretken yapay zekâ programlarından aldığım bilgilerin "
    "doğruluğunu kontrol ettiğimi ve tüm deneysel ölçümlerin gerçek sistem üzerinden elde "
    "edildiğini bildiririm."
)
body(
    "Herhangi bir zamanda, çalışmamla ilgili yaptığım bu beyana aykırı bir durumun saptanması "
    "durumunda, ortaya çıkacak tüm ahlaki ve hukuki sonuçları kabul ettiğimi bildiririm."
)
p_sig2 = doc.add_paragraph()
p_sig2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p_sig2.paragraph_format.space_before = Pt(36)
r2 = p_sig2.add_run("29 Aralık 2026\n\n(İmza)\nEnes GÖKMEN")
r2.font.name = "Times New Roman"
r2.font.size = Pt(12)

# ==============================================================================
# TEŞEKKÜR
# ==============================================================================
h1("TEŞEKKÜR")
body(
    "Lisans öğrenimimde ve bu proje tasarımı çalışmasının hazırlanmasında gösterdiği değerli "
    "rehberlik, destek ve katkılarından dolayı ders sorumlum ve danışmanım Dr. Öğr. Üyesi "
    "Büşra TAKGİL'e en içten dileklerimle teşekkür ederim."
)
body(
    "Eğitim hayatım boyunca maddi ve manevi desteklerini hiçbir zaman esirgemeyen sevgili "
    "aileme ve çalışma süresince fikir alışverişinde bulunduğum arkadaşlarıma sonsuz "
    "teşekkürlerimi sunarım."
)
p_t = doc.add_paragraph()
p_t.paragraph_format.space_before = Pt(36)
rt = p_t.add_run("29 Aralık 2026\t\t\t\t\t\t\tEnes GÖKMEN")
rt.font.name = "Times New Roman"
rt.font.size = Pt(12)

# ==============================================================================
# İÇİNDEKİLER, ŞEKİL LİSTESİ, ÇİZELGE LİSTESİ
# ==============================================================================
h1("İÇİNDEKİLER")
toc_items = [
    "BEYAN",
    "ÜRETKEN YAPAY ZEKA KULLANIM BEYANI",
    "TEŞEKKÜR",
    "ŞEKİL LİSTESİ",
    "ÇİZELGE LİSTESİ",
    "KISALTMALAR",
    "SİMGELER",
    "ÖZET",
    "ABSTRACT",
    "1. GİRİŞ",
    "   1.1. Problemin Tanımı",
    "   1.2. Sistematik Literatür Özeti (PRISMA Yaklaşımı)",
    "   1.3. Tezin Amacı ve Literatüre Katkısı",
    "2. MATERYAL VE YÖNTEM",
    "   2.1. Sistem Mimarisi",
    "   2.2. Hibrit Ölçüm Yöntemi (ICMP → HTTPS/443)",
    "   2.3. EWMA Dinamik Eşik ve Anomali Tespiti",
    "   2.4. Otomatik Ağ Geçidi Yönlendirme ve Güvenlik Modları",
    "   2.5. FAIR Veri Yönetimi, Standartlar ve Proje/Risk Yönetimi",
    "3. SİSTEM TASARIMI VE UYGULAMASI",
    "   3.1. Yazılım Modülleri",
    "   3.2. Yerel Web İzleme Paneli ve Yedek Ağ Geçidi Yapılandırması",
    "   3.3. Uygulamada Karşılaşılan Uyumsuzluklar ve Çözüm Yöntemleri",
    "4. BULGULAR VE TARTIŞMA",
    "   4.1. Gerçek Saha Ölçüm Bulguları (13–29 Aralık 2026)",
    "   4.2. EWMA Dinamik Eşik ve Aksiyon Tetikleme Analizi",
    "   4.3. Grafikteki Ani Değişimlerin Kök Neden Analizi ve Veri Kayıtlarından Çıkarılan Sonuçlar",
    "5. SONUÇLAR VE ÖNERİLER",
    "6. KAYNAKLAR",
    "7. EKLER",
    "   7.1. EK 1: Yapılandırma Dosyası Örneği (ayarlar.json)",
    "   7.2. EK 2: Cloudflare D1 Veritabanı Şeması (schema.sql)",
    "ÖZGEÇMİŞ",
]
for item in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(item)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    if not item.startswith("   "):
        r.bold = True

h1("ŞEKİL LİSTESİ")
fig_items = [
    "Şekil 2.1. Hibrit Ağ Gözlemci Sistem Mimarisi Blok Şeması",
    "Şekil 2.2. Hibrit Ölçüm ve EWMA Anomali Tespit Veri Akış Şeması",
    "Şekil 3.1. Windows — Kablolu İnternet (10.63.201.191) Üzerinde ICMP Protokolü Canlı Panel Görüntüsü",
    "Şekil 3.2. Kali Linux — Kablolu İnternet Üzerinde ICMP Protokolü Canlı Panel Görüntüsü",
    "Şekil 3.3. Windows — Kablosuz Kısıtlamasız Dış Ağ (Mobil Veri) Üzerinde ICMP Protokolü Canlı Panel Görüntüsü",
    "Şekil 3.4. Kali Linux — Kablosuz Kısıtlamasız Dış Ağ (Mobil Veri) Üzerinde ICMP Protokolü Canlı Panel Görüntüsü",
    "Şekil 3.5. Windows — Kablosuz Güvenlikli Kurumsal Ağ (Eduroam) Üzerinde HTTPS/443 Protokolü Canlı Panel Görüntüsü",
    "Şekil 3.6. Kali Linux — Kablosuz Güvenlikli Kurumsal Ağ (Eduroam) Üzerinde HTTPS/443 Protokolü Canlı Panel Görüntüsü",
    "Şekil 4.1. Ölçüm Yöntemlerinin Dağılımı ve Cihazlara Göre Ortalama RTT Karşılaştırması",
    "Şekil 4.2. Gerçek Saha Verisinde RTT ve EWMA Dinamik Eşik Takibi",
    "Şekil 4.3. Tetiklenen Aksiyon Türlerinin Dağılımı",
    "Şekil 4.4. Saatlik Dilimlere Göre Tespit Edilen Anomali Dağılımı",
]
for item in fig_items:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(item)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)

h1("ÇİZELGE LİSTESİ")
tbl_items = [
    "Çizelge 0.1. Tezde Kullanılan Kısaltmalar",
    "Çizelge 0.2. Tezde Kullanılan Simgeler",
    "Çizelge 2.1. Anomali Tespit Yöntemlerinin Karşılaştırılması",
    "Çizelge 2.2. Proje Risk Analizi ve Azaltma Stratejileri",
    "Çizelge 3.1. Yazılım Modülleri ve Görevleri",
    "Çizelge 3.2. Cloudflare Workers ve D1 Ücretsiz ile Ücretli Plan Karşılaştırması",
    "Çizelge 4.1. Windows (Gökmen) ve Kali Linux (kali) Gerçek Saha Ölçüm İstatistikleri",
    "Çizelge 4.2. Tetiklenen Aksiyon Türlerinin Dağılımı (Toplam = 87)",
    "Çizelge 4.3. Saatlik Veri Kayıtlarına Göre En Yoğun Anomali ve Gecikme Dönemleri",
]
for item in tbl_items:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(item)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)

# ==============================================================================
# KISALTMALAR VE SİMGELER
# ==============================================================================
h1("KISALTMALAR")
add_table(
    "Çizelge 0.1. Tezde Kullanılan Kısaltmalar",
    ["Kısaltma", "Açıklama"],
    [
        ["ACL", "Erişim Kontrol Listesi (Access Control List)"],
        ["API", "Uygulama Programlama Arayüzü (Application Programming Interface)"],
        ["D1", "Cloudflare Dağıtık SQLite Bulut Veritabanı"],
        ["EWMA", "Üstel Ağırlıklı Hareketli Ortalama (Exponentially Weighted Moving Average)"],
        ["FAIR", "Bulunabilir, Erişilebilir, Birlikte Çalışabilir, Yeniden Kullanılabilir"],
        ["HTTPS", "Güvenli Hiper Metin Aktarım Protokolü (Hypertext Transfer Protocol Secure)"],
        ["ICMP", "İnternet Kontrol Mesaj Protokolü (Internet Control Message Protocol)"],
        ["PRISMA", "Sistematik Derleme ve Meta-Analiz Raporlama İlkeleri"],
        ["RTT", "Gidiş-Dönüş Gecikme Süresi (Round-Trip Time)"],
        ["SNI", "Sunucu Adı Göstergesi (Server Name Indication)"],
        ["TCP", "İletim Kontrol Protokolü (Transmission Control Protocol)"],
        ["TLS", "Aktarım Katmanı Güvenliği (Transport Layer Security)"],
        ["WAL", "Önceden Yazma Günlüğü (Write-Ahead Logging)"],
    ]
)

h1("SİMGELER")
add_table(
    "Çizelge 0.2. Tezde Kullanılan Simgeler",
    ["Simge", "Açıklama"],
    [
        ["α (alfa)", "EWMA düzleştirme katsayısı (0 < α ≤ 1, varsayılan 0,1)"],
        ["μ_t", "t anındaki EWMA hareketli ortalama gecikme değeri (ms)"],
        ["σ_t", "t anındaki EWMA hareketli standart sapma değeri (ms)"],
        ["k", "Dinamik eşik sigma çarpan katsayısı (varsayılan 3,0)"],
        ["E_min", "Minimum dinamik eşik alt sınırı (varsayılan 80 ms)"],
        ["ms", "Milisaniye (10⁻³ saniye)"],
    ]
)

# ==============================================================================
# ÖZET
# ==============================================================================
h1("ÖZET")
cover_line(
    "HİBRİT AĞ GECİKMESİ İZLEME, EWMA TABANLI DİNAMİK ANOMALİ TESPİTİ VE OTOMATİK AĞ GEÇİDİ YÖNLENDİRME SİSTEMİ",
    12, True, 0, 6
)
cover_line(
    "Enes GÖKMEN\nDüzce Üniversitesi\nMühendislik Fakültesi Bilgisayar Mühendisliği Proje Tasarımı\n"
    "Danışman: Dr. Öğr. Üyesi Büşra TAKGİL\nAralık 2026",
    11, False, 0, 12
)
body(
    "Günümüz kurumsal, akademik ve bireysel bilgisayar ağlarında bağlantı sürekliliği ve düşük "
    "gecikme kritik öneme sahiptir. Geleneksel ağ izleme araçları çoğunlukla yalnızca ICMP (ping) "
    "paketlerine dayandığından, eduroam gibi ICMP trafiğini engelleyen kurumsal güvenlik duvarları "
    "arkasında işlevsiz kalmakta; sabit eşik değerleri ise değişken ağ koşullarında yüksek yanlış "
    "alarm oranına yol açmaktadır. Bu çalışmada, yalnızca Python standart kütüphanesi kullanılarak "
    "sıfır dış bağımlılıkla çalışan, Windows ve Linux (Kali/systemd) platformlarını destekleyen "
    "hibrit bir ağ gözlemci ve otomatik ağ geçidi (gateway) yönlendirme sistemi tasarlanmış ve "
    "gerçekleştirilmiştir. Sistem her 5 saniyede bir ICMP yoklaması yapmakta, ardışık ICMP "
    "engeli tespit edildiğinde otomatik olarak HTTPS/443 TCP bağlantı kurulum süresi (1 RTT) ve "
    "TLS el sıkışma ölçümüne geçmektedir. Gecikme anomalileri, yöntem bazlı ayrı tutulan Üstel "
    "Ağırlıklı Hareketli Ortalama (EWMA) dinamik eşiği ile tespit edilmekte; kesinti, yüksek "
    "gecikme veya yüksek paket kaybı durumlarında SIMULASYON veya GERCEK modda yedek ağ geçidine "
    "geçiş aksiyonu üretilmektedir. Tüm veriler yerel SQLite WAL veritabanında saklanmakta, yerel "
    "web panelinde görselleştirilmekte ve Cloudflare Workers + D1 bulut veritabanına kuyruklu ve "
    "tekrar korumalı olarak aktarılmaktadır. 13–29 Aralık 2026 tarihleri arasında Windows ve Kali "
    "Linux düğümlerinden toplanan toplam 32.266 gerçek saha ölçümü ile sistemin %99,97 bulut "
    "senkronizasyon başarısı ve düşük kaynak tüketimiyle kararlı çalıştığı doğrulanmıştır."
)
body("Ağ izleme, hibrit RTT ölçümü, EWMA anomali tespiti, otomatik ağ geçidi yönlendirme, Cloudflare D1.", "Anahtar sözcükler: ")

# ==============================================================================
# ABSTRACT
# ==============================================================================
h1("ABSTRACT")
cover_line(
    "HYBRID NETWORK LATENCY MONITORING, EWMA-BASED DYNAMIC ANOMALY DETECTION, AND AUTOMATED GATEWAY FAILOVER SYSTEM",
    12, True, 0, 6
)
cover_line(
    "Enes GÖKMEN\nDüzce University\nFaculty of Engineering, Computer Engineering Project Design\n"
    "Supervisor: Assist. Prof. Dr. Büşra TAKGİL\nDecember 2026",
    11, False, 0, 12
)
body(
    "Connection continuity and low latency are critical in modern enterprise, academic, and "
    "personal computer networks. Traditional network monitoring tools mostly rely on ICMP (ping) "
    "probes, rendering them ineffective behind institutional firewalls such as eduroam that block "
    "ICMP traffic, while static latency thresholds produce high false-positive rates under "
    "dynamic network conditions. In this study, a zero-dependency, cross-platform (Windows and "
    "Linux/systemd) hybrid network observer and automated gateway failover system was designed and "
    "implemented using only the Python standard library. The system probes targets via ICMP every "
    "5 seconds and automatically transitions to HTTPS/443 TCP handshake latency (1 RTT) and TLS "
    "handshake measurements upon detecting consecutive ICMP blocks. Latency anomalies are detected "
    "using per-method Exponentially Weighted Moving Average (EWMA) dynamic thresholds, triggering "
    "gateway failover actions in SIMULATION or REAL mode upon outage, high latency, or high packet "
    "loss. All telemetry is persisted locally in SQLite WAL mode, visualized on a local web "
    "dashboard, and reliably synchronized to a Cloudflare Workers and D1 cloud database with "
    "idempotent deduplication. Field validation across 32,266 real measurements collected from "
    "Windows and Kali Linux nodes between December 13 and 29, 2026 demonstrates stable operation, "
    "99.97% cloud synchronization reliability, and minimal resource consumption."
)
body("Network monitoring, hybrid RTT measurement, EWMA anomaly detection, automated gateway failover, Cloudflare D1.", "Keywords: ")

# ==============================================================================
# 1. GİRİŞ
# ==============================================================================
h1("1. GİRİŞ")
h2("1.1. Problemin Tanımı")
body(
    "İnternet tabanlı uygulamaların, bulut servislerinin ve uzaktan çalışma altyapılarının "
    "yaygınlaşmasıyla birlikte ağ bağlantısındaki ani gecikme artışları (RTT sıçramaları), "
    "paket kayıpları ve kısa süreli kesintiler kullanıcı deneyimini ve servis sürekliliğini "
    "doğrudan etkilemektedir. Kurumsal ağlarda (örneğin üniversite kampüs ağları ve eduroam) "
    "güvenlik politikaları gereği ICMP (Internet Control Message Protocol) yankı istekleri "
    "çoğunlukla engellenmektedir. Bu durum, yalnızca ping tabanlı çalışan klasik izleme "
    "yazılımlarının ağı sürekli kesik gibi raporlamasına neden olmaktadır."
)
body(
    "İkinci temel sorun, anomali tespitinde kullanılan sabit eşik değerleridir. Farklı ağ "
    "ortamlarında (fiber, mobil hotspot, kampüs Wi-Fi) normal gidiş-dönüş süresi (RTT) büyük "
    "değişkenlik göstermektedir. Sabit bir eşik değeri düşük ağlarda gerçek anomalileri "
    "kaçırırken, yüksek gecikmeli ağlarda sürekli yanlış alarm üretmektedir. Üçüncü sorun ise "
    "tespit edilen ağ bozulmalarının yalnızca loglanması, ancak yedek bir ağ geçidine (gateway) "
    "otomatik veya kontrollü geçiş mekanizmasının bulunmamasıdır."
)

h2("1.2. Sistematik Literatür Özeti (PRISMA Yaklaşımı)")
body(
    "Literatür taraması PRISMA (Preferred Reporting Items for Systematic Reviews and "
    "Meta-Analyses) sistematik inceleme ilkeleri doğrultusunda IEEE Xplore, ACM Digital Library "
    "ve Google Scholar veri tabanlarında 'network latency monitoring', 'EWMA anomaly detection', "
    "'TCP/HTTPS RTT probing' ve 'automated gateway failover' anahtar kelimeleriyle "
    "gerçekleştirilmiştir. İlk taramada belirlenen 42 çalışma başlık ve özet elemesinden "
    "geçirilmiş, mükerrer ve kapsam dışı yayınlar çıkarıldıktan sonra 10 temel akademik çalışma "
    "ve IETF/ISO standardı doğrudan incelemeye dâhil edilmiştir."
)
body(
    "Literatürdeki aktif ağ ölçüm yaklaşımları incelendiğinde, ICMP tabanlı ölçümün (RFC 792) "
    "düşük ek yüke sahip olduğu ancak güvenlik duvarları tarafından filtrelendiği görülmektedir [1]. "
    "Buna karşılık TCP üçlü el sıkışma (SYN–SYN/ACK) süresinin 1 RTT'ye karşılık geldiği ve "
    "HTTPS/443 portunun kurumsal ağlarda neredeyse her zaman açık olduğu vurgulanmaktadır [2], [3]. "
    "İstatistiksel anomali tespitinde Roberts tarafından ortaya konulan EWMA kontrol grafikleri, "
    "zaman serilerindeki küçük ve orta ölçekli kaymaları düşük bellek maliyetiyle yakalayabilmesi "
    "nedeniyle ağ trafiği analizinde yaygın olarak tercih edilmektedir [4], [5]. Mevcut kurumsal "
    "izleme araçları (Zabbix, Prometheus, Nagios) güçlü olmakla birlikte yüksek kurulum karmaşıklığı "
    "ve harici bağımlılık gerektirmektedir [6]. Bu çalışma, sıfır dış bağımlılık, hibrit "
    "ICMP→HTTPS/443 geçişi, yöntem bazlı EWMA dinamik eşiği ve sunucusuz (serverless) Cloudflare "
    "D1 bulut depolamasını tek bir hafif mimaride birleştirerek literatürdeki bu boşluğu "
    "doldurmaktadır."
)

h2("1.3. Tezin Amacı ve Literatüre Katkısı")
body(
    "Bu çalışmanın temel amacı; istemci bilgisayarda arka planda düşük öncelikle çalışarak ağ "
    "gecikmesini ve paket kaybını kesintisiz izleyen, ICMP engeli durumunda otomatik HTTPS/443 "
    "moduna geçen, EWMA tabanlı dinamik eşikle anomali tespit eden, yedek ağ geçidi aksiyonu "
    "üreten ve verileri hem yerel SQLite veritabanında hem de Cloudflare D1 bulut ortamında "
    "toplayan çapraz platform bir sistem geliştirmektir. Çalışmanın başlıca katkıları şunlardır: "
    "(i) yalnızca Python standart kütüphanesiyle sıfır kurulum maliyeti, (ii) ICMP ve HTTPS "
    "yöntemleri için ayrıştırılmış istatistiksel EWMA eşikleme, (iii) güvenli SIMULASYON/GERCEK "
    "aksiyon mimarisi ve (iv) Windows ile Kali Linux düğümlerinden toplanan 32.266 gerçek saha "
    "ölçümüyle deneysel doğrulama."
)

# ==============================================================================
# 2. MATERYAL VE YÖNTEM
# ==============================================================================
h1("2. MATERYAL VE YÖNTEM")

h2("2.1. Sistem Mimarisi")
body(
    "Geliştirilen sistem; istemci düğümü ve bulut katmanı olmak üzere iki ana katmandan "
    "oluşmaktadır. İstemci tarafında gözlemci süreci (gozlemci.py) ve yerel web paneli (app.py) "
    "birbirinden bağımsız iki süreç olarak çalışmakta, ortak SQLite 3 (WAL modu) veritabanı "
    "üzerinden bloklanmadan haberleşmektedir. Bulut tarafında ise Cloudflare Workers uç noktası "
    "ve Cloudflare D1 dağıtık SQLite veritabanı yer almaktadır. Sistemin genel blok şeması "
    "Şekil 2.1'de sunulmuştur."
)
add_figure("tez/sekiller/sekil_2_1_mimari.png", "Şekil 2.1. Hibrit Ağ Gözlemci Sistem Mimarisi Blok Şeması")

h2("2.2. Hibrit Ölçüm Yöntemi (ICMP → HTTPS/443 + TLS)")
body(
    "Ağ gecikmesi (RTT — Round-Trip Time) ölçümünde en yaygın protokol IETF RFC 792 ile "
    "tanımlanan ICMP (Internet Control Message Protocol) Yankı İsteği ve Yankı Yanıtı "
    "(Echo Request / Echo Reply) mekanizmasıdır [1]. ICMP yalnızca ağ katmanında (Katman 3) "
    "çalıştığı için işlem ve bant genişliği maliyeti son derece düşüktür. Ancak üniversite "
    "kampüs ağları (ör. eduroam) ve kurumsal güvenlik duvarları, ağ keşfi ve ICMP tabanlı "
    "hizmet aksatma saldırılarını önlemek amacıyla ICMP paketlerini sıkça düşürmektedir. Bu "
    "durumda yalnızca ICMP kullanan geleneksel izleme sistemleri ağı sürekli kesik olarak "
    "raporlamakta ve işlevsiz kalmaktadır."
)
body(
    "Bu kısıtı aşmak amacıyla çalışmada iki kademeli bir hibrit ölçüm yöntemi tasarlanmıştır. "
    "Sistem her 5 saniyede bir Cloudflare'in küresel Anycast DNS sunucusu olan 1.1.1.1 hedefine "
    "önce yönetici yetkisi gerektirmeyen işletim sistemi ping komutu ile ICMP yoklaması "
    "göndermektedir (zaman aşımı 1000 ms). ICMP yanıtı alınamadığında aynı tur içinde "
    "1.1.1.1:443 adresine bir TCP soketi açılmaktadır. TCP üçlü el sıkışmasında (SYN → SYN/ACK → ACK) "
    "istemcinin SYN paketini gönderdiği an ile sunucudan SYN/ACK yanıtını aldığı an arasındaki "
    "süre tam olarak 1 gidiş-dönüş süresine (1 RTT) karşılık gelmektedir [3]. Böylece HTTPS/443 "
    "portu açık olduğu sürece ICMP'ye en yakın gerçek ağ gecikmesi elde edilmektedir. TCP "
    "bağlantısının hemen ardından SNI (Server Name Indication: one.one.one.one) kullanılarak "
    "TLS 1.3 (RFC 8446) el sıkışması gerçekleştirilmekte ve kriptografik el sıkışma süresi "
    "(tls_ms) ağ gecikmesinden ayrı olarak kaydedilmektedir [2]."
)
body(
    "Yöntem geçişleri bir durum makinesi (state machine) ile yönetilmektedir: Art arda "
    "icmp_gecis_hata_sayisi (varsayılan 2) tur boyunca ICMP başarısız olup HTTPS/443 başarılı "
    "olursa sistem otomatik olarak HTTPS moduna geçmektedir. HTTPS modunda gereksiz ping "
    "zaman aşımı beklemelerini önlemek için doğrudan 443 portu yoklanmakta, her 300 saniyede "
    "(icmp_tekrar_kontrol_sn) bir kez ICMP'nin yeniden açılıp açılmadığı kontrol edilmektedir. "
    "ICMP yanıt verirse sistem otomatik olarak düşük maliyetli ICMP moduna geri dönmektedir. "
    "Aynı turda hem ICMP hem HTTPS başarısız olursa ölçüm 'YOK' (paket kaybı) olarak "
    "işaretlenmektedir. OSI referans modeli açısından bakıldığında; kablolu Ethernet (IEEE 802.3) "
    "ve kablosuz Wi-Fi (IEEE 802.11) erişimi Katman 1–2 (Fiziksel ve Veri Bağı Katmanı) düzeyinde "
    "ayrışmakta olup kablolu ortamda radyo girişimi olmadığı için daha düşük gecikme varyansı "
    "elde edilmektedir (bu nedenle kablolu ağda c = 2,25, kablosuz ağda c = 3,0 tavan katsayısı "
    "tercih edilmiştir). Ölçüm protokolleri düzeyinde ise ICMP doğrudan OSI Katman 3'te (Ağ Katmanı) "
    "çalıştığı için bağlantı kurulumu ve şifreleme yükü içermez, dolayısıyla daha az sistem kaynağı "
    "tüketir ve daha düşük RTT verir (gerçek veride ICMP ort. 63,71 ms). Buna karşılık HTTPS/443 "
    "yoklaması OSI Katman 4 (TCP üçlü el sıkışma) ve Katman 7 (TLS 1.3 + SNI) katmanlarını "
    "kullandığından ek işlem/el sıkışma maliyeti getirir (gerçek veride HTTPS ort. 69,34 ms), "
    "ancak Katman 3'te ICMP'nin engellendiği kurumsal ağlarda izleme sürekliliğini garanti eder. "
    "Veri akış şeması Şekil 2.2'de gösterilmiştir."
)
add_figure("tez/sekiller/sekil_2_2_akis.png", "Şekil 2.2. Hibrit Ölçüm ve EWMA Anomali Tespit Veri Akış Şeması")

h2("2.3. EWMA Dinamik Eşik, Kayan Pencere ve Anomali Tespiti")
body(
    "Sabit gecikme eşikleri farklı erişim teknolojilerinde (fiber, Wi-Fi, mobil hotspot) yüksek "
    "yanlış alarm veya kaçırılan anomali sorununa yol açmaktadır. Bu nedenle çalışmada Roberts "
    "tarafından istatistiksel süreç kontrolü için geliştirilen Üstel Ağırlıklı Hareketli Ortalama "
    "(EWMA — Exponentially Weighted Moving Average) yöntemi uygulanmıştır [4]. EWMA, son ölçüme "
    "α ağırlığını, önceki tüm geçmişin özetine ise (1 − α) ağırlığını vererek O(1) bellek ve "
    "O(1) işlem karmaşıklığıyla ağın güncel taban gecikmesine sürekli uyum sağlamaktadır. "
    "ICMP ve HTTPS/443 ölçümlerinin taban gecikme karakteristikleri farklı olabileceğinden "
    "sistem her ölçüm yöntemi için birbirinden bağımsız EWMA istatistikleri tutmaktadır."
)
body(
    "İlk 20 başarılı örnek (ısınma / warm-up dönemi) boyunca istatistiksel varyans henüz "
    "oturmadığı için sabit 300 ms eşik uygulanmaktadır. Isınma sonrasında t anındaki ölçüm "
    "değeri x_t için hareketli ortalama (μ_t), hareketli standart sapma (σ_t) ve dinamik eşik "
    "(E_t) şu denklemlerle güncellenmektedir: μ_t = α · x_t + (1 − α) · μ_(t−1), "
    "σ_t = sqrt(α · (x_t − μ_t)^2 + (1 − α) · σ_(t−1)^2) ve E_t = max(E_min, μ_t + k · σ_t). "
    "Varsayılan parametreler α = 0,1, k = 3,0 (normal dağılımda verilerin %99,7'sini kapsayan "
    "3-sigma kuralı) ve çok düşük gecikmeli ağlarda gereksiz hassasiyeti önlemek için E_min = 80 ms "
    "olarak belirlenmiştir. Ayrıca anomali olarak işaretlenen uç değerlerin (outlier) sonraki "
    "eşiği yapay olarak yukarı çekmemesi için EWMA istatistikleri yalnızca normal ölçümlerle "
    "güncellenmektedir. Ancak klasik EWMA yaklaşımında, ağın bir süre dalgalı seyretmesi "
    "durumunda standart sapma (σ_t) büyüyerek 'varyans şişmesi' (variance inflation) sorununa "
    "yol açabilmektedir. Örneğin ortalama gecikme μ_t = 60 ms iken σ_t büyüdüğünde μ_t + 3·σ_t "
    "eşiği 300 ms seviyesine çıkabilmekte ve arka arkaya gelen 250 ms'lik ciddi yavaşlamalar "
    "normal kabul edilerek sistemin uzun süre düşük performansta kalmasına neden olabilmektedir. "
    "Bu zafiyeti gidermek amacıyla projede tarafımızca Tavan Korumalı (Üst Sınırlı) EWMA "
    "Eşikleme iyileştirmesi geliştirilmiş ve sisteme entegre edilmiştir: "
    "E_t = min(max(E_min, μ_t + k · σ_t), max(E_min, c · μ_t)). Burada c (tavan_katsayi) "
    "yapılandırılabilir bir hiperparametredir. Kablosuz (Wi-Fi ve kampüs) ağlardaki doğal sinyal "
    "dalgalanmalarını yanlış alarma dönüştürmeden gerçek yavaşlamaları yakalamak için c = 3,0, "
    "fiziksel girişimin bulunmadığı daha kararlı kablolu (Ethernet/fiber) ağlarda ise daha yüksek "
    "hassasiyet sağlamak amacıyla c = 2,25 kullanılmasına karar verilmiştir (μ_t = 60 ms için "
    "kablosuzda 180 ms, kabloluda 135 ms tavan). Ayrıca bu katsayı, ağ profiline ve kullanıcı "
    "tercihine göre ayarlar.json dosyasındaki 'tavan_katsayi' parametresi üzerinden isteğe bağlı "
    "olarak değiştirilebilmektedir. Yöntemlerin karşılaştırması Çizelge 2.1'de sunulmuştur."
)
add_table(
    "Çizelge 2.1. Anomali Tespit Yöntemlerinin Karşılaştırılması",
    ["Yöntem", "Uyum Yeteneği", "Bellek / CPU", "Yanlış Alarm Riski", "Projede Kullanım"],
    [
        ["Sabit Eşik", "Yok (statik)", "Çok düşük — O(1)", "Yüksek (ağa göre bozulur)", "Yalnızca ilk 20 örnek (ısınma)"],
        ["Basit Hareketli Ortalama", "Orta (pencere bağımlı)", "Orta — O(W)", "Orta (ani uç değerden etkilenir)", "Paket kaybı kayan penceresi (W=20)"],
        ["EWMA Dinamik Eşik", "Yüksek (anlık uyum)", "Çok düşük — O(1)", "Düşük (3-sigma + ardışık onay)", "Ana RTT anomali tespit yöntemi"],
    ]
)
body(
    "Paket kaybı takibi için sabit boyutlu bir kayan pencere (sliding window, Python "
    "collections.deque(maxlen=20)) kullanılmaktadır. Tekil Wi-Fi dalgalanmalarında yanlış alarm "
    "üretilmesini önlemek amacıyla üç ayrı anomali tetikleyicisi tanımlanmıştır: (i) KESINTI: "
    "ardışık 3 ölçümde hem ICMP hem HTTPS başarısızlığı, (ii) YUKSEK_GECIKME: ardışık 3 ölçümde "
    "RTT değerinin EWMA dinamik eşiğini aşması, (iii) YUKSEK_KAYIP: son 20 ölçüm penceresinde "
    "kayıp oranının %30'u (0,30) aşması."
)

h2("2.4. Otomatik Ağ Geçidi Yönlendirme, SQLite WAL ve Bulut Senkronizasyonu")
body(
    "Anomali tetiklendiğinde sistem birincil ağ geçidi ile yedek ağ geçidi arasında geçiş "
    "komutu üretmektedir (Windows'ta 'route change 0.0.0.0 mask 0.0.0.0 <gw>', Linux'ta "
    "'ip route replace default via <gw>'). Üretim ortamlarında yanlış yönlendirme riskini "
    "ortadan kaldırmak için varsayılan çalışma modu SIMULASYON olarak belirlenmiştir; bu modda "
    "komut işletim sisteminde çalıştırılmaz, yalnızca denetim ve doğrulama amacıyla "
    "aksiyon_kayitlari tablosuna yazılır. GERCEK modda ise yönetici (Windows) veya CAP_NET_ADMIN "
    "(Linux) yetkisiyle yönlendirme tablosu anında güncellenir. İki ağ geçidi arasında sürekli "
    "gidip gelmeyi (route flapping) engellemek için iki aksiyon arasında en az 300 saniye "
    "bekleme süresi (cooldown) uygulanmaktadır."
)
body(
    "Veri kalıcılığı ve süreç izolasyonu için SQLite 3 veritabanı WAL (Write-Ahead Logging) "
    "modunda yapılandırılmıştır [9]. WAL modu sayesinde gözlemci süreci (gozlemci.py) her 5 "
    "saniyede bir veritabanına yazarken, ayrı bir süreç olarak çalışan yerel web paneli (app.py) "
    "salt-okunur sorguları kilitleme (database locked) yaşamadan eşzamanlı gerçekleştirebilmektedir. "
    "Bulut aktarımı ise ana ölçüm döngüsünü hiç yavaşlatmayan ayrı bir arka plan iş parçacığı "
    "(thread) tarafından yürütülmektedir. Her kayıt başlangıçta gonderildi=0 bayrağıyla yerel "
    "kuyruğa alınır, her 60 saniyede bir 200'lük JSON paketleri halinde Bearer token ile "
    "Cloudflare Workers (/ingest) ucuna gönderilir. İnternet kesintisinde gönderim başarısız "
    "olursa üstel geri çekilme (exponential backoff) ile tekrar denenir; Cloudflare D1 tarafında "
    "UNIQUE(cihaz, yerel_id) kısıtı ve INSERT OR IGNORE ifadesi kullanıldığı için tekrar "
    "gönderimler hiçbir zaman çift kayıt oluşturmaz (idempotent senkronizasyon) [10]."
)

h2("2.5. FAIR Veri Yönetimi, Standartlar ve Proje/Risk Yönetimi")
body(
    "Toplanan ölçüm veri seti FAIR ilkelerine uygun olarak yapılandırılmıştır: (i) Bulunabilirlik "
    "(Findable): Her kayıt benzersiz (cihaz, yerel_id) bileşik anahtarı ve ISO 8601 zaman damgası "
    "taşır. (ii) Erişilebilirlik (Accessible): Yerel REST API (/api/durum, /api/olcumler, "
    "/api/aksiyonlar) ve Bearer token korumalı Cloudflare Workers API (/son) ile erişilebilir. "
    "(iii) Birlikte Çalışabilirlik (Interoperable): Standart SQLite şeması ve UTF-8 JSON formatı "
    "kullanılır. (iv) Yeniden Kullanılabilirlik (Reusable): Tüm yapılandırma ayarlar.json içinde "
    "açıkça tanımlıdır."
)
body(
    "Mühendislik geliştirme sürecinde ISO/IEC 25010 (yazılım kalitesi — güvenilirlik, "
    "taşınabilirlik, verimlilik), ISO 9001 (kalite yönetimi), IETF RFC 792 (ICMP), IETF RFC 8446 "
    "(TLS 1.3) ve IEEE kaynak gösterim standartları esas alınmıştır. Projede karşılaşılan temel "
    "riskler ve azaltma stratejileri Çizelge 2.2'de özetlenmiştir."
)
add_table(
    "Çizelge 2.2. Proje Risk Analizi ve Azaltma Stratejileri",
    ["Risk", "Olasılık / Etki", "Uygulanan Çözüm / Azaltma Stratejisi"],
    [
        ["Kurumsal ağda ICMP engeli", "Yüksek / Yüksek", "2 ardışık hatada otomatik HTTPS/443 moduna geçiş"],
        ["SQLite eşzamanlı erişim kilidi", "Orta / Orta", "WAL modu + panel sürecinin salt-okunur ayrılması"],
        ["İnternet kesintisinde veri kaybı", "Yüksek / Orta", "gonderildi=0 kuyruğu + üstel geri çekilme (backoff)"],
        ["Bulut tekrar gönderiminde çift kayıt", "Orta / Orta", "D1 üzerinde UNIQUE(cihaz, yerel_id) + INSERT OR IGNORE"],
        ["Yanlış gateway değişikliği", "Düşük / Yüksek", "Varsayılan SIMULASYON modu + 300 sn bekleme süresi"],
    ]
)

# ==============================================================================
# 3. SİSTEM TASARIMI VE UYGULAMASI
# ==============================================================================
h1("3. SİSTEM TASARIMI VE UYGULAMASI")

h2("3.1. Yazılım Modülleri")
body(
    "Proje modüler bir yapıda geliştirilmiş olup harici hiçbir paket (pip install) gerektirmeden "
    "yalnızca Python 3 standart kütüphanesi ile çalışmaktadır. Modüllerin görev dağılımı "
    "Çizelge 3.1'de verilmiştir."
)
add_table(
    "Çizelge 3.1. Yazılım Modülleri ve Görevleri",
    ["Dosya / Bileşen", "Görev ve Sorumluluk"],
    [
        ["sistem/gozlemci.py", "Hibrit ICMP/HTTPS ölçüm döngüsü, EWMA anomali tespiti, aksiyon üretimi ve Cloudflare arka plan gönderici iş parçacığı"],
        ["sistem/app.py", "ThreadingHTTPServer tabanlı salt-okunur yerel panel sunucusu (127.0.0.1:8080)"],
        ["sistem/static/panel.html", "HTML5 Canvas tabanlı gerçek zamanlı RTT/eşik grafiği ve aksiyon tablosu"],
        ["sistem/ortak.py", "ayarlar.json yükleme, SQLite WAL bağlantı ve şema başlatma yardımcıları"],
        ["sistem/cloudflare/src/index.js", "Cloudflare Worker: Bearer token doğrulama, /ingest, /son ve /saglik uç noktaları"],
        ["sistem/kurulum/*", "Windows Görev Zamanlayıcı (.ps1/.bat) ve Linux systemd (.sh) kurulum betikleri"],
    ]
)

h2("3.2. Yerel Web İzleme Paneli ve Yedek Ağ Geçidi Yapılandırması")
body(
    "Gözlemci sürecinden bağımsız olarak çalışan app.py yerel web sunucusu (http://127.0.0.1:8080), "
    "SQLite WAL veritabanından salt-okunur sorgularla anlık ölçüm yöntemini, son RTT değerini, "
    "EWMA dinamik eşiğini, kayıp oranını, aktif/yedek ağ geçitlerini ve Cloudflare gönderim "
    "kuyruğunu canlı olarak görselleştirmektedir. Sistemin öncelikli olarak OSI Katman 3 (ICMP) "
    "protokolünü kullandığını ve yalnızca güvenlik kısıtlaması bulunan ağlarda otomatik olarak "
    "HTTPS/443 (Katman 4/7) protokolüne geçtiğini deneysel olarak kanıtlamak amacıyla hem Windows "
    "hem de Kali Linux (systemd) üzerinde üç farklı ağ senaryosu (toplam 6 durum) test edilmiştir:"
)
body("1. Durum — Kablolu İnternet (ICMP Protokolü): Kısıtlama bulunmayan kablolu bağlantıda (10.63.201.191) her iki işletim sistemi de birincil öncelik olarak düşük maliyetli ICMP protokolü ile ölçüm yapmaktadır (Şekil 3.1 ve Şekil 3.2).")
add_figure("tez/sekiller/sekil_3_1_win_kablolu_icmp.png", "Şekil 3.1. Windows — Kablolu İnternet (10.63.201.191) Üzerinde ICMP Protokolü Canlı Panel Görüntüsü")
add_figure("tez/sekiller/sekil_3_2_kali_kablolu_icmp.png", "Şekil 3.2. Kali Linux — Kablolu İnternet Üzerinde ICMP Protokolü Canlı Panel Görüntüsü")

body("2. Durum — Kablosuz Kısıtlamasız Dış Ağ / Mobil Veri (ICMP Protokolü): ICMP engeli bulunmayan kablosuz dış ağda (10.140.138.191) sistem yine öncelikli olarak ICMP protokolünü kullanmaya devam etmektedir (Şekil 3.3 ve Şekil 3.4).")
add_figure("tez/sekiller/sekil_3_3_win_kablosuz_icmp.png", "Şekil 3.3. Windows — Kablosuz Kısıtlamasız Dış Ağ (Mobil Veri) Üzerinde ICMP Protokolü Canlı Panel Görüntüsü")
add_figure("tez/sekiller/sekil_3_4_kali_kablosuz_icmp.png", "Şekil 3.4. Kali Linux — Kablosuz Kısıtlamasız Dış Ağ (Mobil Veri) Üzerinde ICMP Protokolü Canlı Panel Görüntüsü")

body("3. Durum — Kablosuz Güvenlikli Kurumsal Ağ / Eduroam (HTTPS/443 Protokolü): ICMP paketlerinin güvenlik duvarı tarafından engellendiği kurumsal ağda sistem otomatik olarak HTTPS/443 moduna geçerek ölçüm sürekliliğini korumaktadır (Şekil 3.5 ve Şekil 3.6).")
add_figure("tez/sekiller/sekil_3_5_win_eduroam_https.png", "Şekil 3.5. Windows — Kablosuz Güvenlikli Kurumsal Ağ (Eduroam) Üzerinde HTTPS/443 Protokolü Canlı Panel Görüntüsü")
add_figure("tez/sekiller/sekil_3_6_kali_eduroam_https.png", "Şekil 3.6. Kali Linux — Kablosuz Güvenlikli Kurumsal Ağ (Eduroam) Üzerinde HTTPS/443 Protokolü Canlı Panel Görüntüsü")

h2("3.3. Uygulamada Karşılaşılan Uyumsuzluklar ve Çözüm Yöntemleri")
body(
    "Tasarımın gerçek ortamda uygulanması sırasında dört önemli teknik uyumsuzluk tespit edilerek "
    "çözüme kavuşturulmuştur: (1) Kampüs/kurumsal ağ ortamında ICMP yankı paketlerinin güvenlik "
    "duvarı tarafından düşürülmesi sorunu, hibrit ICMP→HTTPS/443 otomatik geçiş mekanizmasıyla "
    "aşılmıştır. (2) Windows ortamında pythonw.exe ile penceresiz arka plan çalışmasında konsol "
    "penceresi açılması ve stdout=None hataları, CREATE_NO_WINDOW (0x08000000) bayrağı ve güvenli "
    "log yönlendirmesiyle giderilmiştir. (3) Linux (Kali) dağıtımında Windows satır sonu (CRLF) "
    "karakterlerinin systemd betiklerinde oluşturduğu uyumsuzluk, LF dönüşümü ve systemd kaynak "
    "limitleriyle (CPUQuota=%5, Nice=10) çözülmüştür. (4) Çoklu cihaz verilerinin merkezi olarak "
    "toplanması için Cloudflare Workers + D1 entegrasyonu yapılandırılmış ve Bearer token ile "
    "güvenli hale getirilmiştir. (5) Cloudflare D1 Ücretsiz Kota ve İlk Senkronizasyon (Backfill) "
    "Yönetimi: Cloudflare D1 ücretsiz katmanı günlük 100.000 satır yazma (rows written) ve "
    "Workers günlük 100.000 istek hakkı sunmaktadır. 24 Aralık 2026'da bulut entegrasyonu ilk "
    "kez etkinleştirildiğinde, 11 günde yerel veritabanında biriken ~25.000 ölçümün (tablo + "
    "2 indeks nedeniyle kayıt başına ~3 satır yazma) tek seferde aktarılması sonucu tek seferlik "
    "%99 yazma kotası uyarısı gözlemlenmiştir. Normal günlük akışta ise 60 saniyelik toplu "
    "gönderimle kotanın yalnızca %15–20'si kullanılmaktadır. Kurumsal dağıtımlarda bu durumun "
    "iki pratik çözümü vardır: (a) kurulum anında Cloudflare bağlantısını ilk günden etkinleştirerek "
    "birikmiş veri oluşmasını önlemek, (b) mevcut bir veritabanı varsa ya kurulum gününü başlangıç "
    "kabul etmek ya da kuyruk mekanizmasının günlük 100.000 yazma sınırına kadar kademeli aktarım "
    "yaparak eski kayıtları birkaç gün içinde tamamen eritmesini sağlamaktır. Kurumsal ölçekte "
    "çoklu kullanıcı yönetimi için Cloudflare'in ücretsiz ve ücretli (Workers Paid) katman "
    "karşılaştırması Çizelge 3.2'de özetlenmiştir."
)
add_table(
    "Çizelge 3.2. Cloudflare Workers ve D1 Ücretsiz ile Ücretli Plan Karşılaştırması",
    ["Özellik / Kaynak", "Ücretsiz Plan ($0 / ay)", "Ücretli Plan ($5 / ay)"],
    [
        ["D1 Satır Yazma (Rows Written)", "100.000 / gün", "50.000.000 / ay (günlük sınır yok)"],
        ["D1 Satır Okuma (Rows Read)", "5.000.000 / gün", "25.000.000.000 / ay"],
        ["Cloudflare Workers İsteği", "100.000 / gün", "10.000.000 / ay"],
        ["Uygun Kullanım Ölçeği", "Bireysel, öğrenci, start-up (tek düğüm)", "50+ çalışanlı KOBİ / merkezi kurumsal takip"],
    ]
)

# ==============================================================================
# 4. BULGULAR VE TARTIŞMA
# ==============================================================================
h1("4. BULGULAR VE TARTIŞMA")

h2("4.1. Gerçek Saha Ölçüm Bulguları (13–29 Aralık 2026)")
body(
    "Sistem 13 Aralık 2026 ile 29 Aralık 2026 tarihleri arasında 16 gün boyunca gerçek kullanım "
    "koşullarında Windows (cihaz: Gökmen) ve Kali Linux (cihaz: kali) üzerinde çalıştırılmıştır. "
    "Cloudflare D1 bulut veritabanında toplam 32.266 ölçüm kaydı toplanmıştır. Windows düğümünde "
    "yerel veritabanında biriken 31.801 ölçümün 31.792'si (%99,97) buluta eksiksiz aktarılmıştır. "
    "Ölçüm yöntemlerine göre istatistiksel dağılım Çizelge 4.1'de ve Şekil 4.1'de sunulmuştur."
)
add_table(
    "Çizelge 4.1. Windows (Gökmen) ve Kali Linux (kali) Gerçek Saha Ölçüm İstatistikleri",
    ["Cihaz / Yöntem", "Ölçüm Sayısı", "Oran (%)", "Ort. RTT (ms)", "Min RTT (ms)", "Anomali / Kayıp"],
    [
        ["Windows — HTTPS/443", "26.532", "%83,43", "69,34", "3,81", "1.643 anomali"],
        ["Windows — ICMP", "4.238", "%13,33", "63,71", "18,00", "321 anomali"],
        ["Windows — Kayıp (YOK)", "1.031", "%3,24", "—", "—", "1.031 kayıp"],
        ["Windows Toplam", "31.801", "%100,0", "68,58", "3,81", "2.995 toplam"],
        ["Kali Linux (Cloudflare D1)", "474", "%100,0", "72,95", "—", "7 kayıp (%1,48)"],
    ]
)
add_figure("tez/sekiller/sekil_4_1_yontem.png", "Şekil 4.1. Ölçüm Yöntemlerinin Dağılımı ve Cihazlara Göre Ortalama RTT Karşılaştırması")

body(
    "Çizelge 4.1 incelendiğinde, tüm ölçümlerin %83,43'ünün HTTPS/443 üzerinden gerçekleştiği "
    "görülmektedir. Bu bulgu, yalnızca ICMP kullanan geleneksel bir izleme aracının aynı 16 günlük "
    "süreçte zamanın %83'ünden fazlasında yanlış kesinti raporu üreteceğini, buna karşılık "
    "geliştirilen hibrit mimarinin ölçüm sürekliliğini koruduğunu açıkça göstermektedir."
)

h2("4.2. EWMA Dinamik Eşik ve Aksiyon Tetikleme Analizi")
body(
    "Şekil 4.2'de gerçek veritabanından alınan son 300 ölçümde (yaklaşık 25 dakikalık kesit) "
    "ölçülen RTT değerleri ile EWMA dinamik eşik eğrisi görülmektedir. Dinamik eşik, ağın anlık "
    "kararlılığına uyum sağlayarak normal dalgalanmaları filtrelemekte, yalnızca gerçek gecikme "
    "sıçramalarını anomali olarak işaretlemektedir."
)
add_figure("tez/sekiller/sekil_4_2_rtt_zaman.png", "Şekil 4.2. Gerçek Saha Verisinde RTT ve EWMA Dinamik Eşik Takibi")

body(
    "16 günlük çalışma süresince toplam 87 kez aksiyon mekanizması tetiklenmiştir. Tetikleme "
    "nedenlerinin dağılımı Çizelge 4.2 ve Şekil 4.3'te verilmiştir. Tüm aksiyonlar güvenli test "
    "politikası gereği SIMULASYON modunda kayıt altına alınmıştır."
)
add_table(
    "Çizelge 4.2. Tetiklenen Aksiyon Türlerinin Dağılımı (Toplam = 87)",
    ["Aksiyon Nedeni", "Adet", "Oran (%)", "Mod", "Açıklama"],
    [
        ["YUKSEK_GECIKME", "53", "%60,9", "SIMULASYON", "Ardışık 3 ölçümde EWMA dinamik eşik aşımı"],
        ["KESINTI", "29", "%33,3", "SIMULASYON", "Ardışık 3 ölçümde ICMP + HTTPS başarısızlığı"],
        ["YUKSEK_KAYIP", "5", "%5,8", "SIMULASYON", "20 ölçümlük pencerede %30 üzeri paket kaybı"],
    ]
)
add_figure("tez/sekiller/sekil_4_3_aksiyon.png", "Şekil 4.3. Tetiklenen Aksiyon Türlerinin Dağılımı")

h2("4.3. Grafikteki Ani Değişimlerin Kök Neden Analizi ve Veri Kayıtlarından Çıkarılan Sonuçlar")
body(
    "Tutulan 31.252 başarılı RTT kaydının yüzdelik dağılımı incelendiğinde medyan gecikmenin "
    "(P50) 31,38 ms, P95 değerinin 117,00 ms ve P99 değerinin 1040,57 ms olduğu belirlenmiştir. "
    "Medyan değerin 31,38 ms olmasına karşın P99 değerinin 1 saniyeyi aşması, ağın normal "
    "koşullarda kararlı olduğunu ancak belirli zaman aralıklarında şiddetli ani sıçramalar "
    "(spike) yaşadığını göstermektedir. Saatlik bazda en yoğun anomali dönemleri Çizelge 4.3'te "
    "özetlenmiştir."
)
add_table(
    "Çizelge 4.3. Saatlik Veri Kayıtlarına Göre En Yoğun Anomali ve Gecikme Dönemleri",
    ["Saat Dilimi", "Ölçüm Sayısı", "Ort. RTT (ms)", "Anomali Sayısı", "Kayıp Sayısı"],
    [
        ["14:00 – 14:59", "3.296", "213,0", "802", "413"],
        ["15:00 – 15:59", "3.410", "61,3", "354", "152"],
        ["21:00 – 21:59", "948", "150,6", "330", "137"],
        ["11:00 – 11:59", "3.102", "59,8", "289", "19"],
        ["12:00 – 12:59", "3.975", "55,4", "274", "41"],
    ]
)
body(
    "Veri kayıtları ile zaman serisi grafiği birlikte incelendiğinde, grafikteki ani değişimlerin "
    "dört temel kök nedenden kaynaklandığı sonucuna ulaşılmıştır: (1) Bant Genişliği Doygunluğu "
    "ve Bufferbloat: Örneğin 25 Aralık 2026 saat 14:07–14:38 aralığında yoğun indirme trafiği "
    "sırasında yönlendirici tamponlarının dolmasıyla RTT 31 ms bandından 1993–2015 ms seviyesine "
    "fırlamış ve paket kaybı %55–%80'e çıkmıştır. (2) Günün Yoğun Kullanım Saatleri: Saat 14:00 "
    "(213,0 ms) ve akşam 21:00 (150,6 ms) dilimlerinde paylaşımlı ağ tıkanıklığı nedeniyle ortalama "
    "gecikme normalin 4–6 katına çıkmaktadır. (3) Kablosuz (Wi-Fi) Girişim ve Yeniden İletim: "
    "Kısa süreli sinyal dalgalanmaları tekil 150–400 ms sıçramalara yol açmakta, ancak EWMA "
    "dinamik eşiği ve 3 ardışık ölçüm kuralı sayesinde yanlış alarm üretmeden elenmektedir. "
    "(4) Ağ Geçişleri ve Cihaz Uyanma Anları: Kampüs/ev ağı değişimleri veya bilgisayarın uykudan "
    "uyanması sırasında ICMP'den HTTPS/443'e geçiş anında kısa süreli kesinti kayıtları "
    "oluşmaktadır. Bu bulgular, sabit eşik yerine EWMA tabanlı dinamik eşik ve ardışık doğrulama "
    "kullanımının neden zorunlu olduğunu deneysel olarak kanıtlamaktadır."
)
add_figure("tez/sekiller/sekil_4_4_saatlik.png", "Şekil 4.4. Saatlik Dilimlere Göre Tespit Edilen Anomali Dağılımı")

# ==============================================================================
# 5. SONUÇLAR VE ÖNERİLER (ŞEKİL VE ÇİZELGE YOK - KILAVUZ KURALI)
# ==============================================================================
h1("5. SONUÇLAR VE ÖNERİLER")
body(
    "Bu çalışmada, hibrit ICMP/HTTPS-443 ölçüm mekanizması, EWMA tabanlı dinamik anomali tespiti, "
    "otomatik ağ geçidi yönlendirme ve Cloudflare D1 bulut senkronizasyonu özelliklerini tek bir "
    "sıfır bağımlılıklı yazılımda birleştiren çapraz platform bir ağ gözlemci sistemi "
    "gerçekleştirilmiştir. Windows ve Kali Linux ortamlarında 16 gün boyunca toplanan 32.266 gerçek "
    "ölçüm, hibrit yaklaşımın ICMP engelli ağlarda izleme sürekliliğini sağladığını ve bulut "
    "senkronizasyonunun %99,97 doğrulukla çalıştığını kanıtlamıştır."
)
body(
    "Sürdürülebilir kalkınma ve maliyet optimizasyonu perspektifinden bakıldığında, sistemin "
    "yalnızca standart kütüphane ile düşük öncelikli çalışması, ek sunucu donanımı gerektirmemesi "
    "ve küresel web trafiğinin yaklaşık beşte birini taşıyan Cloudflare'in ücretsiz Workers/D1 "
    "katmanından faydalanması enerji tüketimini ve altyapı maliyetini sıfıra yakın tutmaktadır. "
    "Kurumsal ölçekte her istemci/birim için ayrı ücretsiz hesap veya kademeli kuyruk yönetimiyle "
    "hem yüksek güvenilirlik hem de sürdürülebilir düşük maliyet bir arada sağlanabilmektedir. "
    "Girişimcilik ve yenilikçilik açısından "
    "sistem; KOBİ'ler, uzaktan çalışan ekipler ve çoklu internet hattına (fiber + 4G/5G yedek) "
    "sahip işletmeler için düşük maliyetli bir SD-WAN / bağlantı sürekliliği ürününe dönüştürülme "
    "potansiyeline sahiptir. Yeniden üretilebilirlik (reproducibility) ilkesi gereği tüm kaynak "
    "kodları, veritabanı şeması, örnek yapılandırma ve tek tıkla çalışan Windows/Linux kurulum "
    "betikleri açık kaynak olarak GitHub üzerinde (https://github.com/ensgkmn81/ag-gozlemci) "
    "yayınlanmıştır."
)
body(
    "Gelecek çalışmalarda; çoklu hedef (1.1.1.1, 8.8.8.8, 9.9.9.9) oylamalı kesinti doğrulaması, "
    "Cloudflare D1 üzerinde çoklu cihazları tek ekranda gösteren merkezi web kontrol paneli, "
    "Telegram/e-posta bildirim entegrasyonu ve makine öğrenmesi tabanlı proaktif kesinti tahmini "
    "eklenmesi önerilmektedir."
)

# ==============================================================================
# 6. KAYNAKLAR (IEEE / Nümerik — Türkçe kısaltmalar: c., sayı, ss.)
# ==============================================================================
h1("6. KAYNAKLAR")
refs = [
    "[1] J. Postel, \"Internet Control Message Protocol\", IETF RFC 792, ss. 1–21, 1981.",
    "[2] E. Rescorla, \"The Transport Layer Security (TLS) Protocol Version 1.3\", IETF RFC 8446, ss. 1–160, 2018.",
    "[3] V. Paxson, \"End-to-end Internet packet dynamics\", IEEE/ACM Transactions on Networking, c. 7, sayı 3, ss. 277–292, 1999.",
    "[4] S. W. Roberts, \"Control chart tests based on geometric moving averages\", Technometrics, c. 1, sayı 3, ss. 239–250, 1959.",
    "[5] P. Barford, J. Kline, D. Plonka, ve A. Ron, \"A signal analysis of network traffic anomalies\", Proceedings of the 2nd ACM SIGCOMM Workshop on Internet Measurement, ss. 71–82, 2002.",
    "[6] M. H. Bhuyan, D. K. Bhattacharyya, ve J. K. Kalita, \"Network anomaly detection: Methods, systems and tools\", IEEE Communications Surveys & Tutorials, c. 16, sayı 1, ss. 303–336, 2014.",
    "[7] M. D. Wilkinson vd., \"The FAIR Guiding Principles for scientific data management and stewardship\", Scientific Data, c. 3, sayı 1, ss. 1–9, 2016.",
    "[8] ISO/IEC 25010:2011, \"Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — System and software quality models\", International Organization for Standardization, 2011.",
    "[9] D. R. Hipp, \"SQLite Write-Ahead Logging (WAL) Documentation\", https://www.sqlite.org/wal.html (Erişim Tarihi: 24 Aralık 2026).",
    "[10] Cloudflare Inc., \"Cloudflare Workers and D1 Serverless SQL Database Documentation\", https://developers.cloudflare.com/d1/ (Erişim Tarihi: 24 Aralık 2026).",
]
for ref in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.75)
    r = p.add_run(ref)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)

# ==============================================================================
# 7. EKLER
# ==============================================================================
h1("7. EKLER")
h2("7.1. EK 1: Yapılandırma Dosyası Örneği (ayarlar.json)")
p_code1 = doc.add_paragraph()
p_code1.paragraph_format.line_spacing = 1.1
r_c1 = p_code1.add_run(
    '{\n'
    '  "olcum": { "aralik_sn": 5, "icmp_hedef": "1.1.1.1", "https_hedef": "1.1.1.1",\n'
    '             "https_port": 443, "icmp_gecis_hata_sayisi": 2, "icmp_tekrar_kontrol_sn": 300 },\n'
    '  "anomali": { "ewma_alfa": 0.1, "sigma_katsayi": 3.0, "tavan_katsayi": 3.0, "min_esik_ms": 80,\n'
    '               "ardisik_anomali": 3, "ardisik_kayip": 3, "kayip_orani_esik": 0.3 },\n'
    '  "aksiyon": { "mod": "SIMULASYON", "bekleme_sn": 300 },\n'
    '  "cloudflare": { "etkin": true, "gonderim_aralik_sn": 60, "paket_boyutu": 200 }\n'
    '}'
)
r_c1.font.name = "Consolas"
r_c1.font.size = Pt(9.5)

h2("7.2. EK 2: Cloudflare D1 Veritabanı Şeması (schema.sql)")
p_code2 = doc.add_paragraph()
p_code2.paragraph_format.line_spacing = 1.1
r_c2 = p_code2.add_run(
    'CREATE TABLE IF NOT EXISTS olcumler (\n'
    '    id INTEGER PRIMARY KEY AUTOINCREMENT, cihaz TEXT NOT NULL,\n'
    '    yerel_id INTEGER NOT NULL, zaman TEXT NOT NULL, yontem TEXT NOT NULL,\n'
    '    hedef TEXT, basarili INTEGER NOT NULL, rtt_ms REAL, tls_ms REAL,\n'
    '    kayip_orani REAL, esik_ms REAL, anomali INTEGER NOT NULL DEFAULT 0,\n'
    '    alindi TEXT NOT NULL DEFAULT (datetime(\'now\')), UNIQUE (cihaz, yerel_id)\n'
    ');'
)
r_c2.font.name = "Consolas"
r_c2.font.size = Pt(9.5)

# ==============================================================================
# ÖZGEÇMİŞ
# ==============================================================================
h1("ÖZGEÇMİŞ")
h2("KİŞİSEL BİLGİLER")
add_table(
    "",
    ["Alan", "Bilgi"],
    [
        ["Adı Soyadı", "Enes GÖKMEN"],
        ["Doğum Tarihi ve Yeri", "12.04.2005 / Muğla"],
        ["Yabancı Dil", "İngilizce (B1)"],
        ["E-posta", "gokmenenes19@gmail.com"],
        ["GitHub", "https://github.com/ensgkmn81/ag-gozlemci"],
    ]
)

h2("ÖĞRENİM DURUMU")
add_table(
    "",
    ["Derece", "Alan", "Okul / Üniversite", "Mezuniyet Yılı"],
    [
        ["Lisans", "Bilgisayar Mühendisliği", "Düzce Üniversitesi", "Devam Ediyor"],
        ["Lise", "—", "Açık Öğretim Lisesi", "2023"],
    ]
)

h2("PROJELER")
body(
    "Hibrit Ağ Gecikmesi İzleme, EWMA Tabanlı Dinamik Anomali Tespiti ve Otomatik Ağ Geçidi "
    "Yönlendirme Sistemi (2026) — Python (standart kütüphane), SQLite WAL, Cloudflare Workers/D1, "
    "Windows & Kali Linux. (https://github.com/ensgkmn81/ag-gozlemci)",
    "1. "
)
body(
    "Hava Durumu Web Uygulaması — Weather_Repo (2025) — HTML, CSS, JavaScript ve harici "
    "API entegrasyonu ile geliştirilen etkileşimli hava durumu uygulaması (Yaz Stajı Projesi). "
    "(https://github.com/ensgkmn81/Weather_Repo)",
    "2. "
)

out_path = "tez/BM401_Enes_Gokmen_Tez.docx"
doc.save(out_path)
print("TEZ_OK:", os.path.abspath(out_path), os.path.getsize(out_path))
