"""Pengujian logika dan CSV dengan folder sementara, tanpa menyentuh data asli."""

import tempfile  # Library standar untuk membuat direktori uji sementara yang otomatis terhapus
import unittest  # Library standar Python untuk menulis dan menjalankan unit test
from pathlib import Path  # Library standar untuk manipulasi path file lintas OS

from karsa.services import PengelolaProduk
from karsa.storage import KesalahanData, PenyimpananCSV


class TestPengelolaProduk(unittest.TestCase):
    """Menguji operasi utama melalui penyimpanan CSV sementara."""

    def setUp(self):
        """Membuat TemporaryDirectory untuk setiap fungsi pengujian."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.pengelola = PengelolaProduk(PenyimpananCSV(self.temp.name))

    def tambah(self, nama="Kue", pemilik="Ayu", kategori="Makanan/Minuman", harga=5000):
        """Membuat contoh produk supaya skenario uji mudah dibaca."""
        return self.pengelola.tambah_produk(nama, pemilik, kategori, harga, "Buatan sendiri", "@ayu")

    def test_tambah_produk_dan_muat_ulang(self):
        """Produk baru tersimpan dan dapat dibaca oleh instansi berikutnya."""
        produk = self.tambah()
        self.assertEqual(produk.id, "P001")
        ulang = PengelolaProduk(PenyimpananCSV(self.temp.name))
        self.assertEqual(ulang.lihat_produk("P001").nama, "Kue")

    def test_input_tidak_valid(self):
        """Nama kosong, harga negatif, dan harga nonangka ditolak."""
        for nama, harga in (("", 100), ("Kue", -1), ("Kue", "abc")):
            with self.subTest(nama=nama, harga=harga), self.assertRaises(ValueError):
                self.tambah(nama=nama, harga=harga)
        self.assertEqual(self.tambah(harga=0).harga, 0)

    def test_pencarian_tanpa_huruf_besar_kecil(self):
        """Linear Search menemukan nama, pemilik, dan ID tanpa peka kapital."""
        self.tambah("Desain Logo", "Bima", "Jasa Desain", 20000)
        self.assertEqual(len(self.pengelola.cari_produk("LOGO")), 1)
        self.assertEqual(len(self.pengelola.cari_produk("bImA")), 1)
        self.assertEqual(len(self.pengelola.cari_produk("p001")), 1)

    def test_urut_harga_naik_turun_tidak_mengubah_data(self):
        """Insertion Sort menghasilkan kedua arah tanpa mengubah urutan asli."""
        self.tambah("A", harga=300)
        self.tambah("B", harga=100)
        self.tambah("C", harga=200)
        self.assertEqual([x.harga for x in self.pengelola.urutkan_produk("harga", "naik")], [100, 200, 300])
        self.assertEqual([x.harga for x in self.pengelola.urutkan_produk("harga", "turun")], [300, 200, 100])
        self.assertEqual([x.nama for x in self.pengelola.urutkan_produk("nama", "turun")], ["C", "B", "A"])
        self.assertEqual([x.harga for x in self.pengelola.daftar_produk()], [300, 100, 200])

    def test_filter_kategori_dan_rentang_harga(self):
        """Filter gabungan menyisakan produk kategori dan rentang yang cocok."""
        self.tambah("Kue A", harga=5000)
        self.tambah("Kue B", harga=12000)
        self.tambah("Poster", kategori="Jasa Desain", harga=8000)
        hasil = self.pengelola.filter_produk(kategori="makanan/minuman", harga_minimum=4000, harga_maksimum=10000)
        self.assertEqual([x.nama for x in hasil], ["Kue A"])
        self.assertEqual(len(self.pengelola.daftar_produk()), 3)

    def test_id_unik_setelah_hapus_dan_muat_ulang(self):
        """Nomor ID tertinggi tetap naik walaupun produk terakhir dihapus."""
        self.tambah()
        kedua = self.tambah("Roti")
        self.pengelola.hapus_produk(kedua.id)
        ulang = PengelolaProduk(PenyimpananCSV(self.temp.name))
        self.assertEqual(ulang.tambah_produk("Donat", "Ayu", "Makanan/Minuman", 3000,
                                             "Enak", "@ayu").id, "P003")

    def test_edit_dan_kategori_baru(self):
        """Kategori baru dan edit kosong mempertahankan kolom lama."""
        produk = self.tambah()
        self.pengelola.tambah_kategori("Aksesoris")
        hasil = self.pengelola.edit_produk(produk.id, nama="", kategori="Aksesoris", harga="0")
        self.assertEqual((hasil.nama, hasil.kategori, hasil.harga), ("Kue", "Aksesoris", 0))

    def test_file_rusak_tidak_ditimpa(self):
        """CSV rusak dilaporkan, dan isi aslinya tetap ada."""
        path = Path(self.temp.name) / "produk.csv"
        teks = "kolom,yang,salah\nfoo,bar,baz\n"
        path.write_text(teks, encoding="utf-8")
        with self.assertRaises(KesalahanData):
            PengelolaProduk(PenyimpananCSV(self.temp.name))
        self.assertEqual(path.read_text(encoding="utf-8"), teks)

    def test_jumlah_per_kategori(self):
        """Agregasi *args menghitung total keseluruhan atau gabungan beberapa kategori."""
        self.tambah("Kue", kategori="Makanan/Minuman")
        self.tambah("Poster", kategori="Jasa Desain")
        self.tambah("Gantungan", kategori="Kerajinan")
        # Tanpa argumen mengembalikan total semua produk
        self.assertEqual(self.pengelola.jumlah_per_kategori(), 3)
        # Dengan 1 atau lebih argumen (tidak peka huruf besar/kecil) menjumlahkan kategori terkait
        self.assertEqual(self.pengelola.jumlah_per_kategori("makanan/minuman"), 1)
        self.assertEqual(self.pengelola.jumlah_per_kategori("Makanan/Minuman", "Jasa Desain"), 2)


if __name__ == "__main__":
    unittest.main()
