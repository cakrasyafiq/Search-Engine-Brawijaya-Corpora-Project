## 7.1 Kesimpulan

<!-- Kerangka Subbab 7.1:
Rumuskan kesimpulan secara berurutan untuk menjawab 3 Rumusan Masalah pada Subbab 1.2 berdasarkan data empiris Bab VI:
1. **Perbandingan Kualitas Information Retrieval (Rumusan Masalah 1):**
   - Ringkaskan perbandingan efektivitas pada *test set* (60 kueri, $k = 5$):
     - *BCP Lexical Search* (*baseline*): NDCG@5 = `0,2589`, MRR = `0,3250`, P@5 = `0,1633`, R@5 = `0,2722` (gagal total pada 40/60 kueri *Conceptual* dan *Mixed*).
     - *Okapi BM25 multi-field*: NDCG@5 = `0,7079` (+173,4%), MRR = `0,8033`, paling unggul pada kueri *Exact term* (`NDCG@5 = 0,9828`, `MRR = 1,0000`), namun lemah pada *Conceptual* (`NDCG@5 = 0,3409`, 8 kueri gagal total).
     - *BGE-M3 Dense Retrieval*: meraih skor agregat tertinggi bersama *Hybrid* ($\alpha = 1{,}00$) dengan NDCG@5 = `0,8239` (+218,2% atas BCP, +16,39% atas BM25), MRR = `0,9514`, P@5 = `0,4733`, R@5 = `0,7264`, unggul pada segmen *Conceptual* (`NDCG@5 = 0,8010`, `MRR = 0,9750`), serta mencatat 0 kegagalan total dari 60 kueri.
     - *Hybrid Retrieval* ($\alpha = 0{,}60$): NDCG@5 = `0,8163`, MRR = `0,9444`, mencatat skor tertinggi pada segmen *Mixed* (`NDCG@5 = 0,8007`), namun tertahan pada *Conceptual* (`0,7142`) akibat efek amplifikasi derau leksikal normalisasi Min-Max dan bobot statis.
2. **Perbandingan Beban Komputasi (Rumusan Masalah 2):**
   - Ringkaskan perbandingan efisiensi sumber daya antarmetode:
     - *Okapi BM25*: sangat ringan dengan latensi rata-rata `0,22 ms` (`4.593,09 QPS`), waktu pengindeksan `167,22 ms` (*warm*), penyimpanan `0,33 MB` (`bm25_index.pkl`), delta RAM `+0,03 MB`, tanpa ketergantungan GPU.
     - *BGE-M3*: latensi rata-rata `198,24 ms` (`5,04 QPS`), waktu pengindeksan CPU `301,15 detik` (*warm*) / `368,85 detik` (*cold*), penyimpanan `4.353,61 MB` (~4,25 GiB, didominasi bobot model `4.352,95 MB` dan kolom `pgvector` `676,66 KB`), RAM ~1,9 GB, VRAM puncak `1.582 MiB`.
     - *Hybrid Retrieval*: menambah *overhead* latensi menjadi `203,34 ms` ($\alpha = 0{,}60$) hingga `211,44 ms` ($\alpha = 1{,}00$) serta penyimpanan gabungan `4.353,94 MB`.
3. **Metode Rekomendasi Terpilih untuk Brawijaya Corpora (Rumusan Masalah 3):**
   - Tegaskan rekomendasi utama berbasis prioritas akurasi: ***Dense Retrieval* `BAAI/bge-m3` + `pgvector` (HNSW)** karena memberikan kualitas temu balik tertinggi (identik dengan *Hybrid* $\alpha = 1{,}00$) dengan latensi lebih cepat (`-13,20 ms`) dan arsitektur basis data tunggal yang lebih sederhana.
   - Cantumkan pula opsi alternatif berbasis efisiensi infrastruktur: **Okapi BM25 *multi-field*** sebagai *drop-in upgrade* tanpa perlu peningkatan spesifikasi server secara signifikan.
-->
