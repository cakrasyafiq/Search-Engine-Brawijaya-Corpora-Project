## 5.2 Data Indexing

<!-- Kerangka Subbab 5.2:
Jelaskan implementasi kode untuk membangun struktur indeks leksikal Okapi BM25:
1. Normalisasi Teks dan Tokenisasi (`app/search/tokenizer.py`):
   - `strip_accents(text)`: normalisasi Unicode NFKD dan penghapusan karakter diakritik (*combining marks*).
   - `normalize_text(text)`: konversi huruf kecil (`lower().strip()`) setelah penghapusan aksen.
   - `tokenize(text, expand_compounds=True)`: ekstraksi token menggunakan `WORD_REGEX = re.compile(r"[\w]+(?:-[\w]+)*", re.UNICODE)` dan pemecahan kata majemuk berpenghubung (*hyphenated compounds*).
2. Konstruksi In-Memory Inverted Index BM25 (`app/search/bm25_index.py`):
   - Kelas `DocumentRecord`, `SearchResult`, dan `BM25InvertedIndex(k1=1.5, b=0.75)`.
   - Konfigurasi bobot multi-atribut `FIELD_WEIGHTS` (`term`: 3.0, `variants`: 2.2, `semantic_domain`: 1.5, `culture`: 1.3, `usage_context`: 1.3, `categories`: 1.2, `definition`: 1.0, `examples`: 1.0; `etymology` dikecualikan).
   - Metode `build_index(records)`: penghitungan `postings`, `doc_lengths`, `avgdl`, dan IDF Robertson-Spärck Jones.
   - Persistensi disk via `pickle`: `save_to_file` dan `load_from_file` ke `bm25_index.pkl`.
3. Layanan Pengindeksan (`app/services/search_service.py`):
   - `SearchService.initialize(db, force_rebuild)` untuk memuat cache `bm25_index.pkl` apabila jumlah dokumen sinkron dengan basis data, atau memanggil `SearchService.reindex(db)`.
- Sertakan potongan kode (*code snippet*) fungsi inti dan penjelasan parameter konfigurasi (`app/config.py`).
-->
