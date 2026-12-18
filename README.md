# HYPE Price Bot — server sendiri, gratis

Bot ini jalan di GitHub Actions milik kamu sendiri. Tidak memakai Muse,
tidak perlu VPS berbayar, dan tidak perlu HP/PC menyala.

Alur tiap 5 menit:

`GitHub Actions -> ambil harga HYPE dari CoinMarketCap -> buat gambar -> bot Telegram posting ke channel`

## 1. Buat bot Telegram

1. Buka `@BotFather` di Telegram.
2. Kirim `/newbot`.
3. Isi nama bot, misalnya `Bitcoin Price ID`.
4. Isi username berakhiran `bot`, misalnya `BitcoinPriceIDBot` (harus unik).
5. Simpan token yang diberikan BotFather. Token ini rahasia.

## 2. Buat channel dan jadikan bot admin

1. Buat channel Telegram, misalnya `HYPE Price Indonesia`.
2. Buka pengaturan channel -> Administrators -> Add Admin.
3. Tambahkan bot yang baru dibuat.
4. Izinkan **Post Messages**.
5. Catat username channel, misalnya `@HYPEPriceLive`.

## 3. Buat repository GitHub

1. Buat repository baru di akun GitHub kamu.
2. Upload semua isi folder ini ke repository tersebut, termasuk folder
   `.github/workflows/`.
3. Repository publik: GitHub Actions gratis tanpa batas menit untuk runner
   standar. Repository privat juga bisa, tetapi memakai kuota menit gratis
   akunmu; jalan tiap 5 menit bisa menghabiskan kuota itu, jadi publik lebih
   aman untuk gratis. Token tetap aman karena disimpan sebagai secret, bukan
   di kode.

## 4. Isi secret dan variable

Di repository GitHub buka **Settings -> Secrets and variables -> Actions**.

Tambahkan **Secrets**:

- `BOT_TOKEN` = token dari BotFather
- `CHAT_ID` = username channel, contoh `@HYPEPriceLive`
  (channel privat: pakai ID numerik diawali `-100`)

Tambahkan **Variables**:

- `HANDLE` = tulisan di gambar, contoh `@HYPEPriceLive`

## 5. Nyalakan dan tes

1. Buka tab **Actions** di repository.
2. Kalau diminta, klik tombol untuk mengaktifkan workflow.
3. Pilih workflow **Post HYPE Price**.
4. Klik **Run workflow** untuk tes manual sekali.
5. Cek channel: gambar harga HYPE harus muncul.

Setelah itu jadwal `*/5 * * * *` jalan otomatis tiap 5 menit.

## Catatan jujur

- Jadwal GitHub Actions bisa terlambat beberapa menit saat GitHub sibuk,
  dan GitHub bisa menonaktifkan jadwal di repository publik yang tidak ada
  aktivitas selama 60 hari. Kalau mati, buka tab Actions dan aktifkan lagi.
- Harga diambil dari CoinMarketCap, gratis tanpa API key.
- Ganti tulisan di gambar lewat variable `HANDLE`, tanpa mengubah kode.
- Untuk berhenti: tab Actions -> workflow -> titik tiga -> Disable workflow.
