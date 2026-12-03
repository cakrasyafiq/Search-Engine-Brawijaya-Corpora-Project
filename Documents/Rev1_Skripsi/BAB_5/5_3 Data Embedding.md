## 5.3 Data Embedding

<!-- Kerangka Subbab 5.3:
Jelaskan implementasi kode untuk membangkitkan representasi vektor padat dan membangun indeks HNSW di PostgreSQL:
1. Pemformatan Teks Leksikon (`app/services/semantic_service.py`):
   - Fungsi `prepare_lexicon_text(lex)` yang menggabungkan tujuh atribut terstruktur (`Term`, `Culture`, `Semantic Domain`, `Word Class`, `Definition`, `Variants`, `Examples`) menjadi satu string masukan untuk model Transformer.
2. Pemuatan Model dan Batch Encoding (`app/services/semantic_service.py` & `app/db/embed.py`):
   - `SemanticService.get_model()`: *lazy loading* `SentenceTransformer("BAAI/bge-m3")` dengan deteksi perangkat (`cuda` / `cpu`) dan *fallback* cache lokal (`local_files_only=True`).
   - `SemanticService.generate_embeddings(db, force)`: pengambilan record `Lexicon`, inferensi per batch (`batch_size = 16`, `normalize_embeddings=True`), serta penyimpanan vektor 1024 dimensi ke kolom `embedding` PostgreSQL.
   - Skrip CLI `app/db/embed.py` (`main`) untuk mengeksekusi proses embedding secara standalone.
3. Pembangunan Indeks HNSW pada `pgvector`:
   - Eksekusi SQL DDL pada akhir `generate_embeddings`:
     `CREATE INDEX IF NOT EXISTS lexicon_embedding_hnsw_idx ON lexicons USING hnsw (embedding vector_cosine_ops);`
- Sertakan potongan kode (*code snippet*) dan penjelasan integrasinya dengan PostgreSQL + `pgvector`.
-->
