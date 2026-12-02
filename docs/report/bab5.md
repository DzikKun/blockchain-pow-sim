# BAB 5 — HASIL DAN ANALISIS

> **Penulis bagian ini:** Dzikra
>
> **Status data:** grid umum Kibar dan microbenchmark Dzikra tersedia sebagai
> pengukuran. CSV grid Dzikra belum tersedia di repo; karena itu belum ada
> perbandingan empiris lintas laptop. Tidak ada angka dummy yang dipakai
> sebagai hasil pengukuran pada bab ini.

## 5.1 Konfigurasi Eksperimen

### 5.1.1 Perangkat

| | Kibar | Dzikra |
|---|---|---|
| CPU | Intel i5-6200U @ 2,3 GHz (2 core/4 thread) | Intel i3-N305 @ 1,8 GHz (8 core) |
| RAM | 8 GB | 8 GB |
| Sistem operasi | Windows 10 Pro 22H2 | Windows 11 |
| Peran pada grid | Grid umum 2 dan 4 node | Grid umum dan grid tambahan |

### 5.1.2 Grid dan Sumber Data

Grid umum dirancang untuk jumlah node 2 dan 4, difficulty 1–4, 10 blok per
run, dan tiga ulangan pada setiap kombinasi. Hasil Kibar yang tersedia berisi
24 run (`results/raw/kibar_20261129_221604.csv`); seluruh run mencapai target
dan berstatus `ok`. CSV grid Dzikra belum tersedia dalam `results/raw/`.

Grid tambahan Dzikra (8 node dan difficulty 5) juga belum tersedia sebagai
CSV pengukuran pada repo. Nilai-nilai dari simulasi awal tidak ditampilkan
sebagai hasil eksperimen.

### 5.1.3 Prosedur dan Keterbatasan Kondisi

Grid Kibar dijalankan dengan `bench.run_experiments` memakai 10 blok, 3
ulangan per kombinasi, jeda 5 detik antar-run, serta timeout 180 detik. Runner
mengukur waktu proses, sampling CPU, dan event JSONL dari setiap node.

Kondisi charger dan power plan saat pengukuran tidak tercatat. Pemeriksaan
setelah eksperimen pada laptop Kibar menunjukkan Windows menggunakan power
plan “Balanced”; hal ini tidak membuktikan power plan yang sama digunakan
saat pengambilan data. Oleh sebab itu, hasil tidak dinyatakan sebagai
pengukuran terkontrol pada mode “Best performance”.

## 5.2 Metode Pengolahan Data

CSV yang tersedia dibaca oleh `analysis.analyze`. Data dikelompokkan menurut
`(machine, nodes, difficulty)` dan dihitung rata-rata serta standar deviasi
untuk tiga run. Hasil yang saat ini tersimpan di `results/summary.csv`,
`results/tables.md`, dan `results/figures/` dibuat dari CSV Kibar yang
tersedia.

Definisi utama metrik:

- `throughput_bps = blocks_confirmed / total_time_s`;
- `avg_block_time_s = total_time_s / blocks_confirmed`;
- `avg_sync_latency_ms` adalah rata-rata selisih `t` event penerimaan dan
  `sent_at`;
- `forks_detected` adalah jumlah event penolakan blok saingan yang dicatat
  node, sehingga dapat menghitung penerimaan peer yang berbeda untuk blok
  orphan yang sama;
- `orphan_blocks` adalah estimasi jumlah blok ditambang yang tidak terwakili
  pada tinggi rantai terkonfirmasi, sesuai perhitungan runner;
- `cpu_avg_pct` adalah rata-rata pemakaian CPU sistem yang disampling setiap
  0,2 detik.

## 5.3 Hasil Grid Umum Kibar

Tabel berikut berisi rata-rata tiga ulangan Kibar. Nilai throughput
ditampilkan bersama standar deviasi. Semua 24 run berstatus `ok` dan tidak
ada timeout.

| Node | d | Throughput (blok/dtk) | Waktu/blok (dtk) | Latensi (ms) | Fork (kejadian/run) | Orphan (blok/run) |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 3,76 ± 0,02 | 0,266 | 4,70 | 1,67 | 1,00 |
| 2 | 2 | 3,77 ± 0,01 | 0,265 | 6,01 | 2,00 | 1,00 |
| 2 | 3 | 2,90 ± 0,64 | 0,358 | 43,81 | 3,67 | 3,00 |
| 2 | 4 | 1,08 ± 0,47 | 1,048 | 56,81 | 0,67 | 0,33 |
| 4 | 1 | 2,29 ± 0,70 | 0,461 | 18,69 | 26,67 | 8,67 |
| 4 | 2 | 2,43 ± 0,94 | 0,456 | 21,98 | 19,33 | 10,00 |
| 4 | 3 | 2,65 ± 0,47 | 0,386 | 35,47 | 25,67 | 8,67 |
| 4 | 4 | 1,09 ± 0,14 | 0,931 | 86,96 | 9,00 | 2,67 |

Pada dua node, throughput difficulty 1 dan 2 hampir sama, lalu turun pada
difficulty 3 dan 4. Pada empat node, throughput berubah lebih bervariasi dan
standar deviasinya relatif besar pada difficulty 1–3. Karena hanya tiga
ulangan, hasil tersebut menunjukkan variasi yang teramati, bukan bukti
perbedaan statistik yang signifikan.

### 5.3.1 Fork dan Orphan

Konfigurasi empat node mencatat lebih banyak event `fork_detected` serta
orphan pada grid ini daripada konfigurasi dua node. Fork dihitung sebagai
kejadian penolakan di penerima, bukan jumlah blok saingan unik. Satu blok
orphan dapat diterima oleh beberapa peer dan menghasilkan lebih dari satu
event. Angka fork karena itu tidak boleh ditafsirkan sebagai jumlah orphan.

### 5.3.2 Grafik

Grafik di `results/figures/` saat ini dibangun dari data Kibar yang ada.
Grafik perbandingan Kibar–Dzikra belum dapat menunjukkan perbandingan
pengukuran, karena belum ada CSV grid Dzikra. Setelah CSV tersebut tersedia,
jalankan ulang `analysis.analyze` dan `analysis.make_tables`.

## 5.4 Microbenchmark Core Dzikra

Bagian ini menggunakan pengukuran asli satu proses pada laptop Dzikra tanggal
25 November 2026, bukan hasil grid jaringan. Data mentahnya berada di
`results/microbench/`.

### 5.4.1 Laju Hash

| Pengukuran | Hash/detik |
|---|---:|
| Hash rate jendela pendek (20.000 hash) | 121.790 |
| Sustained, jendela 1 (200.000 hash) | 112.372 |
| Sustained, jendela 2 | 76.108 |
| Sustained, jendela 3 | 52.466 |
| Sustained, jendela 4 | 52.907 |
| Sustained, jendela 5 | 52.022 |

Hash rate pada jendela terakhir turun sekitar 57% dibanding hasil jendela
pendek. Ini konsisten dengan penurunan performa saat beban berkelanjutan,
tetapi tanpa pengukuran suhu dan frekuensi CPU tidak dapat dipastikan bahwa
penyebabnya hanya throttling termal.

### 5.4.2 Waktu Mining

| d | Rata-rata mining (s) | Std (s) | Attempts rata-rata | Ekspektasi `16^d` | Attempts/detik |
|---:|---:|---:|---:|---:|---:|
| 1 | 0,0004 | 0,0001 | 20 | 16 | 47.161 |
| 2 | 0,0037 | 0,0047 | 160 | 256 | 44.740 |
| 3 | 0,0722 | 0,0699 | 3.435 | 4.096 | 45.789 |
| 4 | 0,9431 | 0,4167 | 47.156 | 65.536 | 50.298 |
| 5 | 17,7495 | 9,7777 | 903.056 | 1.048.576 | 51.089 |

Jumlah attempts dan waktu mining berfluktuasi karena hasil PoW mengikuti
proses probabilistik. Tiga sampel per difficulty memberi gambaran awal, tetapi
belum cukup untuk estimasi statistik presisi. Pengukuran verifikasi yang
tersimpan berada pada kisaran puluhan mikrodetik, jauh lebih singkat daripada
mining difficulty 5 pada mesin tersebut.

## 5.5 Penggunaan CPU dan Proksi Energi

Rata-rata `cpu_avg_pct` seluruh run Kibar adalah sekitar 62,1%. Pada grid
Kibar, CPU per kombinasi berada pada rentang sekitar 40,0–80,1%. Persentase
CPU mengukur utilisasi sistem, bukan konsumsi energi listrik. Analisis energi
absolut memerlukan wattmeter atau sensor daya tervalidasi. Nilai CPU-detik
yang dihitung pipeline hanya proksi beban komputasi.

## 5.6 Perbandingan Lintas Laptop

Perbandingan empiris Kibar dan Dzikra belum dapat dibuat karena CSV grid
Dzikra tidak tersedia. Microbenchmark satu proses Dzikra tidak dapat
digunakan sebagai pengganti grid jaringan atau dibandingkan langsung dengan
grid Kibar. Tabel rasio serta grafik lintas mesin pada keluaran analisis akan
tetap kosong hingga data grid kedua laptop tersedia.

## 5.7 Keterbatasan dan Validitas

1. Grid Kibar hanya memiliki tiga ulangan untuk setiap kombinasi dan berjalan
   pada satu laptop menggunakan localhost.
2. Power plan dan status charger saat pengambilan data tidak tercatat.
3. Jumlah blok per run dibatasi 10; hasil throughput dapat sensitif terhadap
   waktu startup, sinkronisasi awal, grace period, dan variasi mining.
4. Event `fork_detected` adalah hitungan kejadian penerimaan blok saingan,
   bukan hitungan blok fork unik.
5. Tidak ada pengukuran daya listrik langsung; CPU dipakai hanya sebagai
   indikator utilisasi.
6. Grid pengukuran Dzikra belum tersedia, sehingga kesimpulan perbandingan
   perangkat keras harus menunggu data tersebut.
7. Microbenchmark Dzikra mengukur core satu proses, bukan performa jaringan
   multi-node.

## 5.8 Pekerjaan Lanjutan

1. Tambahkan CSV grid umum Dzikra ke `results/raw/`, lalu jalankan
   `python -m analysis.analyze` dan `python -m analysis.make_tables --out results/tables.md`.
2. Tinjau ulang grafik, tabel, dan bagian perbandingan setelah kedua mesin
   memiliki grid yang sama.
3. Lengkapi catatan kondisi eksperimen (charger, power plan, suhu/beban latar
   belakang) pada pengukuran berikutnya.
4. Jika hendak menyimpulkan konsumsi energi, lakukan pengukuran daya langsung
   dan bedakan hasilnya dari proksi CPU-detik.
