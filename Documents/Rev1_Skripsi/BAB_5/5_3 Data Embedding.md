## 5.3 Data Embedding

Tahap *data embedding* bertugas mengonversi setiap entri leksikon budaya pada tabel `lexicons` menjadi representasi vektor padat berdimensi $1024$ menggunakan model `BAAI/bge-m3` secara *zero-shot* (Chen et al., 2024), menyimpannya ke kolom tipe `vector(1024)` pada PostgreSQL, serta membangun struktur indeks graf HNSW (Malkov & Yashunin, 2020; Pan et al., 2023). Seluruh logika tersebut diimplementasikan pada `app/services/semantic_service.py` dan dipicu melalui skrip CLI `app/db/embed.py`.

### 5.3.1 Pemformatan Teks Leksikon Terstruktur

Sebelum teks disandikan oleh model *Transformer*, fungsi `prepare_lexicon_text(lex)` pada `app/services/semantic_service.py` menyusun **tujuh atribut utama** entri leksikon menjadi satu rangkaian teks deskriptif dengan penanda label per baris (`Term`, `Culture`, `Semantic Domain`, `Word Class`, `Definition`, `Variants`, dan `Examples`). Penyusunan label eksplisit ini membantu *self-attention* pada model `BAAI/bge-m3` membedakan peran istilah kepala, konteks budaya, domain semantik, kelas kata, serta makna definisinya, sekaligus melewati atribut yang bernilai kosong.

```python
# app/services/semantic_service.py
def prepare_lexicon_text(lex: Lexicon) -> str:
    """Format lexicon fields into a descriptive text representation for BAAI/bge-m3."""
    parts = [
        f"Term: {lex.term}",
        f"Culture: {lex.culture}" if lex.culture else "",
        f"Semantic Domain: {lex.semantic_domain}" if lex.semantic_domain else "",
        f"Word Class: {lex.word_class}" if lex.word_class else "",
        f"Definition: {lex.definition}" if lex.definition else "",
        f"Variants: {lex.variants}" if lex.variants else "",
        f"Examples: {lex.examples}" if lex.examples else "",
    ]
    return "\n".join(p for p in parts if p)
```

### 5.3.2 Pemuatan Model dan *Batch Encoding*

Model *embedding* dimuat secara *lazy* pada pemanggilan pertama metode `SemanticService.get_model()`. Implementasi mendeteksi ketersediaan akselerasi GPU melalui `torch.cuda.is_available()` untuk memilih perangkat `"cuda"` atau `"cpu"`, lalu memprioritaskan pemuatan bobot dari *cache* lokal (`local_files_only=True`) sebelum mengunduh dari repositori Hugging Face apabila *cache* belum tersedia.

Selanjutnya, metode `generate_embeddings(db, force=False)` mengambil seluruh entri `Lexicon` yang belum memiliki vektor (atau seluruh 169 entri apabila `force=True`), memformat teksnya dengan `prepare_lexicon_text`, lalu mengeksekusi inferensi secara berkelompok (*batch*) dengan ukuran `batch_size = 16` (**11 *batch*** untuk 169 dokumen) dan mengaktifkan normalisasi L2 (`normalize_embeddings=True`). Setiap vektor berdimensi $1024$ langsung disimpan ke atribut `rec.embedding` dan di-*commit* ke PostgreSQL per *batch*.

```python
# app/services/semantic_service.py
class SemanticService:
    def __init__(self):
        self._model = None

    def get_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            import torch

            device = "cuda" if torch.cuda.is_available() else "cpu"
            try:
                self._model = SentenceTransformer(
                    settings.EMBEDDING_MODEL_NAME,
                    device=device,
                    local_files_only=True,
                )
            except Exception:
                self._model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME, device=device)
        return self._model

    def generate_embeddings(self, db: Session, force: bool = False) -> Tuple[int, int, float]:
        start_time = time.perf_counter()
        query = db.query(Lexicon)
        if not force:
            query = query.filter(Lexicon.embedding.is_(None))

        records_to_encode = query.all()
        if not records_to_encode:
            total_with_emb = db.query(Lexicon).filter(Lexicon.embedding.isnot(None)).count()
            return 0, total_with_emb, (time.perf_counter() - start_time) * 1000.0

        model = self.get_model()
        texts = [prepare_lexicon_text(rec) for rec in records_to_encode]
        batch_size = settings.EMBEDDING_BATCH_SIZE

        for i in range(0, len(records_to_encode), batch_size):
            batch_texts = texts[i : i + batch_size]
            batch_recs = records_to_encode[i : i + batch_size]
            vectors = model.encode(
                batch_texts,
                batch_size=batch_size,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
            for rec, vec in zip(batch_recs, vectors):
                rec.embedding = vec.tolist() if hasattr(vec, "tolist") else list(vec)
            db.commit()
```

### 5.3.3 Pembuatan Indeks HNSW pada `pgvector` dan Skrip CLI

Setelah seluruh vektor 1024 dimensi berhasil disimpan ke dalam tabel `lexicons`, metode `generate_embeddings` memeriksa apakah basis data yang digunakan adalah PostgreSQL. Jika benar, sistem akan menjalankan perintah SQL untuk membuat indeks HNSW bernama `lexicon_embedding_hnsw_idx` menggunakan metode pengukuran kemiripan `vector_cosine_ops` (Liu et al., 2026). Indeks ini berfungsi agar proses pencarian data yang paling mirip nantinya dapat berjalan jauh lebih cepat tanpa harus membandingkan satu per satu seluruh baris data.

```python
# app/services/semantic_service.py (lanjutan generate_embeddings)
        is_postgres = db.bind is not None and db.bind.dialect.name == "postgresql"
        if is_postgres:
            db.execute(
                text(
                    "CREATE INDEX IF NOT EXISTS lexicon_embedding_hnsw_idx "
                    "ON lexicons USING hnsw (embedding vector_cosine_ops);"
                )
            )
            db.commit()

        total_with_emb = db.query(Lexicon).filter(Lexicon.embedding.isnot(None)).count()
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        return len(records_to_encode), total_with_emb, elapsed_ms
```

Agar proses *data embedding* ini dapat dijalankan secara terpisah melalui terminal (*command line*), disediakan skrip `app/db/embed.py`. Skrip ini bertugas memastikan ekstensi `pgvector` sudah aktif, membuka koneksi basis data melalui `SessionLocal`, lalu menjalankan fungsi `semantic_service.generate_embeddings(session, force=force_flag)`. Pengguna juga dapat menambahkan opsi `--force` saat menjalankan perintah apabila ingin menghitung dan menyimpan ulang vektor untuk seluruh data yang sudah ada.
