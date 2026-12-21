## 5.3 Data Embedding

Tahap *data embedding* bertugas mengonversi setiap entri leksikon budaya pada tabel `lexicons` menjadi representasi vektor padat berdimensi 1024 menggunakan model BGE-M3. Hasil *embedding* kemudian disimpan ke kolom tipe `vector(1024)` pada PostgreSQL. Terakhir, dibangun indeks graf HNSW untuk memudahkan perhitungan jarak antara vektor kueri dan vektor di basis data. Seluruh logika tersebut diimplementasikan pada `semantic_service.py` dan `embed.py`.

### 5.3.1 Format Teks

Sebelum teks disandikan oleh model *Transformer*, fungsi `prepare_lexicon_text(lex)` pada `semantic_service.py` menyusun tujuh atribut utama data leksikon menjadi satu rangkaian teks deskriptif dengan penanda label per baris. Penyusunan label ini membantu *self-attention* pada model `BAAI/bge-m3` membedakan peran istilah kepala, konteks budaya, domain semantik, kelas kata, serta makna definisinya.

```python
# semantic_service.py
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

### 5.3.2 Pemuatan Model dan Batch Encoding

Model *embedding* dimuat pada pemanggilan pertama metode `SemanticService.get_model()`. Implementasi mendeteksi ketersediaan akselerasi GPU melalui `torch.cuda.is_available()` untuk memilih perangkat `"cuda"` atau `"cpu"`. Untuk pemuatan bobot model, sistem akan memprioritaskan pemuatan bobot dari *cache* lokal. Apabila tidak ditemukan, sistem mengunduh dari repositori Hugging Face.

Selanjutnya, metode `generate_embeddings(db, force=False)` mengambil seluruh data `Lexicon` yang belum memiliki vektor, memformat teksnya dengan `prepare_lexicon_text`, lalu mengeksekusi *embedding* secara berkelompok (*batch*) dengan ukuran `batch_size = 16` dan mengaktifkan normalisasi L2. Setiap vektor berdimensi 1024 langsung disimpan ke atribut `rec.embedding` dan dikirim ke PostgreSQL per *batch*.

```python
# semantic_service.py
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

### 5.3.3 Pembangunan Indeks HNSW

Setelah seluruh vektor 1024 dimensi berhasil disimpan ke dalam tabel `lexicons`, sistem akan menjalankan perintah SQL untuk membuat indeks HNSW bernama `lexicon_embedding_hnsw_idx` menggunakan metode pengukuran kemiripan `vector_cosine_ops`. Indeks ini berfungsi agar proses pencarian data yang paling mirip nantinya dapat berjalan lebih cepat tanpa harus membandingkan satu per satu seluruh baris data.

```python
# semantic_service.py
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
