"""Veri modelleri: Uye, Kitap ve Odunc sınıfları."""

from dataclasses import dataclass
from datetime import date


@dataclass
class Uye:

    ogrenci_no: str
    ad: str = ""
    soyad: str = ""
    aktif: bool = True

    def gecerli_mi(self) -> bool:
        """Öğrenci numarasının 9 haneli rakam olup olmadığını kontrol eder."""
        temiz_no = self.ogrenci_no.strip()
        return temiz_no.isdigit() and len(temiz_no) == 9

    def etiket(self) -> str:
        """Üyenin okunaklı kısa gösterimini döndürür."""
        tam_ad = f"{self.ad} {self.soyad}".strip()
        if tam_ad:
            return f"{self.ogrenci_no} - {tam_ad}"
        return self.ogrenci_no


@dataclass
class Kitap:

    ad: str

    def normalize_ad(self) -> str:
        """Kitap adındaki fazla boşlukları temizler ve harf düzenini tutarlı hale getirir."""
        kelimeler = self.ad.strip().split()
        temiz = " ".join(kelimeler)
        # Türkçe İ/I harfleri Python'un .lower() metodunda bozulabildiği için önce düzeltme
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
        """Ödünç süresinin izin verilen gün limitini aşıp aşmadığını döndürür."""
        return self.gun > gun_limiti

    def ozet(self) -> str:
        """Ödünç kaydını tek satırlık okunaklı metin olarak döndürür."""
        return (
            f"Üye: {self.uye.etiket()} | "
            f"Kitap: {self.kitap.normalize_ad()} | "
            f"Süre: {self.gun} gün | "
            f"İade: {self.iade_tarihi.isoformat()}"
        )
