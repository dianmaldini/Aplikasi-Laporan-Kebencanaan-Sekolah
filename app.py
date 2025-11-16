from flask import Flask, render_template, request, redirect, url_for
import csv
import os
import datetime

app = Flask(__name__)

NAMA_FILE_CSV = 'laporan.csv'

@app.route('/')
def halaman_utama():
    return render_template('index.html')

@app.route('/lapor', methods=['POST'])
def terima_laporan():
    if request.method == 'POST':
        timestamp = datetime.datetime.now().isoformat()
        lokasi = request.form['lokasi']
        jenis = request.form['jenis']
        deskripsi = request.form['deskripsi']
        
        laporan_baru = [timestamp, lokasi, jenis, deskripsi]
        file_ada = os.path.isfile(NAMA_FILE_CSV)
        
        with open(NAMA_FILE_CSV, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            if not file_ada:
                writer.writerow(['Timestamp', 'Lokasi', 'Jenis Risiko', 'Deskripsi'])
            writer.writerow(laporan_baru)
        
        return "Laporan Anda telah berhasil disimpan. <a href='/daftar'>Lihat semua laporan</a>"

@app.route('/daftar')
def tampilkan_laporan():
    daftar_laporan = []
    if os.path.isfile(NAMA_FILE_CSV):
        with open(NAMA_FILE_CSV, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            header = next(reader, None)
            for baris in reader:
                daftar_laporan.append(baris)
                
    return render_template('daftar_laporan.html', daftar_laporan=daftar_laporan)

# --- RUTE BARU 1: Menampilkan halaman edit ---
@app.route('/edit/<id_laporan>')
def tampilkan_halaman_edit(id_laporan):
    laporan_ditemukan = None
    
    # Cari laporan yang sesuai dengan ID (timestamp) di URL
    if os.path.isfile(NAMA_FILE_CSV):
        with open(NAMA_FILE_CSV, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader, None) # Lewati header
            for baris in reader:
                if baris[0] == id_laporan:
                    laporan_ditemukan = baris
                    break # Hentikan pencarian jika sudah ketemu
    
    if laporan_ditemukan:
        # Kirim data laporan itu ke template edit_laporan.html
        return render_template('edit_laporan.html', laporan=laporan_ditemukan)
    else:
        # Jika ID tidak ditemukan
        return "Laporan tidak ditemukan!", 404

# --- RUTE BARU 2: Menyimpan perubahan (Update) ---
@app.route('/update', methods=['POST'])
def update_laporan():
    # Ambil data dari formulir edit
    timestamp_to_update = request.form['timestamp']
    lokasi_baru = request.form['lokasi']
    jenis_baru = request.form['jenis']
    deskripsi_baru = request.form['deskripsi']
    
    data_diperbarui = []
    
    # Baca seluruh file
    if os.path.isfile(NAMA_FILE_CSV):
        with open(NAMA_FILE_CSV, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            for baris in reader:
                # Cek timestamp (ID)
                if baris[0] == timestamp_to_update:
                    # Jika ID cocok, tambahkan data BARU
                    data_diperbarui.append([
                        timestamp_to_update, 
                        lokasi_baru, 
                        jenis_baru, 
                        deskripsi_baru
                    ])
                else:
                    # Jika tidak, tambahkan data LAMA
                    data_diperbarui.append(baris)

    # Tulis ulang file dengan data yang sudah diperbarui
    with open(NAMA_FILE_CSV, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerows(data_diperbarui)

    # Arahkan kembali ke halaman daftar
    return redirect(url_for('tampilkan_laporan'))


@app.route('/hapus', methods=['POST'])
def hapus_laporan():
    timestamp_to_delete = request.form['timestamp']
    laporan_tersisa = []
    
    if os.path.isfile(NAMA_FILE_CSV):
        with open(NAMA_FILE_CSV, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            for baris in reader:
                if baris[0] != timestamp_to_delete:
                    laporan_tersisa.append(baris)

    with open(NAMA_FILE_CSV, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerows(laporan_tersisa)

    return redirect(url_for('tampilkan_laporan'))

if __name__ == '__main__':
    app.run(debug=True)