# ==========================================================
# MYWALLET
# Aplikasi Pencatatan dan Rekapitulasi Keuangan Pribadi
#
# Role pengguna:
# 1. Anak       = pemilik catatan keuangan
# 2. Orang tua  = hanya memantau keuangan anak
#
# File penyimpanan:
# akun.csv      = data akun pengguna
# transaksi.csv = data pemasukan dan pengeluaran
# budgeting.csv = data batas anggaran bulanan
# ==========================================================

import csv
from datetime import datetime


# ---------- 1. SIAPKAN FILE CSV ----------

# Header masing-masing file
header_akun = ["id_akun", "nama", "username", "password", "role", "id_anak"]
header_transaksi = ["id_transaksi", "id_akun", "tanggal", "keterangan", "jenis", "kategori", "nominal"]
header_budget = ["id_budget", "id_akun", "bulan", "nominal_batas", "deskripsi"]

# Membuat file jika belum tersedia
# Jika file kosong, program akan mengisi header
def siapkan_file(nama_file, header):
    try:
        with open(nama_file, "r", newline="") as file:
            isi = file.read()

        if isi == "":
            with open(nama_file, "w", newline="") as file:
                tulis = csv.writer(file)
                tulis.writerow(header)

    except FileNotFoundError:
        with open(nama_file, "w", newline="") as file:
            tulis = csv.writer(file)
            tulis.writerow(header)


siapkan_file("akun.csv", header_akun)
siapkan_file("transaksi.csv", header_transaksi)
siapkan_file("budgeting.csv", header_budget)


# ---------- 2. BACA DATA DARI FILE CSV ----------

def baca_file(nama_file):
    data = []

    with open(nama_file, "r", newline="") as file:
        baca = csv.reader(file)
        semua_baris = list(baca)

    for baris in semua_baris[1:]:
        if baris != []:
            data.append(baris)

    return data


akun = baca_file("akun.csv")
transaksi = baca_file("transaksi.csv")
budget = baca_file("budgeting.csv")


# ---------- 3. FUNGSI VALIDASI ----------

# Memeriksa tanggal berdasarkan kalender sebenarnya
def cek_tanggal(tanggal):
    try:
        datetime.strptime(tanggal, "%Y-%m-%d")
        return True
    except ValueError:
        return False


# Memeriksa format bulan YYYY-MM
def cek_bulan(bulan):
    try:
        datetime.strptime(bulan, "%Y-%m")
        return True
    except ValueError:
        return False


# Mencari ID terbesar untuk membuat ID baru
def cari_id_terbesar(data):
    terbesar = 0

    for baris in data:
        if int(baris[0]) > terbesar:
            terbesar = int(baris[0])

    return terbesar + 1


# ---------- 4. DAFTAR MENU ----------

menu_awal = ["Login", "Register", "Exit"]
aksi_awal = ["login", "register", "keluar"]

menu_anak = [
    "Buat catatan baru",
    "Lihat histori keuangan",
    "Ubah catatan",
    "Hapus catatan",
    "Lihat laporan bulanan",
    "Lihat catatan berdasarkan filter",
    "Buat batas budget bulanan",
    "Lihat batas budget bulanan",
    "Ubah batas budget bulanan",
    "Hapus batas budget bulanan",
    "Ubah profil",
    "Logout",
    "Exit"
]

aksi_anak = [
    "tambah", "histori", "ubah", "hapus", "laporan", "filter",
    "budget_buat", "budget_lihat", "budget_ubah", "budget_hapus",
    "profil", "logout", "keluar"
]

# Menu orang tua hanya untuk memantau data anak
menu_ortu = [
    "Lihat histori keuangan anak",
    "Lihat laporan bulanan anak",
    "Lihat catatan anak berdasarkan filter",
    "Lihat batas budget anak",
    "Ubah profil",
    "Logout",
    "Exit"
]

aksi_ortu = [
    "histori", "laporan", "filter",
    "budget_lihat", "profil", "logout", "keluar"
]


# ---------- 5. TAMPILAN TABEL ----------

judul_tabel = (
    "ID".ljust(5)
    + "Tanggal".ljust(12)
    + "Jenis".ljust(13)
    + "Kategori".ljust(14)
    + "Nominal".ljust(12)
    + "Keterangan"
)

garis = "-" * 70


# ---------- 6. VARIABEL STATUS PROGRAM ----------

id_login = ""
role_login = ""
nama_login = ""

# id_lihat merupakan ID anak yang datanya sedang dilihat
id_lihat = ""
nama_dilihat = ""

jalan = True


# ==========================================================
# 7. PROGRAM UTAMA
# ==========================================================

while jalan:

    ada_perubahan = False
    aksi = ""

    # ----- TAMPILKAN MENU -----

    print()

    if id_login == "":
        print("===== MYWALLET =====")
        daftar_menu = menu_awal
        daftar_aksi = aksi_awal

    elif role_login == "anak":
        print("===== MENU ANAK =====")
        print("Halo,", nama_login)
        daftar_menu = menu_anak
        daftar_aksi = aksi_anak

    else:
        print("===== MENU ORANG TUA =====")
        print("Halo,", nama_login)
        print("Memantau keuangan:", nama_dilihat)
        daftar_menu = menu_ortu
        daftar_aksi = aksi_ortu

    nomor = 1

    for teks in daftar_menu:
        print(str(nomor) + ". " + teks)
        nomor = nomor + 1

    pilih = input("Pilih menu: ")

    if pilih.isdigit() and 1 <= int(pilih) <= len(daftar_aksi):
        aksi = daftar_aksi[int(pilih) - 1]
    else:
        print("Pilihan tidak ada")


    # ======================================================
    # LOGIN
    # ======================================================

    if aksi == "login":

        username = input("Username: ").strip()
        password = input("Password: ").strip()

        ketemu = False

        for a in akun:
            if a[2] == username and a[3] == password:

                ketemu = True
                id_login = a[0]
                nama_login = a[1]
                role_login = a[4]

                if role_login == "anak":
                    id_lihat = a[0]
                    nama_dilihat = a[1]

                else:
                    id_lihat = a[5]
                    nama_dilihat = ""

                    for b in akun:
                        if b[0] == id_lihat and b[4] == "anak":
                            nama_dilihat = b[1]
                            break

                    # Memastikan akun anak masih tersedia
                    if nama_dilihat == "":
                        id_login = ""
                        role_login = ""
                        nama_login = ""
                        id_lihat = ""
                        print("Akun anak yang dipantau tidak ditemukan")
                        ketemu = False

                break

        if ketemu:
            print("Login berhasil")
        else:
            print("Username atau password salah")


    # ======================================================
    # REGISTER
    # ======================================================

    elif aksi == "register":

        print("Daftar sebagai:")
        print("1. Anak (pemilik catatan keuangan)")
        print("2. Orang tua (hanya memantau)")

        pilih_role = input("Pilih (1/2): ")

        if pilih_role != "1" and pilih_role != "2":
            print("Pilihan role tidak ada")

        else:

            nama = input("Nama: ").strip()
            username = input("Username: ").strip()
            password = input("Password (minimal 4 karakter): ").strip()

            # Memeriksa username yang sudah digunakan
            sudah_ada = False

            for a in akun:
                if a[2] == username:
                    sudah_ada = True

            # Memeriksa akun anak yang akan dipantau
            id_anak = "-"
            anak_valid = True

            if pilih_role == "2":

                username_anak = input(
                    "Username anak yang ingin dipantau: "
                ).strip()

                anak_valid = False

                for a in akun:
                    if a[2] == username_anak and a[4] == "anak":
                        anak_valid = True
                        id_anak = a[0]
                        break

            if nama == "" or username == "" or password == "":
                print("Nama, username, dan password tidak boleh kosong")

            elif len(password) < 4:
                print("Password minimal 4 karakter")

            elif sudah_ada:
                print("Username sudah dipakai, coba yang lain")

            elif anak_valid == False:
                print("Akun anak dengan username itu tidak ditemukan")

            else:

                id_baru = str(cari_id_terbesar(akun))

                if pilih_role == "1":
                    role = "anak"
                else:
                    role = "ortu"

                akun.append([
                    id_baru, nama, username, password, role, id_anak
                ])

                ada_perubahan = True
                print("Register berhasil, silakan login")


    # ======================================================
    # LOGOUT DAN EXIT
    # ======================================================

    elif aksi == "logout":

        id_login = ""
        role_login = ""
        nama_login = ""
        id_lihat = ""
        nama_dilihat = ""

        print("Berhasil logout")

    elif aksi == "keluar":

        jalan = False
        print("Terima kasih telah memakai MyWallet")


    # ======================================================
    # TAMBAH CATATAN (HANYA ANAK)
    # ======================================================

    elif aksi == "tambah":

        print("--- Buat Catatan Baru ---")

        tanggal = input(
            "Tanggal (YYYY-MM-DD, contoh 2026-11-19): "
        ).strip()

        if cek_tanggal(tanggal) == False:

            print("Tanggal tidak valid, catatan dibatalkan")

        else:

            pilih_jenis = input(
                "Jenis (1. pemasukan, 2. pengeluaran): "
            )

            if pilih_jenis != "1" and pilih_jenis != "2":

                print("Pilihan jenis salah, catatan dibatalkan")

            else:

                kategori = input("Kategori: ").strip().lower()
                nominal = input("Nominal (angka saja): ").strip()
                keterangan = input("Keterangan: ").strip()

                if kategori == "":
                    print("Kategori tidak boleh kosong")

                elif nominal.isdigit() == False:
                    print("Nominal harus berupa angka")

                elif int(nominal) <= 0:
                    print("Nominal harus lebih dari 0")

                else:

                    if pilih_jenis == "1":
                        jenis = "pemasukan"
                    else:
                        jenis = "pengeluaran"

                    id_baru = str(cari_id_terbesar(transaksi))

                    transaksi.append([
                        id_baru,
                        id_login,
                        tanggal,
                        keterangan,
                        jenis,
                        kategori,
                        str(int(nominal))
                    ])

                    ada_perubahan = True

                    print("Catatan berhasil ditambahkan dengan ID", id_baru)

                    # Memeriksa penggunaan budget jika pengeluaran
                    if jenis == "pengeluaran":

                        bulan_ini = tanggal[0:7]
                        total_keluar = 0

                        for t in transaksi:
                            if (
                                t[1] == id_login
                                and t[4] == "pengeluaran"
                                and t[2][0:7] == bulan_ini
                            ):
                                total_keluar = total_keluar + int(t[6])

                        for b in budget:
                            if b[1] == id_login and b[2] == bulan_ini:

                                if total_keluar > int(b[3]):

                                    lebih = total_keluar - int(b[3])

                                    print(
                                        "PERINGATAN: budget bulan",
                                        bulan_ini,
                                        "terlampaui Rp" + str(lebih)
                                    )

                                else:

                                    sisa = int(b[3]) - total_keluar

                                    print(
                                        "Sisa budget bulan",
                                        bulan_ini,
                                        ": Rp" + str(sisa)
                                    )


    # ======================================================
    # LIHAT HISTORI (ANAK DAN ORANG TUA)
    # ======================================================

    elif aksi == "histori":

        print("--- Histori Keuangan:", nama_dilihat, "---")
        print(judul_tabel)
        print(garis)

        jumlah = 0
        total_masuk = 0
        total_keluar = 0

        for t in transaksi:

            if t[1] == id_lihat:

                print(
                    t[0].ljust(5)
                    + t[2].ljust(12)
                    + t[4].ljust(13)
                    + t[5].ljust(14)
                    + ("Rp" + t[6]).ljust(12)
                    + t[3]
                )

                jumlah = jumlah + 1

                if t[4] == "pemasukan":
                    total_masuk = total_masuk + int(t[6])
                else:
                    total_keluar = total_keluar + int(t[6])

        print(garis)

        if jumlah == 0:
            print("Belum ada catatan")

        else:
            print("Total pemasukan  : Rp" + str(total_masuk))
            print("Total pengeluaran: Rp" + str(total_keluar))
            print("Saldo akhir      : Rp" + str(total_masuk - total_keluar))


    # ======================================================
    # UBAH CATATAN (HANYA ANAK)
    # ======================================================

    elif aksi == "ubah":

        print("--- Ubah Catatan ---")

        id_cari = input("Masukkan ID catatan yang ingin diubah: ").strip()

        ketemu = False

        for t in transaksi:

            if t[0] == id_cari and t[1] == id_login:

                ketemu = True

                print("Data sekarang:")
                print(judul_tabel)

                print(
                    t[0].ljust(5)
                    + t[2].ljust(12)
                    + t[4].ljust(13)
                    + t[5].ljust(14)
                    + ("Rp" + t[6]).ljust(12)
                    + t[3]
                )

                print("Tekan Enter jika tidak ingin mengubah bagian tersebut")

                tanggal_baru = input("Tanggal baru (YYYY-MM-DD): ").strip()
                jenis_baru = input("Jenis baru (1. pemasukan, 2. pengeluaran): ").strip()
                kategori_baru = input("Kategori baru: ").strip().lower()
                nominal_baru = input("Nominal baru: ").strip()
                keterangan_baru = input("Keterangan baru: ").strip()

                berubah = False

                if tanggal_baru != "":

                    if cek_tanggal(tanggal_baru):
                        if t[2] != tanggal_baru:
                            t[2] = tanggal_baru
                            berubah = True
                    else:
                        print("Tanggal tidak valid, tanggal lama tetap dipakai")

                if jenis_baru == "1":
                    if t[4] != "pemasukan":
                        t[4] = "pemasukan"
                        berubah = True

                elif jenis_baru == "2":
                    if t[4] != "pengeluaran":
                        t[4] = "pengeluaran"
                        berubah = True

                elif jenis_baru != "":
                    print("Jenis tidak valid, jenis lama tetap dipakai")

                if kategori_baru != "":
                    if t[5] != kategori_baru:
                        t[5] = kategori_baru
                        berubah = True

                if nominal_baru != "":

                    if nominal_baru.isdigit() and int(nominal_baru) > 0:
                        nominal_baru = str(int(nominal_baru))

                        if t[6] != nominal_baru:
                            t[6] = nominal_baru
                            berubah = True

                    else:
                        print("Nominal tidak valid, nominal lama tetap dipakai")

                if keterangan_baru != "":
                    if t[3] != keterangan_baru:
                        t[3] = keterangan_baru
                        berubah = True

                if berubah:
                    ada_perubahan = True
                    print("Catatan berhasil diubah")
                else:
                    print("Tidak ada perubahan pada catatan")

                break

        if ketemu == False:
            print("Catatan dengan ID itu tidak ditemukan")


    # ======================================================
    # HAPUS CATATAN (HANYA ANAK)
    # ======================================================

    elif aksi == "hapus":

        print("--- Hapus Catatan ---")

        id_cari = input("Masukkan ID catatan yang ingin dihapus: ").strip()

        ketemu = False

        for t in transaksi:

            if t[0] == id_cari and t[1] == id_login:

                ketemu = True

                print(
                    "Catatan:",
                    t[2], "|", t[4], "|", t[5], "| Rp" + t[6], "|", t[3]
                )

                yakin = input("Yakin ingin menghapus? (y/n): ").lower()

                if yakin == "y":

                    transaksi.remove(t)
                    ada_perubahan = True

                    print("Catatan berhasil dihapus")

                else:
                    print("Penghapusan dibatalkan")

                break

        if ketemu == False:
            print("Catatan dengan ID itu tidak ditemukan")


    # ======================================================
    # LAPORAN BULANAN (ANAK DAN ORANG TUA)
    # ======================================================

    elif aksi == "laporan":

        print("--- Laporan Bulanan:", nama_dilihat, "---")

        bulan_cari = input(
            "Masukkan bulan (YYYY-MM, contoh 2026-11): "
        ).strip()

        if cek_bulan(bulan_cari) == False:

            print("Format bulan salah")

        else:

            total_masuk = 0
            total_keluar = 0
            jumlah = 0

            kat_nama = []
            kat_total = []

            for t in transaksi:

                if t[1] == id_lihat and t[2][0:7] == bulan_cari:

                    jumlah = jumlah + 1

                    if t[4] == "pemasukan":

                        total_masuk = total_masuk + int(t[6])

                    else:

                        total_keluar = total_keluar + int(t[6])

                        if t[5] in kat_nama:

                            urutan = kat_nama.index(t[5])
                            kat_total[urutan] = kat_total[urutan] + int(t[6])

                        else:

                            kat_nama.append(t[5])
                            kat_total.append(int(t[6]))

            if jumlah == 0:

                print("Tidak ada catatan di bulan", bulan_cari)

            else:

                print("Jumlah catatan   :", jumlah)
                print("Total pemasukan  : Rp" + str(total_masuk))
                print("Total pengeluaran: Rp" + str(total_keluar))
                print("Saldo bulan ini  : Rp" + str(total_masuk - total_keluar))

                print()
                print("Rekap pengeluaran per kategori:")

                if len(kat_nama) == 0:
                    print("Tidak ada pengeluaran")

                for i in range(len(kat_nama)):
                    print("-", kat_nama[i].ljust(14), "Rp" + str(kat_total[i]))

                print()
                print("Perbandingan dengan budget:")

                ada_budget = False

                for b in budget:

                    if b[1] == id_lihat and b[2] == bulan_cari:

                        ada_budget = True
                        batas = int(b[3])

                        print("Batas budget     : Rp" + str(batas))

                        if total_keluar > batas:

                            print(
                                "Status: OVER BUDGET, lebih Rp"
                                + str(total_keluar - batas)
                            )

                        elif total_keluar < batas:

                            print(
                                "Status: UNDER BUDGET, sisa Rp"
                                + str(batas - total_keluar)
                            )

                        else:

                            print("Status: PAS, pengeluaran sama dengan budget")

                if ada_budget == False:
                    print("Belum ada budget untuk bulan ini")


    # ======================================================
    # FILTER CATATAN (ANAK DAN ORANG TUA)
    # ======================================================

    elif aksi == "filter":

        print("--- Cari Catatan Berdasarkan Filter ---")
        print("1. Kategori")
        print("2. Tanggal atau bulan")
        print("3. Jenis (pemasukan/pengeluaran)")

        pilih_filter = input("Pilih filter (1/2/3): ")

        kata = ""

        if pilih_filter == "1":

            kata = input("Masukkan kategori: ").strip().lower()

        elif pilih_filter == "2":

            kata = input(
                "Masukkan tanggal atau bulan (YYYY-MM atau YYYY-MM-DD): "
            ).strip()

            if len(kata) == 7:
                if cek_bulan(kata) == False:
                    kata = ""

            elif len(kata) == 10:
                if cek_tanggal(kata) == False:
                    kata = ""

            else:
                kata = ""

        elif pilih_filter == "3":

            pilih_jenis = input("Jenis (1. pemasukan, 2. pengeluaran): ")

            if pilih_jenis == "1":
                kata = "pemasukan"

            elif pilih_jenis == "2":
                kata = "pengeluaran"

        else:
            print("Pilihan filter tidak ada")

        if kata == "":

            print("Filter tidak valid atau kosong")

        else:

            print(judul_tabel)
            print(garis)

            jumlah = 0
            total = 0

            for t in transaksi:

                if t[1] == id_lihat:

                    cocok = False

                    if pilih_filter == "1" and t[5] == kata:
                        cocok = True

                    elif pilih_filter == "2" and t[2][0:len(kata)] == kata:
                        cocok = True

                    elif pilih_filter == "3" and t[4] == kata:
                        cocok = True

                    if cocok:

                        print(
                            t[0].ljust(5)
                            + t[2].ljust(12)
                            + t[4].ljust(13)
                            + t[5].ljust(14)
                            + ("Rp" + t[6]).ljust(12)
                            + t[3]
                        )

                        jumlah = jumlah + 1
                        total = total + int(t[6])

            print(garis)

            if jumlah == 0:
                print("Data tidak ditemukan")

            else:
                print("Jumlah data:", jumlah)
                print("Total nominal: Rp" + str(total))


    # ======================================================
    # BUAT BUDGET (HANYA ANAK)
    # ======================================================

    elif aksi == "budget_buat":

        print("--- Buat Batas Budget Bulanan ---")

        bulan_cari = input(
            "Bulan (YYYY-MM, contoh 2026-11): "
        ).strip()

        if cek_bulan(bulan_cari) == False:

            print("Format bulan salah")

        else:

            sudah_ada = False

            for b in budget:
                if b[1] == id_login and b[2] == bulan_cari:
                    sudah_ada = True

            if sudah_ada:

                print("Budget bulan itu sudah ada, gunakan menu ubah budget")

            else:

                nominal = input("Batas pengeluaran (angka saja): ").strip()
                deskripsi = input("Deskripsi: ").strip()

                if nominal.isdigit() == False:

                    print("Nominal harus angka, budget dibatalkan")

                elif int(nominal) <= 0:

                    print("Nominal harus lebih dari 0")

                else:

                    id_baru = str(cari_id_terbesar(budget))

                    budget.append([
                        id_baru,
                        id_login,
                        bulan_cari,
                        str(int(nominal)),
                        deskripsi
                    ])

                    ada_perubahan = True

                    print("Budget berhasil dibuat dengan ID", id_baru)


    # ======================================================
    # LIHAT BUDGET (ANAK DAN ORANG TUA)
    # ======================================================

    elif aksi == "budget_lihat":

        print("--- Batas Budget Bulanan:", nama_dilihat, "---")

        print(
            "ID".ljust(5)
            + "Bulan".ljust(10)
            + "Batas".ljust(12)
            + "Terpakai".ljust(12)
            + "Status".ljust(20)
            + "Deskripsi"
        )

        print(garis)

        jumlah = 0

        for b in budget:

            if b[1] == id_lihat:

                jumlah = jumlah + 1
                terpakai = 0

                for t in transaksi:

                    if (
                        t[1] == id_lihat
                        and t[4] == "pengeluaran"
                        and t[2][0:7] == b[2]
                    ):

                        terpakai = terpakai + int(t[6])

                batas = int(b[3])

                if terpakai > batas:
                    status = "Over budget"

                elif terpakai < batas:
                    status = "Under budget"

                else:
                    status = "Pas"

                print(
                    b[0].ljust(5)
                    + b[2].ljust(10)
                    + ("Rp" + b[3]).ljust(12)
                    + ("Rp" + str(terpakai)).ljust(12)
                    + status.ljust(20)
                    + b[4]
                )

        print(garis)

        if jumlah == 0:
            print("Belum ada budget")


    # ======================================================
    # UBAH BUDGET (HANYA ANAK)
    # ======================================================

    elif aksi == "budget_ubah":

        print("--- Ubah Batas Budget ---")

        id_cari = input("Masukkan ID budget yang ingin diubah: ").strip()

        ketemu = False

        for b in budget:

            if b[0] == id_cari and b[1] == id_login:

                ketemu = True

                print(
                    "Budget sekarang: bulan",
                    b[2],
                    "| batas Rp" + b[3],
                    "|",
                    b[4]
                )

                print("Tekan Enter jika tidak ingin mengubah bagian tersebut")

                nominal_baru = input("Batas baru: ").strip()
                deskripsi_baru = input("Deskripsi baru: ").strip()

                berubah = False

                if nominal_baru != "":

                    if nominal_baru.isdigit() and int(nominal_baru) > 0:

                        nominal_baru = str(int(nominal_baru))

                        if b[3] != nominal_baru:
                            b[3] = nominal_baru
                            berubah = True

                    else:
                        print("Nominal tidak valid, batas lama tetap dipakai")

                if deskripsi_baru != "":

                    if b[4] != deskripsi_baru:
                        b[4] = deskripsi_baru
                        berubah = True

                if berubah:
                    ada_perubahan = True
                    print("Budget berhasil diubah")
                else:
                    print("Tidak ada perubahan pada budget")

                break

        if ketemu == False:
            print("Budget dengan ID itu tidak ditemukan")


    # ======================================================
    # HAPUS BUDGET (HANYA ANAK)
    # ======================================================

    elif aksi == "budget_hapus":

        print("--- Hapus Batas Budget ---")

        id_cari = input("Masukkan ID budget yang ingin dihapus: ").strip()

        ketemu = False

        for b in budget:

            if b[0] == id_cari and b[1] == id_login:

                ketemu = True

                yakin = input(
                    "Yakin ingin menghapus budget bulan "
                    + b[2] + "? (y/n): "
                ).lower()

                if yakin == "y":

                    budget.remove(b)
                    ada_perubahan = True

                    print("Budget berhasil dihapus")

                else:
                    print("Penghapusan dibatalkan")

                break

        if ketemu == False:
            print("Budget dengan ID itu tidak ditemukan")


    # ======================================================
    # UBAH PROFIL (ANAK DAN ORANG TUA)
    # ======================================================

    elif aksi == "profil":

        print("--- Ubah Profil ---")
        print("Tekan Enter jika tidak ingin mengubah bagian tersebut")

        nama_baru = input("Nama baru: ").strip()

        password_baru = input(
            "Password baru (minimal 4 karakter): "
        ).strip()

        for a in akun:

            if a[0] == id_login:

                if nama_baru != "":

                    if a[1] != nama_baru:

                        a[1] = nama_baru
                        nama_login = nama_baru

                        if role_login == "anak":
                            nama_dilihat = nama_baru

                        ada_perubahan = True
                        print("Nama berhasil diubah")

                if password_baru != "":

                    if len(password_baru) >= 4:

                        if a[3] != password_baru:

                            a[3] = password_baru
                            ada_perubahan = True
                            print("Password berhasil diubah")

                    else:
                        print("Password minimal 4 karakter, password lama tetap dipakai")

                break


    # ======================================================
    # 8. SIMPAN DATA KE FILE CSV
    # ======================================================

    if ada_perubahan:

        # Simpan data akun
        with open("akun.csv", "w", newline="") as file:

            tulis = csv.writer(file)
            tulis.writerow(header_akun)
            tulis.writerows(akun)

        # Simpan data transaksi
        with open("transaksi.csv", "w", newline="") as file:

            tulis = csv.writer(file)
            tulis.writerow(header_transaksi)
            tulis.writerows(transaksi)

        # Simpan data budget
        with open("budgeting.csv", "w", newline="") as file:

            tulis = csv.writer(file)
            tulis.writerow(header_budget)
            tulis.writerows(budget)