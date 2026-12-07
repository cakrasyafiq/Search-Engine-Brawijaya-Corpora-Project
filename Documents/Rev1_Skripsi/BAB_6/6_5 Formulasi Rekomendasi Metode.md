## 6.5 Formulasi Rekomendasi Metode

Berdasarkan gabungan hasil evaluasi kualitas pencarian pada Subbab 6.2, beban komputasi pada Subbab 6.3, dan temuan pada Subbab 6.4, disusun rekomendasi metode pencarian terbaik untuk sistem Brawijaya Corpora Project guna menjawab Rumusan Masalah ke-3. Ringkasan perbandingan kelebihan dan kekurangan tiap metode disajikan pada Tabel 6.7.

Tabel 6.7 Matriks Komparasi Efektivitas dan Efisiensi Metode IR

| Kriteria Evaluasi | *BCP Baseline* | BM25 (*Multi-Field*) | BGE-M3 (*Dense*) | *Hybrid* ($\alpha = 0{,}60$) |
| :--- | :---: | :---: | :---: | :---: |
| **Kualitas Keseluruhan (NDCG@5 / MRR)** | 0,2589 / 0,3250 | 0,7079 / 0,8033 | **0,8239 / 0,9514** | 0,8163 / 0,9444 |
| **Kueri *Exact Term* (NDCG@5)** | 0,7767 | **0,9828** | 0,9016 | 0,9340 |
| **Kueri *Conceptual* (NDCG@5)** | 0,0000 | 0,3409 | **0,8010** | 0,7142 |
| **Kueri *Mixed* (NDCG@5)** | 0,0000 | 0,8000 | 0,7693 | **0,8007** |
| **Kegagalan Total (*Zero* NDCG@5)** | 40 / 60 kueri | 8 / 60 kueri | **0 / 60 kueri** | 1 / 60 kueri |
| **Latensi Rata-rata / *Throughput*** | *Eksternal* | **0,22 ms / 4.593,09 QPS** | 198,24 ms / 5,04 QPS | 203,34 ms / 4,92 QPS |
| **Kebutuhan Penyimpanan & Memori** | *DB Eksisting* | **0,33 MB / +0,03 MB RAM** | 4,25 GiB / ~1,9 GB RAM | 4,25 GiB / ~1,9 GB RAM |

Berdasarkan Tabel 6.7, pemilihan metode pencarian untuk Brawijaya Corpora Project dibagi menjadi dua pilihan sesuai prioritas kebutuhan sistem.

Sebagai **rekomendasi utama** bagi sistem yang mengutamakan ketepatan pencarian terbaik, metode ***Dense Retrieval* menggunakan `BAAI/bge-m3` dengan `pgvector` (HNSW)** ditetapkan sebagai pilihan terbaik. BGE-M3 meraih nilai keseluruhan tertinggi (**NDCG@5 = 0,8239**; **MRR = 0,9514**; **Recall@5 = 0,7264**)—naik **+218,2%** dibandingkan sistem pembanding BCP (**0,2589**) dan unggul **+16,39%** di atas BM25 (**0,7079**)—serta menjadi satu-satunya metode dengan **0 kegagalan total** dari seluruh 60 kueri uji. Keunggulan utamanya ada pada kemampuan memahami maksud kueri di kelompok *conceptual* (**NDCG@5 = 0,8010**; **MRR = 0,9750**), sehingga sangat membantu masyarakat umum, mahasiswa, maupun peneliti yang mencari makna budaya tanpa mengetahui istilah daerahnya, sekaligus tetap akurat pada kelompok *exact term* (**MRR = 0,9625**; **NDCG@5 = 0,9016**). Dibandingkan *Hybrid Retrieval* ($\alpha = 0{,}60$), BGE-M3 tunggal lebih unggul secara keseluruhan (**0,8239** vs **0,8163**), bebas dari efek pembesaran derau kata pada kueri *conceptual* (**0,8010** vs **0,7142**), lebih cepat **5,10 ms** per kueri (**198,24 ms** vs **203,34 ms**), dan lebih sederhana karena hanya mengelola indeks vektor `pgvector` di PostgreSQL 16 (Yusron & Priyambadha, 2026) tanpa perlu menjaga keselarasan berkas `bm25_index.pkl`. Metode ini layak diterapkan selama server memiliki ruang disk minimal **~5 GB** dan tambahan RAM **2–4 GB** (serta disarankan memakai *query embedding caching* jika banyak pengguna mencari bersamaan).

Sebagai **rekomendasi alternatif** apabila server memiliki sumber daya terbatas atau ingin peningkatan cepat tanpa model AI yang berat, metode **Okapi BM25 *multi-field*** menjadi pilihan pengganti langsung yang paling praktis. Berbeda dengan BGE-M3 yang membutuhkan berkas model 4,25 GiB, RAM ~1,9 GB, dan waktu pembuatan indeks ratusan detik, BM25 hanya membutuhkan ruang disk **0,33 MB**, tambahan RAM **+0,03 MB** saat pencarian, waktu pembuatan indeks **167,22 ms** (*warm*), dan mampu berjalan tanpa GPU dengan kecepatan di bawah satu milidetik (**0,22 ms** / **4.593,09 QPS**). Peningkatan ini langsung menaikkan NDCG@5 sistem pembanding BCP sebesar **+173,4%** (dari **0,2589** ke **0,7079**; **MRR = 0,8033**), bahkan meraih skor tertinggi di kelompok *exact term* (**NDCG@5 = 0,9828**; **MRR = 1,0000**) dan sangat baik di kelompok *mixed* (**NDCG@5 = 0,8000**; **MRR = 0,9750**), meskipun masih memiliki kekurangan pada kueri *conceptual* (**8 dari 60 kueri** gagal total).

Sementara itu, metode ***Hybrid Retrieval* dengan bobot tetap ($\alpha = 0{,}60$)** belum disarankan untuk langsung dipakai saat ini karena masih terkendala bobot statis dan efek pembesaran derau kata seperti dijelaskan pada Subbab 6.4.2–6.4.3. Metode *hybrid* baru akan menjadi pilihan yang lebih kuat apabila dikembangkan lagi menggunakan bobot yang bisa berubah sesuai jenis kueri (*query-adaptive hybrid search*) atau penggabungan berbasis urutan peringkat (*rank-based fusion*).
