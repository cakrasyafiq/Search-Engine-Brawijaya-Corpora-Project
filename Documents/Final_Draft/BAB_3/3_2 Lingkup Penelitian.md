## 3.2 Lingkup Penelitian

Lingkup dan batasan penelitian ini ditetapkan agar pelaksanaan eksperimen komparatif tetap terarah dan fokus pada tujuan penelitian yang telah dirumuskan. Ringkasan ruang lingkup dan batasan masalah penelitian disajikan pada Tabel 3.1.

**Tabel 3.1 Ruang Lingkup dan Batasan Penelitian**

| NO. | ASPEK LINGKUP PENELITIAN | BATASAN |
| :---: | :--- | :--- |
| 1 | **Objek Penelitian dan Spesifikasi Korpus** | Objek penelitian adalah korpus tekstual leksikon budaya khas Jawa Timur pada sistem *Brawijaya Corpora Project* (BCP). Dataset korpus terdiri atas 169 entri leksikon yang mencakup 8 domain budaya , yaitu Tengger, Bojonegoro, Mataraman, Panaragan, Arekan, Osing, Pandalungan, dan Madura. Atribut tekstual yang diproses meliputi istilah (*term*), budaya (*culture*), domain semantik (*semantic domain*), kelas kata (*word class*), definisi (*definition*), variasi istilah (*variants*), contoh kalimat (*examples*), serta konteks budaya/etimologi. Aset multimodal lain pada platform BCP tidak dilibatkan dalam pengujian *retrieval*. |
| 2 | **Variabel Bebas (*Independent Variables*)** | Variabel bebas dalam penelitian ini adalah metode-metode *Information Retrieval* (IR) yang dibandingkan. Metode-metode tersebut meliputi:<br>1. BM25 sebagai representasi *keyword-based search*.<br>2. BGE-M3 sebagai representasi *semantic search*.<br>3. *Hybrid Retrieval* berbasis *weighted score fusion*.<br><br>Hasil pencarian leksikal sistem BCP saat ini turut disertakan sebagai pembanding acuan (*baseline*). |
| 3 | **Variabel Terikat (*Dependent Variables*)** | Variabel terikat mencakup dua kelompok metrik evaluasi pada kedalaman peringkat $k = 5$:<br>1. Metrik Evaluasi IR, yang meliputi Precision@5, Recall@5, Mean Reciprocal Rank (MRR), dan Normalized Discounted Cumulative Gain (NDCG@5).<br>2. Metrik Beban Komputasi, yang meliputi latensi pemrosesan kueri, penggunaan sumber daya sistem, serta kebutuhan ruang penyimpanan. |
| 4 | **Lingkungan Pengujian** | Seluruh proses pengindeksan, eksekusi pencarian, dan pengukuran beban komputasi dilakukan pada lingkungan server uji terpisah yang berdiri sendiri di luar server produksi asli BCP. Penelitian ini berfokus pada studi komparatif empiris, bukan implementasi langsung ke infrastruktur operasional BCP saat ini. |
| 5 | **Cakupan Korpus Leksikon BCP** | Korpus yang digunakan merupakan dataset leksikon aktual yang dimiliki oleh *Brawijaya Corpora Project* (BCP) pada saat penelitian dilakukan, tanpa penambahan entri leksikon baru di luar data resmi repositori BCP tersebut. |
