"""Fungsi validasi yang dapat dipakai oleh CLI maupun antarmuka lain."""


def teks_wajib(nilai, label):
    """Memastikan teks terisi; raise ValueError bila kosong."""
    hasil = str(nilai).strip()
    if not hasil:
        # Tolak input kosong atau hanya berisi spasi
        raise ValueError(f"{label} tidak boleh kosong.")
    return hasil


def harga_valid(nilai):
    """Mengubah harga menjadi bilangan bulat rupiah yang tidak negatif."""
    if isinstance(nilai, bool):
        raise ValueError("Harga harus bilangan bulat nonnegatif.")
    teks = str(nilai).strip()
    # isdecimal() hanya menerima digit 0-9 sehingga tanda minus, desimal, dan huruf ditolak
    if not teks.isdecimal():
        raise ValueError("Harga harus bilangan bulat nonnegatif.")
    return int(teks)


def batas_harga(nilai, label):
    """Memvalidasi batas harga opsional untuk filter produk."""
    if nilai is None or nilai == "":
        return None
    try:
        return harga_valid(nilai)
    except ValueError as kesalahan:
        raise ValueError(f"{label}: {kesalahan}") from kesalahan
