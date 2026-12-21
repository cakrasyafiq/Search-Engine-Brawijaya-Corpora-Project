# 2. KORPUS BRAWIJAYA CORPORA DAN PENDEKATAN INFORMATION RETRIEVAL

## 2.1 Korpus dan Sistem Pencarian Brawijaya Corpora

Brawijaya Corpora Project (BCP) merupakan projek korpus digital multimodal budaya Jawa Timur yang dikembangkan oleh Fakultas Ilmu Budaya bersama Fakultas Ilmu Komputer Universitas Brawijaya (Yusron & Priyambadha, 2026). Selain data tekstual leksikon, korpus ini menyimpan artefak non-tekstual (foto, audio, video, model 3D) serta koordinat geografis. Penelitian ini berfokus pada data leksikon tekstual yang terdiri atas elemen *term*, *definition*, *example*, *cultural context* (etimologi dan nilai filosofis), *domain* (*Codification Domain System*), *region*, dan *media* dalam skema relasional *Third Normal Form* (3NF) berbasis PostgreSQL.

Sistem *backend* BCP saat ini memakai pencarian berbasis kata kunci melalui *full-text search* PostgreSQL dengan *advanced filtering*. Pendekatan ini cepat untuk kueri istilah eksak dari pengguna dengan literasi budaya tinggi, tetapi kerap gagal ketika pengguna yang lebih awam memasukkan kueri deskriptif yang kata-katanya berbeda dari data sistem. Kondisi tersebut dikenal sebagai *vocabulary mismatch*, yakni perbedaan istilah antara kueri dan dokumen relevan meskipun merujuk pada konsep yang sama (Fitzgerald et al., 2021)—misalnya kueri *"reversed language"* untuk mencari istilah *"boso walikan"* yang definisinya menggunakan frasa *"reversing sounds or word forms"*.

## 2.2 Keyword-Based Search dan Algoritma BM25

Menurut Hambarde & Proença (2023), *Information Retrieval* (IR) bertujuan untuk menemukan dan menyajikan informasi relevan dari koleksi dokumen melalui dua tahap utama, yaitu tahap penemuan awal (*retrieval stage*) dan pemeringkatan (*ranking stage*). *Keyword-based search* (*sparse retrieval*) bekerja dengan pencocokan sintaksis berbasis struktur *inverted index* (Hussan, 2020). Metode ini unggul pada kesederhanaan, presisi  eksak, dan efisiensi komputasi. Di sisi lain, metode ini mempunyai kelemahan yaitu tidak dapat menangkap makna konseptual/semantik sehingga rentan terhadap *vocabulary mismatch*.

Algoritma Okapi BM25 merupakan metode pemeringkatan probabilistik berbasis model *2-Poisson* dan konsep *eliteness* yang memanfaatkan *term frequency*, *inverse document frequency* (IDF), serta normalisasi panjang dokumen (Robertson & Zaragoza, 2009). Skor relevansi BM25 untuk dokumen $D$ terhadap kueri $Q$ dirumuskan pada Persamaan (1) dengan bobot IDF pada Persamaan (2).

$$\text{BM25}(D, Q) = \sum_{i=1}^{n} \text{IDF}(q_i) \cdot \frac{tf(q_i, D) \cdot (k_1 + 1)}{tf(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)} \tag{1}$$

$$\text{IDF}(q_i) = \ln \left( \frac{N - n(q_i) + 0{,}5}{n(q_i) + 0{,}5} + 1 \right) \tag{2}$$

Pada Persamaan (1) dan Persamaan (2), $tf(q_i, D)$ menyatakan frekuensi kata kunci $q_i$ dalam dokumen $D$, $|D|$ adalah panjang dokumen, $\text{avgdl}$ adalah rata-rata panjang dokumen korpus, $N$ adalah total dokumen, $n(q_i)$ adalah jumlah dokumen yang memuat $q_i$, sedangkan $k_1$ dan $b$ adalah parameter saturasi frekuensi dan normalisasi panjang.

## 2.3 Dense Retrieval dengan BGE-M3 dan pgvector-HNSW

*Dense retrieval* memetakan kueri dan dokumen ke dalam ruang vektor padat berdimensi tetap menggunakan arsitektur *bi-encoder* berbasis Transformer untuk menangkap kesamaan makna semantik melalui *text embedding* kontekstual (Wang et al., 2022; Ren et al., 2023). Relevansi diukur berdasarkan rumus kedekatan geometris antar vektor seperti *cosine similarity*.

Penelitian ini memilih model BGE-M3 (*BAAI General Embedding*) karena tiga keunggulannya menurut Chen et al. (2024). Keunggulan tersebut meliputi *multi-linguality* (>100 bahasa lintas ruang semantik), *multi-functionality* (representasi padat, renggang, dan multi-vektor), serta *multi-granularity* (hingga 8.192 token). Kemampuan multibahasa tersebut sesuai dengan korpus BCP yang memuat istilah budaya Jawa Timur multidialek dan definisi berbahasa Inggris. Vektor berdimensi tinggi ini disimpan dan ditelusuri menggunakan *vector database* (Pan et al., 2023) melalui ekstensi `pgvector` langsung pada PostgreSQL (Liu et al., 2026) dengan indeks *Hierarchical Navigable Small World* (HNSW) berbasis graf berlapis yang menekan kompleksitas pencarian dari $O(N)$ menjadi $O(\log N)$ (Malkov & Yashunin, 2020).

## 2.4 Hybrid Retrieval

Menurut Bruch et al. (2023), *Hybrid retrieval* menggabungkan metode *sparse retrieval* dan *dense retrieval* untuk menyatukan ketepatan kata kunci dan pemahaman semantik. Karena skor BM25 tidak terbatas sedangkan skor BGE-M3 terbatas, penjumlahan langsung akan memicu dominasi skala (*scale dominance*) (Posokhov et al., 2026). Oleh karena itu, kedua skor terlebih dahulu disetarakan ke interval $[0, 1]$ menggunakan normalisasi Min-Max pada Persamaan (3), lalu digabungkan memakai *weighted score fusion* pada Persamaan (4).

$$S' = \frac{S - S_{\min}}{S_{\max} - S_{\min}} \tag{3}$$

$$S_{\text{hybrid}}(d, q) = \alpha \cdot S'_{\text{dense}}(d, q) + (1 - \alpha) \cdot S'_{\text{sparse}}(d, q) \tag{4}$$

Pada Persamaan (3), $S'$ adalah skor ternormalisasi dari skor mentah $S$ berdasarkan skor terendah $S_{\min}$ dan tertinggi $S_{\max}$ kandidat kueri tersebut. Pada Persamaan (4), $\alpha \in [0, 1]$ menyatakan bobot metode *dense retrieval* (BGE-M3) dan $(1 - \alpha)$ menyatakan bobot komplementer metode *sparse retrieval* (BM25).
