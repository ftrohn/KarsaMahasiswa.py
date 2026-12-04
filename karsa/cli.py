"""Antarmuka terminal; seluruh input dan print aplikasi berada di sini."""

from .services import PengelolaProduk
from .storage import KesalahanData


class KarsaMahasiswaCLI:
    """Menampilkan menu dan meneruskan perintah pengguna ke PengelolaProduk."""

    def __init__(self):
        """Membuat pengelola ketika menu pertama kali dijalankan."""
        self.pengelola = None

    def _harga_rupiah(self, harga):
        """Memformat bilangan bulat sebagai rupiah untuk tabel dan detail."""
        return f"Rp{harga:,}".replace(",", ".")

    def _tabel(self, daftar):
        """Mencetak daftar produk dengan lebar kolom yang menyesuaikan isi."""
        if not daftar:
            print("Belum ada produk yang sesuai.")
            return
        judul = ("ID", "Nama produk", "Pemilik", "Kategori", "Harga")
        baris = [(x.id, x.nama, x.pemilik, x.kategori, self._harga_rupiah(x.harga)) for x in daftar]
        lebar = [max(len(str(row[i])) for row in [judul] + baris) for i in range(5)]
        print(" | ".join(str(judul[i]).ljust(lebar[i]) for i in range(5)))
        print("-+-".join("-" * ukuran for ukuran in lebar))
        for row in baris:
            print(" | ".join(str(row[i]).ljust(lebar[i]) for i in range(5)))

    def _pilih_kategori(self, boleh_kosong=False):
        """Meminta nomor kategori dari daftar yang telah tersedia."""
        for nomor, nama in enumerate(self.pengelola.kategori, 1):
            print(f"{nomor}. {nama}")
        jawaban = input("Nomor kategori" + (" (kosong = tetap/semua)" if boleh_kosong else "") + ": ").strip()
        if boleh_kosong and not jawaban:
            return ""
        if not jawaban.isdecimal() or not 1 <= int(jawaban) <= len(self.pengelola.kategori):
            raise ValueError("Nomor kategori tidak valid.")
        return self.pengelola.kategori[int(jawaban) - 1]

    def _tambah(self):
        """Meminta semua kolom produk baru."""
        nama = input("Nama produk/jasa: ")
        pemilik = input("Nama pemilik: ")
        kategori = self._pilih_kategori()
        harga = input("Harga (rupiah): ")
        deskripsi = input("Deskripsi: ")
        kontak = input("WhatsApp/Instagram: ")
        produk = self.pengelola.tambah_produk(nama, pemilik, kategori, harga, deskripsi, kontak)
        print(f"Produk {produk.id} berhasil ditambahkan dan disimpan.")

    def _edit(self):
        """Meminta ID dan kolom baru; input kosong mempertahankan nilai lama."""
        id_produk = input("ID produk: ")
        lama = self.pengelola.lihat_produk(id_produk)
        if lama is None:
            raise ValueError("ID produk tidak ditemukan.")
        print("Kosongkan input untuk mempertahankan nilai lama.")
        nama = input(f"Nama [{lama.nama}]: ")
        pemilik = input(f"Pemilik [{lama.pemilik}]: ")
        print(f"Kategori saat ini: {lama.kategori}")
        kategori = self._pilih_kategori(boleh_kosong=True)
        harga = input(f"Harga [{lama.harga}]: ")
        deskripsi = input(f"Deskripsi [{lama.deskripsi}]: ")
        kontak = input(f"Kontak [{lama.kontak}]: ")
        self.pengelola.edit_produk(id_produk, nama=nama, pemilik=pemilik,
                                  kategori=kategori, harga=harga, deskripsi=deskripsi, kontak=kontak)
        print("Produk berhasil diedit dan disimpan.")

    def _hapus(self):
        """Menghapus produk hanya setelah jawaban konfirmasi ya."""
        id_produk = input("ID produk: ")
        produk = self.pengelola.lihat_produk(id_produk)
        if produk is None:
            raise ValueError("ID produk tidak ditemukan.")
        if input(f"Hapus {produk.nama} ({produk.id})? Ketik ya: ").strip().casefold() == "ya":
            self.pengelola.hapus_produk(id_produk)
            print("Produk berhasil dihapus dan perubahan disimpan.")
        else:
            print("Penghapusan dibatalkan.")

    def _detail(self):
        """Menampilkan seluruh atribut satu produk."""
        produk = self.pengelola.lihat_produk(input("ID produk: "))
        if produk is None:
            raise ValueError("ID produk tidak ditemukan.")
        for label, nilai in (("ID", produk.id), ("Nama", produk.nama), ("Pemilik", produk.pemilik),
                             ("Kategori", produk.kategori), ("Harga", self._harga_rupiah(produk.harga)),
                             ("Deskripsi", produk.deskripsi), ("Kontak", produk.kontak)):
            print(f"{label}: {nilai}")

    def _filter(self):
        """Meminta kategori dan batas harga opsional secara bersamaan."""
        kategori = self._pilih_kategori(boleh_kosong=True)
        minimum = input("Harga minimum (kosong = bebas): ").strip()
        maksimum = input("Harga maksimum (kosong = bebas): ").strip()
        self._tabel(self.pengelola.filter_produk(kategori=kategori,
                                                harga_minimum=minimum, harga_maksimum=maksimum))

    def _urut(self):
        """Meminta atribut dan arah untuk Insertion Sort."""
        pilihan = input("Urut berdasarkan 1. Nama  2. Harga: ").strip()
        arah = input("Arah 1. Naik  2. Turun: ").strip()
        if pilihan not in ("1", "2") or arah not in ("1", "2"):
            raise ValueError("Pilihan pengurutan tidak valid.")
        self._tabel(self.pengelola.urutkan_produk("nama" if pilihan == "1" else "harga",
                                                  "naik" if arah == "1" else "turun"))

    def jalankan(self):
        """Menjalankan loop menu dan menangani kesalahan tanpa menutup terminal mendadak."""
        try:
            # Muat seluruh data CSV saat aplikasi dimulai
            self.pengelola = PengelolaProduk()
        except (KesalahanData, OSError) as kesalahan:
            print(f"Data tidak dapat dibuka: {kesalahan}")
            print("Periksa file data. Aplikasi tidak akan menimpa file yang rusak.")
            return
        print("Karsa Mahasiswa — Katalog dan Showcase Produk Usaha Kreatif Mahasiswa")
        while True:
            print("\n1. Daftar produk  2. Tambah  3. Edit  4. Hapus  5. Detail")
            print("6. Cari  7. Filter  8. Urutkan  9. Tambah kategori  0. Keluar")
            try:
                pilihan = input("Pilihan: ").strip()
                if pilihan == "0":
                    print("Sampai jumpa!")
                    return
                if pilihan == "1":
                    self._tabel(self.pengelola.daftar_produk())
                    # Tampilkan ringkasan total produk memakai jumlah_per_kategori(*args)
                    print(f"Total produk terdaftar: {self.pengelola.jumlah_per_kategori()}")
                elif pilihan == "2":
                    self._tambah()
                elif pilihan == "3":
                    self._edit()
                elif pilihan == "4":
                    self._hapus()
                elif pilihan == "5":
                    self._detail()
                elif pilihan == "6":
                    self._tabel(self.pengelola.cari_produk(input("Cari nama, pemilik, atau ID: ")))
                elif pilihan == "7":
                    self._filter()
                elif pilihan == "8":
                    self._urut()
                elif pilihan == "9":
                    nama = self.pengelola.tambah_kategori(input("Nama kategori baru: "))
                    print(f"Kategori {nama} berhasil ditambahkan dan disimpan.")
                else:
                    print("Pilihan menu tidak dikenal.")
            except (ValueError, KesalahanData, OSError) as kesalahan:
                # Tangani kesalahan validasi atau file agar user bisa lanjut memilih menu
                print(f"Gagal: {kesalahan}")
            except (EOFError, KeyboardInterrupt):
                print("\nAplikasi ditutup.")
                return

