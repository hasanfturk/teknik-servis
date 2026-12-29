"""Veritabanını oluşturur ve örnek verilerle BAŞLANGIÇ DURUMUNA getirir.

Uyarı: DB_NAME veritabanındaki mevcut proje tabloları silinip yeniden kurulur.
"""
from pathlib import Path

import db

SQL = Path(__file__).parent / "sql"
TABLOLAR = ["Onarim", "FiyatTeklifi", "ServisTalebi", "Cihaz", "Kullanici"]


def betik_calistir(imlec, dosya):
    imlec.execute((SQL / dosya).read_text(encoding="utf-8"))
    while imlec.nextset():  # sonraki komutlardaki hatalar da görünsün
        pass


def main():
    ana = db.baglan("master", autocommit=True)
    ad = db.VERITABANI.replace("]", "]]")
    if ana.execute("SELECT DB_ID(?)", db.VERITABANI).fetchone()[0] is None:
        ana.execute(f"CREATE DATABASE [{ad}]")
    ana.close()

    with db.islem() as imlec:
        for tablo in TABLOLAR:
            imlec.execute(f"DROP TABLE IF EXISTS {tablo}")
        betik_calistir(imlec, "schema.sql")
        betik_calistir(imlec, "seed.sql")
        sayilar = {t: imlec.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in reversed(TABLOLAR)}

    print(f"{db.VERITABANI} başlangıç durumuna getirildi.")
    for tablo, sayi in sayilar.items():
        print(f"  {tablo}: {sayi} kayıt")


if __name__ == "__main__":
    main()
