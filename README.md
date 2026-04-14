Sebuah alat otomasi berbasis Python dan Playwright untuk mengambil data menu dari GrabFood secara terstruktur menggunakan teknik **Network Interception**.

## 🚀 Fitur Utama
- **Modern Scraping**: Tidak bergantung pada struktur HTML (anti-breakage).
- **Network Interception**: Mengambil data langsung dari internal API GrabFood (Format JSON).
- **Geo-Location Bypass**: Otomatis menyuntikkan koordinat lokasi untuk memunculkan menu yang tepat.
- **Output Ganda**: Menyimpan hasil dalam format `JSON` (untuk developer) dan `CSV` (untuk Google Sheets/Excel).
- **Detail Lengkap**: Nama menu, deskripsi, harga coret (sebelum promo), harga diskon, persentase promo, dan status ketersediaan.

## 🛠 Prerequisites


### 1. Install Dependencies
```bash
pip install playwright beautifulsoup4
```

### 2. Install Browser Engine
```bash
playwright install chromium
```

## 📋 Cara Penggunaan

1. Clone atau download repository ini.
2. Buka file `grabfood_scraper.py` jika ingin mengganti `target_url` dengan restoran lain.
3. Jalankan script:
```bash
python grabfood_scraper.py
```

## 📊 Struktur Data Output
Setiap item menu akan diekspor dengan kolom berikut:
- **Nama Outlet**: Nama restoran.
- **Nama Kategori**: Kategori menu (misal: "Menu Promo", "Minuman").
- **Nama Menu**: Nama produk.
- **Deskripsi Menu**: Detail komposisi/penjelasan menu.
- **Harga Sebelum Promo**: Harga asli sebelum diskon.
- **Harga Setelah Promo**: Harga final yang dibayar pelanggan.
- **Nilai Promo**: Persentase diskon (misal: -40%).
- **Status Ketersediaan**: Status stok (Ready / Sold Out).

