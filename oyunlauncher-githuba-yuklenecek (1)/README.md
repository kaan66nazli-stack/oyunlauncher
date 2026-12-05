# MAVİ BULUT GAMES

Bu depo yalnızca şu üç oyunu içerir:
1. KIYAMET MESAİSİ 3D
2. SİNSİ ÇOCUK 3D
3. KÖY: 03.17

## Yerel geliştirme

```bash
python -m pip install -r requirements.txt
python games/kiyamet_mesaisi.py
python games/sinsi_cocuk_3d.py
python games/koy_0317.py
```

## GitHub deposu

Bu proje şu depoya göre ayarlanmıştır:
`https://github.com/kaan66nazli-stack/oyunlauncher`

ZIP'i bilgisayarına çıkart. ZIP'in içindeki `MaviBulutGames` klasörüne gir ve **içindeki tüm dosya ve klasörleri** GitHub deposunun ana dizinine yükle. `MaviBulutGames` adlı dış klasörü ayrıca yükleme.

`.github` klasörü de yüklenmelidir; otomatik yayınlama ve derleme iş akışları burada bulunur.

## Web sitesini yayınlama

1. GitHub deposunda **Settings → Pages** bölümünü aç.
2. **Build and deployment → Source** kısmında **GitHub Actions** seç.
3. Depoya `main` dalına dosyaları yükleyince `Publish website` iş akışı otomatik çalışır.
4. Yayın adresi GitHub Pages tarafından Actions/Pages bölümünde gösterilir.

## Oyun paketleri

`Build game packages` iş akışı Windows `.exe`, Pardus `.deb` ve her oyun için Python kaynak kodunu da içeren tam paket ZIP'lerini üretir. GitHub deposunun **Actions** sekmesinden iş akışını çalıştırıp oluşan artifact dosyalarını indirebilirsin.

**Not:** Derleme artifact'leri otomatik olarak GitHub Releases bölümüne yüklenmez. Sitedeki indirme düğmelerinin çalışması için derleme sonucundaki dokuz dosyayı GitHub'da bir Release oluşturup dosya eki olarak eklemelisin. Dosya adları:

- `kiyamet-mesaisi-windows.exe`
- `sinsi-cocuk-3d-windows.exe`
- `koy-0317-windows.exe`
- `kiyamet-mesaisi-pardus-amd64.deb`
- `sinsi-cocuk-3d-pardus-amd64.deb`
- `koy-0317-pardus-amd64.deb`
- `kiyamet-mesaisi-tam-paket.zip`
- `sinsi-cocuk-3d-tam-paket.zip`
- `koy-0317-tam-paket.zip`

Release dosyaları eklenene kadar sitedeki indirme bağlantıları çalışmayabilir. Python kaynak kodları ayrıca `games/` klasöründe bulunur.
