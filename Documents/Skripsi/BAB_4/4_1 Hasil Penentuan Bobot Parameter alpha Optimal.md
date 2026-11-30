## 4.1 Hasil Penentuan Parameter $\alpha$ Optimal

Penentuan bobot parameter fusi $\alpha$ optimal pada *hybrid retrieval* dilakukan pada *validation set* (**15 kueri**: 5 *conceptual*, 5 *exact term*, dan 5 *hybrid*, total **51 pasangan relevansi**) pada kedalaman peringkat $k = 5$ untuk variasi $\alpha \in [0{,}00, 1{,}00]$ dengan interval **$0{,}05$** ($w_{\text{dense}} = \alpha$ untuk BGE-M3 dan $w_{\text{sparse}} = 1 - \alpha$ untuk BM25). Hasil evaluasi dari **21 konfigurasi** nilai $\alpha$ disajikan pada Tabel 4.1 dan divisualisasikan pada Gambar 4.1.

Tabel 4.1 Perbandingan Skor Evaluasi *Validation Set* terhadap Variasi Parameter $\alpha$ ($k = 5$)

| Nilai $\alpha$ | Bobot BGE-M3 ($\alpha$) | Bobot BM25 ($1 - \alpha$) | Precision@5 | Recall@5 | MRR | NDCG@5 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0,00 | 0,00 | 1,00 | 0,4133 | 0,5833 | 0,7911 | 0,6434 |
| 0,05 | 0,05 | 0,95 | 0,4800 | 0,7056 | 0,8133 | 0,7245 |
| 0,10 | 0,10 | 0,90 | 0,4800 | 0,7056 | 0,8133 | 0,7255 |
| 0,15 | 0,15 | 0,85 | 0,4933 | 0,7278 | 0,8133 | 0,7353 |
| 0,20 | 0,20 | 0,80 | 0,4933 | 0,7278 | 0,8133 | 0,7359 |
| 0,25 | 0,25 | 0,75 | 0,4933 | 0,7278 | 0,8133 | 0,7424 |
| 0,30 | 0,30 | 0,70 | **0,5067** | 0,7500 | 0,8267 | 0,7622 |
| 0,35 | 0,35 | 0,65 | **0,5067** | 0,7500 | 0,8667 | 0,7843 |
| 0,40 | 0,40 | 0,60 | **0,5067** | 0,7500 | 0,8667 | 0,7862 |
| 0,45 | 0,45 | 0,55 | **0,5067** | 0,7500 | 0,8667 | 0,7862 |
| 0,50 | 0,50 | 0,50 | **0,5067** | 0,7500 | 0,8722 | 0,7886 |
| 0,55 | 0,55 | 0,45 | **0,5067** | 0,7500 | 0,8556 | 0,7834 |
| 0,60 | 0,60 | 0,40 | 0,4933 | 0,7333 | 0,8889 | 0,7966 |
| 0,65 | 0,65 | 0,35 | 0,4933 | 0,7333 | 0,8889 | 0,7966 |
| 0,70 | 0,70 | 0,30 | 0,4933 | 0,7333 | 0,9000 | 0,8029 |
| 0,75 | 0,75 | 0,25 | 0,4933 | 0,7333 | 0,9333 | 0,8208 |
| 0,80 | 0,80 | 0,20 | 0,4933 | 0,7333 | 0,9333 | 0,8208 |
| 0,85 | 0,85 | 0,15 | 0,4933 | 0,7333 | **0,9667** | 0,8163 |
| 0,90 | 0,90 | 0,10 | 0,4933 | 0,7333 | **0,9667** | 0,8134 |
| 0,95 | 0,95 | 0,05 | **0,5067** | **0,7556** | **0,9667** | 0,8304 |
| **1,00** | **1,00** | **0,00** | **0,5067** | **0,7556** | **0,9667** | **0,8311** |

![Gambar 4.1 Kurva Perubahan Metrik Evaluasi Validation Set terhadap Kandidat Nilai Alpha](./gambar_4_1_kurva_alpha.png)

Gambar 4.1 Kurva Perubahan Metrik Evaluasi (Precision@5, Recall@5, MRR, dan NDCG@5) terhadap Kandidat Nilai $\alpha$

Berdasarkan Tabel 4.1 dan Gambar 4.1, rentang perolehan skor pada *validation set* adalah Precision@5 **0,4133–0,5067**, Recall@5 **0,5833–0,7556**, MRR **0,7911–0,9667**, dan NDCG@5 **0,6434–0,8311**. Skor MRR dan NDCG@5 menunjukkan tren kenaikan yang konsisten seiring meningkatnya bobot semantik $\alpha$ (dengan sedikit fluktuasi pada $\alpha = 0{,}55$ serta $\alpha = 0{,}85\text{–}0{,}90$) hingga mencapai puncak tertinggi pada **$\alpha = 1{,}00$** (**NDCG@5 = 0,8311**; **MRR = 0,9667**; **Precision@5 = 0,5067**; **Recall@5 = 0,7556**). Parameter **$\alpha = 1{,}00$** tersebut ditetapkan sebagai konfigurasi optimal untuk pengujian *test set*, disertai konfigurasi seimbang pembanding **$\alpha = 0{,}60$** (NDCG@5 = **0,7966**; MRR = **0,8889**; Precision@5 = **0,4933**; Recall@5 = **0,7333**).
