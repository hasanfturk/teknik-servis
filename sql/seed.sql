-- Teknik Servis ve Tamir Takip Sistemi
-- seed.sql  (schema.sql dosyasından sonra çalıştırılmalıdır)

SET IDENTITY_INSERT Kullanici ON;
INSERT INTO Kullanici (kullanici_id, ad_soyad, telefon, rol) VALUES
(1, N'Ayşe Yılmaz',  '0532 111 2233', N'Müşteri'),
(2, N'Mehmet Kaya',  '0541 222 3344', N'Müşteri'),
(3, N'Zeynep Demir', '0555 333 4455', N'Müşteri'),
(4, N'Can Öztürk',   '0507 444 5566', N'Müşteri'),
(5, N'Elif Şahin',   '0212 555 6677', N'Görevli'),
(6, N'Burak Aydın',  '0212 555 6678', N'Teknisyen'),
(7, N'Selin Koç',    '0212 555 6679', N'Teknisyen');
SET IDENTITY_INSERT Kullanici OFF;

SET IDENTITY_INSERT Cihaz ON;
INSERT INTO Cihaz (cihaz_id, musteri_id, cihaz_turu, marka_model) VALUES
(1, 1, N'Dizüstü Bilgisayar', N'Lenovo IdeaPad 3'),
(2, 1, N'Telefon',            N'Samsung Galaxy A54'),
(3, 2, N'Telefon',            N'iPhone 13'),
(4, 3, N'Tablet',             N'iPad 9. Nesil'),
(5, 4, N'Dizüstü Bilgisayar', N'HP Pavilion 15'),
(6, 2, N'Akıllı Saat',        N'Apple Watch SE'),
(7, 3, N'Yazıcı',             N'Canon Pixma G3410'),
(8, 4, N'Telefon',            N'Xiaomi Redmi Note 12');
SET IDENTITY_INSERT Cihaz OFF;

-- Örnek veride her durumdan en az bir talep bulunmaktadır.
SET IDENTITY_INSERT ServisTalebi ON;
INSERT INTO ServisTalebi
    (talep_id, cihaz_id, gorevli_id, teknisyen_id, ariza_aciklamasi, inceleme_notu, durum, acilis_tarihi, teslim_tarihi)
VALUES
(1, 1, NULL, NULL, N'Ekran ara ara titriyor',            NULL,                                    N'Açık',           '2026-11-24 10:15', NULL),
(2, 2, 5,    6,    N'Telefon şarj olmuyor',              NULL,                                    N'Atandı',         '2026-11-23 14:30', NULL),
(3, 3, 5,    6,    N'Hoparlörden ses gelmiyor',          N'Hoparlör bağlantısı gevşek olabilir', N'İncelemede',     '2026-11-21 09:40', NULL),
(4, 4, 5,    6,    N'Ekran kırık',                       N'Ekran camı ve dokunmatik değişmeli',  N'Teklif Verildi', '2026-11-19 11:05', NULL),
(5, 5, 5,    7,    N'Bilgisayar çok ısınıyor',           N'Fan tozlu, termal macun kurumuş',     N'Teklif Verildi', '2026-11-18 16:20', NULL),
(6, 6, 5,    7,    N'Saat açılmıyor',                    N'Batarya şişmiş',                      N'Onarımda',       '2026-11-16 13:00', NULL),
(7, 7, 5,    6,    N'Kağıt sıkışıyor',                   N'Kağıt besleme ünitesi arızalı',       N'Kapandı',        '2026-11-14 10:45', NULL),
(8, 8, 5,    7,    N'Kamera bulanık çekiyor',            N'Arka kamera modülü değişmeli',        N'Teslim Edildi',  '2026-11-12 15:10', '2026-11-20 17:00');
SET IDENTITY_INSERT ServisTalebi OFF;

SET IDENTITY_INSERT FiyatTeklifi ON;
INSERT INTO FiyatTeklifi (teklif_id, talep_id, ucret, aciklama, gecerlilik_tarihi, durum) VALUES
(1, 4, 4250.00, N'Ekran ve dokunmatik panel değişimi', '2026-12-15', N'Karar Bekliyor'),
(2, 5, 1200.00, N'Fan temizliği ve termal macun',      '2026-12-12', N'Karar Bekliyor'),
(3, 6, 1850.00, N'Batarya değişimi',                   '2026-12-01', N'Kabul Edildi'),
(4, 7, 2600.00, N'Kağıt besleme ünitesi değişimi',     '2026-11-28', N'Reddedildi'),
(5, 8, 3100.00, N'Arka kamera modülü değişimi',        '2026-11-25', N'Kabul Edildi');
SET IDENTITY_INSERT FiyatTeklifi OFF;

-- Onarım kayıtları yalnızca kabul edilen teklifler (3 ve 5) için eklenmiştir.
INSERT INTO Onarim (teklif_id, teklif_durumu, baslangic_tarihi, bitis_tarihi) VALUES
(3, N'Kabul Edildi', '2026-11-19 10:00', NULL),
(5, N'Kabul Edildi', '2026-11-16 09:30', '2026-11-19 18:00');
