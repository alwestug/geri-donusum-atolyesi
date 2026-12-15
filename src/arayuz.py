"""Tkinter tabanlı grafik arayüz: nebula başlık bandı, proje listesi ve form."""

import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from src.analiz import (TUMU, gram_to_kg, istatistik, proje_filtrele,
                        turleri_listele)
from src.modeller import Atik, Kayit, Proje
from src.veri_islemleri import kayit_ekle, proje_ekle, projeleri_yukle

ZEMIN = "#0B0724"
PANEL = "#1B1240"
NEON = "#8E44FF"
KOYU = "#D2B3FF"
METIN = "#F2EAFF"
SOLUK = "#B7A3DD"


class Uygulama(tk.Tk):
    """Ana pencereyi, sekmeleri ve durum çubuğunu yönetir."""

    def __init__(self, projeler, kayitlar):
        super().__init__()
        self.projeler = projeler
        self.kayitlar = kayitlar
        self.title("Geri Dönüşüm Atölyesi")
        self.geometry("980x640")
        self.minsize(840, 560)
        self._stil_ayarla()
        self._sekmeleri_olustur()
        self.durum_guncelle()

    def _stil_ayarla(self):
        """Gece gökyüzü (nebula) temayı ve yazı tiplerini ayarlar."""
        self.configure(bg=ZEMIN)
        stil = ttk.Style(self)
        stil.theme_use("clam")
        stil.configure(".", background=ZEMIN, foreground=METIN)
        stil.configure("TFrame", background=ZEMIN)
        stil.configure("TLabel", background=ZEMIN, foreground=METIN)
        stil.configure("Durum.TLabel", font=("Segoe UI", 10, "bold"),
                       foreground=KOYU)
        stil.configure("TButton", background=NEON, foreground=METIN,
                       bordercolor=KOYU, focuscolor=KOYU,
                       lightcolor=NEON, darkcolor=NEON)
        stil.map("TButton", background=[("active", KOYU)],
                 foreground=[("active", ZEMIN)])
        stil.configure("TNotebook", background=ZEMIN, borderwidth=0)
        stil.configure("TNotebook.Tab", background=PANEL, foreground=SOLUK,
                       padding=(14, 6), bordercolor=NEON,
                       lightcolor=PANEL, darkcolor=PANEL)
        stil.map("TNotebook.Tab", background=[("selected", ZEMIN)],
                 foreground=[("selected", KOYU)])
        stil.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                       foreground=METIN, bordercolor=NEON,
                       lightcolor=PANEL, darkcolor=PANEL)
        stil.configure("Treeview.Heading", background=KOYU,
                       foreground=ZEMIN, lightcolor=KOYU, darkcolor=KOYU,
                       relief="flat")
        stil.map("Treeview.Heading", background=[("active", NEON)])
        stil.map("Treeview", background=[("selected", NEON)],
                 foreground=[("selected", METIN)])
        stil.configure("TEntry", fieldbackground=PANEL, foreground=METIN,
                       insertcolor=KOYU, bordercolor=NEON,
                       lightcolor=PANEL, darkcolor=PANEL)
        stil.configure("TCombobox", fieldbackground=PANEL, foreground=METIN,
                       background=NEON, arrowcolor=METIN,
                       selectbackground=NEON, selectforeground=METIN,
                       bordercolor=KOYU, lightcolor=PANEL, darkcolor=PANEL)
        stil.map("TCombobox", fieldbackground=[("readonly", PANEL)],
                 background=[("readonly", NEON)],
                 foreground=[("readonly", METIN)],
                 selectbackground=[("readonly", PANEL)],
                 selectforeground=[("readonly", METIN)])
        stil.configure("TSpinbox", fieldbackground=PANEL, foreground=METIN,
                       background=NEON, arrowcolor=METIN, insertcolor=KOYU,
                       selectbackground=NEON, selectforeground=METIN,
                       bordercolor=KOYU, lightcolor=NEON, darkcolor=NEON)
        stil.map("TSpinbox", background=[("active", KOYU), ("pressed", KOYU)],
                 arrowcolor=[("active", ZEMIN), ("pressed", ZEMIN)])
        stil.configure("TScrollbar", background=NEON, troughcolor=PANEL,
                       arrowcolor=METIN, bordercolor=PANEL,
                       lightcolor=NEON, darkcolor=NEON)
        self.option_add("*TCombobox*Listbox.background", PANEL)
        self.option_add("*TCombobox*Listbox.foreground", METIN)
        self.option_add("*TCombobox*Listbox.selectBackground", NEON)

    def _sekmeleri_olustur(self):
        """Nebula başlık bandını, sekmeleri ve durum çubuğunu oluşturur."""
        self.banner = tk.PhotoImage(file=str(
            Path(__file__).resolve().parent.parent / "assets" / "nebula.png"))
        ust = tk.Canvas(self, height=140, highlightthickness=0, bg=ZEMIN)
        ust.pack(fill="x")
        ust.create_image(0, 0, image=self.banner, anchor="nw")
        ust.create_text(24, 60, text="Geri Dönüşüm Atölyesi", anchor="w",
                        font=("Segoe UI", 22, "bold"), fill="#FFFFFF")
        ust.create_text(24, 98, anchor="w", font=("Segoe UI", 10),
                        fill=KOYU,
                        text="Atıklarını atmadan önce neye dönüşebileceğini keşfet.")

        self.sekmeler = ttk.Notebook(self)
        self.sekmeler.pack(fill="both", expand=True, padx=12, pady=10)

        self.projeler_sekmesi = ProjelerSekmesi(self, self.sekmeler)
        self.sekmeler.add(self.projeler_sekmesi, text="  Projeler  ")

        alt = ttk.Frame(self, padding=(12, 0, 12, 10))
        alt.pack(fill="x")
        self.durum = ttk.Label(alt, text="", style="Durum.TLabel")
        self.durum.pack(anchor="w")

    def durum_guncelle(self):
        """Alt çubuktaki özet bilgiyi yeniler."""
        ozet = istatistik(self.kayitlar)
        self.durum.config(
            text=(f"Yapılan uygulama: {ozet['cevher']}  |  "
                  f"Farklı proje: {ozet['proje_cesidi']}  |  "
                  f"Toplam atık tasarrufu: {gram_to_kg(ozet['tasarruf_g'])}")
        )

    def kayit_yap(self, proje, adet=1):
        """Seçilen projeyi, girilen adetle 'yaptım' olarak kaydeder."""
        try:
            atik = Atik(proje.tur, adet)
        except ValueError as hata:
            messagebox.showwarning("Geçersiz adet", str(hata))
            return
        kayit = Kayit(proje.ad, atik.tur, atik.adet, proje.atik_tasarrufu_g)
        if not kayit_ekle(kayit):
            messagebox.showerror("Kayıt hatası", "Kayıt dosyasına yazılamadı.")
            return
        self.kayitlar.append(kayit)
        self.durum_guncelle()
        messagebox.showinfo(
            "Kaydedildi",
            f"'{proje.ad}' ({kayit.adet} adet) listene eklendi.\n"
            f"Tahmini atık tasarrufu: {kayit.toplam_tasarruf_g()} g")


class ProjelerSekmesi(ttk.Frame):
    """Atık türüne göre proje arama ve detay gösterme sekmesi."""

    def __init__(self, ana, ebeveyn):
        super().__init__(ebeveyn, padding=10)
        self.ana = ana
        self.secili_proje = None
        self._filtre_alani()
        self._liste_alani()
        self._listeyi_doldur()

    def _filtre_alani(self):
        """Tür seçimi ve arama kutusunu yerleştirir."""
        filtre = ttk.Frame(self)
        filtre.pack(fill="x", pady=(0, 8))

        ttk.Label(filtre, text="Atık türü:").pack(side="left")
        self.tur_kutusu = ttk.Combobox(
            filtre, values=turleri_listele(self.ana.projeler),
            state="readonly", width=18)
        self.tur_kutusu.set(TUMU)
        self.tur_kutusu.pack(side="left", padx=(6, 16))
        self.tur_kutusu.bind("<<ComboboxSelected>>", self._filtrele)

        ttk.Label(filtre, text="Ara:").pack(side="left")
        self.arama = ttk.Entry(filtre, width=26)
        self.arama.pack(side="left", padx=6)
        self.arama.bind("<Return>", self._filtrele)
        ttk.Button(filtre, text="Ara", command=self._filtrele).pack(side="left")
        ttk.Button(filtre, text="Temizle",
                   command=self._temizle).pack(side="left", padx=6)
        ttk.Button(filtre, text="Verileri Yenile",
                   command=self._verileri_yenile).pack(side="left")
        ttk.Button(filtre, text="+ Proje Ekle",
                   command=self._proje_ekle).pack(side="left", padx=(6, 0))

    def _liste_alani(self):
        """Solda sonuç tablosu, sağda detay paneli oluşturur."""
        govde = ttk.Frame(self)
        govde.pack(fill="both", expand=True)
        govde.columnconfigure(0, weight=3)
        govde.columnconfigure(1, weight=4)
        govde.rowconfigure(0, weight=1)

        self.tablo = ttk.Treeview(
            govde, columns=("ad", "tur"), show="headings",
            selectmode="browse")
        for kolon, baslik, genislik in (
                ("ad", "Proje", 165), ("tur", "Atık türü", 95)):
            self.tablo.heading(kolon, text=baslik)
            self.tablo.column(kolon, width=genislik, anchor="w")
        self.tablo.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.tablo.bind("<<TreeviewSelect>>", self._secim_degisti)

        kaydirma = ttk.Scrollbar(govde, orient="vertical",
                                 command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=kaydirma.set)
        kaydirma.grid(row=0, column=0, sticky="nse")

        detay = ttk.Frame(govde)
        detay.grid(row=0, column=1, sticky="nsew")
        detay.rowconfigure(1, weight=1)
        detay.columnconfigure(0, weight=1)

        self.baslik = ttk.Label(detay, text="Soldan bir proje seçin.",
                                font=("Segoe UI", 12, "bold"))
        self.baslik.grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.detay = tk.Text(detay, wrap="word", height=18, relief="solid",
                             borderwidth=1, font=("Segoe UI", 10),
                             padx=10, pady=8, bg=PANEL, fg=METIN,
                             insertbackground=KOYU, selectbackground=NEON,
                             selectforeground=METIN, highlightbackground=NEON)
        self.detay.grid(row=1, column=0, sticky="nsew")
        self.detay.config(state="disabled")

        alt = ttk.Frame(detay)
        alt.grid(row=2, column=0, sticky="e", pady=(8, 0))
        ttk.Label(alt, text="Adet:").pack(side="left", padx=(0, 4))
        self.adet_kutusu = ttk.Spinbox(alt, from_=1, to=99, width=4)
        self.adet_kutusu.set(1)
        self.adet_kutusu.pack(side="left", padx=(0, 10))
        self.kaydet_dugmesi = ttk.Button(
            alt, text="✔ Yaptım, Kaydet", state="disabled",
            command=self._kaydet)
        self.kaydet_dugmesi.pack(side="left")
    def _listeyi_doldur(self, projeler=None):
        """Tabloyu verilen proje listesiyle yeniler."""
        projeler = projeler if projeler is not None else self.ana.projeler
        self.tablo.delete(*self.tablo.get_children())
        for proje in projeler:
            self.tablo.insert("", "end", iid=proje.kimlik,
                              values=(proje.ad, proje.tur))
        self.secili_proje = None
        self.kaydet_dugmesi.config(state="disabled")
        self.baslik.config(text=f"{len(projeler)} proje listelendi.")
        self._metni_temizle()
        self._metin_yaz("Soldan bir proje seçerek adımları görebilirsin.")

    def yenile(self):
        """Tür kutusunu ve tabloyu güncel proje listesine göre yeniler."""
        turler = turleri_listele(self.ana.projeler)
        self.tur_kutusu.config(values=turler)
        if self.tur_kutusu.get() not in turler:
            self.tur_kutusu.set(TUMU)
        self._listeyi_doldur()

    def _proje_ekle(self):
        """Yeni proje ekleme formunu açar."""
        EklePenceresi(self)

    def _filtrele(self, olay=None):
        """Tür ve arama kutusuna göre tabloyu süzer."""
        sonuclar = proje_filtrele(
            self.ana.projeler, self.tur_kutusu.get(), self.arama.get())
        self._listeyi_doldur(sonuclar)

    def _temizle(self):
        """Filtreleri sıfırlar."""
        self.tur_kutusu.set(TUMU)
        self.arama.delete(0, "end")
        self._listeyi_doldur()

    def _verileri_yenile(self):
        """projeler.json dosyasını yeniden okur (dışarıdan yapılan değişiklikler)."""
        try:
            yeni_projeler = projeleri_yukle()
        except (OSError, ValueError) as hata:
            messagebox.showerror(
                "Veri hatası", f"projeler.json okunamadı:\n{hata}")
            return
        if not yeni_projeler:
            messagebox.showwarning(
                "Veri hatası",
                "projeler.json boş veya geçersiz görünüyor.\n"
                "Dosyayı kontrol edip tekrar deneyin.")
            return
        self.ana.projeler = yeni_projeler
        self.yenile()
        messagebox.showinfo("Yenilendi", f"{len(yeni_projeler)} proje yüklendi.")

    def _secim_degisti(self, olay=None):
        """Tablodaki seçime göre detay panelini doldurur."""
        secim = self.tablo.selection()
        if not secim:
            return
        kimlik = secim[0]
        proje = next((p for p in self.ana.projeler if p.kimlik == kimlik), None)
        if proje is None:
            return
        self.secili_proje = proje
        self.baslik.config(text=proje.ad)
        self.kaydet_dugmesi.config(state="normal")
        self._detay_goster(proje)

    def _detay_goster(self, proje):
        """Projenin araçlarını ve adımlarını detay alanına yazar."""
        self._metni_temizle()
        satirlar = [
            ("Atık türü: ", f"{proje.tur}\n"),
            ("Süre: ", f"{proje.sure_dk} dakika\n"),
            ("Tahmini atık tasarrufu: ",
             f"{proje.atik_tasarrufu_g} gram\n\n"),
            ("Gerekli araçlar\n", None),
        ]
        for etiket, deger in satirlar:
            self._metin_yaz(etiket, kalin=True)
            if deger:
                self._metin_yaz(deger)
        for arac in proje.araclar:
            self._metin_yaz(f"  • {arac}\n")
        self._metin_yaz("\nYapılış adımları\n", kalin=True)
        for sira, adim in enumerate(proje.adimlar, start=1):
            self._metin_yaz(f"  {sira}. {adim}\n")

    def _metin_yaz(self, metin, kalin=False):
        """Salt okunur detay alanına metin ekler."""
        self.detay.config(state="normal")
        etiket = "kalin" if kalin else "normal"
        self.detay.insert("end", metin, etiket)
        self.detay.tag_configure("kalin", font=("Segoe UI", 10, "bold"),
                                 foreground=KOYU)
        self.detay.config(state="disabled")

    def _metni_temizle(self):
        """Detay alanındaki önceki metni siler."""
        self.detay.config(state="normal")
        self.detay.delete("1.0", "end")
        self.detay.config(state="disabled")

    def _kaydet(self):
        """Seçili projeyi, girilen adetle kaydettirir."""
        if self.secili_proje is None:
            return
        try:
            adet = int(self.adet_kutusu.get())
        except ValueError:
            messagebox.showwarning("Geçersiz adet", "Adet bir sayı olmalıdır.")
            return
        self.ana.kayit_yap(self.secili_proje, adet)
        self.adet_kutusu.set(1)


class EklePenceresi(tk.Toplevel):
    """Yeni proje ekleme formu (+ düğmesi)."""

    def __init__(self, sekme):
        super().__init__(sekme)
        self.sekme = sekme
        self.title("Yeni Proje Ekle")
        self.resizable(False, False)
        self.configure(bg=ZEMIN)
        self.girisler = {}
        for satir, (etiket, anahtar) in enumerate((
                ("Ad", "ad"), ("Atık türü", "tur"),
                ("Süre (dk)", "sure_dk"), ("Tasarruf (g)", "atik_tasarrufu_g"))):
            ttk.Label(self, text=etiket).grid(row=satir, column=0, sticky="w",
                                              padx=10, pady=4)
            giris = ttk.Entry(self, width=34)
            giris.grid(row=satir, column=1, padx=10, pady=4)
            self.girisler[anahtar] = giris

        ttk.Label(self, text="Araçlar (virgülle)").grid(
            row=4, column=0, sticky="nw", padx=10, pady=4)
        self.araclar = tk.Text(self, width=34, height=3, bg=PANEL, fg=METIN,
                               insertbackground=KOYU, selectbackground=NEON,
                               selectforeground=METIN)
        self.araclar.grid(row=4, column=1, padx=10, pady=4)

        ttk.Label(self, text="Adımlar (her satır bir adım)").grid(
            row=5, column=0, sticky="nw", padx=10, pady=4)
        self.adimlar = tk.Text(self, width=34, height=7, bg=PANEL, fg=METIN,
                               insertbackground=KOYU, selectbackground=NEON,
                               selectforeground=METIN)
        self.adimlar.grid(row=5, column=1, padx=10, pady=4)

        ttk.Button(self, text="Kaydet", command=self._kaydet).grid(
            row=6, column=0, columnspan=2, pady=10)

    def _kaydet(self):
        """Formdaki bilgileri doğrulayıp projeler.json dosyasına yazar."""
        projeler = self.sekme.ana.projeler
        kimlikler = {p.kimlik for p in projeleri_yukle()} | {
            p.kimlik for p in projeler}
        kimlik = f"proje-{len(projeler) + 1}"
        while kimlik in kimlikler:
            kimlik += "x"
        try:
            veri = {
                "kimlik": kimlik,
                "ad": self.girisler["ad"].get().strip(),
                "tur": self.girisler["tur"].get().strip(),
                "sure_dk": int(self.girisler["sure_dk"].get() or 0),
                "atik_tasarrufu_g": int(
                    self.girisler["atik_tasarrufu_g"].get() or 0),
                "araclar": [a.strip() for a in
                            self.araclar.get("1.0", "end").split(",")
                            if a.strip()],
                "adimlar": [s.strip() for s in
                            self.adimlar.get("1.0", "end").splitlines()
                            if s.strip()],
            }
            if not veri["ad"] or not veri["tur"]:
                raise ValueError("Ad ve atık türü zorunludur.")
            proje = Proje(veri)
        except (ValueError, TypeError) as hata:
            messagebox.showwarning("Form hatası", f"Bilgileri kontrol et:\n{hata}")
            return
        if not proje_ekle(proje.sozluk()):
            messagebox.showerror("Dosya hatası", "projeler.json yazılamadı.")
            return
        projeler.append(proje)
        self.sekme.yenile()
        messagebox.showinfo("Eklendi", f"'{proje.ad}' projelere eklendi.")
        self.destroy()
