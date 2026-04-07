# Sabit Mıknatıslı Bobinsiz PCB Jeneratör (GBF)

Eksenel akılı (axial flux), PCB statorlu, bobinsiz (coreless) sabit mıknatıslı jeneratör tasarım aracı.

## Topoloji

```
     [Çelik Disk + Mıknatıslar]   <- Rotor 1 (N-S-N-S...)
     ========================
     ----  hava aralığı  ----
     ========================
     [   FR4 PCB Stator    ]      <- Bakır izlerle sargılar
     ========================
     ----  hava aralığı  ----
     ========================
     [Çelik Disk + Mıknatıslar]   <- Rotor 2 (S-N-S-N...)
```

- **Rotor**: İki çelik disk, yüzey montajlı NdFeB mıknatıslar (karşılıklı N-S eşleşmesi)
- **Stator**: FR4 PCB üzerinde bakır iz sargılar (geleneksel bobin yok)
- **Çekirdek**: Yok (coreless) - cogging tork sıfır, demir kaybı sıfır

## Varsayılan Tasarım (1 kW, 300 RPM)

| Parametre | Değer |
|---|---|
| Nominal Güç | 1000 W |
| Nominal Hız | 300 RPM |
| Kutup Sayısı | 16 (8 kutup çifti) |
| Rotor/PCB Çapı | 300 mm |
| Mıknatıs | N42SH (Br=1.28T, max 150°C) |
| PCB | 6 katman, 4oz bakır, 5mm iz |
| Bağlantı | 3 faz, yıldız |
| Verim | ~%95 |

## Kurulum

```bash
pip install numpy scipy matplotlib pyyaml
```

## Kullanım

### Hızlı Tasarım Hesabı
```bash
python scripts/main_design.py
```

### Grafiklerle Birlikte
```bash
python scripts/main_design.py --plot
```

### Özel Parametrelerle
```bash
python scripts/main_design.py --config config/default_design.yaml --plot
```

### Parametrik Analiz
```bash
python scripts/parameter_sweep.py
```

### Rapor Üretimi
```bash
python scripts/generate_report.py
```

## Proje Yapısı

```
gbf/
├── config/default_design.yaml     # Tasarım parametreleri
├── pmbg/                          # Ana hesaplama modülleri
│   ├── utils.py                   # Fiziksel sabitler
│   ├── parameters.py              # Parametre tanımları
│   ├── materials.py               # Malzeme veritabanı
│   ├── geometry.py                # Geometri hesaplamaları
│   ├── magnetics.py               # Manyetik devre
│   ├── winding.py                 # Sargı faktörleri
│   ├── emf.py                     # EMK hesaplamaları
│   ├── losses.py                  # Kayıp hesaplamaları
│   ├── thermal.py                 # Termal analiz
│   └── performance.py             # Performans özeti
├── scripts/                       # Çalıştırılabilir betikler
│   ├── main_design.py             # Ana tasarım aracı
│   ├── parameter_sweep.py         # Parametrik analiz
│   └── generate_report.py         # Rapor üretimi
└── tests/                         # Birim testleri
```

## Testler

```bash
python -m pytest tests/ -v
```

## Hesaplama Yöntemi

1. **Geometri**: Disk rotor boyutları, kutup adımı, mıknatıs alanı
2. **Manyetik Devre**: İki mıknatıs arası hava aralığı modeli, B_g hesabı
3. **Sargı**: PCB iz direnci, sargı faktörü, faz başına sarım
4. **EMK**: Faraday kanunu ile indüklenen gerilim (E = 4.44fNkΦ)
5. **Kayıplar**: Bakır (I²R) + Eddy current + Mekanik (demir kaybı YOK)
6. **Termal**: Lumped-parameter PCB sıcaklık tahmini
7. **Performans**: Verim, tork, gerilim regülasyonu
