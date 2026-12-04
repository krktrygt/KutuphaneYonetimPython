# Kütüphane Yönetim Aracı

9. hafta lab projesi. CSV'den ödünç kayıtlarını okuyup gecikenleri ve cezaları (günlük 2.50 TL, 14 gün limit) hesaplayan konsol uygulaması.

## Nasıl Çalıştırılır

```bash
python -m kutuphane --gecikenler
python -m kutuphane --ceza 202262521
python -m kutuphane --json rapor.json
python -m kutuphane --ara sefiller
python -m kutuphane
```

Farklı CSV vermek için `--veri dosya.csv` eklenebilir. Varsayılan olarak `data/odunc_ham.csv` okunur.

## Dosyalar Ne İş Yapar

- `kutuphane/model.py`: `Uye`, `Kitap`, `Odunc` sınıfları ve küçük metotları (öğrenci no kontrolü, kitap adı düzeltme, gecikme kontrolü).
- `kutuphane/cekirdek.py`: Gecikme günü ve ceza hesaplayan fonksiyonlar. Para için `float` değil `Decimal` kullanıldı.
- `kutuphane/veri.py`: CSV okuma ve veri temizleme. Dosya yoksa veya başlık yanlışsa hata verir, çökmez. Boş alan, yanlış tarih (`31.02.2026`), geçersiz gün (`-5`, `400`, `iade edilmedi`), kısa öğrenci no (`12345`) ve tekrar eden satırları atlar, kaç tane atlandığını sayar (`odunc_ham.csv` dosyasında 44 temiz, 18 atlanan satır çıktı).
- `kutuphane/rapor.py`: Ekrana basılacak metin raporlarını ve JSON çıktısını hazırlar. JSON'da ceza tutarları string olarak yazılır.
- `kutuphane/menu.py`: Argüman verilmeden açılınca çalışan menü döngüsü.
- `kutuphane/__main__.py`: `argparse` ile komutları alır, komut yoksa menüyü açar.

## Ek Özellik

Kitap adına göre arama ekledim (`--ara <kitap>` ve menüde 4. seçenek). Büyük/küçük harf fark etmeden kitap adında geçen kayıtları listeliyor.

## Yapay Zekâ Kullanımı

- **Nerede yardım aldım:** Klasör yapısını ve `.gitignore` dosyasını kurarken, `model.py` ve `cekirdek.py` yazarken yaptığım hataları düzeltirken (örneğin `@dataclass` eklemeyi unutmuştum) ve rapor/menü kısımlarında yardım aldım.
- **Değiştirdiğim karar:** Yapay zekâ başta `tests/` klasörü ve `pytest` dosyası eklemişti. Derste testleri henüz görmediğimiz ve hoca geçebileceğimizi söylediği için `tests/` klasörünü sildim. Boş duran `main.py` dosyasını da kullanmadığım için kaldırdım.
