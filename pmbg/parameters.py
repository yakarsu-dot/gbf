"""
Tasarım parametreleri için dataclass tanımları.
Eksenel akılı (axial flux), PCB statorlu, bobinsiz jeneratör.
"""
from dataclasses import dataclass, field
from typing import Optional
import yaml

from pmbg.materials import miknatisi_al, pcb_bakir_al


@dataclass
class TasarimSpec:
    """Genel tasarım hedefleri."""
    nominal_guc_W: float = 1000       # Nominal güç (W)
    nominal_hiz_rpm: float = 300      # Nominal hız (RPM)
    faz_sayisi: int = 3               # Faz sayısı
    hedef_gerilim_V: float = 48       # Hedef hat-hat gerilim (V, RMS)
    guc_faktoru: float = 0.95         # cos(phi)


@dataclass
class RotorParams:
    """Rotor (disk) parametreleri. İki rotor, sandwich yapı."""
    kutup_sayisi: int = 16             # Toplam kutup sayısı (2p)
    dis_cap_mm: float = 300            # Rotor disk dış çapı (mm)
    ic_cap_mm: float = 120             # Mıknatıs iç çapı (mm) - iç yarıçaptan başlangıç
    miknatıs_kalinlik_mm: float = 10   # Mıknatıs kalınlığı (manyetizasyon yönü, mm)
    miknatıs_ark_derece: float = 150   # Mıknatıs ark açısı (elektriksel derece / kutup başına)
    miknatıs_malzeme: str = "N42SH"    # Mıknatıs türü (yüksek sıcaklık)
    disk_kalinlik_mm: float = 12       # Çelik disk (back-iron) kalınlığı (mm)


@dataclass
class PCBStatorParams:
    """PCB stator parametreleri."""
    katman_sayisi: int = 6             # PCB katman sayısı (2, 4, 6, ...)
    bakir_oz: int = 4                  # Bakır kalınlığı (oz)
    pcb_kalinlik_mm: float = 2.4       # Toplam PCB kalınlığı (mm)
    iz_genisligi_mm: float = 5.0       # Bakır iz genişliği (mm)
    iz_araligi_mm: float = 0.5         # İzler arası boşluk (mm)
    dis_cap_mm: float = 300            # PCB dış çapı (mm)
    ic_cap_mm: float = 120             # PCB iç çapı (aktif alan, mm)
    bobin_tipi: str = "spiral"         # "spiral" veya "dalga"


@dataclass
class HavaAraligi:
    """Hava aralığı parametreleri."""
    mekanik_aralik_mm: float = 1.5     # Her taraftaki mekanik boşluk (mm)
    # Toplam manyetik aralık = 2 * mekanik_aralik + pcb_kalinlik


@dataclass
class SargiParams:
    """Sargı (PCB iz) konfigürasyonu."""
    sarim_sayisi_bobin: int = 8        # Her bobindeki sarım sayısı
    paralel_kol: int = 2               # Paralel kol sayısı
    baglanti: str = "yildiz"           # "yildiz" veya "ucgen"


@dataclass
class JeneratorTasarim:
    """Tüm parametreleri birleştiren ana tasarım sınıfı."""
    spec: TasarimSpec = field(default_factory=TasarimSpec)
    rotor: RotorParams = field(default_factory=RotorParams)
    stator: PCBStatorParams = field(default_factory=PCBStatorParams)
    hava_araligi: HavaAraligi = field(default_factory=HavaAraligi)
    sargi: SargiParams = field(default_factory=SargiParams)

    @classmethod
    def yaml_yukle(cls, dosya_yolu: str) -> "JeneratorTasarim":
        """YAML dosyasından tasarım parametrelerini yükler."""
        with open(dosya_yolu, "r", encoding="utf-8") as f:
            veri = yaml.safe_load(f)

        tasarim = cls()

        if "genel" in veri:
            g = veri["genel"]
            tasarim.spec = TasarimSpec(
                nominal_guc_W=g.get("nominal_guc_W", 1000),
                nominal_hiz_rpm=g.get("nominal_hiz_rpm", 300),
                faz_sayisi=g.get("faz_sayisi", 3),
                hedef_gerilim_V=g.get("hedef_gerilim_V", 48),
                guc_faktoru=g.get("guc_faktoru", 0.95),
            )

        if "rotor" in veri:
            r = veri["rotor"]
            tasarim.rotor = RotorParams(
                kutup_sayisi=r.get("kutup_sayisi", 12),
                dis_cap_mm=r.get("dis_cap_mm", 200),
                ic_cap_mm=r.get("ic_cap_mm", 80),
                miknatıs_kalinlik_mm=r.get("miknatıs_kalinlik_mm", 8),
                miknatıs_ark_derece=r.get("miknatıs_ark_derece", 150),
                miknatıs_malzeme=r.get("miknatıs_malzeme", "N42"),
                disk_kalinlik_mm=r.get("disk_kalinlik_mm", 10),
            )

        if "stator" in veri:
            s = veri["stator"]
            tasarim.stator = PCBStatorParams(
                katman_sayisi=s.get("katman_sayisi", 4),
                bakir_oz=s.get("bakir_oz", 2),
                pcb_kalinlik_mm=s.get("pcb_kalinlik_mm", 1.6),
                iz_genisligi_mm=s.get("iz_genisligi_mm", 2.0),
                iz_araligi_mm=s.get("iz_araligi_mm", 0.5),
                dis_cap_mm=s.get("dis_cap_mm", 200),
                ic_cap_mm=s.get("ic_cap_mm", 80),
                bobin_tipi=s.get("bobin_tipi", "spiral"),
            )

        if "hava_araligi" in veri:
            h = veri["hava_araligi"]
            tasarim.hava_araligi = HavaAraligi(
                mekanik_aralik_mm=h.get("mekanik_aralik_mm", 1.5),
            )

        if "sargi" in veri:
            w = veri["sargi"]
            tasarim.sargi = SargiParams(
                sarim_sayisi_bobin=w.get("sarim_sayisi_bobin", 15),
                paralel_kol=w.get("paralel_kol", 1),
                baglanti=w.get("baglanti", "yildiz"),
            )

        return tasarim

    @property
    def kutup_cifti(self) -> int:
        """Kutup çifti sayısı (p)."""
        return self.rotor.kutup_sayisi // 2

    @property
    def bobin_sayisi(self) -> int:
        """Toplam bobin sayısı = faz_sayisi * kutup_cifti (tipik PCB tasarımı)."""
        return self.spec.faz_sayisi * self.rotor.kutup_sayisi // self.spec.faz_sayisi

    @property
    def miknatıs_ozellikleri(self) -> dict:
        """Seçili mıknatıs malzemesinin özellikleri."""
        return miknatisi_al(self.rotor.miknatıs_malzeme)

    @property
    def bakir_ozellikleri(self) -> dict:
        """Seçili PCB bakır özelliklerini döndürür."""
        return pcb_bakir_al(self.stator.bakir_oz)
