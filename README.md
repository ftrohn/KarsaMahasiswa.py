# Karsa Mahasiswa

Karsa Mahasiswa adalah katalog desktop Tkinter dan terminal untuk produk dan jasa usaha kreatif mahasiswa. Pengguna dapat mencatat, melihat, mengubah, menghapus, mencari, memfilter, dan mengurutkan produk. Data disimpan sebagai CSV lokal. Aplikasi ini tidak memerlukan login, pembayaran, jaringan, atau pustaka tambahan.

## Menjalankan dan menguji

Jalankan dari folder proyek dengan Python 3:

```text
python main.py
python main.py --cli
python -m unittest karsa.test_services -v
```

Folder data ditentukan dari lokasi file proyek. Karena itu, `main.py` juga dapat dijalankan dari direktori kerja lain dengan memberikan path lengkapnya. File CSV yang belum ada dianggap data baru. File yang ada tetapi rusak dilaporkan dan tidak ditimpa otomatis.

## Struktur proyek

| File | Tugas |
| --- | --- |
| `main.py` | Titik masuk aplikasi. |
| `karsa/models.py` | Class `Produk` untuk satu baris data. |
| `karsa/services.py` | Class `PengelolaProduk` untuk CRUD, pencarian, filter, urut, dan ringkasan. |
| `karsa/storage.py` | Class `PenyimpananCSV` untuk membaca dan menulis CSV. |
| `karsa/validasi.py` | Fungsi validasi teks dan harga. |
| `karsa/gui.py` | Tampilan desktop Tkinter dan form produk. |
| `karsa/cli.py` | Class `KarsaMahasiswaCLI` untuk menu dan interaksi terminal. |
| `data/*.csv` | Data produk, kategori, dan nomor ID terakhir. |
| `karsa/test_services.py` | Pengujian dengan folder sementara. |

## Cara kerja algoritma

**Linear Search** pada `cari_produk()` memeriksa produk satu per satu sampai semua produk diperiksa. Kecocokan ID, nama, atau pemilik diperiksa tanpa membedakan huruf besar dan kecil.

**Insertion Sort** pada `urutkan_produk()` mengambil produk satu per satu lalu menyisipkannya pada posisi yang sesuai dalam salinan daftar. Pilihan nama atau harga menentukan nilai pembanding; arah dapat naik atau turun. Pengurutan tidak mengubah data tersimpan.

## Penerapan konsep Python

| Konsep | Lokasi |
| --- | --- |
| Class | `Produk`, `PengelolaProduk`, `PenyimpananCSV`, `KesalahanData`, `KarsaMahasiswaGUI`, `KarsaMahasiswaCLI` |
| `*args` | `PengelolaProduk.jumlah_per_kategori()` (dipakai di `gui.py` dan `cli.py`) |
| `**kwargs` | `PengelolaProduk.filter_produk()` dan `edit_produk()` |
| `lambda` | Pemilihan key nama atau harga pada `urutkan_produk()` |
| `with open()` | Pembacaan dan penulisan CSV di `PenyimpananCSV._baca()` dan `_tulis()` |
| `try/except` | Pembacaan/penulisan di `storage.py`, input menu di `cli.py` |
| `raise ValueError` | `validasi.py` dan pemeriksaan pilihan di `services.py` |

Modul `csv` menyediakan `DictReader` dan `DictWriter` agar kolom dibaca dan ditulis berdasarkan nama. `pathlib.Path` menentukan lokasi file dari proyek. Penulisan dilakukan ke file `.tmp` terlebih dahulu; `os.replace` mengganti file tujuan setelah penulisan selesai.

## Format CSV

`data/produk.csv` memakai header `id,nama,pemilik,kategori,harga,deskripsi,kontak`. Harga berupa bilangan bulat rupiah tanpa pemisah ribuan. `data/kategori.csv` memakai header `kategori`, satu kategori per baris. `data/nomor_id.csv` memakai header `nomor_terakhir` dan satu baris angka; file ini menjaga ID tetap unik setelah penghapusan dan aplikasi dibuka ulang. ID tampil sebagai `P001`, `P002`, dan seterusnya. Jika file nomor belum ada tetapi produk masih ada, angka tertinggi diambil dari ID produk.

## Refactoring selama pengerjaan

| Perubahan yang dilakukan | Alasan |
| --- | --- |
| Mengganti `dataclass` dengan class `Produk` biasa. | Atribut dan konstruktor lebih mudah dijelaskan. |
| Menulis pencarian langsung di dalam perulangan `cari_produk()`. | Alur Linear Search terlihat dalam satu fungsi. |
| Mengganti beberapa comprehension dengan `for` biasa. | Langkah CRUD, filter, dan penghitungan lebih mudah diikuti. |
| Memindahkan pengujian dari folder `tests` ke `karsa/test_services.py`. | Struktur folder lebih ringkas sesuai kebutuhan proyek. |

GUI tersedia di karsa/gui.py. Jalankan python main.py untuk jendela desktop atau python main.py --cli untuk terminal. GUI memakai Tkinter dan ttk bawaan Python. Klik Terapkan setelah mengisi pencarian atau filter. Pilih baris untuk melihat detail, edit, atau hapus. Form edit yang dikosongkan mempertahankan nilai lama.

