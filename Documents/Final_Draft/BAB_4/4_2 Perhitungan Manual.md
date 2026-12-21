## 4.2 Perhitungan Manual

Subbab ini menyajikan perhitungan manual untuk tujuh rumus pada Bab II menggunakan kasus nyata dari dataset leksikon dan *test set*. Pada perhitungan ini, akan digunakan data korpus penuh yang berarti N=169 entri leksikon dengan batas K=5. Bobot $\alpha$ yang akan digunakan pada *Hybrid Retrieval* adalah $\alpha=0{,}60$.

**Tabel 4.1 Tabel Kasus**

| ID | TYPE | TEXT |
| :--- | :--- | :--- |
| Q-033 | Exact Term | Bantarangin |
| **RELEVANT DOCUMENTS** | | |
| **NO** | **TERM** | **RELAVANCE** |
| 1 | Bantarangin | 2 |
| 2 | Reog Bantarangin | 2 |
| 3 | Klanasewandana | 1 |
| 4 | Pujangga Anom | 1 |

Sesuai dengan Tabel 4.1, kasus yang digunakan adalah kueri *Exact term* Q-033 dengan teks kueri "Bantarangin". Berdasarkan *ground truth*, terdapat 4 dokumen relevan untuk Q-033, yaitu Bantarangin (rel=2), Reog Bantarangin (rel=2), Klanasewandana (rel=1), dan Pujangga Anom (rel=1). Kasus ini akan digunakan dalam perhitungan manual pada sub-bab ini.

### 4.2.1 BM25

Berdasarkan Subbab 2.3.1, rumus skor BM25 dan bobot IDF adalah:

$$\text{BM25}(D, Q) = \sum_{i=1}^{n} \text{IDF}(q_i) \cdot \frac{tf(q_i, D) \cdot (k_1 + 1)}{tf(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

$$\text{IDF}(q_i) = \ln \left( \frac{N - n(q_i) + 0.5}{n(q_i) + 0.5} + 1 \right)$$

Pada perhitungan kali ini, parameter yang digunakan adalah adalah N = 169, avgdl = 72,4266, k = 1,5, dan b = 0,75. Token bantarangin muncul pada n(bantarangin) = 5 dokumen sehingga diperoleh IDF(bantarangin)=3,4311. Hasil perhitungan BM25 untuk seluruh 5 dokumen yang cocok disajikan pada Tabel 4.1

**Tabel 4.2 Tabel Perhitungan BM25**

| Peringkat | Istilah | $tf(q, D)$ | $\|D\|$ | Skor Dasar BM25 | Term Boost | Skor Akhir |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | Bantarangin | 7,0 | 120,6 | 6,4924 | 1,40 | 9,0893 |
| 2 | Reog Bantarangin | 8,0 | 120,3 | 6,6989 | 1,15 | 7,7037 |
| 3 | Klanasewandana | 2,0 | 106,3 | 4,2610 | 1,00 | 4,2610 |
| 4 | Pujangga Anom | 3,0 | 182,3 | 4,1460 | $\times 1{,}00$ | 4,1460 |
| 5 | Jathil | 1,0 | 121,5 | 2,6294 | $\times 1{,}00$ | 2,6294 |

### 4.2.2 Min-Max Normalization

Berdasarkan Subbab 2.6.1, rumus normalisasi Min-Max adalah:

$$S' = \frac{S - S_{\min}}{S_{\max} - S_{\min}}$$

Setelah melakukan pencarian menggunakan BM25 & BGE-M3, kueri Q-033 memiliki rentang skor kandidat masing-masing :

**Tabel 4.3 Tabel Skor Max & Min**

| Method | Candidates | $S_{\max}$ | $S_{\min}$ |
| :--- | :---: | :---: | :---: |
| BM25 | 5 | 9,0893 | 2,6294 |
| BGE-M3 | 50 | 0,5359 | 0,3353 |

Hasil normalisasi Min-Max untuk enam kandidat teratas gabungan jalur disajikan pada Tabel 4.4.

**Tabel 4.4 Tabel Perhitungan Normalisasi Min-Max**

| Istilah | Sparse Skor Awal | Sparse Skor Akhir | Dense Skor Awal | Dense Skor Akhir |
| :--- | :---: | :---: | :---: | :---: |
| Bantarangin | 9,0893 | 1,0000 | 0,5359 | 1,0000 |
| Reog Bantarangin | 7,7037 | 0,7855 | 0,4902 | 0,7722 |
| Pujangga Anom | 4,1460 | 0,2348 | 0,4615 | 0,6291 |
| Klanasewandana | 4,2610 | 0,2526 | 0,3920 | 0,2827 |
| Brangkangan | 0,0000 | 0,0000 | 0,4042 | 0,3435 |
| Jathil | 2,6294 | 0,0000 | 0,4035 | 0,3400 |

### 4.2.3 Weighted Score Fusion

Berdasarkan Subbab 2.6.2, rumus penggabungan skor terbobot dengan $\alpha=0{,}60$ adalah:

$$S_{\text{hybrid}}(d, q) = \alpha \cdot S'_{\text{sparse}}(d, q) + (1 - \alpha) \cdot S'_{\text{dense}}(d, q)$$

Hasil penggabungan dan pemeringkatan Top-5 untuk kueri Q-033 disajikan pada Tabel 4.3.

**Tabel 4.5 Tabel Perhitungan Weighted Score Fusion**

| Peringkat | Istilah | $0{,}6 \times S'_{\text{dense}}$ | $0{,}4 \times S'_{\text{sparse}}$ | $S'_{\text{hybrid}}$ | Skor Relevansi |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | Bantarangin | 0,6000 | 0,4000 | 1,0000 | 2 |
| 2 | Reog Bantarangin | 0,4633 | 0,3142 | 0,7775 | 2 |
| 3 | Pujangga Anom | 0,3775 | 0,0939 | 0,4714 | 1 |
| 4 | Klanasewandana | 0,1696 | 0,1010 | 0,2706 | 1 |
| 5 | Brangkangan | 0,2061 | 0,0000 | 0,2061 | 0 |

### 4.2.4 Precision

Berdasarkan Subbab 2.7.1, rumus Precision@K untuk K=5 adalah:

$$Precision@K = \frac{\text{Jumlah dokumen relevan pada } K \text{ hasil teratas}}{K}$$

Hasil dari *retrieval* dengan metode *hybrid retrieval* pada kueri Q-033 “Bantarangin” mengeluarkan hasil yang bisa dilihat pada tabel 4.6.

**Tabel 4.6 Hasil Hybrid Search Q-033**

| ID | TYPE | TEXT |
| :--- | :--- | :--- |
| Q-033 | Exact Term | Bantarangin |
| **DOCUMENTS RETRIEVED @ K=5** | | |
| **NO** | **TERM** | **RELAVANCE** |
| 1 | Bantarangin | 2 |
| 2 | Reog Bantarangin | 2 |
| 3 | Klanasewandana | 1 |
| 4 | Pujangga Anom | 1 |
| 5 | Brangkangan | 0 |

Berdasarkan tabel 4.5, dokumen relevan yang berhasil didapatkan berjumlah 4. Dengan begitu, nilai Precision@5 yang berhasil didapatkan *hybrid retrieval* pad Q-003 yaitu 4 / 5 = 0,80.

### 4.2.5 Recall

Berdasarkan Subbab 2.7.2, rumus Recall@K untuk K=5 adalah:

$$Recall@K = \frac{\text{Jumlah dokumen relevan yang ditemukan pada } K \text{ hasil}}{\text{Jumlah seluruh dokumen relevan}}$$

Menggunakan data yang sama dari tabel 4.5 untuk metode *hybrid retrieval* terhadap Q-033, dokumen relevan yang berhasil didapatkan berjumlah 4. Jumlah dokumen relevan menurut *ground truth* pada tabel 4.1 adalah 4. Maka dari itu, didapatkan Recall@5 yaitu 4 / 4 = 1,00.

### 4.2.6 Mean Reciprocal Rank

Berdasarkan Subbab 2.7.3, rumus Reciprocal Rank dan Mean Reciprocal Rank adalah:

$$RR_i = \frac{1}{rank_i}$$

$$MRR = \frac{1}{|Q|} \sum_{i=1}^{|Q|} \frac{1}{rank_i}$$

Perhitungan MRR menggunakan sampel 3 kueri dari *test set* pada *hybrid retrieval* disajikan pada Tabel 4.7.

**Tabel 4.7 Perhitungan MRR**

| Text Kueri | Tipe | Dokumen Relevan Pertama | Peringkat | $1/\text{Rank}_i$ | $RR_i$ |
| :--- | :--- | :--- | :---: | :---: | :---: |
| Bantarangin | *Exact term* | Bantarangin | 1 | 1/1 | 1,0000 |
| riddle in karo ritual | *Mixed* | Tugur | 2 | 1/2 | 0,5000 |
| requesting a favor | *Conceptual* | Nyambat | 3 | 1/3 | 0,3333 |
| **MRR (Q=3)** | | | | | **0,6111** |

### 4.2.7 Normalized Discounted Cumulative Gain

Berdasarkan Subbab 2.7.4, rumus NDCG@K untuk K=5 adalah:

$$DCG@K = \sum_{i=1}^{K} \frac{2^{rel_i} - 1}{\log_2(i + 1)}$$

$$NDCG@K = \frac{DCG@K}{IDCG@K}$$

Perhitungan untuk DCG@5, dan IDCG@5 untuk kueri Q-033 menggunakan *hybrid retrieval* ada pada tabel 4.8, 4.9 di bawah ini.

**Tabel 4.8 Perhitungan DCG@5**

| Peringkat | Istilah | $rel_i$ | $2^{rel} - 1$ | $\log_2(i + 1)$ | Kontribusi |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | Bantarangin | 2 | 3 | 1,0000 | 3,0000 |
| 2 | Reog Bantarangin | 2 | 3 | 1,5850 | 1,8928 |
| 3 | Pujangga Anom | 1 | 1 | 2,0000 | 0,5000 |
| 4 | Klanasewandana | 1 | 1 | 2,3219 | 0,4307 |
| 5 | Brangkangan | 0 | 0 | 2,5850 | 0.0000 |
| **Total DCG@5** | | | | | **5,8235** |

**Tabel 4.8 Perhitungan IDCG@5**

| Peringkat | Istilah | $rel_i$ | $2^{rel} - 1$ | $\log_2(i + 1)$ | Kontribusi |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | Bantarangin | 2 | 3 | 1,0000 | 3,0000 |
| 2 | Reog Bantarangin | 2 | 3 | 1,5850 | 1,8928 |
| 3 | Pujangga Anom | 1 | 1 | 2,0000 | 0,5000 |
| 4 | Klanasewandana | 1 | 1 | 2,3219 | 0,4307 |
| 5 | Brangkangan | 0 | 0 | 2,5850 | 0.0000 |
| **Total IDCG@5** | | | | | **5,8235** |

Setelah mendapatkan DCG@5 dan IDCG@5, langkah selanjutnya adalah menghitung NDCG@5 dengan menggunakan rumus berikut:

$$NDCG@K = \frac{DCG@K}{IDCG@K}$$

$$NDCG@5 = \frac{5{,}8235}{5{,}8235}$$

Maka NDCG@5 yang didapatkan adalah 1,0000.
