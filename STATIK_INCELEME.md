# Statik İnceleme

**Yöntem:** Gayriresmi gözden geçirme (Informal Review), kontrol listesiyle. Kod çalıştırılmadan, satır satır okunarak yapılmıştır.
**İncelenen:** Uyarı modülü eklendikten sonraki `app.py` ve `templates/talep.html` (düzeltmeden önceki sürüm).

| No | Kontrol maddesi | İncelenen yer | Bulgu | Sonuç |
|---|---|---|---|---|
| S-01 | Uyarı eşiği FR-09'daki 0 – 3 gün sınırına uyuyor mu? | app.py 20, 117 – 122 | `kalan <= UYARI_GUN` kullanılmış; 3 gün dahil, 4 gün hariç. 0 gün ayrı metinle ele alınmış. | Uygun |
| S-02 | Kullanıcı yalnızca görebildiği taleplerin uyarısını mı görüyor (FR-11, NFR-02)? | app.py 205 – 215, 222 – 225 | Uyarılar, role göre süzülmüş listeden ve `talep_getir` yetki kontrolünden geçen talepten hesaplanıyor. | Uygun |
| S-03 | Son geçerlilik tarihi, teklife karar verilirken kontrol ediliyor mu (FR-05, FR-06)? | app.py 257 – 266, `teklif_karar` | Yalnızca talep durumu kontrol ediliyor, `gecerlilik_tarihi` hiç okunmuyor. Süresi dolmuş teklif onaylanabilir. | **Hata**, TC-11 ile sınanacak |
| S-04 | SQL sorgularında kullanıcı girdisi güvenli mi? | app.py ve db.py, bütün `execute` çağrıları | Girdiler `?` parametresiyle gönderiliyor, metne eklenmiyor. | Uygun |
| S-05 | Ekranda yalnızca yapılabilecek işlemler mi sunuluyor? | templates/talep.html, onarim_baslat formu | Teklif onaylanmadan da "Onarımı başlat" düğmesi görünüyor. Sunucu işlemi engelliyor (TC-03), veri riski yok. | Küçük, kullanım kolaylığı |
