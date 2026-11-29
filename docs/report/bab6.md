# BAB 6 — KESIMPULAN DAN SARAN

> **Penulis bagian ini:** Kibar
>
> **Cakupan data:** grid umum pada laptop Kibar, 24 run di
> `results/raw/kibar_20261129_221604.csv`

## 6.1 Kesimpulan

1. Simulasi berhasil menjalankan grid umum Kibar yang terdiri dari 2 dan 4
   proses node, difficulty 1–4, 10 blok per run, serta tiga ulangan per
   kombinasi. Seluruh 24 run berstatus `ok` dan mencapai target 10 blok.
2. Pada dua node, rata-rata throughput untuk difficulty 1–4 berturut-turut
   adalah 3,755; 3,774; 2,900; dan 1,078 blok/detik. Pada empat node,
   throughputnya 2,295; 2,432; 2,650; dan 1,086 blok/detik. Penambahan node
   tidak otomatis menaikkan throughput pada seluruh difficulty. Pada
   difficulty 1–2 overhead proses dan koordinasi terlihat lebih dominan,
   sedangkan pada difficulty 4 hasil rata-rata kedua konfigurasi hampir sama.
3. Rata-rata latensi sinkronisasi dari seluruh run adalah sekitar 34,3 ms.
   Pada konfigurasi empat node, latensi per kombinasi berkisar 18,7–87,0 ms,
   lebih tinggi daripada konfigurasi dua node pada grid ini. Jumlah peer dan
   perebutan sumber daya prosesor dapat menambah biaya koordinasi.
4. Seluruh run menghasilkan total 266 event `fork_detected` dan 106 orphan
   menurut metrik runner. Nilai event fork bukan jumlah orphan unik: satu blok
   saingan dapat diterima dan ditolak oleh beberapa peer, sehingga dicatat
   beberapa kali. Metrik tersebut harus dibaca sebagai jumlah kejadian
   penerimaan blok saingan, bukan jumlah blok berbeda.
5. Pengujian empat proses pada difficulty 3 dan target 10 blok berhasil
   menghasilkan rantai akhir yang identik pada tiga ulangan. Grace period
   satu detik setelah target memungkinkan node bertukar rantai dan
   menerapkan tie-break PC-001 untuk rantai sama panjang. Pengujian ini
   melengkapi hasil grid, tetapi tidak menggantikan kebutuhan demo manual.
6. Persentase CPU rata-rata pada CSV adalah 62,1%. Ini merupakan indikator
   utilisasi CPU yang diukur `psutil`, bukan pengukuran konsumsi listrik.
   Data ini tidak cukup untuk menyimpulkan energi dalam joule atau watt-jam.

Kesimpulan angka pada bab ini terbatas pada pengukuran laptop Kibar dan grid
umum. Perbandingan perangkat Kibar dengan Dzikra serta kesimpulan lintas
perangkat perlu menunggu CSV asli Dzikra. Hasil uji Dzikra atau data dummy
tidak digabungkan ke angka Kibar di atas.

## 6.2 Keterbatasan

- Hanya ada tiga ulangan untuk setiap kombinasi; hasil mining bersifat
  probabilistik dan variasi antarrun masih tampak, khususnya pada difficulty
  3–4.
- Pengukuran dilakukan pada satu laptop Windows dan localhost. Hasil ini tidak
  mewakili latensi jaringan antar-komputer atau performa jaringan internet.
- `cpu_avg_pct` mengukur pemakaian prosesor sistem, bukan energi listrik
  secara langsung.
- Mode daya dan status charger saat pengambilan data tidak tercatat. Pada
  pemeriksaan ulang, Windows menunjukkan mode “Balanced”; hasil ini tidak
  boleh dianggap sebagai benchmark yang terkonfirmasi berjalan pada
  “Best performance”.
- Nilai `fork_detected` menghitung event per penerimaan peer. Angka ini tidak
  dapat diperlakukan sebagai hitungan fork atau blok orphan unik.
- Grace period memperpanjang waktu proses setelah target blok tercapai untuk
  memberi kesempatan konvergensi. Durasi ini termasuk dalam `total_time_s`
  runner.

## 6.3 Saran

1. Lengkapi perbandingan dengan menjalankan grid umum yang sama pada laptop
   Dzikra, lalu analisis kedua CSV dengan metode dan definisi metrik yang
   konsisten.
2. Laporkan variasi tiga ulangan bersama rata-rata; bila waktu memungkinkan,
   tambahkan ulangan untuk mengurangi pengaruh variasi mining.
3. Untuk studi energi, ukur konsumsi daya dengan alat ukur daya atau sensor
   yang tervalidasi. Jangan mengonversi persentase CPU langsung menjadi watt.
4. Untuk pengujian lebih realistis, jalankan node pada beberapa komputer dan
   ukur latensi jaringan di luar localhost, dengan tetap membedakan hasilnya
   dari eksperimen satu-laptop.
