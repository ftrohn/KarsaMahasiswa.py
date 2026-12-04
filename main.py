"""Titik masuk Karsa Mahasiswa: GUI atau terminal dengan --cli."""
import sys  # Library standar untuk membaca argumen baris perintah (sys.argv)


def main():
    """Memilih antarmuka dari argumen program."""
    # Jalankan mode terminal jika --cli diberikan; jika tidak, buka GUI Tkinter
    if "--cli" in sys.argv:
        from karsa.cli import KarsaMahasiswaCLI
        KarsaMahasiswaCLI().jalankan()
    else:
        from karsa.gui import jalankan_gui
        jalankan_gui()


if __name__ == "__main__":
    main()
