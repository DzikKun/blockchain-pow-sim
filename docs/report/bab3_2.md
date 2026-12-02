# BAB 3.2 — DESAIN JARINGAN DAN ARSITEKTUR NODE

> **Penulis bagian ini:** Kibar (kerangka awal), finalisasi: Dzikra
>
> **Berkas terkait:** `node/network.py`, `node/node.py`, `node/run.py`, `tests/test_node.py`

## 3.2.1 Arsitektur

Setiap node dijalankan sebagai proses Python tersendiri. Proses-proses tersebut
berkomunikasi melalui TCP pada `127.0.0.1`; setiap node memiliki satu server
listener dan mengirim pesan langsung ke port peer yang terdaftar.

```text
┌────────────────────┐       TCP / JSON newline       ┌────────────────────┐
│ Proses Node 0      │◄──────────────────────────────►│ Proses Node 1      │
│ node.run           │                                 │ node.run           │
│ ├─ Node            │                                 │ ├─ Node            │
│ ├─ Network         │                                 │ ├─ Network         │
│ └─ Blockchain/core │                                 │ └─ Blockchain/core │
└────────────────────┘                                 └────────────────────┘
           ▲                                                       ▲
           │                    ...                                │
           └───────────────────────────────────────────────────────┘
                     Proses node lain (jika ada)
```

Modul `node/run.py` mem-parsing argumen CLI dan membangun objek `Node`.
`node/node.py` mengatur mining, validasi blok, sinkronisasi rantai, serta
pencatatan event. `node/network.py` menyediakan server TCP dan fungsi
pengiriman/broadcast. Operasi blockchain dan Proof of Work menggunakan
antarmuka `core/`; node tidak mengimplementasikan ulang validasi blok.

## 3.2.2 Protokol Pesan

Satu pesan dikirim sebagai satu objek JSON yang diakhiri newline (`\n`).
Koneksi hanya menggunakan loopback. Server menggunakan `SO_REUSEADDR`, dan
setiap koneksi ditangani pada thread terpisah karena pekerjaan handler
didominasi I/O. Baca koneksi memiliki timeout 1,5 detik agar klien yang tidak
mengirim satu baris lengkap tidak menahan thread handler selamanya.

| Tipe | Isi utama | Fungsi |
|---|---|---|
| `NEW_BLOCK` | `block`, `sender`, `sent_at` | Menyebarkan blok yang selesai ditambang |
| `GET_CHAIN` | `sender` | Meminta salinan rantai lengkap |
| `CHAIN` | `chain`, `sender` | Mengirim rantai untuk sinkronisasi |
| `TX` | `tx` | Tipe transaksi yang disediakan protokol; belum diproses oleh simulasi |

`block` berisi serialisasi `Block.to_dict()`, sedangkan `chain` berisi daftar
blok dari `Blockchain.to_list()`. Nilai `sent_at` dicatat sebelum broadcast
dan diteruskan ke event penerimaan untuk menghitung latensi sinkronisasi.

## 3.2.3 Alur Mining dan Broadcast

Ketika proses dimulai, node lebih dahulu membuka listener dan meminta rantai
peer secara berkala selama sinkronisasi awal. Setelah itu node membuat blok
kandidat dari tip rantai lokal dan menambang pada proses node itu sendiri.
Tidak ada proses mining tambahan.

Jika sebuah blok valid dari peer diterima dan menyambung ke tip lokal, blok
ditambahkan, mining kandidat saat ini diminta berhenti, dan node melanjutkan
dari rantai yang sudah diperbarui. Jika mining lokal selesai terlebih dahulu,
node menambahkan bloknya sendiri dan mengirim `NEW_BLOCK` ke peer. Setiap
blok tetap diverifikasi oleh `core.Blockchain.add_block()` sebelum diterima.

## 3.2.4 Sinkronisasi dan Resolusi Fork

Pesan `NEW_BLOCK` yang tidak dapat ditambahkan menandakan node mungkin
tertinggal atau sedang berada pada cabang berbeda. Node mencatat
`fork_detected` untuk blok saingan dan meminta `CHAIN` kepada pengirim.
Rantai yang diterima dikonversi kembali menjadi objek `Block`, lalu
`Blockchain.replace_chain()` memvalidasi seluruh rantai sebelum penggantian.

Aturan pemilihan rantai mengikuti kontrak PC-001:

1. Rantai harus valid penuh.
2. Rantai yang lebih panjang menggantikan rantai lokal.
3. Jika panjang sama, rantai dengan hash blok terakhir yang lebih kecil
   secara leksikografis menjadi pemenang deterministik.

Setelah mencapai target blok, node tidak langsung keluar. Selama satu detik
node tetap melayani pesan, meminta rantai peer setiap 0,2 detik, dan
menerapkan aturan tie-break. Grace period ini memberi waktu bagi rantai
saingan pada ketinggian yang sama untuk tersebar ke semua node.

## 3.2.5 Logging dan Interpretasi Fork

Setiap event ditulis sebagai satu baris JSONL dengan waktu Unix dan ID node.
Event utama meliputi `block_mined`, `block_received`, `fork_detected`, dan
`chain_replaced`. Penulisan file dilindungi lock agar baris dari beberapa
handler tidak bercampur.

`fork_detected` menghitung kejadian blok saingan yang diterima dan ditolak,
bukan jumlah blok orphan unik. Satu blok orphan yang disebarkan ke beberapa
peer dapat menghasilkan satu event penolakan pada setiap peer. Karena itu,
jumlah event `fork_detected` dapat beberapa kali lebih tinggi daripada jumlah
orphan; metrik tersebut tidak dideduplikasi. `orphan_blocks` dihitung terpisah
dari selisih blok yang ditambang dan tinggi rantai yang terkonfirmasi.

## 3.2.6 Pengujian

`tests/test_node.py` menguji pengiriman/penerimaan pesan, penanganan peer yang
tidak tersedia, sinkronisasi rantai, dan penolakan blok dengan hash rusak.
Pengujian konvergensi menjalankan empat proses node sungguhan pada difficulty
3 dengan target 10 blok. Skenario ini diulang tiga kali dan membandingkan
serialisasi rantai akhir (`chain.to_list()`) dari keempat proses. Pada validasi
akhir 2 Desember 2026, ketiga ulangan menghasilkan rantai yang identik dan
seluruh 76 test lulus.
