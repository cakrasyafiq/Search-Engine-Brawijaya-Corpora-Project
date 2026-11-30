## 4.3 Hasil Pengukuran Beban Komputasi

Pengukuran beban komputasi (*computational cost*) dilaksanakan bersamaan dengan pengujian **60 kueri *test set*** pada lingkungan uji terisolasi (Tabel 3.2) menggunakan modul `ResourceMonitor` (berbasis `psutil`, `nvidia-smi`, dan kueri ukuran penyimpanan PostgreSQL). Pengukuran mencakup durasi respons sistem (*query latency*), kebutuhan ruang penyimpanan (*disk footprint*), serta penggunaan memori (RAM/VRAM) dan utilisasi CPU/GPU. Sistem *baseline* eksternal (*BCP Lexical Search*) tidak diinstrumentasi dalam lingkungan lokal sehingga metrik beban komputasinya tercatat sebagai tidak tersedia (*N/A*).

### 4.3.1 Durasi Respons Sistem (*Query Latency*)

Hasil pengukuran latensi pemrosesan kueri untuk seluruh metode lokal pada *test set* (60 kueri, setelah *warmup query*) disajikan pada Tabel 4.4.

Tabel 4.4 Pengukuran Latensi Pemrosesan Kueri Antarmetode (dalam milidetik/ms)

| Metode Penelusuran | Rata-rata (*Mean*) | Median (P50) | Persentil 95 (P95) | Min | Maks | QPS |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| *BCP Lexical Search* (*Baseline*) | *N/A* | *N/A* | *N/A* | *N/A* | *N/A* | *N/A* |
| BM25 (*Sparse Retrieval*) | **0,22** | **0,13** | **0,62** | **0,01** | **0,70** | **4.593,09** |
| BGE-M3 (*Dense Retrieval*) | 198,24 | 203,60 | 234,94 | 144,14 | 238,73 | 5,04 |
| *Hybrid Retrieval* ($\alpha = 1{,}00$) | 211,44 | 217,32 | 256,87 | 137,38 | 286,18 | 4,73 |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | 203,34 | 209,18 | 237,48 | 134,50 | 258,30 | 4,92 |

Visualisasi perbandingan distribusi waktu respons kueri (Mean, Median/P50, dan P95) antarmetode lokal ditunjukkan pada Gambar 4.2.

```mermaid
xychart-beta
    title "Distribusi Waktu Respons Kueri per Metode (Mean, P50, P95 dalam ms)"
    x-axis "Metode Penelusuran" ["BM25", "BGE-M3", "Hybrid (a=1.00)", "Hybrid (a=0.60)"]
    y-axis "Latensi (ms)" 0 --> 280
    bar [0.22, 198.24, 211.44, 203.34]
    bar [0.13, 203.60, 217.32, 209.18]
    bar [0.62, 234.94, 256.87, 237.48]
```

Gambar 4.2 Diagram Batang Distribusi Waktu Respons Kueri per Metode (urutan batang per metode dari kiri ke kanan: Rata-rata/*Mean*, Median/P50, dan P95)

Berdasarkan Tabel 4.4 dan Gambar 4.2, **BM25** mencatat waktu eksekusi tercepat dengan rata-rata **0,22 ms** (median **0,13 ms**, P95 **0,62 ms**, total waktu **13,06 ms** untuk 60 kueri, dan *throughput* **4.593,09 QPS**). **BGE-M3** memerlukan rata-rata **198,24 ms** per kueri (median **203,60 ms**, P95 **234,94 ms**, total waktu **11.894,52 ms**, *throughput* **5,04 QPS**). Sementara itu, ***Hybrid Retrieval*** mencatat rata-rata **211,44 ms** (median **217,32 ms**, P95 **256,87 ms**, total waktu **12.686,25 ms**, **4,73 QPS**) pada $\alpha = 1{,}00$ dan **203,34 ms** (median **209,18 ms**, P95 **237,48 ms**, total waktu **12.200,53 ms**, **4,92 QPS**) pada $\alpha = 0{,}60$.

### 4.3.2 Durasi Pembangunan Indeks (*Indexing Time*)

Perbandingan durasi pembangunan struktur indeks dokumen leksikon (169 entri pada `Lexicon.csv`) disajikan pada Tabel 4.5.

Tabel 4.5 Perbandingan Waktu Pembangunan Struktur Indeks Dokumen Leksikon

| Metode Penelusuran | Komponen Indeks | Waktu Pembangunan Indeks |
| :--- | :--- | :---: |
| BM25 (*Sparse Retrieval*) | Konstruksi *in-memory inverted index* & simpan `bm25_index.pkl` | **167,22 ms** (*cold*: 249,70 ms) |
| BGE-M3 (*Dense Retrieval*) | Inferensi vektor 1024-dimensi & pembuatan indeks HNSW `pgvector` | **301.148,17 ms** / 301,15 detik (*cold* + muat model: 368.847,57 ms / 368,85 detik) |

Berdasarkan rincian pengukuran pada 169 entri leksikon tersebut, tahapan pembangunan masing-masing struktur indeks memiliki karakteristik waktu sebagai berikut:

1. **BM25 (`search_service.reindex`):** Pada eksekusi awal (*cold DB fetch*), total waktu pembangunan indeks tercatat **249,70 ms**, yang terdiri atas pengambilan dan konversi 169 entri dari PostgreSQL (**182,72 ms**), konstruksi *inverted index* dengan 2.461 token kosakata unik (**55,81 ms**), serta serialisasi dan penulisan berkas `bm25_index.pkl` berukuran 347.031 *byte* / 338,90 KB (**11,17 ms**). Pada 5 kali pengulangan *warm*, rata-rata waktu eksekusi tercatat **167,22 ms** (rentang **159,27–177,16 ms**).
2. **BGE-M3 (`semantic_service.generate_embeddings`):** Pengukuran dilakukan dengan menghapus indeks HNSW dan mengosongkan kolom vektor terlebih dahulu (`batch_size = 16`, 11 *batch*). Pada kondisi model sudah dimuat di memori (*warm*), proses pengindeksan memerlukan total **301.148,17 ms** (**301,15 detik**), yang terbagi atas penyiapan teks terstruktur (**28,10 ms**), inferensi *batch encoding* `BAAI/bge-m3` (**288.950,26 ms** atau **288,95 detik**, rata-rata **1.709,76 ms/dokumen**), penyimpanan vektor ke kolom `pgvector` PostgreSQL (**11.714,18 ms** atau **11,71 detik**), dan pembuatan indeks HNSW `vector_cosine_ops` (**455,29 ms**, ukuran indeks 1.392.640 *byte* / 1,33 MB). Jika menyertakan waktu pemuatan awal bobot model `BAAI/bge-m3` dari *cache* lokal (**67.699,40 ms** atau **67,70 detik**), total durasi *end-to-end* (*cold start*) mencapai **368.847,57 ms** (**368,85 detik**). Adapun pendekatan ***Hybrid Retrieval*** memanfaatkan kedua struktur indeks BM25 dan BGE-M3 tersebut secara bersamaan.

> **Catatan Lingkungan Pengukuran:** Pengukuran latensi dan pemantauan sumber daya saat kueri (Tabel 4.4 dan Tabel 4.6) dijalankan pada perangkat uji berakselerasi GPU NVIDIA GeForce GTX 1650 SUPER (Tabel 3.2), sedangkan pengukuran khusus pembangunan indeks pada Tabel 4.5 dijalankan secara terpisah pada lingkungan eksekusi CPU murni (`Intel Core i5-5200U @ 2.20GHz`, RAM 12 GB, `torch 2.14.1+cpu`, tanpa GPU CUDA). Dengan demikian, durasi inferensi BGE-M3 pada Tabel 4.5 merepresentasikan skenario pemrosesan berbasis CPU terhadap 169 entri korpus leksikon.

### 4.3.3 Kebutuhan Memori dan Ruang Penyimpanan (*Memory & Storage Footprint*)

Hasil audit konsumsi ruang penyimpanan di media penyimpanan (*disk footprint*), penggunaan memori RAM proses sebelum/selama pemrosesan kueri, memori GPU (VRAM), serta utilisasi CPU disajikan pada Tabel 4.6.

Tabel 4.6 Konsumsi Ruang Penyimpanan Indeks (*Disk Footprint*) dan Memori (*RAM/VRAM Usage*)

| Metode Penelusuran | Total Ruang Penyimpanan (MB) | Memori RAM Awal/*Idle* (MB) | Memori RAM Puncak Saat Kueri (MB) | VRAM GPU Puncak (MiB) | CPU Proses Rata-rata (Puncak) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| *BCP Lexical Search* (*Baseline*) | *N/A* (DB Eksisting) | *N/A* | *N/A* | *N/A* | *N/A* |
| BM25 (*Sparse Retrieval*) | **0,33** | 1.928,15 | 1.928,18 (+0,03) | 1.591,00 | 0,00% (0,00%) |
| BGE-M3 (*Dense Retrieval*) | 4.353,61 | 1.928,43 | 1.937,73 (+9,30) | 1.582,00 | 554,02% (662,50%) |
| *Hybrid Retrieval* ($\alpha = 1{,}00$) | 4.353,94 | 1.937,27 | 1.938,16 (+0,89) | 1.563,00 | 552,60% (673,70%) |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | 4.353,94 | 1.937,54 | 1.938,05 (+0,52) | 1.535,00 | 559,65% (659,40%) |

Berdasarkan data pada Tabel 4.6, ringkasan konsumsi sumber daya komputasi masing-masing metode adalah sebagai berikut:

1. **Ruang Penyimpanan (*Disk Footprint*):** **BM25** hanya membutuhkan **0,33 MB** (**338,90 KB**) untuk berkas *inverted index* (`bm25_index.pkl`). **BGE-M3** membutuhkan total **4.353,61 MB**, yang terdiri atas **4.352,95 MB** bobot model `BAAI/bge-m3` dan **676,66 KB** kolom vektor `pgvector` di basis data. ***Hybrid Retrieval*** ($\alpha = 1{,}00$ maupun $\alpha = 0{,}60$) menggabungkan seluruh komponen tersebut dengan total **4.353,94 MB**.
2. **Memori (RAM & VRAM) dan Utilisasi CPU/GPU:** Selama pengujian berurutan dalam satu proses, RAM *baseline* berada di kisaran **1.928,15–1.937,54 MB** dengan tambahan kenaikan (*delta*) saat eksekusi 60 kueri sebesar **+0,03 MB** pada BM25, **+9,30 MB** pada BGE-M3, serta **+0,89 MB** ($\alpha = 1{,}00$) dan **+0,52 MB** ($\alpha = 0{,}60$) pada *Hybrid Retrieval*. VRAM GPU puncak tercatat di kisaran **1.535,00–1.591,00 MiB** (*delta* VRAM selama eksekusi kueri sebesar **+13,0 MiB** pada BM25, **+7,0 MiB** pada BGE-M3, **+30,0 MiB** pada *Hybrid* $\alpha = 1{,}00$, dan **+5,0 MiB** pada *Hybrid* $\alpha = 0{,}60$; dengan utilisasi GPU rata-rata **8,11%–12,10%** dan puncak **11,00%–20,00%**). Sementara itu, utilisasi CPU proses rata-rata tercatat **0,00%** pada BM25 dan **552,60%–559,65%** (puncak **659,40%–673,70%**, *system CPU* rata-rata **63,30%–67,96%**) pada metode berbasis BGE-M3.
