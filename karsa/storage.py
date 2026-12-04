"""Membaca dan menulis CSV UTF-8; tidak menimpa file yang rusak."""

import csv  # Library standar Python untuk membaca/menulis format CSV dengan DictReader dan DictWriter
import os  # Library standar untuk operasi sistem file seperti os.replace()
from pathlib import Path  # Library standar untuk menyusun path direktori dan file secara portabel

from .models import Produk
from .validasi import harga_valid, teks_wajib


AKAR_PROYEK = Path(__file__).resolve().parent.parent
KATEGORI_AWAL = ["Jasa Desain", "Makanan/Minuman", "Kerajinan", "Lainnya"]
KOLOM_PRODUK = ["id", "nama", "pemilik", "kategori", "harga", "deskripsi", "kontak"]


class KesalahanData(Exception):
    """Menandai CSV yang ada tetapi isi atau susunannya rusak."""


class PenyimpananCSV:
    """Mengelola produk, kategori, dan nomor ID terakhir di folder data."""

    def __init__(self, folder_data=None):
        """Memilih folder relatif terhadap proyek, kecuali folder uji diberikan."""
        self.folder = Path(folder_data) if folder_data is not None else AKAR_PROYEK / "data"
        self.produk_path = self.folder / "produk.csv"
        self.kategori_path = self.folder / "kategori.csv"
        self.nomor_path = self.folder / "nomor_id.csv"

    def _baca(self, path, kolom):
        """Membaca csv.DictReader; file yang belum ada menghasilkan None."""
        try:
            # Buka file mode baca ('r') menggunakan context manager with open() agar otomatis tertutup
            with open(path, "r", encoding="utf-8", newline="") as berkas:
                pembaca = csv.DictReader(berkas, strict=True)
                if pembaca.fieldnames != kolom:
                    raise KesalahanData(f"Format kolom {path.name} tidak sesuai.")
                baris = list(pembaca)
                # None muncul di key/value jika jumlah kolom pada baris tidak cocok dengan header
                if any(None in item or None in item.values() for item in baris):
                    raise KesalahanData(f"Jumlah kolom {path.name} tidak sesuai.")
                return baris
        except FileNotFoundError:
            # File yang belum dibuat bukan error; pemanggil akan menganggap data masih kosong
            return None
        except (csv.Error, UnicodeError) as kesalahan:
            raise KesalahanData(f"File {path.name} rusak: {kesalahan}") from kesalahan
        except OSError as kesalahan:
            raise OSError(f"Gagal membaca {path.name}: {kesalahan}") from kesalahan

    def _tulis(self, path, kolom, baris):
        """Menulis CSV sementara, lalu mengganti file lama setelah berhasil."""
        sementara = path.with_name(path.name + ".tmp")
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            # Tulis ke file sementara mode tulis ('w') dahulu agar file asli aman bila proses gagal
            with open(sementara, "w", encoding="utf-8", newline="") as berkas:
                penulis = csv.DictWriter(berkas, fieldnames=kolom)
                penulis.writeheader()
                penulis.writerows(baris)
            # Ganti file tujuan secara atomik setelah seluruh penulisan selesai
            os.replace(sementara, path)
        except (OSError, csv.Error, UnicodeError, ValueError) as kesalahan:
            raise OSError(f"Gagal menyimpan {path.name}: {kesalahan}") from kesalahan

    def baca_produk(self):
        """Memuat dan memeriksa produk; file belum ada berarti daftar kosong."""
        baris = self._baca(self.produk_path, KOLOM_PRODUK)
        if baris is None:
            return []
        produk = []
        id_terlihat = set()
        try:
            for item in baris:
                nomor = item["id"]
                if not (nomor.startswith("P") and nomor[1:].isdigit() and int(nomor[1:]) > 0):
                    raise ValueError("ID tidak valid")
                if nomor in id_terlihat:
                    raise ValueError("ID duplikat")
                id_terlihat.add(nomor)
                produk.append(Produk(nomor, teks_wajib(item["nama"], "Nama"),
                                     teks_wajib(item["pemilik"], "Pemilik"),
                                     teks_wajib(item["kategori"], "Kategori"),
                                     harga_valid(item["harga"]),
                                     teks_wajib(item["deskripsi"], "Deskripsi"),
                                     teks_wajib(item["kontak"], "Kontak")))
        except ValueError as kesalahan:
            raise KesalahanData(f"Isi produk.csv rusak: {kesalahan}") from kesalahan
        return produk

    def simpan_produk(self, produk):
        """Menyimpan seluruh produk setelah operasi berhasil divalidasi."""
        self._tulis(self.produk_path, KOLOM_PRODUK,
                    [vars(item) for item in produk])

    def baca_kategori(self):
        """Memuat kategori awal bila file kategori belum tersedia."""
        baris = self._baca(self.kategori_path, ["kategori"])
        if baris is None:
            return KATEGORI_AWAL.copy()
        hasil = []
        try:
            for item in baris:
                kategori = teks_wajib(item["kategori"], "Kategori")
                for nama_lama in hasil:
                    if kategori.casefold() == nama_lama.casefold():
                        raise ValueError("kategori duplikat")
                hasil.append(kategori)
            if not hasil:
                raise ValueError("daftar kategori kosong")
        except ValueError as kesalahan:
            raise KesalahanData(f"Isi kategori.csv rusak: {kesalahan}") from kesalahan
        return hasil

    def simpan_kategori(self, kategori):
        """Menyimpan daftar kategori ke CSV."""
        self._tulis(self.kategori_path, ["kategori"],
                    [{"kategori": nama} for nama in kategori])

    def baca_nomor(self, produk):
        """Memulihkan nomor terakhir dan memeriksa kesesuaiannya dengan produk."""
        baris = self._baca(self.nomor_path, ["nomor_terakhir"])
        terbesar = 0
        for item in produk:
            angka = int(item.id[1:])
            if angka > terbesar:
                terbesar = angka
        if baris is None:
            return terbesar
        try:
            if len(baris) != 1 or not baris[0]["nomor_terakhir"].isdecimal():
                raise ValueError("nomor terakhir tidak valid")
            nomor = int(baris[0]["nomor_terakhir"])
            if nomor < terbesar:
                raise ValueError("nomor terakhir lebih kecil dari ID produk")
        except ValueError as kesalahan:
            raise KesalahanData(f"Isi nomor_id.csv rusak: {kesalahan}") from kesalahan
        return nomor

    def simpan_nomor(self, nomor):
        """Menyimpan nomor ID lebih dahulu supaya ID gagal tidak dipakai ulang."""
        self._tulis(self.nomor_path, ["nomor_terakhir"],
                    [{"nomor_terakhir": nomor}])
