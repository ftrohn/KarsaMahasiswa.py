"""Model sederhana untuk menyimpan satu produk usaha mahasiswa."""


class Produk:
    """Mewakili satu produk yang disimpan di file CSV."""

    def __init__(self, id, nama, pemilik, kategori, harga, deskripsi, kontak):
        """Menyimpan seluruh informasi satu produk sebagai atribut objek."""
        # Atribut ini sekaligus memetakan nama kolom pada data/produk.csv
        self.id = id
        self.nama = nama
        self.pemilik = pemilik
        self.kategori = kategori
        self.harga = harga
        self.deskripsi = deskripsi
        self.kontak = kontak
