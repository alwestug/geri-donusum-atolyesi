"""Filtreleme, arama ve istatistik hesaplama fonksiyonları."""

TUMU = "Tümü"


def turleri_listele(projeler):
    """Projelerde geçen atık türlerini alfabetik olarak döndürür."""
    turler = sorted({proje.tur for proje in projeler})
    return [TUMU] + turler


def proje_filtrele(projeler, tur=TUMU, arama=""):
    """Tür ve anahtar kelimeye göre proje listesini süzer."""
    arama = arama.strip().lower()
    sonuclar = []
    for proje in projeler:
        if tur != TUMU and proje.tur != tur:
            continue
        metin = f"{proje.ad} {proje.tur} {' '.join(proje.araclar)}".lower()
        if arama and arama not in metin:
            continue
        sonuclar.append(proje)
    return sonuclar


def zorluga_gore_sirala(projeler):
    """Projeleri kolaydan zora doğru sıralar."""
    sira = {"Kolay": 0, "Orta": 1, "Zor": 2}
    return sorted(projeler, key=lambda p: (sira.get(p.zorluk, 9), p.sure_dk))


def oneri_getir(projeler, tur, limit=5):
    """Seçilen atık türü için en kolay ve en çok tasarruf sağlayan öneriler."""
    uygunlar = [p for p in projeler if p.tur == tur]
    uygunlar = zorluga_gore_sirala(uygunlar)
    return uygunlar[:limit]


def toplam_tasarruf_g(kayitlar):
    """Bütün kayıtların atık tasarrufunu gram cinsinden toplar."""
    return sum(kayit.toplam_tasarruf_g() for kayit in kayitlar)


def gram_to_kg(gram):
    """Gram değerini iki ondalıklı kilogram metnine çevirir."""
    return f"{gram / 1000:.2f} kg"


def istatistik(kayitlar):
    """Kayıtlar için özet sözlüğü (adet, çeşit, tasarruf) hesaplar."""
    return {
        "cevher": len(kayitlar),
        "proje_cesidi": len({k.proje_adi for k in kayitlar}),
        "toplam_adet": sum(k.adet for k in kayitlar),
        "tasarruf_g": toplam_tasarruf_g(kayitlar),
    }
