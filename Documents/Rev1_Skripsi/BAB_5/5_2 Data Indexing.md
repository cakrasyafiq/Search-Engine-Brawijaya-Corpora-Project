## 5.2 Data Indexing

Tahap *data indexing* membangun struktur indeks leksikal berbasis *in-memory inverted index* untuk algoritma Okapi BM25. Implementasinya mencakup konfigurasi *hyperparameter* global (`app/config.py`), modul normalisasi dan tokenisasi (`app/search/tokenizer.py`), konstruksi indeks dan persistensi (`app/search/bm25_index.py`), serta orkestrasi layanan pengindeksan (`app/services/search_service.py`).

### 5.2.1 Konfigurasi Parameter Sistem

Seluruh parameter dasar pengindeksan BM25 maupun *embedding* dikelola secara terpusat menggunakan `pydantic_settings.BaseSettings` pada `app/config.py` guna menjamin konsistensi parameter antara fase pengindeksan dan fase pengujian.

```python
# app/config.py
class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+pg8000://postgres:postgres@localhost:5432/lexicon_db"

    # BM25 Hyperparameters
    BM25_K1: float = 1.5
    BM25_B: float = 0.75
    INDEX_CACHE_PATH: str = "bm25_index.pkl"

    # Semantic Vector Search Settings (BAAI/bge-m3)
    EMBEDDING_MODEL_NAME: str = "BAAI/bge-m3"
    EMBEDDING_DIMENSION: int = 1024
    EMBEDDING_BATCH_SIZE: int = 16
```

### 5.2.2 Normalisasi Teks dan Tokenisasi

Modul `app/search/tokenizer.py` memproses teks masukan sebelum dimasukkan ke *inverted index* maupun saat kueri dieksekusi. Fungsi `strip_accents` melakukan dekomposisi Unicode `NFKD` dan menyaring karakter penggabung (*combining marks*) agar aksen seperti `è` pada `Prapèn` dan `Borèh` menjadi `e`. Selanjutnya, `normalize_text` mengubah teks ke huruf kecil dan memangkas spasi tepi, lalu `tokenize` mengekstrak token menggunakan pola `WORD_REGEX` serta mengekspansi kata majemuk berpenghubung ketika `expand_compounds=True`.

```python
# app/search/tokenizer.py
WORD_REGEX = re.compile(r"[\w]+(?:-[\w]+)*", re.UNICODE)

def strip_accents(text: str) -> str:
    nfkd_form = unicodedata.normalize("NFKD", text)
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)])

def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = strip_accents(text)
    return text.lower().strip()

def tokenize(text: str, expand_compounds: bool = True) -> List[str]:
    if not text:
        return []
    norm = normalize_text(text)
    raw_tokens = WORD_REGEX.findall(norm)

    tokens: List[str] = []
    for token in raw_tokens:
        token = token.strip("-_")
        if not token:
            continue
        tokens.append(token)
        if expand_compounds and "-" in token:
            subparts = [p for p in token.split("-") if p]
            tokens.extend(subparts)
    return tokens
```

### 5.2.3 Konstruksi *In-Memory Inverted Index* dan Persistensi Cache

Struktur data indeks leksikal didefinisikan dalam `app/search/bm25_index.py` melalui *dataclass* `DocumentRecord`, `SearchResult`, serta kelas `BM25InvertedIndex`. Kelas ini menyimpan kamus pembobotan *multi-field* `FIELD_WEIGHTS` untuk delapan atribut tekstual sambil mengecualikan atribut `etymology` guna menghindari derau lintas bahasa kamus historis. Metode `build_index(records)` mengakumulasikan frekuensi term terbobot, panjang efektif dokumen (`doc_lengths`), panjang rata-rata korpus (`avgdl`), daftar *postings*, serta nilai IDF Robertson–Spärck Jones dengan *Okapi smoothing* (Robertson & Zaragoza, 2009).

```python
# app/search/bm25_index.py
class BM25InvertedIndex:
    FIELD_WEIGHTS = {
        "term": 3.0,
        "variants": 2.2,
        "semantic_domain": 1.5,
        "culture": 1.3,
        "usage_context": 1.3,
        "definition": 1.0,
        "examples": 1.0,
        "categories": 1.2,
    }

    def build_index(self, records: List[DocumentRecord]) -> None:
        self.documents.clear()
        self.postings.clear()
        self.doc_lengths.clear()
        self.idf.clear()
        self.total_docs = len(records)
        total_length = 0.0

        for rec in records:
            self.documents[rec.id] = rec
            doc_tf: Dict[str, float] = {}
            doc_len = 0.0
            field_values = {
                "term": rec.term or "",
                "variants": rec.variants or "",
                "semantic_domain": rec.semantic_domain or "",
                "culture": rec.culture or "",
                "usage_context": rec.usage_context or "",
                "definition": rec.definition or "",
                "examples": rec.examples or "",
                "categories": rec.categories or "",
            }
            for field_name, weight in self.FIELD_WEIGHTS.items():
                content = field_values.get(field_name, "")
                if not content:
                    continue
                for t in tokenize(content):
                    doc_tf[t] = doc_tf.get(t, 0.0) + weight
                    doc_len += weight

            self.doc_lengths[rec.id] = max(doc_len, 1.0)
            total_length += self.doc_lengths[rec.id]
            for token, tf in doc_tf.items():
                self.postings.setdefault(token, {})[rec.id] = tf

        self.avgdl = total_length / self.total_docs if self.total_docs > 0 else 0.0
        for token, post in self.postings.items():
            df = len(post)
            self.idf[token] = math.log(1.0 + (self.total_docs - df + 0.5) / (df + 0.5))
```

Setelah konstruksi indeks selesai, metode `save_to_file` menyimpan seluruh kamus indeks (`k1`, `b`, `documents`, `postings`, `doc_lengths`, `idf`, `avgdl`, dan `total_docs`) ke berkas biner `bm25_index.pkl` menggunakan protokol tertinggi `pickle`, dan dapat dimuat kembali secara instan oleh `load_from_file`.

### 5.2.4 Layanan Pengindeksan (`SearchService`)

Layanan `SearchService` pada `app/services/search_service.py` membungkus siklus hidup indeks BM25 di memori. Ketika `initialize(db, force_rebuild=False)` dipanggil saat aplikasi atau skrip evaluasi dimulai, sistem memeriksa apakah berkas `bm25_index.pkl` sudah tersedia dan memiliki jumlah dokumen (`loaded_index.total_docs`) yang sama dengan jumlah baris tabel `lexicons` di PostgreSQL. Apabila sinkron, indeks langsung dimuat dari *cache*; jika tidak, metode `reindex(db)` dijalankan untuk mengambil ulang 169 rekaman melalui `model_to_document_record`, membangun ulang indeks, serta menyimpan ulang berkas `bm25_index.pkl`.

```python
# app/services/search_service.py
class SearchService:
    def __init__(self):
        self.index = BM25InvertedIndex(k1=settings.BM25_K1, b=settings.BM25_B)
        self.is_ready = False

    def initialize(self, db: Session, force_rebuild: bool = False) -> None:
        cache_path = Path(settings.INDEX_CACHE_PATH)
        db_count = db.query(Lexicon).count()

        if not force_rebuild and cache_path.exists():
            try:
                loaded_index = BM25InvertedIndex.load_from_file(str(cache_path))
                if loaded_index.total_docs == db_count:
                    self.index = loaded_index
                    self.is_ready = True
                    return
            except Exception as e:
                logger.warning(f"Could not load index cache: {e}. Rebuilding...")

        self.reindex(db)
```
