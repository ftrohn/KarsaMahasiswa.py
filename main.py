"""Titik masuk Karsa Mahasiswa: GUI atau terminal dengan --cli."""
import sys


def main():
    """Memilih antarmuka dari argumen program."""
    if "--cli" in sys.argv:
        from karsa.cli import KarsaMahasiswaCLI
        KarsaMahasiswaCLI().jalankan()
    else:
        from karsa.gui import jalankan_gui
        jalankan_gui()


if __name__ == "__main__":
    main()
