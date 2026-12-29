"""MS SQL Server bağlantısı ve sorgu yardımcıları."""
import os
from contextlib import contextmanager

import pyodbc

SUNUCU = os.environ.get("DB_SERVER", r".\SQLEXPRESS01")
VERITABANI = os.environ.get("DB_NAME", "TeknikServisFinal")


def surucu_bul():
    """Bilgisayarda kurulu en yeni SQL Server ODBC sürücüsünü döndürür."""
    adaylar = [s for s in pyodbc.drivers() if s.startswith("ODBC Driver") and "SQL Server" in s]
    if not adaylar:
        raise RuntimeError(
            "SQL Server için ODBC sürücüsü bulunamadı. "
            "'ODBC Driver 18 for SQL Server' kurulmalıdır."
        )
    return max(adaylar, key=lambda s: int("".join(c for c in s if c.isdigit()) or 0))


def baglan(veritabani=None, autocommit=False):
    # Windows hesabı ile bağlanılır; kodda kullanıcı adı veya parola tutulmaz.
    return pyodbc.connect(
        f"DRIVER={{{surucu_bul()}}};SERVER={SUNUCU};DATABASE={veritabani or VERITABANI};"
        "Trusted_Connection=yes;TrustServerCertificate=yes;",
        autocommit=autocommit,
        timeout=5,
    )


@contextmanager
def islem():
    """Tek bir veritabanı işlemi: hata olursa tamamı geri alınır."""
    baglanti = baglan()
    try:
        yield baglanti.cursor()
        baglanti.commit()
    except Exception:
        baglanti.rollback()
        raise
    finally:
        baglanti.close()


def satirlar(imlec, sql, *parametreler):
    imlec.execute(sql, parametreler)
    adlar = [s[0] for s in imlec.description]
    return [dict(zip(adlar, satir)) for satir in imlec.fetchall()]


def tek(imlec, sql, *parametreler):
    sonuc = satirlar(imlec, sql, *parametreler)
    return sonuc[0] if sonuc else None
