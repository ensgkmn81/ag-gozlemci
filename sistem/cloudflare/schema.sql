CREATE TABLE IF NOT EXISTS olcumler (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    cihaz       TEXT    NOT NULL,
    yerel_id    INTEGER NOT NULL,
    zaman       TEXT    NOT NULL,
    yontem      TEXT    NOT NULL,
    hedef       TEXT,
    basarili    INTEGER NOT NULL,
    rtt_ms      REAL,
    tls_ms      REAL,
    kayip_orani REAL,
    esik_ms     REAL,
    anomali     INTEGER NOT NULL DEFAULT 0,
    alindi      TEXT    NOT NULL DEFAULT (datetime('now')),
    UNIQUE (cihaz, yerel_id)
);
CREATE INDEX IF NOT EXISTS ix_olcumler_cihaz_zaman ON olcumler(cihaz, zaman);

CREATE TABLE IF NOT EXISTS aksiyon_kayitlari (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    cihaz       TEXT    NOT NULL,
    yerel_id    INTEGER NOT NULL,
    zaman       TEXT    NOT NULL,
    neden       TEXT    NOT NULL,
    mod         TEXT    NOT NULL,
    komut       TEXT,
    sonuc       TEXT    NOT NULL,
    detay       TEXT,
    alindi      TEXT    NOT NULL DEFAULT (datetime('now')),
    UNIQUE (cihaz, yerel_id)
);
CREATE INDEX IF NOT EXISTS ix_aksiyon_cihaz_zaman ON aksiyon_kayitlari(cihaz, zaman);
