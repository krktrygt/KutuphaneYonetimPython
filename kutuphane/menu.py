"""Etkileşimli konsol menüsü (seç -> işlem -> tekrar döngüsü)."""

from kutuphane.model import Odunc
from kutuphane.rapor import (
    gecikenler_metin_raporu,
    json_raporu_yaz,
    kitap_arama_metin_raporu,
    uye_ceza_metin_raporu,
)


def _menu_yazdir(kayit_sayisi: int, atlanan_sayisi: int) -> None:
    """Ana menü seçeneklerini ekrana yazdırır."""
    print("\n" + "=" * 45)
    print("  KÜTÜPHANE YÖNETİM ARACI")
    print(f"  (Geçerli: {kayit_sayisi} kayıt | Atlanan: {atlanan_sayisi} satır)")
    print("=" * 45)
    print("  1) Geciken kitapları listele")
    print("  2) Üye ceza sorgula (öğrenci no)")
    print("  3) JSON raporu oluştur")
    print("  4) Kitap adına göre ara")
    print("  0) Çıkış")
    print("=" * 45)


def menuyu_calistir(oduncler: list[Odunc], atlanan_sayisi: int = 0) -> None:
    """Kullanıcı çıkış yapana kadar etkileşimli menü döngüsünü çalıştırır."""
    while True:
        _menu_yazdir(len(oduncler), atlanan_sayisi)
        try:
            secim = input("Seçiminiz: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nProgramdan çıkılıyor...")
            break

        if secim == "1":
            print()
            print(gecikenler_metin_raporu(oduncler, atlanan_sayisi))
        elif secim == "2":
            ogrenci_no = input("Öğrenci numarası: ").strip()
            if not ogrenci_no:
                print("Lütfen geçerli bir öğrenci numarası girin.")
                continue
            print()
            print(uye_ceza_metin_raporu(oduncler, ogrenci_no, atlanan_sayisi))
        elif secim == "3":
            dosya_adi = input("JSON dosya adı [rapor.json]: ").strip() or "rapor.json"
            try:
                yol = json_raporu_yaz(oduncler, dosya_adi, atlanan_sayisi)
                print(f"JSON raporu kaydedildi: {yol}")
            except OSError as hata:
                print(f"Rapor yazılamadı: {hata}")
        elif secim == "4":
            sorgu = input("Aranacak kitap adı: ").strip()
            if not sorgu:
                print("Lütfen boş olmayan bir arama metni girin.")
                continue
            print()
            print(kitap_arama_metin_raporu(oduncler, sorgu))
        elif secim == "0":
            print("Güle güle!")
            break
        else:
            print("Geçersiz seçim. Lütfen 0 ile 4 arasında bir değer girin.")
