## 2.6 Hybrid Retrieval

Menurut Bruch et al. (2024), *hybrid retrieval* merupakan pendekatan dalam *information retrieval* yang menggabungkan dua atau lebih metode penelusuran untuk menyatukan keunggulan masing-masing metode. Pada penelitian ini, metode yang dipadukan adalah penelusuran berbasis kata kunci (*keyword-based/sparse retrieval*) dan penelusuran berbasis semantik (*semantic search/dense retrieval*). Metode berbasis kata kunci memiliki akurasi yang tinggi dalam mencocokkan kata kunci yang sama secara harfiah. Di sisi lain, metode semantik unggul dalam memahami kemiripan makna konseptual meskipun kueri mengalami *vocabulary mismatch*.

```mermaid
flowchart TD
    S((Start)) --> Q["Kueri"]
    Q --> BM["Sparse Retrieval"]
    Q --> BGE["Dense Retrieval"]
    
    BM --> SL["Skor Sparse"]
    BGE --> SS["Skor Dense"]
    
    SL --> N["Normalisasi Skor"]
    SS --> N
    
    N --> F["Penggabungan Skor"]
    F --> R["Ranking Dokumen"]
    R --> E((End))
```

*Gambar 2.5 Flowchart Hybrid Retrieval.*

Berdasarkan diagram alir di atas, sistem *hybrid retrieval* diawali saat kueri pengguna diterima dan diproses secara paralel menggunakan dua metode *retrieval*, yaitu *sparse retrieval* dan *dense retrieval*. *Sparse retrieval* menghitung kecocokan kata kunci untuk menghasilkan skor *sparse*. *Dense retrieval* merubah kueri menjadi representasi vektor dan membandingkannya ke vektor dokumen yang dicari untuk menghasilkan skor *dense*. Karena kedua model menghasilkan rentang nilai yang berbeda, skor leksikal dan skor semantik tersebut disetarakan terlebih dahulu menggunakan normalisasi Min-Max. Setelah memiliki skala yang seragam, kedua skor digabungkan menggunakan metode *weighted score fusion*. Terakhir, sistem melakukan pengurutan dokumen berdasarkan skor gabungan tertinggi untuk menyajikan hasil pencarian yang paling relevan.

### 2.6.1 Normalisasi Skor

Menurut Posokhov et al. (2026), normalisasi skor merupakan proses transformasi matematis untuk memetakan skor relevansi dari model-model *information retrieval* yang berbeda ke dalam skala numerik yang sama. Pada arsitektur sistem yang diusulkan, BM25 dan BGE-M3 menghasilkan skor relevansi dengan karakteristik numerik yang berbeda. Skor BM25 bersifat tidak terbatas, sedangkan skor BGE-M3 bersifat terbatas. Perbedaan skala tersebut memicu masalah dominasi skala (*scale dominance*) yang menyebabkan penjumlahan skor mentah secara langsung akan menyebabkan bias menuju skor BM25 yang bersifat tidak terbatas. Maka dari itu, normalisasi skor dibutuhkan agar sistem dapat menggabungkan skor dari kedua metode secara adil.

Dalam penelitian ini, metode yang digunakan untuk normalisasi skor relevansi adalah normalisasi Min-Max. Normalisasi Min-Max memetakan skor perolehan masing-masing metode penelusuran secara linier ke dalam rentang [0,1] berdasarkan skor tertinggi dan terendah dari daftar dokumen kandidat yang terambil. Rumus normalisasi Min-Max didefinisikan sebagai berikut:

$$S' = \frac{S - S_{\min}}{S_{\max} - S_{\min}}$$

Di mana:

- $S'$ menyatakan skor relevansi hasil normalisasi yang berada pada interval [0,1].
- $S$ menyatakan skor relevansi mentah (*raw score*) dokumen kandidat yang dihasilkan oleh model penelusuran.
- $S_{\min}$ menyatakan nilai skor relevansi terendah di antara seluruh dokumen kandidat yang ditemukan untuk kueri yang bersangkutan.
- $S_{\max}$ menyatakan nilai skor relevansi tertinggi di antara seluruh dokumen kandidat yang ditemukan untuk kueri yang bersangkutan.

### 2.6.2 Weighted Score Fusion

Setelah skor dari BM25 dan BGE-M3 dinormalisasikan, kedua skor tersebut digabungkan menggunakan teknik *weighted score fusion*. Teknik ini menggabungkan nilai kecocokan kata dari *keyword-based search* dan kemiripan semantik dari *semantic search* menjadi satu nilai akhir dengan menetapkan bobot kontribusi untuk setiap metode penelusuran (Bruch et al., 2024). Rumus perhitungan skor gabungan bagi dokumen $d$ terhadap kueri $q$ dirumuskan sebagai berikut:

$$S_{\text{hybrid}}(d, q) = \alpha \cdot S'_{\text{sparse}}(d, q) + (1 - \alpha) \cdot S'_{\text{dense}}(d, q)$$

Di mana:

- $S_{\text{hybrid}}(d, q)$ menyatakan skor gabungan bagi dokumen $d$ terhadap kueri $q$.
- $S'_{\text{Sparse}}(d, q)$ menyatakan skor *sparse retrieval* yang telah dinormalisasi menggunakan Min-Max.
- $S'_{\text{dense}}(d, q)$ menyatakan skor *dense retrieval* yang telah dinormalisasi menggunakan Min-Max.
- $\alpha$ merupakan parameter koefisien pembobotan untuk skor *sparse retrieval*.
- $(1 - \alpha)$ merupakan parameter koefisien pembobotan komplementer untuk *dense retrieval*.
