"""Teknik Servis ve Tamir Takip Sistemi - web uygulaması (FR-01 ... FR-11)."""
import os
import secrets
from datetime import date
from decimal import Decimal, InvalidOperation
from functools import wraps

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

import db

app = Flask(__name__)
# Anahtar kodda tutulmaz: ortam değişkeninden okunur, yoksa her açılışta rastgele üretilir.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

MUSTERI, GOREVLI, TEKNISYEN = "Müşteri", "Görevli", "Teknisyen"
ACIK_DURUMLAR = ("Açık", "Atandı", "İncelemede", "Teklif Verildi", "Onarımda")
EN_YUKSEK_UCRET = Decimal("99999999.99")  # DECIMAL(10,2) üst sınırı
UYARI_GUN = 3  # FR-09: son geçerlilik tarihine bu kadar gün veya daha az kalınca uyarı verilir

TALEP_SORGUSU = """
SELECT t.talep_id, t.durum, t.ariza_aciklamasi, t.inceleme_notu, t.acilis_tarihi, t.teslim_tarihi,
       t.teknisyen_id, c.cihaz_turu, c.marka_model, c.musteri_id,
       m.ad_soyad AS musteri, k.ad_soyad AS teknisyen,
       f.teklif_id, f.ucret, f.aciklama AS teklif_aciklamasi, f.gecerlilik_tarihi, f.durum AS teklif_durumu,
       o.baslangic_tarihi, o.bitis_tarihi
FROM ServisTalebi t
JOIN Cihaz c ON c.cihaz_id = t.cihaz_id
JOIN Kullanici m ON m.kullanici_id = c.musteri_id
LEFT JOIN Kullanici k ON k.kullanici_id = t.teknisyen_id
LEFT JOIN FiyatTeklifi f ON f.talep_id = t.talep_id
LEFT JOIN Onarim o ON o.teklif_id = f.teklif_id
"""


class KuralHatasi(Exception):
    """Kullanıcıya gösterilecek iş kuralı veya girdi hatası."""


# ---------- Yardımcılar ----------

def metin_al(alan, etiket, en_fazla):
    deger = request.form.get(alan, "").strip()
    if not deger:
        raise KuralHatasi(f"{etiket} boş bırakılamaz.")
    if len(deger) > en_fazla:
        raise KuralHatasi(f"{etiket} en fazla {en_fazla} karakter olabilir.")
    return deger


def tamsayi_al(alan, etiket):
    try:
        return int(request.form.get(alan, ""))
    except ValueError:
        raise KuralHatasi(f"{etiket} seçilmelidir.") from None


def ucret_al():
    try:
        ucret = Decimal(request.form.get("ucret", "").strip().replace(",", "."))
    except InvalidOperation:
        raise KuralHatasi("Ücret geçerli bir sayı olmalıdır.") from None
    if not ucret.is_finite():
        raise KuralHatasi("Ücret geçerli bir sayı olmalıdır.")
    if ucret <= 0:
        raise KuralHatasi("Ücret sıfırdan büyük olmalıdır.")
    if ucret > EN_YUKSEK_UCRET or ucret != ucret.quantize(Decimal("0.01")):
        raise KuralHatasi("Ücret en fazla 99.999.999,99 ve iki ondalık basamaklı olabilir.")
    return ucret


def gecerlilik_al():
    try:
        tarih = date.fromisoformat(request.form.get("gecerlilik_tarihi", ""))
    except ValueError:
        raise KuralHatasi("Geçerlilik tarihi seçilmelidir.") from None
    if tarih < date.today():
        raise KuralHatasi("Geçerlilik tarihi bugünden önce olamaz.")
    return tarih


def rol_gerekli(*roller):
    """NFR-02: işlem yalnızca izin verilen rollerle yapılabilir."""
    def sarmala(islev):
        @wraps(islev)
        def kontrol(*args, **kwargs):
            if g.kullanici is None:
                return redirect(url_for("giris"))
            if roller and g.kullanici["rol"] not in roller:
                abort(403)
            return islev(*args, **kwargs)
        return kontrol
    return sarmala


def talep_getir(imlec, talep_id):
    """Talebi getirir; kullanıcının görme yetkisi yoksa 403 döndürür."""
    talep = db.tek(imlec, TALEP_SORGUSU + " WHERE t.talep_id = ?", talep_id)
    if talep is None:
        abort(404)
    ben = g.kullanici
    if ben["rol"] == MUSTERI and talep["musteri_id"] != ben["kullanici_id"]:
        abort(403)
    if ben["rol"] == TEKNISYEN and talep["teknisyen_id"] != ben["kullanici_id"]:
        abort(403)
    return talep


def teklif_uyarisi(talep, bugun):
    """FR-09, FR-10: karar bekleyen teklifin süresi için uyarı metni; uyarı yoksa None."""
    if talep["teklif_durumu"] != "Karar Bekliyor":
        return None
    son_gun = talep["gecerlilik_tarihi"]
    kalan = (son_gun - bugun).days
    on_ek = f"Talep {talep['talep_id']} ({talep['marka_model']}):"
    if kalan < 0:
        return f"{on_ek} teklifin süresi doldu. Son geçerlilik tarihi: {son_gun:%d.%m.%Y}"
    if kalan <= UYARI_GUN:
        sure = "bugün son gün" if kalan == 0 else f"{kalan} gün kaldı"
        return f"{on_ek} teklifin süresi yaklaşıyor, {sure}. Son geçerlilik tarihi: {son_gun:%d.%m.%Y}"
    return None


def uyarilari_bul(talepler):
    """FR-11: uyarılar saklanmaz, her sayfa açılışında güncel veriden hesaplanır."""
    bugun = date.today()
    return [u for u in (teklif_uyarisi(t, bugun) for t in talepler) if u]


def durum_bekle(talep, *durumlar):
    if talep["durum"] not in durumlar:
        raise KuralHatasi(f"Bu işlem \"{talep['durum']}\" durumundaki bir talepte yapılamaz.")


def degisti_mi(imlec):
    """Kayıt bu sırada başka bir işlemle değiştiyse güncelleme 0 satır etkiler."""
    if imlec.rowcount != 1:
        raise KuralHatasi("Kayıt bu sırada değişti. Sayfayı yenileyip tekrar deneyin.")


def talebe_don(talep_id, mesaj):
    flash(mesaj, "basari")
    return redirect(url_for("talep_detay", talep_id=talep_id))


@app.before_request
def kullaniciyi_yukle():
    g.kullanici = None
    if request.endpoint != "static" and "kullanici_id" in session:
        with db.islem() as imlec:
            g.kullanici = db.tek(
                imlec, "SELECT kullanici_id, ad_soyad, rol FROM Kullanici WHERE kullanici_id = ?",
                session["kullanici_id"])


@app.errorhandler(KuralHatasi)
def kural_hatasi(hata):
    flash(str(hata), "hata")
    talep_id = (request.view_args or {}).get("talep_id")
    hedef = url_for("talep_detay", talep_id=talep_id) if talep_id else url_for(request.endpoint)
    return redirect(hedef)


@app.errorhandler(403)
def yetkisiz(_):
    return render_template("hata.html", kod=403, mesaj="Bu işlem için yetkiniz yok."), 403


@app.errorhandler(404)
def bulunamadi(_):
    return render_template("hata.html", kod=404, mesaj="Kayıt bulunamadı."), 404


# ---------- Giriş ----------

@app.route("/giris", methods=["GET", "POST"])
def giris():
    """Demo girişi: varsayım gereği kullanıcılar önceden kayıtlıdır, parola kullanılmaz."""
    with db.islem() as imlec:
        kullanicilar = db.satirlar(imlec, "SELECT kullanici_id, ad_soyad, rol FROM Kullanici ORDER BY kullanici_id")
    if request.method == "POST":
        secilen = tamsayi_al("kullanici_id", "Kullanıcı")
        if secilen not in [k["kullanici_id"] for k in kullanicilar]:
            raise KuralHatasi("Kullanıcı bulunamadı.")
        session.clear()
        session["kullanici_id"] = secilen
        return redirect(url_for("talepler"))
    return render_template("giris.html", kullanicilar=kullanicilar)


@app.post("/cikis")
def cikis():
    session.clear()
    return redirect(url_for("giris"))


# ---------- Listeleme ve detay ----------

@app.get("/")
@rol_gerekli()
def talepler():
    """FR-03: teknisyen kendi açık taleplerini, müşteri kendi taleplerini, görevli hepsini görür."""
    ben = g.kullanici
    if ben["rol"] == MUSTERI:
        kosul, parametreler = " WHERE c.musteri_id = ?", [ben["kullanici_id"]]
    elif ben["rol"] == TEKNISYEN:
        yerler = ", ".join("?" for _ in ACIK_DURUMLAR)
        kosul = f" WHERE t.teknisyen_id = ? AND t.durum IN ({yerler})"
        parametreler = [ben["kullanici_id"], *ACIK_DURUMLAR]
    else:
        kosul, parametreler = "", []
    with db.islem() as imlec:
        liste = db.satirlar(imlec, TALEP_SORGUSU + kosul + " ORDER BY t.talep_id", *parametreler)
    return render_template("talepler.html", talepler=liste, uyarilar=uyarilari_bul(liste))


@app.get("/talep/<int:talep_id>")
@rol_gerekli()
def talep_detay(talep_id):
    with db.islem() as imlec:
        talep = talep_getir(imlec, talep_id)
        teknisyenler = db.satirlar(
            imlec, "SELECT kullanici_id, ad_soyad FROM Kullanici WHERE rol = ? ORDER BY ad_soyad", TEKNISYEN)
    return render_template("talep.html", t=talep, teknisyenler=teknisyenler, uyarilar=uyarilari_bul([talep]))


# ---------- Müşteri işlemleri ----------

@app.route("/talep/yeni", methods=["GET", "POST"])
@rol_gerekli(MUSTERI)
def talep_yeni():
    """FR-01: müşteri servis talebi açar; talep numarasını veritabanı verir, durum "Açık" başlar."""
    if request.method == "GET":
        return render_template("talep_yeni.html")
    tur = metin_al("cihaz_turu", "Cihaz türü", 50)
    model = metin_al("marka_model", "Marka ve model", 100)
    ariza = metin_al("ariza_aciklamasi", "Arıza açıklaması", 500)
    with db.islem() as imlec:
        cihaz = db.tek(
            imlec, "INSERT INTO Cihaz (musteri_id, cihaz_turu, marka_model) OUTPUT INSERTED.cihaz_id VALUES (?, ?, ?)",
            g.kullanici["kullanici_id"], tur, model)
        talep = db.tek(
            imlec, "INSERT INTO ServisTalebi (cihaz_id, ariza_aciklamasi) OUTPUT INSERTED.talep_id VALUES (?, ?)",
            cihaz["cihaz_id"], ariza)
    return talebe_don(talep["talep_id"], f"Talep oluşturuldu. Talep numaranız: {talep['talep_id']}")


@app.post("/talep/<int:talep_id>/karar")
@rol_gerekli(MUSTERI)
def teklif_karar(talep_id):
    """FR-06: müşteri teklifi onaylar (Onarımda) veya reddeder (Kapandı); süresi dolan teklif onaylanamaz."""
    kararlar = {"onayla": ("Kabul Edildi", "Onarımda"), "reddet": ("Reddedildi", "Kapandı")}
    if request.form.get("karar") not in kararlar:
        raise KuralHatasi("Geçerli bir karar seçilmelidir.")
    teklif_durumu, talep_durumu = kararlar[request.form["karar"]]
    with db.islem() as imlec:
        talep = talep_getir(imlec, talep_id)
        durum_bekle(talep, "Teklif Verildi")
        if request.form["karar"] == "onayla" and talep["gecerlilik_tarihi"] < date.today():
            raise KuralHatasi("Teklifin süresi dolduğu için onaylanamaz. Teklif yalnızca reddedilebilir.")
        imlec.execute("UPDATE FiyatTeklifi SET durum = ? WHERE teklif_id = ? AND durum = ?",
                      (teklif_durumu, talep["teklif_id"], "Karar Bekliyor"))
        degisti_mi(imlec)
        imlec.execute("UPDATE ServisTalebi SET durum = ? WHERE talep_id = ? AND durum = ?",
                      (talep_durumu, talep_id, "Teklif Verildi"))
        degisti_mi(imlec)
    return talebe_don(talep_id, f"Teklif: {teklif_durumu}. Talep durumu: {talep_durumu}.")


# ---------- Görevli işlemleri ----------

@app.post("/talep/<int:talep_id>/ata")
@rol_gerekli(GOREVLI)
def talep_ata(talep_id):
    """FR-02: görevli açık talebi bir teknisyene atar."""
    teknisyen_id = tamsayi_al("teknisyen_id", "Teknisyen")
    with db.islem() as imlec:
        durum_bekle(talep_getir(imlec, talep_id), "Açık")
        teknisyen = db.tek(imlec, "SELECT ad_soyad FROM Kullanici WHERE kullanici_id = ? AND rol = ?",
                           teknisyen_id, TEKNISYEN)
        if teknisyen is None:
            raise KuralHatasi("Seçilen kullanıcı bir teknisyen değil.")
        imlec.execute("UPDATE ServisTalebi SET gorevli_id = ?, teknisyen_id = ?, durum = ? "
                      "WHERE talep_id = ? AND durum = ?",
                      (g.kullanici["kullanici_id"], teknisyen_id, "Atandı", talep_id, "Açık"))
        degisti_mi(imlec)
    return talebe_don(talep_id, f"Talep {teknisyen['ad_soyad']} adlı teknisyene atandı.")


@app.post("/talep/<int:talep_id>/teslim")
@rol_gerekli(GOREVLI)
def teslim_et(talep_id):
    """FR-08: onarımı bitmiş cihazın teslimi kaydedilir."""
    with db.islem() as imlec:
        talep = talep_getir(imlec, talep_id)
        durum_bekle(talep, "Onarımda")
        if talep["bitis_tarihi"] is None:
            raise KuralHatasi("Onarım bitmeden cihaz teslim edilemez.")
        imlec.execute("UPDATE ServisTalebi SET durum = ?, teslim_tarihi = SYSDATETIME() "
                      "WHERE talep_id = ? AND durum = ?", ("Teslim Edildi", talep_id, "Onarımda"))
        degisti_mi(imlec)
    return talebe_don(talep_id, "Cihaz müşteriye teslim edildi.")


# ---------- Teknisyen işlemleri ----------

@app.post("/talep/<int:talep_id>/inceleme")
@rol_gerekli(TEKNISYEN)
def inceleme_kaydet(talep_id):
    """FR-04: inceleme notu girilir, talep "İncelemede" olur."""
    notu = metin_al("inceleme_notu", "İnceleme notu", 500)
    with db.islem() as imlec:
        durum_bekle(talep_getir(imlec, talep_id), "Atandı")
        imlec.execute("UPDATE ServisTalebi SET inceleme_notu = ?, durum = ? WHERE talep_id = ? AND durum = ?",
                      (notu, "İncelemede", talep_id, "Atandı"))
        degisti_mi(imlec)
    return talebe_don(talep_id, "İnceleme notu kaydedildi.")


@app.post("/talep/<int:talep_id>/teklif")
@rol_gerekli(TEKNISYEN)
def teklif_ver(talep_id):
    """FR-05: incelenen cihaz için fiyat teklifi hazırlanır."""
    ucret = ucret_al()
    aciklama = metin_al("aciklama", "Teklif açıklaması", 300)
    gecerlilik = gecerlilik_al()
    with db.islem() as imlec:
        durum_bekle(talep_getir(imlec, talep_id), "İncelemede")
        imlec.execute("UPDATE ServisTalebi SET durum = ? WHERE talep_id = ? AND durum = ?",
                      ("Teklif Verildi", talep_id, "İncelemede"))
        degisti_mi(imlec)
        imlec.execute("INSERT INTO FiyatTeklifi (talep_id, ucret, aciklama, gecerlilik_tarihi) VALUES (?, ?, ?, ?)",
                      (talep_id, ucret, aciklama, gecerlilik))
    return talebe_don(talep_id, "Fiyat teklifi müşteriye sunuldu.")


@app.post("/talep/<int:talep_id>/onarim-baslat")
@rol_gerekli(TEKNISYEN)
def onarim_baslat(talep_id):
    """FR-07: onarım yalnızca teklif kabul edildiyse başlar."""
    with db.islem() as imlec:
        talep = talep_getir(imlec, talep_id)
        if talep["teklif_durumu"] != "Kabul Edildi":
            raise KuralHatasi("Müşteri teklifi onaylamadan onarım başlatılamaz.")
        if talep["baslangic_tarihi"] is not None:
            raise KuralHatasi("Bu talebin onarımı zaten başlatılmış.")
        imlec.execute("INSERT INTO Onarim (teklif_id) VALUES (?)", (talep["teklif_id"],))
    return talebe_don(talep_id, "Onarım başlatıldı.")


@app.post("/talep/<int:talep_id>/onarim-bitir")
@rol_gerekli(TEKNISYEN)
def onarim_bitir(talep_id):
    """FR-08: onarımın bitiş tarihi girilir, talep teslime kadar "Onarımda" kalır."""
    with db.islem() as imlec:
        talep = talep_getir(imlec, talep_id)
        if talep["baslangic_tarihi"] is None or talep["bitis_tarihi"] is not None:
            raise KuralHatasi("Devam eden bir onarım yok.")
        imlec.execute("UPDATE Onarim SET bitis_tarihi = SYSDATETIME() WHERE teklif_id = ? AND bitis_tarihi IS NULL",
                      (talep["teklif_id"],))
        degisti_mi(imlec)
    return talebe_don(talep_id, "Onarım tamamlandı.")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
