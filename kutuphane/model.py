"""Uye, Kitap ve Odunc sınıfları."""

from dataclasses import dataclass
from datetime import date


@dataclass
class Uye:

    ogrenci_no: str
    ad: str = ""
    soyad: str = ""
    aktif: bool = True

    def gecerli_mi(self) -> bool:
        """Öğrenci no 9 haneli sayı mı kontrol eder."""
        temiz_no = self.ogrenci_no.strip()
        return temiz_no.isdigit() and len(temiz_no) == 9

    def etiket(self) -> str:
        """Üye adını veya numarasını döndürür."""
        tam_ad = f"{self.ad} {self.soyad}".strip()
        if tam_ad:
            return f"{self.ogrenci_no} - {tam_ad}"
        return self.ogrenci_no


@dataclass
class Kitap:

    ad: str

    def normalize_ad(self) -> str:
        """Boşlukları ve büyük/küçük harf farkını düzeltir."""
        kelimeler = self.ad.strip().split()
        temiz = " ".join(kelimeler)
        # Türkçe İ ve I harfleri lower() ile bozulmasın diye önce değiştiriyoruz
        kucuk = temiz.replace("İ", "i").replace("I", "ı").lower()
        return " ".join(
            (kelime[0].replace("i", "İ").upper() + kelime[1:]) if kelime else ""
            for kelime in kucuk.split(" ")
        )


@dataclass
class Odunc:

    kitap: Kitap
    uye: Uye
    gun: int
    iade_tarihi: date

    def gecikti_mi(self, gun_limiti: int = 14) -> bool:
        """Gün limiti geçildi mi kontrol eder."""
        return self.gun > gun_limiti

    def ozet(self) -> str:
        """Kaydı tek satır özet olarak döndürür."""
        return (
            f"Üye: {self.uye.etiket()} | "
            f"Kitap: {self.kitap.normalize_ad()} | "
            f"Süre: {self.gun} gün | "
            f"İade: {self.iade_tarihi.isoformat()}"
        )
