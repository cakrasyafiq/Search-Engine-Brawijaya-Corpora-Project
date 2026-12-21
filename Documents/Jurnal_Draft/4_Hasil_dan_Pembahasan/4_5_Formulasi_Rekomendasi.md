## 4.5 Formulasi Rekomendasi Metode

Berdasarkan gabungan hasil evaluasi kualitas pencarian, beban komputasi, dan analisis temuan, ringkasan komparasi efektivitas dan efisiensi keempat metode disajikan pada Tabel 10 sebagai dasar perumusan rekomendasi bagi sistem Brawijaya Corpora Project.

Tabel 10. Matriks komparasi efektivitas dan efisiensi metode IR

| Kriteria Evaluasi | *BCP Baseline* | BM25 (*Multi-Field*) | BGE-M3 (*Dense*) | *Hybrid* ($\alpha = 0{,}60$) |
| :--- | :---: | :---: | :---: | :---: |
| Keseluruhan (NDCG@5 / MRR) | 0,2589 / 0,3250 | 0,7079 / 0,8033 | **0,8239 / 0,9514** | 0,8163 / 0,9444 |
| *Exact Term* (NDCG@5) | 0,7767 | **0,9828** | 0,9016 | 0,9340 |
| *Conceptual* (NDCG@5) | 0,0000 | 0,3409 | **0,8010** | 0,7142 |
| *Mixed* (NDCG@5) | 0,0000 | 0,8000 | 0,7693 | **0,8007** |
| Kegagalan Total (*Zero* NDCG@5) | 40 / 60 kueri | 8 / 60 kueri | **0 / 60 kueri** | 1 / 60 kueri |
| Latensi Rata-rata / QPS | Eksternal | **0,22 ms / 4.593,09** | 198,24 ms / 5,04 | 203,34 ms / 4,92 |
| Penyimpanan & Memori | DB Eksisting | **0,33 MB / +0,03 MB** | 4,25 GiB / ~1,9 GB | 4,25 GiB / ~1,9 GB |

Berdasarkan Tabel 10, pemilihan metode pencarian bagi Brawijaya Corpora Project dirumuskan ke dalam dua rekomendasi sesuai prioritas kebutuhan sistem. Sebagai **rekomendasi utama** bagi sistem yang mengutamakan ketepatan pencarian terbaik, metode *dense retrieval* menggunakan BGE-M3 dengan `pgvector` (HNSW) ditetapkan sebagai pilihan terbaik. BGE-M3 meraih skor keseluruhan tertinggi tanpa kegagalan total serta unggul signifikan dalam memahami kueri *conceptual*, sehingga sangat membantu masyarakat umum, mahasiswa, dan peneliti yang mencari makna budaya tanpa mengetahui istilah daerahnya, sambil tetap akurat pada kueri *exact term* (0,9016) dan *mixed* (0,7693). Dibandingkan *hybrid retrieval*, BGE-M3 tunggal lebih unggul secara keseluruhan, lebih cepat, dan lebih sederhana untuk diimplementasikan karena cukup dikelola dalam satu basis data PostgreSQL 16 selama server menyediakan ruang disk minimal 5 GB dan tambahan RAM 2–4 GB.

Sebagai **rekomendasi alternatif** apabila server memiliki sumber daya terbatas atau membutuhkan peningkatan cepat tanpa model Transformer yang berat, metode BM25 *multi-field* merupakan pengganti langsung yang paling praktis. BM25 hanya memerlukan ruang penyimpanan 0,33 MB, tambahan RAM +0,03 MB saat pencarian, berjalan tanpa GPU dengan latensi di bawah satu milidetik, serta langsung meningkatkan NDCG@5 dari 0,2589 menjadi 0,7079 (+173,4%) dengan kinerja terbaik pada kueri *exact term* dan sangat kuat pada kueri *mixed*, meskipun masih memiliki keterbatasan pada kueri *conceptual* (8 dari 60 kueri gagal total).
