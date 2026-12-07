## 6.3 Evaluasi Beban Komputasi

Evaluasi beban komputasi dilakukan bersamaan dengan pengujian **60 kueri data uji** pada lingkungan uji terpisah (Tabel 3.2) menggunakan modul `ResourceMonitor` (berbasis `psutil`, `nvidia-smi`, dan pengukuran ukuran tabel PostgreSQL). Pengukuran ini mencakup waktu pembuatan indeks dan vektor (*indexing & embedding latency*), waktu respons pencarian tiap kueri (*query latency*), serta kebutuhan sumber daya komputer yang meliputi ruang penyimpanan, memori (RAM/VRAM), dan pemakaian CPU/GPU. Sistem pembanding *BCP Lexical Search* berjalan di luar lingkungan lokal sehingga data beban komputasinya dicatat sebagai tidak tersedia (*N/A*).

Perbandingan lama waktu pembuatan indeks untuk seluruh **169 entri** data leksikon (`Lexicon.csv`) disajikan pada Tabel 6.4.

Tabel 6.4 Indexing & Embedding Latency

| Metode Penelusuran | Komponen Indeks / Proses | Durasi *Warm* | Durasi *Cold Start* |
| :--- | :--- | :---: | :---: |
| BM25 (*Sparse Retrieval*) | Pembuatan *inverted index* di memori & simpan `bm25_index.pkl` | **167,22 ms** | **249,70 ms** |
| BGE-M3 (*Dense Retrieval*) | Pembuatan vektor 1024-d (`BAAI/bge-m3`), simpan `pgvector` & indeks HNSW | **301.148,17 ms** (301,15 detik) | **368.847,57 ms** (368,85 detik) |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | Gabungan pembuatan indeks BM25 dan *embedding* BGE-M3 + HNSW | **301.315,39 ms** (301,32 detik) | **369.097,27 ms** (369,10 detik) |

Berdasarkan hasil pengukuran pada 169 data leksikon tersebut, proses pembuatan indeks **BM25 (`search_service.reindex`)** pada kondisi awal (*cold start*) membutuhkan waktu total **249,70 ms**. Waktu tersebut terdiri atas pengambilan 169 data dari PostgreSQL (**182,72 ms**), penyusunan *inverted index* dengan **2.461 kata** unik (**55,81 ms**), serta penyimpanan berkas `bm25_index.pkl` berukuran **347.031 *byte*** atau **338,90 KB** (**11,17 ms**). Pada 5 kali pengujian ulang saat kondisi sudah siap (*warm*), rata-rata waktunya tercatat **167,22 ms** (rentang **159,27–177,16 ms**).

Berbeda dengan BM25, proses pembuatan vektor **BGE-M3 (`semantic_service.generate_embeddings`)** memakan waktu jauh lebih lama. Pengujian dilakukan dengan mengosongkan kolom vektor dan menghapus indeks HNSW terlebih dahulu (`batch_size = 16`, 11 *batch*). Saat model sudah dimuat di memori (*warm*), proses ini membutuhkan total **301.148,17 ms** (**301,15 detik**), yang terbagi atas penyiapan teks (**28,10 ms**), pengubahan teks menjadi vektor oleh `BAAI/bge-m3` (**288.950,26 ms** atau **288,95 detik**, rata-rata **1.709,76 ms/dokumen**), penyimpanan vektor ke `pgvector` PostgreSQL (**11.714,18 ms** atau **11,71 detik**), serta pembuatan indeks HNSW `vector_cosine_ops` (**455,29 ms**, ukuran indeks **1.392.640 *byte*** atau **1,33 MB**). Jika waktu pemuatan awal model dari penyimpanan lokal (**67.699,40 ms** atau **67,70 detik**) ikut dihitung, total waktu awal (*cold start*) mencapai **368.847,57 ms** (**368,85 detik**). Sementara itu, ***Hybrid Retrieval* ($\alpha = 0{,}60$)** membutuhkan kedua indeks tersebut sekaligus, sehingga total waktunya merupakan gabungan dari waktu pembuatan indeks BM25 dan BGE-M3.

> **Catatan Lingkungan Pengukuran:** Pengukuran waktu respons kueri dan pemakaian sumber daya pada Tabel 6.5 serta Tabel 6.6 dijalankan pada komputer uji dengan GPU NVIDIA GeForce GTX 1650 SUPER (Tabel 3.2). Sementara itu, pengukuran waktu pembuatan indeks pada Tabel 6.4 dijalankan secara terpisah pada komputer dengan CPU saja (`Intel Core i5-5200U @ 2.20GHz`, RAM 12 GB, `torch 2.14.1+cpu`, tanpa GPU CUDA). Oleh karena itu, durasi BGE-M3 pada Tabel 6.4 menggambarkan waktu pemrosesan 169 entri menggunakan CPU.

### 6.3.1 Analisis Waktu Latensi

Hasil pengukuran waktu respons pencarian untuk metode lokal pada data uji (60 kueri setelah 1 kueri pemanasan) disajikan pada Tabel 6.5 dan Gambar 6.6.

Tabel 6.5 Latensi masing-masing Metode

| Metode Penelusuran | Rata-rata (*Mean*, ms) | Median (P50, ms) | P95 (ms) | Min (ms) | Maks (ms) | QPS |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| *BCP Lexical Search* (*Baseline*) | *N/A* | *N/A* | *N/A* | *N/A* | *N/A* | *N/A* |
| BM25 (*Sparse Retrieval*) | **0,22** | **0,13** | **0,62** | **0,01** | **0,70** | **4.593,09** |
| BGE-M3 (*Dense Retrieval*) | 198,24 | 203,60 | 234,94 | 144,14 | 238,73 | 5,04 |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | 203,34 | 209,18 | 237,48 | 134,50 | 258,30 | 4,92 |

```mermaid
xychart-beta
    title "Distribusi Waktu Respons Kueri per Metode (Mean, P50, P95 dalam ms)"
    x-axis "Metode Penelusuran" ["BM25", "BGE-M3", "Hybrid (a=0.60)"]
    y-axis "Latensi (ms)" 0 --> 260
    bar [0.22, 198.24, 203.34]
    bar [0.13, 203.60, 209.18]
    bar [0.62, 234.94, 237.48]
```

Gambar 6.6 Distribusi Waktu Respons Kueri per Metode (urutan batang per metode dari kiri ke kanan: Rata-rata/*Mean*, Median/P50, dan P95)

Berdasarkan Tabel 6.5 dan Gambar 6.6, terdapat perbedaan kecepatan yang sangat jauh antara metode berbasis kata kunci dan metode semantik. **BM25** memproses kueri sangat cepat dalam hitungan di bawah satu milidetik, dengan rata-rata **0,22 ms** (median **0,13 ms**, P95 **0,62 ms**, total waktu **13,06 ms** untuk 60 kueri, dan kapasitas **4.593,09 QPS**). Hal ini terjadi karena BM25 hanya memecah kata kueri, mencari kecocokan langsung pada indeks di memori (`bm25_index.pkl`), lalu menghitung skor sederhana terhadap 169 dokumen.

Sebaliknya, **BGE-M3** membutuhkan rata-rata **198,24 ms** per kueri (median **203,60 ms**, P95 **234,94 ms**, total waktu **11.894,52 ms**, dan kapasitas **5,04 QPS**), atau sekitar **909 kali lebih lambat** daripada BM25. Waktu ini dibutuhkan karena setiap kueri harus diproses oleh model jaringan saraf `BAAI/bge-m3` untuk diubah menjadi vektor 1024 dimensi, lalu dicari kemiripannya di `pgvector` (Lin et al., 2021; Arabzadeh et al., 2021).

Pada ***Hybrid Retrieval* ($\alpha = 0{,}60$)**, sistem menjalankan kedua jalur pencarian dengan mengambil **50 dokumen kandidat per jalur** (`max(top_k * 3, 50)`), menyamakan skala skor dengan Min-Max, lalu menggabungkan hasilnya. Proses ini mencatat rata-rata **203,34 ms** (median **209,18 ms**, P95 **237,48 ms**, total **12.200,53 ms**, kapasitas **4,92 QPS**), atau hanya menambah waktu **+5,10 ms** dibandingkan BGE-M3 tunggal. Untuk penggunaan satu pengguna pada satu waktu, jeda sekitar ~200 ms masih terasa cepat dan sebanding dengan peningkatan ketepatan pada kueri *conceptual*. Namun, kapasitas **4,92–5,04 QPS** menunjukkan bahwa jika nanti ada banyak pengguna yang mencari secara bersamaan, sistem perlu tambahan optimasi seperti penyimpanan hasil vektor kueri yang sering dicari (*query caching*) atau pengelompokan permintaan (*request batching*).

### 6.3.2 Analisis Kebutuhan Infrastruktur

Hasil pemeriksaan pemakaian ruang penyimpanan (*disk*), memori RAM sebelum dan saat pencarian berlangsung, memori GPU (VRAM), serta pemakaian CPU disajikan pada Tabel 6.6.

Tabel 6.6 Resource Usage

| Metode Penelusuran | Total Ruang Penyimpanan (MB) | Memori RAM Awal/*Idle* (MB) | Memori RAM Puncak Saat Kueri (MB) | VRAM GPU Puncak (MiB) | CPU Proses Rata-rata (Puncak) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| *BCP Lexical Search* (*Baseline*) | *N/A* (DB Eksisting) | *N/A* | *N/A* | *N/A* | *N/A* |
| BM25 (*Sparse Retrieval*) | **0,33** | 1.928,15 | 1.928,18 (+0,03) | 1.591,00 | 0,00% (0,00%) |
| BGE-M3 (*Dense Retrieval*) | 4.353,61 | 1.928,43 | 1.937,73 (+9,30) | 1.582,00 | 554,02% (662,50%) |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | 4.353,94 | 1.937,54 | 1.938,05 (+0,52) | 1.535,00 | 559,65% (659,40%) |

Dari sisi **ruang penyimpanan**, **BM25** sangat ringan karena hanya memakai **0,33 MB** (**338,90 KB**) untuk menyimpan berkas indeks (`bm25_index.pkl`). Sebaliknya, **BGE-M3** membutuhkan total **4.353,61 MB** (~4,25 GiB), di mana **99,98%** ukuran tersebut berasal dari berkas model `BAAI/bge-m3` (**4.352,95 MB**), sedangkan data vektor di `pgvector` untuk 169 entri hanya memakai **676,66 KB**. Karena menggabungkan keduanya, ***Hybrid Retrieval* ($\alpha = 0{,}60$)** membutuhkan ruang penyimpanan sebesar **4.353,94 MB**.

Dari sisi **memori (RAM/VRAM) dan pemakaian CPU/GPU**, saat pengujian dijalankan berurutan pada satu program yang sudah memuat pustaka dan model, RAM awal berada di kisaran **1.928,15–1.937,54 MB** dengan tambahan pemakaian RAM saat memproses 60 kueri sebesar **+0,03 MB** untuk BM25, **+9,30 MB** untuk BGE-M3, dan **+0,52 MB** untuk *Hybrid* ($\alpha = 0{,}60$). Pemakaian VRAM GPU puncak berada di kisaran **1.535,00–1.591,00 MiB** (dengan penambahan selama pencarian sebesar **+13,0 MiB** pada BM25, **+7,0 MiB** pada BGE-M3, dan **+5,0 MiB** pada *Hybrid*; pemakaian GPU rata-rata **8,17%–12,10%** dan puncak **10,00%–20,00%**). Untuk pemakaian prosesor (CPU), BM25 nyaris tidak memberi beban tambahan (**0,00%**), sedangkan metode berbasis BGE-M3 meningkatkan pemakaian CPU proses rata-rata hingga **554,02%–559,65%** (puncak **659,40%–662,50%**, dengan pemakaian CPU sistem rata-rata **63,30%–67,96%**).

Secara **kebutuhan server dan pertumbuhan data ke depan**, BM25 dapat langsung dipasang pada *backend* API dan PostgreSQL Brawijaya Corpora tanpa perlu menambah perangkat keras (Yusron & Priyambadha, 2026). Sebaliknya, menjalankan BGE-M3 maupun *Hybrid Retrieval* di server produksi membutuhkan ruang penyimpanan minimal **~5 GB**, tambahan RAM **2–4 GB**, serta ekstensi **`pgvector` pada PostgreSQL 16** (Pan et al., 2023). Jika nanti jumlah data leksikon bertambah 100 kali lipat dari **169 entri** (~4,00 KB per vektor) menjadi **16.900 entri**, ukuran berkas model `BAAI/bge-m3` (**4.352,95 MB**) akan tetap sama ($O(1)$), sedangkan ukuran data vektor di `pgvector` bertambah sebanding dengan jumlah data ($O(N)$) menjadi sekitar **~66,08 MB** ditambah ukuran indeks HNSW (Pan et al., 2023). Kecepatan pencarian indeks HNSW pun hanya melambat secara perlahan ($O(\log N)$) karena waktu pengubahan kueri menjadi vektor tidak dipengaruhi oleh banyaknya dokumen. Selain itu, penggunaan `pgvector` di PostgreSQL 16 sudah sesuai dengan struktur basis data relasional Brawijaya Corpora sehingga mudah dikembangkan lagi di masa depan.
