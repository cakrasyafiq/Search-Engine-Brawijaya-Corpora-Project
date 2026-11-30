## 5.3 Rekomendasi Metode IR

Berdasarkan sintesis evaluasi empiris terhadap kualitas temu balik (*retrieval effectiveness*) dan beban komputasi (*computational cost*) pada Subbab 5.1 dan 5.2, dirumuskan rekomendasi definitif pendekatan *information retrieval* untuk diimplementasikan pada sistem repositori digital Brawijaya Corpora Project guna menjawab Rumusan Masalah ke-3.

### Matriks Evaluasi *Trade-Off* Lintas Aspek

**Tabel 5.3 Matriks Komparasi *Trade-Off* Efektivitas dan Efisiensi Metode IR**

| Kriteria Evaluasi | BCP *Baseline* | BM25 (*Multi-Field*) | BGE-M3 (*Dense*) | Hybrid ($\alpha = 1{,}00$) | Hybrid ($\alpha = 0{,}60$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Kualitas Keseluruhan (NDCG@5 / MRR)** | 0,2589 / 0,3250 | 0,7079 / 0,8033 | **0,8239 / 0,9514** | **0,8239 / 0,9514** | 0,8163 / 0,9444 |
| **Kueri *Conceptual* (NDCG@5)** | 0,0000 | 0,3409 | **0,8010** | **0,8010** | 0,7142 |
| **Kueri *Exact Term* (NDCG@5)** | 0,7767 | **0,9828** | 0,9016 | 0,9016 | 0,9340 |
| **Kueri *Hybrid* (NDCG@5)** | 0,0000 | 0,8000 | 0,7693 | 0,7693 | **0,8007** |
| **Kegagalan Total (*Zero* NDCG@5)** | 40 / 60 kueri | 8 / 60 kueri | **0 / 60 kueri** | **0 / 60 kueri** | 1 / 60 kueri |
| **Latensi Rata-rata / *Throughput*** | *Eksternal* | **0,22 ms / 4.593 QPS** | 198,24 ms / 5,04 QPS | 211,44 ms / 4,73 QPS | 203,34 ms / 4,92 QPS |
| **Kebutuhan Penyimpanan & Memori** | *DB Existing* | **0,33 MB / +0,03 MB RAM** | 4,25 GiB / ~1,9 GB RAM | 4,25 GiB / ~1,9 GB RAM | 4,25 GiB / ~1,9 GB RAM |

### Penentuan Pendekatan Terbaik untuk Brawijaya Corpora

1. **Rekomendasi Utama (Produksi Prioritas Kualitas): *Dense Retrieval* BGE-M3**  
   Untuk menggantikan mesin pencari *baseline* Brawijaya Corpora pada lingkungan produksi yang mampu memenuhi prasyarat penyimpanan ~5 GB dan alokasi RAM layanan 2–4 GB, pendekatan ***Dense Retrieval* menggunakan `BAAI/bge-m3` yang terintegrasi dengan `pgvector`** ditetapkan sebagai metode terbaik dan paling efektif secara menyeluruh. Keputusan ini didasarkan pada tiga pertimbangan empiris utama:
   * **Performa Agregat Tertinggi dan Bebas Kegagalan Total:** BGE-M3 mencatat **NDCG@5 = 0,8239**, **MRR = 0,9514**, dan **Recall@5 = 0,7264** (+218,2% di atas *baseline* BCP dan +16,39% di atas BM25), serta menjadi satu-satunya paradigma yang tidak mengalami kegagalan total (**0 dari 60 kueri**) di seluruh segmen uji.
   * **Menjawab Karakteristik Pengguna Heterogen BCP:** Target pengguna Brawijaya Corpora mencakup peneliti budaya yang mengetahui istilah daerah maupun masyarakat umum, mahasiswa, dan wisatawan lintas bahasa yang mengajukan kueri deskriptif berbahasa Inggris atau sinonim konseptual tanpa mengenal istilah lokalnya (misalnya *"wife"* untuk `Ojob` atau *"javanese orchestra"* untuk `Gamelan`). Pada skenario kritis tersebut, BGE-M3 unggul telak atas BM25 (**NDCG@5 = 0,8010** berbanding **0,3409**; **MRR = 0,9750** berbanding **0,4350**), sekaligus tetap sangat akurat pada kueri *Exact term* (**MRR = 0,9625**; **NDCG@5 = 0,9016**).
   * **Efisiensi Eksekusi Dibandingkan *Hybrid* Statis ($\alpha = 1{,}00$):** Karena optimasi parameter $\alpha$ pada *validation set* menghasilkan $\alpha = 1{,}00$ ($w_{\text{sparse}} = 0{,}00$), implementasi **BGE-M3 tunggal** menghasilkan kualitas temu balik yang **100% identik** dengan *Hybrid* ($\alpha = 1{,}00$), namun lebih efisien karena menghemat *overhead* latensi eksekusi sebesar **13,20 ms** (198,24 ms vs 211,44 ms) serta menyederhanakan pemeliharaan indeks produksi (cukup mengelola vektor `pgvector` tanpa sinkronisasi ganda ke berkas `bm25_index.pkl`).

2. **Peran *Hybrid Retrieval* ($\alpha = 0{,}60$) dan Arah Pengembangan *Query-Adaptive***  
   Meskipun *Hybrid* statis pada $\alpha = 0{,}60$ mencatat skor agregat sedikit lebih rendah (**0,8163**) akibat interferensi derau Min-Max pada kueri *Conceptual* (**0,7142** vs **0,8010**), metode ini menunjukkan keunggulan nyata pada segmen ***Hybrid*** (**0,8007**—tertinggi dari seluruh metode) dan memulihkan ***Exact term*** (**0,9340** dengan **MRR = 1,0000**). Oleh karena itu, apabila sistem BCP di kemudian hari dikembangkan lebih lanjut untuk melayani dominasi kueri campuran atau membutuhkan akurasi peringkat ke-1 sempurna pada istilah lokal, disarankan untuk menerapkan arsitektur ***query-adaptive hybrid search*** (Posokhov et al., 2026) atau *routing* sederhana: mengarahkan kueri yang mengandung kecocokan eksak/parsial pada atribut `term` ke jalur *Hybrid* ($\alpha \le 0{,}60$) atau BM25, sambil mempertahankan jalur *dense* BGE-M3 ($\alpha = 1{,}00$) bagi kueri konseptual bebas.

3. **Rekomendasi Alternatif (*Resource-Constrained Deployment*): BM25 *Multi-Field***  
   Apabila infrastruktur server produksi Brawijaya Corpora saat ini belum memungkinkan penambahan RAM 2–4 GB untuk *runtime* model *Transformer*, **Okapi BM25 *multi-field*** direkomendasikan sebagai peningkatan antara (*drop-in upgrade*) yang sangat efisien. Dengan jejak disk hanya **0,33 MB** dan latensi **0,22 ms** (**4.593,09 QPS**), pengindeksan delapan atribut tekstual oleh BM25 sudah mampu mendongkrak NDCG@5 *baseline* BCP sebesar **+173,4%** (dari **0,2589** ke **0,7079**) dan memberikan kinerja puncak pada kueri *Exact term* (**NDCG@5 = 0,9828**; **MRR = 1,0000**).

4. **Pertimbangan Integrasi Teknis pada Arsitektur BCP:**  
   Integrasi BGE-M3 ke *backend* RESTful API Brawijaya Corpora yang berbasis **PostgreSQL 16** (Yusron & Priyambadha, 2026) dapat dilakukan secara non-destruktif dengan menambahkan ekstensi `pgvector` dan indeks HNSW langsung pada tabel `lexicons`. Untuk menjaga responsivitas layanan di atas batas ~5 QPS saat trafik bersamaan meningkat, disarankan memisahkan layanan *query encoding* sebagai *worker/microservice* dengan model dimuat persisten di memori (*singleton*), menerapkan *query embedding caching* untuk kueri berulang, serta melakukan pembersihan data korpus (seperti perbaikan *typo* pada entri leksikon seperti `Jimat klontongan`) guna meningkatkan konsistensi seluruh jalur penelusuran.
