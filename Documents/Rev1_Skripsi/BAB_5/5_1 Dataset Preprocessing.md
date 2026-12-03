## 5.1 Dataset Preprocessing

<!-- Kerangka Subbab 5.1:
Jelaskan implementasi kode untuk menyiapkan data korpus leksikon dan dataset evaluasi ke dalam lingkungan uji:
1. Definisi Skema Basis Data (`app/db/models.py`):
   - Model ORM SQLAlchemy `Lexicon` pada tabel `lexicons`.
   - Atribut tekstual (`term`, `culture`, `semantic_domain`, `word_class`, `definition`, `variants`, `examples`, `categories`, `usage_context`, dll.) dan kolom vektor `embedding = Column(Vector(settings.EMBEDDING_DIMENSION), nullable=True)` berdimensi 1024.
2. Implementasi Database Seeding (`app/db/seed.py`):
   - Fungsi `seed_database(csv_path, truncate)`: membaca `Dataset/Lexicon/Lexicon.csv` menggunakan `csv.DictReader` (`encoding="utf-8-sig"`), memvalidasi `term`, mencegah duplikasi, serta melakukan *bulk insert* 169 entri ke PostgreSQL.
   - Fungsi bantu `parse_int_safe` dan `parse_datetime_safe`.
3. Implementasi Pemuatan dan Pemisahan Dataset Evaluasi (`evaluation/dataset.py`):
   - Struktur data `TargetDocument`, `EvaluationQuery`, dan `EvaluationDataset`.
   - Fungsi `load_and_split_dataset` untuk membaca `Dataset/Evaluation/eval_v2/Evaluation_v2.csv` (75 kueri unik, 250 pasangan relevansi) dan membaginya secara terstratifikasi berdasarkan `Query_id` (`seed = 42`, `test_ratio = 0.80`) menjadi `validation_set.csv` (15 kueri) dan `test_set.csv` (60 kueri).
- Sertakan potongan kode (*code snippet*) relevan dan penjelasan alur eksekusinya.
-->
