## 6.1 Penentuan Parameter Alpha Optimal

Penentuan bobot parameter fusi $\alpha$ untuk metode *hybrid retrieval* dilakukan pada *validation set* yang terdiri atas **15 kueri** (**5 *exact term***, **5 *conceptual***, dan **5 *mixed***, dengan total **51 pasangan relevansi**) pada kedalaman pemeringkatan $k = 5$. Proses pencarian dilakukan melalui metode *grid search* terhadap variasi $\alpha \in [0{,}00, 1{,}00]$ dengan interval **$0{,}05$** ($21$ konfigurasi), di mana $w_{\text{dense}} = \alpha$ merepresentasikan bobot skor semantik BGE-M3 dan $w_{\text{sparse}} = 1 - \alpha$ merepresentasikan bobot skor leksikal BM25. Hasil evaluasi seluruh konfigurasi $\alpha$ disajikan pada Tabel 6.1 dan divisualisasikan pada Gambar 6.1.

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

Berdasarkan Tabel 6.1 dan Gambar 6.1, rentang perolehan skor agregat pada *validation set* adalah Precision@5 sebesar **0,4133–0,5067**, Recall@5 sebesar **0,5833–0,7556**, MRR sebesar **0,7911–0,9667**, dan NDCG@5 sebesar **0,6434–0,8311**. Secara keseluruhan, metrik MRR dan NDCG@5 menunjukkan tren kenaikan seiring bertambahnya bobot semantik $\alpha$ hingga mencapai nilai numerik tertinggi pada titik ekstrem **$\alpha = 1{,}00$** (**NDCG@5 = 0,8311**; **MRR = 0,9667**; **Precision@5 = 0,5067**; **Recall@5 = 0,7556**).

Meskipun $\alpha = 1{,}00$ memperoleh skor tertinggi pada *grid search*, parameter tersebut **tidak dipilih** sebagai konfigurasi pengujian *hybrid search* pada penelitian ini. Penetapan $\alpha = 1{,}00$ berarti memberikan bobot $1{,}00$ sepenuhnya kepada BGE-M3 dan menihilkan kontribusi BM25 ($1 - \alpha = 0{,}00$), sehingga secara fungsional *hybrid search* terdegenerasi menjadi identik dengan *dense semantic search* tunggal (`BGE-M3`). Akibatnya, penggunaan $\alpha = 1{,}00$ tidak merepresentasikan efek penggabungan dua metode dan hanya menghasilkan keluaran peringkat yang sama persis dengan metode `BGE-M3`.

Sebagai gantinya, penelitian ini menetapkan **$\alpha = 0{,}60$** ($w_{\text{dense}} = 0{,}60$ dan $w_{\text{sparse}} = 0{,}40$) sebagai konfigurasi representatif *hybrid search* pada pengujian *test set*. Pemilihan $\alpha = 0{,}60$ didasarkan pada pertimbangan keseimbangan kontribusi kedua pendekatan. Pada nilai ini, porsi bobot semantik yang lebih besar (`0,60`) mampu mendorong lonjakan performa kueri *conceptual* (NDCG@5 naik dari `0,5917` pada $\alpha = 0{,}55$ menjadi `0,6453`) serta meningkatkan skor keseluruhan menjadi **NDCG@5 = 0,7966** dan **MRR = 0,8889** (**Precision@5 = 0,4933**; **Recall@5 = 0,7333**). Di sisi lain, porsi bobot leksikal sebesar `0,40` masih cukup substansial untuk mempertahankan ketepatan tinggi pada segmen *exact term* (**NDCG@5 = 0,9689**) dan *mixed* (**NDCG@5 = 0,7756**), berbeda dengan nilai $\alpha > 0{,}80$ yang kontribusi leksikalnya makin tereduksi hingga menurunkan performa *mixed* ke titik `0,7591` pada $\alpha = 0{,}90$. Dengan demikian, pada subbab-subbab berikutnya, evaluasi *hybrid search* hanya menampilkan konfigurasi **$\alpha = 0{,}60$** agar perbandingan antara *keyword-based search*, *semantic search*, dan *hybrid search* berlangsung secara proporsional tanpa duplikasi hasil `BGE-M3`.
