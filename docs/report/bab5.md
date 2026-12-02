# BAB 5 — HASIL DAN ANALISIS

> **Penulis bagian ini:** Dzikra
>
> **Sumber data:** benchmark asli di `results/raw/`, terdiri dari 69 run:
> - `kibar_20261129_221604.csv` — 24 run (grid umum, laptop Kibar)
> - `dzikra_20261202_160657.csv` — 24 run (grid umum, laptop Dzikra)
> - `dzikra_20261202_161025.csv` — 12 run (8 node, difficulty 1–4)
> - `dzikra_20261202_161218.csv` — 9 run (difficulty 5)
>
> Seluruh run berstatus `ok` dan mencapai target 10 blok. Tidak ada run timeout
> atau error. Tabel pada bab ini dihasilkan `analysis/make_tables.py` dari
> `results/summary.csv`; grafik dihasilkan `analysis/analyze.py`.

## 5.1 Konfigurasi Eksperimen

### 5.1.1 Perangkat

| | Kibar | Dzikra |
|---|---|---|
| CPU | Intel i5-6200U @2,3 GHz (2 core/4 thread, 2016) | Intel i3-N305 @1,8 GHz (8 core) |
| RAM | 8 GB | 8 GB |
| OS | Windows 10 Pro 22H2 | Windows 11 25H2 |
| Python | 3.14.8 | 3.15.2 |
| GPU | Tanpa GPU diskrit | Tanpa GPU diskrit |
| Peran | Patokan terendah | Demo dan uji skala besar |

Perbedaan jumlah thread logis penting untuk membaca metrik CPU: pada Kibar,
100% berarti seluruh 4 thread logis terpakai, sedangkan pada Dzikra 100% berarti
seluruh 8 core terpakai. Karena itu persentase CPU **tidak dapat dibandingkan
langsung antar-mesin**; yang dapat dibandingkan adalah pola di dalam satu mesin.

### 5.1.2 Grid Eksperimen

| Grid | Node | Difficulty | Blok | Ulangan | Mesin |
|---|---|---|---|---|---|
| Umum | 2, 4 | 1, 2, 3, 4 | 10 | 3 | Kibar + Dzikra |
| Tambahan | 8 | 1, 2, 3, 4 | 10 | 3 | Dzikra |
| Tambahan | 2, 4, 8 | 5 | 10 | 3 | Dzikra |

Totalnya 23 kombinasi `(machine, nodes, difficulty)` dan 69 baris run.
Kibar tidak menjalankan 8 node maupun difficulty 5 agar bebannya tetap berada
di bawah kapasitas laptopnya.

### 5.1.3 Prosedur

Setiap run men-spawn N proses node pada localhost, menunggu seluruh node
mencapai `blocks_target`, lalu mengumpulkan event JSONL dan CSV. Pengaturan
yang dipakai:

- batas waktu 180 detik untuk difficulty 1–4 dan 240 detik untuk difficulty 5;
- jeda antar-run 5 detik (8 detik untuk difficulty 5);
- tiga ulangan per kombinasi;
- difficulty 5 dijalankan paling akhir agar panas CPU tidak memengaruhi
  pengukuran difficulty rendah.

Satu hal metodologis yang perlu ditegaskan: `total_time_s` mengukur **waktu
dinding seluruh run**, bukan hanya mining. Di dalamnya termasuk spawn proses,
sinkronisasi awal 1 detik, mining, dan **grace period 1 detik** setelah target
tercapai (PC-001). Karena itu throughput pada difficulty rendah tidak boleh
dibaca sebagai laju hash murni.

Status charger dan mode daya tidak dicatat ulang pada sesi benchmark ini,
sehingga hasil diperlakukan sebagai pengukuran pada kondisi apa adanya, bukan
benchmark terkalibrasi.

## 5.2 Metode Pengolahan Data

Seluruh CSV di `results/raw/` digabungkan dengan `pandas`. Untuk setiap
`(machine, nodes, difficulty)` dihitung rata-rata dan standar deviasi dari tiga
ulangan, lalu disimpan di `results/summary.csv`. Grafik dibuat oleh
`analysis/analyze.py` dengan judul dan label Bahasa Indonesia.

Metrik yang dianalisis:

- `throughput_bps` — blok terkonfirmasi per detik waktu dinding;
- `avg_block_time_s` — total waktu dibagi blok terkonfirmasi;
- `avg_sync_latency_ms` — rata-rata selisih waktu terima dan `sent_at`;
- `forks_detected` — jumlah kejadian saat blok masuk ditolak pada tinggi yang
  sama atau lebih tinggi dari tip lokal; satu blok dapat menghasilkan event di
  beberapa peer, sehingga bukan hitungan blok fork unik;
- `orphan_blocks` — estimasi `block_mined` dikurangi tinggi maksimum yang
  terkonfirmasi oleh runner; bukan identifikasi langsung setiap blok orphan;
- `cpu_avg_pct` — penggunaan CPU sistem rata-rata selama run;
- `cpu_seconds_proxy` — `cpu_avg_pct/100 × total_time_s`, proksi beban CPU
  ternormalisasi mesin, **bukan** core-detik dan bukan watt.

## 5.3 Hasil Grid Umum

### 5.3.1 Throughput, Waktu per Blok, dan Latensi

Nilai berikut adalah rata-rata 3 ulangan data asli. Notasi `d` menyatakan
difficulty.

| Mesin | Node | d | Throughput (blok/dtk) | Waktu/blok (dtk) | Latensi (ms) |
|---|---:|---:|---:|---:|---:|
| Kibar | 2 | 1 | 3,76 ± 0,02 | 0,266 | 4,70 |
| Kibar | 2 | 2 | 3,77 ± 0,01 | 0,265 | 6,01 |
| Kibar | 2 | 3 | 2,90 ± 0,64 | 0,358 | 43,81 |
| Kibar | 2 | 4 | 1,08 ± 0,47 | 1,048 | 56,81 |
| Kibar | 4 | 1 | 2,29 ± 0,70 | 0,461 | 18,69 |
| Kibar | 4 | 2 | 2,43 ± 0,94 | 0,456 | 21,98 |
| Kibar | 4 | 3 | 2,65 ± 0,47 | 0,386 | 35,47 |
| Kibar | 4 | 4 | 1,09 ± 0,14 | 0,931 | 86,96 |
| Dzikra | 2 | 1 | 3,98 ± 0,19 | 0,251 | 6,04 |
| Dzikra | 2 | 2 | 3,89 ± 0,18 | 0,258 | 6,32 |
| Dzikra | 2 | 3 | 3,51 ± 0,01 | 0,285 | 23,39 |
| Dzikra | 2 | 4 | 1,44 ± 0,20 | 0,705 | 76,26 |
| Dzikra | 4 | 1 | 2,87 ± 0,74 | 0,362 | 5,82 |
| Dzikra | 4 | 2 | 3,31 ± 0,75 | 0,315 | 5,54 |
| Dzikra | 4 | 3 | 3,47 ± 0,00 | 0,288 | 9,89 |
| Dzikra | 4 | 4 | 2,06 ± 0,17 | 0,488 | 90,44 |

Pola yang muncul berbeda dari model analitis awal. Pada difficulty 1–2,
throughput hanya sekitar **3,3–4,0 blok/detik** untuk dua node, bukan belasan
blok/detik. Sebabnya adalah biaya tetap per run: sinkronisasi awal 1 detik,
grace period 1 detik, spawn proses, dan validasi. Sepuluh blok selesai dalam
2,5–2,7 detik, sehingga kontribusi mining pada difficulty 1–2 hanya sebagian
kecil dari waktu tersebut.

Pada difficulty 3–4, biaya mining mulai terlihat. Dzikra dengan dua node turun
dari 3,51 menjadi 1,44 blok/detik, sedangkan Kibar turun lebih tajam dari 2,90
menjadi 1,08 blok/detik. Pada difficulty 4, tambahan proses justru membantu
Dzikra (1,44 → 2,06) karena hashing dapat dibagi ke lebih banyak core,
sedangkan Kibar hampir tidak berubah (1,08 → 1,09) karena 4 thread logisnya
sudah jenuh.

### 5.3.2 Grid Tambahan Dzikra (8 Node dan Difficulty 5)

| Node | d | Throughput (blok/dtk) | Waktu/blok (dtk) | Latensi (ms) | Fork | Orphan | CPU (%) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 5 | 0,135 ± 0,04 | 7,821 | 80,09 | 0,00 | 0,00 | 28,7 |
| 4 | 5 | 0,255 ± 0,04 | 3,976 | 82,55 | 1,33 | 0,33 | 50,9 |
| 8 | 5 | 0,294 ± 0,10 | 3,668 | 68,84 | 5,33 | 0,67 | 94,2 |
| 8 | 1 | 2,30 ± 0,01 | 0,434 | 7,83 | 20,00 | 1,33 | 22,4 |
| 8 | 2 | 2,30 ± 0,00 | 0,435 | 5,58 | 30,33 | 2,33 | 24,4 |
| 8 | 3 | 2,20 ± 0,00 | 0,454 | 4,66 | 72,00 | 10,00 | 25,8 |
| 8 | 4 | 1,89 ± 0,44 | 0,545 | 56,99 | 48,33 | 6,00 | 44,7 |

Pada difficulty 5, penambahan node menaikkan throughput dari 0,135 (2 node)
menjadi 0,255 (4 node) dan 0,294 (8 node) blok/detik, sekitar **2,2 kali** dari
2 ke 8 node. Kenaikannya sublinear: 4 kali jumlah node hanya memberi sekitar
2,2 kali throughput. Waktu blok turun dari 7,82 detik menjadi 3,67 detik.

Sebaliknya, pada difficulty 1–3 throughput 8 node (2,20–2,30) lebih rendah
daripada 2 node (3,51–3,98). Ketika mining sangat singkat, delapan proses hanya
menambah perebutan CPU dan overhead koordinasi. Pada difficulty 4, 8 node
(1,89) sedikit lebih rendah daripada 4 node (2,06), menandakan titik kejenuhan
mulai tercapai.

### 5.3.3 Fork dan Blok Orphan

| Mesin | Node | Fork d1 | Fork d3 | Fork d5 | Orphan d1 | Orphan d3 | Orphan d5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kibar | 2 | 1,67 | 3,67 | — | 1,00 | 3,00 | — |
| Kibar | 4 | 26,67 | 25,67 | — | 8,67 | 8,67 | — |
| Dzikra | 2 | 7,67 | 11,33 | 0,00 | 4,67 | 7,33 | 0,00 |
| Dzikra | 4 | 9,33 | 33,67 | 1,33 | 1,33 | 10,00 | 0,33 |
| Dzikra | 8 | 20,00 | 72,00 | 5,33 | 1,33 | 10,00 | 0,67 |

Dua pola terlihat. Pertama, **fork meningkat seiring jumlah node** pada
difficulty rendah: 8 node d3 menghasilkan 72 event fork per run, dibanding 11,3
pada 2 node. Kedua, **fork menurun tajam pada difficulty 5** (0–5,3 per run)
karena interval blok memanjang sehingga peluang dua node menemukan blok pada
ketinggian sama mengecil.

Angka fork perlu dibaca sebagai **kejadian**, bukan jumlah blok unik. Setiap
blok orphan disiarkan ke seluruh peer, dan setiap peer yang menolaknya mencatat
satu event. Karena itu jumlah event kira-kira sebanding dengan
`(jumlah node − 1) × orphan`:

- 8 node d3: 7 × 10 = 70, teramati 72;
- 4 node d3: 3 × 10 = 30, teramati 33,7;
- 2 node d3: 1 × 7,3 = 7,3, teramati 11,3. Perbedaan ini menegaskan bahwa
  event fork bukan hitungan orphan unik dan dapat mencakup blok tertunda atau
  blok saingan lain yang ditolak saat tip lokal belum sama.

Hubungan ini penting agar angka fork 8 node tidak disalahartikan sebagai
ketidakstabilan tujuh kali lipat. Jumlah blok orphan-nya sendiri hanya 10 dari
sekitar 20 blok yang ditambang per run (10 masuk rantai final, 10 gugur).

## 5.4 Pengaruh Difficulty

![Waktu per blok vs difficulty](../../results/figures/fig1_waktu_blok_vs_difficulty.png)

Gambar 5.1 menunjukkan waktu per blok terhadap difficulty. Skala log dipakai
pada kedua panel karena rentangnya melewati lebih dari satu orde magnitudo.
Pada difficulty 1–2, waktu blok hampir datar (0,25–0,26 detik untuk dua node)
karena didominasi biaya tetap. Kenaikan baru terasa pada difficulty 3–4, lalu
melonjak pada difficulty 5.

Kenaikan dari d4 ke d5 di Dzikra adalah 11,1 kali (2 node), 8,1 kali (4 node),
dan 6,7 kali (8 node). Angka ini **lebih kecil dari 16 kali** yang diharapkan
untuk satu penambang, karena waktu blok di sini adalah waktu dinding sampai
salah satu dari N penambang menemukan blok. Semakin banyak penambang, semakin
besar peluang salah satunya menemukan blok lebih cepat; yang membatasi kemudian
adalah perebutan core. Pada Kibar, kenaikan d3→d4 hanya sekitar 2,4–2,9 kali
karena 4 thread logisnya cepat jenuh, sehingga penambahan difficulty tidak
sepenuhnya diterjemahkan menjadi penambahan hash rate efektif.

Implikasi praktisnya tetap sama: **kenaikan difficulty baru terasa setelah
biaya mining melampaui biaya tetap**. Pada data ini ambang tersebut berada di
sekitar difficulty 4.

## 5.5 Pengaruh Jumlah Node

![Throughput vs jumlah node](../../results/figures/fig2_throughput_vs_nodes.png)

Gambar 5.2 memperlihatkan bahwa pengaruh jumlah node sangat bergantung pada
difficulty:

- **Difficulty 1–3:** throughput justru menurun saat node ditambah
  (Dzikra: 3,98 → 2,87 untuk d1; 3,51 → 3,47 → 2,20 untuk d3). Mining hanya
  memerlukan puluhan milidetik, sehingga spawn proses, sinkronisasi awal,
  grace period, dan koordinasi mendominasi.
- **Difficulty 4:** throughput relatif datar. Dzikra 1,44 (2 node) → 2,06
  (4 node) → 1,89 (8 node). Empat node adalah titik terbaik; delapan node
  mulai mengalami kejenuhan.
- **Difficulty 5:** throughput naik 0,135 → 0,255 → 0,294, sekitar 2,2 kali
  dari 2 ke 8 node. Di sini penambahan hash power benar-benar bermanfaat
  karena beban mining jauh melampaui overhead.

Hasil ini adalah manifestasi konkret dari *diminishing returns*: skalabilitas
horizontal hanya membantu ketika pekerjaan paralelnya cukup besar. Ketika
pekerjaan per blok kecil, menambah proses hanya menambah biaya koordinasi.

## 5.6 Latensi Sinkronisasi

![Latensi vs jumlah node](../../results/figures/fig3_latensi_vs_nodes.png)

Latensi pada simulasi localhost berada pada rentang **4,7–90,4 ms**. Pada
difficulty 1–2 nilainya kecil (4,7–6,3 ms untuk dua node), lalu meningkat
seiring difficulty: 4,7–43,8 ms pada d3 dan 57–90 ms pada d4. Pada d5 nilainya
68,8–82,5 ms.

Karena jaringan hanya loopback, kenaikan ini bukan biaya pengiriman paket.
Penyebab utamanya adalah **penjadwalan CPU**: saat seluruh core dipakai mining,
thread penanganan pesan dan pencatatan log tertunda. Dengan kata lain, latensi
yang terukur adalah waktu tunggu di sisi penerima, bukan latensi jaringan.

Meskipun kecil secara absolut, latensi ini penting secara relatif. Pada
difficulty 1, waktu blok sekitar 250 ms sehingga latensi 6 ms setara sekitar
2,4% interval blok. Pada difficulty 5, waktu blok beberapa detik sehingga
latensi menjadi tidak signifikan. Artinya, **semakin cepat rantai berproduksi,
semakin besar porsi waktu yang dipakai untuk koordinasi**.

## 5.7 Perbandingan Kibar vs Dzikra

![Perbandingan Kibar vs Dzikra](../../results/figures/fig5_kibar_vs_dzikra.png)

| Node | d | Throughput Kibar | Throughput Dzikra | Rasio Dzikra/Kibar |
|---:|---:|---:|---:|---:|
| 2 | 1 | 3,76 | 3,98 | 1,06 |
| 2 | 2 | 3,77 | 3,89 | 1,03 |
| 2 | 3 | 2,90 | 3,51 | 1,21 |
| 2 | 4 | 1,08 | 1,44 | 1,33 |
| 4 | 1 | 2,29 | 2,87 | 1,25 |
| 4 | 2 | 2,43 | 3,31 | 1,36 |
| 4 | 3 | 2,65 | 3,47 | 1,31 |
| 4 | 4 | 1,09 | 2,06 | 1,89 |

Dzikra lebih cepat pada semua kombinasi grid umum, dengan rasio 1,03–1,89.
Perbedaan paling jelas muncul pada **difficulty 4 dengan 4 node**: Dzikra
sekitar 1,89 kali lebih cepat. Ini masuk akal karena i3-N305 memiliki 8 core
sehingga empat proses mining dapat berjalan paralel, sedangkan i5-6200U hanya
punya 2 core/4 thread dan harus membagi kapasitas ke empat proses.

Pada difficulty 1–2 rasio berada di 1,03–1,36 karena hasil masih banyak
dipengaruhi biaya tetap dan variasi antar-run, bukan semata kekuatan CPU. Pola
ini menegaskan bahwa perbedaan perangkat keras hanya terlihat jelas ketika
beban mining cukup besar untuk menutupi overhead.

## 5.8 Penggunaan CPU dan Energi

![CPU vs difficulty](../../results/figures/fig6_cpu_vs_difficulty.png)

| Mesin | Node | CPU d1 (%) | CPU d5 (%) | CPU-detik d1 | CPU-detik d5 |
|---|---:|---:|---:|---:|---:|
| Kibar | 2 | 45,35 | — | 1,21 | — |
| Kibar | 4 | 80,14 | — | 3,69 | — |
| Dzikra | 2 | 15,74 | 28,69 | 0,40 | 22,44 |
| Dzikra | 4 | 12,75 | 50,88 | 0,46 | 20,23 |
| Dzikra | 8 | 22,42 | 94,22 | 0,97 | 34,57 |

Pada data asli, penggunaan CPU ditentukan oleh **duty cycle mining**, bukan
sekadar jumlah node. Pada difficulty 1, delapan node hanya memakai 22,4% CPU
Dzikra karena sebagian besar run dihabiskan untuk sinkronisasi dan grace
period, sementara mining per blok hanya puluhan milidetik. Pada difficulty 5,
delapan node memakai 94,2% CPU karena seluruh core dipakai hashing hampir
sepanjang run.

Perbandingan antar-mesin harus hati-hati. Kibar 4 node d1 tercatat 80,1%,
tetapi itu adalah 80% dari 4 thread logis (sekitar 3,2 thread), sedangkan
Dzikra 8 node d5 tercatat 94,2% dari 8 core (sekitar 7,5 core). Persentase yang
lebih tinggi belum tentu berarti kerja absolut yang lebih besar.

Proksi CPU-detik juga perlu dibaca sebagai **persen-CPU-detik ternormalisasi
mesin**, bukan core-detik. Pada Dzikra, d5 8 node menghasilkan 34,57 satuan,
lebih tinggi daripada d5 2 node (22,44), meskipun wall-clock-nya lebih pendek.
Artinya, konfigurasi 8 node menyelesaikan 10 blok lebih cepat tetapi membakar
lebih banyak kerja CPU total, sebagian karena blok orphan ikut ditambang. Ini
adalah trade-off throughput versus efisiensi, bukan klaim energi.

Angka ini adalah proksi, bukan pengukuran watt. Untuk klaim energi yang lebih
kuat diperlukan pengukuran daya listrik eksternal atau pembacaan sensor daya
CPU.

## 5.9 Pengukuran Tambahan: Hash Rate dan Throttling (Data Asli)

> Bagian ini adalah pengukuran terpisah dari grid jaringan. Pengukuran dilakukan
> pada 25 November 2026 di laptop Dzikra (Intel i3-N305, Windows 11, Python
> 3.15.2) memakai `analysis/microbench_core.py`, satu proses, tanpa proses
> mining lain. Charger dan power mode tidak diverifikasi ulang pada sesi ini,
> sehingga angka bersifat indikatif untuk mesin tersebut.

### 5.9.1 Laju Hash Mentah dan Berkelanjutan

| Pengukuran | Hash/detik |
|---|---:|
| Hash mentah jendela pendek (20.000 hash) | 121.790 |
| Berkelanjutan jendela 1 (200.000 hash) | 112.372 |
| Berkelanjutan jendela 2 | 76.108 |
| Berkelanjutan jendela 3 | 52.466 |
| Berkelanjutan jendela 4 | 52.907 |
| Berkelanjutan jendela 5 | 52.022 |

Laju hash turun sekitar **57%** dari kondisi awal ke kondisi stabil, dan
bertahan di sekitar **52.000 hash/detik** setelah dua jendela. Pola ini
konsisten dengan penurunan performa saat beban penuh berkelanjutan, tetapi
suhu dan frekuensi CPU tidak dicatat sehingga penyebab termal/daya tidak dapat
dipastikan. Benchmark berdurasi panjang sebaiknya tidak mengandalkan angka hash
rate jendela pendek; laju stabil lebih relevan.

### 5.9.2 Waktu Mining per Difficulty

Diukur setelah CPU berada pada kondisi stabil (tiga sampel per difficulty):

| d | Waktu mining (s) | Std (s) | Attempts rata-rata | Teori 16^d | Attempts/detik | Verifikasi (µs) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0,0004 | 0,0001 | 20 | 16 | 47.161 | 19,55 |
| 2 | 0,0037 | 0,0047 | 160 | 256 | 44.740 | 20,11 |
| 3 | 0,0722 | 0,0699 | 3.435 | 4.096 | 45.789 | 31,23 |
| 4 | 0,9431 | 0,4167 | 47.156 | 65.536 | 50.298 | 19,56 |
| 5 | 17,7495 | 9,7777 | 903.056 | 1.048.576 | 51.089 | 20,42 |

Data mentah: `results/microbench/dzikra_microbench_20261125_175634.csv` dan
`results/microbench/dzikra_microbench_sustained_20261125_175634.csv`.

Temuan:

1. **Difficulty 3 hanya sekitar 0,07 detik** pada kondisi throttled, jauh di
   bawah batas 2 detik yang ditargetkan. Pada kondisi burst, nilainya sekitar
   0,03 detik.
2. **Difficulty 4 memerlukan sekitar 0,94 detik**, dan **difficulty 5 sekitar
   17,7 detik** untuk satu blok di satu proses. Ini menegaskan bahwa d5 adalah
   bottleneck utama eksperimen.
3. **Standar deviasi d5 mencapai 55% dari rata-rata.** Nilai ini wajar karena
   jumlah percobaan mengikuti distribusi geometrik; satu blok bisa selesai jauh
   lebih cepat atau lebih lambat. Pengukuran satu blok tidak dapat diandalkan;
   harus dirata-ratakan.
4. **Waktu verifikasi hanya sekitar 20 mikrodetik**, hampir enam orde
   magnitudo lebih murah daripada mining d5. Ini mendukung asumsi bahwa
   validasi blok di jaringan bukan bottleneck; mining yang mendominasi.

Angka satu-proses ini konsisten dengan grid: d5 2 node pada jaringan
menghasilkan waktu blok 7,8 detik, lebih pendek daripada 17,7 detik karena dua
penambang berbagi pekerjaan dan blok pertama dari salah satunya langsung
dipakai.

### 5.9.3 Implikasi untuk Benchmark Jaringan

Dengan laju stabil sekitar 52.000 hash/detik per proses:

- **d5 dengan 2 node:** total ~104.000 hash/detik, satu blok butuh rata-rata
  ~10 detik, sehingga 10 blok memerlukan sekitar **100 detik**. Ini dekat
  dengan hasil terukur 55–97 detik.
- **d5 dengan 8 node:** sekitar 25 detik jika ideal; hasil terukur 24–47 detik,
  melambat karena perebutan core dan fork.
- Karena variansi geometrik, peluang total waktu melewati batas tetap ada.
  Karena itu timeout 240 detik dan jeda 8 detik dipertahankan.

## 5.10 Pembahasan

Empat temuan utama dari data asli:

1. **Biaya tetap mendominasi difficulty rendah.** Sinkronisasi awal 1 detik dan
   grace period 1 detik membuat throughput d1–d3 hanya 2,2–4,0 blok/detik,
   meskipun mining satu blok hanya puluhan milidetik. Angka throughput pada
   difficulty rendah lebih tepat dibaca sebagai throughput *end-to-end run*,
   bukan laju hashing.
2. **Efek difficulty bersifat ambang.** Selama biaya mining di bawah biaya
   tetap, kenaikan difficulty tidak banyak mengubah throughput. Setelah ambang
   terlampaui (d4–d5), waktu blok naik tajam. Kenaikan d4→d5 mencapai 6,7–11,1
   kali pada Dzikra, lebih kecil dari 16 kali karena beberapa penambang bekerja
   paralel.
3. **Skalabilitas node bergantung pada beban.** Menambah node bermanfaat pada
   difficulty 5 (sekitar 2,2 kali dari 2 ke 8 node), datar pada difficulty 4,
   dan justru merugikan pada difficulty 1–3. Ini adalah manifestasi konkret
   dari hukum Amdahl pada sistem terdistribusi: bagian serial dan overhead
   koordinasi membatasi percepatan.
4. **Ada trade-off antara throughput dan stabilitas rantai.** Konfigurasi
   banyak node pada difficulty rendah menghasilkan event fork terbanyak
   (8 node d3: 72 event, 10 orphan) tetapi throughput-nya tidak lebih tinggi.
   Konfigurasi difficulty tinggi lebih stabil (d5 8 node: 5,3 event, 0,67
   orphan) tetapi jauh lebih lambat dan menuntut CPU lebih lama.

Untuk pemakaian nyata, konfigurasi yang seimbang bukan yang throughput-nya
paling tinggi, melainkan yang mampu mempertahankan laju blok cukup tinggi
tanpa fork berlebihan. Pada data ini, **d4 dengan 4 node** memberi titik
tengah yang menarik: 2,06 blok/detik, 3,67 orphan per run, dan latensi 90 ms.
Jika prioritasnya latensi dan kesederhanaan, **d3 dengan 2 node** memberi 3,51
blok/detik dengan 7,33 orphan dan latensi 23 ms. Tidak ada satu konfigurasi
yang unggul di semua metrik.

## 5.11 Keterbatasan dan Validitas

1. **Throughput mencakup biaya tetap.** `total_time_s` memasukkan spawn,
   sinkronisasi awal 1 detik, dan grace period 1 detik. Perbandingan dengan
   sistem lain harus memakai definisi waktu yang sama.
2. **Satu mesin, localhost.** Tidak ada latensi jaringan nyata, packet loss,
   atau perbedaan jam antar-mesin. Latensi yang terukur lebih mencerminkan
   penjadwalan CPU daripada jaringan.
3. **Jumlah blok per run kecil (10).** Variasi acak mining cukup besar;
   standar deviasi throughput d4 2 node mencapai 0,47 dari rata-rata 1,08
   (sekitar 44%).
4. **Tiga ulangan.** Cukup untuk melihat tren, tetapi belum memadai untuk uji
   statistik yang kuat.
5. **Persentase CPU tidak sebanding antar-mesin.** Kibar punya 4 thread logis,
   Dzikra 8 core. Perbandingan CPU hanya valid di dalam satu mesin.
6. **CPU-detik adalah proksi.** Nilainya adalah persen-CPU-detik ternormalisasi,
   bukan core-detik, dan bukan pengukuran watt.
7. **Node berbagi CPU.** Penambahan node di satu laptop tidak setara dengan
   penambahan mesin fisik; perebutan core dan cache memengaruhi hasil.
8. **`fork_detected` menghitung event.** Angkanya kira-kira
   `(node − 1) × orphan`, sehingga tidak bisa dibandingkan langsung antar
   jumlah node tanpa normalisasi.
9. **Difficulty 5 hanya di Dzikra.** Tidak ada pembanding d5 di laptop Kibar,
   sehingga klaim lintas perangkat untuk d5 tidak didukung data.
10. **Status charger dan mode daya tidak tercatat.** Hasil tidak boleh disebut
    sebagai benchmark terkalibrasi pada mode daya tertentu.

## 5.12 Ketersediaan Data dan Reproduksibilitas

Seluruh angka pada bab ini dapat direproduksi dari empat CSV di `results/raw/`.
Perintah yang dipakai:

```powershell
# Grid umum (2 dan 4 node, d1-d4)
python -m bench.run_experiments --machine dzikra --nodes 2,4 --difficulty 1,2,3,4 --blocks 10 --runs 3 --pause 5 --timeout 180

# Grid tambahan 8 node
python -m bench.run_experiments --machine dzikra --nodes 8 --difficulty 1,2,3,4 --blocks 10 --runs 3 --pause 5 --timeout 180

# Difficulty 5 (paling akhir)
python -m bench.run_experiments --machine dzikra --nodes 2,4,8 --difficulty 5 --blocks 10 --runs 3 --pause 8 --timeout 240

# Agregasi + grafik + tabel
python -m analysis.analyze --raw-dir results/raw
python -m analysis.make_tables --summary results/summary.csv --out results/tables.md
```

Keterbatasan utama yang harus diingat saat mengutip bab ini: hasil berlaku
untuk simulasi localhost, 10 blok per run, tiga ulangan, dan konfigurasi
perangkat yang tercantum di Bagian 5.1.1.
