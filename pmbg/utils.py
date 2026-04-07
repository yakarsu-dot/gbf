"""
Fiziksel sabitler ve birim dönüşüm yardımcıları.
"""
import math

# Fiziksel sabitler
MU_0 = 4 * math.pi * 1e-7      # Boşluğun manyetik geçirgenliği (H/m)
RHO_COPPER = 1.72e-8            # Bakır özdirenç @ 20°C (ohm·m)
RHO_COPPER_75C = 2.13e-8        # Bakır özdirenç @ 75°C (ohm·m)
COPPER_TEMP_COEFF = 0.00393     # Bakır sıcaklık katsayısı (1/°C)
COPPER_DENSITY = 8960           # Bakır yoğunluk (kg/m³)
FR4_THERMAL_COND = 0.25         # FR4 ısıl iletkenlik (W/m·K)


def mm_to_m(mm):
    """Milimetre -> metre dönüşümü."""
    return mm * 1e-3


def m_to_mm(m):
    """Metre -> milimetre dönüşümü."""
    return m * 1e3


def rpm_to_rad_s(rpm):
    """RPM -> rad/s dönüşümü."""
    return rpm * 2 * math.pi / 60


def rad_s_to_rpm(rad_s):
    """rad/s -> RPM dönüşümü."""
    return rad_s * 60 / (2 * math.pi)


def deg_to_rad(deg):
    """Derece -> radyan dönüşümü."""
    return deg * math.pi / 180


def oz_to_mm(oz):
    """PCB bakır kalınlığı: oz -> mm dönüşümü. 1 oz = 0.035 mm."""
    return oz * 0.035


def resistivity_at_temp(rho_20, temperature):
    """Verilen sıcaklıkta bakır özdirenci hesapla."""
    return rho_20 * (1 + COPPER_TEMP_COEFF * (temperature - 20))
