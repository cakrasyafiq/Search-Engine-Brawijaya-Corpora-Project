## 2.5 Dense Retrieval

Ren et al. (2023) menjelaskan bahwa *dense retrieval* merupakan metode penelusuran informasi yang memetakan kueri dan dokumen ke dalam representasi vektor padat berdimensi tetap menggunakan model bahasa berbasis Transformer. Berbeda dengan *sparse retrieval* yang hanya mengandalkan kecocokan kata kunci, *dense retrieval* berfokus pada kesamaan makna semantik. Pendekatan ini memungkinkan sistem menemukan dokumen yang relevan meskipun kueri pengguna menggunakan kata yang secara harfiah berbeda, namun memiliki makna yang sama.

Dalam penerapannya, *dense retrieval* umumnya menggunakan arsitektur *bi-encoder* yang memproses kueri dan dokumen secara terpisah ke dalam ruang vektor yang sama. Derajat relevansi antara kueri dan dokumen kemudian diukur berdasarkan kedekatan geometris antara kedua vektor tersebut menggunakan rumus seperti *cosine similarity*. Vektor yang memiliki skor kedekatan tinggi mempunyai potensi untuk relevan terhadap kueri pengguna.

### 2.5.1 Text Embedding

Wang et al. (2022) menjelaskan bahwa *text embedding* adalah representasi numerik yang mengubah teks menjadi deretan angka berupa vektor padat berukuran tetap. Melalui representasi ini, teks-teks yang memiliki kesamaan makna akan dipetakan pada posisi yang saling berdekatan di dalam ruang vektor. Saat ini, *text embedding* modern menggunakan arsitektur Transformer yang mampu menghasilkan representasi kontekstual. Dengan itu, sebuah kata dapat berubah menyesuaikan konteks kalimat di sekitarnya. Untuk menghasilkan satu representasi utuh dari suatu kalimat atau dokumen, keluaran Transformer disatukan melalui teknik *pooling*. Representasi vektor padat inilah yang digunakan dalam *dense retrieval* untuk mengatasi *vocabulary mismatch*.

### 2.5.2 Vector Database

Menurut Pan et al. (2023), *vector database* merupakan sistem manajemen basis data khusus yang dirancang untuk menyimpan, mengindeks, dan mengelola representasi data berupa vektor berdimensi tinggi secara efisien. *Vector database* digunakan untuk melakukan penelusuran semantik berdasarkan kedekatan spasial antar data di dalam ruang vektor kontinu. Dalam sistem *information retrieval*, *vector database* berfungsi untuk menyimpan seluruh *dense vector* hasil *text embedding* dari dokumen korpus beserta identitas dan metadata teks aslinya.

Ketika kueri pengguna diterima dan dikonversi menjadi vektor oleh model *embedding*, *vector database* melakukan mengurutkan dokumen kandidat dengan menghitung kedekatan spasial antara vektor kueri dan vektor dokumen menggunakan rumus kedekatan seperti *cosine similarity* atau *inner product*.

Dalam penelitian ini, *vector database* digunakan untuk menyimpan *document embedding* korpus Brawijaya Corpora yang akan digunakan dalam *dense retrieval* dan *hybrid retrieval*.

### 2.5.3 Pgvector

Menurut penjelasan Liu et al. (2026), pgvector merupakan pustaka ekstensi *open-source* untuk PostgreSQL yang menambahkan dukungan penyimpanan, pengindeksan, dan penelusuran vektor berdimensi tinggi secara langsung di dalam tabel relasional. Pgvector menyatukan tipe data vektor, rumus pengukuran jarak, serta struktur indeks *Approximate Nearest Neighbor* (ANN) ke dalam mesin kueri dan penyimpanan berbasis halaman milik PostgreSQL. Karena basis data yang digunakan pada sistem Brawijaya Corpora adalah PostgreSQL, implementasi pgvector memungkinkan representasi vektor hasil model *embedding* disimpan langsung pada kolom tabel leksikon dan ditelusuri melalui kueri SQL.

### 2.5.4 HNSW Indeks

Indeks *Hierarchical Navigable Small World* (HNSW) adalah algoritma pengindeksan berbasis graf untuk pencarian tetangga terdekat (*Approximate Nearest Neighbor* / ANN) berdimensi tinggi. Konsep ini diperkenalkan pada penelitian Malkov dan Yashunin (2020). Algoritma ini dirancang untuk mengatasi keterbatasan pemindaian linier yang membutuhkan kompleksitas waktu $O(N)$ karena harus membandingkan vektor kueri terhadap seluruh vektor dokumen di dalam korpus.

![Gambar 2.4 Ilustrasi Struktur Graf Berlapis HNSW](./gambar_hnsw.jpg)

*Gambar 2.4 Ilustrasi Struktur Graf Berlapis HNSW*

Sebagaimana diilustrasikan pada Gambar 2.4, struktur indeks HNSW menyusun vektor dokumen sebagai simpul atau *node* dalam beberapa lapisan hierarkis dari Level 3 hingga Level 0. Jumlah simpul dan kepadatan koneksi lokalnya meningkat secara progresif hingga lapisan dasar yang menampung seluruh vektor korpus. Saat vektor kueri diterima, penelusuran dilakukan menggunakan mekanisme *greedy search* mulai dari titik masuk pada Level 3 yang kemudian terus berpindah ke tetangga terdekat hingga mencapai minimum lokal. Penelusuran kemudian turun secara bertahap ke level 2, level 1, dan level 0 untuk menghasilkan *top-k* tetangga terdekat. Pemisahan navigasi jarak jauh dan pencarian presisi ini menekan kompleksitas waktu penelusuran menjadi $O(\log N)$ dengan tingkat *recall* tinggi.

### 2.5.5 Model BGE-M3

BGE-M3 (*BAAI General Embedding - Multi-Lingual, Multi-Functionality, Multi-Granularity*) merupakan model *text embedding* berbasis Transformer yang dirancang secara khusus untuk memenuhi kebutuhan *information retrieval* skala luas pada penelitian Chen et al. (2024). Keunggulan BGE-M3 ditandai oleh tiga karakteristik utama:

1. **Multi-Linguality**: BGE-M3 mendukung penelusuran teks lintas bahasa dalam lebih dari 100 bahasa dunia. Dengan mempelajari *common semantic space*, model ini mampu memetakan kueri dalam satu bahasa ke dokumen dalam bahasa lain maupun dalam bahasa yang sama.
2. **Multi-Functionality**: BGE-M3 merupakan model *hybrid* pertama yang mampu menghasilkan tiga bentuk representasi sekaligus dari satu kali proses *inference* yaitu, representasi padat, representasi renggang, dan representasi multi-vektor.
3. **Multi-Granularity**: BGE-M3 memiliki kapabilitas memproses panjang masukan teks yang sangat panjang, mendukung hingga 8.192 token *input*. Hal ini dicapai melalui optimasi strategi *efficient batching* dan *gradient checkpointing*, mengatasi keterbatasan model pendahulu.

Pemilihan model BGE-M3 sebagai representasi *dense retrieval* dalam penelitian ini didasarkan pada kesesuaian arsitekturnya dengan karakteristik unik korpus Brawijaya Corpora. Repositori Brawijaya Corpora memuat data budaya Jawa Timur yang bersifat multi dialek dan deskripsi konseptual dalam bahasa Inggris. Kapabilitas *multilinguality* dan *cross-lingual retrieval* pada BGE-M3 memungkinkan sistem memahami kueri pengguna baik dalam bahasa Indonesia maupun bahasa Inggris.
