## 6.2 Evaluasi Kualitas Information Retrieval

Pengujian kualitas pencarian dilakukan pada data uji yang berisi 60 kueri uji untuk 5 hasil teratas. Pengujian ini membandingkan empat metode, yaitu sistem pencarian BCP, BM25, BGE-M3, serta *hybrid Retrieval* menggunakan $\alpha = 0{,}60$. Ringkasan nilai kualitas pencarian secara keseluruhan pada data uji ditampilkan pada Tabel 6.2 dan Gambar 6.2.

**Tabel 6.2 Hasil Metrik Evaluasi Keseluruhan**

| Metode Penelusuran | Precision@5 | Recall@5 | MRR | NDCG@5 |
| :--- | :---: | :---: | :---: | :---: |
| *BCP Lexical Search (Baseline)* | 0,1633 | 0,2722 | 0,3250 | 0,2589 |
| *BM25 (Sparse Retrieval)* | 0,4533 | 0,6806 | 0,8033 | 0,7079 |
| *BGE-M3 (Dense Retrieval)* | 0,4733 | 0,7264 | 0,9514 | 0,8239 |
| *Hybrid Retrieval ($\alpha = 0{,}60$)* | 0,4733 | 0,7250 | 0,9444 | 0,8163 |

```mermaid
xychart-beta
    title "Perbandingan Metrik Evaluasi Keseluruhan"
    x-axis "Metode" ["BCP", "BM25", "BGE-M3", "Hybrid Retrieval"]
    y-axis "Skor" 0 --> 1
    bar [0.1633, 0.4533, 0.4733, 0.4733]
    bar [0.2722, 0.6806, 0.7264, 0.7250]
    bar [0.3250, 0.8033, 0.9514, 0.9444]
    bar [0.2589, 0.7079, 0.8239, 0.8163]
```

*Gambar 6.2 Grafik Perbandingan Metrik Evaluasi Keseluruhan*

Berdasarkan Tabel 6.2 dan Gambar 6.2, BGE-M3 mendapatkan nilai tertinggi di semua metrik dengan NDCG@5 = 0,8239, MRR = 0,9514, Recall@5 = 0,7264, dan Precision@5 = 0,4733. Posisi kedua ditempati oleh *hybrid retrieval* dengan NDCG@5 = 0,8163, MRR = 0,9444, Recall@5 = 0,7250, dan Precision@5 = 0,4733. Di posisi ketiga, BM25 memperoleh NDCG@5 = 0,7079, MRR = 0,8033, Recall@5 = 0,6806, dan Precision@5 = 0,4533. Sistem pencarian BCP berada di posisi terbawah dengan NDCG@5 = 0,2589 dan MRR = 0,3250. Untuk melihat kinerja tiap metode pada jenis kueri yang berbeda, hasil pengujian dipecah ke dalam tiga kelompok kueri. Perbandingan metode pada setiap jenis kueri dapat dilihat pada tabel 6.3.

**Tabel 6.3 Hasil Metrik Evaluasi Per Kategori**

| Kategori Kueri | Metode Penelusuran | Precision | Recall | MRR | NDCG |
| :--- | :--- | :---: | :---: | :---: | :---: |
| *Exact Term* | *BCP Lexical Search (Baseline)* | 0,4900 | 0,8167 | 0,9750 | 0,7767 |
| | *BM25 (Sparse Retrieval)* | 0,5900 | 0,9625 | 1,0000 | 0,9828 |
| | *BGE-M3 (Dense Retrieval)* | 0,5200 | 0,8375 | 0,9625 | 0,9016 |
| | *Hybrid Retrieval ($\alpha = 0{,}60$)* | 0,5300 | 0,8542 | 1,0000 | 0,9340 |
| *Conceptual* | *BCP Lexical Search (Baseline)* | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| | *BM25 (Sparse Retrieval)* | 0,2400 | 0,3417 | 0,4350 | 0,3409 |
| | *BGE-M3 (Dense Retrieval)* | 0,4100 | 0,6500 | 0,9750 | 0,8010 |
| | *Hybrid Retrieval ($\alpha = 0{,}60$)* | 0,3900 | 0,6208 | 0,8833 | 0,7142 |
| *Mixed* | *BCP Lexical Search (Baseline)* | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| | *BM25 (Sparse Retrieval)* | 0,5300 | 0,7375 | 0,9750 | 0,8000 |
| | *BGE-M3 (Dense Retrieval)* | 0,4900 | 0,6917 | 0,9167 | 0,7693 |
| | *Hybrid Retrieval ($\alpha = 0{,}60$)* | 0,5000 | 0,7000 | 0,9500 | 0,8007 |

Gambaran visual tentang perbedaan performa antar metode per kategori dapat dilihat pada grafik yang ada di gambar 6.3, gambar 6.4, dan gambar 6.5.

```mermaid
xychart-beta
    title "Metrik evaluasi pada kueri exact term"
    x-axis "Metode" ["BCP", "BM25", "BGE-M3", "Hybrid Retrieval"]
    y-axis "Skor" 0 --> 1.25
    bar [0.4900, 0.5900, 0.5200, 0.5300]
    bar [0.8167, 0.9625, 0.8375, 0.8542]
    bar [0.9750, 1.0000, 0.9625, 1.0000]
    bar [0.7767, 0.9828, 0.9016, 0.9340]
```

*Gambar 6.3 Grafik Perbandingan Metrik Evaluasi Kueri Exact Term*

```mermaid
xychart-beta
    title "Metrik evaluasi pada kueri conceptual"
    x-axis "Metode" ["BCP", "BM25", "BGE-M3", "Hybrid Retrieval"]
    y-axis "Skor" 0 --> 1
    bar [0.0000, 0.2400, 0.4100, 0.3900]
    bar [0.0000, 0.3417, 0.6500, 0.6208]
    bar [0.0000, 0.4350, 0.9750, 0.8833]
    bar [0.0000, 0.3409, 0.8010, 0.7142]
```

*Gambar 6.4 Grafik Perbandingan Metrik Evaluasi Kueri Conceptual*

```mermaid
xychart-beta
    title "Metrik evaluasi pada kueri mixed"
    x-axis "Metode" ["BCP", "BM25", "BGE-M3", "Hybrid Retrieval"]
    y-axis "Skor" 0 --> 1
    bar [0.0000, 0.5300, 0.4900, 0.5000]
    bar [0.0000, 0.7375, 0.6917, 0.7000]
    bar [0.0000, 0.9750, 0.9167, 0.9500]
    bar [0.0000, 0.8000, 0.7693, 0.8007]
```

*Gambar 6.5 Grafik Perbandingan Metrik Evaluasi Kueri Mixed*

Berdasarkan Tabel 6.3 dan gambar-gambar grafik perbandingan, pada kelompok kueri *exact term* BM25 meraih nilai tertinggi karena berhasil menempatkan istilah yang dicari di urutan ke-1 pada seluruh 20 kueri dan mencapai NDCG@5 = 1,0000 pada 17 kueri. Posisi berikutnya ditempati oleh *Hybrid Retrieval*, diikuti oleh BGE-M3, dan posisi terakhir adalah sistem pencarian BCP saat ini.

Pada kelompok kueri *conceptual*, BGE-M3 unggul jauh pada seluruh metrik. Metode ini berhasil menemukan dokumen relevan di semua 20 kueri dan menempatkan 19 kueri di urutan ke-1. *Hybrid Retrieval* berada di posisi kedua, diikuti oleh BM25. Sementara itu, sistem pencarian BCP memperoleh 0,0000 di semua metrik karena 19 kueri memberi hasil kosong dan 1 kueri mengembalikan hasil yang salah.

Selanjutnya pada kelompok kueri *mixed*, *Hybrid Retrieval* meraih nilai NDCG@5 tertinggi sebesar 0,8007. BM25 menyusul pada NDCG@5 = 0,8000 sekaligus mencatat nilai tertinggi pada kelompok ini untuk MRR, Precision@5, dan Recall@5. Di bawahnya, BGE-M3 memperoleh NDCG@5 = 0,7693 dan MRR = 0,9167, sedangkan sistem pencarian BCP kembali memperoleh 0,0000 pada seluruh metrik karena seluruh 20 kueri *mixed* menghasilkan daftar kosong.

### 6.2.1 Uji Signifikansi

Uji signifikansi statistik dilakukan untuk memastikan apakah selisih skor NDCG@5 pada Tabel 6.2 dan Tabel 6.3 benar-benar menunjukkan perbedaan kinerja yang nyata. Pengujian ini menggunakan *two-sided Wilcoxon Signed-Rank Test* dengan taraf signifikansi $\alpha = 0{,}05$ terhadap skor NDCG@5 per kueri. Metode ini dipilih karena skor NDCG@5 berada pada rentang [0,1]. Nilai NDCG@5 dari setiap metode juga memiliki banyak nilai ekstrim seperti 0,0 dan 1,0. Jumlah sampel yang digunakan juga sedikit dengan 20 kueri per kategori. Pengujian mencakup enam pasangan unik dari empat metode utama pada cakupan kueri *exact term*, kueri *conceptual*, kueri *mixed*, dan keseluruhan.

**Tabel 6.4 Hasil Wilcoxon Signed-Rank Test pada Kategori Exact Term**

| Pasangan (A vs B) | Mean A | Mean B | Selisih | W | z | p-value | Perbedaan signifikan? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| BM25 vs BCP Baseline | 0,9828 | 0,7767 | +0,2062 | 1,00 | -3,4709 | 0,0005 | Ya |
| BGE-M3 vs BCP Baseline | 0,9016 | 0,7767 | +0,1249 | 37,00 | -2,3343 | 0,0196 | Ya |
| Hybrid vs BCP Baseline | 0,9340 | 0,7767 | +0,1574 | 21,00 | -2,9779 | 0,0029 | Ya |
| BGE-M3 vs BM25 | 0,9016 | 0,9828 | -0,0812 | 16,00 | -2,5000 | 0,0124 | Ya |
| Hybrid vs BM25 | 0,9340 | 0,9828 | -0,0488 | 9,00 | -2,5524 | 0,0107 | Ya |
| BGE-M3 vs Hybrid | 0,9016 | 0,9340 | -0,0324 | 3,00 | -1,5724 | 0,1159 | Tidak |

Berdasarkan Tabel 6.4, seluruh metode yang diusulkan unggul secara signifikan atas sistem pencarian BCP pada kategori *exact term* dengan $p \le 0{,}0196$. Keunggulan BM25 juga terbukti signifikan terhadap BGE-M3 dengan $p = 0{,}0124$ dan terhadap *Hybrid Retrieval* dengan $p = 0{,}0107$. Namun, selisih sebesar $-0{,}0324$ antara BGE-M3 dan *Hybrid Retrieval* tidak signifikan dengan $p = 0{,}1159$. Hasil ini menunjukkan bahwa penambahan bobot BM25 pada metode *hybrid* belum memberikan peningkatan yang nyata dibandingkan BGE-M3 tunggal untuk kueri *exact term*.

**Tabel 6.5 Hasil Wilcoxon Signed-Rank Test pada Kategori Conceptual**

| Pasangan (A vs B) | Mean A | Mean B | Selisih | W | z | p-value | Perbedaan signifikan? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| BM25 vs BCP Baseline | 0,3409 | 0,0000 | +0,3409 | 0,00 | -3,0606 | 0,0022 | Ya |
| BGE-M3 vs BCP Baseline | 0,8010 | 0,0000 | +0,8010 | 0,00 | -3,9213 | 0,0001 | Ya |
| Hybrid vs BCP Baseline | 0,7142 | 0,0000 | +0,7142 | 0,00 | -3,8238 | 0,0001 | Ya |
| BGE-M3 vs BM25 | 0,8010 | 0,3409 | +0,4601 | 5,00 | -3,6222 | 0,0003 | Ya |
| Hybrid vs BM25 | 0,7142 | 0,3409 | +0,3733 | 1,00 | -3,5745 | 0,0004 | Ya |
| BGE-M3 vs Hybrid | 0,8010 | 0,7142 | +0,0868 | 9,00 | -2,3534 | 0,0186 | Ya |

Berdasarkan Tabel 6.5, seluruh enam pasangan metode pada kategori *conceptual* memiliki perbedaan yang signifikan dengan $p < 0{,}05$. BGE-M3 unggul signifikan atas BM25 dengan selisih +0,4601 dan $p = 0{,}0003$. *Hybrid Retrieval* juga unggul signifikan atas BM25 dengan selisih +0,3733 dan $p = 0{,}0004$. Selain itu, keunggulan BGE-M3 atas *Hybrid Retrieval* sebesar +0,0868 juga signifikan dengan $p = 0{,}0186$. Temuan ini mengonfirmasi bahwa pencampuran skor BM25 dengan bobot statis menurunkan kualitas pencarian pada kueri yang tidak mengandung kata yang sama dengan dokumen di basis data.

**Tabel 6.6 Hasil Wilcoxon Signed-Rank Test pada Kategori Mixed**

| Pasangan (A vs B) | Mean A | Mean B | Selisih | W | z | p-value | Perbedaan signifikan? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| BM25 vs BCP Baseline | 0,8000 | 0,0000 | +0,8000 | 0,00 | -3,9244 | 0,0001 | Ya |
| BGE-M3 vs BCP Baseline | 0,7693 | 0,0000 | +0,7693 | 0,00 | -3,9240 | 0,0001 | Ya |
| Hybrid vs BCP Baseline | 0,8007 | 0,0000 | +0,8007 | 0,00 | -3,9251 | 0,0001 | Ya |
| BGE-M3 vs BM25 | 0,7693 | 0,8000 | -0,0307 | 59,00 | -0,4654 | 0,6417 | Tidak |
| Hybrid vs BM25 | 0,8007 | 0,8000 | +0,0007 | 38,50 | -0,0392 | 0,9687 | Tidak |
| BGE-M3 vs Hybrid | 0,7693 | 0,8007 | -0,0314 | 33,00 | -1,2247 | 0,2207 | Tidak |

Berdasarkan Tabel 6.6, ketiga metode yang diusulkan unggul secara signifikan terhadap sistem pencarian BCP dengan $p = 0{,}0001$. Selisih *Hybrid Retrieval* terhadap BM25 hanya +0,0007 dengan $p = 0{,}9687$. Perbandingan BGE-M3 terhadap BM25 menghasilkan $p = 0{,}6417$, sedangkan BGE-M3 terhadap *Hybrid Retrieval* menghasilkan $p = 0{,}2207$. Dengan demikian, kinerja BM25, BGE-M3, dan *Hybrid Retrieval* setara secara statistik pada kelompok kueri ini.

**Tabel 6.7 Hasil Wilcoxon Signed-Rank Test pada Keseluruhan Kueri**

| Pasangan (A vs B) | Mean A | Mean B | Selisih | W | z | p-value | Perbedaan signifikan? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| BM25 vs BCP Baseline | 0,7079 | 0,2589 | +0,4490 | 1,00 | -6,0217 | < 0,0001 | Ya |
| BGE-M3 vs BCP Baseline | 0,8239 | 0,2589 | +0,5651 | 44,00 | -6,3488 | < 0,0001 | Ya |
| Hybrid vs BCP Baseline | 0,8163 | 0,2589 | +0,5574 | 21,00 | -6,4619 | < 0,0001 | Ya |
| BGE-M3 vs BM25 | 0,8239 | 0,7079 | +0,1160 | 444,00 | -1,8679 | 0,0618 | Tidak |
| Hybrid vs BM25 | 0,8163 | 0,7079 | +0,1084 | 258,50 | -2,4133 | 0,0158 | Ya |
| BGE-M3 vs Hybrid | 0,8239 | 0,8163 | +0,0076 | 249,00 | -0,2805 | 0,7791 | Tidak |

Berdasarkan Tabel 6.7, ketiga metode utama yang dibandingkan menunjukkan perbedaan yang signifikan dibanding dengan sistem pencarian BCP saat ini dengan $p < 0{,}0001$. Perbedaan antara *Hybrid Retrieval* dan BM25 juga signifikan dengan $p = 0{,}0158$. Sebaliknya, selisih sebesar +0,0076 antara BGE-M3 dan *Hybrid Retrieval* secara statistik tidak signifikan dengan $p = 0{,}7791$. Hal ini menunjukkan bahwa kinerja keseluruhan kedua metode tersebut setara secara statistik. Sementara itu, perbandingan BGE-M3 terhadap BM25 menghasilkan $p = 0{,}0618$ sehingga tidak signifikan pada taraf signifikansi $\alpha = 0{,}05$. Kondisi ini terjadi karena keduanya saling mengungguli pada kategori kueri yang berbeda sebagaimana terlihat pada Tabel 6.4 dan Tabel 6.5.

Secara keseluruhan, hasil uji signifikansi pada Tabel 6.4 hingga Tabel 6.7 menunjukan bahwa ketiga metode yang diusulkan jauh lebih baik dibandingkan sistem pencarian BCP saat ini. Uji ini juga membuktikan spesialisasi yang terjadi antar metode. Pada kueri *exact term*, BM25 unggul signifikan karena kemampuannya dalam pencocokan kata kunci. Pada kueri *conceptual* BGE-M3 unggul signifikan karena kemampuannya dalam memahami makna semantik pada kueri dengan perhitungan representasi vektor. Pada kueri *mixed*, Ketiga metode setara secara statistik yang berarti tidak ada perbedaan signifikan antar metode.
