## 6.5 Formulasi Rekomendasi Metode

Berdasarkan sintesis evaluasi kualitas temu balik pada Subbab 6.2, evaluasi beban komputasi pada Subbab 6.3, dan temuan empiris pada Subbab 6.4, dirumuskan rekomendasi metode *information retrieval* untuk sistem repositori digital Brawijaya Corpora Project guna menjawab Rumusan Masalah ke-3. Ringkasan perbandingan *trade-off* lintas aspek antarmetode disajikan pada Tabel 6.7.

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

### Penjelasan Rekomendasi Metode

Berdasarkan matriks komparasi pada Tabel 6.7, pemilihan metode *information retrieval* untuk Brawijaya Corpora Project dirumuskan ke dalam dua skenario implementasi sesuai prioritas sistem:

1. **Rekomendasi Utama (Prioritas Akurasi dan Kualitas Temu Balik Tertinggi): *Dense Retrieval* menggunakan `BAAI/bge-m3` dengan `pgvector` (HNSW)**  
   Untuk skenario implementasi yang mengutamakan efektivitas pencarian terbaik bagi beragam profil pengguna, pendekatan ***Dense Retrieval* `BAAI/bge-m3` yang terintegrasi dengan `pgvector`** ditetapkan sebagai metode terbaik. BGE-M3 meraih performa agregat tertinggi (**NDCG@5 = 0,8239**; **MRR = 0,9514**; **Recall@5 = 0,7264**)—meningkat **+218,2%** dibandingkan *baseline* BCP (**0,2589**) dan unggul **+16,39%** di atas BM25 (**0,7079**)—serta menjadi satu-satunya pendekatan dengan **0 kegagalan total** dari keseluruhan 60 kueri uji. Keunggulan utamanya terletak pada kemampuan menjembatani *vocabulary mismatch* di segmen *conceptual* (**NDCG@5 = 0,8010**; **MRR = 0,9750**) sehingga sangat cocok bagi masyarakat umum, mahasiswa, maupun peneliti lintas bahasa yang mencari makna budaya tanpa mengetahui istilah daerahnya, sembari tetap mempertahankan akurasi tinggi pada segmen *exact term* (**MRR = 0,9625**; **NDCG@5 = 0,9016**).

   Dibandingkan *Hybrid Retrieval* ($\alpha = 0{,}60$), BGE-M3 tunggal lebih unggul secara keseluruhan (**0,8239** vs **0,8163**), bebas dari efek amplifikasi derau leksikal pada kueri *conceptual* (**0,8010** vs **0,7142**), lebih cepat **5,10 ms** per kueri (**198,24 ms** vs **203,34 ms**), serta memiliki arsitektur yang lebih sederhana karena hanya mengelola indeks vektor `pgvector` di PostgreSQL 16 (Yusron & Priyambadha, 2026) tanpa sinkronisasi ganda berkas `bm25_index.pkl`. Penerapannya layak dilakukan selama infrastruktur server menyediakan ruang disk minimal **~5 GB** dan tambahan RAM **2–4 GB** (serta disarankan menambahkan *query embedding caching* apabila trafik konkuren tinggi).

2. **Rekomendasi Alternatif (Prioritas Efisiensi Infrastruktur dan Kepraktisan Implementasi): Okapi BM25 *Multi-Field***  
   Untuk skenario operasional dengan keterbatasan sumber daya server atau kebutuhan peningkatan cepat tanpa ketergantungan model *deep learning*, pendekatan **Okapi BM25 *multi-field*** direkomendasikan sebagai *drop-in upgrade* yang paling realistis. Berbeda dengan BGE-M3 yang menuntut bobot model 4,25 GiB, RAM ~1,9 GB, dan waktu pengindeksan CPU ratusan detik, BM25 hanya membutuhkan ruang disk **0,33 MB**, tambahan RAM **+0,03 MB** saat pemrosesan kueri, waktu pengindeksan **167,22 ms** (*warm*), serta mampu beroperasi tanpa GPU dengan latensi sub-milidetik (**0,22 ms** / **4.593,09 QPS**). Peningkatan ini langsung mendongkrak NDCG@5 *baseline* BCP sebesar **+173,4%** (dari **0,2589** ke **0,7079**; **MRR = 0,8033**), bahkan mencatat performa terbaik di antara seluruh metode pada kueri *exact term* (**NDCG@5 = 0,9828**; **MRR = 1,0000**) dan sangat kompetitif pada kueri *mixed* (**NDCG@5 = 0,8000**; **MRR = 0,9750**), meskipun tetap menyisakan keterbatasan pada kueri *conceptual* murni (**8 dari 60 kueri** gagal total).

Adapun metode ***Hybrid Retrieval* dengan pembobotan statis ($\alpha = 0{,}60$)** belum direkomendasikan untuk langsung diterapkan pada kondisi saat ini karena kendala parameter statis dan amplifikasi derau leksikal sebagaimana diuraikan pada Subbab 6.4.2–6.4.3. Pendekatan *hybrid* baru akan menjadi kandidat paling potensial apabila dikembangkan lebih lanjut menggunakan mekanisme pembobotan adaptif berbasis karakteristik kueri (*query-adaptive hybrid search*) atau teknik fusi berbasis peringkat (*rank-based fusion*).
