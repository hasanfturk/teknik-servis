# Test Planı

Hazırlanma: 29.12.2026. Beklenen sonuçlar testler çalıştırılmadan önce yazılmıştır.

**Ortak ön koşul:** Her test turundan önce `python kurulum.py` ile veritabanı başlangıç durumuna getirilir ve uygulama çalışır durumdadır.

**Regresyon:** TC-01 – TC-04 yeni modülden önce ve sonra, aynı başlangıç verisiyle çalıştırılır.

## Yeni modülün gereksinimleri (Kurallı uyarı)

| ID | Gereksinim |
|---|---|
| FR-09 | Karar bekleyen bir teklifin son geçerlilik tarihine 0 – 3 gün kaldıysa uygulama "süresi yaklaşıyor" uyarısı gösterir. 4 gün veya daha fazla kaldıysa uyarı göstermez. |
| FR-10 | Karar bekleyen bir teklifin son geçerlilik tarihi geçtiyse uygulama "süresi doldu" uyarısı gösterir. |
| FR-11 | Uyarılar her sayfa açılışında güncel veriye göre yeniden değerlendirilir. Teklife karar verildiğinde uyarı kalkar. |

## Test case'ler

| Test ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| TC-01 | FR-01 | Normal, regresyon | Başlangıç verisi (8 talep) | Tür: Telefon; Model: Nokia G21; Arıza: Mikrofon çalışmıyor | Ayşe Yılmaz ile gir, Yeni talep, bilgileri yaz, Talebi gönder | "Talep oluşturuldu. Talep numaranız: 9" mesajı; talep 9 "Açık" durumunda |
| TC-02 | FR-05 | Geçersiz girdi, sınır değer, regresyon | Talep 3 "İncelemede" | Ücret: 0; İş: Hoparlör değişimi; Tarih: 10.01.2027 | Burak Aydın ile gir, talep 3'ü aç, bilgileri yaz, Teklifi gönder | "Ücret sıfırdan büyük olmalıdır." mesajı; talep 3 "İncelemede" kalır, teklif oluşmaz |
| TC-03 | FR-07 | Negatif, regresyon | Talep 4 "Teklif Verildi", teklif "Karar Bekliyor" | Talep 4 | Burak Aydın ile gir, talep 4'ü aç, Onarımı başlat | "Müşteri teklifi onaylamadan onarım başlatılamaz." mesajı; talep 4 "Teklif Verildi" kalır |
| TC-04 | NFR-02 | Negatif (yetki), regresyon | Talep 4 Zeynep Demir'e ait | Adres: /talep/4 | Ayşe Yılmaz ile gir, adres çubuğuna /talep/4 yaz | 403 sayfası: "Bu işlem için yetkiniz yok." |
| TC-05 | FR-09 | Sınır değer (3 gün), yeni modül | Talep 3 "İncelemede" | Ücret: 900; İş: Hoparlör değişimi; Tarih: bugün + 3 (01.01.2027) | Burak Aydın ile gir, talep 3'e teklif ver, Talepler sayfasını aç | Talep 3 için "süresi yaklaşıyor" uyarısı ve "3 gün kaldı" bilgisi görünür |
| TC-06 | FR-09 | Sınır değer (4 gün), yeni modül | Talep 3 "İncelemede" | Ücret: 900; İş: Hoparlör değişimi; Tarih: bugün + 4 (02.01.2027) | Burak Aydın ile gir, talep 3'e teklif ver, Talepler sayfasını aç | Talep 3 için uyarı görünmez |
| TC-07 | FR-10 | Normal, yeni modül | Talep 4'ün teklifi "Karar Bekliyor", son tarih 15.12.2026 | Talep 4 | Zeynep Demir ile gir, Talepler sayfasına bak | Talep 4 için "süresi doldu" uyarısı görünür |
| TC-08 | FR-11, FR-06 | Entegrasyon, yeni modül | TC-07'deki uyarı görünüyor | Karar: Reddet | Zeynep Demir ile talep 4'ü aç, Reddet, Talepler sayfasını aç | Talep 4 "Kapandı" olur; talep 4'ün uyarısı artık görünmez |
| TC-09 | FR-02 – FR-08 | Entegrasyon (uçtan uca) | Talep 1 "Açık" | Teknisyen: Burak Aydın; Not: Ekran kablosu gevşek; Ücret: 750; İş: Ekran kablosu değişimi; Tarih: 10.01.2027 | Elif atar; Burak not girer ve teklif verir; Ayşe onaylar; Burak onarımı başlatır ve tamamlar; Elif teslim eder | Durumlar sırayla Atandı, İncelemede, Teklif Verildi, Onarımda, Teslim Edildi olur; teslim tarihi dolar |
| TC-10 | FR-05 | Sınır değer (en küçük geçerli ücret) | Talep 3 "İncelemede" | Ücret: 0,01; İş: Temizlik; Tarih: 10.01.2027 | Burak Aydın ile gir, talep 3'e teklif ver | "Fiyat teklifi müşteriye sunuldu." mesajı; ücret 0.01 TL, talep "Teklif Verildi" |
| TC-11 | FR-05, FR-06 | Negatif, sınır dışı değer (S-03 bulgusundan) | Talep 4'ün teklifi "Karar Bekliyor", son tarih 15.12.2026 (geçmiş) | Karar: Onayla | Zeynep Demir ile gir, talep 4'ü aç, Onayla | Süresi dolmuş teklif onaylanamaz; talep 4 "Teklif Verildi", teklif "Karar Bekliyor" kalır |
| TC-12 | FR-06 | Sınır değer (son gün) | Talep 3 "İncelemede" | Ücret: 900; İş: Hoparlör değişimi; Tarih: bugün (29.12.2026); Karar: Onayla | Burak Aydın talep 3'e teklif verir; Mehmet Kaya talep 3'ü açar, Onayla | Son gün teklif hâlâ geçerlidir; talep 3 "Onarımda", teklif "Kabul Edildi" olur |

TC-11 ve TC-12, statik incelemeden sonra ve çalıştırılmadan önce eklenmiştir.
