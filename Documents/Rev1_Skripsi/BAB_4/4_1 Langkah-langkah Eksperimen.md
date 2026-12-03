## 4.1 Langkah-langkah Eksperimen

<!-- Kerangka Subbab 4.1:
Jelaskan gambaran umum 5 tahapan utama eksperimen secara berurutan:
1. Dataset Preprocessing
2. Data Indexing
3. Data Embedding
4. Pengujian Sistem
5. Evaluasi & Pencatatan Hasil
-->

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

### 4.1.1 Dataset Preprocessing

<!-- Kerangka 4.1.1:
- Sumber data korpus: Dataset/Lexicon/Lexicon.csv (169 entri leksikon budaya Jawa Timur).
- Proses pembacaan CSV (UTF-8-SIG), pembersihan whitespace, dan konversi tipe data (integer/datetime).
- Database seeding ke tabel `lexicons` pada PostgreSQL 16 (ekstensi `pgvector` aktif).
- Sumber data evaluasi: Dataset/Evaluation/eval_v2/Evaluation_v2.csv (75 kueri unik, 250 pasangan relevansi berjenjang label 1 dan 2).
- Stratified splitting berdasarkan `Query_id` (seed = 42, rasio 20:80):
  - Validation set (20%): 15 kueri (5 Conceptual, 5 Exact term, 5 Mixed) -> validation_set.csv.
  - Test set (80%): 60 kueri (20 Conceptual, 20 Exact term, 20 Mixed) -> test_set.csv.
-->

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

### 4.1.2 Data Indexing

<!-- Kerangka 4.1.2:
- Jalur Sparse Lexical Retrieval (Okapi BM25):
  - Pengambilan seluruh 169 record dari tabel `lexicons`.
  - Seleksi 8 atribut tekstual dengan bobot multi-field: term (3.0), variants (2.2), semantic_domain (1.5), culture (1.3), usage_context (1.3), categories (1.2), definition (1.0), examples (1.0). Atribut `etymology` dikecualikan untuk menghindari derau lintas bahasa.
  - Normalisasi teks (NFKD accent stripping + lowercase) dan tokenisasi kata termasuk ekspansi kata majemuk berpenghubung (contoh: `among-among` -> `among-among`, `among`).
  - Pembentukan in-memory inverted index (postings, weighted tf, doc_lengths, avgdl, dan IDF Robertson-Spärck Jones) dengan hyperparameter k1 = 1.5 dan b = 0.75.
  - Serialisasi dan penyimpanan cache indeks ke berkas `bm25_index.pkl`.
-->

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

### 4.1.3 Data Embedding

<!-- Kerangka 4.1.3:
- Jalur Dense Semantic Retrieval (BAAI/bge-m3):
  - Pemformatan teks terstruktur per leksikon (`prepare_lexicon_text`): Term, Culture, Semantic Domain, Word Class, Definition, Variants, Examples.
  - Pemuatan model pre-trained `BAAI/bge-m3` secara zero-shot.
  - Proses batch encoding (`batch_size = 16`, L2 normalization aktif) menjadi vektor padat 1024 dimensi.
  - Penyimpanan vektor ke kolom `embedding` bertipe `vector(1024)` pada tabel `lexicons` PostgreSQL.
  - Pembangunan indeks HNSW (`lexicon_embedding_hnsw_idx`) dengan operator jarak kosinus (`vector_cosine_ops`).
-->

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

### 4.1.4 Pengujian Sistem

<!-- Kerangka 4.1.4:
- Tahap 1: Penentuan parameter bobot optimal alpha pada `validation_set.csv` (15 kueri) dengan grid search alpha in [0.00, 1.00], step 0.05 (21 konfigurasi) menggunakan candidate pool = max(top_k*3, 50) = 50 dokumen per jalur -> diperoleh alpha optimal = 1.00 (dan alpha pembanding = 0.60).
- Tahap 2: Warmup query pada model dan indeks untuk mengeliminasi bias cold-start.
- Tahap 3: Eksekusi 60 kueri `test_set.csv` pada cutoff k = 5 terhadap seluruh metode:
  1. BCP Lexical Search (Baseline eksternal)
  2. Okapi BM25
  3. BGE-M3 (Dense Vector)
  4. Hybrid Retrieval (alpha = 1.00 dan alpha = 0.60)
- Tahap 4: Pemantauan beban komputasi secara paralel menggunakan modul ResourceMonitor (latensi per kueri, CPU, RAM RSS, GPU VRAM, dan ukuran penyimpanan/disk footprint), serta pengukuran waktu indexing/embedding secara terpisah.
-->

```mermaid
---
config:
  look: classic
---
flowchart TD
    VAL[("validation_set.csv (15 kueri)")] --> GS["Grid Search Alpha [0.00 .. 1.00], step 0.05"]
    GS --> OPT["Pilih Alpha Optimal (NDCG@5 tertinggi)"]
    TEST[("test_set.csv (60 kueri)")] --> BCP["BCP Lexical Search (Baseline)"]
    TEST --> WU["Warmup Query"]
    WU --> M1["Uji BM25 (k=5)"]
    WU --> M2["Uji BGE-M3 (k=5)"]
    WU --> M3["Uji Hybrid (alpha optimal & pembanding, k=5)"]
    OPT --> M3
    M1 --> RM["ResourceMonitor (Latensi, CPU, RAM, VRAM, Disk)"]
    M2 --> RM
    M3 --> RM
    BCP --> OUT["Keluaran Daftar Top-5 & Log Komputasi"]
    RM --> OUT
```

Gambar 4.5 Diagram Tahapan Pengujian Sistem

### 4.1.5 Evaluasi & Pencatatan Hasil

<!-- Kerangka 4.1.5:
- Pembandingan keluaran Top-5 tiap metode terhadap ground truth relevance labels (1 dan 2) pada test_set.csv (menggunakan normalisasi kapitalisasi dan diakritik pada pencocokan term, serta pencatatan hasil strict match untuk baseline BCP).
- Perhitungan metrik IR per kueri dan agregasi rata-rata:
  - Keseluruhan (60 kueri): NDCG@5, MRR, Precision@5, Recall@5.
  - Per segmen kategori kueri: Exact term (20 kueri), Conceptual (20 kueri), Mixed (20 kueri).
- Agregasi statistik beban komputasi: Mean, Median (P50), P95, Min, Max, QPS, CPU/RAM/VRAM, serta Disk Footprint.
- Pencatatan dan penyimpanan artefak hasil eksperimen (`evaluation_report.md`, `alpha_tuning_results.csv/.json`, `test_evaluation_results.csv/.json`, dan `per_query_results.csv`).
-->
