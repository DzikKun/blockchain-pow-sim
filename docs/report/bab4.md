# BAB 4 — METODOLOGI PENGUJIAN

> **Penulis bagian ini:** Kibar (kerangka awal), finalisasi: Dzikra
>
> **Berkas data:** `results/raw/kibar_20261129_221604.csv`,
> `results/raw/dzikra_20261202_160657.csv`,
> `results/raw/dzikra_20261202_161025.csv`, dan
> `results/raw/dzikra_20261202_161218.csv`

## 4.1 Perangkat dan Lingkungan

Eksperimen dijalankan pada dua laptop dengan spesifikasi berbeda agar pengaruh
perangkat keras dapat diamati pada grid yang sama.

| Komponen | Kibar | Dzikra |
|---|---|---|
| CPU | Intel Core i5-6200U @ 2,3 GHz, 2 core/4 thread | Intel Core i3-N305 @ 1,8 GHz, 8 core |
| RAM | 8 GB | 8 GB |
| Sistem operasi | Windows 10 Pro 22H2 | Windows 11 25H2 |
| GPU | Tidak menggunakan GPU | Tidak menggunakan GPU |
| Python | 3.14.8 | 3.15.2 |
| Peran | Patokan perangkat dengan sumber daya lebih terbatas | Uji skala besar (8 node dan difficulty 5) |

Laptop Kibar menjadi patokan perangkat dengan sumber daya lebih terbatas,
sedangkan laptop Dzikra dipakai untuk grid tambahan yang lebih berat. Semua
node berjalan lokal pada `127.0.0.1`; tidak ada layanan cloud atau perangkat
keras tambahan.

Perbedaan jumlah thread logis penting untuk membaca metrik CPU. Pada Kibar,
100% berarti seluruh 4 thread logis terpakai, sedangkan pada Dzikra 100%
berarti seluruh 8 core terpakai. Karena itu persentase CPU tidak dapat
dibandingkan langsung antar-mesin; yang dapat dibandingkan adalah pola di
dalam satu mesin.

## 4.2 Variabel dan Matriks Eksperimen

Variabel bebas adalah jumlah proses node dan tingkat kesulitan Proof of Work.
Variabel terikat meliputi throughput, waktu per blok, latensi sinkronisasi,
jumlah event fork, blok orphan, dan penggunaan CPU.

| Grid | Jumlah node | Difficulty | Target blok | Ulangan | Mesin | Jumlah run |
|---|---:|---|---:|---:|---|---:|
| Umum | 2 dan 4 | 1, 2, 3, 4 | 10 | 3 | Kibar + Dzikra | 48 |
| Tambahan | 8 | 1, 2, 3, 4 | 10 | 3 | Dzikra | 12 |
| Tambahan | 2, 4, 8 | 5 | 10 | 3 | Dzikra | 9 |
| **Total** | | | | | | **69** |

Grid umum dijalankan di kedua laptop dengan konfigurasi identik sehingga
perbandingan lintas perangkat valid. Grid 8 node dan difficulty 5 hanya
dijalankan di laptop Dzikra agar beban tetap berada di bawah kapasitas laptop
Kibar yang lebih tua. Tidak ada run yang berstatus `timeout` atau `error`.

## 4.3 Prosedur

Prosedur eksperimen mensyaratkan laptop disambungkan ke charger, mode daya
diatur ke “Best performance”, dan aplikasi berat ditutup. Namun kondisi
charger dan mode daya pada saat grid berjalan tidak tercatat. Saat pemeriksaan
ulang setelah eksperimen, Windows di laptop Kibar melaporkan mode “Balanced”;
karena itu tidak dapat dipastikan bahwa “Best performance” aktif selama
pengukuran. Hasil diperlakukan sebagai pengukuran pada kondisi apa adanya,
bukan benchmark terkalibrasi.

Runner memulai proses node secara terpisah untuk setiap run, mengumpulkan log
JSONL per node, menunggu proses selesai, lalu menambahkan hasil run ke CSV.
Pengaturan yang dipakai:

- jeda 5 detik antar-run (8 detik untuk difficulty 5);
- batas waktu 180 detik per run (240 detik untuk difficulty 5);
- tiga ulangan per kombinasi;
- difficulty 5 dijalankan paling akhir agar panas CPU tidak memengaruhi
  pengukuran difficulty rendah;
- setelah target blok tercapai, setiap node menunggu **grace period 1 detik**
  untuk bertukar rantai saingan sebelum keluar (PC-001).

Perintah yang digunakan:

```powershell
# Kibar - grid umum
python -m bench.run_experiments --machine kibar --nodes 2,4 --difficulty 1,2,3,4 --blocks 10 --runs 3 --pause 5 --timeout 180

# Dzikra - grid umum
python -m bench.run_experiments --machine dzikra --nodes 2,4 --difficulty 1,2,3,4 --blocks 10 --runs 3 --pause 5 --timeout 180

# Dzikra - grid 8 node
python -m bench.run_experiments --machine dzikra --nodes 8 --difficulty 1,2,3,4 --blocks 10 --runs 3 --pause 5 --timeout 180

# Dzikra - difficulty 5
python -m bench.run_experiments --machine dzikra --nodes 2,4,8 --difficulty 5 --blocks 10 --runs 3 --pause 8 --timeout 240
```

Data mentah disimpan dengan nama yang memuat label mesin dan timestamp di
`results/raw/`. Log per node berada di `results/raw/logs/` dan tidak menjadi
bagian dari CSV agregat.

## 4.4 Metrik

Runner menghitung metrik dari event node dan waktu eksekusi:

| Metrik | Definisi |
|---|---|
| `blocks_confirmed` | Tinggi blok tertinggi yang tercatat sebagai ditambang atau diterima |
| `total_time_s` | Durasi satu run dalam detik, termasuk spawn, sinkronisasi awal, mining, dan grace period |
| `throughput_bps` | `blocks_confirmed / total_time_s` |
| `avg_block_time_s` | `total_time_s / blocks_confirmed` |
| `avg_sync_latency_ms` | Rata-rata `(t_diterima - sent_at) × 1000` |
| `forks_detected` | Jumlah event `fork_detected`; kejadian per penerimaan peer, bukan orphan unik |
| `orphan_blocks` | Jumlah blok ditambang dikurangi blok terkonfirmasi |
| `cpu_avg_pct` | Rata-rata penggunaan CPU sistem dari sampling `psutil` setiap 0,2 detik |
| `cpu_seconds_proxy` | `cpu_avg_pct/100 × total_time_s`; proksi beban CPU ternormalisasi mesin, bukan core-detik dan bukan watt |
| `status` | `ok`, `timeout`, atau `error` untuk menandai hasil run |

Karena `total_time_s` mencakup biaya tetap (spawn, sinkronisasi awal 1 detik,
dan grace period 1 detik), throughput pada difficulty rendah harus dibaca
sebagai throughput *end-to-end* run, bukan laju hashing murni.

Jika proses melewati batas waktu, runner menghentikan proses terkait dan tetap
mencatat run dengan status `timeout`. Hasil tersebut dapat dikecualikan dari
agregasi analisis bila diperlukan; pada eksperimen ini tidak ada run timeout.

## 4.5 Reproduksibilitas dan Batasan

Genesis blockchain dibuat deterministik sehingga semua proses memulai dari
blok yang sama. Perbedaan waktu mining antar-run tetap dapat terjadi karena
nonce dicari secara probabilistik dan performa CPU dipengaruhi suhu serta
beban sistem. Oleh karena itu setiap kombinasi diulang tiga kali dan hasil
dilaporkan bersama status masing-masing run.

Pengukuran CPU adalah persentase pemakaian prosesor sistem, bukan pengukuran
energi listrik langsung. Nilainya digunakan sebagai indikator beban dan tidak
boleh ditafsirkan sebagai daya dalam watt. Persentase ini juga tidak sebanding
antar-mesin karena jumlah thread logis berbeda.

Seluruh node berjalan di localhost, sehingga latensi yang terukur lebih
mencerminkan penjadwalan CPU daripada latensi jaringan nyata. Difficulty 5
hanya diukur di laptop Dzikra, sehingga klaim lintas perangkat untuk d5 tidak
didukung data. Rincian keterbatasan dan validitas dibahas pada Bagian 5.11 dan
6.2.
