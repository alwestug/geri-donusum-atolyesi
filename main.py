"""Geri Dönüşüm Atölyesi - programın tek başlangıç noktası."""

import sys
from pathlib import Path

# Program nereden başlatılırsa başlatılsın 'src' paketi bulunabilsin.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.arayuz import Uygulama  # noqa: E402
from src.veri_islemleri import kayitlari_yukle, projeleri_yukle  # noqa: E402


def main():
    """Verileri yükler ve uygulama penceresini açar."""
    try:
        projeler = projeleri_yukle()
        kayitlar = kayitlari_yukle()
    except (OSError, ValueError) as hata:
        print(f"HATA: Veri dosyaları okunamadı: {hata}")
        return 1

    if not projeler:
        from tkinter import messagebox
        messagebox.showerror(
            "Veri hatası",
            "data/projeler.json bulunamadı, boş veya geçersiz.\n\n"
            "Dosyayı VS Code'da açıp kırmızı altı çizili satırı düzeltin.")
        return 1

    Uygulama(projeler, kayitlar).mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
