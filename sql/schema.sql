-- Teknik Servis ve Tamir Takip Sistemi
-- schema.sql  (Microsoft SQL Server)
-- Bu dosya boş bir veritabanında çalıştırılmalıdır. Veritabanı aşağıdaki gibi oluşturulabilir:
--   CREATE DATABASE TeknikServis;
--   USE TeknikServis;

CREATE TABLE Kullanici (
    kullanici_id  INT IDENTITY(1,1) NOT NULL,
    ad_soyad      NVARCHAR(100)     NOT NULL,
    telefon       VARCHAR(20)       NOT NULL,
    rol           NVARCHAR(20)      NOT NULL,
    CONSTRAINT PK_Kullanici PRIMARY KEY (kullanici_id),
    CONSTRAINT CK_Kullanici_rol CHECK (rol IN (N'Müşteri', N'Görevli', N'Teknisyen')),
    -- Diğer tabloların (kullanici_id, rol) ikilisine bağlanabilmesi için tanımlanmıştır.
    CONSTRAINT UQ_Kullanici_id_rol UNIQUE (kullanici_id, rol)
);

CREATE TABLE Cihaz (
    cihaz_id      INT IDENTITY(1,1) NOT NULL,
    musteri_id    INT               NOT NULL,
    cihaz_turu    NVARCHAR(50)      NOT NULL,
    marka_model   NVARCHAR(100)     NOT NULL,
    musteri_rol   AS CAST(N'Müşteri' AS NVARCHAR(20)) PERSISTED,
    CONSTRAINT PK_Cihaz PRIMARY KEY (cihaz_id),
    -- Cihaz yalnızca rolü "Müşteri" olan bir kullanıcıya bağlanabilir.
    CONSTRAINT FK_Cihaz_Musteri FOREIGN KEY (musteri_id, musteri_rol) REFERENCES Kullanici(kullanici_id, rol)
);

CREATE TABLE ServisTalebi (
    talep_id          INT IDENTITY(1,1) NOT NULL,
    cihaz_id          INT               NOT NULL,
    gorevli_id        INT               NULL,
    teknisyen_id      INT               NULL,
    ariza_aciklamasi  NVARCHAR(500)     NOT NULL,
    inceleme_notu     NVARCHAR(500)     NULL,
    durum             NVARCHAR(20)      NOT NULL CONSTRAINT DF_ServisTalebi_durum DEFAULT N'Açık',
    acilis_tarihi     DATETIME2(0)      NOT NULL CONSTRAINT DF_ServisTalebi_acilis DEFAULT SYSDATETIME(),
    teslim_tarihi     DATETIME2(0)      NULL,
    gorevli_rol       AS CAST(N'Görevli' AS NVARCHAR(20)) PERSISTED,
    teknisyen_rol     AS CAST(N'Teknisyen' AS NVARCHAR(20)) PERSISTED,
    CONSTRAINT PK_ServisTalebi PRIMARY KEY (talep_id),
    CONSTRAINT FK_ServisTalebi_Cihaz     FOREIGN KEY (cihaz_id)     REFERENCES Cihaz(cihaz_id),
    -- Talep yalnızca rolü "Görevli" olan bir kullanıcı tarafından atanabilir
    -- ve yalnızca rolü "Teknisyen" olan bir kullanıcıya verilebilir.
    CONSTRAINT FK_ServisTalebi_Gorevli   FOREIGN KEY (gorevli_id, gorevli_rol)     REFERENCES Kullanici(kullanici_id, rol),
    CONSTRAINT FK_ServisTalebi_Teknisyen FOREIGN KEY (teknisyen_id, teknisyen_rol) REFERENCES Kullanici(kullanici_id, rol),
    -- Talep yalnızca bu 7 durumdan birinde bulunabilir.
    CONSTRAINT CK_ServisTalebi_durum CHECK (durum IN
        (N'Açık', N'Atandı', N'İncelemede', N'Teklif Verildi', N'Onarımda', N'Kapandı', N'Teslim Edildi')),
    -- "Açık" dışındaki her durumda talebe bir teknisyen atanmış olmalıdır.
    CONSTRAINT CK_ServisTalebi_teknisyen CHECK (durum = N'Açık' OR teknisyen_id IS NOT NULL),
    -- Teslim edilen talebin teslim tarihi girilmiş olmalıdır.
    CONSTRAINT CK_ServisTalebi_teslim CHECK (durum <> N'Teslim Edildi' OR teslim_tarihi IS NOT NULL)
);

CREATE TABLE FiyatTeklifi (
    teklif_id          INT IDENTITY(1,1) NOT NULL,
    talep_id           INT               NOT NULL,
    ucret              DECIMAL(10,2)     NOT NULL,
    aciklama           NVARCHAR(300)     NOT NULL,
    gecerlilik_tarihi  DATE              NOT NULL,
    durum              NVARCHAR(20)      NOT NULL CONSTRAINT DF_FiyatTeklifi_durum DEFAULT N'Karar Bekliyor',
    CONSTRAINT PK_FiyatTeklifi PRIMARY KEY (teklif_id),
    CONSTRAINT FK_FiyatTeklifi_Talep FOREIGN KEY (talep_id) REFERENCES ServisTalebi(talep_id),
    -- Bir talep için yalnızca bir teklif hazırlanabilir.
    CONSTRAINT UQ_FiyatTeklifi_talep UNIQUE (talep_id),
    CONSTRAINT CK_FiyatTeklifi_ucret CHECK (ucret > 0),
    CONSTRAINT CK_FiyatTeklifi_durum CHECK (durum IN (N'Karar Bekliyor', N'Kabul Edildi', N'Reddedildi')),
    -- Onarim tablosunun (teklif_id, durum) ikilisine bağlanabilmesi için tanımlanmıştır.
    CONSTRAINT UQ_FiyatTeklifi_id_durum UNIQUE (teklif_id, durum)
);

CREATE TABLE Onarim (
    teklif_id         INT           NOT NULL,
    teklif_durumu     NVARCHAR(20)  NOT NULL CONSTRAINT DF_Onarim_teklif_durumu DEFAULT N'Kabul Edildi',
    baslangic_tarihi  DATETIME2(0)  NOT NULL CONSTRAINT DF_Onarim_baslangic DEFAULT SYSDATETIME(),
    bitis_tarihi      DATETIME2(0)  NULL,
    CONSTRAINT PK_Onarim PRIMARY KEY (teklif_id),
    -- Onarım kaydı yalnızca kabul edilmiş bir teklif için açılabilir (FR-07).
    CONSTRAINT CK_Onarim_teklif_durumu CHECK (teklif_durumu = N'Kabul Edildi'),
    CONSTRAINT FK_Onarim_Teklif FOREIGN KEY (teklif_id, teklif_durumu)
        REFERENCES FiyatTeklifi(teklif_id, durum),
    CONSTRAINT CK_Onarim_tarih CHECK (bitis_tarihi IS NULL OR bitis_tarihi >= baslangic_tarihi)
);
