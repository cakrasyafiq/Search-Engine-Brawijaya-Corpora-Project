## 6.5 Formulasi Rekomendasi Metode

Berdasarkan gabungan hasil evaluasi kualitas pencarian pada Subbab 6.2, beban komputasi pada Subbab 6.3, dan temuan pada Subbab 6.4, disusun rekomendasi metode pencarian terbaik untuk sistem Brawijaya Corpora Project guna menjawab Rumusan Masalah ke-3. Ringkasan perbandingan kelebihan dan kekurangan tiap metode disajikan pada Tabel 6.7.

**Tabel 6.7 Matriks Komparasi Efektivitas dan Efisiensi Metode IR**

| Kriteria Evaluasi | *BCP Baseline* | BM25 (*Multi-Field*) | BGE-M3 (*Dense*) | *Hybrid* ($\alpha = 0{,}60$) |
| :--- | :---: | :---: | :---: | :---: |
| Kualitas Keseluruhan (NDCG@5 / MRR) | 0,2589 / 0,3250 | 0,7079 / 0,8033 | 0,8239 / 0,9514 | 0,8163 / 0,9444 |
| Kueri *Exact Term* (NDCG@5) | 0,7767 | 0,9828 | 0,9016 | 0,9340 |
| Kueri *Conceptual* (NDCG@5) | 0,0000 | 0,3409 | 0,8010 | 0,7142 |
| Kueri *Mixed* (NDCG@5) | 0,0000 | 0,8000 | 0,7693 | 0,8007 |
| Kegagalan Total (*Zero* NDCG@5) | 40 / 60 kueri | 8 / 60 kueri | 0 / 60 kueri | 1 / 60 kueri |
| Latensi Rata-rata / *Throughput* | Eksternal | 0,22 ms / 4.593,09 QPS | 198,24 ms / 5,04 QPS | 203,34 ms / 4,92 QPS |
| Kebutuhan Penyimpanan & Memori | DB Eksisting | 0,33 MB / +0,03 MB RAM | 4,25 GiB / ~1,9 GB RAM | 4,25 GiB / ~1,9 GB RAM |

Berdasarkan Tabel 6.7, pemilihan metode pencarian untuk Brawijaya Corpora Project dibagi menjadi dua pilihan sesuai prioritas kebutuhan sistem. Sebagai rekomendasi utama bagi sistem yang mengutamakan ketepatan pencarian terbaik, metode *dense retrieval* menggunakan BGE-M3 dengan `pgvector` (HNSW) ditetapkan sebagai pilihan terbaik. BGE-M3 meraih nilai keseluruhan tertinggi. Keunggulan utamanya ada pada kemampuan memahami maksud kueri di kelompok *conceptual*, sehingga sangat membantu masyarakat umum, mahasiswa, maupun peneliti yang mencari makna budaya tanpa mengetahui istilah daerahnya. BGE-M3 juga tetap akurat pada kelompok *exact term* dan kueri *mixed* dengan skor NDCG masing-masing 0,9016 dan 0,7693. Dibandingkan *hybrid retrieval*, BGE-M3 tunggal lebih unggul secara keseluruhan, dan kompleksitas implementasinya yang lebih mudah. Metode ini layak diterapkan selama server memiliki ruang disk minimal 5 GB dan tambahan RAM 2 - 4 GB.

Sebagai rekomendasi alternatif apabila server memiliki sumber daya terbatas atau ingin peningkatan cepat tanpa model *transformer* yang berat, metode BM25 *multi-field* menjadi pilihan pengganti langsung yang paling praktis. Berbeda dengan BGE-M3 yang membutuhkan sumber daya komputasi yang besar, BM25 hanya membutuhkan ruang disk 0,33 MB, tambahan RAM +0,03 MB saat pencarian, dan mampu berjalan tanpa GPU dengan kecepatan di bawah satu milidetik. Peningkatan ini langsung menaikkan NDCG@5 dari sistem pencarian BCP saat ini dari 0,2589 ke 0,7079 atau sebesar +173,4% peningkatan. Metode ini juga meraih skor tertinggi di kelompok *exact term* dan memiliki performa yang sangat baik di kelompok *mixed*. Kekurangan BM25 ada pada penanganan kueri *conceptual* dengan kegagalan total sebanyak 8 dari 60 kueri.
