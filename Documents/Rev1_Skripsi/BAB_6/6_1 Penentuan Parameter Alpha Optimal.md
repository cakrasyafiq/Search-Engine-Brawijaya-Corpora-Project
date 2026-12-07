## 6.1 Penentuan Parameter Alpha Optimal

Pencarian nilai bobot $\alpha$ terbaik untuk metode *hybrid retrieval* dilakukan pada data validasi (*validation set*) yang berisi **15 kueri** (**5 *exact term***, **5 *conceptual***, dan **5 *mixed***, dengan total **51 pasangan relevansi**) untuk 5 hasil teratas ($k = 5$). Proses pencarian dilakukan dengan metode *grid search*, yaitu mencoba seluruh nilai $\alpha$ dari $0{,}00$ hingga $1{,}00$ dengan selisih **$0{,}05$** ($21$ pengaturan). Nilai $w_{\text{dense}} = \alpha$ menjadi bobot untuk skor semantik BGE-M3, sedangkan $w_{\text{sparse}} = 1 - \alpha$ menjadi bobot untuk skor kata kunci BM25. Hasil pengujian seluruh nilai $\alpha$ ditampilkan pada Tabel 6.1 dan Gambar 6.1.

Tabel 6.1 Grid Search $\alpha$ Dengan Parameter Evaluasi IR

| Nilai $\alpha$ | Bobot BGE-M3 ($\alpha$) | Bobot BM25 ($1 - \alpha$) | Precision@5 | Recall@5 | MRR | NDCG@5 | *Exact Term* NDCG@5 | *Conceptual* NDCG@5 | *Mixed* NDCG@5 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0,00 | 0,00 | 1,00 | 0,4133 | 0,5833 | 0,7911 | 0,6434 | 0,8360 | 0,3100 | 0,7844 |
| 0,05 | 0,05 | 0,95 | 0,4800 | 0,7056 | 0,8133 | 0,7245 | **0,9821** | 0,3995 | 0,7920 |
| 0,10 | 0,10 | 0,90 | 0,4800 | 0,7056 | 0,8133 | 0,7255 | **0,9821** | 0,3995 | 0,7951 |
| 0,15 | 0,15 | 0,85 | 0,4933 | 0,7278 | 0,8133 | 0,7353 | 0,9632 | 0,4245 | 0,8181 |
| 0,20 | 0,20 | 0,80 | 0,4933 | 0,7278 | 0,8133 | 0,7359 | 0,9632 | 0,4245 | 0,8200 |
| 0,25 | 0,25 | 0,75 | 0,4933 | 0,7278 | 0,8133 | 0,7424 | 0,9632 | 0,4266 | **0,8372** |
| 0,30 | 0,30 | 0,70 | **0,5067** | 0,7500 | 0,8267 | 0,7622 | 0,9632 | 0,4862 | **0,8372** |
| 0,35 | 0,35 | 0,65 | **0,5067** | 0,7500 | 0,8667 | 0,7843 | 0,9632 | 0,5525 | **0,8372** |
| 0,40 | 0,40 | 0,60 | **0,5067** | 0,7500 | 0,8667 | 0,7862 | 0,9689 | 0,5525 | **0,8372** |
| 0,45 | 0,45 | 0,55 | **0,5067** | 0,7500 | 0,8667 | 0,7862 | 0,9689 | 0,5525 | **0,8372** |
| 0,50 | 0,50 | 0,50 | **0,5067** | 0,7500 | 0,8722 | 0,7886 | 0,9689 | 0,5626 | 0,8342 |
| 0,55 | 0,55 | 0,45 | **0,5067** | 0,7500 | 0,8556 | 0,7834 | 0,9689 | 0,5917 | 0,7895 |
| **0,60** | **0,60** | **0,40** | 0,4933 | 0,7333 | 0,8889 | 0,7966 | 0,9689 | 0,6453 | 0,7756 |
| 0,65 | 0,65 | 0,35 | 0,4933 | 0,7333 | 0,8889 | 0,7966 | 0,9689 | 0,6453 | 0,7756 |
| 0,70 | 0,70 | 0,30 | 0,4933 | 0,7333 | 0,9000 | 0,8029 | 0,9689 | 0,6643 | 0,7756 |
| 0,75 | 0,75 | 0,25 | 0,4933 | 0,7333 | 0,9333 | 0,8208 | 0,9689 | 0,7179 | 0,7756 |
| 0,80 | 0,80 | 0,20 | 0,4933 | 0,7333 | 0,9333 | 0,8208 | 0,9689 | 0,7179 | 0,7756 |
| 0,85 | 0,85 | 0,15 | 0,4933 | 0,7333 | **0,9667** | 0,8163 | 0,9689 | 0,7075 | 0,7725 |
| 0,90 | 0,90 | 0,10 | 0,4933 | 0,7333 | **0,9667** | 0,8134 | 0,9689 | 0,7120 | 0,7591 |
| 0,95 | 0,95 | 0,05 | **0,5067** | **0,7556** | **0,9667** | 0,8304 | 0,9689 | 0,7307 | 0,7915 |
| 1,00 | 1,00 | 0,00 | **0,5067** | **0,7556** | **0,9667** | **0,8311** | 0,9689 | **0,7329** | 0,7915 |

![Gambar 6.1 Kurva Perubahan Metrik Evaluasi terhadap Kandidat Nilai Alpha](./gambar_6_1_kurva_alpha.png)

Gambar 6.1 Kurva Perubahan Metrik Evaluasi terhadap Kandidat Nilai $\alpha$

Berdasarkan Tabel 6.1 dan Gambar 6.1, rentang skor keseluruhan pada data validasi adalah Precision@5 sebesar **0,4133–0,5067**, Recall@5 sebesar **0,5833–0,7556**, MRR sebesar **0,7911–0,9667**, dan NDCG@5 sebesar **0,6434–0,8311**. Secara umum, nilai MRR dan NDCG@5 terus naik seiring bertambahnya bobot semantik $\alpha$ hingga mencapai angka tertinggi pada **$\alpha = 1{,}00$** (**NDCG@5 = 0,8311**; **MRR = 0,9667**; **Precision@5 = 0,5067**; **Recall@5 = 0,7556**).

Walaupun $\alpha = 1{,}00$ mendapat skor tertinggi pada *grid search*, nilai ini **tidak dipilih** sebagai pengaturan pengujian *hybrid search*. Jika $\alpha$ diisi $1{,}00$, maka seluruh bobot diberikan kepada BGE-M3 dan peran BM25 menjadi nol ($1 - \alpha = 0{,}00$). Artinya, *hybrid search* berubah menjadi sama persis dengan pencarian semantik tunggal (`BGE-M3`), sehingga tidak lagi menunjukkan hasil penggabungan dua metode.

Sebagai gantinya, penelitian ini memilih **$\alpha = 0{,}60$** ($w_{\text{dense}} = 0{,}60$ dan $w_{\text{sparse}} = 0{,}40$) sebagai pengaturan utama *hybrid search* pada pengujian *test set*. Nilai $\alpha = 0{,}60$ dipilih karena mampu menyeimbangkan peran kedua metode. Dengan bobot semantik yang lebih besar (`0,60`), kinerja pada kueri *conceptual* naik cukup tinggi (NDCG@5 meningkat dari `0,5917` pada $\alpha = 0{,}55$ menjadi `0,6453`) serta membawa skor keseluruhan ke **NDCG@5 = 0,7966** dan **MRR = 0,8889** (**Precision@5 = 0,4933**; **Recall@5 = 0,7333**). Di sisi lain, bobot kata kunci sebesar `0,40` masih cukup besar untuk menjaga ketepatan tinggi pada kueri *exact term* (**NDCG@5 = 0,9689**) dan *mixed* (**NDCG@5 = 0,7756**). Berbeda halnya jika $\alpha > 0{,}80$, di mana peran kata kunci menjadi terlalu kecil sehingga skor *mixed* turun ke `0,7591` pada $\alpha = 0{,}90$. Oleh karena itu, pada subbab berikutnya, evaluasi *hybrid search* hanya menggunakan **$\alpha = 0{,}60$** agar perbandingan antarmetode tetap seimbang tanpa mengulang hasil `BGE-M3`.
