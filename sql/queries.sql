-- Teknik Servis ve Tamir Takip Sistemi
-- queries.sql  (seed.sql dosyasından sonra çalıştırılmalıdır)
-- Açık kabul edilen durumlar: Açık, Atandı, İncelemede, Teklif Verildi, Onarımda

-- Sorgu 1: Seçilen teknisyene atanmış açık servis talepleri listelenir.
DECLARE @teknisyen_id INT = 6;   -- 6 numaralı kullanıcı Burak Aydın'dır; farklı bir teknisyen için bu değer değiştirilebilir.

SELECT t.talep_id,
       m.ad_soyad      AS musteri,
       c.cihaz_turu,
       c.marka_model,
       t.ariza_aciklamasi,
       t.durum,
       t.acilis_tarihi
FROM ServisTalebi t
JOIN Cihaz c     ON c.cihaz_id = t.cihaz_id
JOIN Kullanici m ON m.kullanici_id = c.musteri_id
WHERE t.teknisyen_id = @teknisyen_id
  AND t.durum IN (N'Açık', N'Atandı', N'İncelemede', N'Teklif Verildi', N'Onarımda')
ORDER BY t.acilis_tarihi;


-- Sorgu 2: Müşteri kararı bekleyen fiyat teklifleri listelenir.
SELECT f.teklif_id,
       f.talep_id,
       m.ad_soyad      AS musteri,
       c.marka_model,
       f.aciklama,
       f.ucret,
       f.gecerlilik_tarihi
FROM FiyatTeklifi f
JOIN ServisTalebi t ON t.talep_id = f.talep_id
JOIN Cihaz c        ON c.cihaz_id = t.cihaz_id
JOIN Kullanici m    ON m.kullanici_id = c.musteri_id
WHERE f.durum = N'Karar Bekliyor'
ORDER BY f.gecerlilik_tarihi;
