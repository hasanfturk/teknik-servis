# Teknik Servis ve Tamir Takip Sistemi

SE 342 final projesi. Vizede tanımlanan FR-01 – FR-08 gereksinimlerini karşılayan, Microsoft SQL Server ile çalışan Flask web uygulaması.

## Gerekenler

- Python 3.10 veya üzeri
- SQL Server Express (varsayılan sunucu: `.\SQLEXPRESS`, Windows ile giriş)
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

Farklı bir sunucu veya veritabanı için `DB_SERVER` ve `DB_NAME` ortam değişkenleri kullanılabilir.

## Giriş

Demo girişidir: listeden kullanıcı seçilir, parola yoktur. Kullanıcıların önceden kayıtlı olduğu varsayılır. Veriler hayalîdir.

| Rol | Kullanıcılar |
|---|---|
| Müşteri | Ayşe Yılmaz, Mehmet Kaya, Zeynep Demir, Can Öztürk |
| Görevli | Elif Şahin |
| Teknisyen | Burak Aydın, Selin Koç |

## Dosyalar

| Dosya | İçerik |
|---|---|
| app.py | Sayfalar ve iş kuralları |
| db.py | Veritabanı bağlantısı |
| kurulum.py | Veritabanını kurar / sıfırlar |
| sql/ | schema.sql, seed.sql, queries.sql |
| templates/, static/ | Ekranlar |
