"""Çekirdek iş mantığı: gecikme günü ve ceza (Decimal) hesaplayan saf fonksiyonlar.

Not: Bu modülde dosya okuma veya print() bulunmaz; sadece saf hesaplamalar yer alır.
"""

from decimal import Decimal, ROUND_HALF_UP

from kutuphane.model import Odunc

GUN_LIMITI: int = 14
GUNLUK_CEZA: Decimal = Decimal("2.50")
IKI_ONDALIK: Decimal = Decimal("0.01")


def gecikme_gunu_hesapla(gun: int, gun_limiti: int = GUN_LIMITI) -> int:
    """Ödünç gün sayısına göre gecikme gününü hesaplar."""
    if gun < 0 or gun_limiti < 0:
        raise ValueError("Gün ve gün limiti negatif olamaz.")
    return max(0, gun - gun_limiti)


def ceza_hesapla(gecikme_gunu: int, gunluk_ceza: Decimal = GUNLUK_CEZA) -> Decimal:
    """Gecikme gününe göre 2 ondalıklı TL cinsinden ceza tutarını hesaplar."""
    if gecikme_gunu < 0 or gunluk_ceza < Decimal("0"):
        raise ValueError("Gecikme günü ve günlük ceza negatif olamaz.")
    tutar = Decimal(gecikme_gunu) * gunluk_ceza
    return tutar.quantize(IKI_ONDALIK, rounding=ROUND_HALF_UP)


def geciken_oduncler(oduncler: list[Odunc], gun_limiti: int = GUN_LIMITI) -> list[Odunc]:
    """İzin verilen gün limitini aşan ödünç kayıtlarını döndürür."""
    return [odunc for odunc in oduncler if odunc.gecikti_mi(gun_limiti)]


def uye_toplam_ceza( oduncler: list[Odunc], ogrenci_no: str, gun_limiti: int = GUN_LIMITI, gunluk_ceza: Decimal = GUNLUK_CEZA,) -> Decimal:
    """Belirtilen üyenin tüm ödünç kayıtlarından doğan toplam cezasını hesaplar."""
    hedef_no = ogrenci_no.strip()
    toplam = Decimal("0.00")
    for odunc in oduncler:
        if odunc.uye.ogrenci_no == hedef_no:
            gecikme = gecikme_gunu_hesapla(odunc.gun, gun_limiti)
            toplam += ceza_hesapla(gecikme, gunluk_ceza)
    return toplam.quantize(IKI_ONDALIK, rounding=ROUND_HALF_UP)
