"""Tkinter tabanlı grafik arayüz: proje listesi, detay ve kayıt sekmeleri."""

import tkinter as tk
from tkinter import messagebox, ttk

from src.analiz import (TUMU, gram_to_kg, istatistik, proje_filtrele,
                        turleri_listele)
from src.modeller import Atik, Kayit
from src.veri_islemleri import (kayit_ekle, kayitlari_temizle,
                                projeleri_yukle)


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
        """Yazı tiplerini ve pencere temasını ayarlar."""
        stil = ttk.Style(self)
        if "vista" in stil.theme_names():
            stil.theme_use("vista")
        stil.configure("Baslik.TLabel", font=("Segoe UI", 17, "bold"))
        stil.configure("Alt.TLabel", font=("Segoe UI", 9))
        stil.configure("Durum.TLabel", font=("Segoe UI", 10, "bold"))

    def _sekmeleri_olustur(self):
        """Başlık alanını, sekmeleri ve durum çubuğunu oluşturur."""
        ust = ttk.Frame(self, padding=(12, 10, 12, 0))
        ust.pack(fill="x")
        ttk.Label(ust, text="Geri Dönüşüm Atölyesi",
                  style="Baslik.TLabel").pack(anchor="w")
        ttk.Label(ust, text="Atıklarını atmadan önce neye dönüşebileceğini keşfet.",
                  style="Alt.TLabel").pack(anchor="w")

        self.sekmeler = ttk.Notebook(self)
        self.sekmeler.pack(fill="both", expand=True, padx=12, pady=10)

        self.projeler_sekmesi = ProjelerSekmesi(self, self.sekmeler)
        self.kayitlar_sekmesi = KayitlarSekmesi(self, self.sekmeler)
        self.sekmeler.add(self.projeler_sekmesi, text="  Projeler  ")
        self.sekmeler.add(self.kayitlar_sekmesi, text="  Kayıtlarım  ")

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
        self.kayitlar_sekmesi.yenile()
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

    def _liste_alani(self):
        """Solda sonuç tablosu, sağda detay paneli oluşturur."""
        govde = ttk.Frame(self)
        govde.pack(fill="both", expand=True)
        govde.columnconfigure(0, weight=3)
        govde.columnconfigure(1, weight=4)
        govde.rowconfigure(0, weight=1)

        self.tablo = ttk.Treeview(
            govde, columns=("ad", "tur", "zorluk"), show="headings",
            selectmode="browse")
        for kolon, baslik, genislik in (
                ("ad", "Proje", 165), ("tur", "Atık türü", 95),
                ("zorluk", "Zorluk", 75)):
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
                             padx=10, pady=8)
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
                              values=(proje.ad, proje.tur, proje.zorluk))
        self.secili_proje = None
        self.kaydet_dugmesi.config(state="disabled")
        self.baslik.config(text=f"{len(projeler)} proje listelendi.")
        self._metni_temizle()
        self._metin_yaz("Soldan bir proje seçerek adımları görebilirsin.")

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
        turler = turleri_listele(yeni_projeler)
        self.tur_kutusu.config(values=turler)
        if self.tur_kutusu.get() not in turler:
            self.tur_kutusu.set(TUMU)
        self._listeyi_doldur()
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
            ("Zorluk: ", f"{proje.zorluk}\n"),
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
        self.detay.tag_configure("kalin", font=("Segoe UI", 10, "bold"))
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


class KayitlarSekmesi(ttk.Frame):
    """Kullanıcının 'yaptım' kayıtlarını listeleyen sekme."""

    def __init__(self, ana, ebeveyn):
        super().__init__(ebeveyn, padding=10)
        self.ana = ana
        self._tablo_alani()
        self._dugme_alani()
        self.yenile()

    def _tablo_alani(self):
        """Kayıt tablosunu ve özet etiketini oluşturur."""
        self.ozet = ttk.Label(self, text="", font=("Segoe UI", 10, "bold"))
        self.ozet.pack(anchor="w", pady=(0, 8))

        cerceve = ttk.Frame(self)
        cerceve.pack(fill="both", expand=True)

        self.tablo = ttk.Treeview(
            cerceve, columns=("tarih", "proje", "tur", "adet", "tasarruf"),
            show="headings")
        basliklar = (("tarih", "Tarih", 90), ("proje", "Proje", 260),
                     ("tur", "Atık türü", 120), ("adet", "Adet", 60),
                     ("tasarruf", "Tasarruf", 100))
        for kolon, baslik, genislik in basliklar:
            self.tablo.heading(kolon, text=baslik)
            self.tablo.column(kolon, width=genislik, anchor="w")
        self.tablo.pack(side="left", fill="both", expand=True)

        kaydirma = ttk.Scrollbar(cerceve, orient="vertical",
                                 command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=kaydirma.set)
        kaydirma.pack(side="right", fill="y")

    def _dugme_alani(self):
        """Yenile ve temizle düğmelerini yerleştirir."""
        dugmeler = ttk.Frame(self)
        dugmeler.pack(fill="x", pady=(8, 0))
        ttk.Button(dugmeler, text="Yenile",
                   command=self.yenile).pack(side="left")
        ttk.Button(dugmeler, text="Kayıtları Temizle",
                   command=self._temizle).pack(side="left", padx=6)

    def yenile(self):
        """Kayıt tablosunu ve özet satırını günceller."""
        self.tablo.delete(*self.tablo.get_children())
        for kayit in reversed(self.ana.kayitlar):
            self.tablo.insert(
                "", "end",
                values=(kayit.tarih, kayit.proje_adi, kayit.tur, kayit.adet,
                        f"{kayit.toplam_tasarruf_g()} g"))
        ozet = istatistik(self.ana.kayitlar)
        self.ozet.config(
            text=(f"{ozet['cevher']} kayıt • {ozet['proje_cesidi']} farklı proje • "
                  f"toplam {gram_to_kg(ozet['tasarruf_g'])} atık değerlendirildi"))

    def _temizle(self):
        """Onay alarak tüm kayıtları siler."""
        if not self.ana.kayitlar:
            messagebox.showinfo("Kayıtlar", "Silinecek kayıt yok.")
            return
        if not messagebox.askyesno("Emin misin?",
                                   "Tüm kayıtlar silinecek. Devam edilsin mi?"):
            return
        if kayitlari_temizle():
            self.ana.kayitlar.clear()
            self.yenile()
            self.ana.durum_guncelle()
