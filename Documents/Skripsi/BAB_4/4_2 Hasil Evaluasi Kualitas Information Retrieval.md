## 4.2 Hasil Evaluasi Kualitas *Information Retrieval* (*Test Set*)

Evaluasi kualitas temu balik informasi dilaksanakan pada *test set* independen yang terdiri atas **60 kueri uji unik** (**20 kueri *conceptual***, **20 kueri *exact term***, dan **20 kueri *hybrid***, total **199 pasangan relevansi**) pada kedalaman peringkat $k = 5$. Pengujian mencakup *BCP Lexical Search* (*baseline* eksternal), *Okapi BM25*, *BGE-M3*, serta *Hybrid Retrieval* pada $\alpha = 1{,}00$ dan konfigurasi pembanding $\alpha = 0{,}60$.

### 4.2.1 Data Perbandingan Metrik Efektivitas Antarmetode

Rekapitulasi skor efektivitas penelusuran keseluruhan (*overall*) pada *test set* ($k = 5$) disajikan pada Tabel 4.2. Skor *BCP Lexical Search* pada tabel tersebut dihitung dengan normalisasi kapitalisasi dan diakritik standar (`Prapen`/`Prapèn` serta `Jimat Klontongan`/`Jimat klontongan`); tanpa normalisasi karakter tersebut, *baseline* memperoleh Precision@5 sebesar **0,1567**, Recall@5 sebesar **0,2625**, MRR sebesar **0,3250**, dan NDCG@5 sebesar **0,2546**.

Tabel 4.2 Hasil Pengujian Efektivitas *Information Retrieval* pada *Test Set* ($k = 5$)

| Metode Penelusuran | Precision@5 | Recall@5 | MRR | NDCG@5 |
| :--- | :---: | :---: | :---: | :---: |
| *BCP Lexical Search* (*Baseline*) | 0,1633 | 0,2722 | 0,3250 | 0,2589 |
| BM25 (*Sparse Retrieval*) | 0,4533 | 0,6806 | 0,8033 | 0,7079 |
| BGE-M3 (*Dense Retrieval*) | **0,4733** | **0,7264** | **0,9514** | **0,8239** |
| *Hybrid Retrieval* ($\alpha = 1{,}00$) | **0,4733** | **0,7264** | **0,9514** | **0,8239** |
| *Hybrid Retrieval* ($\alpha = 0{,}60$) | **0,4733** | 0,7250 | 0,9444 | 0,8163 |

Berdasarkan data pada Tabel 4.2, **BGE-M3** dan ***Hybrid Retrieval* ($\alpha = 1{,}00$)** menempati peringkat tertinggi secara bersama pada metrik NDCG@5 dengan skor **0,8239** (**+218,2%** atau **+0,5650** dari *baseline*) dan MRR sebesar **0,9514** (**+192,7%** atau **+0,6264**). Posisi berikutnya diikuti oleh ***Hybrid Retrieval* ($\alpha = 0{,}60$)** dengan NDCG@5 sebesar **0,8163** (**+215,3%**) dan MRR sebesar **0,9444** (**+190,6%**), **BM25** dengan NDCG@5 sebesar **0,7079** (**+173,4%**) dan MRR sebesar **0,8033** (**+147,2%**), serta ***BCP Lexical Search*** pada urutan terendah dengan NDCG@5 sebesar **0,2589** dan MRR sebesar **0,3250**. Pada metrik Precision@5, **BGE-M3**, ***Hybrid Retrieval* ($\alpha = 1{,}00$)**, dan ***Hybrid Retrieval* ($\alpha = 0{,}60$)** mencatat nilai tertinggi yang setara sebesar **0,4733**, diikuti **BM25** sebesar **0,4533** dan ***BCP Lexical Search*** sebesar **0,1633**. Sementara itu, pada Recall@5, **BGE-M3** dan ***Hybrid Retrieval* ($\alpha = 1{,}00$)** meraih nilai tertinggi sebesar **0,7264**, sedikit di atas ***Hybrid Retrieval* ($\alpha = 0{,}60$)** (**0,7250**), diikuti **BM25** (**0,6806**) dan ***BCP Lexical Search*** (**0,2722**).

### 4.2.2 Hasil Evaluasi Berdasarkan Kategori Karakteristik Kueri

Hasil pengujian berdasarkan tiga kategori kueri pada *test set*—yaitu **kueri *exact term*** (20 kueri istilah leksikon langsung), **kueri *conceptual*** (20 kueri deskriptif konseptual berbahasa Inggris), dan **kueri *hybrid*** (20 kueri deskriptif yang memadukan konsep dengan kata kunci kontekstual)—disajikan pada Tabel 4.3. Pada pencocokan karakter ketat tanpa normalisasi kapitalisasi dan diakritik, skor *BCP Lexical Search* pada segmen *exact term* tercatat sebesar Precision@5 = **0,4700**, Recall@5 = **0,7875**, MRR = **0,9750**, dan NDCG@5 = **0,7637**, sedangkan seluruh metrik segmen *conceptual* maupun *hybrid* tetap bernilai **0,0000**.

Tabel 4.3 Perbandingan Performa Metode Berdasarkan Kategori Kueri Uji ($k = 5$)

| Kategori Kueri | Metode Penelusuran | Precision@5 | Recall@5 | MRR | NDCG@5 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| ***Exact Term*** (20 kueri) | *BCP Lexical Search* (*Baseline*) | 0,4900 | 0,8167 | 0,9750 | 0,7767 |
| | BM25 (*Sparse Retrieval*) | **0,5900** | **0,9625** | **1,0000** | **0,9828** |
| | BGE-M3 (*Dense Retrieval*) | 0,5200 | 0,8375 | 0,9625 | 0,9016 |
| | *Hybrid Retrieval* ($\alpha = 1{,}00$) | 0,5200 | 0,8375 | 0,9625 | 0,9016 |
| | *Hybrid Retrieval* ($\alpha = 0{,}60$) | 0,5300 | 0,8542 | **1,0000** | 0,9340 |
| ***Conceptual*** (20 kueri) | *BCP Lexical Search* (*Baseline*) | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| | BM25 (*Sparse Retrieval*) | 0,2400 | 0,3417 | 0,4350 | 0,3409 |
| | BGE-M3 (*Dense Retrieval*) | **0,4100** | **0,6500** | **0,9750** | **0,8010** |
| | *Hybrid Retrieval* ($\alpha = 1{,}00$) | **0,4100** | **0,6500** | **0,9750** | **0,8010** |
| | *Hybrid Retrieval* ($\alpha = 0{,}60$) | 0,3900 | 0,6208 | 0,8833 | 0,7142 |
| ***Hybrid*** (20 kueri) | *BCP Lexical Search* (*Baseline*) | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| | BM25 (*Sparse Retrieval*) | **0,5300** | **0,7375** | **0,9750** | 0,8000 |
| | BGE-M3 (*Dense Retrieval*) | 0,4900 | 0,6917 | 0,9167 | 0,7693 |
| | *Hybrid Retrieval* ($\alpha = 1{,}00$) | 0,4900 | 0,6917 | 0,9167 | 0,7693 |
| | *Hybrid Retrieval* ($\alpha = 0{,}60$) | 0,5000 | 0,7000 | 0,9500 | **0,8007** |

Berdasarkan data pada Tabel 4.3, pola performa tiap kategori kueri terurai sebagai berikut:

1. **Segmen Kueri *Exact Term* (20 kueri):**  
   **BM25** mencatat performa tertinggi (NDCG@5 = **0,9828**; MRR = **1,0000**; Precision@5 = **0,5900**; Recall@5 = **0,9625**) dengan menempatkan istilah target pada peringkat ke-1 di seluruh 20 kueri serta mencapai NDCG@5 = 1,0000 pada 17 kueri. Posisi berikutnya ditempati oleh ***Hybrid Retrieval* ($\alpha = 0{,}60$)** dengan NDCG@5 = **0,9340** dan MRR = **1,0000** (seluruh 20 kueri di peringkat ke-1, 6 kueri bernilai NDCG@5 = 1,0000), diikuti oleh **BGE-M3** dan ***Hybrid Retrieval* ($\alpha = 1{,}00$)** yang masing-masing memperoleh NDCG@5 = **0,9016** dan MRR = **0,9625** (19 dari 20 kueri menempati peringkat ke-1), serta ***BCP Lexical Search*** dengan NDCG@5 = **0,7767** dan MRR = **0,9750** (19 kueri menempati peringkat ke-1).

2. **Segmen Kueri *Conceptual* (20 kueri):**  
   **BGE-M3** dan ***Hybrid Retrieval* ($\alpha = 1{,}00$)** meraih skor tertinggi secara bersama (NDCG@5 = **0,8010**; MRR = **0,9750**; Precision@5 = **0,4100**; Recall@5 = **0,6500**) dengan keberhasilan mengembalikan dokumen relevan pada seluruh 20 kueri (0 kegagalan total) dan menempatkan 19 kueri pada peringkat ke-1. ***Hybrid Retrieval* ($\alpha = 0{,}60$)** menyusul dengan NDCG@5 = **0,7142** dan MRR = **0,8833** (17 kueri di peringkat ke-1 dan 1 kueri gagal mengembalikan dokumen relevan), diikuti oleh **BM25** dengan NDCG@5 = **0,3409** dan MRR = **0,4350** (7 kueri di peringkat ke-1 dan 8 kueri bernilai NDCG@5 = 0,0000), sedangkan ***BCP Lexical Search*** memperoleh **0,0000** pada seluruh metrik karena 19 kueri menghasilkan respons kosong dan 1 kueri mengembalikan hasil tidak relevan.

3. **Segmen Kueri *Hybrid* (20 kueri):**  
   ***Hybrid Retrieval* ($\alpha = 0{,}60$)** memperoleh skor NDCG@5 tertinggi sebesar **0,8007** (MRR = **0,9500**; Precision@5 = **0,5000**; Recall@5 = **0,7000**, dengan 18 kueri pada peringkat ke-1). **BM25** menyusul sangat ketat dengan NDCG@5 sebesar **0,8000** serta mencatat MRR (**0,9750**; 19 kueri di peringkat ke-1), Precision@5 (**0,5300**), dan Recall@5 (**0,7375**) tertinggi pada segmen ini. Selanjutnya, **BGE-M3** dan ***Hybrid Retrieval* ($\alpha = 1{,}00$)** memperoleh NDCG@5 = **0,7693** dan MRR = **0,9167** (17 kueri di peringkat ke-1). Sementara itu, ***BCP Lexical Search*** kembali memperoleh **0,0000** pada seluruh metrik karena seluruh 20 kueri *hybrid* menghasilkan respons kosong.
