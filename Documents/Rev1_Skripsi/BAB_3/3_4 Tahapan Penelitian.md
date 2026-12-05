## 3.4 Tahapan Penelitian

Penelitian ini dilaksanakan melalui serangkaian tahapan sistematis untuk membandingkan performa *keyword-based retrieval*, *dense retrieval*, dan *hybrid retrieval*. Alur tahapan penelitian secara menyeluruh disajikan pada diagram alir (*flowchart*) berikut:

```mermaid
---
config:
  look: classic
---
flowchart TD
    A["Studi Literatur"] --> B["Pengumpulan Dataset"]
    B --> C["Dataset Preprocessing"]
    C --> D["Pembuatan Evaluation Dataset"]
    D --> E["Pengujian"]
    F --> G["Kesimpulan & Saran"]
    E --> F["Evaluasi & Analisis Hasil Uji"]
```

Secara garis besar, tahapan penelitian diawali dengan studi literatur untuk memperoleh landasan teori terkait algoritma dan teknologi *information retrieval*. Tahap kedua adalah pengumpulan dataset leksikon dari repositori Brawijaya Corpora Project. Data mentah tersebut selanjutnya diproses pada tahap *dataset preprocessing* melalui pembentukan teks dokumen, pembuatan indeks BM25, serta proses *document embedding* menggunakan BGE-M3. Tahap berikutnya adalah pembuatan dataset evaluasi yang mencakup penyusunan kueri uji beserta *ground truth* relevansi yang dipisahkan menjadi *validation set* dan *test set*. Pada tahap pengujian, dilakukan evaluasi pencarian terhadap metode BM25, BGE-M3, dan *hybrid retrieval*, termasuk optimasi parameter bobot $\alpha$ pada *validation set*. Hasil pengujian kemudian dievaluasi dan dianalisis menggunakan metrik *retrieval effectiveness* dan *computational cost*. Rangkaian penelitian diakhiri dengan penarikan kesimpulan dan pemberian saran.

Penjelasan ringkas untuk masing-masing tahapan diuraikan pada subbab-subbab berikut.

### 3.4.1 Studi Literatur

Studi literatur dilakukan dengan mempelajari berbagai penelitian dan sumber ilmiah yang berkaitan dengan permasalahan dan metode yang digunakan. Kajian difokuskan pada konsep information retrieval dan tiga pendekatan utama yang dibandingkan, yaitu keyword-based retrieval menggunakan metode BM25, serta pendekatan dense retrieval yang mencakup representasi teks dalam bentuk dense vector, text embedding menggunakan model BGE-M3, dan pengukuran kemiripan semantik dengan cosine similarity.
Untuk pendekatan hybrid retrieval, studi literatur mencakup mekanisme penggabungan hasil sparse retrieval dan dense retrieval, normalisasi skor menggunakan Min-Max Normalization, serta teknik weighted score fusion. Selain itu, konsep evaluasi sistem information retrieval turut dipelajari guna menentukan metrik yang sesuai dalam membandingkan kualitas hasil pencarian dan kebutuhan komputasi dari setiap metode.

### 3.4.2 Pengumpulan Dataset

Dataset penelitian diperoleh dari data tekstual leksikon budaya pada repositori Brawijaya Corpora Project. Setiap entri leksikon diperlakukan sebagai satu dokumen yang dapat ditelusuri oleh sistem pencarian. Atribut-atribut tekstual yang dihimpun meliputi istilah (*term*), definisi (*definition*), contoh penggunaan dalam kalimat (*example*), serta konteks budaya atau etimologi (*cultural context / etymology*). Setiap dokumen diberi identitas unik (*unique identifier*) agar hasil penelusuran dari BM25, BGE-M3, maupun *hybrid retrieval* dapat dipetakan secara akurat terhadap leksikon yang bersangkutan serta digunakan dalam penyusunan *ground truth* evaluasi.

### 3.4.3 Dataset Preprocessing

*Dataset preprocessing* merupakan tahap penyiapan dan pembersihan data mentah korpus leksikon (`Lexicon.csv` yang berisi 169 entri) sebelum diproses ke dalam sistem *information retrieval*. Tahap ini bertujuan untuk memastikan konsistensi struktur atribut, keterbacaan teks, serta kesiapan data agar dapat dimuat ke dalam basis data dan diolah secara akurat oleh jalur *keyword-based retrieval* (BM25) maupun *dense retrieval* (BGE-M3). Proses persiapan data pada tahap ini mencakup pemuatan dan penyeragaman data ke repositori basis data, seleksi atribut tekstual yang relevan, pembersihan karakter maupun pemformatan teks terstruktur, serta penyiapan representasi dokumen yang seragam untuk tahapan pengindeksan dan *embedding* pada tahap eksperimen berikutnya.

### 3.4.4 Pembuatan Dataset Evaluasi (*Evaluation Dataset*)

Dataset evaluasi (`Dataset/Evaluation/eval_v2/Evaluation_v2.csv`) disusun sebagai tolok ukur objektif untuk menguji dan membandingkan performa temu balik setiap metode. Secara singkat, dataset ini terdiri atas **75 kueri uji unik** yang menghasilkan **250 pasangan penilaian relevansi kueri-dokumen** dengan 7 atribut kolom (`Query_id`, `Query_type`, `Query_text`, `Target_Term`, `Target_Term_Definition`, `Relavance_label`, dan `Rationale`). Penilaian relevansi menggunakan skala berjenjang (*graded relevance*), yakni label **2** untuk dokumen target utama yang sangat relevan (**91 pasangan**) dan label **1** untuk dokumen terkait yang relevan (**159 pasangan**).

Kueri pada dataset evaluasi dirancang ke dalam tiga tipe utama, yaitu ***exact term query*** (25 kueri), ***conceptual query*** (25 kueri), dan ***mixed query*** (25 kueri). Kueri *exact term* berisi istilah leksikon daerah secara langsung tanpa *vocabulary mismatch* pada istilah kepala; kueri *conceptual* berupa deskripsi atau parafrasa konseptual berbahasa Inggris yang tidak memuat kata kunci harfiah dari dokumen target; sedangkan kueri *mixed* merupakan kueri deskriptif berbahasa Inggris yang memadukan penjelasan konsep dengan sebagian kata kunci atau entitas konteks yang muncul dalam definisi dokumen (seperti nama tradisi, alat, atau konteks budaya tertentu). Pembagian tiga tipe kueri ini diperlukan untuk merepresentasikan keragaman pola pencarian pengguna serta menguji tingkat paparan *vocabulary mismatch* secara berjenjang—mulai dari peneliti atau budayawan yang sudah mengetahui istilah daerah secara spesifik, pengguna yang mencari dengan gabungan konsep dan kata kunci kontekstual, hingga masyarakat umum maupun akademisi lintas bahasa yang melakukan pencarian berbasis deskripsi konsep murni tanpa mengetahui istilah lokalnya. Dataset evaluasi ini dibuat oleh penguji/penulis dengan mensimulasikan proses pencarian serta pembentukan kueri oleh pengguna sistem BCP, dan selanjutnya divalidasi oleh tim linguistik BCP untuk menjamin kesahihan makna budaya dan kebahasaan. Contoh sampel data dari `Evaluation_v2.csv` disajikan pada Tabel 3.3.

Tabel 3.3 Contoh Data pada Dataset Evaluasi (`Evaluation_v2.csv`)

| Query_id | Query_type | Query_text | Target_Term | Target_Term_Definition (Ringkas) | Relevance Label | Rationale |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| Q-001 | Conceptual | ritual for babies | Among-among | *An Among-among is Tengger's protection rite for 44-day-old babies...* | 2 | Sangat relevan (target utama) karena secara spesifik mendefinisikan ritus selamatan perlindungan bagi bayi berusia 44 hari di kalangan masyarakat Tengger. |
| Q-001 | Conceptual | ritual for babies | Tugel kuncung | *A traditional haircut ritual performed to mark a child’s transition from infancy to childhood...* | 1 | Memiliki relevansi karena merupakan ritus pemotongan ujung rambut (*kuncung*) untuk menandai peralihan anak dari masa bayi menuju kanak-kanak. |
| Q-001 | Conceptual | ritual for babies | Sayut | *A traditional pregnancy ritual performed in Tengger before childbirth to pray for safety...* | 1 | Terkait erat dalam rangkaian siklus kelahiran di Tengger karena merupakan upacara selamatan kehamilan menjelang kelahiran bayi. |
| Q-026 | Exact term | Cangkriman | Cangkriman | *A traditional riddle based on wordplay and poetic allegories, performed in Tengger Karo rituals...* | 2 | Target utama leksikon yang secara langsung mendefinisikan tradisi teka-teki puitis (*cangkriman*) yang dibawakan dukun adat setelah doa utama ritual Karo. |
| Q-026 | Exact term | Cangkriman | Kertijaya | *A ritual figure in cangkriman performed in Karo rituals who answers riddles posed by Ardijaya...* | 1 | Terkait erat karena merupakan figur ritual dalam pertunjukan *cangkriman* pada perayaan Karo yang bertugas menjawab teka-teki dari tokoh Ardijaya. |
| Q-026 | Exact term | Cangkriman | Sajeng | *A traditional fermented drink made from glutinous rice and shrimp paste used in Tengger rituals...* | 1 | Memiliki relevansi karena merupakan minuman fermentasi ketan dan terasi yang disajikan sebagai hukuman simbolis dalam permainan teka-teki *cangkriman*. |
| Q-051 | Mixed | mortar and pestle | Alu | *A traditional pounding tool in the form of a long wooden pestle, used with a lumpang to pound and process rice or other food ingredients.* | 2 | Sangat relevan (target utama) karena mendefinisikan alat penumbuk kayu panjang (*pestle*) yang digunakan bersama lesung (*mortar*) untuk menumbuk padi dan bahan pangan. |
| Q-051 | Mixed | mortar and pestle | Lumpang | *A traditional mortar made from wood or stone with a hollowed center for pounding and processing food, particularly rice and other grains.* | 2 | Target utama yang sepadan karena mendefinisikan lesung tradisional dari kayu atau batu (*mortar*) yang digunakan berpasangan dengan alu untuk menumbuk padi dan biji-bijian. |

Selanjutnya, dataset evaluasi dipecah secara terstratifikasi berdasarkan `Query_id` (`seed = 42`) menjadi dua himpunan terpisah dengan rasio **20:80**, sehingga proporsi tipe kueri *Conceptual*, *Exact term*, dan *Mixed* tetap seimbang pada kedua bagian. ***Validation set*** (**20%**, terdiri atas **15 kueri** atau **51 pasangan relevansi**: **5 *Conceptual***, **5 *Exact term***, dan **5 *Mixed*** pada `validation_set.csv`) digunakan khusus untuk melakukan penyetelan (*tuning*) parameter bobot $\alpha$ melalui pencarian kisi (*grid search*) pada metode *hybrid retrieval* agar diperoleh konfigurasi bobot optimal. Sementara itu, ***test set*** (**80%**, terdiri atas **60 kueri** atau **199 pasangan relevansi**: **20 *Conceptual***, **20 *Exact term***, dan **20 *Mixed*** pada `test_set.csv`) digunakan sebagai himpunan uji independen untuk mengevaluasi dan membandingkan performa akhir seluruh metode secara objektif tanpa adanya kebocoran data validasi (*data leakage*).

### 3.4.5 Pengujian Sistem

Alur pengujian sistem secara menyeluruh digambarkan pada diagram alir (*flowchart*) berikut:

```mermaid
---
config:
  look: classic
---
flowchart TD
    V[("Validation Set")] --> G["Grid Search Bobot alpha"]
    G --> A["Penentuan alpha Optimal"]

    T[("Test Set")] --> B1["BCP Lexical Search Baseline"]
    T --> W["Warmup Query"]

    W --> M1["BM25"]
    W --> M2["BGE-M3"]
    W --> M3["Hybrid Retrieval"]
    A --> M3

    B1 --> IR["Evaluasi Metrik IR"]
    M1 --> IR
    M2 --> IR
    M3 --> IR

    M1 --> RC["ResourceMonitor"]
    M2 --> RC
    M3 --> RC

    IR --> R["Hasil Uji"]
    RC --> R
```

Tahap pengujian mengevaluasi empat pendekatan pencarian pada kedalaman peringkat $k = 5$, yakni *BCP Lexical Search* (sistem BCP saat ini sebagai *baseline*), *Okapi BM25*, *BGE-M3* (*dense vector*), dan *Hybrid Retrieval*. Pengujian diawali dengan *grid search* pada *validation set* (15 kueri) di rentang $\alpha \in [0{,}0, 1{,}0]$ dengan *step* $0{,}05$ untuk menentukan bobot fusi optimal berdasarkan skor NDCG@5 tertinggi, yang menghasilkan $\alpha = 1{,}0$ serta turut menyertakan konfigurasi seimbang $\alpha = 0{,}60$ sebagai pembanding.

Selanjutnya, seluruh 60 kueri *test set* (20 *Conceptual*, 20 *Exact term*, dan 20 *Mixed*) dieksekusi pada tiap metode lokal setelah diawali *warmup query* untuk menghilangkan bias *cold-start*, sedangkan hasil pencarian sistem produksi BCP ($k = 5$) dievaluasi sebagai *baseline* eksternal. Selama eksekusi metode lokal, modul `ResourceMonitor` mencatat metrik beban komputasi—meliputi latensi per kueri (*mean*, *median*, *P95*, *min*, *max*, *QPS*), utilisasi CPU/GPU VRAM, memori *RAM RSS*, serta kebutuhan *disk footprint*—bersamaan dengan perekaman metrik kualitas IR (NDCG@5, MRR, Precision@5, dan Recall@5), sementara *baseline* BCP eksternal hanya diukur pada metrik kualitas hasil pencariannya.

### 3.4.6 Evaluasi dan Analisis Hasil Uji

Evaluasi dan analisis hasil uji merupakan tahap pengolahan, pengukuran, serta penafsiran secara kuantitatif dan komparatif terhadap seluruh data keluaran dari pengujian *BCP Lexical Search*, BM25, BGE-M3, dan *hybrid retrieval*. Tahap ini bertujuan untuk menilai efektivitas temu balik informasi (*retrieval effectiveness*) terhadap *ground truth* menggunakan metrik Precision@K, Recall@K, *Mean Reciprocal Rank* (MRR), dan *Normalized Discounted Cumulative Gain* (NDCG@K), sekaligus mengukur beban komputasi (*computational cost*) meliputi latensi respons, konsumsi memori, utilisasi sumber daya pemrosesan, serta kebutuhan ruang penyimpanan pada tiap metode. Selain itu, tahap ini juga bertujuan mengidentifikasi keunggulan dan kelemahan antarmetode dalam menangani fenomena *vocabulary mismatch*, menelaah efektivitas fusi skor *hybrid retrieval*, menelusuri kasus kegagalan (*error analysis*), serta menganalisis *trade-off* antara kualitas akurasi dan biaya komputasi sebagai dasar empiris perumusan rekomendasi metode terbaik bagi sistem Brawijaya Corpora.

### 3.4.7 Penarikan Kesimpulan dan Saran

Tahap akhir penelitian adalah penarikan kesimpulan berdasarkan temuan empiris yang diperoleh dari proses evaluasi dan analisis. Kesimpulan dirumuskan secara tegas dan berbasis data kuantitatif untuk menjawab ketiga rumusan masalah penelitian, yaitu perbandingan efektivitas temu balik, perbandingan beban komputasi, serta penentuan pendekatan *information retrieval* terbaik yang direkomendasikan untuk sistem Brawijaya Corpora. Selain itu, saran-saran teknis dirumuskan guna memberikan arahan bagi penelitian lanjutan dan pertimbangan pengembangan arsitektur repositori digital Brawijaya Corpora di masa mendatang.
