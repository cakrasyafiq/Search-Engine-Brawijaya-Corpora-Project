## 4.1 Langkah-langkah Eksperimen

Pelaksanaan eksperimen dalam penelitian ini disusun ke dalam lima tahapan berurutan yang saling terintegrasi untuk menguji serta membandingkan efektivitas temu balik dan efisiensi beban komputasi dari pendekatan *keyword-based retrieval* (Okapi BM25), *dense semantic retrieval* (`BAAI/bge-m3`), dan *hybrid retrieval* ($\alpha = 0{,}60$) terhadap sistem *baseline* *BCP Lexical Search*. Kelima tahapan tersebut meliputi: (1) *Dataset Preprocessing*, (2) *Data Indexing* (BM25), (3) *Data Embedding* (`BAAI/bge-m3` dan HNSW), (4) Pengujian Sistem, serta (5) Evaluasi dan Pencatatan Hasil. Alur umum keseluruhan tahapan eksperimen disajikan pada Gambar 4.1.

```mermaid
---
config:
  look: classic
---
flowchart TB
    S["Start"] --> DP["Dataset Preprocessing"] 
    DP --> DI["Data Indexing"]
    DP --> DE["Data Embedding"]
    DE --> PS["Pengujian Sistem"]
    DI --> PS
    PS --> E["Evaluasi & Pencatatan Hasil"]
    E --> F["Finish"]
```

Gambar 4.1 Diagram Tahapan Eksperimen

Sebagaimana ditunjukkan pada Gambar 4.1, eksperimen diawali dengan penyiapan korpus leksikon ke PostgreSQL serta pemisahan dataset evaluasi menjadi himpunan validasi dan uji. Selanjutnya, indeks leksikal BM25 dan vektor semantik BGE-M3 + HNSW dibangun dari korpus yang sama sebagai fondasi kedua jalur penelusuran. Kedua jalur tersebut kemudian diuji secara terkontrol melalui penyetelan bobot $\alpha$, *warmup*, dan eksekusi *test set* disertai pemantauan sumber daya komputasi, sebelum seluruh keluarannya dievaluasi dan diekspor otomatis.

### 4.1.1 Dataset Preprocessing

Tahap *dataset preprocessing* bertujuan menyiapkan korpus leksikon budaya Jawa Timur dan dataset evaluasi agar memiliki struktur data yang bersih, seragam, serta siap diakses oleh seluruh komponen penelusuran dan evaluasi. Alur pelaksanaan tahap *dataset preprocessing* ditunjukkan pada Gambar 4.2.

```mermaid
---
config:
  look: classic
---
flowchart TD
    S(["Mulai"]) --> L["Baca Lexicon.csv (169 entri)"]
    L --> P["Parsing Atribut & Pembersihan Data"]
    P --> DB[("Seeding Tabel lexicons di PostgreSQL 16")]
    S --> EV["Baca Evaluation_v2.csv (75 kueri)"]
    EV --> SP["Stratified Split 20:80 (seed=42)"]
    SP --> VAL[("validation_set.csv (15 kueri)")]
    SP --> TEST[("test_set.csv (60 kueri)")]
    DB --> E(["Selesai"])
    VAL --> E
    TEST --> E
```

Gambar 4.2 Diagram Tahapan Dataset Preprocessing

Berdasarkan Gambar 4.2, tahap penyiapan data berjalan melalui dua alur paralel untuk korpus leksikon dan dataset evaluasi. Pada alur korpus, **169 entri leksikon budaya Jawa Timur** dari `Dataset/Lexicon/Lexicon.csv` (mencakup **8 domain budaya** dan **29 atribut**) dibaca berenkode `UTF-8-SIG`, dibersihkan dari spasi tepi, dikonversi tipe nilainya (kosong menjadi `NULL`, jumlah aset ke integer, dan stempel waktu ke *datetime*), lalu dimuat melalui *bulk insert* bebas duplikasi ke tabel `lexicons` di **PostgreSQL 16** yang menyediakan kolom `embedding` `pgvector` berdimensi `1024`. Pada alur evaluasi, **75 kueri unik** dengan **250 pasangan relevansi berjenjang** (**91** label `2` dan **159** label `1`; masing-masing **25** kueri *Exact term*, *Conceptual*, dan *Mixed*) pada `Evaluation_v2.csv` dikelompokkan berdasarkan `Query_id` lalu dipisah secara terstratifikasi menurut `Query_type` (**20:80**, `seed = 42`) menjadi `validation_set.csv` (**15 kueri** / **51 pasangan** untuk mencari $\alpha$) dan `test_set.csv` (**60 kueri** / **199 pasangan** untuk uji akhir).

### 4.1.2 Data Indexing

Tahap *data indexing* membangun struktur indeks leksikal *in-memory* untuk jalur *sparse lexical retrieval* menggunakan algoritma Okapi BM25 (Robertson & Zaragoza, 2009). Alur tahapan pembentukan indeks BM25 disajikan pada Gambar 4.3.

```mermaid
---
config:
  look: classic
---
flowchart TD
    S["Start"] --> DB[("Dataset Bersih")]
    DB[("Dataset Bersih")] --> REC["Konversi ke Document Record"]
    REC --> NOR["Normalisasi Teks"]
    NOR --> TOK["Tokenisasi"]
    TOK --> TF["Hitung Frekuensi Term Terbobot"]
    TOK --> PD["Hitung Panjang Dokumen "]
    TF --> INV["Susun Inverted Index"]
    PD --> INV
    INV --> IDF["Hitung Skor IDF per Token"]
    IDF --> OUT[("Simpan indeks (bm25_index.pkl)")]
    OUT --> F["Finish"]
```

Gambar 4.3 Diagram Tahapan Data Indexing

Sesuai Gambar 4.3, pembuatan indeks BM25 berawal dari **169 entri korpus bersih** pada tabel `lexicons` di PostgreSQL 16 yang dimuat ke `DocumentRecord` dengan mengekstrak **8 atribut tekstual berbobot** (`term` **3,0**, `variants` **2,2**, `semantic_domain` **1,5**, `culture` dan `usage_context` **1,3**, `categories` **1,2**, serta `definition` dan `examples` **1,0**; mengecualikan `etymology` untuk mencegah derau silang bahasa). Teks setiap atribut dinormalisasi dengan dekomposisi **NFKD** (*accent stripping*), diubah ke *lowercase*, serta ditokenisasi menggunakan regex `[\w]+(?:-[\w]+)*` beserta ekspansi kata berpenghubung (`among-among` menjadi `among-among`, `among`, `among`). Selanjutnya, setiap kemunculan token diakumulasikan sesuai bobot atributnya menjadi `weighted_tf` dan panjang efektif dokumen (`doc_lengths`), lalu disusun menjadi *inverted index* (`postings` berisi **2.461 token unik**) sekaligus menghitung panjang rata-rata $\text{avgdl} = 72{,}4266$. Dari daftar *postings* tersebut, bobot IDF dihitung per token menggunakan parameter $k_1 = 1{,}5$ dan $b = 0{,}75$ (Robertson & Zaragoza, 2009), dan indeks BM25 yang terbentuk disimpan ke *cache* biner `bm25_index.pkl`.

### 4.1.3 Data Embedding

Tahap *data embedding* membangun representasi vektor padat (*dense vector*) untuk jalur *semantic retrieval* menggunakan model *pre-trained* `BAAI/bge-m3` secara *zero-shot* (Chen et al., 2024) dan mengindeksnya di PostgreSQL melalui ekstensi `pgvector` (Pan et al., 2023; Liu et al., 2026). Alur proses *data embedding* diperlihatkan pada Gambar 4.4.

```mermaid
---
config:
  look: classic
---
flowchart TD
    S(["Start"]) --> Q["Tabel Leksikon"]
    Q --> FT["Format Teks Terstruktur"]
    FT --> BE["Batch Encoding"]
    BE --> PG[("Simpan Vektor 1024-d ke database")]
    PG --> HNSW[("Bangun Indeks HNSW")]
    HNSW --> E(["Finish"])
```

Gambar 4.4 Diagram Tahapan Data Embedding

Sesuai Gambar 4.4, proses dimulai dengan mengambil **169 entri** dari tabel `lexicons` di database, lalu menyusunnya menjadi format teks terstruktur melalui `prepare_lexicon_text` memakai **7 atribut utama** (`Term`, `Culture`, `Semantic Domain`, `Word Class`, `Definition`, `Variants`, dan `Examples`) sambil melewatkan atribut kosong. Selanjutnya dilakukan *batch encoding* menggunakan model `BAAI/bge-m3` (`sentence-transformers`) dengan `batch_size = 16` (**11 *batch***) dan normalisasi L2 hingga menghasilkan vektor **1024 dimensi** bernorm $1{,}0$. Seluruh vektor **1024-d** tersebut kemudian disimpan ke kolom `embedding` (`vector(1024)`) pada database PostgreSQL. Pada tahap akhir sebelum selesai, dibangun indeks **HNSW** (`lexicon_embedding_hnsw_idx`) menggunakan metrik kosinus (`vector_cosine_ops`) (Malkov & Yashunin, 2020; Liu et al., 2026) sehingga kemiripan semantik dihitung sebagai $\text{similarity} = 1 - \text{cosine\_distance}$.

### 4.1.4 Pengujian Sistem

Tahap pengujian sistem dijalankan pada lingkungan perangkat keras dan perangkat lunak yang telah ditetapkan (Tabel 3.2) untuk mengukur performa temu balik informasi sekaligus profil beban komputasi secara terkontrol. Alur pengujian sistem diilustrasikan pada Gambar 4.5.

```mermaid
---
config:
  look: classic
---
flowchart TD
    S["Start"] --> VAL[("Validation set)")]
    S --> TEST[("Test set")]
    VAL --> GS["Grid Search Alpha"]
    GS --> OPT["Penetapan Konfigurasi Alpha Optimal"]
    TEST --> BCP["BCP Lexical Search (Baseline)"]
    TEST --> WU["Warmup Query"]
    WU --> M1["Uji BM25"]
    WU --> M2["Uji BGE-M3"]
    WU --> M3["Uji Hybrid Retrieval"]
    OPT --> M3
    M1 --> HU["Hasil Uji"]
    M2 --> HU
    M3 --> HU
    BCP --> HU
    HU --> ME["Metrik Evaluasi IR"]
    HU --> RU["Resource Usage"]
    ME --> F["Finish"]
    RU --> F
```

Gambar 4.5 Diagram Tahapan Pengujian Sistem

Berdasarkan Gambar 4.5, alur pengujian bercabang dari tahap awal menuju *validation set* (`validation_set.csv`, **15 kueri**) dan *test set* (`test_set.csv`, **60 kueri**, $k = 5$). Pada jalur *validation set*, dilakukan *grid search* parameter $\alpha \in [0{,}00, 1{,}00]$ berinterval **$0{,}05$** (**21 konfigurasi**) dengan *candidate pool* 50 dokumen per jalur, normalisasi Min-Max, dan *weighted score fusion* (Bruch et al., 2023) hingga menetapkan konfigurasi **$\alpha = 0{,}60$** ($w_{\text{dense}} = 0{,}60$; $w_{\text{sparse}} = 0{,}40$) alih-alih $\alpha = 1{,}00$ yang menihilkan kontribusi BM25.

Pada jalur *test set*, pengujian mencatat keluaran Top-5 *baseline* eksternal *BCP Lexical Search* (Yusron & Priyambadha, 2026), sementara tiga metode lokal—**BM25** (`bm25_index.pkl` dengan *exact match boost*), **BGE-M3** (indeks HNSW `<=>`), serta ***Hybrid Retrieval*** (memakai $\alpha$ optimal **$0{,}60$**)—didahului satu *warmup query* untuk mengeliminasi efek *cold-start*. Seluruh keluaran keempat metode dikumpulkan sebagai hasil uji untuk dievaluasi ke dalam **metrik evaluasi IR** sekaligus direkam profil **resource usage**-nya oleh `ResourceMonitor` (latensi via `time.perf_counter()`, CPU/RAM via `psutil`, GPU/VRAM via `nvidia-smi`, *disk footprint*, serta durasi pengindeksan dan *embedding*) sebelum alur selesai.

### 4.1.5 Evaluasi & Pencatatan Hasil

Tahap akhir eksperimen membandingkan daftar Top-5 keluaran setiap metode terhadap *ground truth* berjenjang (`rel` $\in \{0, 1, 2\}$) pada `test_set.csv`. Khusus *baseline* *BCP Lexical Search*, evaluasi utama menormalisasi huruf kapital dan diakritik agar variasi ortografis minor (seperti `Prapen`/`Prapèn` dan `Jimat Klontongan`/`Jimat klontongan`) tidak dihitung gagal, sambil tetap mencatat hasil pencocokan ketat (*strict match*) sebagai pembanding. Dari hasil pencocokan tersebut dihitung rata-rata makro **Precision@5**, **Recall@5**, **MRR**, dan **NDCG@5** dengan fungsi *exponential gain* $(2^{\text{rel}_i} - 1)$ pada keseluruhan (**60 kueri**) maupun per kategori (**20 *Exact term***, **20 *Conceptual***, dan **20 *Mixed***).

Di sisi beban komputasi, latensi per kueri diagregasi menjadi nilai rata-rata (*mean*), median (P50), P95, minimum, maksimum, dan **QPS**, dilengkapi statistik rata-rata serta puncak CPU, RAM RSS, GPU VRAM, dan *disk footprint*. Seluruh hasil evaluasi tersebut kemudian diekspor otomatis ke direktori `Dataset/Evaluation/results/exp_3/` dalam bentuk `evaluation_report.md`, `alpha_tuning_results.csv` dan `alpha_tuning_results.json`, `test_evaluation_results.csv` dan `test_evaluation_results.json`, serta `per_query_results.csv`.
