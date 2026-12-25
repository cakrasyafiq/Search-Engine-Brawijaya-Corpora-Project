# Draft Presentasi Seminar Hasil Skripsi

**Judul:** Studi Komparatif antara Keyword-Based Search, Semantic Search, dan Hybrid Search pada Sistem Brawijaya Corpora  
**Penulis:** Putra Cakrawala Aulia Syafiq  
**Pembimbing:** Bayu Priyambadha, S.Kom., M.Kom., Ph.D.  
**Target Durasi:** ±15 Menit (16 Slide)

---

## Ringkasan Alokasi Waktu

| Bagian | Slide | Estimasi Durasi |
| :--- | :---: | :---: |
| Pembukaan & Pendahuluan (BAB 1) | Slide 1 – 3 | 2,25 menit |
| Landasan Teori (BAB 2) | Slide 4 | 1,00 menit |
| Metodologi, Desain Eksperimen & Implementasi (BAB 3 – 5) | Slide 5 – 7 | 2,75 menit |
| Hasil Pengujian, Uji Signifikansi & Beban Komputasi (BAB 6.1 – 6.3) | Slide 8 – 12 | 5,25 menit |
| Pembahasan Temuan & Rekomendasi (BAB 6.4 – 6.5) | Slide 13 – 14 | 2,25 menit |
| Kesimpulan, Saran & Penutup (BAB 7) | Slide 15 – 16 | 1,50 menit |
| **Total** | **16 Slide** | **15,00 menit** |

---

## Slide 1: Halaman Judul
**Estimasi Durasi:** 0,5 menit

### Isi Slide
- **Judul:** Studi Komparatif antara *Keyword-Based Search*, *Semantic Search*, dan *Hybrid Search* pada Sistem Brawijaya Corpora
- **Seminar Hasil Skripsi**
- **Nama:** Putra Cakrawala Aulia Syafiq
- **Dosen Pembimbing:** Bayu Priyambadha, S.Kom., M.Kom., Ph.D.
- **Institusi:** Fakultas Ilmu Komputer, Universitas Brawijaya

### Saran Visual
- Logo Universitas Brawijaya & FILKOM UB, desain bersih dengan aksen motif budaya Jawa Timur yang tipis/minimalis.

### Catatan Pembicara (*Speaker Notes*)
> "Selamat pagi/siang Bapak/Ibu dosen penguji dan dosen pembimbing. Perkenalkan, saya Putra Cakrawala Aulia Syafiq. Pada kesempatan seminar hasil kali ini, saya akan mempresentasikan hasil penelitian skripsi saya yang berjudul *Studi Komparatif antara Keyword-Based Search, Semantic Search, dan Hybrid Search pada Sistem Brawijaya Corpora*."

---

## Slide 2: Latar Belakang & Permasalahan (BAB 1)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
- **Brawijaya Corpora Project (BCP):** Korpus digital multimodal yang mendokumentasikan pengetahuan dan ekspresi budaya khas Jawa Timur (teks leksikon, gambar, audio, video, model 3D).
- **Kondisi Saat Ini:** Pencarian leksikon BCP masih mengandalkan pencocokan kata kunci secara leksikal (*full-text search* PostgreSQL).
- **Permasalahan Utama — *Vocabulary Mismatch*:**
  - Pengguna berlatar belakang beragam (pakar budaya vs masyarakat awam).
  - Pengguna awam cenderung mencari dengan sinonim, parafrasa, atau deskripsi konseptual, bukan istilah daerah persis.
  - Akibatnya, dokumen relevan gagal ditemukan karena tidak ada kecocokan kata secara harfiah.
- **Fokus Penelitian:** Membandingkan *Keyword-Based Search* (BM25), *Semantic Search* (BGE-M3), dan *Hybrid Search* untuk menemukan solusi terbaik bagi BCP.

### Saran Visual
- *Screenshot* halaman utama/pencarian BCP (Gambar 2.1 / 2.3) + ilustrasi sederhana *vocabulary mismatch* (misal kueri `"ritual for babies"` → target `"Among-among"`).

### Catatan Pembicara (*Speaker Notes*)
> "Penelitian ini dilatarbelakangi oleh kebutuhan sistem pencarian pada Brawijaya Corpora Project, yaitu korpus digital budaya Jawa Timur. Saat ini, pencarian leksikon di BCP masih mengandalkan pencocokan kata secara leksikal. Masalahnya, pengguna BCP sangat beragam—tidak semua tahu istilah daerahnya. Ketika pengguna awam mengetik deskripsi atau sinonim, terjadi *vocabulary mismatch* sehingga informasi relevan tidak muncul. Oleh karena itu, penelitian ini membandingkan tiga pendekatan *information retrieval*: *keyword-based* dengan BM25, *semantic search* dengan BGE-M3, dan *hybrid search*."

---

## Slide 3: Rumusan Masalah, Tujuan, & Batasan (BAB 1 & 3.2)
**Estimasi Durasi:** 0,75 menit

### Isi Slide
- **Rumusan Masalah:**
  1. Bagaimana perbandingan **kualitas *information retrieval*** antara *keyword-based*, *semantic*, dan *hybrid search* pada dataset BCP?
  2. Bagaimana perbandingan **beban komputasi** ketiga metode dalam memproses kueri?
  3. Pendekatan mana yang **paling efektif** untuk diimplementasikan pada sistem BCP?
- **Batasan & Ruang Lingkup:**
  - Fokus pada **169 entri leksikon tekstual** BCP (8 budaya Jawa Timur); aset multimodal non-teks tidak diuji.
  - Metode: **BM25**, **BGE-M3**, **Hybrid (*weighted score fusion*)**, serta **sistem pencarian BCP saat ini** sebagai *baseline*.
  - Evaluasi pada **5 hasil teratas ($k = 5$)** di lingkungan server uji terpisah.

### Saran Visual
- Layout 2 kolom: kiri berisi 3 poin Rumusan Masalah dengan ikon (Akurasi, Kecepatan/Resource, Rekomendasi), kanan berisi kotak ringkas Ruang Lingkup.

### Catatan Pembicara (*Speaker Notes*)
> "Ada tiga rumusan masalah yang dijawab dalam penelitian ini: pertama perbandingan kualitas temu balik, kedua perbandingan beban komputasi, dan ketiga penentuan metode paling efektif untuk BCP. Ruang lingkup pengujian difokuskan pada 169 entri leksikon tekstual BCP pada kedalaman 5 hasil teratas, dengan menyertakan sistem pencarian BCP saat ini sebagai *baseline*."

---

## Slide 4: Landasan Teori — Tiga Pendekatan IR (BAB 2)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
- **1. *Keyword-Based / Sparse Retrieval* (Okapi BM25):**
  - Pencocokan sintaksis berbasis *inverted index*, menghitung *Term Frequency* (TF), *Inverse Document Frequency* (IDF), dan normalisasi panjang dokumen ($k_1 = 1{,}5$, $b = 0{,}75$).
  - Cepat dan presisi untuk kata eksak, tetapi rentan *vocabulary mismatch*.
- **2. *Semantic / Dense Retrieval* (BAAI/bge-m3 + `pgvector` HNSW):**
  - Model Transformer *multilingual* (>100 bahasa, hingga 8.192 token) mengubah teks menjadi vektor padat **1024 dimensi**.
  - Kemiripan diukur dengan *cosine similarity* dan dipercepat menggunakan indeks graf **HNSW** ($O(\log N)$) di dalam PostgreSQL `pgvector`.
- **3. *Hybrid Retrieval* (*Weighted Score Fusion*):**
  - Menjalankan BM25 dan BGE-M3 secara paralel → **Normalisasi Min-Max** ke rentang $[0, 1]$ → Penggabungan skor:
    $$S_{\text{hybrid}}(d, q) = \alpha \cdot S'_{\text{dense}}(d, q) + (1 - \alpha) \cdot S'_{\text{sparse}}(d, q)$$

### Saran Visual
- Diagram alir *Hybrid Retrieval* (Gambar 2.5) dan ilustrasi ringkas struktur graf berlapis HNSW (Gambar 2.4).

### Catatan Pembicara (*Speaker Notes*)
> "Secara teori, ada tiga metode utama yang dibandingkan. Pertama, BM25 sebagai *sparse retrieval* berbasis TF-IDF dan normalisasi panjang dokumen. Kedua, *dense retrieval* menggunakan model BGE-M3 yang mendukung multibahasa dan menghasilkan vektor 1024 dimensi, disimpan langsung di PostgreSQL memakai ekstensi `pgvector` dengan indeks HNSW agar pencarian tetap cepat. Ketiga, *hybrid retrieval* yang menggabungkan skor keduanya setelah disetarakan skalanya menggunakan normalisasi Min-Max dan bobot $\alpha$."

---

## Slide 5: Metodologi & Lingkungan Penelitian (BAB 3)
**Estimasi Durasi:** 0,75 menit

### Isi Slide
- **Jenis Penelitian:** Kuantitatif dengan pendekatan eksperimen komparatif.
- **Alur 7 Tahapan Penelitian:**
  `Studi Literatur` → `Pengumpulan Dataset` → `Preprocessing` → `Dataset Evaluasi` → `Pengujian` → `Evaluasi & Pembahasan` → `Kesimpulan & Saran`
- **Lingkungan Pengujian:**
  - **Hardware:** AMD Ryzen 5 3600X, RAM 16 GB DDR4, NVIDIA GTX 1650 Super 4 GB, SSD 500 GB.
  - **Software:** Windows 11, Python 3.11, FastAPI/Uvicorn, PostgreSQL 16 + `pgvector` (Docker), PyTorch & `sentence-transformers` (`BAAI/bge-m3`), BM25 *in-memory inverted index* kustom.

### Saran Visual
- Flowchart horizontal 7 tahapan penelitian (adaptasi Gambar 3.1) di bagian atas, diikuti tabel ringkas *Hardware & Tech Stack* di bagian bawah.

### Catatan Pembicara (*Speaker Notes*)
> "Penelitian ini menggunakan metode eksperimen komparatif kuantitatif melalui tujuh tahapan sistematis, mulai dari studi literatur hingga penarikan kesimpulan. Seluruh eksperimen dijalankan pada lingkungan uji lokal yang sama berbasis Python 3.11 dan PostgreSQL 16 dengan ekstensi `pgvector` agar perbandingan performa antar metode adil dan terkontrol."

---

## Slide 6: Dataset Korpus, Dataset Evaluasi, & Metrik (BAB 3.4)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
- **Korpus Leksikon BCP:** **169 entri** dari **8 budaya Jawa Timur** (Tengger, Bojonegoro, Mataraman, Panaragan, Arekan, Osing, Pandalungan, Madura).
- **Dataset Evaluasi (75 Kueri Unik | 250 Pasangan Relevansi):**
  - Disusun dari gabungan kueri buatan manusia & *LLM Synthetic Query Generation*, dinilai dengan skala *graded relevance* (**2 = sangat relevan**, **1 = relevan**) berbantuan *LLM-as-a-Judge*.
  - **3 Kategori Seimbang (masing-masing 25 kueri):**
    - *Exact Term* (misal: `"Cangkriman"`)
    - *Conceptual* (misal: `"ritual for babies"` → *Among-among*)
    - *Mixed* (misal: `"mortar and pestle"` → *Alu, Lumpang*)
  - **Split Terstratifikasi 20:80** (cegah *data leakage*): **15 kueri validasi** (*tuning* $\alpha$) & **60 kueri uji** (evaluasi akhir).
- **Metrik Evaluasi ($k = 5$):**
  - **Kualitas IR:** Precision@5, Recall@5, MRR, **NDCG@5** (metrik utama *graded relevance*).
  - **Beban Komputasi:** *Indexing/Embedding Time*, *Query Latency* (Mean, P50, P95, QPS), Storage, RAM, VRAM, CPU.

### Saran Visual
- Diagram pembagian dataset 75 kueri (25 Exact, 25 Conceptual, 25 Mixed) → 15 Validasi (20%) & 60 Uji (80%), plus contoh kecil dari Tabel 3.3.

### Catatan Pembicara (*Speaker Notes*)
> "Korpus yang digunakan terdiri atas 169 leksikon dari 8 budaya Jawa Timur. Untuk evaluasi, disusun 75 kueri uji dengan 250 pasangan penilaian relevansi berjenjang 1 dan 2, terbagi merata menjadi 3 kategori: *exact term*, *conceptual*, dan *mixed*. Dataset evaluasi ini dipecah terstratifikasi 20:80 menjadi 15 kueri validasi untuk *tuning* parameter $\alpha$ dan 60 kueri uji untuk evaluasi akhir guna mencegah *data leakage*. Kualitas diukur dengan Precision@5, Recall@5, MRR, dan NDCG@5, dilengkapi pemantauan beban komputasi."

---

## Slide 7: Alur Eksperimen & Implementasi Sistem (BAB 4 & 5)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
- **1. Dataset Preprocessing (`models.py`, `seed.py`, `dataset.py`):**
  - *Seeding* 169 entri CSV ke tabel `lexicons` PostgreSQL 16 (dengan kolom `embedding Vector(1024)`).
  - Pemisahan deterministik (`seed=42`) `validation_set.csv` & `test_set.csv`.
- **2. Data Indexing BM25 (`tokenizer.py`, `bm25_index.py`):**
  - Normalisasi NFKD (*strip accents*, misal `Prapèn` → `prapen`), *lowercase*, ekspansi kata majemuk.
  - **8 atribut berbobot:** `term` (3,0), `variants` (2,2), `semantic_domain` (1,5), `culture` & `usage_context` (1,3), `categories` (1,2), `definition` & `examples` (1,0) → *cache* `bm25_index.pkl` (2.461 token unik).
- **3. Data Embedding BGE-M3 (`semantic_service.py`):**
  - Format teks terstruktur dari **7 atribut utama**, *batch encoding* (`batch_size=16`, normalisasi L2) → simpan ke `pgvector` + bangun indeks HNSW (`vector_cosine_ops`).
- **4. Pengujian & Monitoring (`alpha_optimizer.py`, `evaluator.py`, `resource_monitor.py`):**
  - *Grid search* $\alpha$ pada 15 kueri validasi → *warmup query* → pengujian 60 kueri uji ($k=5$, *candidate pool* 50 untuk *hybrid*) dengan sampling CPU/RAM/GPU tiap 0,05 detik.

### Saran Visual
- Flowchart 5 tahapan eksperimen (adaptasi Gambar 4.1 & 4.5) yang menampilkan cabang BM25 dan BGE-M3 bertemu di *Hybrid* dan *Evaluator*.

### Catatan Pembicara (*Speaker Notes*)
> "Secara implementasi, eksperimen berjalan dalam empat alur utama. Pertama, *seeding* 169 data ke PostgreSQL. Kedua, pembangunan indeks BM25 *in-memory* menggunakan 8 atribut berbobot dengan normalisasi aksen NFKD. Ketiga, *embedding* 7 atribut terstruktur menggunakan BGE-M3 menjadi vektor 1024 dimensi di `pgvector` dengan indeks HNSW. Keempat, eksekusi *grid search* pada data validasi, dilanjutkan pengujian 60 kueri uji yang diawali *warmup query* sambil memantau penggunaan CPU, RAM, VRAM, dan latensi secara *real-time*."

---

## Slide 8: Hasil 1 — Penentuan Parameter $\alpha$ Optimal (BAB 6.1)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
- **Metode:** *Grid search* 21 konfigurasi $\alpha \in [0{,}00, 1{,}00]$ (interval 0,05) pada 15 kueri validasi ($W_{\text{dense}} = \alpha$, $W_{\text{sparse}} = 1 - \alpha$).
- **Temuan *Grid Search*:**
  - Skor tertinggi mentah muncul di $\alpha = 1{,}00$ (NDCG@5 = 0,8311; MRR = 0,9667), namun $W_{\text{sparse}} = 0$ berarti sistem berubah menjadi BGE-M3 tunggal (bukan lagi *hybrid*).
  - Diterapkan batas kontribusi seimbang $\min(\alpha, 1 - \alpha) \ge 0{,}40$ ($\alpha \in [0{,}40, 0{,}60]$) agar kedua komponen berperan aktif.
- **Konfigurasi Terpilih:** **$\alpha = 0{,}60$** (60% BGE-M3, 40% BM25)
  - Meraih skor tertinggi di rentang seimbang: **NDCG@5 = 0,7966**, **MRR = 0,8889**, Exact Term = 0,9689, Conceptual = 0,6453, Mixed = 0,7756.

### Saran Visual
- **Tampilkan Gambar 6.1** (`gambar_6_1_kurva_alpha.png`) — Kurva perubahan metrik evaluasi terhadap $\alpha$, beri *highlight* kotak/garis vertikal pada rentang seimbang $[0{,}40, 0{,}60]$ dan titik $\alpha = 0{,}60$.

### Catatan Pembicara (*Speaker Notes*)
> "Masuk ke bagian hasil, tahap pertama adalah menentukan bobot $\alpha$ optimal untuk *hybrid retrieval* melalui *grid search* 21 konfigurasi pada 15 kueri validasi. Seperti terlihat pada grafik, skor tertinggi memang berada di $\alpha = 1{,}00$, tetapi itu menghilangkan kontribusi BM25 sepenuhnya sehingga tidak lagi bersifat *hybrid*. Oleh karena itu, diterapkan batas kontribusi minimum 40% untuk masing-masing metode pada rentang $\alpha$ 0,40 hingga 0,60. Di dalam rentang tersebut, $\alpha = 0{,}60$ mencatat performa tertinggi dengan NDCG@5 sebesar 0,7966 dan MRR 0,8889, sehingga ditetapkan sebagai konfigurasi *hybrid* pada pengujian akhir."

---

## Slide 9: Hasil 2 — Kualitas IR Keseluruhan (BAB 6.2)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
**Hasil Evaluasi pada 60 Kueri Uji ($k = 5$):**

| Metode Penelusuran | Precision@5 | Recall@5 | MRR | NDCG@5 |
| :--- | :---: | :---: | :---: | :---: |
| *BCP Lexical Search (Baseline)* | 0,1633 | 0,2722 | 0,3250 | 0,2589 |
| *BM25 (Sparse Retrieval)* | 0,4533 | 0,6806 | 0,8033 | 0,7079 |
| **BGE-M3 (*Dense Retrieval*)** | **0,4733** | **0,7264** | **0,9514** | **0,8239** |
| *Hybrid Retrieval ($\alpha = 0{,}60$)* | **0,4733** | 0,7250 | 0,9444 | 0,8163 |

- **Poin Utama:**
  - Ketiga metode melampaui *baseline* BCP secara masif (+173% hingga +218% pada NDCG@5).
  - **BGE-M3 meraih nilai tertinggi di seluruh metrik** (NDCG@5 = **0,8239**, MRR = **0,9514**).
  - *Hybrid Retrieval* berada di posisi ke-2 dengan selisih sangat tipis di bawah BGE-M3 (-0,0076 pada NDCG@5).

### Saran Visual
- Grafik batang perbandingan 4 metode pada 4 metrik (Gambar 6.2) + *callout badge* menyoroti BGE-M3 (0,8239) vs BCP Baseline (0,2589).

### Catatan Pembicara (*Speaker Notes*)
> "Pada pengujian 60 kueri uji, ketiga metode yang diusulkan jauh melampaui sistem pencarian BCP saat ini yang hanya memperoleh NDCG@5 sebesar 0,2589. Secara keseluruhan, BGE-M3 meraih skor tertinggi di seluruh metrik dengan NDCG@5 0,8239 dan MRR 0,9514. *Hybrid retrieval* menyusul sangat tipis di posisi kedua dengan NDCG@5 0,8163, sedangkan BM25 berada di posisi ketiga dengan NDCG@5 0,7079."

---

## Slide 10: Hasil 3 — Kualitas IR per Kategori Kueri (BAB 6.2)
**Estimasi Durasi:** 1,25 menit

### Isi Slide
**Perbandingan Skor NDCG@5 & MRR per Kategori (20 Kueri/Kategori):**

| Metode | Exact Term (NDCG / MRR) | Conceptual (NDCG / MRR) | Mixed (NDCG / MRR) | Gagal Total (NDCG = 0) |
| :--- | :---: | :---: | :---: | :---: |
| *BCP Baseline* | 0,7767 / 0,9750 | 0,0000 / 0,0000 | 0,0000 / 0,0000 | 40 / 60 |
| *BM25* | **0,9828 / 1,0000** | 0,3409 / 0,4350 | 0,8000 / **0,9750** | 8 / 60 |
| *BGE-M3* | 0,9016 / 0,9625 | **0,8010 / 0,9750** | 0,7693 / 0,9167 | **0 / 60** |
| *Hybrid ($\alpha = 0{,}60$)* | 0,9340 / **1,0000** | 0,7142 / 0,8833 | **0,8007** / 0,9500 | 1 / 60 |

- **Pola Spesialisasi yang Jelas:**
  - **Exact Term:** BM25 terbaik (peringkat #1 di seluruh 20 kueri; NDCG@5 = 1,0 pada 17 kueri).
  - **Conceptual:** BGE-M3 unggul telak (peringkat #1 di 19/20 kueri; **0 kegagalan total**).
  - **Mixed:** *Hybrid* (0,8007) & BM25 (0,8000) unggul tipis atas BGE-M3 (0,7693).
  - **BCP Baseline:** Gagal total (**0,0000**) pada seluruh 40 kueri *conceptual* & *mixed*.

### Saran Visual
- 3 grafik batang berdampingan (adaptasi Gambar 6.3, 6.4, 6.5) untuk *Exact Term*, *Conceptual*, dan *Mixed*, dengan *highlight* pemenang di setiap kategori.

### Catatan Pembicara (*Speaker Notes*)
> "Ketika hasil dipecah per kategori kueri, terlihat spesialisasi tiap metode. Pada kueri *exact term*, BM25 menjadi yang terbaik dengan NDCG@5 0,9828 dan MRR sempurna 1,0. Sebaliknya, pada kueri *conceptual*, BM25 anjlok ke 0,3409 dengan 8 kegagalan total, sementara BGE-M3 unggul jauh di 0,8010 tanpa satu pun kegagalan total. Pada kueri *mixed*, *hybrid* dan BM25 bersaing ketat di angka 0,80. Sementara itu, sistem BCP saat ini gagal total dengan skor nol pada seluruh 40 kueri *conceptual* dan *mixed*."

---

## Slide 11: Hasil 4 — Uji Signifikansi Statistik (BAB 6.2.1)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
- **Metode Uji:** *Two-sided Wilcoxon Signed-Rank Test* ($\alpha = 0{,}05$) pada skor NDCG@5 per kueri (non-parametrik, cocok untuk rentang $[0, 1]$ dengan nilai ekstrem 0 & 1).
- **Ringkasan Hasil Uji Signifikansi (p-value):**

| Pasangan Metode | Keseluruhan (60) | Exact Term (20) | Conceptual (20) | Mixed (20) |
| :--- | :---: | :---: | :---: | :---: |
| Semua Metode vs BCP Baseline | **< 0,0001 (Ya)** | **≤ 0,0196 (Ya)** | **≤ 0,0022 (Ya)** | **0,0001 (Ya)** |
| BGE-M3 vs BM25 | 0,0618 (Tidak) | **0,0124 (BM25 >)** | **0,0003 (BGE >)** | 0,6417 (Tidak) |
| Hybrid vs BM25 | **0,0158 (Hybrid >)** | **0,0107 (BM25 >)** | **0,0004 (Hybrid >)** | 0,9687 (Tidak) |
| BGE-M3 vs Hybrid | 0,7791 (Tidak) | 0,1159 (Tidak) | **0,0186 (BGE >)** | 0,2207 (Tidak) |

- **Makna Statistik:**
  - Keunggulan ketiga metode atas BCP **terbukti signifikan di semua kategori**.
  - Di *Conceptual*, **BGE-M3 signifikan lebih baik daripada Hybrid** ($p = 0{,}0186$).
  - Di keseluruhan, BGE-M3 & Hybrid setara secara statistik ($p = 0{,}7791$), sedangkan BGE-M3 vs BM25 ($p = 0{,}0618$) tidak signifikan secara agregat karena keduanya saling mengungguli di kategori berbeda.

### Saran Visual
- Tabel ringkas dengan kode warna hijau untuk "Signifikan (Ya)" dan abu-abu untuk "Setara (Tidak)".

### Catatan Pembicara (*Speaker Notes*)
> "Untuk memastikan perbedaan skor bukan kebetulan, dilakukan uji *Wilcoxon Signed-Rank* pada taraf signifikansi 0,05. Hasilnya mengonfirmasi bahwa ketiga metode unggul signifikan atas BCP di seluruh kategori. Uji ini juga membuktikan spesialisasi secara statistik: BM25 unggul signifikan di *exact term*, BGE-M3 unggul signifikan atas BM25 maupun *hybrid* di *conceptual*, dan ketiganya setara secara statistik di *mixed*. Pada keseluruhan kueri, BGE-M3 dan *hybrid* terbukti setara secara statistik."

---

## Slide 12: Hasil 5 — Evaluasi Beban Komputasi (BAB 6.3)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
**Perbandingan Efisiensi & Kebutuhan Sumber Daya (169 Entri | 60 Kueri Uji):**

| Parameter Komputasi | BM25 | BGE-M3 | Hybrid ($\alpha = 0{,}60$) |
| :--- | :---: | :---: | :---: |
| *Indexing / Embedding* (Warm) | **167,22 ms** | 301,15 detik | 301,32 detik |
| *Indexing / Embedding* (Cold) | **249,70 ms** | 368,85 detik | 369,10 detik |
| **Latensi Rata-rata / P95** | **0,22 ms / 0,62 ms** | 198,24 ms / 234,94 ms | 203,34 ms / 237,48 ms |
| *Throughput* (QPS) | **4.593,09 QPS** | 5,04 QPS | 4,92 QPS |
| **Ruang Penyimpanan** | **0,33 MB** | 4.353,61 MB (~4,25 GiB) | 4.353,94 MB (~4,25 GiB) |
| RAM Puncak (Delta Kueri) | 1.928,18 MB (**+0,03 MB**) | 1.937,73 MB (+9,30 MB) | 1.938,05 MB (+0,52 MB) |
| CPU Proses Rata-rata / VRAM | **0,00%** / — | 554,02% / 1.582 MiB | 559,65% / 1.535 MiB |

- **Catatan Skalabilitas:**
  - 99,98% penyimpanan BGE-M3 berasal dari bobot model (**konstan $O(1)$**); vektor 169 entri di `pgvector` hanya **676,66 KB** ($O(N)$), dan pencarian HNSW melambat logaritmik **$O(\log N)$**.
  - Latensi ~200 ms masih nyaman bagi pengguna tunggal, namun ~5 QPS perlu optimasi (*caching/batching*) jika trafik tinggi.

### Saran Visual
- Grafik batang perbandingan latensi Mean/P50/P95 (Gambar 6.6) berdampingan dengan tabel ringkas sumber daya.

### Catatan Pembicara (*Speaker Notes*)
> "Dari sisi beban komputasi, terlihat *trade-off* yang sangat kontras. BM25 sangat cepat dan ringan: indeks dibangun dalam 167 milidetik, ukuran penyimpanan hanya 0,33 MB, dan latensi pencarian 0,22 milidetik atau lebih dari 4.500 kueri per detik. Sebaliknya, BGE-M3 dan *hybrid* membutuhkan penyimpanan sekitar 4,25 GiB untuk bobot model, RAM sekitar 1,93 GB, dan latensi rata-rata sekitar 198 hingga 203 milidetik. Meski ~900 kali lebih lambat dari BM25, jeda 200 milidetik masih terasa instan bagi pengguna, dan ukuran modelnya bersifat konstan meskipun jumlah data bertambah di masa depan."

---

## Slide 13: Pembahasan — Tiga Temuan Utama (BAB 6.4)
**Estimasi Durasi:** 1,25 menit

### Isi Slide
1. **Dampak Nyata *Vocabulary Mismatch*:**
   - BM25 tetap gagal pada 8/20 kueri *conceptual* akibat sinonim, variasi morfologi, dan *typo* (misal: `"wife"` vs `"spouse"`, `"composter"` vs `"compost"`, `"powerfull"` vs `"powerful"`).
   - BGE-M3 mengatasi hambatan ini melalui ruang vektor semantik 1024 dimensi (**0 kegagalan total**).
2. **Kelemahan Bobot $\alpha$ Statis pada *Hybrid Retrieval*:**
   - Bobot tetap ($\alpha = 0{,}60$) memperlakukan semua kueri sama rata.
   - Pada kueri *conceptual*, kontribusi paksa 40% dari BM25 justru menurunkan skor NDCG@5 *hybrid* (0,8010 → 0,7142), menahan skor rata-rata *hybrid* di bawah BGE-M3 tunggal.
3. ***Lexical Noise Amplification* pada Normalisasi Min-Max:**
   - Normalisasi Min-Max per kueri selalu memetakan skor BM25 tertinggi di *candidate pool* menjadi **1,0**, walaupun dokumen tersebut sebenarnya tidak relevan (hanya cocok satu kata umum).
   - Skor buatan 1,0 ini terkalikan bobot statis dan menggeser hasil semantik BGE-M3 yang lebih tepat.

### Saran Visual
- 3 kartu temuan (*3-column insight cards*) dengan diagram mini ilustrasi *Lexical Noise Amplification* (Skor BM25 salah tertinggi → Min-Max = 1,0 → menggeser hasil BGE-M3).

### Catatan Pembicara (*Speaker Notes*)
> "Dari analisis per kueri, ditemukan tiga temuan penting. Pertama, keterbatasan pencocokan kata terlihat jelas pada kasus sinonim dan *typo* seperti 'wife' vs 'spouse' atau 'powerfull', yang seluruhnya berhasil diatasi BGE-M3. Kedua, mengapa *hybrid* tidak mengalahkan BGE-M3 tunggal? Penyebabnya adalah bobot $\alpha$ statis yang memaksa skor BM25 tetap masuk sebesar 40% pada kueri *conceptual*. Ketiga, hal ini diperburuk oleh fenomena *lexical noise amplification* pada normalisasi Min-Max: saat BM25 gagal menemukan dokumen relevan, dokumen salah dengan skor tertinggi tetap dinormalisasi menjadi 1,0 sehingga menggeser hasil semantik BGE-M3 yang benar."

---

## Slide 14: Formulasi Rekomendasi untuk BCP (BAB 6.5)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
**Matriks Keputusan Efektivitas vs Efisiensi:**

| Rekomendasi | Metode | Keunggulan Utama | Syarat / Pertimbangan |
| :--- | :--- | :--- | :--- |
| **Rekomendasi Utama (Prioritas Akurasi)** | **BGE-M3 + `pgvector` (HNSW)** | • NDCG@5 tertinggi (**0,8239**) & **0 kegagalan total**<br>• Unggul jauh di kueri *conceptual* (ramah pengguna awam)<br>• Lebih sederhana & cepat daripada *hybrid*, terintegrasi di PostgreSQL 16 | Disk ≥ 5 GB, tambahan RAM 2–4 GB, ekstensi `pgvector` |
| **Rekomendasi Alternatif (Resource Terbatas)** | **BM25 *Multi-Field*** | • Lonjakan NDCG@5 **+173,4%** atas BCP (0,2589 → 0,7079)<br>• Sangat ringan (**0,33 MB**, **0,22 ms**, tanpa GPU)<br>• Terbaik di *exact term* (0,9828) & kuat di *mixed* (0,8000) | Masih rentan *vocabulary mismatch* di kueri *conceptual* (8/60 gagal) |

### Saran Visual
- Dua kotak rekomendasi berdampingan (biru/emas untuk **Rekomendasi Utama: BGE-M3**, hijau/abu-abu untuk **Alternatif Ringan: BM25**) dengan ikon centang dan metrik kunci.

### Catatan Pembicara (*Speaker Notes*)
> "Berdasarkan *trade-off* kualitas dan beban komputasi, kami merumuskan dua rekomendasi untuk Brawijaya Corpora Project. Sebagai rekomendasi utama yang mengutamakan kualitas pencarian, kami memilih BGE-M3 dengan `pgvector` HNSW karena meraih akurasi tertinggi tanpa kegagalan total, ramah bagi pengguna awam yang mencari secara konseptual, serta lebih sederhana diintegrasikan langsung ke PostgreSQL 16 daripada *hybrid*. Namun, apabila infrastruktur server BCP saat ini terbatas, BM25 *multi-field* direkomendasikan sebagai peningkatan cepat yang sangat ringan—hanya 0,33 MB dan tanpa GPU—namun sudah mendongkrak akurasi sebesar 173,4% dibandingkan sistem saat ini."

---

## Slide 15: Kesimpulan & Saran (BAB 7)
**Estimasi Durasi:** 1,0 menit

### Isi Slide
- **Kesimpulan (Menjawab 3 Rumusan Masalah):**
  1. **Kualitas IR:** Seluruh metode unggul signifikan atas BCP (0,2589). **BGE-M3 tertinggi secara keseluruhan** (NDCG@5 = 0,8239; terbaik di *conceptual*), *Hybrid* ke-2 (0,8163; terbaik di *mixed*), BM25 ke-3 (0,7079; terbaik di *exact term*).
  2. **Beban Komputasi:** BM25 jauh paling ringan (0,22 ms; 0,33 MB; +0,03 MB RAM). BGE-M3 & *Hybrid* butuh ~198–203 ms, ~4,25 GiB disk, ~1,93 GB RAM, dan ~301 detik *embedding* awal.
  3. **Rekomendasi:** **BGE-M3 + `pgvector`** sebagai rekomendasi utama; **BM25 *multi-field*** sebagai alternatif ringan siap pakai.
- **Saran Pengembangan:**
  1. **Dynamic $\alpha$ / RRF:** Bobot adaptif sesuai jenis kueri atau *Reciprocal Rank Fusion* untuk mengatasi *lexical noise amplification*.
  2. ***Reranker*:** Menambah *cross-encoder reranker* untuk memperhalus urutan kandidat teratas.
  3. **Optimasi Produksi:** *Query caching*, *request batching*, dan kuantisasi model (ONNX Runtime / FP16 / INT8).
  4. **Data & Multimodal:** Pembersihan *typo* korpus (misal *"scared"* → *"sacred"*), *stemming/lemmatization*, serta perluasan `pgvector` ke pencarian multimodal (gambar, audio, video, 3D).

### Saran Visual
- Layout 2 kolom: kiri **Kesimpulan** (3 poin bernomor), kanan **Saran** (4 poin ikon arah pengembangan).

### Catatan Pembicara (*Speaker Notes*)
> "Sebagai penutup, ketiga rumusan masalah telah terjawab secara empiris: BGE-M3 unggul pada kualitas keseluruhan dan kueri konseptual, BM25 unggul jauh pada efisiensi komputasi dan kueri eksak, sehingga BGE-M3 dengan `pgvector` menjadi rekomendasi utama dan BM25 menjadi alternatif ringan. Untuk penelitian lanjutan dan pengembangan BCP, kami menyarankan penerapan bobot $\alpha$ dinamis atau RRF, penambahan *reranker*, optimasi inferensi dengan *caching* atau kuantisasi ONNX/INT8, serta pembersihan *typo* korpus dan perluasan `pgvector` untuk pencarian multimodal."

---

## Slide 16: Penutup & Sesi Tanya Jawab
**Estimasi Durasi:** 0,5 menit

### Isi Slide
- **Terima Kasih**
- *Studi Komparatif antara Keyword-Based Search, Semantic Search, dan Hybrid Search pada Sistem Brawijaya Corpora*
- **Putra Cakrawala Aulia Syafiq**
- Sesi Tanya Jawab & Masukan Dosen Penguji

### Saran Visual
- Desain bersih senada dengan Slide 1.

### Catatan Pembicara (*Speaker Notes*)
> "Demikian presentasi hasil penelitian skripsi saya. Terima kasih atas perhatian Bapak dan Ibu dosen penguji serta dosen pembimbing. Selanjutnya, saya siap menerima pertanyaan, kritik, dan saran untuk penyempurnaan penelitian ini."

---

## Lampiran: Antisipasi Pertanyaan Penguji (Persiapan Q&A)

1. **Mengapa di *grid search* $\alpha = 1{,}00$ tertinggi tapi malah memilih $\alpha = 0{,}60$?**
   - Karena $\alpha = 1{,}00$ berarti bobot BM25 = 0, sehingga metode *hybrid* berubah menjadi BGE-M3 murni. Batas $\min(\alpha, 1-\alpha) \ge 0{,}40$ diterapkan agar pengujian benar-benar mengevaluasi penggabungan kedua metode secara seimbang.
2. **Kenapa *Hybrid Search* kalah dari BGE-M3 tunggal padahal menggabungkan dua metode?**
   - Karena dua faktor empiris yang dibahas di BAB 6.4: (1) bobot $\alpha$ statis memaksa 40% skor BM25 masuk di kueri *conceptual*, dan (2) *lexical noise amplification* akibat normalisasi Min-Max yang menaikkan skor dokumen salah BM25 menjadi 1,0.
3. **Kenapa memakai Wilcoxon Signed-Rank Test, bukan Paired t-Test?**
   - Karena skor NDCG@5 terbatas di $[0, 1]$, distribusinya tidak normal (banyak nilai ekstrem 0,0 dan 1,0), dan ukuran sampel per kategori kecil ($n = 20$).
4. **Apakah korpus 169 leksikon cukup representatif untuk skalabilitas BCP ke depan?**
   - 169 entri adalah seluruh data leksikon resmi BCP saat penelitian berlangsung. Secara arsitektur, ukuran model BGE-M3 konstan $O(1)$, penyimpanan vektor tumbuh linear $O(N)$ (~66 MB untuk 16.900 entri), dan indeks HNSW menjaga kompleksitas pencarian tetap $O(\log N)$.
5. **Bagaimana validitas *ground truth* yang dibantu *LLM-as-a-Judge*?**
   - Pembuatan kueri dan penilaian relevansi (*graded* 1 & 2) dilakukan secara gabungan antara penulis (manusia) dan bantuan LLM, serta dibagi terstratifikasi 20:80 (*validation* vs *test*) untuk mencegah *data leakage*.
