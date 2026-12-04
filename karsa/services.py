"""Logika produk yang tidak bergantung pada tampilan terminal."""

from .models import Produk
from .storage import PenyimpananCSV
from .validasi import batas_harga, harga_valid, teks_wajib


class PengelolaProduk:
    """Menyediakan CRUD, Linear Search, filter, Insertion Sort, dan ringkasan."""

    def __init__(self, penyimpanan=None):
        """Memuat data; kesalahan file diteruskan agar CLI dapat menjelaskannya."""
        self.penyimpanan = penyimpanan or PenyimpananCSV()
        self.produk = self.penyimpanan.baca_produk()
        self.kategori = self.penyimpanan.baca_kategori()
        self.nomor_terakhir = self.penyimpanan.baca_nomor(self.produk)

    def _data_valid(self, nama, pemilik, kategori, harga, deskripsi, kontak):
        """Memeriksa seluruh kolom sebelum perubahan disimpan."""
        nama = teks_wajib(nama, "Nama produk")
        pemilik = teks_wajib(pemilik, "Nama pemilik")
        kategori = teks_wajib(kategori, "Kategori")
        kategori_ada = None
        for pilihan in self.kategori:
            if pilihan.casefold() == kategori.casefold():
                kategori_ada = pilihan
                break
        if kategori_ada is None:
            raise ValueError("Kategori belum tersedia. Tambahkan kategori lebih dahulu.")
        deskripsi = teks_wajib(deskripsi, "Deskripsi")
        kontak = teks_wajib(kontak, "Kontak")
        return nama, pemilik, kategori_ada, harga_valid(harga), deskripsi, kontak

    def daftar_produk(self):
        """Mengembalikan salinan daftar agar pemanggil tidak mengubah urutannya."""
        return self.produk.copy()

    def lihat_produk(self, id_produk):
        """Mencari satu ID dengan pemeriksaan berurutan (Linear Search)."""
        for item in self.produk:
            if item.id.casefold() == str(id_produk).strip().casefold():
                return item
        return None

    def tambah_produk(self, nama, pemilik, kategori, harga, deskripsi, kontak):
        """Membuat ID baru, menyimpan nomor, lalu menyimpan produk."""
        data = self._data_valid(nama, pemilik, kategori, harga, deskripsi, kontak)
        nomor = self.nomor_terakhir + 1
        item = Produk(f"P{nomor:03d}", *data)
        # Simpan ke file lebih dulu sebelum mengubah state di memori agar tetap sinkron
        self.penyimpanan.simpan_nomor(nomor)
        self.nomor_terakhir = nomor
        self.penyimpanan.simpan_produk(self.produk + [item])
        self.produk.append(item)
        return item

    def edit_produk(self, id_produk, **perubahan):
        """Mengganti kolom yang diberikan; nilai None/kosong mempertahankan data lama."""
        item = self.lihat_produk(id_produk)
        if item is None:
            raise ValueError("ID produk tidak ditemukan.")
        nama = perubahan.get("nama") or item.nama
        pemilik = perubahan.get("pemilik") or item.pemilik
        kategori = perubahan.get("kategori") or item.kategori
        harga = perubahan.get("harga")
        if harga is None or harga == "":
            harga = item.harga
        deskripsi = perubahan.get("deskripsi") or item.deskripsi
        kontak = perubahan.get("kontak") or item.kontak
        nilai_valid = self._data_valid(nama, pemilik, kategori, harga, deskripsi, kontak)
        baru = Produk(item.id, *nilai_valid)
        daftar_baru = []
        for produk in self.produk:
            daftar_baru.append(baru if produk.id == item.id else produk)
        self.penyimpanan.simpan_produk(daftar_baru)
        self.produk = daftar_baru
        return baru

    def hapus_produk(self, id_produk):
        """Menghapus satu ID setelah daftar baru berhasil disimpan."""
        item = self.lihat_produk(id_produk)
        if item is None:
            raise ValueError("ID produk tidak ditemukan.")
        daftar_baru = []
        for produk in self.produk:
            if produk.id != item.id:
                daftar_baru.append(produk)
        self.penyimpanan.simpan_produk(daftar_baru)
        self.produk = daftar_baru
        return item

    def tambah_kategori(self, nama):
        """Menambah kategori setelah memastikan namanya belum dipakai."""
        nama = teks_wajib(nama, "Kategori")
        for kategori in self.kategori:
            if kategori.casefold() == nama.casefold():
                raise ValueError("Kategori sudah tersedia.")
        daftar_baru = self.kategori + [nama]
        self.penyimpanan.simpan_kategori(daftar_baru)
        self.kategori = daftar_baru
        return nama

    def cari_produk(self, kata):
        """Linear Search: memeriksa ID, nama, dan pemilik satu per satu."""
        kata = teks_wajib(kata, "Kata pencarian").casefold()
        hasil = []
        # Telusuri setiap produk secara berurutan tanpa membedakan huruf besar/kecil
        for item in self.produk:
            if (kata in item.id.casefold() or kata in item.nama.casefold()
                    or kata in item.pemilik.casefold()):
                hasil.append(item)
        return hasil

    def filter_produk(self, **kwargs):
        """Menyaring dengan **kwargs: kategori, harga_minimum, harga_maksimum."""
        kategori = kwargs.get("kategori")
        minimum = batas_harga(kwargs.get("harga_minimum"), "Harga minimum")
        maksimum = batas_harga(kwargs.get("harga_maksimum"), "Harga maksimum")
        if minimum is not None and maksimum is not None and minimum > maksimum:
            raise ValueError("Harga minimum tidak boleh melebihi maksimum.")
        if kategori:
            kategori = teks_wajib(kategori, "Kategori")
            ditemukan = False
            for pilihan in self.kategori:
                if pilihan.casefold() == kategori.casefold():
                    ditemukan = True
            if not ditemukan:
                raise ValueError("Kategori tidak ditemukan.")
        hasil = []
        for item in self.produk:
            if kategori and item.kategori.casefold() != kategori.casefold():
                continue
            if minimum is not None and item.harga < minimum:
                continue
            if maksimum is not None and item.harga > maksimum:
                continue
            hasil.append(item)
        return hasil

    def urutkan_produk(self, berdasarkan="nama", arah="naik"):
        """Insertion Sort pada salinan daftar, memakai lambda untuk key."""
        if berdasarkan not in ("nama", "harga") or arah not in ("naik", "turun"):
            raise ValueError("Pilihan pengurutan tidak valid.")
        # Pilih kunci pembanding secara dinamis memakai fungsi lambda
        if berdasarkan == "nama":
            key = lambda item: item.nama.casefold()
        else:
            key = lambda item: item.harga
        # Salin daftar agar pengurutan tidak mengubah urutan asli di memori
        hasil = self.produk.copy()
        for indeks in range(1, len(hasil)):
            saat_ini = hasil[indeks]
            posisi = indeks - 1
            # Geser elemen di sebelah kiri ke kanan selama belum sesuai arah urutan
            while posisi >= 0:
                if arah == "naik" and key(hasil[posisi]) <= key(saat_ini):
                    break
                if arah == "turun" and key(hasil[posisi]) >= key(saat_ini):
                    break
                hasil[posisi + 1] = hasil[posisi]
                posisi -= 1
            # Sisipkan elemen saat ini pada posisi yang tepat
            hasil[posisi + 1] = saat_ini
        return hasil

    def jumlah_per_kategori(self, *nama_kategori):
        """Menjumlahkan produk dari beberapa kategori melalui *args."""
        if not nama_kategori:
            return len(self.produk)
        jumlah = 0
        for item in self.produk:
            for nama in nama_kategori:
                if item.kategori.casefold() == nama.casefold():
                    jumlah += 1
                    break
        return jumlah
