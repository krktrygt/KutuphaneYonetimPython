"""Veri katmanı: CSV okuma, başlık doğrulama ve bozuk satırları temizleme."""

from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
import csv

from kutuphane.model import Kitap, Odunc, Uye

BEKLENEN_BASLIKLAR: tuple[str, ...] = (
    "Kitap",
    "ÖĞRENCİ NO",
    "gün",
    "iade tarihi",
)
TARIH_FORMATLARI: tuple[str, ...] = ("%d.%m.%Y", "%d-%m-%Y")
MAKSIMUM_GUN: int = 365


class VeriHatasi(Exception):
    """Veri dosyası bulunamadığında veya başlık hatalı olduğunda fırlatılır."""


@dataclass
class OkumaSonucu:
    """CSV okuma işleminin temiz kayıtlarını ve atlanan satır bilgisini tutar."""

    oduncler: list[Odunc]
    atlanan_sayisi: int
    atlanan_detaylar: list[str]


def _tarih_cozumle(metin: str) -> date | None:
    """Desteklenen formatlardaki tarih metnini date nesnesine çevirir."""
    temiz = metin.strip()
    for format_str in TARIH_FORMATLARI:
        try:
            return datetime.strptime(temiz, format_str).date()
        except ValueError:
            continue
    return None


def oduncleri_yukle(dosya_yolu: str | Path) -> OkumaSonucu:
    """CSV dosyasından ödünç kayıtlarını okur, bozuk ve tekrarlı satırları atlar."""
    yol = Path(dosya_yolu)
    if not yol.exists() or not yol.is_file():
        raise VeriHatasi(f"Veri dosyası bulunamadı: {yol}")

    oduncler: list[Odunc] = []
    atlanan_detaylar: list[str] = []
    gorulenler: set[tuple[str, str, int, date]] = set()

    try:
        with yol.open("r", encoding="utf-8-sig", newline="") as dosya:
            okuyucu = csv.reader(dosya, delimiter=";")
            ham_baslik = next(okuyucu, None)
            if ham_baslik is None:
                raise VeriHatasi("CSV dosyası boş.")

            basliklar = tuple(sutun.strip() for sutun in ham_baslik)
            if basliklar != BEKLENEN_BASLIKLAR:
                raise VeriHatasi(
                    f"Hatalı CSV başlığı. Beklenen: {BEKLENEN_BASLIKLAR}, "
                    f"Gelen: {basliklar}"
                )

            for satir_no, satir in enumerate(okuyucu, start=2):
                if len(satir) != len(BEKLENEN_BASLIKLAR):
                    atlanan_detaylar.append(f"Satır {satir_no}: eksik/fazla sütun")
                    continue

                kitap_ham, ogrenci_ham, gun_ham, tarih_ham = (
                    alan.strip() for alan in satir
                )

                if not kitap_ham or not ogrenci_ham or not gun_ham or not tarih_ham:
                    atlanan_detaylar.append(f"Satır {satir_no}: boş alan")
                    continue

                uye = Uye(ogrenci_no=ogrenci_ham)
                if not uye.gecerli_mi():
                    atlanan_detaylar.append(
                        f"Satır {satir_no}: geçersiz öğrenci no ({ogrenci_ham})"
                    )
                    continue

                try:
                    gun = int(gun_ham)
                except ValueError:
                    atlanan_detaylar.append(
                        f"Satır {satir_no}: sayısal olmayan gün ({gun_ham})"
                    )
                    continue

                if gun < 0 or gun > MAKSIMUM_GUN:
                    atlanan_detaylar.append(
                        f"Satır {satir_no}: aralık dışı gün ({gun})"
                    )
                    continue

                iade_tarihi = _tarih_cozumle(tarih_ham)
                if iade_tarihi is None:
                    atlanan_detaylar.append(
                        f"Satır {satir_no}: geçersiz tarih ({tarih_ham})"
                    )
                    continue

                kitap = Kitap(ad=kitap_ham)
                anahtar = (kitap.normalize_ad(), uye.ogrenci_no, gun, iade_tarihi)
                if anahtar in gorulenler:
                    atlanan_detaylar.append(f"Satır {satir_no}: tekrarlı kayıt")
                    continue

                gorulenler.add(anahtar)
                oduncler.append(
                    Odunc(
                        kitap=kitap,
                        uye=uye,
                        gun=gun,
                        iade_tarihi=iade_tarihi,
                    )
                )
    except OSError as hata:
        raise VeriHatasi(f"Dosya okunurken hata oluştu: {hata}") from hata

    return OkumaSonucu(
        oduncler=oduncler,
        atlanan_sayisi=len(atlanan_detaylar),
        atlanan_detaylar=atlanan_detaylar,
    )
