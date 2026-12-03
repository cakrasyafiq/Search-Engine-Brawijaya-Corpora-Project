## 4.2 Perhitungan Manual

<!-- Kerangka Subbab 4.2:
Bagian ini menyajikan contoh perhitungan manual (worked example) yang runtut menggunakan sampel mini dari korpus `Lexicon.csv` (misalnya 3 dokumen sampel: $D_1, D_2, D_3$) dan 1 kueri uji sampel dari `Evaluation_v2.csv` sehingga seluruh tahapan dari subbab 4.2.1 hingga 4.2.10 saling terhubung.
-->

### 4.2.1 Normalisasi Teks

<!-- Kerangka 4.2.1:
- Tuliskan aturan normalisasi teks dan tokenisasi yang digunakan:
  1. Dekomposisi Unicode NFKD & penghapusan tanda diakritik/aksen (`Borèh` -> `Boreh`, `Prapèn` -> `Prapen`).
  2. Case folding ke huruf kecil (`lowercase`) dan pemangkasan spasi berlebih.
  3. Tokenisasi regex kata `[\w]+(?:-[\w]+)*`.
  4. Ekspansi kata majemuk berpenghubung (`among-among` -> `["among-among", "among", "among"]`).
- Sajikan contoh input teks asli (misalnya entri leksikon yang mengandung diakritik dan tanda hubung) beserta hasil tokenisasi akhirnya dalam bentuk tabel ringkas.
-->

### 4.2.2 Indeks BM25

<!-- Kerangka 4.2.2:
- Definisikan bobot multi-field (`term`: 3,0; `variants`: 2,2; `semantic_domain`: 1,5; `culture`: 1,3; `usage_context`: 1,3; `categories`: 1,2; `definition`: 1,0; `examples`: 1,0) serta hyperparameter $k_1 = 1{,}5$ dan $b = 0{,}75$.
- Gunakan 3 dokumen sampel ($D_1, D_2, D_3$):
  1. Hitung frekuensi term terbobot $tf(t, D_j) = \sum_{f} w_f \cdot \text{count}(t, D_{j,f})$.
  2. Hitung panjang efektif dokumen $|D_j| = \sum_{t} tf(t, D_j)$ dan rata-rata panjang dokumen $\text{avgdl} = \frac{1}{N}\sum_{j=1}^{N}|D_j|$.
  3. Susun potongan *inverted index* (`token -> {doc_id: weighted_tf}`).
  4. Hitung $df(t)$ dan $\text{IDF}(t) = \ln\left(1 + \frac{N - df(t) + 0{,}5}{df(t) + 0{,}5}\right)$ untuk setiap token kueri.
-->

### 4.2.3 Indeks HNSW

<!-- Kerangka 4.2.3:
- Jelaskan ilustrasi manual representasi vektor ternormalisasi L2 ($\|v\|_2 = 1$) berdimensi contoh (mis. proyeksi 3–4 dimensi dari ruang 1024-d BGE-M3) untuk kueri $q$ dan dokumen $D_1, D_2, D_3$.
- Hitung kemiripan kosinus (*cosine similarity*) dan jarak kosinus (`vector_cosine_ops` pada `pgvector`):
  $$\text{similarity}(q, d) = \cos(q, d) = \sum_{m} q_m \cdot d_m, \qquad \text{distance}(q, d) = 1 - \cos(q, d)$$
- Berikan simulasi penelusuran graf berlapis HNSW (penentuan level node, *greedy search* dari lapisan teratas menuju Level 0, dan pengambilan *top-k* kandidat beserta skor kemiripan kosinusnya).
-->

### 4.2.4 BM25 Retrieval

<!-- Kerangka 4.2.4:
- Hitung skor BM25 mentah tiap dokumen sampel terhadap kueri $Q$ (dengan himpunan token unik $q_i \in Q$):
  $$\text{BM25}(D, Q) = \sum_{i=1}^{n} \text{IDF}(q_i) \cdot \frac{tf(q_i, D) \cdot (k_1 + 1)}{tf(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$
- Terapkan pengali *exact match boost*:
  - $\times 1{,}40$ jika `normalize_text(D.term) == normalize_text(Q)`
  - $\times 1{,}15$ jika `normalize_text(Q)` merupakan *substring* dari `normalize_text(D.term)`
- Sajikan tabel peringkat hasil BM25 (skor mentah dan urutan ranking).
-->

### 4.2.5 Minmax Normalization

<!-- Kerangka 4.2.5:
- Ambil skor mentah kandidat dari jalur BM25 ($S_{\text{sparse}}$) dan jalur BGE-M3/HNSW ($S_{\text{dense}}$) untuk kueri sampel yang sama.
- Hitung $S_{\min}$ dan $S_{\max}$ masing-masing jalur, lalu terapkan rumus normalisasi Min-Max:
  $$S' = \frac{S - S_{\min}}{S_{\max} - S_{\min}}$$
- Jelaskan pula aturan *edge case* (jika $S_{\max} = S_{\min}$, bernilai $1{,}0$ bila $> 0$ atau $0{,}0$ bila $\le 0$; dokumen yang tidak muncul di salah satu kandidat diberi skor ternormalisasi $0{,}0$).
- Sajikan tabel perbandingan skor sebelum dan sesudah normalisasi Min-Max.
-->

### 4.2.6 Weighted Score Fusion

<!-- Kerangka 4.2.6:
- Hitung skor gabungan *hybrid* pada gabungan himpunan kandidat (*candidate union*) menggunakan rumus:
  $$S_{\text{hybrid}}(d, q) = \alpha \cdot S'_{\text{dense}}(d, q) + (1 - \alpha) \cdot S'_{\text{sparse}}(d, q)$$
- Tunjukkan contoh perhitungan untuk dua skenario bobot yang diuji, misalnya $\alpha = 0{,}60$ ($w_{\text{dense}} = 0{,}60, w_{\text{sparse}} = 0{,}40$) dan $\alpha = 1{,}00$ ($w_{\text{dense}} = 1{,}00, w_{\text{sparse}} = 0{,}00$).
- Sajikan daftar peringkat akhir Top-5 hasil fusi skor.
-->

### 4.2.7 Normalized Discounted Cumulative Gain

<!-- Kerangka 4.2.7:
- Gunakan daftar Top-5 hasil retrieval dari contoh sebelumnya dan *ground truth* berjenjang (`rel` $\in \{0, 1, 2\}$) dari kueri uji sampel.
- Hitung:
  1. $\text{DCG}@5 = \sum_{i=1}^{5} \frac{2^{\text{rel}_i} - 1}{\log_2(i + 1)}$
  2. $\text{IDCG}@5$ dengan mengurutkan nilai relevansi *ground truth* secara menurun pada posisi $i = 1 \dots \min(5, |\text{GT}|)$.
  3. $\text{NDCG}@5 = \frac{\text{DCG}@5}{\text{IDCG}@5}$
-->

### 4.2.8 Mean Reciprocal Rank

<!-- Kerangka 4.2.8:
- Identifikasi posisi peringkat pertama dokumen relevan ($\text{rel} \ge 1$) pada daftar Top-5 untuk kueri sampel ($rank_1$).
- Hitung $RR = \frac{1}{rank_1}$ (atau $0$ jika tidak ada dokumen relevan dalam Top-5).
- Tunjukkan contoh agregasi rata-rata $\text{MRR} = \frac{1}{|Q|} \sum_{j=1}^{|Q|} RR_j$ untuk beberapa kueri sampel.
-->

### 4.2.9 Precision

<!-- Kerangka 4.2.9:
- Hitung jumlah dokumen relevan ($\text{rel} \ge 1$) pada Top-5 hasil retrieval.
- Terapkan rumus $\text{Precision}@5 = \frac{|\text{Retrieved}@5 \cap \text{Relevant}|}{5}$ beserta interpretasinya.
-->

### 4.2.10 Recall

<!-- Kerangka 4.2.10:
- Hitung total keseluruhan dokumen relevan untuk kueri tersebut di *ground truth* ($|\text{Total Relevant}|$).
- Terapkan rumus $\text{Recall}@5 = \frac{|\text{Retrieved}@5 \cap \text{Relevant}|}{|\text{Total Relevant}|}$ beserta interpretasinya.
-->
