## 3.4 Tahapan Penelitian

Penelitian ini dilaksanakan melalui serangkaian tahapan sistematis untuk membandingkan performa *keyword-based retrieval*, *dense retrieval*, dan *hybrid retrieval*. Alur tahapan penelitian secara menyeluruh disajikan pada diagram alir berikut:

```mermaid
flowchart TD
    S((Start)) --> A["Studi Literatur"]
    A --> B["Pengumpulan Dataset"]
    B --> C["Preprocessing Dataset"]
    C --> D["Pembuatan Dataset Evaluasi"]
    D --> E["Pengujian"]
    E --> F["Evaluasi & Pembahasan"]
    F --> G((End))
```

*Gambar 3.1 Diagram Tahapan Penelitian.*

Secara garis besar, tahapan penelitian diawali dengan studi literatur untuk memperoleh landasan teori terkait teknologi-teknologi dan algoritma yang akan digunakan dalam penelitian kali ini. Selanjutnya, dilakukan pengumpulan dataset leksikon dari situs web Brawijaya Corpora Project. Data kemudian diproses pada tahap *dataset preprocessing* melalui pembentukan dokumen teks, pembuatan indeks BM25, dan proses *embedding* dokumen menggunakan BGE-M3 untuk disimpan ke dalam *vector database*. Tahap berikutnya adalah pembuatan *evaluation dataset*, yaitu penyusunan kueri uji beserta *ground truth* yang dibagi menjadi *validation set* dan *test set*.

Pada tahap pengujian, dilakukan evaluasi *retrieval* terhadap metode BM25, BGE-M3, dan *hybrid retrieval*. Hasil pengujian kemudian dievaluasi dan dianalisis menggunakan metrik evaluasi *retrieval* dan beban komputasi untuk membandingkan performa setiap metode. Tahapan terakhir adalah evaluasi dan pembahasan hasil uji yang akan memberikan kesimpulan dan temuan dari penelitian ini.

### 3.4.1 Studi Literatur

Studi literatur dilakukan dengan menelaah berbagai penelitian terdahulu dan sumber ilmiah yang relevan dengan permasalahan serta metode yang digunakan dalam penelitian. Kajian ini mencakup konsep *Information Retrieval* dan tiga pendekatan utama yang menjadi objek perbandingan, yaitu *keyword-based retrieval* dengan metode BM25, *dense retrieval* melalui representasi teks dalam bentuk *dense vector*, proses *text embedding* menggunakan model BGE-M3, serta pengukuran kemiripan semantik menggunakan *cosine similarity*. Pada pendekatan *hybrid retrieval*, kajian difokuskan pada mekanisme integrasi *sparse retrieval* dan *dense retrieval* melalui normalisasi skor menggunakan metode *Min-Max Normalization* dan penggabungan skor dengan teknik *weighted score fusion*. Selain itu, evaluasi terhadap sistem *Information Retrieval* juga dikaji untuk menentukan metrik yang tepat dalam mengukur kualitas hasil pencarian.

### 3.4.2 Pengumpulan Dataset

Dataset penelitian diperoleh dari data tekstual leksikon budaya pada repositori Brawijaya Corpora Project. Setiap entri leksikon diperlakukan sebagai satu dokumen yang dapat ditelusuri oleh sistem pencarian. Atribut-atribut tekstual yang dihimpun meliputi istilah (*term*), definisi (*definition*), contoh penggunaan dalam kalimat (*example*), serta konteks budaya atau etimologi (*cultural context / etymology*). Setiap dokumen diberi identitas unik agar hasil penelusuran dari BM25, BGE-M3, maupun *hybrid retrieval* dapat dipetakan secara akurat terhadap leksikon yang bersangkutan serta digunakan dalam penyusunan *ground truth* evaluasi.

### 3.4.3 Dataset Preprocessing

*Dataset preprocessing* merupakan tahap penyiapan dan pembersihan data mentah korpus leksikon sebelum diproses ke dalam sistem *information retrieval*. Tahap ini bertujuan untuk memastikan konsistensi struktur atribut, keterbacaan teks, serta kesiapan data agar dapat dimuat ke dalam basis data dan diolah secara akurat oleh jalur *keyword-based retrieval* (BM25) maupun *dense retrieval* (BGE-M3). Proses persiapan data pada tahap ini mencakup pemuatan dan penyeragaman data ke repositori basis data, seleksi atribut tekstual yang relevan, pembersihan karakter maupun pemformatan teks terstruktur, serta penyiapan representasi dokumen yang seragam untuk tahapan pengindeksan dan *embedding* pada tahap eksperimen berikutnya.

### 3.4.4 Pembuatan Dataset Evaluasi

Dataset evaluasi disusun untuk menguji dan membandingkan performa setiap metode IR. Dataset ini terdiri atas 75 kueri unik dengan 250 pasangan penilaian relevansi yang mencakup 7 atribut kolom. Penilaian menggunakan skala *graded relevance*, yaitu label 2 untuk dokumen yang sangat relevan dan label 1 untuk dokumen relevan.

Kueri dalam dataset dibagi menjadi tiga tipe dengan jumlah masing-masing 25 kueri, yaitu *exact term query*, *conceptual query*, dan *mixed query*. *Exact term query* merupakan kueri yang berisi istilah leksikon daerah secara langsung. *Conceptual query* merupakan kueri yang berisi deskripsi atau parafrasa konseptual berbahasa Inggris yang tidak memuat kata kunci secara harfiah dari dokumen target. *Mixed query* merupakan kueri yang memadukan penjelasan konsep dengan sebagian kata kunci atau konteks yang muncul dalam definisi dokumen.

Ketiganya dirancang untuk merepresentasikan variasi pola pencarian pengguna sekaligus menguji tingkat *vocabulary mismatch*. Kumpulan kueri uji dibuat oleh penulis dengan gabungan antara buatan manusia dan LLM *Synthetic Query Generation*. Dari kumpulan kueri uji, dibuat juga *ground truth* dengan menilai relevansi setiap dokumen terhadap kueri uji. Proses ini dibantu oleh LLM dengan konsep *LLM as a Judge*.

**Tabel 3.3 Contoh Data pada Dataset Evaluasi**

| ID | Type | Text | Target | Target Definition | Relevance |
| :--- | :--- | :--- | :--- | :--- | :---: |
| Q-001 | Conceptual | ritual for babies | Among-among | *An Among-among is Tengger's protection rite for 44-day-old babies...* | 2 |
| | | | Tugel kuncung | *A traditional haircut ritual performed to mark a child’s transition from infancy to childhood...* | 1 |
| | | | Sayut | *A traditional pregnancy ritual performed in Tengger before childbirth to pray for safety...* | 1 |
| Q-026 | Exact term | Cangkriman | Cangkriman | *A traditional riddle based on wordplay and poetic allegories, performed in Tengger Karo rituals...* | 2 |
| | | | Kertijaya | *A ritual figure in cangkriman performed in Karo rituals who answers riddles posed by…..* | 1 |
| | | | Sajeng | *A traditional fermented drink made from glutinous rice and shrimp paste used in Tengger rituals...* | 1 |
| Q-051 | Mixed | mortar and pestle | Alu | *A traditional pounding tool in the form of a long wooden pestle, used with a lumpang to pound and process rice or other food ingredients.* | 2 |
| | | | Lumpang | *A traditional mortar made from wood or stone with a hollowed center for pounding and processing food, particularly rice and other grains.* | 2 |

Selanjutnya, dataset evaluasi dipecah berdasarkan menjadi dua set, yaitu *validation set* dan *test set*. Pemisahan ini bertujuan untuk menghindari *data leakage* saat proses pengujian. *Validation set* digunakan khusus untuk melakukan *tuning* parameter bobot $\alpha$ melalui *grid search* pada metode *hybrid retrieval* untuk mendapatkan parameter bobot optimal. *Test set* digunakan sebagai data uji utama untuk mengevaluasi dan membandingkan performa akhir seluruh metode. Pemisahan ini dilakukan menggunakan rasio 20:80 dengan proporsi tipe kueri *Conceptual*, *Exact term*, dan *Mixed* tetap seimbang pada kedua bagian.

### 3.4.5 Pengujian Sistem

Tahap pengujian mengevaluasi tiga pendekatan pencarian pada kedalaman peringkat k=5. Pengujian diwali dengan pencarian konfigurasi bobot semantik $\alpha$ yang paling optimal untuk metode *hybrid retrieval*. Selanjutnya, 3 metode utama diuji terhadap kueri *test* yang sudah disiapkan dari dataset evaluasi yang dibuat sebelumnya. Pengujian juga akan dilakukan terhadap sistem pencarian BCP saat ini yang akan digunakan sebagai *baseline* penilaian.

### 3.4.6 Evaluasi dan Analisis Hasil Uji

Evaluasi dan analisis hasil uji merupakan tahap pengolahan, pengukuran, serta penafsiran terhadap seluruh data keluaran dari pengujian. Tahap ini bertujuan untuk menilai efektivitas *retrieval* dan mengukur beban komputasi dari metode-metode IR yang diuji. Selain itu, tahap ini juga bertujuan mengidentifikasi keunggulan, kelemahan dan *trade-off* dari setiap metode.

### 3.4.7 Penarikan Kesimpulan dan Saran

Tahap akhir penelitian adalah penarikan kesimpulan berdasarkan temuan empiris yang diperoleh dari proses evaluasi dan analisis. Kesimpulan dirumuskan secara tegas dan berbasis data kuantitatif untuk menjawab ketiga rumusan masalah penelitian, yaitu perbandingan efektivitas temu balik, perbandingan beban komputasi, serta penentuan pendekatan *information retrieval* terbaik yang direkomendasikan untuk sistem Brawijaya Corpora. Selain itu, saran-saran teknis dirumuskan guna memberikan arahan bagi penelitian lanjutan dan pertimbangan pengembangan arsitektur repositori digital Brawijaya Corpora di masa mendatang.
