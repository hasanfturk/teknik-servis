# Teknik Servis ve Tamir Takip Sistemi

SE 342 final projesi. Vizede tanımlanan FR-01 – FR-08 gereksinimlerini ve teklif süresi uyarı modülünü (FR-09 – FR-11) içeren, Microsoft SQL Server ile çalışan Flask web uygulaması.

## Gerekenler

- Python 3.10 veya üzeri
- SQL Server Express (varsayılan sunucu: `.\SQLEXPRESS01`, Windows ile giriş)
- ODBC Driver 17 veya 18 for SQL Server

## Çalıştırma

Proje klasöründe Komut İstemi açılır:

```
python -m pip install -r requirements.txt
python kurulum.py
python app.py
```

Uygulama http://127.0.0.1:5000 adresinde açılır.

`kurulum.py`, `TeknikServisFinal` veritabanını oluşturur ve örnek verileri yükler. Tekrar çalıştırıldığında bu veritabanını **başlangıç durumuna döndürür** (testlerin aynı verilerle tekrarlanması için). Vizedeki `TeknikServis` veritabanına dokunmaz.

Sunucu adı farklıysa, komutlardan önce aynı pencerede ayarlanır:

```
set DB_SERVER=.\SQLEXPRESS
```

Veritabanı adı da `DB_NAME` ile değiştirilebilir.

## Giriş

Demo girişidir: listeden kullanıcı seçilir, parola yoktur. Kullanıcıların önceden kayıtlı olduğu varsayılır. Veriler hayalîdir.

| Rol | Kullanıcılar |
|---|---|
| Müşteri | Ayşe Yılmaz, Mehmet Kaya, Zeynep Demir, Can Öztürk |
| Görevli | Elif Şahin |
| Teknisyen | Burak Aydın, Selin Koç |

## Yeni modül: teklif süresi uyarısı

Karar bekleyen tekliflerde son geçerlilik tarihine 0 – 3 gün kaldıysa "süresi yaklaşıyor", tarih geçtiyse "süresi doldu" uyarısı gösterilir. Uyarılar mevcut `FiyatTeklifi` verisinden her sayfa açılışında hesaplanır; şema değişmemiştir. Eşik `app.py` içindeki `UYARI_GUN` değeridir.

## Dosyalar

| Dosya | İçerik |
|---|---|
| app.py | Sayfalar ve iş kuralları |
| db.py | Veritabanı bağlantısı |
| kurulum.py | Veritabanını kurar / sıfırlar |
| TEST_PLANI.md | Gereksinimler ve test case'ler |
| STATIK_INCELEME.md | Statik inceleme bulguları |
| kanit/ | Test ekran görüntüleri |
| belgeler/ | Gereksinim belgesi, Use Case diyagramı ve ERD |
| sql/ | schema.sql, seed.sql, queries.sql |
| templates/, static/ | Ekranlar |
