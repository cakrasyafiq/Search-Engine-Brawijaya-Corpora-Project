## 6.3 Evaluasi Beban Komputasi

Evaluasi beban komputasi dilakukan bersamaan dengan pengujian 60 kueri data uji pada lingkungan uji terpisah menggunakan modul `ResourceMonitor`. Pengukuran ini mencakup waktu pembuatan indeks dan *embedding* vektor, waktu respons pencarian tiap kueri, serta kebutuhan sumber daya komputer yang meliputi ruang penyimpanan, memori (RAM/VRAM), dan pemakaian CPU/GPU. Perbandingan lama waktu pembuatan indeks untuk seluruh 169 entri data leksikon disajikan pada Tabel 6.4.

**Tabel 6.4 Indexing & Embedding Latency**

| Metode Penelusuran | Komponen Indeks / Proses | Durasi Warm | Durasi Cold Start |
| :--- | :--- | :---: | :---: |
| *BM25* | Konstruksi *in-memory inverted index* & simpan `bm25_index.pkl` | 167,22 ms | 249,70 ms |
| *BGE-M3* | Inferensi vektor 1024-d (`BAAI/bge-m3`), simpan `pgvector` & indeks HNSW | 301.148,17 ms (301,15 detik) | 368.847,57 ms (368,85 detik) |
| *Hybrid Retrieval* | Gabungan konstruksi indeks BM25 dan *embedding* BGE-M3 + HNSW | 301.315,39 ms (301,32 detik) | 369.097,27 ms (369,10 detik) |

Berdasarkan hasil pengukuran tersebut, proses pembuatan indeks BM25 pada kondisi awal membutuhkan waktu total 249,70 ms. Waktu tersebut terdiri atas pengambilan 169 data dari PostgreSQL, penyusunan *inverted index* dengan 2.461 kata unik, serta penyimpanan berkas `bm25_index.pkl` berukuran 347.031 byte atau 338,90 KB. Pada 5 kali pengujian ulang saat kondisi sudah siap, rata-rata waktunya tercatat 167,22 ms.

Berbeda dengan BM25, proses pembuatan vektor BGE-M3 memakan waktu jauh lebih lama. Saat model sudah dimuat di memori, proses ini membutuhkan total 301.148,17 ms (301,15 detik), yang terbagi atas penyiapan teks, pengubahan teks menjadi vektor oleh BGE-M3, penyimpanan vektor ke `pgvector` PostgreSQL, serta pembuatan indeks HNSW `vector_cosine_ops`. Jika waktu pemuatan awal model dari penyimpanan lokal ikut dihitung, total waktu awal mencapai 368.847,57 ms. Sementara itu, *Hybrid Retrieval* membutuhkan kedua indeks tersebut sekaligus, sehingga total waktunya merupakan gabungan dari waktu pembuatan indeks BM25 dan BGE-M3.

### 6.3.1 Analisis Waktu Latensi

Hasil pengukuran waktu respons pencarian untuk metode lokal pada data uji disajikan pada Tabel 6.5 dan Gambar 6.6.

**Tabel 6.5 Latensi masing-masing Metode**

| Metode Penelusuran | Rata-rata (Mean, ms) | Median (P50, ms) | P95 (ms) | Min (ms) | Maks (ms) | QPS |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| *BM25 (Sparse Retrieval)* | 0,22 | 0,13 | 0,62 | 0,01 | 0,70 | 4.593,09 |
| *BGE-M3 (Dense Retrieval)* | 198,24 | 203,60 | 234,94 | 144,14 | 238,73 | 5,04 |
| *Hybrid Retrieval ($\alpha = 0{,}60$)* | 203,34 | 209,18 | 237,48 | 134,50 | 258,30 | 4,92 |

```mermaid
xychart-beta
    title "Distribusi Waktu Respons Kueri per Metode (ms)"
    x-axis "Metode" ["BM25", "BGE-M3", "Hybrid Retrieval"]
    y-axis "Latensi (ms)" 0 --> 250
    bar [0.22, 198.24, 203.34]
    bar [0.13, 203.60, 209.18]
    bar [0.62, 234.94, 237.48]
```

*Gambar 6.6 Distribusi Waktu Respons Kueri per Metode*

Berdasarkan Tabel 6.5 dan Gambar 6.6, terdapat perbedaan kecepatan yang sangat jauh antara metode berbasis kata kunci dan metode semantik. BM25 memproses kueri sangat cepat dalam hitungan di bawah satu milidetik, dengan rata-rata 0,22 ms. Hal ini terjadi karena BM25 hanya memecah kata kueri, mencari kecocokan langsung pada indeks di memori, lalu menghitung skor sederhana terhadap 169 dokumen. Sebaliknya, BGE-M3 membutuhkan rata-rata 198,24 ms per kueri, atau sekitar 909 kali lebih lambat daripada BM25. Waktu ini dibutuhkan karena setiap kueri harus diproses oleh model jaringan saraf BGE-M3 untuk diubah menjadi vektor 1024 dimensi, lalu dicari kemiripannya di `pgvector`.

Pada *Hybrid Retrieval*, sistem menjalankan kedua jalur pencarian dengan mengambil 50 dokumen kandidat per jalur, menyamakan skala skor dengan Min-Max, lalu menggabungkan hasilnya. Proses ini mencatat rata-rata 203,34 ms yang menambah waktu +5,10 ms dibandingkan BGE-M3 tunggal. Untuk penggunaan satu pengguna pada satu waktu, jeda sekitar 200 ms masih terasa cepat dan sebanding dengan peningkatan ketepatan pada kueri *conceptual*. Namun, kapasitas 4,92–5,04 QPS menunjukkan bahwa jika nanti ada banyak pengguna yang mencari secara bersamaan, sistem perlu tambahan optimasi seperti *query caching* atau *request batching*.

### 6.3.2 Analisis Kebutuhan Infrastruktur

Hasil pemeriksaan pemakaian ruang penyimpanan, memori RAM sebelum dan saat pencarian berlangsung, memori GPU, serta pemakaian CPU disajikan pada Tabel 6.6.

**Tabel 6.6 Resource Usage**

| Metode Penelusuran | Total Ruang Penyimpanan (MB) | Memori RAM Awal/Idle (MB) | Memori RAM Puncak Saat Kueri (MB) | VRAM GPU Puncak (MiB) | CPU Proses Rata-rata |
| :--- | :---: | :---: | :---: | :---: | :---: |
| *BM25* | 0,33 | 1.928,15 | 1.928,18 (+0,03) | 1.591,00 | 0,00% (0,00%) |
| *BGE-M3* | 4.353,61 | 1.928,43 | 1.937,73 (+9,30) | 1.582,00 | 554,02% (662,50%) |
| *Hybrid Retrieval* | 4.353,94 | 1.937,54 | 1.938,05 (+0,52) | 1.535,00 | 559,65% (659,40%) |

Dari sisi ruang penyimpanan, BM25 sangat ringan karena hanya memakai 0,33 MB untuk menyimpan berkas indeks (`bm25_index.pkl`). Sebaliknya, BGE-M3 membutuhkan total 4.353,61 MB, di mana 99,98% ukuran tersebut berasal dari berkas model BGE-M3, sedangkan data vektor di `pgvector` untuk 169 entri hanya memakai 676,66 KB. Karena menggabungkan keduanya, *Hybrid Retrieval* membutuhkan ruang penyimpanan sebesar 4.353,94 MB.

Dari sisi memori dan pemakaian CPU dan GPU, pengujian dijalankan berurutan pada satu program yang sudah memuat pustaka dan model. Penggunaan RAM awal berada di kisaran 1.928,15 – 1.937,54 MB dengan tambahan pemakaian RAM saat memproses 60 kueri sebesar +0,03 MB untuk BM25, +9,30 MB untuk BGE-M3, dan +0,52 MB untuk *Hybrid*. Pemakaian VRAM GPU puncak berada di kisaran 1.535,00 – 1.591,00 MiB. Untuk pemakaian CPU, BM25 nyaris tidak memberi beban tambahan (0,00%), sedangkan metode berbasis BGE-M3 meningkatkan pemakaian CPU proses rata-rata hingga 554,02%–559,65%.

Secara kebutuhan server dan pertumbuhan data ke depan, BM25 dapat langsung dipasang pada *backend* API dan PostgreSQL Brawijaya Corpora tanpa perlu menambah perangkat keras. Sebaliknya, menjalankan BGE-M3 maupun *Hybrid Retrieval* di server produksi membutuhkan ruang penyimpanan minimal 5 GB, tambahan RAM 2–4 GB, serta ekstensi `pgvector` pada PostgreSQL 16. Jika nanti jumlah data leksikon bertambah 100 kali lipat dari 169 entri menjadi 16.900 entri, ukuran berkas model BGE-M3 akan tetap sama $O(1)$, sedangkan ukuran data vektor di `pgvector` bertambah sebanding dengan jumlah data $O(N)$ menjadi sekitar 66,08 MB ditambah ukuran indeks HNSW. Kecepatan pencarian indeks HNSW pun hanya melambat secara perlahan $O(\log N)$ karena waktu pengubahan kueri menjadi vektor tidak dipengaruhi oleh banyaknya dokumen. Selain itu, penggunaan `pgvector` di PostgreSQL 16 sudah sesuai dengan struktur basis data relasional Brawijaya Corpora sehingga mudah dikembangkan lagi di masa depan.
