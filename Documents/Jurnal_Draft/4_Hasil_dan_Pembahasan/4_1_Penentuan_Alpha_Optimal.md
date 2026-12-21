# 4. HASIL PENGUJIAN DAN PEMBAHASAN

## 4.1 Penentuan Parameter Alpha Optimal

Pencarian nilai bobot $\alpha$ terbaik untuk metode *hybrid retrieval* dilakukan pada *validation set* yang berisi 15 kueri untuk 5 hasil teratas ($k = 5$) dengan NDCG@5 sebagai metrik evaluasi utama. Proses *grid search* menguji seluruh nilai $\alpha$ dari 0,00 hingga 1,00 dengan selisih 0,05 (total 21 konfigurasi), di mana $W_{\text{dense}} = \alpha$ merupakan bobot untuk skor semantik BGE-M3 dan $W_{\text{sparse}} = 1 - \alpha$ merupakan bobot untuk skor kata kunci BM25. Hasil pengujian seluruh konfigurasi nilai $\alpha$ ditampilkan pada Tabel 3 dan Gambar 2.

Tabel 3. Hasil *grid search* bobot $\alpha$ pada *validation set* berdasarkan NDCG@5

| $\alpha$ | NDCG@5 | Exact NDCG | Conceptual NDCG | Mixed NDCG |
| :---: | :---: | :---: | :---: | :---: |
| 0,00 | 0,6434 | 0,8360 | 0,3100 | 0,7844 |
| 0,05 | 0,7245 | 0,9821 | 0,3995 | 0,7920 |
| 0,10 | 0,7255 | 0,9821 | 0,3995 | 0,7951 |
| 0,15 | 0,7353 | 0,9632 | 0,4245 | 0,8181 |
| 0,20 | 0,7359 | 0,9632 | 0,4245 | 0,8200 |
| 0,25 | 0,7424 | 0,9632 | 0,4266 | 0,8372 |
| 0,30 | 0,7622 | 0,9632 | 0,4862 | 0,8372 |
| 0,35 | 0,7843 | 0,9632 | 0,5525 | 0,8372 |
| 0,40 | 0,7862 | 0,9689 | 0,5525 | 0,8372 |
| 0,45 | 0,7862 | 0,9689 | 0,5525 | 0,8372 |
| 0,50 | 0,7886 | 0,9689 | 0,5626 | 0,8342 |
| 0,55 | 0,7834 | 0,9689 | 0,5917 | 0,7895 |
| **0,60** | **0,7966** | **0,9689** | **0,6453** | **0,7756** |
| 0,65 | 0,7966 | 0,9689 | 0,6453 | 0,7756 |
| 0,70 | 0,8029 | 0,9689 | 0,6643 | 0,7756 |
| 0,75 | 0,8208 | 0,9689 | 0,7179 | 0,7756 |
| 0,80 | 0,8208 | 0,9689 | 0,7179 | 0,7756 |
| 0,85 | 0,8163 | 0,9689 | 0,7075 | 0,7725 |
| 0,90 | 0,8134 | 0,9689 | 0,7120 | 0,7591 |
| 0,95 | 0,8304 | 0,9689 | 0,7307 | 0,7915 |
| 1,00 | 0,8311 | 0,9689 | 0,7329 | 0,7915 |

![Gambar 2. Kurva perubahan metrik evaluasi terhadap nilai alpha](../gambar_6_1_kurva_alpha.png)

Gambar 2. Kurva perubahan metrik evaluasi terhadap nilai $\alpha$

Berdasarkan Tabel 3 dan Gambar 2, secara umum nilai NDCG@5 terus meningkat seiring bertambahnya bobot semantik $\alpha$, dari 0,6434 pada $\alpha = 0{,}00$ hingga mencapai skor tertinggi sebesar 0,8311 pada $\alpha = 1{,}00$. Meskipun demikian, nilai $\alpha = 1{,}00$ tidak dipilih untuk pengujian *hybrid retrieval* karena seluruh bobot diberikan kepada BGE-M3 dan bobot BM25 menjadi 0,00, sehingga metode *hybrid* berubah menjadi pencarian semantik tunggal dan tidak lagi menguji penggabungan dua metode.

Agar kedua komponen tetap berperan aktif secara seimbang, diterapkan batas kontribusi minimum sebesar 40% untuk masing-masing metode, yaitu $\min(\alpha, 1 - \alpha) \ge 0{,}40$ atau rentang $\alpha \in [0{,}40, 0{,}60]$. Pada rentang $\alpha = 0{,}00$ hingga 0,35, bobot BM25 terlalu dominan sehingga skor NDCG@5 *conceptual* tertahan di 0,3100–0,5525 dan NDCG@5 keseluruhan hanya mencapai 0,6434–0,7843. Sebaliknya, pada rentang $\alpha = 0{,}65$ hingga 0,95, kontribusi BM25 turun di bawah 40%, di mana kenaikan NDCG@5 terutama berasal dari kategori *conceptual* yang makin mendekati BGE-M3 tunggal sementara skor *exact term* tetap stagnan di 0,9689 dan skor *mixed* sempat turun hingga 0,7591 pada $\alpha = 0{,}90$. Di dalam rentang seimbang $\alpha \in [0{,}40, 0{,}60]$, kandidat $\alpha = 0{,}60$ meraih skor NDCG@5 keseluruhan tertinggi sebesar 0,7966, sekaligus memberikan lonjakan pada kueri *conceptual* menjadi 0,6453 dengan tetap menjaga ketepatan pada kueri *exact term* (0,9689) dan *mixed* (0,7756). Oleh karena itu, $\alpha = 0{,}60$ ditetapkan sebagai konfigurasi utama *hybrid retrieval* pada pengujian *test set*.
