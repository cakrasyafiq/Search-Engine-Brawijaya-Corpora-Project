## 4.2 Perhitungan Manual

Subbab ini menyajikan perhitungan manual untuk tujuh rumus pada Bab II menggunakan kasus nyata dari **Eksperimen 3 (`Dataset/Evaluation/results/exp_3/`)** pada korpus penuh $N = 169$ entri leksikon dengan batas $K = 5$ dan bobot *Hybrid Retrieval* $\alpha = 0{,}60$ ($w_{\text{dense}} = 0{,}60$; $w_{\text{sparse}} = 0{,}40$).

Kasus yang digunakan adalah kueri *Exact term* **`Q-033`** dengan teks kueri **`"Bantarangin"`** (1 token tunggal: `bantarangin`). Berdasarkan *ground truth* pada `test_set.csv`, terdapat **4 dokumen relevan** untuk `Q-033`, yaitu `Bantarangin` ($\text{rel} = 2$), `Reog Bantarangin` ($\text{rel} = 2$), `Klanasewandana` ($\text{rel} = 1$), dan `Pujangga Anom` ($\text{rel} = 1$).

### 4.2.1 BM25

Berdasarkan Subbab 2.3.1, rumus skor Okapi BM25 dan bobot IDF adalah:

$$\text{BM25}(D, Q) = \sum_{i=1}^{n} \text{IDF}(q_i) \cdot \frac{tf(q_i, D) \cdot (k_1 + 1)}{tf(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

$$\text{IDF}(q_i) = \ln \left( \frac{N - n(q_i) + 0{,}5}{n(q_i) + 0{,}5} + 1 \right)$$

Pada `exp_3`, parameter indeks adalah $N = 169$, $\text{avgdl} = 72{,}4266$, $k_1 = 1{,}5$, dan $b = 0{,}75$. Token `bantarangin` muncul pada $n(\text{bantarangin}) = 5$ dokumen sehingga diperoleh $\text{IDF}(\text{bantarangin}) = 3{,}4311$. Hasil perhitungan BM25 untuk seluruh 5 dokumen yang cocok (beserta pengali *exact match boost* sistem: $\times 1{,}40$ untuk kecocokan penuh `term` dan $\times 1{,}15$ untuk *substring* `term`) disajikan pada Tabel 4.1.

Tabel 4.1 Perhitungan Skor BM25 Kueri `Q-033` (`"Bantarangin"`)

| Peringkat | Istilah (*Term*) | $tf(q, D)$ | $\|D\|$ | $L(D) = 1 - b + b\frac{\|D\|}{\text{avgdl}}$ | Skor Dasar BM25 | *Boost* | Skor Akhir ($S_{\text{sparse}}$) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | `Bantarangin` | 7,0 | 120,6 | 1,4989 | 6,4924 | $\times 1{,}40$ | **9,0893** |
| **2** | `Reog Bantarangin` | 8,0 | 120,3 | 1,4957 | 6,6989 | $\times 1{,}15$ | **7,7037** |
| **3** | `Klanasewandana` | 2,0 | 106,3 | 1,3508 | 4,2610 | $\times 1{,}00$ | **4,2610** |
| **4** | `Pujangga Anom` | 3,0 | 182,3 | 2,1378 | 4,1460 | $\times 1{,}00$ | **4,1460** |
| **5** | `Jathil` | 1,0 | 121,5 | 1,5082 | 2,6294 | $\times 1{,}00$ | **2,6294** |

### 4.2.2 Min-Max Normalization

Berdasarkan Subbab 2.6.1, rumus normalisasi Min-Max adalah:

$$S' = \frac{S - S_{\min}}{S_{\max} - S_{\min}}$$

Pada kueri `Q-033` dalam `exp_3`, rentang skor kandidat masing-masing jalur adalah:
- **BM25 (5 kandidat)**: $S_{\max,\text{sparse}} = 9{,}0893$ (`Bantarangin`) dan $S_{\min,\text{sparse}} = 2{,}6294$ (`Jathil`). Dokumen yang tidak muncul pada BM25 diberi $S'_{\text{sparse}} = 0{,}0000$.
- **BGE-M3 (50 kandidat)**: $S_{\max,\text{dense}} = 0{,}5359$ (`Bantarangin`) dan $S_{\min,\text{dense}} = 0{,}3353$ (`Wirasa`).

Hasil normalisasi Min-Max untuk enam kandidat teratas gabungan jalur disajikan pada Tabel 4.2.

Tabel 4.2 Hasil Normalisasi Min-Max Kueri `Q-033` (`"Bantarangin"`)

| Istilah (*Term*) | $S_{\text{sparse}}$ | $S'_{\text{sparse}}$ | $S_{\text{dense}}$ | $S'_{\text{dense}}$ |
| :--- | :---: | :---: | :---: | :---: |
| `Bantarangin` | 9,0893 | **1,0000** | 0,5359 | **1,0000** |
| `Reog Bantarangin` | 7,7037 | 0,7855 | 0,4902 | 0,7722 |
| `Pujangga Anom` | 4,1460 | 0,2348 | 0,4615 | 0,6291 |
| `Klanasewandana` | 4,2610 | 0,2526 | 0,3920 | 0,2827 |
| `Brangkangan` | — | 0,0000 | 0,4042 | 0,3435 |
| `Jathil` | 2,6294 | 0,0000 | 0,4035 | 0,3400 |

### 4.2.3 Weighted Score Fusion

Berdasarkan Subbab 2.6.2, rumus penggabungan skor terbobot dengan $\alpha = 0{,}60$ ($1 - \alpha = 0{,}40$) adalah:

$$S_{\text{hybrid}}(d, q) = \alpha \cdot S'_{\text{dense}}(d, q) + (1 - \alpha) \cdot S'_{\text{sparse}}(d, q)$$

Hasil penggabungan dan pemeringkatan Top-5 untuk kueri `Q-033` disajikan pada Tabel 4.3, yang cocok dengan luaran aktual `Hybrid Search (alpha=0.60)` pada `exp_3/per_query_results.csv`.

Tabel 4.3 Hasil *Weighted Score Fusion* ($\alpha = 0{,}60$) dan Peringkat Top-5 Kueri `Q-033`

| Peringkat ($i$) | Istilah (*Term*) | $0{,}60 \cdot S'_{\text{dense}}$ | $0{,}40 \cdot S'_{\text{sparse}}$ | $S_{\text{hybrid}}$ | Relevansi ($\text{rel}_i$) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **1** | `Bantarangin` | 0,6000 | 0,4000 | **1,0000** | 2 |
| **2** | `Reog Bantarangin` | 0,4633 | 0,3142 | **0,7775** | 2 |
| **3** | `Pujangga Anom` | 0,3775 | 0,0939 | **0,4714** | 1 |
| **4** | `Klanasewandana` | 0,1696 | 0,1010 | **0,2706** | 1 |
| **5** | `Brangkangan` | 0,2061 | 0,0000 | **0,2061** | 0 |

### 4.2.4 Precision

Berdasarkan Subbab 2.7.1, rumus *Precision@K* untuk $K = 5$ adalah:

$$\text{Precision}@5 = \frac{\text{Jumlah dokumen relevan pada } 5 \text{ hasil teratas}}{5}$$

Perhitungan $\text{Precision}@5$ untuk luaran Top-5 `Hybrid Search (alpha=0.60)` kueri `Q-033` dirangkum pada Tabel 4.4.

Tabel 4.4 Perhitungan Precision@5 Kueri `Q-033`

| Kueri | Daftar Top-5 | Jumlah Relevan ($\text{rel} \ge 1$) | $K$ | $\text{Precision}@5$ |
| :--- | :--- | :---: | :---: | :---: |
| `Q-033` (`Bantarangin`) | `Bantarangin`, `Reog Bantarangin`, `Pujangga Anom`, `Klanasewandana`, `Brangkangan` | 4 | 5 | **0,8000** |

### 4.2.5 Recall

Berdasarkan Subbab 2.7.2, rumus *Recall@K* untuk $K = 5$ adalah:

$$\text{Recall}@5 = \frac{\text{Jumlah dokumen relevan yang ditemukan pada } 5 \text{ hasil}}{\text{Jumlah seluruh dokumen relevan}}$$

Perhitungan $\text{Recall}@5$ untuk kueri `Q-033` terhadap 4 dokumen relevan pada *ground truth* dirangkum pada Tabel 4.5.

Tabel 4.5 Perhitungan Recall@5 Kueri `Q-033`

| Kueri | Relevan Ditemukan pada Top-5 | Total Relevan (*Ground Truth*) | $\text{Recall}@5$ |
| :--- | :---: | :---: | :---: |
| `Q-033` (`Bantarangin`) | 4 | 4 | **1,0000** |

### 4.2.6 Mean Reciprocal Rank (MRR)

Berdasarkan Subbab 2.7.3, rumus *Reciprocal Rank* ($RR_i$) dan *Mean Reciprocal Rank* (MRR) adalah:

$$RR_i = \frac{1}{rank_i}, \qquad \text{MRR} = \frac{1}{|Q|} \sum_{i=1}^{|Q|} \frac{1}{rank_i}$$

Perhitungan MRR menggunakan sampel $|Q| = 3$ kueri aktual dari `exp_3/per_query_results.csv` pada `Hybrid Search (alpha=0.60)` (mencakup kueri utama `Q-033` beserta dua kueri lain dengan posisi relevan pertama berbeda) disajikan pada Tabel 4.6.

Tabel 4.6 Perhitungan *Reciprocal Rank* dan MRR Sampel Kueri Aktual `exp_3`

| Kueri | Tipe | Dokumen Relevan Pertama | Peringkat ($rank_i$) | $RR_i = \frac{1}{rank_i}$ |
| :--- | :--- | :--- | :---: | :---: |
| `Q-033` (`Bantarangin`) | *Exact term* | `Bantarangin` ($\text{rel} = 2$) | 1 | 1,0000 |
| `Q-054` (`riddle in karo ritual`) | *Mixed* | `Tugur` ($\text{rel} = 1$) | 2 | 0,5000 |
| `Q-007` (`requesting a favor`) | *Conceptual* | `Nyambat` ($\text{rel} = 2$) | 3 | 0,3333 |
| **Rata-rata (MRR, $|Q| = 3$)** | | | | **0,6111** |

*(Pada keseluruhan 60 kueri uji di `exp_3`, nilai MRR `Hybrid Search (alpha=0.60)` adalah $0{,}9444$.)*

### 4.2.7 Normalized Discounted Cumulative Gain (NDCG)

Berdasarkan Subbab 2.7.4, rumus $\text{DCG}@K$ dan $\text{NDCG}@K$ untuk $K = 5$ adalah:

$$\text{DCG}@5 = \sum_{i=1}^{5} \frac{2^{\text{rel}_i} - 1}{\log_2(i + 1)}, \qquad \text{NDCG}@5 = \frac{\text{DCG}@5}{\text{IDCG}@5}$$

Perhitungan $\text{DCG}@5$, $\text{IDCG}@5$ (urutan ideal *ground truth* $[2, 2, 1, 1, 0]$), dan $\text{NDCG}@5$ untuk kueri `Q-033` disajikan pada Tabel 4.7.

Tabel 4.7 Perhitungan DCG@5, IDCG@5, dan NDCG@5 Kueri `Q-033`

| Peringkat ($i$) | Istilah (*Term*) | $\text{rel}_i$ | $2^{\text{rel}_i} - 1$ | $\log_2(i + 1)$ | Kontribusi DCG | $\text{rel}_{\text{ideal},i}$ | Kontribusi IDCG |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `Bantarangin` | 2 | 3 | 1,0000 | 3,0000 | 2 | 3,0000 |
| 2 | `Reog Bantarangin` | 2 | 3 | 1,5850 | 1,8928 | 2 | 1,8928 |
| 3 | `Pujangga Anom` | 1 | 1 | 2,0000 | 0,5000 | 1 | 0,5000 |
| 4 | `Klanasewandana` | 1 | 1 | 2,3219 | 0,4307 | 1 | 0,4307 |
| 5 | `Brangkangan` | 0 | 0 | 2,5850 | 0,0000 | 0 | 0,0000 |
| **Total** | | | | | **$\text{DCG}@5 = 5{,}8235$** | | **$\text{IDCG}@5 = 5{,}8235$** |
| **Hasil Akhir** | | | | | **$\text{NDCG}@5 = \frac{5{,}8235}{5{,}8235} = \mathbf{1{,}0000}$** | | |

Nilai $\text{NDCG}@5 = 1{,}0000$ ini identik dengan catatan aktual `Hybrid Search (alpha=0.60)` untuk `Q-033` pada `exp_3/per_query_results.csv`, dan mengungguli BGE-M3 tunggal ($0{,}9260$) karena fusi skor mengangkat `Klanasewandana` kembali masuk ke Top-5.
