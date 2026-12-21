## 4.2 Evaluasi Kualitas Information Retrieval

Pengujian kualitas pencarian dilakukan pada *test set* yang berisi 60 kueri uji untuk 5 hasil teratas ($k = 5$) terhadap empat metode, yaitu sistem pencarian BCP saat ini (*baseline*), BM25, BGE-M3, dan *hybrid retrieval* ($\alpha = 0{,}60$). Ringkasan hasil evaluasi keseluruhan ditampilkan pada Tabel 4 dan Gambar 3.

Tabel 4. Hasil metrik evaluasi keseluruhan pada *test set* ($k = 5$)

| Metode Penelusuran | Precision@5 | Recall@5 | MRR | NDCG@5 |
| :--- | :---: | :---: | :---: | :---: |
| *BCP Lexical Search (Baseline)* | 0,1633 | 0,2722 | 0,3250 | 0,2589 |
| BM25 (*Sparse Retrieval*) | 0,4533 | 0,6806 | 0,8033 | 0,7079 |
| BGE-M3 (*Dense Retrieval*) | **0,4733** | **0,7264** | **0,9514** | **0,8239** |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | **0,4733** | 0,7250 | 0,9444 | 0,8163 |

```mermaid
xychart-beta
    title "Perbandingan Metrik Evaluasi Keseluruhan"
    x-axis "Metode" ["BCP", "BM25", "BGE-M3", "Hybrid"]
    y-axis "Skor" 0 --> 1
    bar [0.1633, 0.4533, 0.4733, 0.4733]
    bar [0.2722, 0.6806, 0.7264, 0.7250]
    bar [0.3250, 0.8033, 0.9514, 0.9444]
    bar [0.2589, 0.7079, 0.8239, 0.8163]
```

Gambar 3. Grafik perbandingan metrik evaluasi keseluruhan (urutan batang per metode: Precision@5, Recall@5, MRR, NDCG@5)

Berdasarkan Tabel 4 dan Gambar 3, BGE-M3 memperoleh nilai tertinggi pada seluruh metrik dengan NDCG@5 sebesar 0,8239, MRR sebesar 0,9514, Recall@5 sebesar 0,7264, dan Precision@5 sebesar 0,4733. Posisi kedua ditempati oleh *hybrid retrieval* ($\alpha = 0{,}60$) dengan NDCG@5 sebesar 0,8163, MRR sebesar 0,9444, Recall@5 sebesar 0,7250, dan Precision@5 sebesar 0,4733. Di posisi ketiga, BM25 memperoleh NDCG@5 sebesar 0,7079 (+173,4% dibandingkan sistem BCP), MRR sebesar 0,8033, Recall@5 sebesar 0,6806, dan Precision@5 sebesar 0,4533. Sistem pencarian BCP saat ini berada di posisi terbawah dengan NDCG@5 sebesar 0,2589 dan MRR sebesar 0,3250.

Untuk melihat kinerja tiap metode pada karakteristik kueri yang berbeda, hasil pengujian dipecah ke dalam tiga kategori kueri (*exact term*, *conceptual*, dan *mixed*, masing-masing 20 kueri) seperti disajikan pada Tabel 5 dan Gambar 4.

Tabel 5. Hasil metrik evaluasi berdasarkan kategori kueri ($k = 5$)

| Kategori Kueri | Metode Penelusuran | Precision@5 | Recall@5 | MRR | NDCG@5 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| *Exact Term* | *BCP Lexical Search* | 0,4900 | 0,8167 | 0,9750 | 0,7767 |
| | BM25 (*Sparse*) | **0,5900** | **0,9625** | **1,0000** | **0,9828** |
| | BGE-M3 (*Dense*) | 0,5200 | 0,8375 | 0,9625 | 0,9016 |
| | *Hybrid* ($\alpha = 0{,}60$) | 0,5300 | 0,8542 | **1,0000** | 0,9340 |
| *Conceptual* | *BCP Lexical Search* | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| | BM25 (*Sparse*) | 0,2400 | 0,3417 | 0,4350 | 0,3409 |
| | BGE-M3 (*Dense*) | **0,4100** | **0,6500** | **0,9750** | **0,8010** |
| | *Hybrid* ($\alpha = 0{,}60$) | 0,3900 | 0,6208 | 0,8833 | 0,7142 |
| *Mixed* | *BCP Lexical Search* | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| | BM25 (*Sparse*) | **0,5300** | **0,7375** | **0,9750** | 0,8000 |
| | BGE-M3 (*Dense*) | 0,4900 | 0,6917 | 0,9167 | 0,7693 |
| | *Hybrid* ($\alpha = 0{,}60$) | 0,5000 | 0,7000 | 0,9500 | **0,8007** |

```mermaid
xychart-beta
    title "Perbandingan NDCG@5 per Kategori Kueri"
    x-axis "Kategori Kueri" ["Exact Term", "Conceptual", "Mixed"]
    y-axis "NDCG@5" 0 --> 1
    bar [0.7767, 0.0000, 0.0000]
    bar [0.9828, 0.3409, 0.8000]
    bar [0.9016, 0.8010, 0.7693]
    bar [0.9340, 0.7142, 0.8007]
```

Gambar 4. Grafik perbandingan skor NDCG@5 antar metode per kategori kueri (urutan batang per kategori: BCP, BM25, BGE-M3, Hybrid)

Berdasarkan Tabel 5 dan Gambar 4, pada kelompok kueri *exact term*, BM25 meraih nilai tertinggi karena berhasil menempatkan istilah yang dicari di urutan pertama pada seluruh 20 kueri (MRR = 1,0000) dan mencapai NDCG@5 = 1,0000 pada 17 kueri, diikuti oleh *hybrid retrieval*, BGE-M3, dan sistem BCP. Pada kelompok kueri *conceptual*, BGE-M3 unggul jauh di seluruh metrik dengan menemukan dokumen relevan pada semua 20 kueri dan menempatkan 19 kueri di peringkat pertama, diikuti *hybrid retrieval* dan BM25; sementara sistem pencarian BCP memperoleh 0,0000 karena 19 kueri menghasilkan daftar kosong dan 1 kueri mengembalikan hasil yang salah. Pada kelompok kueri *mixed*, *hybrid retrieval* meraih NDCG@5 tertinggi (0,8007), disusul tipis oleh BM25 (0,8000) yang mencatat nilai tertinggi untuk MRR, Precision@5, dan Recall@5, diikuti BGE-M3 (0,7693), sedangkan sistem BCP kembali bernilai 0,0000 karena seluruh 20 kueri menghasilkan daftar kosong.

Untuk menguji kebermaknaan selisih skor NDCG@5 antar metode, hasil *two-sided Wilcoxon Signed-Rank Test* ($\alpha = 0{,}05$) pada seluruh cakupan kueri dirangkum pada Tabel 6.

Tabel 6. Hasil *Wilcoxon Signed-Rank Test* pada skor NDCG@5 ($\alpha = 0{,}05$)

| Cakupan Kueri | Pasangan (A vs B) | Selisih (A−B) | $W$ | $z$ | $p$-value | Signifikan? |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| *Exact Term* ($n=20$) | BM25 vs BCP | +0,2062 | 1,00 | -3,4709 | 0,0005 | Ya |
| | BGE-M3 vs BCP | +0,1249 | 37,00 | -2,3343 | 0,0196 | Ya |
| | Hybrid vs BCP | +0,1574 | 21,00 | -2,9779 | 0,0029 | Ya |
| | BGE-M3 vs BM25 | -0,0812 | 16,00 | -2,5000 | 0,0124 | Ya |
| | Hybrid vs BM25 | -0,0488 | 9,00 | -2,5524 | 0,0107 | Ya |
| | BGE-M3 vs Hybrid | -0,0324 | 3,00 | -1,5724 | 0,1159 | Tidak |
| *Conceptual* ($n=20$) | BM25 vs BCP | +0,3409 | 0,00 | -3,0606 | 0,0022 | Ya |
| | BGE-M3 vs BCP | +0,8010 | 0,00 | -3,9213 | 0,0001 | Ya |
| | Hybrid vs BCP | +0,7142 | 0,00 | -3,8238 | 0,0001 | Ya |
| | BGE-M3 vs BM25 | +0,4601 | 5,00 | -3,6222 | 0,0003 | Ya |
| | Hybrid vs BM25 | +0,3733 | 1,00 | -3,5745 | 0,0004 | Ya |
| | BGE-M3 vs Hybrid | +0,0868 | 9,00 | -2,3534 | 0,0186 | Ya |
| *Mixed* ($n=20$) | BM25 vs BCP | +0,8000 | 0,00 | -3,9244 | 0,0001 | Ya |
| | BGE-M3 vs BCP | +0,7693 | 0,00 | -3,9240 | 0,0001 | Ya |
| | Hybrid vs BCP | +0,8007 | 0,00 | -3,9251 | 0,0001 | Ya |
| | BGE-M3 vs BM25 | -0,0307 | 59,00 | -0,4654 | 0,6417 | Tidak |
| | Hybrid vs BM25 | +0,0007 | 38,50 | -0,0392 | 0,9687 | Tidak |
| | BGE-M3 vs Hybrid | -0,0314 | 33,00 | -1,2247 | 0,2207 | Tidak |
| Keseluruhan ($n=60$) | BM25 vs BCP | +0,4490 | 1,00 | -6,0217 | < 0,0001 | Ya |
| | BGE-M3 vs BCP | +0,5651 | 44,00 | -6,3488 | < 0,0001 | Ya |
| | Hybrid vs BCP | +0,5574 | 21,00 | -6,4619 | < 0,0001 | Ya |
| | BGE-M3 vs BM25 | +0,1160 | 444,00 | -1,8679 | 0,0618 | Tidak |
| | Hybrid vs BM25 | +0,1084 | 258,50 | -2,4133 | 0,0158 | Ya |
| | BGE-M3 vs Hybrid | +0,0076 | 249,00 | -0,2805 | 0,7791 | Tidak |

Hasil pada Tabel 6 membuktikan bahwa seluruh metode yang diuji unggul secara signifikan dibandingkan sistem pencarian BCP saat ini pada setiap kategori maupun keseluruhan ($p < 0{,}0001$). Uji ini juga memperlihatkan spesialisasi yang jelas antar metode: pada kueri *exact term*, BM25 unggul signifikan atas BGE-M3 ($p = 0{,}0124$) dan *hybrid retrieval* ($p = 0{,}0107$), sedangkan penambahan bobot BM25 pada *hybrid* belum memberikan peningkatan signifikan dibandingkan BGE-M3 ($p = 0{,}1159$). Sebaliknya, pada kueri *conceptual*, seluruh pasangan berbeda signifikan ($p < 0{,}05$), di mana BGE-M3 unggul signifikan atas BM25 ($p = 0{,}0003$) maupun *hybrid retrieval* ($p = 0{,}0186$). Pada kueri *mixed*, kinerja BM25, BGE-M3, dan *hybrid retrieval* setara secara statistik ($p \ge 0{,}2207$). Secara keseluruhan ($n = 60$), *hybrid retrieval* unggul signifikan atas BM25 ($p = 0{,}0158$), sementara selisih BGE-M3 terhadap *hybrid retrieval* (+0,0076; $p = 0{,}7791$) tidak berbeda signifikan dan perbandingan BGE-M3 terhadap BM25 ($p = 0{,}0618$) belum signifikan karena keduanya saling mengungguli pada kategori kueri yang berbeda.
