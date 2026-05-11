from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
import mysql.connector

# ================= DATABASE =================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="pertanian"
)

cursor = db.cursor()

# ================= LOGIN =================
class LoginScreen(Screen):

    def login(self):

        username = self.ids.username.text
        password = self.ids.password.text

        query = """
        SELECT * FROM users
        WHERE username=%s AND password=%s
        """

        cursor.execute(query, (username, password))

        user = cursor.fetchone()

        if user:

            self.manager.current = "dashboard"

            self.ids.info.text = ""

        else:

            self.ids.info.text = "Login gagal!"


# ================= DASHBOARD =================
class DashboardScreen(Screen):
    pass


# ================= PROFIL =================
class ProfilScreen(Screen):

    def simpan_profil(self):

        nama = self.ids.nama.text
        alamat = self.ids.alamat.text

        if nama == "" or alamat == "":
            self.ids.status.text = "Data tidak boleh kosong"
            return

        query = """
        INSERT INTO profil(nama, alamat)
        VALUES(%s,%s)
        """

        data = (nama, alamat)

        cursor.execute(query, data)

        db.commit()

        self.ids.status.text = "Profil berhasil disimpan"

        self.ids.nama.text = ""
        self.ids.alamat.text = ""


# ================= LAHAN =================
class LahanScreen(Screen):

    selected_id = None

    # otomatis tampil data
    def on_enter(self):

        self.tampil_lahan()

    # ================= TAMPIL DATA =================
    def tampil_lahan(self):

        query = "SELECT * FROM lahan"

        cursor.execute(query)

        data = cursor.fetchall()

        teks = "DAFTAR LAHAN\n\n"

        for row in data:

            teks += f"ID : {row[0]}\n"
            teks += f"Nama Lahan : {row[1]}\n"
            teks += "--------------------------\n"

        self.ids.hasil.text = teks

    # ================= TAMBAH / UPDATE =================
    def simpan_lahan(self):

        nama_lahan = self.ids.lahan.text

        if nama_lahan == "":

            self.ids.info.text = "Input tidak boleh kosong"

            return

        # UPDATE
        if self.selected_id != None:

            query = """
            UPDATE lahan
            SET nama_lahan=%s
            WHERE id=%s
            """

            data = (nama_lahan, self.selected_id)

            cursor.execute(query, data)

            db.commit()

            self.ids.info.text = "Data berhasil diupdate"

            self.selected_id = None

        # INSERT
        else:

            query = """
            INSERT INTO lahan(nama_lahan)
            VALUES(%s)
            """

            data = (nama_lahan,)

            cursor.execute(query, data)

            db.commit()

            self.ids.info.text = "Data berhasil disimpan"

        self.ids.lahan.text = ""

        self.tampil_lahan()

    # ================= EDIT =================
    def edit_lahan(self):

        try:

            id_lahan = int(self.ids.id_lahan.text)

            query = """
            SELECT * FROM lahan
            WHERE id=%s
            """

            cursor.execute(query, (id_lahan,))

            data = cursor.fetchone()

            if data:

                self.selected_id = data[0]

                self.ids.lahan.text = data[1]

                self.ids.info.text = (
                    f"Sedang mengedit ID {data[0]}"
                )

            else:

                self.ids.info.text = "ID tidak ditemukan"

        except:

            self.ids.info.text = "Masukkan ID yang benar"

    # ================= HAPUS =================
    def hapus_lahan(self):

        try:

            id_lahan = int(self.ids.id_lahan.text)

            query = """
            DELETE FROM lahan
            WHERE id=%s
            """

            cursor.execute(query, (id_lahan,))

            db.commit()

            self.ids.info.text = "Data berhasil dihapus"

            self.tampil_lahan()

        except:

            self.ids.info.text = "Gagal menghapus data"

    # ================= SEARCH =================
    def cari_lahan(self):

        keyword = self.ids.cari.text

        query = """
        SELECT * FROM lahan
        WHERE nama_lahan LIKE %s
        """

        cursor.execute(query, ('%' + keyword + '%',))

        data = cursor.fetchall()

        teks = "HASIL PENCARIAN\n\n"

        for row in data:

            teks += f"ID : {row[0]}\n"
            teks += f"Nama Lahan : {row[1]}\n"
            teks += "--------------------------\n"

        self.ids.hasil.text = teks


# ================= KEGIATAN =================
class KegiatanScreen(Screen):

    def simpan_kegiatan(self):

        kegiatan = self.ids.kegiatan.text

        if kegiatan == "":
            return

        query = """
        INSERT INTO kegiatan(catatan)
        VALUES(%s)
        """

        data = (kegiatan,)

        cursor.execute(query, data)

        db.commit()

        self.ids.riwayat.text += (
            f"\n• {kegiatan}\n"
        )

        self.ids.kegiatan.text = ""


# ================= KONSULTASI =================
class KonsultasiScreen(Screen):

    def kirim_pertanyaan(self):

        pertanyaan = self.ids.pertanyaan.text

        if pertanyaan == "":
            return

        query = """
        INSERT INTO konsultasi(pertanyaan)
        VALUES(%s)
        """

        data = (pertanyaan,)

        cursor.execute(query, data)

        db.commit()

        self.ids.daftar.text += (
            f"\nQ : {pertanyaan}"
        )

        self.ids.daftar.text += (
            "\nA : Menunggu jawaban ahli.\n"
        )

        self.ids.pertanyaan.text = ""


# ================= APP =================
class PertanianApp(App):

    def build(self):

        return Builder.load_file("pertanian.kv")


# ================= RUN =================
if __name__ == "__main__":

    PertanianApp().run()