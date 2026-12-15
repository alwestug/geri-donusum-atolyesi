"""JSON veri dosyalarını okuma, doğrulama ve yazma işlemleri."""

import json
from pathlib import Path

from src.modeller import Kayit, Proje

KLASOR = Path(__file__).resolve().parent.parent
PROJE_DOSYASI = KLASOR / "data" / "projeler.json"
KAYIT_DOSYASI = (Path.home() / "OneDrive" / "Desktop" / "recycle-ai"
                 / "kayitlar.json")


def json_oku(dosya_yolu, varsayilan=None):
    """JSON dosyasını okur; dosya yoksa veya bozuksa varsayılanı döndürür."""
    yol = Path(dosya_yolu)
    if not yol.exists():
        return varsayilan
    try:
        with yol.open("r", encoding="utf-8") as dosya:
            return json.load(dosya)
    except (json.JSONDecodeError, OSError) as hata:
        print(f"UYARI: {yol.name} okunamadı ({hata}).")
        return varsayilan


def json_yaz(dosya_yolu, veri):
    """Veriyi okunabilir biçimde JSON dosyasına yazar."""
    yol = Path(dosya_yolu)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with yol.open("w", encoding="utf-8") as dosya:
        json.dump(veri, dosya, ensure_ascii=False, indent=2)
    return True


def projeleri_yukle(dosya_yolu=PROJE_DOSYASI):
    """projeler.json dosyasını okuyup Proje nesneleri listesi döndürür."""
    ham_veri = json_oku(dosya_yolu, varsayilan=[])
    if not isinstance(ham_veri, list):
        raise ValueError("projeler.json bir liste içermelidir.")

    projeler = []
    for kayit in ham_veri:
        try:
            projeler.append(Proje(kayit))
        except (KeyError, TypeError, ValueError) as hata:
            print(f"UYARI: Bir proje atlandı ({hata}).")
    return projeler


def proje_ekle(proje_sozluk, dosya_yolu=PROJE_DOSYASI):
    """Yeni projeyi projeler.json dosyasının sonuna ekler."""
    projeler = json_oku(dosya_yolu, varsayilan=[])
    projeler.append(proje_sozluk)
    try:
        json_yaz(dosya_yolu, projeler)
    except OSError as hata:
        print(f"HATA: Proje yazılamadı ({hata}).")
        return False
    return True


def kayitlari_yukle(dosya_yolu=KAYIT_DOSYASI):
    """kayitlar.json dosyasını okuyup Kayit nesneleri listesi döndürür."""
    ham_veri = json_oku(dosya_yolu, varsayilan=[])
    if not isinstance(ham_veri, list):
        return []

    kayitlar = []
    for kayit in ham_veri:
        nesne = Kayit.sozlukten(kayit)
        if nesne is not None:
            kayitlar.append(nesne)
    return kayitlar


def kayit_ekle(kayit, dosya_yolu=KAYIT_DOSYASI):
    """Yeni kaydı dosyanın sonuna ekler; yazma başarısızsa False döner."""
    kayitlar = kayitlari_yukle(dosya_yolu)
    kayitlar.append(kayit)
    try:
        json_yaz(dosya_yolu, [k.sozluk() for k in kayitlar])
    except OSError as hata:
        print(f"HATA: Kayıt yazılamadı ({hata}).")
        return False
    return True
