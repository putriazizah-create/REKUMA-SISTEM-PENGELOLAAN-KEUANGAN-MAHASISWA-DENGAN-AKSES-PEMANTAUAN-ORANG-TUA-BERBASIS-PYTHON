# ==========================================================
# REKUMA
# Aplikasi Pencatatan dan Pemantauan Keuangan Keluarga
#
# Role:
# 1. Anak  : mengelola catatan dan budget miliknya.
# 2. Ortu  : memantau keuangan anak yang terhubung.
#
# File CSV:
# akun.csv      : data akun
# transaksi.csv : data pemasukan dan pengeluaran
# budgeting.csv : data batas anggaran bulanan
# ==========================================================

import csv
import os
from datetime import datetime
import pandas as pd
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console()


# ==========================================================
# 1. KONSTANTA DAN HEADER CSV
# ==========================================================

FILE_AKUN = "akun.csv"
FILE_TRANSAKSI = "transaksi.csv"
FILE_BUDGET = "budgeting.csv"

HEADER_AKUN = [
    "id_akun", "nama", "username", "password", "role", "id_anak"
]

# Kategori dan keterangan disimpan pada kolom yang berbeda.
HEADER_TRANSAKSI = [
    "id_transaksi", "id_akun", "tanggal", "keterangan",
    "jenis", "kategori", "nominal"
]

HEADER_BUDGET = [
    "id_budget", "id_akun", "bulan", "nominal_batas", "deskripsi"
]


# ==========================================================
# 2. FUNGSI UMUM FILE HANDLING
# Setiap fungsi membuka file hanya saat dibutuhkan.
# with open akan menutup file secara otomatis.
# ==========================================================

def siapkan_file(nama_file, header):
    """Membuat file CSV beserta header jika file belum tersedia."""
    try:
        with open(nama_file, "r", newline="", encoding="utf-8") as file:
            isi = file.read()

        if isi.strip() == "":
            with open(nama_file, "w", newline="", encoding="utf-8") as file:
                tulis = csv.writer(file)
                tulis.writerow(header)

    except FileNotFoundError:
        with open(nama_file, "w", newline="", encoding="utf-8") as file:
            tulis = csv.writer(file)
            tulis.writerow(header)


def baca_csv(nama_file):
    """Membaca isi CSV dan mengembalikannya sebagai list."""
    with open(nama_file, "r", newline="", encoding="utf-8") as file:
        pembaca = csv.reader(file)
        semua_baris = list(pembaca)

    if len(semua_baris) <= 1:
        return []

    return [baris for baris in semua_baris[1:] if baris]


def simpan_csv(nama_file, header, data):
    """Menyimpan data terbaru ke file CSV."""
    with open(nama_file, "w", newline="", encoding="utf-8") as file:
        penulis = csv.writer(file)
        penulis.writerow(header)
        penulis.writerows(data)


def baca_akun():
    siapkan_file(FILE_AKUN, HEADER_AKUN)
    return baca_csv(FILE_AKUN)


def baca_transaksi():
    siapkan_file(FILE_TRANSAKSI, HEADER_TRANSAKSI)
    return baca_csv(FILE_TRANSAKSI)


def baca_budget():
    siapkan_file(FILE_BUDGET, HEADER_BUDGET)
    return baca_csv(FILE_BUDGET)


def cari_id_baru(data):
    """Menghasilkan ID baru berdasarkan ID terbesar."""
    terbesar = 0

    for baris in data:
        if baris[0].isdigit():
            terbesar = max(terbesar, int(baris[0]))

    return str(terbesar + 1)


# ==========================================================
# 3. FUNGSI VALIDASI DAN TAMPILAN
# ==========================================================

def bersihkan_layar():
    os.system("cls" if os.name == "nt" else "clear")


def tampilkan_judul(judul, deskripsi=None):
    """Menampilkan judul fitur menggunakan panel Rich."""
    isi = Text(judul.upper(), style="bold cyan", justify="center")

    if deskripsi:
        isi.append("\n" + deskripsi, style="white")

    panel = Panel(
        isi,
        border_style="bright_blue",
        padding=(1, 3),
        expand=True
    )

    console.print(panel)


def jeda():
    input("\nTekan Enter untuk kembali...")


def cek_tanggal(tanggal):
    try:
        datetime.strptime(tanggal, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def cek_bulan(bulan):
    try:
        datetime.strptime(bulan, "%Y-%m")
        return True
    except ValueError:
        return False


def input_nominal(pesan):
    """Memastikan nominal berupa bilangan bulat positif."""
    nilai = input(pesan).strip()

    if not nilai.isdigit() or int(nilai) <= 0:
        print("Nominal harus berupa angka lebih dari 0.")
        return None

    return int(nilai)


def rupiah(nilai):
    """Mengubah angka menjadi format Rupiah."""
    return "Rp" + f"{int(nilai):,}".replace(",", ".")


def tampilkan_tabel(data, kolom):
    """Menggabungkan pandas dan Rich untuk menampilkan tabel."""
    if not data:
        console.print("[yellow]Data belum tersedia.[/yellow]")
        return

    dataframe = pd.DataFrame(data, columns=kolom)

    tabel = Table(
        title="DATA REKUMA",
        title_style="bold cyan",
        header_style="bold white",
        border_style="bright_blue",
        show_lines=True
    )

    for nama_kolom in dataframe.columns:
        tabel.add_column(str(nama_kolom), justify="center")

    for baris in dataframe.itertuples(index=False, name=None):
        tabel.add_row(*[str(nilai) for nilai in baris])

    console.print(tabel)


def tampilkan_transaksi_per_kategori(data):
    """Menampilkan transaksi berdasarkan kategori menggunakan Rich."""
    if not data:
        console.print("[yellow]Belum ada transaksi.[/yellow]")
        return

    dataframe = pd.DataFrame(data, columns=HEADER_TRANSAKSI)
    dataframe["nominal"] = dataframe["nominal"].astype(int)
    dataframe = dataframe.sort_values(
        by="tanggal",
        ascending=False
    )

    # Mengelompokkan transaksi berdasarkan kategori.
    for kategori, kelompok in dataframe.groupby("kategori", sort=True):
        tabel = Table(
            title=f"KATEGORI: {kategori.upper()}",
            title_style="bold cyan",
            header_style="bold white",
            border_style="bright_blue",
            show_lines=True
        )

        tabel.add_column("Tanggal", justify="center")
        tabel.add_column("Jenis", justify="center")
        tabel.add_column("Keterangan")
        tabel.add_column("Nominal", justify="right")

        for _, baris in kelompok.iterrows():
            tabel.add_row(
                str(baris["tanggal"]),
                str(baris["jenis"]),
                str(baris["keterangan"]),
                rupiah(baris["nominal"])
            )

        console.print(tabel)


def tampilkan_ringkasan(total_masuk, total_keluar):
    saldo = total_masuk - total_keluar
    print("\nTotal pemasukan  :", rupiah(total_masuk))
    print("Total pengeluaran:", rupiah(total_keluar))
    print("Saldo akhir      :", rupiah(saldo))


# ==========================================================
# 4. LOGIN, REGISTER, DAN PROFIL
# ==========================================================

def login():
    """Fitur login pengguna."""
    bersihkan_layar()
    tampilkan_judul("Login REKUMA")

    username = input("Username: ").strip()
    password = input("Password: ").strip()

    akun = baca_akun()

    for data in akun:
        if data[2] == username and data[3] == password:
            sesi = {
                "id": data[0],
                "nama": data[1],
                "username": data[2],
                "role": data[4],
                "id_anak": data[5],
                "id_data": data[0]
            }

            if sesi["role"] == "ortu":
                anak = cari_akun_berdasarkan_id(sesi["id_anak"])
                if anak is None:
                    print("Akun anak yang dipantau tidak ditemukan.")
                    jeda()
                    return None
                sesi["nama_anak"] = anak[1]
                sesi["id_data"] = anak[0]
            else:
                sesi["nama_anak"] = sesi["nama"]

            print("Login berhasil. Selamat datang,", sesi["nama"])
            jeda()
            return sesi

    print("Username atau password salah.")
    jeda()
    return None


def cari_akun_berdasarkan_id(id_akun):
    akun = baca_akun()

    for data in akun:
        if data[0] == id_akun:
            return data

    return None


def register():
    """Fitur pendaftaran akun anak atau orang tua."""
    bersihkan_layar()
    tampilkan_judul("Register")
    print("1. Anak")
    print("2. Orang tua")

    pilihan = input("Pilih jenis akun: ").strip()

    if pilihan not in ["1", "2"]:
        print("Pilihan tidak tersedia.")
        jeda()
        return

    nama = input("Nama lengkap: ").strip()
    username = input("Username: ").strip()
    password = input("Password (minimal 4 karakter): ").strip()

    akun = baca_akun()

    username_terpakai = any(a[2] == username for a in akun)

    id_anak = "-"
    anak_valid = True

    if pilihan == "2":
        username_anak = input("Username anak yang dipantau: ").strip()
        anak_valid = False

        for data in akun:
            if data[2] == username_anak and data[4] == "anak":
                anak_valid = True
                id_anak = data[0]
                break

    if not nama or not username or not password:
        print("Nama, username, dan password wajib diisi.")
    elif len(password) < 4:
        print("Password minimal 4 karakter.")
    elif username_terpakai:
        print("Username sudah digunakan. Silakan pilih username lain.")
    elif not anak_valid:
        print("Akun anak tidak ditemukan.")
    else:
        role = "anak" if pilihan == "1" else "ortu"
        akun.append([
            cari_id_baru(akun), nama, username, password, role, id_anak
        ])
        simpan_csv(FILE_AKUN, HEADER_AKUN, akun)
        print("Registrasi berhasil. Silakan login.")

    jeda()


def lihat_profil(sesi):
    """Menampilkan informasi profil akun yang sedang login."""
    bersihkan_layar()
    akun = cari_akun_berdasarkan_id(sesi["id"])

    if akun is None:
        print("Profil tidak ditemukan.")
    else:
        tampilkan_judul("Profil Saya")
        print("Nama     :", akun[1])
        print("Username :", akun[2])
        print("Role     :", akun[4].upper())
        if akun[4] == "ortu":
            print("Memantau :", sesi["nama_anak"])

    jeda()


def ubah_profil(sesi):
    """Mengubah nama, username, atau password."""
    bersihkan_layar()
    tampilkan_judul("Ubah Profil")
    print("Kosongkan input jika tidak ingin mengubah bagian tersebut.")

    akun = baca_akun()
    nama_baru = input("Nama baru: ").strip()
    username_baru = input("Username baru: ").strip()
    password_baru = input("Password baru (minimal 4 karakter): ").strip()

    for data in akun:
        if data[0] == sesi["id"]:
            berubah = False

            if nama_baru and nama_baru != data[1]:
                data[1] = nama_baru
                sesi["nama"] = nama_baru
                if sesi["role"] == "anak":
                    sesi["nama_anak"] = nama_baru
                berubah = True

            if username_baru and username_baru != data[2]:
                sudah_dipakai = any(
                    a[2] == username_baru and a[0] != sesi["id"]
                    for a in akun
                )

                if sudah_dipakai:
                    print("Username tersebut sudah digunakan.")
                else:
                    data[2] = username_baru
                    sesi["username"] = username_baru
                    berubah = True

            if password_baru:
                if len(password_baru) >= 4:
                    data[3] = password_baru
                    berubah = True
                else:
                    print("Password minimal 4 karakter. Password lama dipertahankan.")

            if berubah:
                simpan_csv(FILE_AKUN, HEADER_AKUN, akun)
                print("Profil berhasil diperbarui.")
            else:
                print("Tidak ada perubahan pada profil.")
            break

    jeda()


def menu_profil(sesi):
    """Submenu untuk pengelolaan profil."""
    while True:
        bersihkan_layar()
        print("========== MENU PROFIL ==========")
        print("1. Lihat profil")
        print("2. Ubah profil")
        print("0. Kembali")

        pilih = input("Pilih menu: ").strip()

        if pilih == "1":
            lihat_profil(sesi)
        elif pilih == "2":
            ubah_profil(sesi)
        elif pilih == "0":
            break
        else:
            print("Pilihan tidak tersedia.")
            jeda()


# ==========================================================
# 5. FITUR CATATAN KEUANGAN
# ==========================================================

def tambah_transaksi(sesi):
    """Menambahkan catatan pemasukan atau pengeluaran."""
    bersihkan_layar()
    tampilkan_judul("Tambah Catatan")

    tanggal = input("Tanggal (YYYY-MM-DD): ").strip()

    if not cek_tanggal(tanggal):
        print("Format tanggal tidak valid.")
        jeda()
        return

    print("1. Pemasukan")
    print("2. Pengeluaran")
    pilihan_jenis = input("Jenis transaksi: ").strip()

    if pilihan_jenis not in ["1", "2"]:
        print("Jenis transaksi tidak tersedia.")
        jeda()
        return

    jenis = "pemasukan" if pilihan_jenis == "1" else "pengeluaran"
    kategori = input("Kategori (contoh: uang makan): ").strip().lower()
    keterangan = input("Keterangan (contoh: beli cilok): ").strip()
    nominal = input_nominal("Nominal (angka saja): Rp")

    if not kategori or not keterangan:
        print("Kategori dan keterangan wajib diisi.")
    elif nominal is not None:
        transaksi = baca_transaksi()
        id_baru = cari_id_baru(transaksi)

        transaksi.append([
            id_baru, sesi["id"], tanggal, keterangan,
            jenis, kategori, str(nominal)
        ])

        simpan_csv(FILE_TRANSAKSI, HEADER_TRANSAKSI, transaksi)
        print("Catatan berhasil ditambahkan dengan ID", id_baru)

        if jenis == "pengeluaran":
            cek_status_budget(sesi["id"], tanggal[:7])

    jeda()


def lihat_histori(sesi):
    """Menampilkan seluruh transaksi milik anak."""
    bersihkan_layar()
    tampilkan_judul("Histori Keuangan")
    print("Pemilik catatan:", sesi["nama_anak"])

    transaksi = [
        t for t in baca_transaksi() if t[1] == sesi["id_data"]
    ]

    tampilkan_transaksi_per_kategori(transaksi)

    total_masuk = sum(int(t[6]) for t in transaksi if t[4] == "pemasukan")
    total_keluar = sum(int(t[6]) for t in transaksi if t[4] == "pengeluaran")
    tampilkan_ringkasan(total_masuk, total_keluar)
    jeda()


def ubah_transaksi(sesi):
    """Mengubah transaksi berdasarkan ID dan kepemilikan akun."""
    bersihkan_layar()
    tampilkan_judul("Ubah Catatan")

    transaksi = baca_transaksi()
    id_cari = input("ID catatan yang akan diubah: ").strip()
    ketemu = False

    for data in transaksi:
        if data[0] == id_cari and data[1] == sesi["id"]:
            ketemu = True
            print("Tanggal:", data[2], "| Jenis:", data[4])
            print("Kategori:", data[5], "| Keterangan:", data[3])
            print("Nominal:", rupiah(data[6]))
            print("Kosongkan input jika tidak ingin mengubah.")

            tanggal = input("Tanggal baru (YYYY-MM-DD): ").strip()
            jenis = input("Jenis baru (1 pemasukan / 2 pengeluaran): ").strip()
            kategori = input("Kategori baru: ").strip().lower()
            keterangan = input("Keterangan baru: ").strip()
            nominal = input("Nominal baru: ").strip()

            berubah = False

            if tanggal:
                if cek_tanggal(tanggal):
                    data[2] = tanggal
                    berubah = True
                else:
                    print("Tanggal tidak valid, tanggal lama dipertahankan.")

            if jenis == "1":
                data[4] = "pemasukan"
                berubah = True
            elif jenis == "2":
                data[4] = "pengeluaran"
                berubah = True
            elif jenis:
                print("Jenis tidak valid.")

            if kategori:
                data[5] = kategori
                berubah = True

            if keterangan:
                data[3] = keterangan
                berubah = True

            if nominal:
                if nominal.isdigit() and int(nominal) > 0:
                    data[6] = str(int(nominal))
                    berubah = True
                else:
                    print("Nominal tidak valid.")

            if berubah:
                simpan_csv(FILE_TRANSAKSI, HEADER_TRANSAKSI, transaksi)
                print("Catatan berhasil diperbarui.")
            else:
                print("Tidak ada perubahan.")
            break

    if not ketemu:
        print("Catatan tidak ditemukan.")

    jeda()


def hapus_transaksi(sesi):
    """Menghapus transaksi milik akun yang sedang login."""
    bersihkan_layar()
    tampilkan_judul("Hapus Catatan")

    transaksi = baca_transaksi()
    id_cari = input("ID catatan yang akan dihapus: ").strip()

    for data in transaksi:
        if data[0] == id_cari and data[1] == sesi["id"]:
            print(
                data[2], "|", data[5], "|", data[3],
                "|", rupiah(data[6])
            )
            konfirmasi = input("Yakin menghapus catatan ini? (y/n): ").lower()

            if konfirmasi == "y":
                transaksi.remove(data)
                simpan_csv(FILE_TRANSAKSI, HEADER_TRANSAKSI, transaksi)
                print("Catatan berhasil dihapus.")
            else:
                print("Penghapusan dibatalkan.")
            jeda()
            return

    print("Catatan tidak ditemukan.")
    jeda()


def filter_transaksi(sesi):
    """Mencari transaksi berdasarkan kategori, tanggal/bulan, atau jenis."""
    bersihkan_layar()
    tampilkan_judul("Filter Catatan")
    print("1. Kategori")
    print("2. Tanggal atau bulan")
    print("3. Jenis transaksi")

    pilihan = input("Pilih filter: ").strip()
    kata = ""

    if pilihan == "1":
        kata = input("Masukkan kategori: ").strip().lower()
    elif pilihan == "2":
        kata = input("Masukkan tanggal (YYYY-MM-DD) atau bulan (YYYY-MM): ").strip()
        if len(kata) == 7 and not cek_bulan(kata):
            kata = ""
        elif len(kata) == 10 and not cek_tanggal(kata):
            kata = ""
        elif len(kata) not in [7, 10]:
            kata = ""
    elif pilihan == "3":
        print("1. Pemasukan")
        print("2. Pengeluaran")
        jenis = input("Pilih jenis: ").strip()
        if jenis == "1":
            kata = "pemasukan"
        elif jenis == "2":
            kata = "pengeluaran"

    if not kata:
        print("Filter tidak valid atau kosong.")
        jeda()
        return

    data_akun = [
        t for t in baca_transaksi() if t[1] == sesi["id_data"]
    ]

    if pilihan == "1":
        hasil = [t for t in data_akun if t[5] == kata]
    elif pilihan == "2":
        hasil = [t for t in data_akun if t[2].startswith(kata)]
    else:
        hasil = [t for t in data_akun if t[4] == kata]

    tampilkan_transaksi_per_kategori(hasil)
    print("\nJumlah data ditemukan:", len(hasil))
    jeda()


def menu_catatan(sesi, hanya_lihat=False):
    """Submenu catatan untuk anak dan orang tua."""
    while True:
        bersihkan_layar()
        tampilkan_judul("Menu Catatan Keuangan")

        if hanya_lihat:
            print("1. Lihat histori")
            print("2. Filter catatan")
            print("0. Kembali")
        else:
            print("1. Tambah catatan")
            print("2. Lihat histori")
            print("3. Ubah catatan")
            print("4. Hapus catatan")
            print("5. Filter catatan")
            print("0. Kembali")

        pilih = input("Pilih menu: ").strip()

        if pilih == "0":
            break
        elif pilih == "1" and not hanya_lihat:
            tambah_transaksi(sesi)
        elif pilih == "1" and hanya_lihat:
            lihat_histori(sesi)
        elif pilih == "2":
            if hanya_lihat:
                filter_transaksi(sesi)
            else:
                lihat_histori(sesi)
        elif pilih == "3" and not hanya_lihat:
            ubah_transaksi(sesi)
        elif pilih == "4" and not hanya_lihat:
            hapus_transaksi(sesi)
        elif pilih == "5" and not hanya_lihat:
            filter_transaksi(sesi)
        else:
            print("Pilihan tidak tersedia.")
            jeda()


# ==========================================================
# 6. FITUR LAPORAN KEUANGAN
# ==========================================================

def laporan_bulanan(sesi):
    """Membuat rekap pemasukan dan pengeluaran per bulan."""
    bersihkan_layar()
    tampilkan_judul("Laporan Bulanan")

    bulan = input("Masukkan bulan (YYYY-MM): ").strip()

    if not cek_bulan(bulan):
        print("Format bulan tidak valid.")
        jeda()
        return

    transaksi = [
        t for t in baca_transaksi()
        if t[1] == sesi["id_data"] and t[2][:7] == bulan
    ]

    total_masuk = sum(int(t[6]) for t in transaksi if t[4] == "pemasukan")
    total_keluar = sum(int(t[6]) for t in transaksi if t[4] == "pengeluaran")

    print("\nPeriode:", bulan)
    print("Jumlah transaksi:", len(transaksi))
    tampilkan_ringkasan(total_masuk, total_keluar)

    # Nested loop: mengelompokkan transaksi pengeluaran berdasarkan kategori.
    pengeluaran = [t for t in transaksi if t[4] == "pengeluaran"]
    kategori = sorted(set(t[5] for t in pengeluaran))

    print("\nREKAP PENGELUARAN PER KATEGORI")
    if not kategori:
        print("Tidak ada pengeluaran.")
    else:
        for nama_kategori in kategori:
            jumlah_kategori = 0
            for data in pengeluaran:
                if data[5] == nama_kategori:
                    jumlah_kategori += int(data[6])
            print(nama_kategori.title(), ":", rupiah(jumlah_kategori))

    bandingkan_budget(sesi["id_data"], bulan, total_keluar)
    jeda()


def bandingkan_budget(id_anak, bulan, total_keluar):
    """Membandingkan pengeluaran dengan batas anggaran."""
    budget = baca_budget()

    for data in budget:
        if data[1] == id_anak and data[2] == bulan:
            batas = int(data[3])
            sisa = batas - total_keluar

            # Float digunakan untuk menghitung persentase pemakaian budget.
            persentase = (total_keluar / batas) * 100 if batas > 0 else 0.0

            print("\nPERBANDINGAN BUDGET")
            print("Batas budget :", rupiah(batas))
            print("Terpakai     :", rupiah(total_keluar))
            print("Pemakaian    :", f"{persentase:.1f}%")

            if sisa < 0:
                print("Status       : OVER BUDGET")
                print("Kelebihan    :", rupiah(abs(sisa)))
            elif sisa > 0:
                print("Status       : UNDER BUDGET")
                print("Sisa budget  :", rupiah(sisa))
            else:
                print("Status       : SESUAI BATAS")
            return

    print("\nBelum ada budget untuk bulan tersebut.")


# ==========================================================
# 7. FITUR BUDGET BULANAN
# ==========================================================

def buat_budget(sesi):
    """Membuat batas pengeluaran untuk satu bulan."""
    bersihkan_layar()
    tampilkan_judul("Buat Budget")

    bulan = input("Bulan (YYYY-MM): ").strip()

    if not cek_bulan(bulan):
        print("Format bulan tidak valid.")
        jeda()
        return

    budget = baca_budget()

    if any(b[1] == sesi["id"] and b[2] == bulan for b in budget):
        print("Budget bulan tersebut sudah tersedia.")
        jeda()
        return

    nominal = input_nominal("Batas pengeluaran: Rp")
    deskripsi = input("Deskripsi budget: ").strip()

    if nominal is not None:
        budget.append([
            cari_id_baru(budget), sesi["id"], bulan,
            str(nominal), deskripsi
        ])
        simpan_csv(FILE_BUDGET, HEADER_BUDGET, budget)
        print("Budget berhasil dibuat.")

    jeda()


def lihat_budget(sesi):
    """Menampilkan daftar budget dan jumlah pengeluaran aktual."""
    bersihkan_layar()
    tampilkan_judul("Daftar Budget")

    budget = [b for b in baca_budget() if b[1] == sesi["id_data"]]
    transaksi = baca_transaksi()

    if not budget:
        print("Belum ada budget.")
        jeda()
        return

    hasil = []

    for data in budget:
        terpakai = 0

        for t in transaksi:
            if (
                t[1] == sesi["id_data"]
                and t[4] == "pengeluaran"
                and t[2][:7] == data[2]
            ):
                terpakai += int(t[6])

        batas = int(data[3])

        if terpakai > batas:
            status = "Over budget"
        elif terpakai < batas:
            status = "Under budget"
        else:
            status = "Sesuai batas"

        hasil.append([
            data[0], data[2], rupiah(batas),
            rupiah(terpakai), status, data[4]
        ])

    tampilkan_tabel(
        hasil,
        ["ID", "Bulan", "Batas", "Terpakai", "Status", "Deskripsi"]
    )
    jeda()


def ubah_budget(sesi):
    """Mengubah nominal batas atau deskripsi budget."""
    bersihkan_layar()
    tampilkan_judul("Ubah Budget")

    budget = baca_budget()
    id_cari = input("ID budget yang akan diubah: ").strip()

    for data in budget:
        if data[0] == id_cari and data[1] == sesi["id"]:
            print("Bulan:", data[2], "| Batas:", rupiah(data[3]))
            nominal = input("Batas baru (kosongkan jika tetap): ").strip()
            deskripsi = input("Deskripsi baru (kosongkan jika tetap): ").strip()

            berubah = False

            if nominal:
                if nominal.isdigit() and int(nominal) > 0:
                    data[3] = str(int(nominal))
                    berubah = True
                else:
                    print("Nominal tidak valid.")

            if deskripsi:
                data[4] = deskripsi
                berubah = True

            if berubah:
                simpan_csv(FILE_BUDGET, HEADER_BUDGET, budget)
                print("Budget berhasil diperbarui.")
            else:
                print("Tidak ada perubahan.")
            jeda()
            return

    print("Budget tidak ditemukan.")
    jeda()


def hapus_budget(sesi):
    """Menghapus budget berdasarkan ID."""
    bersihkan_layar()
    tampilkan_judul("Hapus Budget")

    budget = baca_budget()
    id_cari = input("ID budget yang akan dihapus: ").strip()

    for data in budget:
        if data[0] == id_cari and data[1] == sesi["id"]:
            yakin = input(
                "Hapus budget bulan " + data[2] + "? (y/n): "
            ).lower()

            if yakin == "y":
                budget.remove(data)
                simpan_csv(FILE_BUDGET, HEADER_BUDGET, budget)
                print("Budget berhasil dihapus.")
            else:
                print("Penghapusan dibatalkan.")
            jeda()
            return

    print("Budget tidak ditemukan.")
    jeda()


def cek_status_budget(id_akun, bulan):
    """Memberi peringatan setelah transaksi pengeluaran ditambahkan."""
    transaksi = baca_transaksi()
    budget = baca_budget()

    total_keluar = sum(
        int(t[6]) for t in transaksi
        if t[1] == id_akun
        and t[4] == "pengeluaran"
        and t[2][:7] == bulan
    )

    for data in budget:
        if data[1] == id_akun and data[2] == bulan:
            batas = int(data[3])
            if total_keluar > batas:
                print("PERINGATAN: budget terlampaui sebesar",
                      rupiah(total_keluar - batas))
            else:
                print("Sisa budget:", rupiah(batas - total_keluar))
            return


def menu_budget(sesi, hanya_lihat=False):
    """Submenu pengelolaan budget untuk anak dan orang tua."""
    while True:
        bersihkan_layar()
        tampilkan_judul("Menu Budget")

        if hanya_lihat:
            print("1. Lihat budget")
            print("0. Kembali")
        else:
            print("1. Buat budget")
            print("2. Lihat budget")
            print("3. Ubah budget")
            print("4. Hapus budget")
            print("0. Kembali")

        pilih = input("Pilih menu: ").strip()

        if pilih == "0":
            break
        elif pilih == "1" and not hanya_lihat:
            buat_budget(sesi)
        elif pilih == "1" and hanya_lihat:
            lihat_budget(sesi)
        elif pilih == "2":
            lihat_budget(sesi)
        elif pilih == "3" and not hanya_lihat:
            ubah_budget(sesi)
        elif pilih == "4" and not hanya_lihat:
            hapus_budget(sesi)
        else:
            print("Pilihan tidak tersedia.")
            jeda()


# ==========================================================
# 8. MENU LAPORAN DAN MENU UTAMA
# ==========================================================

def menu_laporan(sesi):
    """Submenu laporan keuangan."""
    while True:
        bersihkan_layar()
        tampilkan_judul("Menu Laporan")
        print("1. Lihat laporan bulanan")
        print("0. Kembali")

        pilih = input("Pilih menu: ").strip()

        if pilih == "1":
            laporan_bulanan(sesi)
        elif pilih == "0":
            break
        else:
            print("Pilihan tidak tersedia.")
            jeda()


def menu_anak(sesi):
    while True:
        bersihkan_layar()
        tampilkan_judul("Menu Anak")
        console.print(
            Panel(
                f"[bold cyan]REKUMA[/bold cyan]\n"
                f"[white]Selamat datang, {sesi['nama']}[/white]",
                border_style="bright_blue",
                expand=True
            )
        )

        menu = Table(
            title="MENU ANAK",
            show_header=False,
            border_style="bright_blue",
            expand=True
        )

        menu.add_column("No", style="bold cyan", justify="center")
        menu.add_column("Fitur")

        menu.add_row("1", "Catatan Keuangan")
        menu.add_row("2", "Laporan Keuangan")
        menu.add_row("3", "Pengaturan Budget")
        menu.add_row("4", "Profil")
        menu.add_row("5", "Logout")
        menu.add_row("0", "Keluar dari Aplikasi")

        console.print(menu)

        pilih = console.input("[bold cyan]Pilih menu: [/bold cyan]").strip()

        if pilih == "1":
            menu_catatan(sesi)
        elif pilih == "2":
            menu_laporan(sesi)
        elif pilih == "3":
            menu_budget(sesi)
        elif pilih == "4":
            menu_profil(sesi)
        elif pilih == "5":
            console.print("[green]Berhasil logout.[/green]")
            jeda()
            return "logout"
        elif pilih == "0":
            return "keluar"
        else:
            console.print("[red]Pilihan tidak tersedia.[/red]")
            jeda()


def menu_ortu(sesi):
    while True:
        bersihkan_layar()
        tampilkan_judul("Menu Orang Tua")

        console.print(
            Panel(
                f"[bold cyan]REKUMA[/bold cyan]\n"
                f"[white]Selamat datang, {sesi['nama']}[/white]",
                border_style="bright_blue",
                expand=True
            )
        )

        menu = Table(
            title="MENU ORTU",
            show_header=False,
            border_style="bright_blue",
            expand=True
        )

        menu.add_column("No", style="bold cyan", justify="center")
        menu.add_column("Fitur")

        menu.add_row("1", "Lihat catatan keuangan anak")
        menu.add_row("2", "Lihat laporan keuangan anak")
        menu.add_row("3", "Lihat budget anak")
        menu.add_row("4", "Profil")
        menu.add_row("5", "Logout")
        menu.add_row("0", "Keluar dari Aplikasi")

        console.print(menu)

        pilih = console.input("[bold cyan]Pilih menu: [/bold cyan]").strip()

        if pilih == "1":
            menu_catatan(sesi, hanya_lihat=True)
        elif pilih == "2":
            menu_laporan(sesi)
        elif pilih == "3":
            menu_budget(sesi, hanya_lihat=True)
        elif pilih == "4":
            menu_profil(sesi)
        elif pilih == "5":
            console.print("[green]Berhasil logout.[/green]")
            jeda()
            return "logout"
        elif pilih == "0":
            return "keluar"
        else:
            console.print("[red]Pilihan tidak tersedia.[/red]")
            jeda()


# ==========================================================
# 9. PROGRAM UTAMA
# while hanya mengatur alur menu dan memanggil fungsi.
# ==========================================================

def main():
    siapkan_file(FILE_AKUN, HEADER_AKUN)
    siapkan_file(FILE_TRANSAKSI, HEADER_TRANSAKSI)
    siapkan_file(FILE_BUDGET, HEADER_BUDGET)

    jalan = True

    while jalan:
        bersihkan_layar()
        console.print(
            Panel(
                "[bold cyan]REKUMA[/bold cyan]\n"
                "[white]Aplikasi Keuangan Anak dan Orang Tua[/white]",
                border_style="bright_blue",
                padding=(1, 3),
                expand=True
            )
        )

        menu = Table(
            title="MENU UTAMA",
            show_header=False,
            border_style="bright_blue",
            expand=True
        )

        menu.add_column("No", style="bold cyan", justify="center")
        menu.add_column("Pilihan", style="white")

        menu.add_row("1", "Login")
        menu.add_row("2", "Register")
        menu.add_row("0", "Keluar")

        console.print(menu)

        pilihan = console.input("[bold cyan]Pilih menu: [/bold cyan]").strip()

        if pilihan == "1":
            sesi = login()

            if sesi is not None:
                if sesi["role"] == "anak":
                    hasil = menu_anak(sesi)
                else:
                    hasil = menu_ortu(sesi)

                if hasil == "keluar":
                    jalan = False

        elif pilihan == "2":
            register()

        elif pilihan == "0":
            jalan = False

        else:
            print("Pilihan tidak tersedia.")
            jeda()

    bersihkan_layar()
    print("Terima kasih telah menggunakan REKUMA.")


if __name__ == "__main__":
    main()

