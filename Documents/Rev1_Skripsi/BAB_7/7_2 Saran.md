## 7.2 Saran

<!-- Kerangka Subbab 7.2:
Rumuskan saran teknis dan konseptual yang konkret untuk pengembangan lanjutan sistem Brawijaya Corpora Project dan penelitian berikutnya:
1. **Eksplorasi Pembobotan Fusi Adaptif (*Query-Adaptive Hybrid Search*):**
   - Mengatasi keterbatasan bobot $\alpha$ statis dan *lexical noise amplification* normalisasi Min-Max dengan meneliti mekanisme *query-adaptive fusion* (mengatur bobot $\alpha$ secara dinamis berdasarkan karakteristik kueri—misalnya kueri *Exact term* vs *Conceptual*) atau metode fusi berbasis peringkat seperti *Reciprocal Rank Fusion* (RRF).
2. **Integrasi *Two-Stage Retrieval* dengan *Cross-Encoder Reranking*:**
   - Menguji penambahan tahap *reranking* (misalnya `BAAI/bge-reranker-v2-m3`) di atas Top-K kandidat guna menekan kasus difusi asosiasi sekunder dan ambiguitas entitas domain budaya serupa.
3. **Optimasi Inferensi Produksi untuk Model Semantik:**
   - Menerapkan *query embedding caching*, *request batching*, atau akselerasi model (ONNX Runtime / kuantisasi INT8/FP16) agar *throughput* layanan BGE-M3 melampaui batas ~5 QPS saat menghadapi beban pengguna konkuren.
4. **Perluasan Korpus, *Stemming*/Pembersihan Leksikon, dan Pencarian Multimodal:**
   - Memperbaiki kesalahan ketik (*typo*) pada entri korpus (seperti pada kasus *Jimat klontongan*), menambahkan variasi kueri dialek lokal Jawa Timur (Arekan, Mataraman, Madura, Osing, Tengger), serta memperluas arsitektur `pgvector` ke pencarian multimodal (gambar, audio, video, dan model 3D) pada Brawijaya Corpora Project.
-->
