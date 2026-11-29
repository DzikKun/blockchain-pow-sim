# BAB 4 — METODOLOGI PENGUJIAN

> **Penulis bagian ini:** Kibar
>
> **Berkas data Kibar:** `results/raw/kibar_<timestamp>.csv`

## 4.1 Perangkat dan Lingkungan

Eksperimen Kibar menggunakan laptop dengan spesifikasi berikut.

| Komponen | Spesifikasi |
|---|---|
| CPU | Intel Core i5-6200U @ 2,3 GHz, 2 core/4 thread |
| RAM | 8 GB |
| Sistem operasi | Windows 10 Pro 22H2 |
| GPU | Tidak menggunakan GPU |
| Python | Python 3.14.8 |

Laptop Kibar menjadi patokan perangkat dengan sumber daya lebih terbatas.
Semua node berjalan lokal pada `127.0.0.1`; tidak ada layanan cloud atau
perangkat keras tambahan.

## 4.2 Variabel dan Matriks Eksperimen

Variabel bebas adalah jumlah proses node dan tingkat kesulitan Proof of Work.
Grid umum Kibar terdiri dari:

| Jumlah node | Difficulty | Target blok per run | Ulangan per kombinasi |
|---:|---|---:|---:|
| 2 dan 4 | 1, 2, 3, 4 | 10 | 3 |

Dengan demikian terdapat 2 × 4 × 3 = 24 run. Grid tambahan 8 node dan
difficulty 5 dijalankan pada laptop Dzikra, bukan pada laptop Kibar.

## 4.3 Prosedur

Prosedur eksperimen mensyaratkan laptop disambungkan ke charger, mode daya
diatur ke “Best performance”, dan aplikasi berat ditutup. Namun kondisi
charger dan mode daya pada saat grid ini berjalan tidak tercatat. Saat
pemeriksaan ulang setelah eksperimen, Windows melaporkan mode “Balanced”;
karena itu tidak dapat dipastikan bahwa “Best performance” aktif selama
pengukuran. Runner memulai proses node
secara terpisah untuk setiap run, mengumpulkan log JSONL per node, menunggu
proses selesai, lalu menambahkan hasil run ke CSV. Jeda lima detik diberikan
antar-run dan batas waktu setiap run adalah 180 detik.

Perintah yang digunakan:

```powershell
python -m bench.run_experiments --machine kibar --nodes 2,4 --difficulty 1,2,3,4 --blocks 10 --runs 3 --pause 5 --timeout 180
```

Data mentah disimpan dengan nama yang memuat label mesin dan timestamp di
`results/raw/`. Log per node berada di `results/raw/logs/` dan tidak menjadi
bagian dari CSV agregat.

## 4.4 Metrik

Runner menghitung metrik dari event node dan waktu eksekusi:

| Metrik | Definisi |
|---|---|
| `blocks_confirmed` | Tinggi blok tertinggi yang tercatat sebagai ditambang atau diterima |
| `total_time_s` | Durasi satu run dalam detik |
| `throughput_bps` | `blocks_confirmed / total_time_s` |
| `avg_block_time_s` | `total_time_s / blocks_confirmed` |
| `avg_sync_latency_ms` | Rata-rata `(t_diterima - sent_at) × 1000` |
| `forks_detected` | Jumlah event `fork_detected`; kejadian per penerimaan peer, bukan orphan unik |
| `orphan_blocks` | Jumlah blok ditambang dikurangi blok terkonfirmasi |
| `cpu_avg_pct` | Rata-rata penggunaan CPU sistem dari sampling `psutil` setiap 0,2 detik |
| `status` | `ok`, `timeout`, atau `error` untuk menandai hasil run |

Jika proses melewati batas waktu, runner menghentikan proses terkait dan tetap
mencatat run dengan status `timeout`. Hasil tersebut dapat dikecualikan dari
agregasi analisis bila diperlukan.

## 4.5 Reproduksibilitas dan Batasan

Genesis blockchain dibuat deterministik sehingga semua proses memulai dari
blok yang sama. Perbedaan waktu mining antar-run tetap dapat terjadi karena
nonce dicari secara probabilistik dan performa CPU dipengaruhi suhu serta
beban sistem. Oleh karena itu setiap kombinasi diulang tiga kali dan hasil
dilaporkan bersama status masing-masing run.

Pengukuran CPU adalah persentase pemakaian prosesor sistem, bukan pengukuran
energi listrik langsung. Nilainya digunakan sebagai indikator beban dan tidak
boleh ditafsirkan sebagai daya dalam watt.
