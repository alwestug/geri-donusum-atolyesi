"""Projenin temel veri sınıfları: Proje, Atik ve Kayit."""

from datetime import date


class Proje:
    """Veri dosyasındaki bir geri dönüşüm fikrini temsil eder."""

    def __init__(self, veri):
        self.kimlik = str(veri["kimlik"])
        self.ad = str(veri["ad"])
        self.tur = str(veri["tur"])
        self.sure_dk = int(veri.get("sure_dk", 0))
        self.atik_tasarrufu_g = int(veri.get("atik_tasarrufu_g", 0))
        self.araclar = [str(a) for a in veri.get("araclar", [])]
        self.adimlar = [str(a) for a in veri.get("adimlar", [])]

    def ozet(self):
        """Tek satırlık kısa tanıtım döndürür."""
        return (f"{self.ad} | {self.tur} | "
                f"{self.sure_dk} dk | {self.atik_tasarrufu_g} g")

    def sozluk(self):
        """Projeyi JSON'a yazılabilir sözlüğe çevirir."""
        return {
            "kimlik": self.kimlik,
            "ad": self.ad,
            "tur": self.tur,
            "sure_dk": self.sure_dk,
            "atik_tasarrufu_g": self.atik_tasarrufu_g,
            "araclar": self.araclar,
            "adimlar": self.adimlar,
        }

    def __str__(self):
        return self.ad


class Atik:
    """Kullanıcının elindeki atık türü ve adedini tutar."""

    def __init__(self, tur, adet=1):
        if not tur:
            raise ValueError("Atık türü boş olamaz.")
        if adet < 1:
            raise ValueError("Adet en az 1 olmalıdır.")
        self.tur = tur
        self.adet = adet

    def toplam_gram(self, birim_gram):
        """Atığın tahmini toplam ağırlığını gram olarak verir."""
        return self.adet * birim_gram

    def __str__(self):
        return f"{self.adet} adet {self.tur}"


class Kayit:
    """Kullanıcının 'bunu yaptım' diye kaydettiği bir uygulamayı tutar."""

    def __init__(self, proje_adi, tur, adet, tasarruf_g, tarih=None):
        self.proje_adi = proje_adi
        self.tur = tur
        self.adet = int(adet)
        self.tasarruf_g = int(tasarruf_g)
        self.tarih = tarih or date.today().isoformat()

    def toplam_tasarruf_g(self):
        """Kaydın toplam atık tasarrufunu gram cinsinden verir."""
        return self.adet * self.tasarruf_g

    def sozluk(self):
        """Kaydı JSON'a yazılabilir sözlüğe çevirir."""
        return {
            "proje_adi": self.proje_adi,
            "tur": self.tur,
            "adet": self.adet,
            "tasarruf_g": self.tasarruf_g,
            "tarih": self.tarih,
        }

    @classmethod
    def sozlukten(cls, veri):
        """Sözlükten Kayit nesnesi üretir (bozuk kayıtta None döner)."""
        try:
            return cls(
                proje_adi=veri["proje_adi"],
                tur=veri.get("tur", "-"),
                adet=int(veri.get("adet", 1)),
                tasarruf_g=int(veri.get("tasarruf_g", 0)),
                tarih=veri.get("tarih"),
            )
        except (KeyError, TypeError, ValueError):
            return None
