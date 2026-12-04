"""Raporlama katmanı: metin çıktısı ve JSON rapor üretimi."""

from decimal import Decimal
from pathlib import Path
from typing import Any
import json

from kutuphane.cekirdek import (
    GUN_LIMITI,
    ceza_hesapla,
    geciken_oduncler,
    gecikme_gunu_hesapla,
    uye_toplam_ceza,
)
from kutuphane.model import Kitap, Odunc


def gecikenler_metin_raporu(
    oduncler: list[Odunc], atlanan_sayisi: int = 0
) -> str:
    """Geciken ödünç kayıtlarını okunaklı metin raporu olarak biçimlendirir."""
    gecikenler = geciken_oduncler(oduncler)
    satirlar: list[str] = [
        "=== GECİKEN ÖDÜNÇ KAYITLARI ===",
        f"Geçerli kayıt: {len(oduncler)} | Atlanan bozuk/tekrarlı satır: {atlanan_sayisi}",
        f"Geciken kayıt sayısı: {len(gecikenler)}",
        "-" * 60,
    ]

    if not gecikenler:
        satirlar.append("Geciken kayıt bulunmamaktadır.")
        return "\n".join(satirlar)

    toplam_ceza = Decimal("0.00")
    for sira, odunc in enumerate(gecikenler, start=1):
        gecikme = gecikme_gunu_hesapla(odunc.gun, GUN_LIMITI)
        ceza = ceza_hesapla(gecikme)
        toplam_ceza += ceza
        satirlar.append(
            f"{sira:2d}. {odunc.ozet()} | Gecikme: {gecikme} gün | Ceza: {ceza} TL"
        )

    satirlar.append("-" * 60)
    satirlar.append(f"Toplam Gecikme Cezası: {toplam_ceza} TL")
    return "\n".join(satirlar)


def uye_ceza_metin_raporu(
    oduncler: list[Odunc], ogrenci_no: str, atlanan_sayisi: int = 0
) -> str:
    """Belirli bir üyenin ödünç kayıtlarını ve toplam cezasını metin olarak döndürür."""
    hedef_no = ogrenci_no.strip()
    uye_kayitlari = [o for o in oduncler if o.uye.ogrenci_no == hedef_no]
    toplam = uye_toplam_ceza(oduncler, hedef_no)

    satirlar: list[str] = [
        f"=== ÜYE CEZA RAPORU ({hedef_no}) ===",
        f"Atlanan bozuk/tekrarlı satır: {atlanan_sayisi}",
        "-" * 60,
    ]

    if not uye_kayitlari:
        satirlar.append(f"'{hedef_no}' numaralı üye için geçerli kayıt bulunamadı.")
        satirlar.append(f"Toplam Ceza: {toplam} TL")
        return "\n".join(satirlar)

    for sira, odunc in enumerate(uye_kayitlari, start=1):
        gecikme = gecikme_gunu_hesapla(odunc.gun, GUN_LIMITI)
        ceza = ceza_hesapla(gecikme)
        satirlar.append(
            f"{sira:2d}. {odunc.kitap.normalize_ad()} | Süre: {odunc.gun} gün | "
            f"Gecikme: {gecikme} gün | Ceza: {ceza} TL"
        )

    satirlar.append("-" * 60)
    satirlar.append(f"Toplam Ceza: {toplam} TL")
    return "\n".join(satirlar)


def kitap_arama_metin_raporu(oduncler: list[Odunc], sorgu: str) -> str:
    """Kitap adına göre arama yapar ve eşleşen kayıtları metin olarak döndürür."""
    aranan = Kitap(ad=sorgu).normalize_ad().casefold()
    eslesenler = [
        odunc
        for odunc in oduncler
        if aranan and aranan in odunc.kitap.normalize_ad().casefold()
    ]

    satirlar: list[str] = [
        f"=== KİTAP ARAMA SONUÇLARI ('{sorgu.strip()}') ===",
        f"Bulunan kayıt sayısı: {len(eslesenler)}",
        "-" * 60,
    ]

    if not eslesenler:
        satirlar.append("Eşleşen kayıt bulunamadı.")
        return "\n".join(satirlar)

    for sira, odunc in enumerate(eslesenler, start=1):
        gecikme = gecikme_gunu_hesapla(odunc.gun, GUN_LIMITI)
        ceza = ceza_hesapla(gecikme)
        satirlar.append(f"{sira:2d}. {odunc.ozet()} | Ceza: {ceza} TL")

    return "\n".join(satirlar)


def json_raporu_olustur(
    oduncler: list[Odunc], atlanan_sayisi: int = 0
) -> dict[str, Any]:
    """Geciken kayıtları ve özet istatistikleri JSON uyumlu sözlük olarak üretir."""
    gecikenler = geciken_oduncler(oduncler)
    toplam_ceza = Decimal("0.00")
    geciken_listesi: list[dict[str, Any]] = []

    for odunc in gecikenler:
        gecikme = gecikme_gunu_hesapla(odunc.gun, GUN_LIMITI)
        ceza = ceza_hesapla(gecikme)
        toplam_ceza += ceza
        geciken_listesi.append(
            {
                "ogrenci_no": odunc.uye.ogrenci_no,
                "kitap": odunc.kitap.normalize_ad(),
                "gun": odunc.gun,
                "gecikme_gunu": gecikme,
                "ceza_tl": str(ceza),
                "iade_tarihi": odunc.iade_tarihi.isoformat(),
            }
        )

    return {
        "ozet": {
            "toplam_gecerli_kayit": len(oduncler),
            "atlanan_satir_sayisi": atlanan_sayisi,
            "geciken_kayit_sayisi": len(geciken_listesi),
            "toplam_ceza_tl": str(toplam_ceza),
        },
        "gecikenler": geciken_listesi,
    }


def json_raporu_yaz(
    oduncler: list[Odunc], cikti_yolu: str | Path, atlanan_sayisi: int = 0
) -> Path:
    """Üretilen JSON raporunu belirtilen dosya yoluna UTF-8 olarak kaydeder."""
    hedef = Path(cikti_yolu)
    veri = json_raporu_olustur(oduncler, atlanan_sayisi)
    with hedef.open("w", encoding="utf-8") as dosya:
        json.dump(veri, dosya, ensure_ascii=False, indent=2)
    return hedef
