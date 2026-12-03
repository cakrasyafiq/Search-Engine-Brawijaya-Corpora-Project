## 6.3 Evaluasi Beban Komputasi

Evaluasi beban komputasi (*computational cost*) dilaksanakan bersamaan dengan pengujian **60 kueri *test set*** pada lingkungan uji terisolasi (Tabel 3.2) menggunakan modul `ResourceMonitor` (berbasis `psutil`, `nvidia-smi`, dan kueri ukuran penyimpanan PostgreSQL). Pengukuran mencakup waktu pembangunan struktur indeks dan penyematan vektor (*indexing & embedding latency*), latensi respons pemrosesan kueri (*query latency*), serta kebutuhan sumber daya infrastruktur yang meliputi ruang penyimpanan (*disk footprint*), memori (RAM/VRAM), dan utilisasi CPU/GPU. Sistem *baseline* eksternal (*BCP Lexical Search*) tidak diinstrumentasi pada lingkungan lokal sehingga metrik beban komputasinya tercatat sebagai tidak tersedia (*N/A*).

Perbandingan durasi pembangunan struktur indeks dokumen leksikon (**169 entri** pada `Lexicon.csv`) disajikan pada Tabel 6.4.

Tabel 6.4 Indexing & Embedding Latency

| Metode Penelusuran | Komponen Indeks / Proses | Durasi *Warm* | Durasi *Cold Start* |
| :--- | :--- | :---: | :---: |
| BM25 (*Sparse Retrieval*) | Konstruksi *in-memory inverted index* & simpan `bm25_index.pkl` | **167,22 ms** | **249,70 ms** |
| BGE-M3 (*Dense Retrieval*) | Inferensi vektor 1024-d (`BAAI/bge-m3`), simpan `pgvector` & indeks HNSW | **301.148,17 ms** (301,15 detik) | **368.847,57 ms** (368,85 detik) |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | Gabungan konstruksi indeks BM25 dan *embedding* BGE-M3 + HNSW | **301.315,39 ms** (301,32 detik) | **369.097,27 ms** (369,10 detik) |

Berdasarkan rincian pengukuran pada 169 entri korpus leksikon tersebut, tahapan pembangunan struktur indeks memiliki karakteristik waktu sebagai berikut:

1. **BM25 (`search_service.reindex`):** Pada eksekusi awal (*cold DB fetch*), total waktu pembangunan indeks tercatat **249,70 ms**, yang terdiri atas pengambilan dan konversi 169 entri dari PostgreSQL (**182,72 ms**), konstruksi *inverted index* dengan **2.461 token** kosakata unik (**55,81 ms**), serta serialisasi dan penulisan berkas `bm25_index.pkl` berukuran **347.031 *byte*** / **338,90 KB** (**11,17 ms**). Pada 5 kali pengulangan *warm*, rata-rata waktu eksekusi tercatat **167,22 ms** (rentang **159,27–177,16 ms**).
2. **BGE-M3 (`semantic_service.generate_embeddings`):** Pengukuran dilakukan dengan menghapus indeks HNSW dan mengosongkan kolom vektor terlebih dahulu (`batch_size = 16`, 11 *batch*). Pada kondisi model sudah dimuat di memori (*warm*), proses pengindeksan memerlukan total **301.148,17 ms** (**301,15 detik**), yang terbagi atas penyiapan teks terstruktur (**28,10 ms**), inferensi *batch encoding* `BAAI/bge-m3` (**288.950,26 ms** atau **288,95 detik**, rata-rata **1.709,76 ms/dokumen**), penyimpanan vektor ke kolom `pgvector` PostgreSQL (**11.714,18 ms** atau **11,71 detik**), serta pembangunan indeks HNSW `vector_cosine_ops` (**455,29 ms**, ukuran indeks **1.392.640 *byte*** / **1,33 MB**). Apabila menyertakan waktu pemuatan awal bobot model `BAAI/bge-m3` dari *cache* lokal (**67.699,40 ms** atau **67,70 detik**), total durasi *end-to-end* (*cold start*) mencapai **368.847,57 ms** (**368,85 detik**).
3. ***Hybrid Retrieval* ($\alpha = 0{,}60$):** Karena membutuhkan kedua representasi indeks secara bersamaan, total waktu pembangunan indeksnya merupakan akumulasi konstruksi *inverted index* BM25 dan *embedding* BGE-M3 beserta indeks HNSW.

> **Catatan Lingkungan Pengukuran:** Pengukuran latensi kueri dan pemantauan sumber daya pada Tabel 6.5 serta Tabel 6.6 dijalankan pada perangkat uji berakselerasi GPU NVIDIA GeForce GTX 1650 SUPER (Tabel 3.2), sedangkan pengukuran khusus *indexing & embedding latency* pada Tabel 6.4 dijalankan secara terpisah pada lingkungan eksekusi CPU murni (`Intel Core i5-5200U @ 2.20GHz`, RAM 12 GB, `torch 2.14.1+cpu`, tanpa GPU CUDA). Dengan demikian, durasi inferensi BGE-M3 pada Tabel 6.4 merepresentasikan skenario pemrosesan berbasis CPU terhadap 169 entri korpus leksikon.

### 6.3.1 Analisis Latency Metode

Hasil pengukuran latensi pemrosesan kueri untuk metode-metode lokal pada *test set* (60 kueri setelah *warmup query*) disajikan pada Tabel 6.5 dan divisualisasikan pada Gambar 6.6.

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

Berdasarkan Tabel 6.5 dan Gambar 6.6, terdapat kesenjangan latensi hampir **tiga orde besaran** antara pendekatan leksikal dan semantik. **BM25** mengeksekusi kueri dalam waktu sub-milidetik dengan rata-rata **0,22 ms** (median **0,13 ms**, P95 **0,62 ms**, total waktu **13,06 ms** untuk 60 kueri, dan *throughput* **4.593,09 QPS**) karena hanya melakukan normalisasi token singkat, pencarian langsung pada *in-memory inverted index* (`bm25_index.pkl`), serta perhitungan skor skalar terhadap 169 dokumen.

Sebaliknya, **BGE-M3** memerlukan rata-rata **198,24 ms** per kueri (median **203,60 ms**, P95 **234,94 ms**, total waktu **11.894,52 ms**, dan *throughput* **5,04 QPS**)—sekitar **909 kali lebih lambat** dibandingkan BM25—karena setiap kueri harus melewati tokenisasi sub-kata, *forward pass* model *Transformer* `BAAI/bge-m3` untuk membentuk vektor 1024 dimensi, dan penelusuran kemiripan kosinus di `pgvector` (Lin et al., 2021; Arabzadeh et al., 2021).

Pada ***Hybrid Retrieval* ($\alpha = 0{,}60$)**, eksekusi dua jalur pencarian dengan perluasan *candidate pool* menjadi **50 dokumen per jalur** (`max(top_k * 3, 50)`), normalisasi Min-Max, serta fusi skor *real-time* mencatat rata-rata **203,34 ms** (median **209,18 ms**, P95 **237,48 ms**, total **12.200,53 ms**, *throughput* **4,92 QPS**), atau menambah *overhead* latensi sebesar **+5,10 ms** dibandingkan BGE-M3 tunggal. Untuk skenario interaksi tunggal, latensi ~198–203 ms masih tergolong responsif bagi pengguna (~200 ms) dan sepadan dengan lonjakan akurasi pada kueri *conceptual*. Namun demikian, batas kapasitas **4,92–5,04 QPS** pada eksekusi sekuensial menunjukkan perlunya optimasi seperti *query embedding caching*, *request batching*, atau akselerasi inferensi (misalnya ONNX Runtime dan kuantisasi) apabila sistem menghadapi beban permintaan konkuren yang tinggi.

### 6.3.2 Analisis Kebutuhan Infrastruktur

Hasil audit konsumsi ruang penyimpanan di media penyimpanan (*disk footprint*), penggunaan memori RAM proses sebelum/selama pemrosesan kueri, memori GPU (VRAM), serta utilisasi CPU disajikan pada Tabel 6.6.

Tabel 6.6 Resource Usage

| Metode Penelusuran | Total Ruang Penyimpanan (MB) | Memori RAM Awal/*Idle* (MB) | Memori RAM Puncak Saat Kueri (MB) | VRAM GPU Puncak (MiB) | CPU Proses Rata-rata (Puncak) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| *BCP Lexical Search* (*Baseline*) | *N/A* (DB Eksisting) | *N/A* | *N/A* | *N/A* | *N/A* |
| BM25 (*Sparse Retrieval*) | **0,33** | 1.928,15 | 1.928,18 (+0,03) | 1.591,00 | 0,00% (0,00%) |
| BGE-M3 (*Dense Retrieval*) | 4.353,61 | 1.928,43 | 1.937,73 (+9,30) | 1.582,00 | 554,02% (662,50%) |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | 4.353,94 | 1.937,54 | 1.938,05 (+0,52) | 1.535,00 | 559,65% (659,40%) |

Ditinjau dari Tabel 6.4 dan Tabel 6.6, karakteristik kebutuhan infrastruktur masing-masing metode dapat dianalisis sebagai berikut:

1. **Ruang Penyimpanan (*Disk Footprint*):** **BM25** memiliki profil penyimpanan paling ringkas, yaitu hanya **0,33 MB** (**338,90 KB**) untuk berkas *inverted index* (`bm25_index.pkl`). Sebaliknya, **BGE-M3** membutuhkan total **4.353,61 MB** (~4,25 GiB), di mana **99,98%** kapasitas tersebut berasal dari bobot model `BAAI/bge-m3` (**4.352,95 MB**), sementara kolom vektor `pgvector` untuk 169 entri hanya memakan **676,66 KB**. ***Hybrid Retrieval* ($\alpha = 0{,}60$)** menggabungkan kedua komponen tersebut dengan total kebutuhan ruang penyimpanan sebesar **4.353,94 MB**.
2. **Konsumsi Memori (RAM/VRAM) dan Utilisasi CPU/GPU:** Selama pengujian berurutan dalam satu proses layanan yang sudah memuat pustaka dan model, RAM *baseline* berada di kisaran **1.928,15–1.937,54 MB** dengan kenaikan (*delta*) saat eksekusi 60 kueri sebesar **+0,03 MB** pada BM25, **+9,30 MB** pada BGE-M3, dan **+0,52 MB** pada *Hybrid* ($\alpha = 0{,}60$). VRAM GPU puncak tercatat pada kisaran **1.535,00–1.591,00 MiB** (dengan *delta* VRAM selama pemrosesan kueri sebesar **+13,0 MiB** pada BM25, **+7,0 MiB** pada BGE-M3, dan **+5,0 MiB** pada *Hybrid* $\alpha = 0{,}60$; utilisasi GPU rata-rata **8,17%–12,10%** dan puncak **10,00%–20,00%**). Dari sisi CPU, BM25 beroperasi nyaris tanpa beban prosesor tambahan (**0,00%**), sedangkan metode berbasis BGE-M3 mendorong utilisasi *process CPU* rata-rata hingga **554,02%–559,65%** (puncak **659,40%–662,50%**, dengan *system CPU* rata-rata **63,30%–67,96%**).
3. **Implikasi Kebutuhan Infrastruktur Produksi dan Skalabilitas:** BM25 dapat langsung disematkan ke *backend* RESTful API dan PostgreSQL Brawijaya Corpora tanpa pemutakhiran perangkat keras (Yusron & Priyambadha, 2026). Sebaliknya, pengoperasian BGE-M3 maupun *Hybrid Retrieval* di server produksi mensyaratkan ruang disk minimal **~5 GB**, tambahan RAM kerja **2–4 GB**, serta ekstensi **`pgvector` pada PostgreSQL 16** (Pan et al., 2023). Dari sisi skalabilitas pertumbuhan korpus, pertambahan koleksi dari **169 entri** (~4,00 KB per vektor) hingga 100 kali lipat (**16.900 entri**) tetap terkendali: ukuran bobot model `BAAI/bge-m3` (**4.352,95 MB**) bersifat konstan ($O(1)$), data vektor `pgvector` tumbuh linier ($O(N)$) menjadi sekitar **~66,08 MB** ditambah *overhead* indeks graf HNSW (Pan et al., 2023), sedangkan latensi kueri HNSW tumbuh secara logaritmik ($O(\log N)$) karena proses *encoding* kueri tidak bergantung pada jumlah dokumen. Integrasi `pgvector` di atas PostgreSQL 16 juga selaras dengan skema relasional 3NF *backend* Brawijaya Corpora sehingga tetap siap diperluas untuk penelusuran aset budaya multimodal di masa mendatang.
