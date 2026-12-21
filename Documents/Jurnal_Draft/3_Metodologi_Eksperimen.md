# 3. METODOLOGI EKSPERIMEN DAN EVALUASI

## 3.1 Alur Penelitian dan Lingkungan Uji

Penelitian ini menggunakan metode kuantitatif eksperimen komparatif untuk mengevaluasi BM25, BGE-M3, *hybrid retrieval*, dan sistem pencarian BCP saat ini (*baseline*) pada korpus dan kueri uji yang sama. Alur tahapan penelitian disajikan pada Gambar 1.

```mermaid
flowchart TD
    S((Start)) --> A["Pengumpulan Dataset (169 Leksikon)"]
    A --> B["Preprocessing & Seeding PostgreSQL 16"]
    B --> C["Data Indexing (BM25)"]
    B --> D["Data Embedding (BGE-M3 + HNSW)"]
    B --> E["Split Dataset Evaluasi (75 Kueri, 20:80)"]
    E -->|Validation: 15| F["Grid Search Bobot Alpha"]
    C --> G["Pengujian Test Set (60 Kueri, k=5)"]
    D --> G
    F -->|Alpha Optimal| G
    E -->|Test: 60| G
    G --> H["Evaluasi IR, Uji Wilcoxon & Beban Komputasi"]
    H --> Z((End))
```

Gambar 1. Alur tahapan penelitian dan eksperimen

Seluruh eksperimen dijalankan pada lingkungan server uji terpisah di luar server produksi BCP dengan spesifikasi pada Tabel 1.

Tabel 1. Spesifikasi lingkungan uji

| Kategori | Komponen | Spesifikasi |
| :--- | :--- | :--- |
| Perangkat Keras | CPU / RAM | AMD Ryzen 5 3600X / 16 GB DDR4 2400 MHz |
| | GPU / *Disk* | NVIDIA GeForce GTX 1650 Super 4 GB / SSD 500 GB |
| Perangkat Lunak | OS / Bahasa | Windows 11 / Python 3.11 |
| | API & Basis Data | FastAPI, Uvicorn, PostgreSQL 16 + `pgvector` (Docker) |
| | NLP & BM25 | `BAAI/bge-m3` (1024-d), PyTorch, `sentence-transformers`, BM25 kustom |

## 3.2 Dataset Leksikon dan Dataset Evaluasi

Korpus penelitian terdiri atas 169 entri leksikon tekstual aktual BCP dari 8 domain budaya Jawa Timur (Tengger, Bojonegoro, Mataraman, Panaragan, Arekan, Osing, Pandalungan, dan Madura) tanpa melibatkan aset multimodal. Data dibaca dengan pengkodean `utf-8-sig`, dibersihkan, lalu dimuat ke tabel `lexicons` di PostgreSQL 16 yang memiliki kolom `embedding` bertipe `vector(1024)`.

Dataset evaluasi terdiri atas 75 kueri unik dengan 250 pasangan penilaian relevansi berjenjang (label 2 = sangat relevan, label 1 = relevan), dibagi merata menjadi 25 *exact term* (istilah daerah langsung), 25 *conceptual* (deskripsi/parafrasa berbahasa Inggris tanpa kata kunci harfiah), dan 25 *mixed* (gabungan konsep dengan sebagian kata kunci definisi). Kueri disusun melalui gabungan buatan manusia dan *LLM Synthetic Query Generation*, dengan *ground truth* dibantu *LLM as a Judge*. Contoh data evaluasi disajikan pada Tabel 2.

Tabel 2. Contoh data pada dataset evaluasi

| ID | Tipe | Teks Kueri | Target | Cuplikan Definisi Target | Rel |
| :--- | :--- | :--- | :--- | :--- | :---: |
| Q-001 | *Conceptual* | ritual for babies | Among-among | *Tengger's protection rite for 44-day-old babies...* | 2 |
| | | | Tugel kuncung | *Traditional haircut ritual marking transition from infancy...* | 1 |
| Q-026 | *Exact term* | Cangkriman | Cangkriman | *Traditional riddle based on wordplay in Tengger Karo rituals...* | 2 |
| | | | Kertijaya | *Ritual figure in cangkriman who answers riddles...* | 1 |
| Q-051 | *Mixed* | mortar and pestle | Alu | *Traditional pounding tool in the form of a long wooden pestle...* | 2 |
| | | | Lumpang | *Traditional mortar made from wood or stone for pounding rice...* | 2 |

Untuk mencegah *data leakage*, 75 kueri dipecah terstratifikasi berdasarkan `Query_id` (`seed = 42`) dengan rasio 20:80 menjadi *validation set* (15 kueri: 5 per kategori) untuk *grid search* bobot $\alpha$ dan *test set* (60 kueri: 20 per kategori) untuk pengujian akhir.

## 3.3 Konfigurasi BM25, BGE-M3, dan Hybrid Retrieval

Indeks BM25 *in-memory* dibangun dari delapan atribut berbobot, yaitu `term` (3,0), `variants` (2,2), `semantic_domain` (1,5), `culture` dan `usage_context` (1,3), `categories` (1,2), serta `definition` dan `examples` (1,0), dengan mengecualikan `etymology` guna menghindari masalah lintas bahasa. Teks dinormalisasi memakai NFKD (*accent stripping*) dan huruf kecil, ditokenisasi beserta ekspansi kata berpenghubung, serta diindeks dengan $k_1 = 1{,}5$ dan $b = 0{,}75$ (2.461 token unik; $\text{avgdl} = 72{,}4266$) ke `bm25_index.pkl`. Saat pencarian, diterapkan *term boost* $\times 1{,}40$ untuk kecocokan penuh dan $\times 1{,}15$ untuk *substring*.

Pada jalur semantik, tujuh atribut utama (`Term`, `Culture`, `Semantic Domain`, `Word Class`, `Definition`, `Variants`, dan `Examples`) diformat terstruktur per baris lalu dilakukan *text embedding* dengan `BAAI/bge-m3` (`batch_size = 16`, 11 *batch*, normalisasi L2). Hasilnya adalah vektor 1024 dimensi pada `pgvector` dan diindeks memakai HNSW (`vector_cosine_ops`). Pada *hybrid retrieval*, diambil maksimal 50 kandidat per jalur, dinormalisasi dengan Persamaan (3), lalu digabungkan memakai Persamaan (4) menggunakan $\alpha$ optimal hasil *grid search* pada rentang $[0{,}00, 1{,}00]$ berinterval 0,05 (21 konfigurasi).

## 3.4 Skenario Pengujian dan Metrik Evaluasi

Pengujian akhir mengeksekusi 60 kueri *test set* pada kedalaman $k = 5$ setelah satu *warmup query* pada tiap metode lokal. Kualitas *retrieval* diukur menggunakan *Precision@K* pada Persamaan (5), *Recall@K* pada Persamaan (6), *Mean Reciprocal Rank* (MRR) pada Persamaan (7), serta *DCG@K* dan *NDCG@K* pada Persamaan (8) dan Persamaan (9).

$$\text{Precision}@K = \frac{\text{Jumlah dokumen relevan pada } K \text{ hasil teratas}}{K} \tag{5}$$

$$\text{Recall}@K = \frac{\text{Jumlah dokumen relevan yang ditemukan pada } K \text{ hasil}}{\text{Jumlah seluruh dokumen relevan}} \tag{6}$$

$$\text{MRR} = \frac{1}{|Q|} \sum_{i=1}^{|Q|} \frac{1}{\text{rank}_i} \tag{7}$$

$$\text{DCG}@K = \sum_{i=1}^{K} \frac{2^{\text{rel}_i} - 1}{\log_2(i + 1)} \tag{8}$$

$$\text{NDCG}@K = \frac{\text{DCG}@K}{\text{IDCG}@K} \tag{9}$$

Signifikansi perbedaan skor NDCG@5 antar enam pasangan metode diuji menggunakan *two-sided Wilcoxon Signed-Rank Test* ($\alpha = 0{,}05$) karena skor terbatas pada $[0, 1]$, memuat banyak nilai ekstrem, dan sampel per kategori berjumlah 20 kueri. Sementara itu, beban komputasi dipantau bersamaan menggunakan modul `ResourceMonitor` untuk mencatat waktu pembuatan indeks dan *embedding*, latensi kueri (*mean*, P50, P95, *min*, *max*, QPS), penggunaan RAM/VRAM, CPU, serta ruang penyimpanan.
