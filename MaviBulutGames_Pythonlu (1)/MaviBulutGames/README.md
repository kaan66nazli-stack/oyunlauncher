# MAVİ BULUT GAMES

Bu depo yalnızca üç oyunu içerir:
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

## Windows EXE

Windows bilgisayarda `scripts/build_windows.bat` dosyasını çalıştır. EXE dosyaları `dist/` klasörüne çıkar.

## Pardus DEB

Pardus üzerinde terminalde:

```bash
sudo apt install python3-pip python3-venv dpkg-dev
bash scripts/build_pardus.sh
```

Paketler `dist/` klasörüne çıkar. Bu betik amd64 içindir. ARM cihaz için ayrı paketleme gerekir.

## GitHub'da yayınlama

1. GitHub'da `mavi-bulut-games` adlı boş bir depo oluştur.
2. Bu klasörün içeriğini depoya gönder.
3. `site/app.js` içindeki GitHub kullanıcı adı `kaan66nazli-stack` olarak ayarlanmıştır.
4. GitHub deposunda **Settings → Pages → Build and deployment → Source: GitHub Actions** seç.
5. **Actions** sekmesinde `Build game packages` iş akışını çalıştır. Windows ve Pardus paketleri artifact olarak oluşur.
6. Actions tamamlanınca `complete-game-zips` artifact'ini de indir. GitHub Release oluşturup aşağıdaki dokuz dosyayı ekle:
   - `kiyamet-mesaisi-windows.exe`
   - `sinsi-cocuk-3d-windows.exe`
   - `koy-0317-windows.exe`
   - `kiyamet-mesaisi-pardus-amd64.deb`
   - `sinsi-cocuk-3d-pardus-amd64.deb`
   - `koy-0317-pardus-amd64.deb`
   - `kiyamet-mesaisi-tam-paket.zip`
   - `sinsi-cocuk-3d-tam-paket.zip`
   - `koy-0317-tam-paket.zip`
7. `main` dalına gönderdiğinde site GitHub Pages ile yayınlanır. Release dosyaları eklendikten sonra indirme düğmeleri çalışır.

Her oyunun `-tam-paket.zip` dosyası Python `.py` kaynak kodunu, Windows `.exe` dosyasını ve Pardus `.deb` paketini birlikte içerir. Sitedeki **Tam paket** düğmesi bunların üçünü tek indirmede verir.

## Önemli not

Bu depo web sitesi ve paketleme otomasyonunu hazırlar; gerçek `.exe` ve `.deb` paketleri henüz oluşturulmuş veya yayınlanmış değildir. Windows EXE'leri Windows GitHub Actions makinesinde, Pardus uyumlu DEB paketleri Linux makinesinde derlenir. Yayından önce her oyunu iki işletim sisteminde açıp test etmek gerekir.
