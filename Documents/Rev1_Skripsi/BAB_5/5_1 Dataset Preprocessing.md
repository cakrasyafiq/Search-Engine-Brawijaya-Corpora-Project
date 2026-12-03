## 5.1 Dataset Preprocessing

Tahap *dataset preprocessing* direalisasikan melalui tiga komponen utama, yaitu pendefinisian skema basis data relasional-vektor (`app/db/models.py` dan `app/db/session.py`), pemuatan korpus leksikon dari berkas CSV ke PostgreSQL (`app/db/seed.py`), serta pembacaan dan pemisahan terstratifikasi dataset evaluasi (`evaluation/dataset.py`).

### 5.1.1 Definisi Skema Basis Data

Model data leksikon didefinisikan menggunakan *Object-Relational Mapping* (ORM) SQLAlchemy pada kelas `Lexicon` di `app/db/models.py` yang memetakan entitas ke tabel `lexicons` di PostgreSQL 16. Selain menyimpan atribut metadata kebahasaan dan budaya (`term`, `code`, `culture`, `sub_culture`, `word_class`, `language`, `dialect`, `semantic_domain`, `usage_context`, `register`, `phonetic`, `definition`, `etymology`, `variants`, `examples`, `categories`, serta jumlah aset multimodal), tabel ini memiliki kolom vektor `embedding` bertipe `Vector(1024)` dari pustaka `pgvector.sqlalchemy` untuk menyimpan representasi padat hasil model `BAAI/bge-m3` (Pan et al., 2023; Liu et al., 2026).

```python
# app/db/models.py
class Lexicon(Base):
    __tablename__ = "lexicons"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    term = Column(String(255), nullable=False, index=True)
    code = Column(String(100), nullable=True, index=True)
    culture = Column(String(100), nullable=True, index=True)
    word_class = Column(String(100), nullable=True, index=True)
    semantic_domain = Column(String(150), nullable=True, index=True)
    usage_context = Column(String(150), nullable=True)
    definition = Column(Text, nullable=True)
    etymology = Column(Text, nullable=True)
    variants = Column(Text, nullable=True)
    examples = Column(Text, nullable=True)
    categories = Column(String(255), nullable=True)
    # Vektor padat 1024 dimensi untuk BAAI/bge-m3
    embedding = Column(Vector(settings.EMBEDDING_DIMENSION), nullable=True)
```

Sebelum proses pengisian data dijalankan, fungsi `init_db_extensions()` pada `app/db/session.py` mengeksekusi perintah SQL `CREATE EXTENSION IF NOT EXISTS vector;` dan memastikan kolom `embedding vector(1024)` tersedia pada tabel `lexicons`.

### 5.1.2 Implementasi *Database Seeding*

Proses pembacaan dan pemuatan **169 entri** dari berkas `Dataset/Lexicon/Lexicon.csv` ke PostgreSQL diimplementasikan pada `app/db/seed.py`. Berkas dibaca menggunakan `csv.DictReader` dengan pengodean `utf-8-sig` agar karakter *byte order mark* maupun karakter beraksen (diakritik) terbaca utuh. Nilai numerik aset multimodal dikonversi melalui fungsi bantu `parse_int_safe`, sedangkan kolom stempel waktu (`Verified at`, `Created`, `Updated`) diparsing oleh `parse_datetime_safe` dengan dukungan tiga format tanggal (`%Y-%m-%d %H:%M:%S`, `%Y-%m-%dT%H:%M:%S`, dan `%Y-%m-%d`).

```python
# app/db/seed.py
def seed_database(csv_path: Optional[str] = None, truncate: bool = False) -> int:
    target_path = Path(csv_path or settings.LEXICON_CSV_PATH)
    init_db_extensions()
    Base.metadata.create_all(bind=engine)

    session = SessionLocal()
    try:
        if truncate:
            session.query(Lexicon).delete()
            session.commit()

        existing_terms = (
            set(row[0] for row in session.query(Lexicon.term).all())
            if not truncate and session.query(Lexicon).count() > 0
            else set()
        )

        records_to_insert = []
        with open(target_path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                term = row.get("Term", "").strip()
                if not term or term in existing_terms:
                    continue
                lex = Lexicon(
                    term=term,
                    culture=row.get("Culture", "").strip() or None,
                    semantic_domain=row.get("Semantic domain", "").strip() or None,
                    usage_context=row.get("Usage context", "").strip() or None,
                    definition=row.get("Definition", "").strip() or None,
                    variants=row.get("Variants", "").strip() or None,
                    examples=row.get("Examples", "").strip() or None,
                    categories=row.get("Categories", "").strip() or None,
                    images_count=parse_int_safe(row.get("Images")),
                    created_at=parse_datetime_safe(row.get("Created")),
                )
                records_to_insert.append(lex)
                existing_terms.add(term)

        if records_to_insert:
            session.bulk_save_objects(records_to_insert)
            session.commit()
        return len(records_to_insert)
    finally:
        session.close()
```

Penggunaan himpunan `existing_terms` mencegah duplikasi apabila proses *seeding* dijalankan ulang tanpa opsi `--truncate`, sementara `session.bulk_save_objects()` menyisipkan seluruh 169 baris secara efisien dalam satu transaksi basis data.

### 5.1.3 Pemuatan dan Pemisahan Terstratifikasi Dataset Evaluasi

Pengelolaan dataset evaluasi diimplementasikan pada `evaluation/dataset.py` melalui tiga struktur data utama: `TargetDocument` (menyimpan pasangan istilah target, definisi, label relevansi `1` atau `2`, dan rasional), `EvaluationQuery` (mengelompokkan seluruh dokumen target berdasarkan `Query_id`), serta `EvaluationDataset`.

Fungsi `load_and_split_dataset` membaca berkas `Dataset/Evaluation/eval_v2/Evaluation_v2.csv` (**75 kueri unik**, **250 pasangan relevansi**), mengelompokkan kueri berdasarkan `Query_type` (*Exact term*, *Conceptual*, dan *Mixed*), lalu melakukan pengacakan deterministik (`random.Random(42)`) dan pemecahan dengan proporsi **20:80** (`test_ratio = 0.80`) pada masing-masing kategori.

```python
# evaluation/dataset.py
def load_and_split_dataset(
    source_csv: str | Path,
    val_output_csv: Optional[str | Path] = None,
    test_output_csv: Optional[str | Path] = None,
    test_ratio: float = 0.80,
    random_state: int = 42,
    force_resplit: bool = False,
) -> Tuple[EvaluationDataset, EvaluationDataset]:
    ...
    full_dataset = EvaluationDataset.from_csv(source_path)
    by_type: Dict[str, List[EvaluationQuery]] = defaultdict(list)
    for q in full_dataset.queries:
        by_type[q.query_type].append(q)

    rng = random.Random(random_state)
    val_queries, test_queries = [], []

    for qtype in sorted(by_type.keys()):
        group = list(by_type[qtype])
        rng.shuffle(group)
        n_test = round(len(group) * test_ratio)
        n_test = max(1, min(len(group) - 1, n_test)) if len(group) > 1 else len(group)
        test_queries.extend(group[:n_test])
        val_queries.extend(group[n_test:])

    val_queries.sort(key=lambda q: q.query_id)
    test_queries.sort(key=lambda q: q.query_id)
    return EvaluationDataset(val_queries), EvaluationDataset(test_queries)
```

Karena pengelompokan dilakukan pada level `Query_id`, seluruh pasangan penilaian relevansi milik satu kueri tetap berada di himpunan yang sama—menghasilkan `validation_set.csv` (**15 kueri**: 5 *Exact term*, 5 *Conceptual*, 5 *Mixed*) dan `test_set.csv` (**60 kueri**: 20 *Exact term*, 20 *Conceptual*, 20 *Mixed*) tanpa kebocoran data validasi.
