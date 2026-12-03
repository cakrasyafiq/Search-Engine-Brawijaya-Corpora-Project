## 4.1 Langkah-langkah Eksperimen

Pelaksanaan eksperimen dalam penelitian ini disusun ke dalam lima tahapan berurutan yang saling terintegrasi untuk menguji serta membandingkan efektivitas temu balik dan efisiensi beban komputasi dari pendekatan *keyword-based retrieval* (Okapi BM25), *dense semantic retrieval* (`BAAI/bge-m3`), dan *hybrid retrieval* ($\alpha = 0{,}60$) terhadap sistem *baseline* *BCP Lexical Search*. Kelima tahapan tersebut meliputi: (1) *Dataset Preprocessing*, (2) *Data Indexing* (BM25), (3) *Data Embedding* (`BAAI/bge-m3` dan HNSW), (4) Pengujian Sistem, serta (5) Evaluasi dan Pencatatan Hasil. Alur umum keseluruhan tahapan eksperimen disajikan pada Gambar 4.1.

```mermaid
---
config:
  look: classic
---
flowchart LR
    A["1. Dataset Preprocessing"] --> B["2. Data Indexing (BM25)"]
    B --> C["3. Data Embedding (BGE-M3 & HNSW)"]
    C --> D["4. Pengujian Sistem"]
    D --> E["5. Evaluasi & Pencatatan Hasil"]
```

Gambar 4.1 Diagram Tahapan Eksperimen

Sebagaimana ditunjukkan pada Gambar 4.1, proses eksperimen diawali dengan penyiapan korpus leksikon budaya ke dalam basis data relasional PostgreSQL beserta pemisahan dataset evaluasi menjadi himpunan validasi dan himpunan uji. Selanjutnya, representasi leksikal dan representasi vektor semantik dibangun secara paralel dari korpus yang sama sebagai fondasi jalur penelusuran *sparse* dan *dense*. Kedua jalur tersebut kemudian diuji secara terkontrol pada tahap pengujian sistem—diawali penyetelan parameter fusi $\alpha$ pada *validation set*, pemanasan (*warmup*), dan eksekusi seluruh kueri *test set* disertai pemantauan sumber daya komputasi—sebelum seluruh luaran dievaluasi menggunakan metrik *information retrieval* dan dicatat secara otomatis sebagai artefak hasil eksperimen.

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

Berdasarkan Gambar 4.2, proses penyiapan data terbagi ke dalam dua alur utama yang berjalan terhadap korpus leksikon dan dataset evaluasi:

1. **Penyiapan dan *Seeding* Korpus Leksikon (`Dataset/Lexicon/Lexicon.csv`):**  
   Korpus mentah memuat **169 entri leksikon budaya Jawa Timur** yang tersebar pada **8 domain budaya** (*Arekan*, *Bojonegoro*, *Madura*, *Mataraman*, *Osing*, *Panaragan*, *Pandalungan*, dan *Tengger*) dengan 29 kolom atribut (antara lain `Term`, `Code`, `Culture`, `Sub-culture`, `Word class`, `Language`, `Dialect`, `Semantic domain`, `Usage context`, `Register`, `Phonetic`, `Definition`, `Etymology`, `Variants`, `Examples`, dan `Categories`). Berkas CSV dibaca menggunakan pengodean `UTF-8-SIG` untuk menangani *byte order mark* secara aman. Setiap kolom teks dibersihkan dari spasi berlebih di awal dan akhir (*trimming*), nilai kosong dikonversi menjadi `NULL`, kolom numerik jumlah aset (`Images`, `Audio`, `Video`, `3D models`) dikonversi ke tipe bilangan bulat (*integer*), serta kolom stempel waktu (`Verified at`, `Created`, `Updated`) diparsing ke format *datetime*. Selanjutnya, seluruh 169 entri dimuat secara massal (*bulk insert*) dengan pengecekan duplikasi istilah ke tabel `lexicons` pada **PostgreSQL 16** yang telah mengaktifkan ekstensi `pgvector` dan menyediakan kolom vektor `embedding` berdimensi `1024`.

2. **Pemuatan dan Pemisahan Terstratifikasi Dataset Evaluasi (`Dataset/Evaluation/eval_v2/Evaluation_v2.csv`):**  
   Dataset evaluasi memuat **75 kueri uji unik** yang dipetakan ke dalam **250 pasangan penilaian relevansi berjenjang** (*graded relevance*), terdiri atas **91 pasangan** berlabel `2` (target utama sangat relevan) dan **159 pasangan** berlabel `1` (terkait/relevan), dengan komposisi seimbang yakni **25 kueri *Exact term***, **25 kueri *Conceptual***, dan **25 kueri *Mixed***. Seluruh entri dikelompokkan berdasarkan `Query_id` lalu dipecah secara terstratifikasi menurut tipe kueri (`Query_type`) dengan rasio **20:80** menggunakan `seed = 42` agar tidak terjadi kebocoran data (*data leakage*) antarhimpunan. Hasil pemecahan tersebut menghasilkan dua berkas independen:
   - ***Validation set* (`validation_set.csv`, 20%):** memuat **15 kueri unik** (**5 *Exact term***, **5 *Conceptual***, dan **5 *Mixed***; total **51 pasangan relevansi**) yang dikhususkan untuk pencarian bobot fusi $\alpha$ pada metode *hybrid retrieval*.
   - ***Test set* (`test_set.csv`, 80%):** memuat **60 kueri unik** (**20 *Exact term***, **20 *Conceptual***, dan **20 *Mixed***; total **199 pasangan relevansi**) yang digunakan untuk pengujian akhir seluruh metode secara objektif.

### 4.1.2 Data Indexing

Tahap *data indexing* membangun struktur indeks leksikal *in-memory* untuk jalur *sparse lexical retrieval* menggunakan algoritma Okapi BM25 (Robertson & Zaragoza, 2009). Alur tahapan pembentukan indeks BM25 disajikan pada Gambar 4.3.

```mermaid
---
config:
  look: classic
---
flowchart TD
    S(["Mulai"]) --> Q["Ambil 169 Entri dari Tabel lexicons"]
    Q --> FS["Seleksi 8 Atribut & Pembobotan Multi-Field"]
    FS --> NT["Normalisasi Teks (NFKD, Lowercase) & Tokenisasi"]
    NT --> II["Konstruksi Inverted Index, Document Length, avgdl & IDF"]
    II --> PKL[("Simpan Cache ke bm25_index.pkl")]
    PKL --> E(["Selesai"])
```

Gambar 4.3 Diagram Tahapan Data Indexing

Sesuai Gambar 4.3, langkah-langkah konstruksi indeks BM25 dilakukan sebagai berikut:

1. **Pengambilan Rekaman Korpus:** Seluruh **169 entri** pada tabel `lexicons` di PostgreSQL diambil dan dipetakan ke dalam struktur `DocumentRecord` di memori.
2. **Seleksi Delapan Atribut dan Pembobotan *Multi-Field*:** Dari seluruh atribut yang tersedia, hanya **8 atribut tekstual** yang diikutsertakan ke dalam indeks dengan bobot kontribusi berbeda berdasarkan tingkat spesifisitasnya terhadap entri leksikon, yaitu `term` (**3,0**), `variants` (**2,2**), `semantic_domain` (**1,5**), `culture` (**1,3**), `usage_context` (**1,3**), `categories` (**1,2**), `definition` (**1,0**), dan `examples` (**1,0**). Atribut `etymology` **dikecualikan secara sengaja** guna menghindari derau leksikal lintas bahasa (seperti referensi silang kamus bahasa Belanda dan Jawa Kuno yang tidak relevan dengan kueri pencarian modern).
3. **Normalisasi Teks dan Tokenisasi:** Setiap teks atribut mengalami dekomposisi Unicode **NFKD** (*Normalization Form Compatibility Decomposition*) untuk menghapus tanda diakritik atau aksen (*accent stripping*, misalnya `Prapèn` $\to$ `Prapen`, `Borèh` $\to$ `Boreh`), dilanjutkan konversi ke huruf kecil (*lowercase*) dan pembersihan spasi tepi. Teks ternormalisasi kemudian dipecah menjadi daftar token kata menggunakan ekspresi reguler `[\w]+(?:-[\w]+)*`, disertai ekspansi kata majemuk berpenghubung (*compound expansion*) sehingga istilah reduplikasi atau berpenghubung seperti `among-among` menghasilkan token utuh sekaligus sub-token pembentuknya (`among-among`, `among`, `among`).
4. **Konstruksi *Inverted Index* dan Statistik Korpus:** Untuk setiap dokumen $D_j$, sistem mengakumulasikan frekuensi kemunculan term terbobot $tf(t, D_j)$ serta panjang efektif dokumen $|D_j|$ sebagai jumlah bobot seluruh token pada kedelapan atribut. Dari keseluruhan $N = 169$ dokumen, dihitung panjang dokumen rata-rata korpus ($\text{avgdl} = 72{,}4266$), daftar *postings* pada *inverted index* (`token -> {doc_id: weighted_tf}` dengan total kosakata **2.461 token unik**), serta bobot *Inverse Document Frequency* (IDF) Robertson–Spärck Jones dengan *Okapi smoothing* menggunakan *hyperparameter* standar $k_1 = 1{,}5$ dan $b = 0{,}75$ (Robertson & Zaragoza, 2009).
5. **Persistensi *Cache* Indeks:** Struktur indeks yang telah selesai dibangun diserialisasikan dan disimpan ke berkas biner `bm25_index.pkl` menggunakan modul `pickle` agar layanan pencarian dapat memuat indeks secara instan pada sesi eksekusi berikutnya selama jumlah dokumen pada basis data tetap sinkron.

### 4.1.3 Data Embedding

Tahap *data embedding* membangun representasi vektor padat (*dense vector*) untuk jalur *semantic retrieval* menggunakan model *pre-trained* `BAAI/bge-m3` secara *zero-shot* (Chen et al., 2024) dan mengindeksnya di PostgreSQL melalui ekstensi `pgvector` (Pan et al., 2023; Liu et al., 2026). Alur proses *data embedding* diperlihatkan pada Gambar 4.4.

```mermaid
---
config:
  look: classic
---
flowchart TD
    S(["Mulai"]) --> Q["Ambil 169 Entri dari Tabel lexicons"]
    Q --> FT["Format Teks Terstruktur (prepare_lexicon_text)"]
    FT --> BE["Batch Encoding dengan BAAI/bge-m3 (batch_size=16, L2 Norm)"]
    BE --> PG[("Simpan Vektor 1024-d ke Kolom embedding (pgvector)")]
    PG --> HNSW[("Bangun Indeks HNSW (vector_cosine_ops)")]
    HNSW --> E(["Selesai"])
```

Gambar 4.4 Diagram Tahapan Data Embedding

Rincian tahapan pada Gambar 4.4 meliputi langkah-langkah berikut:

1. **Pengambilan Data dan Pemformatan Teks Terstruktur:** Seluruh **169 entri** dari tabel `lexicons` diambil dan diformat melalui fungsi `prepare_lexicon_text` menjadi teks deskriptif terstruktur per baris yang menggabungkan **7 atribut utama** (`Term`, `Culture`, `Semantic Domain`, `Word Class`, `Definition`, `Variants`, dan `Examples`). Atribut yang bernilai kosong dilewati secara otomatis agar tidak menimbulkan baris label kosong pada masukan *Transformer*.
2. **Pemuatan Model `BAAI/bge-m3` dan *Batch Encoding*:** Model multibahasa `BAAI/bge-m3` dimuat melalui pustaka `sentence-transformers` (memanfaatkan *cache* lokal apabila telah tersedia). Seluruh 169 teks dokumen disandikan secara bertahap dengan ukuran kelompok `batch_size = 16` (**11 *batch***) dan pengaktifan normalisasi L2 (`normalize_embeddings = True`), sehingga setiap entri direpresentasikan sebagai vektor padat berdimensi **1024** dengan panjang norm Euclidean bernilai $1{,}0$.
3. **Penyimpanan Vektor ke PostgreSQL (`pgvector`):** Setiap vektor 1024 dimensi hasil inferensi disimpan langsung ke kolom `embedding` bertipe `vector(1024)` pada baris leksikon terkait di tabel `lexicons`.
4. **Pembangunan Indeks HNSW:** Setelah seluruh vektor tersimpan, dieksekusi perintah DDL PostgreSQL untuk membangun indeks berbasis graf *Hierarchical Navigable Small World* (HNSW) bernama `lexicon_embedding_hnsw_idx` menggunakan kelas operator jarak kosinus (`vector_cosine_ops`) (Malkov & Yashunin, 2020; Liu et al., 2026). Dengan operator jarak kosinus `<=>` pada vektor ternormalisasi L2, skor kemiripan semantik dihitung sebagai $\text{similarity} = 1 - \text{cosine\_distance}$.

### 4.1.4 Pengujian Sistem

Tahap pengujian sistem dijalankan pada lingkungan perangkat keras dan perangkat lunak yang telah ditetapkan (Tabel 3.2) untuk mengukur performa temu balik informasi sekaligus profil beban komputasi secara terkontrol. Alur pengujian sistem diilustrasikan pada Gambar 4.5.

```mermaid
---
config:
  look: classic
---
flowchart TD
    VAL[("validation_set.csv (15 kueri)")] --> GS["Grid Search Alpha [0.00 .. 1.00], step 0.05"]
    GS --> OPT["Penetapan Konfigurasi Alpha = 0.60"]
    TEST[("test_set.csv (60 kueri)")] --> BCP["BCP Lexical Search (Baseline)"]
    TEST --> WU["Warmup Query"]
    WU --> M1["Uji BM25 (k=5)"]
    WU --> M2["Uji BGE-M3 (k=5)"]
    WU --> M3["Uji Hybrid (alpha = 0.60, k=5)"]
    OPT --> M3
    M1 --> RM["ResourceMonitor (Latensi, CPU, RAM, VRAM, Disk)"]
    M2 --> RM
    M3 --> RM
    BCP --> OUT["Keluaran Daftar Top-5 & Log Komputasi"]
    RM --> OUT
```

Gambar 4.5 Diagram Tahapan Pengujian Sistem

Berdasarkan Gambar 4.5, pengujian sistem dilaksanakan melalui empat langkah terstruktur sebagai berikut:

1. **Tahap 1 — Penentuan Parameter Bobot $\alpha$ (*Grid Search*):**  
   Pada himpunan validasi `validation_set.csv` (**15 kueri**: 5 *Exact term*, 5 *Conceptual*, 5 *Mixed*), dilakukan pencarian kisi (*grid search*) terhadap parameter bobot fusi $\alpha \in [0{,}00, 1{,}00]$ dengan interval (*step*) **$0{,}05$** (**21 konfigurasi**). Untuk setiap kueri, kedua jalur penelusuran mengambil *candidate pool* yang diperluas sebanyak `max(top_k * 3, 50) = 50` dokumen, melakukan normalisasi Min-Max per kueri, dan menggabungkan skornya melalui *weighted score fusion* (Bruch et al., 2023). Meskipun titik ekstrem $\alpha = 1{,}00$ secara numerik mencatat nilai tertinggi pada validasi, konfigurasi tersebut menihilkan bobot BM25 ($1 - \alpha = 0{,}00$) sehingga secara fungsional terdegenerasi menjadi identik dengan *dense retrieval* tunggal (`BGE-M3`). Oleh sebab itu, berdasarkan keseimbangan kontribusi antarmetode pada hasil validasi, penelitian ini menetapkan **$\alpha = 0{,}60$** ($w_{\text{dense}} = 0{,}60$; $w_{\text{sparse}} = 0{,}40$) sebagai konfigurasi representatif *Hybrid Retrieval* yang diujikan pada *test set*.
2. **Tahap 2 — Eksekusi *Warmup Query*:**  
   Sebelum pencatatan waktu dan sumber daya dimulai pada tiap metode lokal, dijalankan satu kueri pemanasan (*warmup query*) guna mengeliminasi anomali *cold-start* akibat inisialisasi awal model `BAAI/bge-m3`, alokasi *buffer* GPU/CPU, serta *cache* basis data PostgreSQL.
3. **Tahap 3 — Eksekusi Pengujian pada *Test Set* ($k = 5$):**  
   Seluruh **60 kueri** pada `test_set.csv` (**20 *Exact term***, **20 *Conceptual***, dan **20 *Mixed***) dieksekusi pada kedalaman peringkat $k = 5$ terhadap empat pendekatan penelusuran:
   - ***BCP Lexical Search* (*Baseline* Eksternal):** keluaran Top-5 dari mesin pencari leksikal sistem Brawijaya Corpora yang telah beroperasi (Yusron & Priyambadha, 2026).
   - **Okapi BM25 (*Sparse Retrieval*):** pencarian pada *in-memory inverted index* `bm25_index.pkl` lengkap dengan *exact match boost*.
   - **BGE-M3 (*Dense Retrieval*):** penyandian kueri menjadi vektor 1024 dimensi dan penelusuran indeks HNSW `pgvector` menggunakan operator `<=>`.
   - ***Hybrid Retrieval* ($\alpha = 0{,}60$):** eksekusi paralel BM25 dan BGE-M3 dengan *candidate pool* 50 dokumen per jalur, normalisasi Min-Max per kueri, serta *weighted score fusion* ($w_{\text{dense}} = 0{,}60$; $w_{\text{sparse}} = 0{,}40$).
4. **Tahap 4 — Pemantauan Beban Komputasi:**  
   Selama eksekusi 60 kueri uji pada setiap metode lokal, modul `ResourceMonitor` beroperasi secara paralel pada *background thread* (interval pencuplikan $0{,}05$ detik) untuk merekam latensi tiap kueri menggunakan `time.perf_counter()`, utilisasi CPU proses/sistem dan konsumsi RAM RSS melalui pustaka `psutil`, utilisasi GPU dan pemakaian VRAM melalui utilitas `nvidia-smi`, serta ukuran *disk footprint* (`bm25_index.pkl`, bobot model `BAAI/bge-m3`, dan kolom/indeks `pgvector`). Selain itu, durasi pembentukan indeks BM25 dan *embedding* BGE-M3 + HNSW diukur secara terpisah untuk melengkapi profil *indexing & embedding latency*.

### 4.1.5 Evaluasi & Pencatatan Hasil

Tahap akhir eksperimen membandingkan daftar Top-5 keluaran setiap metode terhadap label *ground truth* pada `test_set.csv` serta mengagregasi seluruh metrik efektivitas dan efisiensi komputasi:

1. **Pencocokan Terstandar Terhadap *Ground Truth*:** Setiap istilah leksikon pada daftar Top-5 dicocokkan terhadap *ground truth* berjenjang (`rel` $\in \{0, 1, 2\}$). Khusus untuk *baseline* eksternal *BCP Lexical Search*, evaluasi utama menerapkan normalisasi huruf kapital dan tanda diakritik standar agar variasi penulisan ortografis minor (seperti `Prapen`/`Prapèn` dan `Jimat Klontongan`/`Jimat klontongan`) tidak salah dihitung sebagai dokumen gagal, sementara hasil pencocokan karakter ketat (*strict match*) tetap dicatat secara transparan sebagai pembanding.
2. **Perhitungan Metrik *Information Retrieval* ($k = 5$):** Untuk setiap kueri dan secara makro rata-rata pada keseluruhan (**60 kueri**) maupun per kategori kueri (**20 *Exact term***, **20 *Conceptual***, dan **20 *Mixed***), dihitung empat metrik evaluasi utama, yaitu **Precision@5**, **Recall@5**, **Mean Reciprocal Rank (MRR)**, dan **Normalized Discounted Cumulative Gain (NDCG@5)** dengan fungsi *exponential gain* $(2^{\text{rel}_i} - 1)$.
3. **Agregasi Statistik Beban Komputasi:** Data latensi per kueri diagregasi menjadi nilai rata-rata (*mean*), median (P50), persentil ke-95 (P95), minimum (*min*), maksimum (*max*), serta laju pemrosesan kueri per detik (*Queries Per Second* / QPS), dilengkapi statistik puncak dan rata-rata CPU, RAM RSS, GPU VRAM, serta *disk footprint*.
4. **Pencatatan dan Ekspor Artefak Hasil Eksperimen:** Seluruh hasil evaluasi disusun dan diekspor secara otomatis ke direktori hasil eksperimen (`Dataset/Evaluation/results/exp_3/`) dalam format laporan ringkas Markdown (`evaluation_report.md`), tabel hasil penyetelan $\alpha$ (`alpha_tuning_results.csv` dan `alpha_tuning_results.json`), rekapitulasi hasil uji akhir (`test_evaluation_results.csv` dan `test_evaluation_results.json`), serta rincian skor per kueri untuk masing-masing metode (`per_query_results.csv`).
