## 6.2 Evaluasi Kualitas Information Retrieval

Pengujian kualitas pencarian dilakukan pada data uji (*test set*) yang berisi **60 kueri uji** (**20 kueri *exact term***, **20 kueri *conceptual***, dan **20 kueri *mixed***, dengan total **199 pasangan relevansi**) untuk 5 hasil teratas ($k = 5$). Pengujian ini membandingkan empat metode: *BCP Lexical Search* (sistem Brawijaya Corpora saat ini sebagai pembanding), *Okapi BM25* (*sparse retrieval*), *BGE-M3* (*dense retrieval*), serta *Hybrid Retrieval* ($\alpha = 0{,}60$). Sesuai keputusan pada Subbab 6.1, pengaturan $\alpha = 1{,}00$ tidak ditampilkan terpisah karena hasilnya sama persis dengan *BGE-M3* tunggal.

Ringkasan nilai kualitas pencarian secara keseluruhan (*overall*) pada data uji ($k = 5$) ditampilkan pada Tabel 6.2 dan Gambar 6.2. Skor *BCP Lexical Search* pada tabel tersebut dihitung setelah menyamakan huruf besar/kecil dan tanda baca minor (`Prapen`/`Prapèn` pada `Q-028` serta `Jimat Klontongan`/`Jimat klontongan` pada `Q-029`). Tanpa penyamaan karakter tersebut, sistem pembanding memperoleh Precision@5 sebesar **0,1567**, Recall@5 sebesar **0,2625**, MRR sebesar **0,3250**, dan NDCG@5 sebesar **0,2546**.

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

Berdasarkan Tabel 6.2 dan Gambar 6.2, **BGE-M3** mencatat nilai tertinggi di semua metrik dengan **NDCG@5 = 0,8239** (**+218,2%** atau naik **+0,5650** poin dibandingkan *BCP Lexical Search*), **MRR = 0,9514** (**+192,7%** atau **+0,6264**), **Recall@5 = 0,7264**, dan **Precision@5 = 0,4733**. Posisi kedua ditempati oleh ***Hybrid Retrieval* ($\alpha = 0{,}60$)** dengan **NDCG@5 = 0,8163** (**+215,3%** dari pembanding), **MRR = 0,9444** (**+190,6%**), **Recall@5 = 0,7250**, dan **Precision@5 = 0,4733** (sama dengan BGE-M3). Di posisi ketiga, **BM25** memperoleh **NDCG@5 = 0,7079** (**+173,4%**), **MRR = 0,8033** (**+147,2%**), **Recall@5 = 0,6806**, dan **Precision@5 = 0,4533**, sementara ***BCP Lexical Search*** berada di posisi terbawah dengan **NDCG@5 = 0,2589** dan **MRR = 0,3250**.

Untuk melihat kinerja tiap metode pada jenis kueri yang berbeda, hasil pengujian dipecah ke dalam tiga kelompok—masing-masing **20 kueri *exact term***, **20 kueri *conceptual***, dan **20 kueri *mixed***—seperti terlihat pada Tabel 6.3 serta Gambar 6.3 hingga Gambar 6.5. Jika menggunakan pencocokan huruf persis tanpa penyamaan huruf besar/kecil dan tanda baca, skor *BCP Lexical Search* pada kelompok *exact term* adalah Precision@5 = **0,4700**, Recall@5 = **0,7875**, MRR = **0,9750**, dan NDCG@5 = **0,7637**, sedangkan semua metrik pada kelompok *conceptual* maupun *mixed* tetap bernilai **0,0000**.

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

Berdasarkan Tabel 6.3 dan Gambar 6.3–6.5, pada kelompok kueri ***exact term*** (20 kueri), **BM25** meraih nilai tertinggi (**NDCG@5 = 0,9828**; **MRR = 1,0000**; **Precision@5 = 0,5900**; **Recall@5 = 0,9625**) karena berhasil menempatkan istilah yang dicari di urutan ke-1 pada seluruh 20 kueri dan mencapai NDCG@5 = 1,0000 pada 17 kueri. Posisi berikutnya ditempati oleh ***Hybrid Retrieval* ($\alpha = 0{,}60$)** dengan **NDCG@5 = 0,9340** dan **MRR = 1,0000** (seluruh 20 kueri di urutan ke-1), diikuti oleh **BGE-M3** (**NDCG@5 = 0,9016**; **MRR = 0,9625**; 19 dari 20 kueri di urutan ke-1), serta ***BCP Lexical Search*** (**NDCG@5 = 0,7767**; **MRR = 0,9750**; 19 kueri di urutan ke-1).

Pada kelompok kueri ***conceptual*** (20 kueri), **BGE-M3** unggul jauh pada seluruh metrik (**NDCG@5 = 0,8010**; **MRR = 0,9750**; **Precision@5 = 0,4100**; **Recall@5 = 0,6500**). Metode ini berhasil menemukan dokumen relevan di semua 20 kueri (**0 kegagalan total**) dan menempatkan 19 kueri di urutan ke-1. ***Hybrid Retrieval* ($\alpha = 0{,}60$)** berada di posisi kedua (**NDCG@5 = 0,7142**; **MRR = 0,8833**; 17 kueri di urutan ke-1 dan 1 kueri gagal), diikuti oleh **BM25** (**NDCG@5 = 0,3409**; **MRR = 0,4350**; 7 kueri di urutan ke-1 dan 8 kueri bernilai NDCG@5 = 0,0000). Sementara itu, ***BCP Lexical Search*** memperoleh **0,0000** di semua metrik karena 19 kueri memberi hasil kosong dan 1 kueri mengembalikan hasil yang salah.

Selanjutnya pada kelompok kueri ***mixed*** (20 kueri), ***Hybrid Retrieval* ($\alpha = 0{,}60$)** meraih nilai NDCG@5 tertinggi sebesar **0,8007** (**MRR = 0,9500**; **Precision@5 = 0,5000**; **Recall@5 = 0,7000**; 18 kueri di urutan ke-1). **BM25** menyusul sangat tipis pada NDCG@5 (**0,8000**) sekaligus mencatat nilai tertinggi pada kelompok ini untuk **MRR (0,9750**; 19 kueri di urutan ke-1), **Precision@5 (0,5300)**, dan **Recall@5 (0,7375)**. Di bawahnya, **BGE-M3** memperoleh **NDCG@5 = 0,7693** dan **MRR = 0,9167** (17 kueri di urutan ke-1), sedangkan ***BCP Lexical Search*** kembali memperoleh **0,0000** pada seluruh metrik karena seluruh 20 kueri *mixed* menghasilkan daftar kosong.
