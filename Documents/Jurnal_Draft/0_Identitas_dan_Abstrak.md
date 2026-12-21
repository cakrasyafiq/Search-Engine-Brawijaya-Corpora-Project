# Studi Komparatif antara Keyword-Based Search, Semantic Search, dan Hybrid Search pada Sistem Brawijaya Corpora

**Putra Cakrawala Aulia Syafiq¹**, **Bayu Priyambadha²**

Program Studi Teknik Informatika, Fakultas Ilmu Komputer, Universitas Brawijaya  
Email: ¹cakrawalasyafiq@student.ub.ac.id, ²[email_penulis2@ub.ac.id]

---

## Abstrak

Brawijaya Corpora Project (BCP) mendokumentasikan pengetahuan dan ekspresi budaya khas Jawa Timur dalam bentuk korpus digital. Sistem pencarian leksikon BCP saat ini masih mengandalkan pencocokan kata secara leksikal sehingga rentan terhadap *vocabulary mismatch* saat pengguna memakai sinonim, parafrasa, atau deskripsi konseptual. Penelitian ini membandingkan kualitas *information retrieval* dan beban komputasi tiga metode pencarian: *keyword-based search* (BM25), *semantic search* (BGE-M3 pada pgvector HNSW), dan *hybrid retrieval* berbasis *weighted score fusion*. Pengujian menggunakan 169 entri leksikon dan 75 kueri uji dalam tiga kategori (*exact term*, *conceptual*, dan *mixed*) yang dipisah dengan rasio 20:80 menjadi *validation set* dan *test set*. *Grid search* menetapkan bobot optimal $\alpha = 0{,}60$. Evaluasi pada lima hasil teratas menunjukkan seluruh metode melampaui sistem BCP saat ini yang mendapatkan skor NDCG@5 = 0,2589. BGE-M3 meraih kualitas keseluruhan tertinggi dengan skor NDCG@5 = 0,8239 dan unggul signifikan pada kueri *conceptual*.  *Hybrid retrieval* berada pada posisi berikutnya dengan NDCG@5 = 0,8163. BM25 mendapatkan skor keseluruhan terendah dari ketiga metode, dengan NDCG@5 = 0,7079. Meski demikian, BM25 unggul pada tipe kueri *exact term* dibandingkan metode lain. Secara komputasi, BM25 jauh lebih ringan dengan kebutuhan penyimpanan tambahan sebesar 0,33 MB dengan rata-rata waktu latensi pemrosesan kueri 0,22 ms. Sementara itu, BGE-M3 membutuhkan waktu latensi 198,24 ms dengan kebutuhan penyimpanan mencapai 4,25 GB. BGE-M3 direkomendasikan sebagai metode utama, sedangkan BM25 menjadi alternatif ringan.

**Kata kunci:** Brawijaya Corpora, *information retrieval*, BM25, pencarian semantik, BGE-M3, *hybrid retrieval*

---

## Abstract

*The Brawijaya Corpora Project (BCP) documents East Javanese cultural knowledge and expressions as a digital corpus. Its current lexicon search still relies on lexical word matching, making it prone to vocabulary mismatch when users employ synonyms, paraphrases, or conceptual descriptions. This study compares the information retrieval quality and computational cost of three search methods: keyword-based search (BM25), semantic search (BGE-M3 with pgvector HNSW), and hybrid retrieval based on weighted score fusion. Experiments were conducted using 169 lexicon entries and 75 test queries across three categories (exact term, conceptual, and mixed), split at a 20:80 ratio into a validation set and a test set. Grid search determined an optimal weight of $\alpha = 0.60$. Evaluation on the top five results shows all methods outperform the existing BCP system, which achieved an NDCG@5 score of 0.2589. BGE-M3 achieves the highest overall quality with an NDCG@5 score of 0.8239 and leads significantly on conceptual queries. Hybrid retrieval ranks next with an NDCG@5 of 0.8163. BM25 records the lowest overall score among the three methods at NDCG@5 = 0.7079, yet outperforms the others on exact term queries. Computationally, BM25 is much lighter, requiring only 0.33 MB of additional storage with an average query latency of 0.22 ms, whereas BGE-M3 requires a latency of 198.24 ms and 4.25 GB of storage. BGE-M3 is recommended as the primary method, while BM25 serves as a lightweight alternative.*

**Keywords:** *Brawijaya Corpora, information retrieval, BM25, semantic search, BGE-M3, hybrid retrieval*
