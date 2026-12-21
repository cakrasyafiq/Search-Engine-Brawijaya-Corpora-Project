## 4.1 Tahapan Eksperimen

Pelaksanaan eksperimen dalam penelitian ini disusun ke dalam lima tahapan untuk menguji dan membandingkan efektivitas *retrieval* serta beban komputasi dari masing-masing metode IR. Alur tahapan eksperimen disajikan pada Gambar 4.1.

```mermaid
flowchart TB
    S((Start)) --> DP["Dataset Preprocessing"]
    DP --> DI["Data Indexing"]
    DP --> DE["Data Embedding"]
    DI --> PS["Pengujian Sistem"]
    DE --> PS
    PS --> E["Evaluasi"]
    E --> F((End))
```

*Gambar 4.1 Tahapan Eksperimen*

Sebagaimana ditunjukkan pada Gambar 4.1, proses eksperimen dengan *preprocessing* data leksikon dari sistem BCP. Data yang sudah bersih kemudian digunakan untuk membangun masing-masing struktur data untuk *retrieval* menggunakan BM25 & BGE-M3. *Data indexing* digunakan untuk membangun indeks BM25 yang akan digunakan dalam *keyword-based search* menggunakan BM25. *Data embedding* digunakan untuk membangun representasi vektor yang akan digunakan dalam proses *semantic retrieval* menggunakan BGE-M3. Setelah semua kebutuhan data terpenuhi, dilakukan tahap pengujian menggunakan *validation set* & *test set* yang telah disiapkan. Hasil dari pengujian kemudian dicatat dan dievaluasi untuk menentukan mana metode terbaik.

### 4.1.1 Dataset Preprocessing

Tahap *dataset preprocessing* bertujuan menyiapkan korpus leksikon budaya Jawa Timur dan dataset evaluasi agar memiliki struktur data yang bersih, seragam. Alur pelaksanaan tahap *dataset preprocessing* ditunjukkan pada Gambar 4.2.

```mermaid
flowchart TD
    S((Start)) --> DP["Dataset Preprocessing"]
    DP --> DL[/"Dataset leksikon"/]
    DP --> DE[/"Dataset evaluasi"/]
    DL --> P["Parsing atribut & pembersihan data"]
    P --> SE["Seeding"]
    SE --> DB[("Leksikon Database")]
    DE --> SP["Split data"]
    SP -->|20| VAL[("Validation set")]
    SP -->|80| TEST[("Test set")]
    DB --> E((End))
    VAL --> E
    TEST --> E
```

*Gambar 4.2 Tahapan Preprocessing*

Berdasarkan Gambar 4.2, tahapan *preprocessing* dilakukan terhadap dua dataset, yaitu dataset leksikon dan dataset evaluasi. Pemrosesan dataset leksikon dimulai dengan pembersihan data & *parsing* atribut. Data yang sudah bersih kemudian dimuat ke tabel leksikon di PostgreSQL. Untuk dataset evaluasi, 75 kueri uji dipisah secara terstratifikasi berdasarkan Query_type menjadi *validation set* dan *test set*.

### 4.1.2 Data Indexing

Tahap *data indexing* membangun struktur indeks leksikal *in-memory* untuk metode *keyword-based retrieval* menggunakan algoritma Okapi BM25 . Alur tahapan pembentukan indeks BM25 disajikan pada Gambar 4.3.

```mermaid
flowchart TD
    S((Start)) --> DB[("Leksikon Database")]
    DB --> REC["Document Record"]
    REC --> NOR["Text Normalization"]
    NOR --> TOK["Tokenization"]
    TOK --> TF["Hitung frekuensi term"]
    TF --> PD["Hitung panjang dokumen"]
    PD --> INV["Susun inverted index"]
    INV --> IDF["Hitung skor IDF per token"]
    IDF --> OUT[("Indeks BM25")]
    OUT --> F((End))
```

*Gambar 4.3 Tahapan Data Indexing*

Sesuai Gambar 4.3, pembuatan indeks BM25 berawal data yang sudah bersih di basis data yang dimuat ke *Document Record* dengan mengekstrak delapan atribut berbobot. Delapan atribut ini yaitu *term* dengan bobot 3,0, *variants* dengan bobot 2,2, *semantic_domain* dengan bobot 1,5, *culture* dan *usage_context* dengan bobot 1,3, *categories* dengan bobot 1,2, serta *definition* dan *examples* dengan bobot 1,0. Atribut *etymology* tidak digunakan karena memiliki teks yang berbahasa selain bahasa inggris, sehingga berpotensi memicu masalah lintas bahasa.

Teks setiap atribut dinormalisasi dengan dekomposisi NFKD, diubah ke *lowercase* dan ditokenisasi. Selanjutnya, setiap kemunculan token dihitung sesuai bobot atributnya menjadi *weighted_tf* dan panjang dokumen. Data tersebut kemudian disusun menjadi *inverted index* sekaligus menghitung panjang rata-rata dokumen. Dari daftar *postings* tersebut, bobot IDF dihitung per token menggunakan parameter $k = 1{,}5$ dan $b = 0{,}75$ . Indeks BM25 yang terbentuk disimpan ke file *cache* biner bm25_index.pkl.

### 4.1.3 Data Embedding

Tahap *data embedding* membangun representasi vektor untuk jalur *semantic retrieval* menggunakan model BGE-M3 dan mengindeksnya di PostgreSQL melalui ekstensi pgvector . Alur proses *data embedding* diperlihatkan pada Gambar 4.4.

```mermaid
flowchart TD
    S((Start)) --> Q[("Leksikon Database")]
    Q --> FT["Text formating"]
    FT --> BE["Batch encoding"]
    BE --> PG[("Vector database")]
    BE --> HNSW[("Indeks HNSW")]
    PG --> E((End))
    HNSW --> E
```

*Gambar 4.4 Tahapan Data Embedding*

Sesuai Gambar 4.4, tahapan *Data Embedding* diawali dengan memformat data leksikon dari basis data. Data leksikon yang digunakan memakai 7 atribut utama, yaitu *Term*, *Culture*, *Semantic Domain*, *Word Class*, *Definition*, *Variants*, dan *Examples*. Setelah itu, dilakukan *embedding* teks dengan model BGE-M3 menggunakan *batch_size* = 16 dengan 11 *batch* dan normalisasi L2 hingga menghasilkan vektor 1024 dimensi yang disimpan ke kolom *embedding* pada basis data dengan pgvector. Setelah seluruh vektor tersimpan, indeks graf HNSW dibangun menggunakan metrik kosinus untuk menghitung jarak antara vektor dengan cepat.

### 4.1.4 Pengujian Sistem

Alur pengujian sistem secara menyeluruh digambarkan pada diagram alir berikut:

```mermaid
flowchart TD
    S((Start)) --> TEST["Test set"]
    S --> VAL["Validation set"]
    TEST --> BCP["BCP Testing"]
    TEST --> WU["Warm up query"]
    WU --> M1["BM25 Testing"]
    WU --> M2["BGE-M3 Testing"]
    WU --> M3["Hybrid Testing"]
    VAL --> GS["Grid search alpha"]
    GS --> BA["Best alpha"]
    BA --> M3
    BCP --> HU[/"Hasil uji"/]
    M1 --> HU
    M2 --> HU
    M3 --> HU
    HU --> F((End))
```

*Gambar 4.5 Tahapan Pengujian*

Berdasarkan Gambar 4.5, alur pengujian bercabang menjadi tahapan untuk *validation set* dan *test set*. Pada jalur *validation set*, dilakukan *grid search* parameter $\alpha \in [0{,}00, 1{,}00]$ berinterval 0,05. Setiap konfigurasi dicatat skor evaluasinya dan kemudian dibandingkan menggunakan skor NDCG@5 untuk menentukan mana $\alpha$ yang paling cocok dengan dataset leksikon saat ini.

Setelah mendapatkan konfigurasi $\alpha$ yang optimal, pengujian dilakukan dengan *test set* terhadap empat metode yang diuji. Empat metode ini adalah BM25, BGE-M3, *Hybrid Retrieval*, dan sistem pencarian BCP saat ini sebagai *baseline* pengujian. Hasil dari pengujian ini berupa metrik evaluasi IR dari setiap metode dan data pemakaian sumber daya komputasi untuk setiap metode selama pengujian

### 4.1.5 Evaluasi & Pencatatan Hasil

Setelah melakukan pengujian, hasil akan direkap dan dijadikan bahan untuk analisis metode *Information Retrieval* yang paling efektif untuk Brawijaya Corpora Project. Analisis akan dititikberatkan pada aspek aspek berikut:

- **Efektivitas Retrieval**
  Menghitung skor performa penelusuran terhadap *ground truth* menggunakan metrik Precision@K, Recall@K, Mean Reciprocal Rank (MRR), dan Normalized Discounted Cumulative Gain (NDCG@K).
- **Beban Komputasi**
  Menganalisis latensi respon sistem, konsumsi memori, dan efisiensi penyimpanan dari masing-masing pendekatan. Aspek ini menjelaskan kebutuhan komputasi dari setiap metode.
- **Trade-off Kualitas vs Beban**
  Aspek ini membandingkan kualitas hasil *retrieval* dengan beban komputasi setiap metode. Hal ini dilakukan untuk mencari metode dengan *trade-off* kualitas dan beban yang paling sesuai dengan sistem BCP.
