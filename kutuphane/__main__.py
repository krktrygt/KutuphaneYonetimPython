"""Komut satırı giriş noktası (`python -m kutuphane`)."""

from pathlib import Path
import argparse
import sys

from kutuphane.menu import menuyu_calistir
from kutuphane.rapor import (
    gecikenler_metin_raporu,
    json_raporu_yaz,
    kitap_arama_metin_raporu,
    uye_ceza_metin_raporu,
)
from kutuphane.veri import VeriHatasi, oduncleri_yukle

VARSAYILAN_VERI_YOLU: Path = Path("data/odunc_ham.csv")


def arguman_ayristirici_olustur() -> argparse.ArgumentParser:
    """CLI argümanlarını tanımlayan ArgumentParser nesnesini oluşturur."""
    ayristirici = argparse.ArgumentParser(
        prog="python -m kutuphane",
        description="Kütüphane Yönetim Aracı: gecikme, ceza ve JSON raporlama.",
    )
    ayristirici.add_argument(
        "--veri",
        default=str(VARSAYILAN_VERI_YOLU),
        help="Ödünç kayıtlarının bulunduğu CSV dosyası (varsayılan: data/odunc_ham.csv).",
    )
    ayristirici.add_argument(
        "--gecikenler",
        action="store_true",
        help="Geciken ödünç kayıtlarını ve toplam cezayı listeler.",
    )
    ayristirici.add_argument(
        "--ceza",
        metavar="OGRENCI_NO",
        help="Belirtilen öğrenci numarasına ait toplam ceza raporunu gösterir.",
    )
    ayristirici.add_argument(
        "--json",
        dest="json_yolu",
        metavar="DOSYA",
        help="Geciken kayıtları ve özeti JSON dosyasına yazar.",
    )
    ayristirici.add_argument(
        "--ara",
        metavar="KITAP_ADI",
        help="Kitap adına göre ödünç kayıtlarında arama yapar (serbest ek).",
    )
    return ayristirici


def main(argv: list[str] | None = None) -> int:
    """Uygulamayı CLI komutlarıyla veya etkileşimli menü modunda çalıştırır."""
    ayristirici = arguman_ayristirici_olustur()
    argumanlar = ayristirici.parse_args(argv)

    try:
        sonuc = oduncleri_yukle(argumanlar.veri)
    except VeriHatasi as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1

    komut_verildi = any(
        [
            argumanlar.gecikenler,
            argumanlar.ceza,
            argumanlar.json_yolu,
            argumanlar.ara,
        ]
    )

    if not komut_verildi:
        menuyu_calistir(sonuc.oduncler, sonuc.atlanan_sayisi)
        return 0

    if argumanlar.gecikenler:
        print(gecikenler_metin_raporu(sonuc.oduncler, sonuc.atlanan_sayisi))

    if argumanlar.ceza:
        print(
            uye_ceza_metin_raporu(
                sonuc.oduncler, argumanlar.ceza, sonuc.atlanan_sayisi
            )
        )

    if argumanlar.ara:
        print(kitap_arama_metin_raporu(sonuc.oduncler, argumanlar.ara))

    if argumanlar.json_yolu:
        try:
            yol = json_raporu_yaz(
                sonuc.oduncler, argumanlar.json_yolu, sonuc.atlanan_sayisi
            )
            print(
                f"JSON raporu oluşturuldu: {yol} "
                f"(Atlanan satır: {sonuc.atlanan_sayisi})"
            )
        except OSError as hata:
            print(f"Hata: JSON dosyası yazılamadı: {hata}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
