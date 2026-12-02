# BAB 6 — KESIMPULAN DAN SARAN

> **Penulis bagian ini:** Kibar (kerangka awal), finalisasi dan revisi data: Dzikra
>
> **Cakupan data:** 69 run asli — 24 run grid umum laptop Kibar
> (`kibar_20261129_221604.csv`), 24 run grid umum Dzikra
> (`dzikra_20261202_160657.csv`), 12 run 8 node
> (`dzikra_20261202_161025.csv`), dan 9 run difficulty 5
> (`dzikra_20261202_161218.csv`). Seluruh run berstatus `ok`, mencapai target
> 10 blok, dan tidak ada run yang timeout.

## 6.1 Kesimpulan

1. Simulasi berhasil menjalankan 69 run pada dua laptop: grid umum (2 dan 4
   node, difficulty 1–4) di Kibar dan Dzikra, grid 8 node di Dzikra, serta
   grid difficulty 5 di Dzikra. Setiap kombinasi diulang tiga kali dengan
   target 10 blok per run.
2. Pada laptop Kibar, throughput dua node untuk difficulty 1–4 berturut-turut
   adalah 3,755; 3,774; 2,900; dan 1,078 blok/detik. Pada empat node nilainya
   2,295; 2,432; 2,650; dan 1,086 blok/detik. Penambahan node tidak otomatis
   menaikkan throughput: pada difficulty 1–2 overhead proses dan koordinasi
   lebih dominan, sedangkan pada difficulty 4 hasil kedua konfigurasi hampir
   sama.
3. Pada laptop Dzikra, grid umum yang sama menghasilkan throughput yang lebih
   tinggi di semua kombinasi, dengan rasio 1,03–1,89 kali terhadap Kibar.
   Selisih terbesar ada pada 4 node difficulty 4: 2,057 berbanding 1,086
   blok/detik (1,89 kali). Pola ini konsisten dengan perbedaan perangkat
   keras — i3-N305 memiliki 8 core, sedangkan i5-6200U hanya 2 core/4 thread.
   Pada difficulty 1–2 rasio hanya 1,03–1,36 karena biaya tetap (spawn proses,
   sinkronisasi awal 1 detik, dan grace period 1 detik) mendominasi.
4. Grid tambahan Dzikra menunjukkan skalabilitas baru terasa ketika beban
   mining cukup besar. Pada difficulty 5, throughput naik dari 0,135 (2 node)
   menjadi 0,255 (4 node) dan 0,294 (8 node) blok/detik, sekitar 2,2 kali dari
   2 ke 8 node. Sebaliknya, pada difficulty 1–3 throughput 8 node
   (2,20–2,30 blok/detik) lebih rendah daripada 2 node (3,51–3,98), karena
   delapan proses hanya menambah perebutan CPU dan overhead koordinasi.
5. Rata-rata latensi sinkronisasi dari seluruh 69 run adalah sekitar 35,0 ms,
   dengan rentang per kombinasi 4,7–90,4 ms. Karena seluruh node berjalan di
   localhost, kenaikan latensi bukan disebabkan pengiriman paket, melainkan
   penjadwalan CPU: saat semua core dipakai mining, thread penerima pesan dan
   penulis log tertunda. Pada difficulty rendah latensi ini setara sekitar
   2,4% interval blok, sedangkan pada difficulty 5 pengaruhnya kecil.
6. Total tercatat 266 event `fork_detected` dan 106 orphan pada 24 run Kibar,
   serta 840 event dan 174 orphan pada 45 run Dzikra. Angka ini adalah jumlah
   kejadian, bukan jumlah blok unik: satu blok orphan yang disiarkan ke semua
   peer dapat dicatat sekali oleh setiap peer yang menolaknya. Karena itu
   `fork_detected` kira-kira sebanding dengan `(jumlah node − 1) × orphan`;
   sebagai contoh, 8 node difficulty 3 menghasilkan 72 event untuk 10 orphan
   (7 × 10 = 70). Angka tersebut tidak boleh dibaca sebagai ketidakstabilan
   tujuh kali lipat.
7. Pengujian konvergensi empat proses pada difficulty 3 dan target 10 blok
   menghasilkan rantai akhir yang identik pada tiga ulangan (3/3). Grace
   period satu detik setelah target tercapai memberi kesempatan node bertukar
   rantai, sedangkan tie-break PC-001 menyelesaikan rantai sama panjang secara
   deterministik. Tanpa grace period, tie-break saja tidak cukup (0/3
   identik), sehingga keduanya harus dipakai bersama.
8. Persentase CPU rata-rata adalah 62,1% pada run Kibar dan 28,6% pada run
   Dzikra, tetapi angka ini **tidak dapat dibandingkan langsung antar-mesin**:
   100% pada Kibar berarti seluruh 4 thread logis terpakai, sedangkan pada
   Dzikra berarti seluruh 8 core terpakai. Penggunaan CPU ditentukan oleh
   *duty cycle* mining — 8 node difficulty 1 hanya memakai 22,4% CPU Dzikra,
   sedangkan 8 node difficulty 5 memakai 94,2%. Angka ini adalah indikator
   beban prosesor, bukan pengukuran energi.

Dengan demikian, empat kesimpulan utama berlaku untuk 69 run asli pada dua
laptop: (a) biaya tetap mendominasi difficulty rendah sehingga throughput
harus dibaca sebagai throughput *end-to-end*, bukan laju hash murni;
(b) pengaruh difficulty bersifat ambang — baru terasa setelah biaya mining
melampaui biaya tetap, yaitu di sekitar difficulty 4; (c) skalabilitas jumlah
node bergantung pada beban dan mulai jenuh di difficulty 4, sementara pada
difficulty 5 penambahan node masih bermanfaat; dan (d) terdapat trade-off
antara throughput dan stabilitas rantai, karena konfigurasi banyak node pada
difficulty rendah menghasilkan event fork terbanyak tanpa throughput yang
lebih tinggi. Hasil ini tidak boleh dibaca sebagai benchmark energi
terkalibrasi.

## 6.2 Keterbatasan

- Hanya ada tiga ulangan untuk setiap kombinasi. Mining bersifat
  probabilistik dan variasi antarrun masih tampak, khususnya pada difficulty
  3–4. Sebagai contoh, throughput 2 node difficulty 4 di Kibar adalah
  1,078 ± 0,467 blok/detik (variasi sekitar 43%).
- Pengukuran dilakukan pada satu laptop per mesin dan seluruh node berjalan
  di localhost. Hasil ini tidak mewakili latensi jaringan antar-komputer,
  packet loss, atau perbedaan jam antar-node.
- `cpu_avg_pct` mengukur pemakaian prosesor sistem, bukan energi listrik
  langsung. `cpu_seconds_proxy` juga hanya persen-CPU-detik ternormalisasi
  mesin, bukan core-detik dan bukan watt.
- Persentase CPU tidak sebanding antar-mesin karena jumlah thread logis
  berbeda (Kibar 4, Dzikra 8). Perbandingan CPU hanya valid di dalam satu
  mesin.
- Mode daya dan status charger saat pengambilan data tidak tercatat. Pada
  pemeriksaan ulang, Windows di laptop Kibar menunjukkan mode “Balanced”;
  hasil ini tidak boleh dianggap sebagai benchmark terkonfirmasi pada mode
  “Best performance”.
- `fork_detected` menghitung event per penerimaan peer. Angka ini tidak dapat
  diperlakukan sebagai hitungan fork atau blok orphan unik.
- Grace period satu detik termasuk dalam `total_time_s`, sehingga throughput
  pada difficulty rendah adalah throughput end-to-end run, bukan laju hashing.
- Difficulty 5 hanya diukur di laptop Dzikra. Tidak ada pembanding difficulty
  5 di laptop Kibar, sehingga klaim lintas perangkat untuk d5 tidak didukung
  data.
- Setiap run hanya menargetkan 10 blok. Jumlah ini cukup untuk melihat tren,
  tetapi belum memadai untuk uji statistik yang kuat atau untuk mengamati
  perilaku jangka panjang seperti pertumbuhan rantai dan pemanasan CPU yang
  stabil.

## 6.3 Saran

1. Tambah jumlah ulangan (misalnya 5–10) pada difficulty 4–5 untuk
   mempersempit variasi geometrik mining. Pada pengukuran satu proses,
   standar deviasi waktu mining difficulty 5 mencapai sekitar 55% dari
   rata-rata, sehingga satu blok tidak dapat diandalkan sebagai sampel.
2. Jalankan node pada beberapa komputer fisik dan ukur latensi jaringan di
   luar localhost, dengan tetap memisahkan hasilnya dari eksperimen satu
   mesin. Skenario ini juga dapat menguji packet loss dan perbedaan jam
   antar-node.
3. Untuk studi energi, ukur konsumsi daya dengan alat ukur daya atau sensor
   yang tervalidasi. Jangan mengonversi persentase CPU langsung menjadi watt
   atau joule.
4. Untuk pengujian beban yang lebih realistis, tambahkan transaksi acak dan
   perbesar jumlah blok per run. Transaksi akan menguji biaya validasi dan
   ukuran pesan, sedangkan run yang lebih panjang memungkinkan pengamatan
   *steady state* setelah CPU mengalami throttling.
5. Jika ingin memisahkan pengaruh paralelisme dari pengaruh jaringan, bandingkan
   mining single-process (konfigurasi saat ini) dengan mining multi-process per
   node pada jumlah core yang sama. Perbandingan ini akan menunjukkan seberapa
   besar percepatan berasal dari hash power dan seberapa besar dari penjadwalan
   proses.
