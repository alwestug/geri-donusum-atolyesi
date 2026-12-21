# Geri Dönüşüm Atölyesi

Evdeki atıkları (PET şişe, damacana, cam kavanoz, teneke kutu, lastik, plastik
bidon, kağıt) **yeni bir eşyaya dönüştürmenin adım adım rehberi**.

## Problem

İnsanlar ellerindeki ambalaj ve atıkları çöp olarak görüp atıyor. Oysa bir PET
şişe yarıya kesilip saksıya, bir damacana çöp kovasına, eski bir lastik bahçe
saksısına dönüşebilir. Bilgi dağınık olduğu için insanlar ne yapacaklarını
bilmiyor ve atıklar çöpe gidiyor.

## Çözüm

Program, seçilen atık türüne göre **evde yapılabilir projeler** önerir; her
projenin gerekli araçlarını, yapım adımlarını, süresini ve tahmini atık
tasarrufunu gösterir. Kullanıcı bir projeyi yaptığında tek düğmeyle kaydeder;
program toplam tasarrufu kilogram cinsinden raporlar.

- Girdi: atık türü seçimi + anahtar kelime araması
- Çıktı: proje listesi, adım adım yapım rehberi, kalıcı kayıt dosyası, özet
  istatistik

## Özellikler

- 12 hazır geri dönüşüm projesi (JSON veri dosyasında, koda gömülü değil)
- Arayüzdeki **+ Proje Ekle** düğmesi: form doldur → `data/projeler.json`'a
  kalıcı olarak eklenir (kod değiştirmeden yeni proje)
- Atık türüne göre filtreleme ve anahtar kelimeyle arama
- Süreye göre sıralı öneri
- "Yaptım" kayıtları (masaüstündeki `recycle-ai\kayitlar.json` dosyasına
  yazılır) ve toplam tasarruf hesabı
- Hatalı girdi ve bozuk dosyada çökmeyen `try/except` yönetimi
- Türkçe, tek tıkla açılan tkinter masaüstü arayüzü

## Kurulum

Python 3.10+ (tkinter dahil) yeterlidir. **Harici kütüphane yoktur.**

```bash
git clone https://github.com/alwestug/geri-donusum-atolyesi.git
cd geri-donusum-atolyesi
python main.py
```

Windows'ta `Calistir.bat` dosyasına çift tıklamak da yeterlidir.

## Sorun giderme

- **`python : Python bulunamadı`** → Windows'un mağaza kısayolu bozuk olabilir.
  Bu bilgisayarda gerçek Python yolu `%LOCALAPPDATA%\Python\pythoncore-3.14-64`
  olup PATH'e eklendi. Yeni bir terminal açıp tekrar deneyin.
- **VS Code'da F5 / Run çalışmıyor** → `Ctrl+Shift+P` → `Python: Select
  Interpreter` → `...\pythoncore-3.14-64\python.exe` seçin. (`.vscode/launch.json`
  hazır gelir.)
- **Uygulama hiç açılmıyor** → Masaüstündeki `2 - Geri Donusum Uygulamasi`
  kısayolunu kullanın; hata varsa konsol penceresi açık kalır.
- **`projeler.json` bozuk** → uygulama açılışta uyarı verir; **Verileri Yenile**
  hangi satırda hata olduğunu söyler. `Ctrl+Z` ile geri alabilirsiniz.

## Klasör yapısı

```
geri-donusum-atolyesi/
├── main.py                  # Programın başlangıç noktası
├── Calistir.bat             # Windows'ta çift tıkla çalıştır
├── src/
│   ├── modeller.py          # Proje, Atik, Kayit sınıfları
│   ├── veri_islemleri.py    # JSON okuma/yazma ve doğrulama
│   ├── analiz.py            # Filtreleme, arama, istatistik
│   └── arayuz.py            # Tkinter arayüzü (nebula başlık bandı, koyu mor tema)
├── assets/
│   └── nebula.png           # Başlık bandı gece gökyüzü görseli (1400×140)
├── data/
│   └── projeler.json        # 12 geri dönüşüm projesi
├── docs/
│   ├── diyagramlar.md       # Akış ve UML sınıf diyagramları (Mermaid)
│   ├── ekran-goruntusu.png  # Uygulama ekran görüntüsü
│   ├── rapor.pdf            # 4 sayfalık proje raporu
│   └── sunum-ozeti.pdf      # 5 sayfalık sunum özeti
└── requirements.txt
```

## Veriler nerede? (veritabanı)

Projede ayrı bir veritabanı sunucusu yoktur; **veritabanı olarak JSON dosyaları**
kullanılır (iki dosya):

| Veri | Dosya | Konum |
| --- | --- | --- |
| 12 geri dönüşüm projesi (katalog) | `data/projeler.json` | Depo içinde |
| Kullanıcının "Yaptım" kayıtları | `kayitlar.json` | Masaüstü `recycle-ai\` klasörü |

- Program açılışta iki dosyayı da okur: `projeleri_yukle()` ve
  `kayitlari_yukle()` (`src/veri_islemleri.py`).
- **+ Proje Ekle** → `data/projeler.json` dosyasına yazar (`proje_ekle()`).
- **Yaptım, Kaydet** → `recycle-ai\kayitlar.json` dosyasına yazar
  (`kayit_ekle()`). Bu yol `KAYIT_DOSYASI` sabitinde tanımlıdır.
- Dosya yoksa veya bozuksa program çökmez; boş listeyle devam edip uyarı verir.

## Modüller ve görev dağılımı

Tek kişilik proje olduğu için tüm modüllerin sorumluluğu proje sahibindedir.

| Modül | Sorumluluk | Kullanılan yapılar |
| --- | --- | --- |
| `main.py` | Başlangıç noktası, veri yükleme, hata mesajları | fonksiyon, `if __name__`, `sys.exit` |
| `modeller.py` | `Proje`, `Atik`, `Kayit` sınıfları | sınıf, `@classmethod`, `__str__`, `datetime` |
| `veri_islemleri.py` | JSON okuma/yazma, doğrulama | `json`, `pathlib`, `try/except` |
| `analiz.py` | Filtreleme, arama, istatistik | fonksiyon, `sorted`, liste/sözlük |
| `arayuz.py` | Masaüstü arayüzü | `tkinter`, `ttk`, olay bağlama |

## Veri düzenleme (proje ekleme / güncelleme / silme)

Bütün projeler `data/projeler.json` dosyasında tutulur; **kod değiştirmek
gerekmez**. `Proje` sınıfı her kaydı okurken doğrular, hatalı kayıt atlanır ve
program çökmez.

### Arayüzden ekleme (en kolay yol)

**Projeler** sekmesindeki **+ Proje Ekle** düğmesine bas; açılan formda Ad,
Atık türü, Süre (dk), Tasarruf (g) alanlarını doldur;
Araçları virgülle ayır, Adımları her satıra bir adım gelecek şekilde yaz.
**Kaydet**'e basınca proje hem listeye eklenir hem `data/projeler.json`
dosyasına kalıcı olarak yazılır (`kimlik` otomatik üretilir, ör. `proje-13`).
Hatalı/eksik girişte uyarı çıkar, dosyaya hiçbir şey yazılmaz.

### Dosyadan düzenleme (alternatif)

1. `data/projeler.json` dosyasını VS Code'da aç (Masaüstündeki
   **`3 - Kod Paneli (VS Code)`** kısayoluyla proje klasörünü açıp `data`
   klasöründen dosyaya tıkla) veya dosyayı GitHub'da düzenle.
2. **Ekleme:** Bir kaydı kopyala (`{ ... },`), yapıştır ve alanları değiştir.
   **Güncelleme:** Metni değiştir. **Silme:** Kaydın `{ ... }` bloğunu tamamen
   sil (önceki kaydın sonundaki virgülü de kaldır).
3. `Ctrl + S` ile kaydet.
4. Uygulamada **Verileri Yenile** düğmesine bas; değişiklik anında listeye
   yansır. (Program açıkken düzenleme yapılabilir.)

### Alanlar

| Alan | Zorunlu | Açıklama |
| --- | --- | --- |
| `kimlik` | Evet | Benzersiz, boşluksuz, Türkçe karaktersiz (ör. `cam-saksi`) |
| `ad` | Evet | Listede görünen başlık |
| `tur` | Evet | Atık türü; yeni bir tür yazarsan filtre listesine eklenir |
| `sure_dk` | Hayır | Tahmini süre, dakika (tam sayı) |
| `atik_tasarrufu_g` | Hayır | Tahmini atık tasarrufu, gram (tam sayı) |
| `araclar` | Hayır | Gerekli araçların listesi |
| `adimlar` | Hayır | Yapılış adımları (sırayla) |

### Kopyala-yapıştır şablonu

```json
{
  "kimlik": "cam-saksi",
  "ad": "Cam Kavanozdan Saksı",
  "tur": "Cam Kavanoz",
  "sure_dk": 10,
  "atik_tasarrufu_g": 300,
  "araclar": ["Toprak", "Matkap"],
  "adimlar": ["Kavanozu yıka.", "Dibine drenaj deliği aç.", "Toprağı doldur."]
},
```

### Dikkat edilecekler

- JSON'da metinler çift tırnak içinde olmalı; son elemandan sonra virgül
  bırakılmaz.
- Dosya bozuksa uygulama açılışta uyarı verir; **Verileri Yenile** hata
  mesajında satır/karakter numarasını gösterir.
- **GitHub'da biri (collaborator) düzenlediyse:** GitHub Desktop → `Pull
  origin` → uygulamada **Verileri Yenile**.

## Teknolojiler

- Python 3.14, yalnızca standart kütüphane: `tkinter`, `json`, `pathlib`,
  `datetime`
- Git / GitHub (sürüm kontrolü)
- Diyagramlar: Mermaid (`docs/diyagramlar.md`)

## Yapay zekâ kullanımı

Proje iskeleti ve kod yazımında yapay zekâ asistanından destek alındı; her
modülün satır satır açıklaması rapor ve sunumda yapılmaktadır.

## Rapor ve sunum

- Proje raporu (4 sayfa, diyagramlar dahil): [`docs/rapor.pdf`](docs/rapor.pdf)
- Sunum özeti (5 sayfa): [`docs/sunum-ozeti.pdf`](docs/sunum-ozeti.pdf)

## Ekran görüntüsü

![Projeler ekranı](docs/ekran-goruntusu.png)

## GitHub

https://github.com/alwestug/geri-donusum-atolyesi
