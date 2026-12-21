# Laporan Uji Signifikansi Statistik (Wilcoxon Signed-Rank Test)

## 1. Tujuan & Konfigurasi Pengujian

Pengujian ini dilakukan untuk memverifikasi apakah selisih skor **NDCG@5** antar-metode penelusuran pada evaluasi Brawijaya Corpora Project bermakna secara statistik atau sekadar fluktuasi kebetulan antar-kueri.

- **Sumber Data:** `Dataset/Evaluation/results/exp_3/per_query_results.csv` (60 kueri uji: 20 *Exact term*, 20 *Conceptual*, 20 *Mixed*).
- **Metrik yang Diuji:** `ndcg@5` per kueri.
- **Metode Uji:** *Two-sided Wilcoxon Signed-Rank Test* (non-parametrik, berpasangan, dengan koreksi *tie*) pada taraf signifikansi $\alpha = 0{,}05$.
- **Metode yang Dibandingkan (4 metode unik → 6 pasangan):**
  1. `BCP Lexical Search (Baseline)`
  2. `BM25`
  3. `BGE-M3`
  4. `Hybrid Search (alpha=0.60)`
  > *Catatan:* `Hybrid Search (alpha=1.0)` tidak diuji terpisah karena hasil NDCG@5-nya identik 100% dengan `BGE-M3` pada seluruh 60 kueri (selisih = `0,0000` di setiap kueri).
- **Cakupan Uji (4 cakupan → total 24 pengujian):** `Overall` ($n = 60$), `Exact term` ($n = 20$), `Conceptual` ($n = 20$), dan `Mixed` ($n = 20$).

---

## 2. Rumus Perhitungan Manual Wilcoxon Signed-Rank Test

Untuk setiap pasangan metode $(A, B)$ pada $n$ kueri:

1. **Selisih per kueri:** $d_i = \text{NDCG}_A(q_i) - \text{NDCG}_B(q_i)$.
2. **Eliminasi seri (*tie*):** Kueri dengan $d_i = 0$ dikeluarkan; tersisa $m$ kueri dengan selisih tidak nol ($m = \text{Menang} + \text{Kalah}$).
3. **Pemeringkatan (*ranking*):** Nilai mutlak $|d_i|$ diurutkan dari terkecil ke terbesar dan diberi peringkat $1, 2, \dots, m$ (nilai $|d_i|$ yang sama diberi peringkat rata-rata).
4. **Statistik $W$:**
   - $W^+ = \sum \text{rank}(d_i > 0)$ dan $W^- = \sum \text{rank}(d_i < 0)$
   - $W = \min(W^+, W^-)$
5. **Pendekatan Normal dengan Koreksi *Tie*:**
   $$\mu_W = \frac{m(m+1)}{4}, \qquad \sigma_W = \sqrt{\frac{m(m+1)(2m+1) - \frac{1}{2}\sum (t_k^3 - t_k)}{24}}$$
   $$z = \frac{W - \mu_W}{\sigma_W}, \qquad p = 2 \cdot \Phi(-|z|)$$
   dengan $t_k$ adalah jumlah observasi pada kelompok peringkat kembar ke-$k$.
6. **Keputusan:** Jika $p < 0{,}05$, $H_0$ ditolak → terdapat perbedaan yang **signifikan secara statistik**.

---

## 3. Hasil Uji Signifikansi per Cakupan Kueri

### 3.1 Keseluruhan (*Overall*, $n = 60$)

| Pasangan Metode (A vs B) | Rata-rata A | Rata-rata B | Selisih (A−B) | M/K/S | $m$ | $W^+$ | $W^-$ | $W$ | $z$ | $p$-value | Status ($\alpha=0{,}05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **BM25** vs BCP Baseline | 0,7079 | 0,2589 | +0,4490 | 47/1/12 | 48 | 1175,00 | 1,00 | 1,00 | -6,0217 | `< 0,0001` | **Signifikan (BM25 unggul)** |
| **BGE-M3** vs BCP Baseline | 0,8239 | 0,2589 | +0,5651 | 56/3/1 | 59 | 1726,00 | 44,00 | 44,00 | -6,3488 | `< 0,0001` | **Signifikan (BGE-M3 unggul)** |
| **Hybrid ($\alpha=0{,}60$)** vs BCP Baseline | 0,8163 | 0,2589 | +0,5574 | 55/3/2 | 58 | 1690,00 | 21,00 | 21,00 | -6,4619 | `< 0,0001` | **Signifikan (Hybrid unggul)** |
| BGE-M3 vs BM25 | 0,8239 | 0,7079 | +0,1160 | 25/25/10 | 50 | 831,00 | 444,00 | 444,00 | -1,8679 | `0,0618` | **Tidak signifikan** |
| **Hybrid ($\alpha=0{,}60$)** vs BM25 | 0,8163 | 0,7079 | +0,1084 | 24/18/18 | 42 | 644,50 | 258,50 | 258,50 | -2,4133 | `0,0158` | **Signifikan (Hybrid unggul)** |
| BGE-M3 vs Hybrid ($\alpha=0{,}60$) | 0,8239 | 0,8163 | +0,0076 | 14/18/28 | 32 | 279,00 | 249,00 | 249,00 | -0,2805 | `0,7791` | **Tidak signifikan** |

### 3.2 Kategori *Exact Term* ($n = 20$)

| Pasangan Metode (A vs B) | Rata-rata A | Rata-rata B | Selisih (A−B) | M/K/S | $m$ | $W^+$ | $W^-$ | $W$ | $z$ | $p$-value | Status ($\alpha=0{,}05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **BM25** vs BCP Baseline | 0,9828 | 0,7767 | +0,2062 | 15/1/4 | 16 | 135,00 | 1,00 | 1,00 | -3,4709 | `0,0005` | **Signifikan (BM25 unggul)** |
| **BGE-M3** vs BCP Baseline | 0,9016 | 0,7767 | +0,1249 | 16/3/1 | 19 | 153,00 | 37,00 | 37,00 | -2,3343 | `0,0196` | **Signifikan (BGE-M3 unggul)** |
| **Hybrid ($\alpha=0{,}60$)** vs BCP Baseline | 0,9340 | 0,7767 | +0,1574 | 16/3/1 | 19 | 169,00 | 21,00 | 21,00 | -2,9779 | `0,0029` | **Signifikan (Hybrid unggul)** |
| BGE-M3 vs **BM25** | 0,9016 | 0,9828 | -0,0812 | 2/13/5 | 15 | 16,00 | 104,00 | 16,00 | -2,5000 | `0,0124` | **Signifikan (BM25 unggul)** |
| Hybrid ($\alpha=0{,}60$) vs **BM25** | 0,9340 | 0,9828 | -0,0488 | 1/12/7 | 13 | 9,00 | 82,00 | 9,00 | -2,5524 | `0,0107` | **Signifikan (BM25 unggul)** |
| BGE-M3 vs Hybrid ($\alpha=0{,}60$) | 0,9016 | 0,9340 | -0,0324 | 1/5/14 | 6 | 3,00 | 18,00 | 3,00 | -1,5724 | `0,1159` | **Tidak signifikan** |

### 3.3 Kategori *Conceptual* ($n = 20$)

| Pasangan Metode (A vs B) | Rata-rata A | Rata-rata B | Selisih (A−B) | M/K/S | $m$ | $W^+$ | $W^-$ | $W$ | $z$ | $p$-value | Status ($\alpha=0{,}05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **BM25** vs BCP Baseline | 0,3409 | 0,0000 | +0,3409 | 12/0/8 | 12 | 78,00 | 0,00 | 0,00 | -3,0606 | `0,0022` | **Signifikan (BM25 unggul)** |
| **BGE-M3** vs BCP Baseline | 0,8010 | 0,0000 | +0,8010 | 20/0/0 | 20 | 210,00 | 0,00 | 0,00 | -3,9213 | `0,0001` | **Signifikan (BGE-M3 unggul)** |
| **Hybrid ($\alpha=0{,}60$)** vs BCP Baseline | 0,7142 | 0,0000 | +0,7142 | 19/0/1 | 19 | 190,00 | 0,00 | 0,00 | -3,8238 | `0,0001` | **Signifikan (Hybrid unggul)** |
| **BGE-M3** vs BM25 | 0,8010 | 0,3409 | +0,4601 | 17/2/1 | 19 | 185,00 | 5,00 | 5,00 | -3,6222 | `0,0003` | **Signifikan (BGE-M3 unggul)** |
| **Hybrid ($\alpha=0{,}60$)** vs BM25 | 0,7142 | 0,3409 | +0,3733 | 16/1/3 | 17 | 152,00 | 1,00 | 1,00 | -3,5745 | `0,0004` | **Signifikan (Hybrid unggul)** |
| **BGE-M3** vs Hybrid ($\alpha=0{,}60$) | 0,8010 | 0,7142 | +0,0868 | 9/3/8 | 12 | 69,00 | 9,00 | 9,00 | -2,3534 | `0,0186` | **Signifikan (BGE-M3 unggul)** |

### 3.4 Kategori *Mixed* ($n = 20$)

| Pasangan Metode (A vs B) | Rata-rata A | Rata-rata B | Selisih (A−B) | M/K/S | $m$ | $W^+$ | $W^-$ | $W$ | $z$ | $p$-value | Status ($\alpha=0{,}05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **BM25** vs BCP Baseline | 0,8000 | 0,0000 | +0,8000 | 20/0/0 | 20 | 210,00 | 0,00 | 0,00 | -3,9244 | `0,0001` | **Signifikan (BM25 unggul)** |
| **BGE-M3** vs BCP Baseline | 0,7693 | 0,0000 | +0,7693 | 20/0/0 | 20 | 210,00 | 0,00 | 0,00 | -3,9240 | `0,0001` | **Signifikan (BGE-M3 unggul)** |
| **Hybrid ($\alpha=0{,}60$)** vs BCP Baseline | 0,8007 | 0,0000 | +0,8007 | 20/0/0 | 20 | 210,00 | 0,00 | 0,00 | -3,9251 | `0,0001` | **Signifikan (Hybrid unggul)** |
| BGE-M3 vs BM25 | 0,7693 | 0,8000 | -0,0307 | 6/10/4 | 16 | 59,00 | 77,00 | 59,00 | -0,4654 | `0,6417` | **Tidak signifikan** |
| Hybrid ($\alpha=0{,}60$) vs BM25 | 0,8007 | 0,8000 | +0,0007 | 7/5/8 | 12 | 39,50 | 38,50 | 38,50 | -0,0392 | `0,9687` | **Tidak signifikan** |
| BGE-M3 vs Hybrid ($\alpha=0{,}60$) | 0,7693 | 0,8007 | -0,0314 | 4/10/6 | 14 | 33,00 | 72,00 | 33,00 | -1,2247 | `0,2207` | **Tidak signifikan** |

*(Keterangan kolom M/K/S = Menang / Kalah / Seri dari sudut pandang Metode A terhadap Metode B.)*

---

## 4. Kesimpulan Utama & Implikasi untuk Bab 6–7 Skripsi

Dari total **24 pengujian** (6 pasangan $\times$ 4 cakupan), sebanyak **18 pasangan berbeda signifikan** ($p < 0{,}05$) dan **6 pasangan tidak berbeda signifikan** ($p \ge 0{,}05$). Berikut poin-poin kuncinya:

1. **Seluruh Metode Baru Unggul Signifikan atas Sistem Eksisting (*BCP Baseline*)**
   - Baik `BM25`, `BGE-M3`, maupun `Hybrid (alpha=0.60)` unggul secara signifikan atas `BCP Lexical Search` di **semua cakupan kueri** ($p < 0{,}0001$ pada *Overall*, $p \le 0{,}0196$ pada *Exact term*, $p \le 0{,}0022$ pada *Conceptual*, dan $p = 0{,}0001$ pada *Mixed*).
   - Klaim peningkatan besar terhadap sistem eksisting Brawijaya Corpora tervalidasi kuat.

2. **Spesialisasi Metode Terbukti Nyata di *Exact Term* dan *Conceptual***
   - Pada ***Exact term***: **BM25 (0,9828)** unggul signifikan atas **BGE-M3 (0,9016; $p = 0{,}0124$)** dan **Hybrid (0,9340; $p = 0{,}0107$)**. Sebaliknya, kenaikan Hybrid atas BGE-M3 (+0,0324) **tidak signifikan** ($p = 0{,}1159$) karena 14 dari 20 kueri bernilai seri.
   - Pada ***Conceptual***: **BGE-M3 (0,8010)** unggul signifikan atas **BM25 (0,3409; $p = 0{,}0003$)** maupun **Hybrid (0,7142; $p = 0{,}0186$)**. Hasil ini secara langsung memperkuat temuan Subbab 6.4.2–6.4.3 bahwa bobot statis $\alpha$ dan *lexical noise amplification* benar-benar menurunkan performa Hybrid secara signifikan pada kueri konseptual.

3. **Kueri *Mixed*: Ketiga Metode Baru Setara Secara Statistik**
   - Meskipun secara numerik **Hybrid (0,8007)** tampak tertinggi, selisihnya terhadap **BM25 (0,8000; $p = 0{,}9687$)** maupun **BGE-M3 (0,7693; $p = 0{,}2207$)** **tidak signifikan secara statistik** (demikian pula BM25 vs BGE-M3, $p = 0{,}6417$).
   - **Implikasi penulisan:** Jangan mengklaim Hybrid "unggul" pada kategori *Mixed*; nyatakan bahwa ketiga metode (BM25, BGE-M3, Hybrid) menunjukkan kinerja yang setara secara statistik pada kueri *Mixed* (dan semuanya unggul signifikan dari BCP Baseline).

4. **Skor Keseluruhan (*Overall*): BGE-M3 vs Hybrid Setara, BGE-M3 vs BM25 *Borderline***
   - **BGE-M3 (0,8239) vs Hybrid (0,8163):** selisih +0,0076 **tidak signifikan** ($p = 0{,}7791$). Secara agregat keduanya setara.
   - **BGE-M3 (0,8239) vs BM25 (0,7079):** secara rata-rata BGE-M3 lebih tinggi +0,1160, namun pada Wilcoxon bernilai $p = 0{,}0618$ (sedikit di atas 0,05 / *borderline*) karena jumlah kemenangan per kueri imbang (25 menang BGE-M3 vs 25 menang BM25, 10 seri)—BM25 menang tipis di banyak kueri *exact/mixed*, sedangkan BGE-M3 menang jauh di kueri *conceptual*. Hal ini mempertegas pentingnya analisis terpisah per kategori kueri.
   - **Hybrid (0,8163) vs BM25 (0,7079):** signifikan ($p = 0{,}0158$).

5. **Justifikasi Rekomendasi Utama (`BGE-M3`) Justru Semakin Kuat**
   - Meskipun secara *overall* BGE-M3 dan Hybrid ($\alpha=0{,}60$) tidak berbeda signifikan ($p = 0{,}7791$), **BGE-M3 tetap merupakan rekomendasi utama yang paling rasional** karena: (a) unggul **signifikan** pada kueri *conceptual* ($p = 0{,}0186$), (b) menjadi satu-satunya metode dengan **0 kegagalan total** dari 60 kueri, (c) latensi rata-rata lebih cepat (198,24 ms vs 203,34 ms), dan (d) arsitektur lebih sederhana tanpa perlu memelihara indeks BM25 terpisah.

---

## 5. Daftar Berkas Artefak

- `wilcoxon_significance_test.py` — Skrip Python standar (tanpa dependensi eksternal) untuk mereproduksi seluruh perhitungan.
- `wilcoxon_summary.csv` — Tabel ringkasan lengkap seluruh 24 pengujian (termasuk $W^+$, $W^-$, $W$, $\mu_W$, koreksi *tie*, $\sigma_W$, $z$, dan $p$-value).
- `manual_calculations/` — 24 berkas CSV perhitungan manual langkah-demi-langkah per kueri (`query_id`, skor A, skor B, $d_i$, $|d_i|$, tanda, peringkat, peringkat bertanda, kontribusi $W^+$, kontribusi $W^-$).
