## 4.3 Evaluasi Beban Komputasi

Evaluasi beban komputasi dilakukan bersamaan dengan pengujian 60 kueri *test set* pada lingkungan uji terpisah menggunakan `ResourceMonitor`. Pengukuran mencakup durasi pembangunan indeks dan *embedding* vektor untuk 169 entri leksikon (Tabel 7), latensi pemrosesan kueri (Tabel 8 dan Gambar 5), serta kebutuhan ruang penyimpanan, memori, dan pemakaian CPU/GPU (Tabel 9).

Tabel 7. Perbandingan waktu pembuatan indeks dan *embedding* (169 entri)

| Metode Penelusuran | Komponen Indeks / Proses | Durasi *Warm* | Durasi *Cold Start* |
| :--- | :--- | :---: | :---: |
| BM25 | Konstruksi *inverted index* & simpan `bm25_index.pkl` | 167,22 ms | 249,70 ms |
| BGE-M3 | Inferensi vektor 1024-d, simpan `pgvector` & indeks HNSW | 301,15 detik | 368,85 detik |
| *Hybrid Retrieval* | Gabungan indeks BM25 dan *embedding* BGE-M3 + HNSW | 301,32 detik | 369,10 detik |

Berdasarkan Tabel 7, proses pembuatan indeks BM25 pada kondisi awal (*cold start*) hanya memerlukan 249,70 ms untuk mengambil 169 entri dari PostgreSQL, menyusun *inverted index* dengan 2.461 kata unik, dan menyimpan berkas `bm25_index.pkl` berukuran 338,90 KB, serta rata-rata 167,22 ms pada 5 kali pengujian *warm*. Sebaliknya, pembuatan vektor BGE-M3 pada kondisi *warm* memerlukan 301.148,17 ms (301,15 detik) dan mencapai 368.847,57 ms (368,85 detik) pada *cold start* apabila pemuatan awal model ikut dihitung. *Hybrid retrieval* membutuhkan kedua struktur indeks tersebut sehingga total waktunya merupakan gabungan keduanya.

Tabel 8. Latensi pemrosesan kueri masing-masing metode ($n = 60$)

| Metode Penelusuran | Mean (ms) | Median/P50 (ms) | P95 (ms) | Min (ms) | Maks (ms) | QPS |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| BM25 (*Sparse*) | **0,22** | **0,13** | **0,62** | **0,01** | **0,70** | **4.593,09** |
| BGE-M3 (*Dense*) | 198,24 | 203,60 | 234,94 | 144,14 | 238,73 | 5,04 |
| *Hybrid* ($\alpha = 0{,}60$) | 203,34 | 209,18 | 237,48 | 134,50 | 258,30 | 4,92 |

```mermaid
xychart-beta
    title "Distribusi Waktu Respons Kueri per Metode (ms)"
    x-axis "Metode" ["BM25", "BGE-M3", "Hybrid"]
    y-axis "Latensi (ms)" 0 --> 250
    bar [0.22, 198.24, 203.34]
    bar [0.13, 203.60, 209.18]
    bar [0.62, 234.94, 237.48]
```

Gambar 5. Distribusi waktu respons kueri per metode (urutan batang per metode: Mean, Median/P50, P95)

Tabel 8 dan Gambar 5 memperlihatkan perbedaan kecepatan yang sangat kontras antara metode berbasis kata kunci dan metode semantik. BM25 memproses kueri di bawah satu milidetik dengan rata-rata 0,22 ms (4.593,09 QPS) karena hanya memecah token kueri dan menghitung skor langsung pada indeks di memori. Sebaliknya, BGE-M3 memerlukan rata-rata 198,24 ms per kueri (sekitar 909 kali lebih lambat daripada BM25) karena setiap kueri harus disandikan oleh jaringan saraf menjadi vektor 1024 dimensi sebelum ditelusuri di `pgvector`. *Hybrid retrieval* mencatat rata-rata 203,34 ms (+5,10 ms dibandingkan BGE-M3 tunggal) akibat penelusuran paralel 50 kandidat per jalur dan proses normalisasi Min-Max. Untuk pemakaian satu pengguna pada satu waktu, latensi sekitar 200 ms masih terasa responsif, namun kapasitas 4,92–5,04 QPS menandakan perlunya optimasi seperti *query caching* atau *request batching* apabila trafik pengguna meningkat bersamaan.

Tabel 9. Kebutuhan ruang penyimpanan, memori, dan pemakaian CPU/GPU

| Metode | Penyimpanan (MB) | RAM Awal (MB) | RAM Puncak (MB) | VRAM Puncak (MiB) | CPU Proses Rata-rata (Puncak) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| BM25 | **0,33** | 1.928,15 | 1.928,18 (+0,03) | 1.591,00 | 0,00% (0,00%) |
| BGE-M3 | 4.353,61 | 1.928,43 | 1.937,73 (+9,30) | 1.582,00 | 554,02% (662,50%) |
| *Hybrid* | 4.353,94 | 1.937,54 | 1.938,05 (+0,52) | 1.535,00 | 559,65% (659,40%) |

Dari sisi kebutuhan infrastruktur pada Tabel 9, BM25 sangat ringan karena hanya membutuhkan 0,33 MB ruang penyimpanan, tambahan RAM +0,03 MB saat kueri, serta beban CPU mendekati 0,00% sehingga dapat langsung dipasang pada *backend* API BCP tanpa tambahan perangkat keras. Sebaliknya, BGE-M3 dan *hybrid retrieval* membutuhkan sekitar 4,25 GiB ruang penyimpanan (4.353,61 MB dan 4.353,94 MB)—di mana 99,98% berasal dari berkas model BGE-M3 sedangkan vektor 169 entri di `pgvector` hanya memakan 676,66 KB—dengan memori RAM aktif sekitar 1,93 GB, VRAM GPU puncak 1.535–1.591 MiB, dan pemakaian CPU proses rata-rata 554,02%–559,65%. Untuk penerapan di server produksi, BGE-M3 maupun *hybrid retrieval* memerlukan minimal 5 GB ruang disk, tambahan RAM 2–4 GB, dan ekstensi `pgvector` pada PostgreSQL 16. Apabila jumlah leksikon tumbuh 100 kali lipat menjadi 16.900 entri, ukuran berkas model tetap konstan $O(1)$, ukuran data vektor tumbuh linier $O(N)$ menjadi sekitar 66,08 MB ditambah indeks HNSW, dan kecepatan penelusuran HNSW hanya melambat secara logaritmik $O(\log N)$.
