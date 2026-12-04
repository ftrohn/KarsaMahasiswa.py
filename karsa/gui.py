"""GUI sederhana berbasis Tkinter. Semua pengolahan data tetap berada di services.py."""
import tkinter as tk  # Library standar Python untuk membangun antarmuka grafis (GUI)
from tkinter import ttk, messagebox, simpledialog  # Komponen tema modern, popup pesan, dan dialog input
from .services import PengelolaProduk
from .storage import KesalahanData


class KarsaMahasiswaGUI:
    """Mengatur tampilan dan menghubungkan tombol dengan pengelola produk."""

    def __init__(self, root):
        """Menyusun judul, filter, tabel, dan tombol tindakan."""
        self.root = root
        self.pengelola = PengelolaProduk()
        root.title("Karsa Mahasiswa")
        root.geometry("1100x720")
        root.minsize(980, 600)
        gaya = ttk.Style(root)
        gaya.theme_use("clam")
        gaya.configure("TFrame", background="#f3f6fa")
        gaya.configure("TLabel", background="#f3f6fa", font=("Segoe UI", 10))
        gaya.configure("TButton", font=("Segoe UI", 10), padding=9)
        gaya.configure("Accent.TButton", background="#17786b", foreground="white")
        gaya.map("Accent.TButton", background=[("active", "#115e54")])
        gaya.configure("Treeview", font=("Segoe UI", 10), rowheight=36)
        gaya.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), padding=10)
        gaya.map("Treeview", background=[("selected", "#17786b")], foreground=[("selected", "white")])
        area = ttk.Frame(root, padding=24)
        area.pack(fill="both", expand=True)
        ttk.Label(area, text="KARSA MAHASISWA", foreground="#17786b", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(area, text="Ruang karya, ide, dan usaha.", font=("Segoe UI", 25, "bold")).pack(anchor="w", pady=8)
        ttk.Label(area, text="Katalog produk dan jasa kreatif mahasiswa", foreground="#607080").pack(anchor="w")
        alat = ttk.Frame(area)
        alat.pack(fill="x", pady=18)
        ttk.Button(alat, text="+ Tambah produk", style="Accent.TButton", command=self.form_produk).pack(side="left")
        ttk.Button(alat, text="Tambah kategori", command=self.tambah_kategori).pack(side="left", padx=8)
        self.ringkasan = ttk.Label(alat)
        self.ringkasan.pack(side="right")

        cari_area = ttk.Frame(area)
        cari_area.pack(fill="x", pady=5)
        ttk.Label(cari_area, text="Cari nama, pemilik, atau ID").pack(side="left")
        self.cari = tk.StringVar()
        entri = ttk.Entry(cari_area, textvariable=self.cari)
        entri.pack(side="left", fill="x", expand=True, padx=10)
        entri.bind("<Return>", lambda event: self.tampilkan())
        ttk.Button(cari_area, text="Terapkan", command=self.tampilkan).pack(side="left")
        ttk.Button(cari_area, text="Reset", command=self.reset).pack(side="left", padx=(8, 0))
        filter_area = ttk.Frame(area)
        filter_area.pack(fill="x", pady=(5, 16))
        self.kategori = ttk.Combobox(filter_area, state="readonly", width=21)
        self.kategori.pack(side="left")
        self.minimum = tk.StringVar()
        self.maksimum = tk.StringVar()
        for label, variabel in (("Harga min", self.minimum), ("Harga maks", self.maksimum)):
            ttk.Label(filter_area, text=label).pack(side="left", padx=(12, 5))
            ttk.Entry(filter_area, textvariable=variabel, width=11).pack(side="left")
        self.urutan = ttk.Combobox(filter_area, state="readonly", width=18, values=["Nama A - Z", "Nama Z - A", "Harga termurah", "Harga termahal"])
        self.urutan.current(0)
        self.urutan.pack(side="right")
        self.urutan.bind("<<ComboboxSelected>>", lambda event: self.tampilkan())
        bingkai = ttk.Frame(area)
        bingkai.pack(fill="both", expand=True)
        self.tabel = ttk.Treeview(bingkai, columns=("id", "nama", "pemilik", "kategori", "harga"), show="headings", selectmode="browse")
        for nama, judul, lebar in (("id", "ID", 80), ("nama", "Produk / Jasa", 260), ("pemilik", "Pemilik", 180), ("kategori", "Kategori", 180), ("harga", "Harga", 140)):
            self.tabel.heading(nama, text=judul)
            self.tabel.column(nama, width=lebar, minwidth=60, anchor="w")
        scroll = ttk.Scrollbar(bingkai, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tabel.pack(fill="both", expand=True)
        self.tabel.tag_configure("selang", background="#edf5f3")
        self.tabel.bind("<Double-1>", lambda event: self.detail())
        bawah = ttk.Frame(area)
        bawah.pack(fill="x", pady=14)
        for label, perintah in (("Lihat detail", self.detail), ("Edit produk", self.edit), ("Hapus produk", self.hapus)):
            ttk.Button(bawah, text=label, command=perintah).pack(side="left", padx=(0, 8))
        self.status = ttk.Label(area, foreground="#607080")
        self.status.pack(anchor="w")
        self.perbarui_kategori()
        self.tampilkan()

    def perbarui_kategori(self):
        """Memperbarui pilihan kategori dari data terbaru."""
        self.kategori["values"] = ["Semua kategori"] + self.pengelola.kategori
        self.kategori.current(0)

    def tampilkan(self):
        """Memakai hasil filter, Linear Search, dan Insertion Sort dari service."""
        try:
            # Ambil pilihan kategori; "Semua kategori" diterjemahkan menjadi string kosong
            kategori = self.kategori.get()
            if kategori == "Semua kategori":
                kategori = ""
            # 1. Saring produk menggunakan **kwargs pada filter_produk()
            hasil_filter = self.pengelola.filter_produk(kategori=kategori, harga_minimum=self.minimum.get(), harga_maksimum=self.maksimum.get())
            # 2. Cari kata kunci memakai Linear Search jika kotak pencarian terisi
            hasil_cari = self.pengelola.daftar_produk()
            if self.cari.get().strip():
                hasil_cari = self.pengelola.cari_produk(self.cari.get())
            # 3. Urutkan seluruh data menggunakan Insertion Sort (berdasarkan nama atau harga)
            pilihan = self.urutan.current()
            atribut = "nama" if pilihan < 2 else "harga"
            arah = "naik" if pilihan in (0, 2) else "turun"
            daftar = self.pengelola.urutkan_produk(atribut, arah)
        except ValueError as error:
            # Tangkap kesalahan batas harga/input pencarian agar UI tidak crash
            messagebox.showerror("Input belum sesuai", str(error), parent=self.root)
            return
        # Bersihkan baris lama pada tabel Treeview sebelum mengisi data hasil olahan terbaru
        for baris in self.tabel.get_children():
            self.tabel.delete(baris)
        jumlah = 0
        for produk in daftar:
            if produk in hasil_filter and produk in hasil_cari:
                harga = f"Rp{produk.harga:,}".replace(",", ".")
                tag = "selang" if jumlah % 2 == 0 else ""
                self.tabel.insert("", "end", iid=produk.id, values=(produk.id, produk.nama, produk.pemilik, produk.kategori, harga), tags=(tag,))
                jumlah += 1
        # Gunakan jumlah_per_kategori(*args) untuk menghitung total produk dan jumlah pada kategori aktif
        total_produk = self.pengelola.jumlah_per_kategori()
        if kategori:
            jumlah_kat = self.pengelola.jumlah_per_kategori(kategori)
            self.ringkasan.config(text=f"{jumlah_kat} produk di {kategori} (Total: {total_produk})")
        else:
            self.ringkasan.config(text=f"{total_produk} produk / {len(self.pengelola.kategori)} kategori")
        pesan = f"Menampilkan {jumlah} produk. Pilih baris untuk melihat atau mengubah produk."
        if jumlah == 0:
            pesan = "Belum ada produk yang cocok. Tambahkan produk atau ubah pencarian."
        self.status.config(text=pesan)

    def reset(self):
        """Mengosongkan pencarian dan filter."""
        self.cari.set("")
        self.minimum.set("")
        self.maksimum.set("")
        self.kategori.current(0)
        self.urutan.current(0)
        self.tampilkan()

    def pilihan_produk(self):
        """Mengambil produk berdasarkan baris terpilih."""
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showinfo("Pilih produk", "Klik satu baris produk terlebih dahulu.", parent=self.root)
            return None
        return self.pengelola.lihat_produk(pilihan[0])

    def edit(self):
        """Membuka form yang berisi data produk lama."""
        produk = self.pilihan_produk()
        if produk:
            self.form_produk(produk)

    def form_produk(self, produk=None):
        """Menyusun form tambah dan edit dengan widget yang sama."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit produk" if produk else "Tambah produk")
        dialog.geometry("540x700")
        dialog.transient(self.root)
        dialog.grab_set()
        area = ttk.Frame(dialog, padding=24)
        area.pack(fill="both", expand=True)
        ttk.Label(area, text="Edit produk" if produk else "Produk baru", font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(0, 8))
        ttk.Label(area, text="Harga tanpa titik/koma. Saat edit, input kosong = nilai lama.").pack(anchor="w", pady=(0, 10))
        isian = {}
        for nama, label in (("nama", "Nama produk / jasa"), ("pemilik", "Nama pemilik"), ("kategori", "Kategori"), ("harga", "Harga (Rp)"), ("kontak", "WhatsApp / Instagram")):
            ttk.Label(area, text=label).pack(anchor="w", pady=(6, 3))
            if nama == "kategori":
                widget = ttk.Combobox(area, values=self.pengelola.kategori, state="readonly")
                widget.set(produk.kategori if produk else self.pengelola.kategori[0])
            else:
                widget = ttk.Entry(area)
                if produk:
                    widget.insert(0, str(getattr(produk, nama)))
            widget.pack(fill="x")
            isian[nama] = widget
        ttk.Label(area, text="Deskripsi").pack(anchor="w", pady=(10, 3))
        deskripsi = tk.Text(area, height=4, font=("Segoe UI", 10), wrap="word", relief="solid", borderwidth=1)
        deskripsi.pack(fill="x")
        if produk:
            deskripsi.insert("1.0", produk.deskripsi)

        def simpan():
            """Menyimpan melalui service dan menampilkan kesalahan jika gagal."""
            data = {}
            for nama, widget in isian.items():
                data[nama] = widget.get().strip()
            data["deskripsi"] = deskripsi.get("1.0", "end").strip()
            try:
                # Kirim pasangan field sebagai keyword arguments (**data)
                if produk:
                    self.pengelola.edit_produk(produk.id, **data)
                else:
                    self.pengelola.tambah_produk(**data)
            except (ValueError, OSError) as error:
                messagebox.showerror("Belum tersimpan", str(error), parent=dialog)
                return
            dialog.destroy()
            self.reset()
            self.status.config(text="Produk berhasil disimpan.")

        ttk.Button(area, text="Simpan produk", style="Accent.TButton", command=simpan).pack(fill="x", pady=(18, 6))
        ttk.Button(area, text="Batal", command=dialog.destroy).pack(fill="x")
        isian["nama"].focus_set()

    def detail(self):
        """Menampilkan informasi lengkap produk."""
        produk = self.pilihan_produk()
        if produk:
            harga = f"Rp{produk.harga:,}".replace(",", ".")
            teks = f"{produk.nama}\n\nID: {produk.id}\nPemilik: {produk.pemilik}\nKategori: {produk.kategori}\nHarga: {harga}\nKontak: {produk.kontak}\n\n{produk.deskripsi}"
            messagebox.showinfo("Detail produk", teks, parent=self.root)

    def hapus(self):
        """Meminta konfirmasi sebelum menghapus produk."""
        produk = self.pilihan_produk()
        if produk and messagebox.askyesno("Hapus produk", f"Hapus {produk.nama} ({produk.id})?", parent=self.root):
            try:
                self.pengelola.hapus_produk(produk.id)
            except (ValueError, OSError) as error:
                messagebox.showerror("Gagal menghapus", str(error), parent=self.root)
                return
            self.tampilkan()
            self.status.config(text="Produk berhasil dihapus.")

    def tambah_kategori(self):
        """Meminta nama dan menyimpan kategori baru."""
        nama = simpledialog.askstring("Kategori baru", "Nama kategori:", parent=self.root)
        if nama is None:
            return
        try:
            self.pengelola.tambah_kategori(nama)
        except (ValueError, OSError) as error:
            messagebox.showerror("Belum tersimpan", str(error), parent=self.root)
            return
        self.perbarui_kategori()
        self.tampilkan()


def jalankan_gui():
    """Membuka GUI dan menangani kegagalan pembacaan data awal."""
    root = tk.Tk()
    root.withdraw()  # Sembunyikan jendela utama dulu sebelum data CSV selesai dimuat
    try:
        KarsaMahasiswaGUI(root)
    except (KesalahanData, OSError) as error:
        # Jika CSV awal rusak/gagal dibaca, tampilkan error lalu tutup tanpa menimpa file
        messagebox.showerror("Data tidak dapat dibuka", str(error), parent=root)
        root.destroy()
        return
    root.deiconify()  # Tampilkan jendela setelah seluruh komponen siap
    root.mainloop()
