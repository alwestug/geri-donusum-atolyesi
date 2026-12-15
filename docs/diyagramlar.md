# Diyagramlar

Rapordaki **akış diyagramı** ve **UML sınıf diyagramı** burada Mermaid olarak
tutulur. GitHub bu dosyayı doğrudan çizer; raporda kullanmak için
<https://mermaid.live> üzerinden PNG olarak dışa aktarılabilir.

## 1. Akış diyagramı

```mermaid
flowchart TD
    A([Başla]) --> B[projeler.json ve recycle-ai kayitlar.json oku]
    B --> C{Dosya okunabildi mi?}
    C -- Hayır --> D[Varsayılan boş liste kullan / uyarı yazdır]
    C -- Evet --> E[Proje nesneleri oluştur]
    D --> E
    E --> F[Ana pencereyi aç]
    F --> G[Atık türü seç / anahtar kelime gir]
    G --> H[proje_filtrele ile listeyi süz]
    H --> I{Proje seçildi mi?}
    I -- Hayır --> G
    I -- Evet --> J[Detay: araçlar ve adımlar göster]
    J --> K{Yaptım, Kaydet?}
    K -- Hayır --> G
    K -- Evet --> L[Kayit nesnesi oluştur]
    L --> M[Masaüstü recycle-ai klasöründeki kayitlar.json dosyasına ekle]
    M --> N[Durum çubuğunu yenile]
    N --> G
    G --> O([Kapat])
```

## 2. UML sınıf diyagramı

```mermaid
classDiagram
    class Proje {
        +String kimlik
        +String ad
        +String tur
        +int sure_dk
        +int atik_tasarrufu_g
        +List~str~ araclar
        +List~str~ adimlar
        +ozet() str
        +sozluk() dict
    }

    class Atik {
        +String tur
        +int adet
        +toplam_gram(birim_gram) int
    }

    class Kayit {
        +String proje_adi
        +String tur
        +int adet
        +int tasarruf_g
        +String tarih
        +toplam_tasarruf_g() int
        +sozluk() dict
        +sozlukten(veri)$ Kayit
    }

    class Uygulama {
        +List~Proje~ projeler
        +List~Kayit~ kayitlar
        +durum_guncelle()
        +kayit_yap(proje)
    }

    Uygulama "1" o-- "*" Proje : listeler
    Uygulama "1" o-- "*" Kayit : biriktirir
    Kayit ..> Proje : proje_adi ile bagli
    Uygulama <|-- ProjelerSekmesi
    ProjelerSekmesi <|-- EklePenceresi
```
