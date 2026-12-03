## 6.2 Evaluasi Kualitas Information Retrieval

Evaluasi kualitas temu balik informasi dilaksanakan pada *test set* independen yang terdiri atas **60 kueri uji unik** (**20 kueri *exact term***, **20 kueri *conceptual***, dan **20 kueri *mixed***, dengan total **199 pasangan relevansi**) pada kedalaman pemeringkatan $k = 5$. Pengujian membandingkan empat pendekatan: *BCP Lexical Search* (*baseline* sistem Brawijaya Corpora saat ini), *Okapi BM25* (*sparse retrieval*), *BGE-M3* (*dense retrieval*), serta *Hybrid Retrieval* ($\alpha = 0{,}60$). Sesuai penetapan pada Subbab 6.1, konfigurasi $\alpha = 1{,}00$ tidak dicantumkan secara terpisah karena menghasilkan keluaran peringkat yang identik dengan *BGE-M3* tunggal.

Rekapitulasi skor efektivitas penelusuran keseluruhan (*overall*) pada *test set* ($k = 5$) disajikan pada Tabel 6.2 dan divisualisasikan pada Gambar 6.2. Skor *BCP Lexical Search* pada tabel tersebut dihitung dengan normalisasi kapitalisasi dan diakritik standar (`Prapen`/`Prapèn` pada `Q-028` serta `Jimat Klontongan`/`Jimat klontongan` pada `Q-029`); tanpa normalisasi karakter tersebut, *baseline* memperoleh Precision@5 sebesar **0,1567**, Recall@5 sebesar **0,2625**, MRR sebesar **0,3250**, dan NDCG@5 sebesar **0,2546**.

Tabel 6.2 Hasil Metrik Evaluasi Keseluruhan

| Metode Penelusuran | Precision@5 | Recall@5 | MRR | NDCG@5 |
| :--- | :---: | :---: | :---: | :---: |
| *BCP Lexical Search* (*Baseline*) | 0,1633 | 0,2722 | 0,3250 | 0,2589 |
| BM25 (*Sparse Retrieval*) | 0,4533 | 0,6806 | 0,8033 | 0,7079 |
| BGE-M3 (*Dense Retrieval*) | **0,4733** | **0,7264** | **0,9514** | **0,8239** |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | **0,4733** | 0,7250 | 0,9444 | 0,8163 |

```mermaid
xychart-beta
    title "Perbandingan Metrik Evaluasi Keseluruhan (P@5, R@5, MRR, NDCG@5)"
    x-axis "Metode Penelusuran" ["BCP Baseline", "BM25", "BGE-M3", "Hybrid (a=0.60)"]
    y-axis "Skor Metrik" 0 --> 1
    bar [0.1633, 0.4533, 0.4733, 0.4733]
    bar [0.2722, 0.6806, 0.7264, 0.7250]
    bar [0.3250, 0.8033, 0.9514, 0.9444]
    bar [0.2589, 0.7079, 0.8239, 0.8163]
```

Gambar 6.2 Grafik Perbandingan Metrik Evaluasi Keseluruhan (urutan batang per metode dari kiri ke kanan: Precision@5, Recall@5, MRR, dan NDCG@5)

Berdasarkan Tabel 6.2 dan Gambar 6.2, **BGE-M3** menempati peringkat tertinggi secara keseluruhan pada seluruh metrik dengan **NDCG@5 = 0,8239** (**+218,2%** atau **+0,5650** poin dibandingkan *baseline* *BCP Lexical Search*), **MRR = 0,9514** (**+192,7%** atau **+0,6264**), **Recall@5 = 0,7264**, dan **Precision@5 = 0,4733**. Posisi kedua ditempati oleh ***Hybrid Retrieval* ($\alpha = 0{,}60$)** dengan **NDCG@5 = 0,8163** (**+215,3%** dari *baseline*), **MRR = 0,9444** (**+190,6%**), **Recall@5 = 0,7250**, dan **Precision@5 = 0,4733** (setara dengan BGE-M3). Selanjutnya, **BM25** memperoleh **NDCG@5 = 0,7079** (**+173,4%**), **MRR = 0,8033** (**+147,2%**), **Recall@5 = 0,6806**, dan **Precision@5 = 0,4533**, sedangkan ***BCP Lexical Search*** berada pada posisi terendah dengan **NDCG@5 = 0,2589** dan **MRR = 0,3250**.

Untuk menelaah perilaku metode terhadap karakteristik kueri yang berbeda, hasil evaluasi dipecah ke dalam tiga kategori pada *test set*—masing-masing **20 kueri *exact term***, **20 kueri *conceptual***, dan **20 kueri *mixed***—sebagaimana disajikan pada Tabel 6.3 serta Gambar 6.3 hingga Gambar 6.5. Pada pencocokan karakter ketat tanpa normalisasi kapitalisasi dan diakritik, skor *BCP Lexical Search* pada segmen *exact term* tercatat sebesar Precision@5 = **0,4700**, Recall@5 = **0,7875**, MRR = **0,9750**, dan NDCG@5 = **0,7637**, sedangkan seluruh metrik pada segmen *conceptual* maupun *mixed* tetap bernilai **0,0000**.

Tabel 6.3 Hasil Metrik Evaluasi Berdasarkan Kategori

| Kategori Kueri | Metode Penelusuran | Precision@5 | Recall@5 | MRR | NDCG@5 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| ***Exact Term*** (20 kueri) | *BCP Lexical Search* (*Baseline*) | 0,4900 | 0,8167 | 0,9750 | 0,7767 |
| | BM25 (*Sparse Retrieval*) | **0,5900** | **0,9625** | **1,0000** | **0,9828** |
| | BGE-M3 (*Dense Retrieval*) | 0,5200 | 0,8375 | 0,9625 | 0,9016 |
| | *Hybrid Retrieval* ($\alpha = 0{,}60$) | 0,5300 | 0,8542 | **1,0000** | 0,9340 |
| ***Conceptual*** (20 kueri) | *BCP Lexical Search* (*Baseline*) | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| | BM25 (*Sparse Retrieval*) | 0,2400 | 0,3417 | 0,4350 | 0,3409 |
| | BGE-M3 (*Dense Retrieval*) | **0,4100** | **0,6500** | **0,9750** | **0,8010** |
| | *Hybrid Retrieval* ($\alpha = 0{,}60$) | 0,3900 | 0,6208 | 0,8833 | 0,7142 |
| ***Mixed*** (20 kueri) | *BCP Lexical Search* (*Baseline*) | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| | BM25 (*Sparse Retrieval*) | **0,5300** | **0,7375** | **0,9750** | 0,8000 |
| | BGE-M3 (*Dense Retrieval*) | 0,4900 | 0,6917 | 0,9167 | 0,7693 |
| | *Hybrid Retrieval* ($\alpha = 0{,}60$) | 0,5000 | 0,7000 | 0,9500 | **0,8007** |

```mermaid
xychart-beta
    title "Perbandingan Metrik Pada Tipe Kueri Exact Term (P@5, R@5, MRR, NDCG@5)"
    x-axis "Metode Penelusuran" ["BCP Baseline", "BM25", "BGE-M3", "Hybrid (a=0.60)"]
    y-axis "Skor Metrik" 0 --> 1
    bar [0.4900, 0.5900, 0.5200, 0.5300]
    bar [0.8167, 0.9625, 0.8375, 0.8542]
    bar [0.9750, 1.0000, 0.9625, 1.0000]
    bar [0.7767, 0.9828, 0.9016, 0.9340]
```

Gambar 6.3 Grafik Perbandingan Metrik Pada Tipe Kueri Exact Term (urutan batang per metode dari kiri ke kanan: Precision@5, Recall@5, MRR, dan NDCG@5)

```mermaid
xychart-beta
    title "Perbandingan Metrik Pada Tipe Kueri Conceptual (P@5, R@5, MRR, NDCG@5)"
    x-axis "Metode Penelusuran" ["BCP Baseline", "BM25", "BGE-M3", "Hybrid (a=0.60)"]
    y-axis "Skor Metrik" 0 --> 1
    bar [0.0000, 0.2400, 0.4100, 0.3900]
    bar [0.0000, 0.3417, 0.6500, 0.6208]
    bar [0.0000, 0.4350, 0.9750, 0.8833]
    bar [0.0000, 0.3409, 0.8010, 0.7142]
```

Gambar 6.4 Grafik Perbandingan Metrik Pada Tipe Kueri Conceptual (urutan batang per metode dari kiri ke kanan: Precision@5, Recall@5, MRR, dan NDCG@5)

```mermaid
xychart-beta
    title "Perbandingan Metrik Pada Tipe Kueri Mixed (P@5, R@5, MRR, NDCG@5)"
    x-axis "Metode Penelusuran" ["BCP Baseline", "BM25", "BGE-M3", "Hybrid (a=0.60)"]
    y-axis "Skor Metrik" 0 --> 1
    bar [0.0000, 0.5300, 0.4900, 0.5000]
    bar [0.0000, 0.7375, 0.6917, 0.7000]
    bar [0.0000, 0.9750, 0.9167, 0.9500]
    bar [0.0000, 0.8000, 0.7693, 0.8007]
```

Gambar 6.5 Grafik Perbandingan Metrik Pada Tipe Kueri Mixed (urutan batang per metode dari kiri ke kanan: Precision@5, Recall@5, MRR, dan NDCG@5)

Berdasarkan Tabel 6.3 dan Gambar 6.3–6.5, pola performa pada setiap kategori kueri terurai sebagai berikut:

1. **Segmen Kueri *Exact Term* (20 kueri):**  
   **BM25** mencatat performa tertinggi (**NDCG@5 = 0,9828**; **MRR = 1,0000**; **Precision@5 = 0,5900**; **Recall@5 = 0,9625**) dengan menempatkan istilah target pada peringkat ke-1 di seluruh 20 kueri serta mencapai NDCG@5 = 1,0000 pada 17 kueri. Posisi berikutnya ditempati oleh ***Hybrid Retrieval* ($\alpha = 0{,}60$)** dengan **NDCG@5 = 0,9340** dan **MRR = 1,0000** (seluruh 20 kueri menempati peringkat ke-1), diikuti oleh **BGE-M3** (**NDCG@5 = 0,9016**; **MRR = 0,9625**; 19 dari 20 kueri di peringkat ke-1), serta ***BCP Lexical Search*** (**NDCG@5 = 0,7767**; **MRR = 0,9750**; 19 kueri di peringkat ke-1).

2. **Segmen Kueri *Conceptual* (20 kueri):**  
   **BGE-M3** meraih skor tertinggi pada seluruh metrik (**NDCG@5 = 0,8010**; **MRR = 0,9750**; **Precision@5 = 0,4100**; **Recall@5 = 0,6500**) dengan keberhasilan mengembalikan dokumen relevan pada seluruh 20 kueri (**0 kegagalan total**) dan menempatkan 19 kueri pada peringkat ke-1. ***Hybrid Retrieval* ($\alpha = 0{,}60$)** menyusul pada posisi kedua (**NDCG@5 = 0,7142**; **MRR = 0,8833**; 17 kueri di peringkat ke-1 dan 1 kueri gagal mengembalikan dokumen relevan), diikuti oleh **BM25** (**NDCG@5 = 0,3409**; **MRR = 0,4350**; 7 kueri di peringkat ke-1 dan 8 kueri bernilai NDCG@5 = 0,0000), sedangkan ***BCP Lexical Search*** memperoleh **0,0000** pada seluruh metrik karena 19 kueri menghasilkan respons kosong dan 1 kueri mengembalikan hasil tidak relevan.

3. **Segmen Kueri *Mixed* (20 kueri):**  
   ***Hybrid Retrieval* ($\alpha = 0{,}60$)** memperoleh skor NDCG@5 tertinggi sebesar **0,8007** (**MRR = 0,9500**; **Precision@5 = 0,5000**; **Recall@5 = 0,7000**; 18 kueri di peringkat ke-1). **BM25** menyusul sangat ketat pada NDCG@5 (**0,8000**) serta mencatat skor tertinggi pada segmen ini untuk **MRR (0,9750**; 19 kueri di peringkat ke-1), **Precision@5 (0,5300)**, dan **Recall@5 (0,7375)**. Selanjutnya, **BGE-M3** memperoleh **NDCG@5 = 0,7693** dan **MRR = 0,9167** (17 kueri di peringkat ke-1), sedangkan ***BCP Lexical Search*** memperoleh **0,0000** pada seluruh metrik karena seluruh 20 kueri *mixed* menghasilkan respons kosong.
