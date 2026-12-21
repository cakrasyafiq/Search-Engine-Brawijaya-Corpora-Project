## 5.4 Pengujian Sistem

Tahap pengujian sistem mencakup pembuatan layanan pencarian untuk tiga metode IR, pencarian nilai bobot $\alpha$ terbaik melalui *grid search*, dan pelaksanaan pengujian sistem.

### 5.4.1 Implementasi Layanan Penelusuran BM25

Layanan pencarian BM25 diimplementasikan pada metode `BM25InvertedIndex.search` di `bm25_index.py`. Saat pengguna memasukkan kata kunci pencarian, teks kueri dipecah menjadi token menggunakan `tokenize(query)` dan diambil kata yang unik saja. Untuk setiap kata yang ditemukan di dalam indeks, sistem menghitung skor Okapi BM25 pada setiap dokumen yang cocok. Setelah itu, sistem memberi nilai tambah jika judul istilah dokumen persis sama dengan kueri ($\times 1{,}4$ jika `normalize_text(doc.term) == normalized_q`) atau mengandung kueri tersebut ($\times 1{,}15$). Terakhir, hasil diurutkan dari skor tertinggi ke terendah dan diambil sebanyak `top_k` dokumen teratas.

```python
# bm25_index.py
class SearchService:
    def __init__(self):
        self.index = BM25InvertedIndex(k1=settings.BM25_K1, b=settings.BM25_B)
        self.is_ready = False

    def initialize(self, db: Session, force_rebuild: bool = False) -> None:
        """
        Load index from disk cache if present and valid; otherwise,
        query PostgreSQL and build/cache the BM25 inverted index.
        """
        cache_path = Path(settings.INDEX_CACHE_PATH)
        db_count = db.query(Lexicon).count()

        if not force_rebuild and cache_path.exists():
            try:
                loaded_index = BM25InvertedIndex.load_from_file(str(cache_path))
                if loaded_index.total_docs == db_count:
                    self.index = loaded_index
                    self.is_ready = True
                    logger.info(
                        f"BM25 Inverted Index loaded from cache with {self.index.total_docs} documents."
                    )
                    return
                else:
                    logger.info(
                        f"Cached index count ({loaded_index.total_docs}) differs from DB count ({db_count}). Rebuilding..."
                    )
            except Exception as e:
                logger.warning(f"Could not load index cache: {e}. Rebuilding...")

        # Rebuild from database
        self.reindex(db)

    def reindex(self, db: Session) -> Tuple[int, float]:
        """
        Fetch all records from PostgreSQL, build the BM25 index,
        and persist to disk. Returns (indexed_count, execution_time_ms).
        """
        start_time = time.perf_counter()
        records = db.query(Lexicon).all()
        doc_records = [model_to_document_record(rec) for rec in records]

        new_index = BM25InvertedIndex(k1=settings.BM25_K1, b=settings.BM25_B)
        new_index.build_index(doc_records)

        # Atomic switch
        self.index = new_index
        self.is_ready = True

        # Save to cache
        try:
            self.index.save_to_file(settings.INDEX_CACHE_PATH)
        except Exception as e:
            logger.warning(f"Failed to persist index to cache: {e}")

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        logger.info(
            f"Successfully built BM25 index for {len(doc_records)} documents in {elapsed_ms:.2f}ms"
        )
        return len(doc_records), elapsed_ms

    def search(
        self,
        query: str,
        top_k: int = 10,
        min_score: float = 0.0,
        culture: Optional[str] = None,
        semantic_domain: Optional[str] = None,
        word_class: Optional[str] = None,
    ) -> List[SearchResult]:
        """Query the in-memory BM25 index."""
        return self.index.search(
            query=query,
            top_k=top_k,
            min_score=min_score,
            culture=culture,
            semantic_domain=semantic_domain,
            word_class=word_class,
        )
```

### 5.4.2 Implementasi Layanan Penelusuran Semantic Search

Layanan *semantic search* dengan model BGE-M3 diimplementasikan pada `SemanticService.search` di `semantic_service.py`. Teks kueri dari pengguna diubah terlebih dahulu menjadi vektor 1024 dimensi. Vektor kueri tersebut kemudian dibandingkan langsung dengan vektor data di PostgreSQL melalui `search_by_vector` menggunakan operator jarak kosinus dari `pgvector`. Hasil pencarian diurutkan dari jarak yang paling kecil atau paling mirip dan dibatasi sebanyak `top_k`.

```python
# semantic_service.py
def search_by_vector(
    self,
    db: Session,
    query_vector: List[float],
    top_k: int = 10,
    min_similarity: float = 0.0,
    culture: Optional[str] = None,
    semantic_domain: Optional[str] = None,
    word_class: Optional[str] = None,
) -> List[Tuple[Lexicon, float]]:
    is_postgres = db.bind is not None and db.bind.dialect.name == "postgresql"
    if is_postgres:
        vec_str = "[" + ",".join(str(f) for f in query_vector) + "]"

        sql_parts = [
            "SELECT id, (1.0 - (embedding <=> CAST(:query_vec AS vector))) AS similarity",
            "FROM lexicons",
            "WHERE embedding IS NOT NULL",
        ]
        params: dict[str, Any] = {
            "query_vec": vec_str,
            "top_k": top_k,
            "min_sim": min_similarity,
        }

        if culture:
            sql_parts.append("AND LOWER(culture) LIKE :culture")
            params["culture"] = f"%{culture.lower()}%"
        if semantic_domain:
            sql_parts.append("AND LOWER(semantic_domain) LIKE :domain")
            params["domain"] = f"%{semantic_domain.lower()}%"
        if word_class:
            sql_parts.append("AND LOWER(word_class) LIKE :word_class")
            params["word_class"] = f"%{word_class.lower()}%"

        sql_parts.append("AND (1.0 - (embedding <=> CAST(:query_vec AS vector))) >= :min_sim")
        sql_parts.append("ORDER BY embedding <=> CAST(:query_vec AS vector) ASC")
        sql_parts.append("LIMIT :top_k")

        raw_sql = " ".join(sql_parts)
        rows = db.execute(text(raw_sql), params).fetchall()
        if not rows:
            return []

        matched_ids = [r[0] for r in rows]
        id_to_sim = {r[0]: float(r[1]) for r in rows}

        lexicons = db.query(Lexicon).filter(Lexicon.id.in_(matched_ids)).all()
        id_to_lex = {l.id: l for l in lexicons}

        results = []
        for item_id in matched_ids:
            if item_id in id_to_lex:
                results.append((id_to_lex[item_id], round(id_to_sim[item_id], 4)))
        return results

    else:
        lexicons = db.query(Lexicon).filter(Lexicon.embedding.isnot(None)).all()
        candidates = []

        for lex in lexicons:
            if culture and (not lex.culture or culture.lower() not in lex.culture.lower()):
                continue
            if semantic_domain and (not lex.semantic_domain or semantic_domain.lower() not in lex.semantic_domain.lower()):
                continue
            if word_class and (not lex.word_class or word_class.lower() not in lex.word_class.lower()):
                continue

            emb = lex.embedding
            if not emb:
                continue
            if isinstance(emb, str):
                emb = [float(x) for x in emb.strip("[]").split(",") if x.strip()]

            sim = sum(a * b for a, b in zip(query_vector, emb))
            if sim >= min_similarity:
                candidates.append((lex, round(float(sim), 4)))

        candidates.sort(key=lambda x: x[1], reverse=True)
        return candidates[:top_k]
```

### 5.4.3 Implementasi Layanan Penelusuran Hybrid Retrieval

Layanan *hybrid retrieval* diimplementasikan di `hybrid_service.py`. Karena skor dari BM25 dan BGE-M3 memiliki skala angka yang berbeda, fungsi `min_max_normalize(scores)` digunakan untuk menyamakan skala skor keduanya ke rentang 0 sampai 1. Selanjutnya, metode `HybridService.search` mengambil daftar kandidat dari masing-masing dengan jumlah masing-masing maksimum 50 dokumen. Skor dari kedua metode tersebut dinormalisasi untuk setiap kueri, lalu digabungkan menjadi satu daftar kandidat menggunakan bobot $\alpha$.

```python
# HybridService.search()
def search(
    self,
    db: Session,
    query: str,
    top_k: int = 10,
    alpha: Optional[float] = None,
    dense_weight: float = 0.5,
    sparse_weight: float = 0.5,
    min_score: float = 0.0,
    culture: Optional[str] = None,
    semantic_domain: Optional[str] = None,
    word_class: Optional[str] = None,
) -> Tuple[List[HybridLexiconCandidate], float, float]:
    if alpha is not None:
        w_dense = max(0.0, min(1.0, float(alpha)))
        w_sparse = round(1.0 - w_dense, 6)
    else:
        total_weight = dense_weight + sparse_weight
        if total_weight > 0:
            w_dense = round(dense_weight / total_weight, 6)
            w_sparse = round(sparse_weight / total_weight, 6)
        else:
            w_dense = 0.5
            w_sparse = 0.5

    candidate_pool = max(top_k * 3, 50)

    bm25_results = search_service.search(
        query=query,
        top_k=candidate_pool,
        min_score=0.0,
        culture=culture,
        semantic_domain=semantic_domain,
        word_class=word_class,
    )
    bm25_scores: Dict[int, float] = {r.document.id: float(r.score) for r in bm25_results}
    bm25_matched: Dict[int, List[str]] = {r.document.id: r.matched_terms for r in bm25_results}
    bm25_docs: Dict[int, DocumentRecord] = {r.document.id: r.document for r in bm25_results}

    dense_scores: Dict[int, float] = {}
    dense_models: Dict[int, Lexicon] = {}
    try:
        semantic_results = semantic_service.search(
            db=db,
            query=query,
            top_k=candidate_pool,
            min_similarity=0.0,
            culture=culture,
            semantic_domain=semantic_domain,
            word_class=word_class,
        )
        for lex, sim_score in semantic_results:
            dense_scores[lex.id] = float(sim_score)
            dense_models[lex.id] = lex
    except Exception as e:
        logger.warning(f"Dense search encountered an error during hybrid search: {e}")

    norm_bm25 = min_max_normalize(bm25_scores)
    norm_dense = min_max_normalize(dense_scores)

    all_ids = set(bm25_scores.keys()) | set(dense_scores.keys())
    if not all_ids:
        return [], w_dense, w_sparse

    fused_items: List[Tuple[int, float]] = []
    for doc_id in all_ids:
        s_bm25_norm = norm_bm25.get(doc_id, 0.0)
        s_dense_norm = norm_dense.get(doc_id, 0.0)
        hybrid_score = round((w_sparse * s_bm25_norm) + (w_dense * s_dense_norm), 6)

        if hybrid_score >= min_score:
            fused_items.append((doc_id, hybrid_score))

    fused_items.sort(key=lambda x: x[1], reverse=True)
    top_items = fused_items[:top_k]

    candidates: List[HybridLexiconCandidate] = []
    for doc_id, h_score in top_items:
        doc_obj = self._extract_candidate_data(doc_id, bm25_docs, dense_models, db)
        if not doc_obj:
            continue

        candidate = HybridLexiconCandidate(
            id=doc_id,
            term=getattr(doc_obj, "term", ""),
            code=getattr(doc_obj, "code", None),
            culture=getattr(doc_obj, "culture", None),
            sub_culture=getattr(doc_obj, "sub_culture", None),
            word_class=getattr(doc_obj, "word_class", None),
            language=getattr(doc_obj, "language", None),
            dialect=getattr(doc_obj, "dialect", None),
            semantic_domain=getattr(doc_obj, "semantic_domain", None),
            usage_context=getattr(doc_obj, "usage_context", None),
            register=getattr(doc_obj, "register", None),
            phonetic=getattr(doc_obj, "phonetic", None),
            definition=getattr(doc_obj, "definition", None),
            variants=getattr(doc_obj, "variants", None),
            examples=getattr(doc_obj, "examples", None),
            categories=getattr(doc_obj, "categories", None),
            hybrid_score=round(h_score, 4),
            bm25_score=round(bm25_scores.get(doc_id, 0.0), 4),
            normalized_bm25_score=round(norm_bm25.get(doc_id, 0.0), 4),
            similarity_score=round(dense_scores.get(doc_id, 0.0), 4),
            normalized_similarity_score=round(norm_dense.get(doc_id, 0.0), 4),
            matched_terms=bm25_matched.get(doc_id, []),
        )
        candidates.append(candidate)

    return candidates, w_dense, w_sparse
```

### 5.4.4 Implementasi Grid Search Parameter $\alpha$

Pencarian nilai bobot $\alpha$ terbaik dilakukan oleh kelas `AlphaOptimizer` di `alpha_optimizer.py`. Agar proses pengujian pada 15 kueri di `validation_set.csv` lebih cepat dan tidak mengulang pencarian dari awal, metode `optimize` mengambil `candidate_pool = max(k * 3, 50)` kandidat beserta hasil normalisasi Min-Max cukup satu kali untuk setiap kueri. Setelah itu, sistem mencoba 21 nilai $\alpha$ dari `0.00` hingga `1.00` dengan selisih `alpha_step = 0.05`, lalu menilai hasilnya menggunakan metrik utama `NDCG@5`.

```python
# AlphaOptimizer.optimize()
def optimize(
    self,
    primary_metric: str = "ndcg",
    output_dir: Optional[str | Path] = None,
    filename_prefix: str = "alpha_tuning_results",
) -> Tuple[float, List[AlphaMetricRecord]]:
    logger.info(
        f"Starting Alpha Optimization ({self.sparse_mode}) on {len(self.val_dataset)} validation queries..."
    )

    query_candidates: Dict[str, Dict[str, Any]] = {}

    _ = semantic_service.get_model()
    if self.sparse_mode == "bge_sparse" and not bge_sparse_service.is_ready:
        bge_sparse_service.initialize(self.db)

    for q in self.val_dataset.queries:
        if self.sparse_mode == "bge_sparse":
            sparse_res = bge_sparse_service.search(
                query=q.query_text,
                top_k=self.candidate_pool,
                min_score=0.0,
                db=self.db,
            )
        else:
            sparse_res = search_service.search(
                query=q.query_text,
                top_k=self.candidate_pool,
                min_score=0.0,
            )
        bm25_scores = {r.document.id: float(r.score) for r in sparse_res}
        id_to_term = {r.document.id: r.document.term for r in sparse_res}

        dense_scores: Dict[int, float] = {}
        try:
            sem_res = semantic_service.search(
                db=self.db,
                query=q.query_text,
                top_k=self.candidate_pool,
                min_similarity=0.0,
            )
            for lex, sim in sem_res:
                dense_scores[lex.id] = float(sim)
                id_to_term[lex.id] = lex.term
        except Exception as e:
            logger.warning(f"Semantic search failed for query '{q.query_text}': {e}")

        norm_bm25 = min_max_normalize(bm25_scores)
        norm_dense = min_max_normalize(dense_scores)

        all_ids = set(bm25_scores.keys()) | set(dense_scores.keys())

        query_candidates[q.query_id] = {
            "query": q,
            "all_ids": all_ids,
            "norm_bm25": norm_bm25,
            "norm_dense": norm_dense,
            "id_to_term": id_to_term,
        }

    alphas = []
    curr = 0.0
    while curr <= 1.000001:
        alphas.append(round(curr, 4))
        curr += self.alpha_step

    records: List[AlphaMetricRecord] = []

    for alpha in alphas:
        w_dense = alpha
        w_sparse = round(1.0 - alpha, 4)

        overall_results: List[QueryEvaluationResult] = []
        conceptual_results: List[QueryEvaluationResult] = []
        exact_results: List[QueryEvaluationResult] = []
        hybrid_results: List[QueryEvaluationResult] = []

        for qid, data in query_candidates.items():
            q: EvaluationQuery = data["query"]
            all_ids = data["all_ids"]
            norm_bm25 = data["norm_bm25"]
            norm_dense = data["norm_dense"]
            id_to_term = data["id_to_term"]

            fused: List[Tuple[str, float]] = []
            for doc_id in all_ids:
                s_bm25 = norm_bm25.get(doc_id, 0.0)
                s_dense = norm_dense.get(doc_id, 0.0)
                score = (w_sparse * s_bm25) + (w_dense * s_dense)
                term = id_to_term.get(doc_id, "")
                if term:
                    fused.append((term, score))

            fused.sort(key=lambda x: x[1], reverse=True)
            retrieved_terms = [item[0] for item in fused[: self.k]]

            gt = q.ground_truth_labels
            p = precision_at_k(retrieved_terms, gt, k=self.k)
            r = recall_at_k(retrieved_terms, gt, k=self.k)
            rr = reciprocal_rank(retrieved_terms, gt, k=self.k)
            ndcg = ndcg_at_k(retrieved_terms, gt, k=self.k)

            q_res = QueryEvaluationResult(
                query_id=q.query_id,
                query_type=q.query_type,
                query_text=q.query_text,
                retrieved_terms=retrieved_terms,
                precision_at_k=round(p, 4),
                recall_at_k=round(r, 4),
                reciprocal_rank=round(rr, 4),
                ndcg_at_k=round(ndcg, 4),
                latency_ms=0.0,
                k=self.k,
            )

            overall_results.append(q_res)
            qt_low = q.query_type.lower()
            if qt_low == "conceptual":
                conceptual_results.append(q_res)
            elif qt_low == "hybrid":
                hybrid_results.append(q_res)
            else:
                exact_results.append(q_res)

        agg_all = aggregate_metrics(overall_results)
        agg_conc = aggregate_metrics(conceptual_results)
        agg_exact = aggregate_metrics(exact_results)
        agg_hybrid = aggregate_metrics(hybrid_results)

        rec = AlphaMetricRecord(
            alpha=alpha,
            dense_weight=w_dense,
            sparse_weight=w_sparse,
            overall_ndcg=agg_all.ndcg_at_k,
            overall_mrr=agg_all.mrr,
            overall_precision=agg_all.precision_at_k,
            overall_recall=agg_all.recall_at_k,
            conceptual_ndcg=agg_conc.ndcg_at_k,
            conceptual_mrr=agg_conc.mrr,
            conceptual_precision=agg_conc.precision_at_k,
            conceptual_recall=agg_conc.recall_at_k,
            exact_ndcg=agg_exact.ndcg_at_k,
            exact_mrr=agg_exact.mrr,
            exact_precision=agg_exact.precision_at_k,
            exact_recall=agg_exact.recall_at_k,
            hybrid_ndcg=agg_hybrid.ndcg_at_k,
            hybrid_mrr=agg_hybrid.mrr,
            hybrid_precision=agg_hybrid.precision_at_k,
            hybrid_recall=agg_hybrid.recall_at_k,
            k=self.k,
        )
        records.append(rec)

    best_rec = max(
        records,
        key=lambda r: (r.overall_ndcg, r.overall_mrr, r.overall_recall),
    )
    optimal_alpha = best_rec.alpha

    logger.info(
        f"Alpha tuning complete! Optimal alpha = {optimal_alpha} "
        f"(NDCG@{self.k}: {best_rec.overall_ndcg:.4f}, MRR: {best_rec.overall_mrr:.4f}, "
        f"P@{self.k}: {best_rec.overall_precision:.4f}, R@{self.k}: {best_rec.overall_recall:.4f})"
    )

    if output_dir:
        out_p = Path(output_dir)
        out_p.mkdir(parents=True, exist_ok=True)
        self._save_results(records, optimal_alpha, out_p, filename_prefix)

    return optimal_alpha, records
```

### 5.4.5 Implementasi Pengujian

Proses pengujian dijalankan melalui kelas `SearchEvaluator` di `evaluator.py` dan `run_evaluation.py`. Untuk setiap metode lokal (`BM25`, `BGE-M3`, dan `Hybrid Search`), metode `evaluate_method` memastikan indeks dan model sudah siap di memori. Sebelum pengukuran dimulai, sistem menjalankan satu kali `warmup query` agar waktu muat awal tidak memengaruhi hasil pengukuran kecepatan. Setelah itu, sistem menjalankan seluruh 60 kueri dari `test_set.csv` dengan batas 5 hasil teratas ($k = 5$) sambil mencatat waktu proses tiap kueri menggunakan `time.perf_counter()`.

```python
# SearchEvaluator.evaluate_method()
def evaluate_method(
    self,
    method_name: str,
    dataset: EvaluationDataset,
    dataset_name: str = "Test Set",
    alpha: Optional[float] = None,
    warmup: bool = True,
) -> MethodEvaluationReport:
    """
    Evaluate a single search method across all queries in dataset,
    monitoring computational cost and calculating P@k, R@k, MRR, NDCG@k.
    """
    logger.info(f"Evaluating {method_name} on {dataset_name} ({len(dataset)} queries)...")

    m_low = method_name.lower()

    # Ensure index & models are loaded
    if not search_service.is_ready:
        search_service.initialize(self.db)
    if "bge" in m_low or "hybrid" in m_low or "semantic" in m_low:
        _ = semantic_service.get_model()
    if ("sparse" in m_low and "bge" in m_low) or ("hybrid" in m_low and "bge" in m_low):
        if not bge_sparse_service.is_ready:
            bge_sparse_service.initialize(self.db)
        _ = semantic_service.get_sparse_linear()

    # Optional warmup to eliminate cold-start cache anomalies
    if warmup:
        warmup_q = "warmup query"
        if method_name == "BM25":
            _ = self._execute_bm25_query(warmup_q)
        elif "sparse" in m_low and "bge" in m_low:
            _ = self._execute_bge_sparse_query(warmup_q)
        elif "hybrid" in m_low and "bge" in m_low:
            _ = self._execute_bge_hybrid_query(warmup_q, alpha=alpha if alpha is not None else 0.5)
        elif "bge" in m_low or "semantic" in m_low:
            _ = self._execute_bge_m3_query(warmup_q)
        else:
            _ = self._execute_hybrid_query(warmup_q, alpha=alpha if alpha is not None else 0.5)

    # Initialize Resource Monitor
    monitor = ResourceMonitor(db=self.db)
    monitor.start_monitoring()

    query_results: List[QueryEvaluationResult] = []
    conceptual_results: List[QueryEvaluationResult] = []
    exact_results: List[QueryEvaluationResult] = []
    hybrid_results: List[QueryEvaluationResult] = []
    latencies_ms: List[float] = []

    for q in dataset.queries:
        if method_name == "BM25":
            terms, lat_ms = self._execute_bm25_query(q.query_text)
        elif "sparse" in m_low and "bge" in m_low:
            terms, lat_ms = self._execute_bge_sparse_query(q.query_text)
        elif "hybrid" in m_low and "bge" in m_low:
            eff_alpha = alpha if alpha is not None else 0.5
            terms, lat_ms = self._execute_bge_hybrid_query(q.query_text, alpha=eff_alpha)
        elif "bge" in m_low or "semantic" in m_low:
            terms, lat_ms = self._execute_bge_m3_query(q.query_text)
        elif "hybrid" in m_low:
            eff_alpha = alpha if alpha is not None else 0.5
            terms, lat_ms = self._execute_hybrid_query(q.query_text, alpha=eff_alpha)
        else:
            raise ValueError(f"Unknown search method: {method_name}")

        latencies_ms.append(lat_ms)
        res = compute_query_metrics(
            query_id=q.query_id,
            query_type=q.query_type,
            query_text=q.query_text,
            retrieved_terms=terms,
            ground_truth=q.ground_truth_labels,
            latency_ms=lat_ms,
            k=self.k,
        )
        query_results.append(res)
        qt_low = q.query_type.lower()
        if qt_low == "conceptual":
            conceptual_results.append(res)
        elif qt_low == "hybrid":
            hybrid_results.append(res)
        else:
            exact_results.append(res)

    resources = monitor.stop_monitoring(
        latencies_ms=latencies_ms,
        method_name=method_name,
    )

    overall_metrics = aggregate_metrics(query_results)
    conceptual_metrics = aggregate_metrics(conceptual_results)
    exact_metrics = aggregate_metrics(exact_results)
    hybrid_metrics = aggregate_metrics(hybrid_results)

    return MethodEvaluationReport(
        method_name=method_name,
        dataset_name=dataset_name,
        total_queries=len(dataset),
        k=self.k,
        alpha=alpha,
        overall_metrics=overall_metrics,
        conceptual_metrics=conceptual_metrics,
        exact_metrics=exact_metrics,
        hybrid_metrics=hybrid_metrics,
        resources=resources,
        query_results=query_results,
    )
```

### 5.4.6 Implementasi Pemantauan Sumber Daya

Pemantauan penggunaan sumber daya komputer selama pengujian dilakukan oleh berkas `evaluation/resource_monitor.py` melalui tiga bagian utama. `ResourceSampler` digunakan untuk mencatat penggunaan sumber daya di latar belakang setiap `0.05` detik. Bagian ini merekam persentase pemakaian CPU dan memori RAM (`self.proc.memory_info().rss`) menggunakan pustaka `psutil`, serta penggunaan GPU dan memori VRAM (MiB) melalui perintah `nvidia-smi`.

```python
# ResourceSampler()
class ResourceSampler:
    def __init__(self, sample_interval: float = 0.05):
        self.interval = sample_interval
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.proc = psutil.Process()

        self.proc_cpu_samples: List[float] = []
        self.sys_cpu_samples: List[float] = []
        self.ram_samples: List[float] = []
        self.gpu_util_samples: List[float] = []
        self.gpu_mem_samples: List[float] = []

        self.gpu_available = False
        self.gpu_name = "N/A"
        self._detect_gpu()

        self.initial_ram_mb = 0.0
        self.initial_gpu_mem_mb = 0.0

    def _detect_gpu(self) -> None:
        try:
            cmd = ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"]
            out = subprocess.check_output(
                cmd, text=True, stderr=subprocess.DEVNULL, creationflags=0x08000000
            ).strip()
            if out:
                self.gpu_available = True
                self.gpu_name = out.split("\n")[0].strip()
        except Exception:
            self.gpu_available = False
            self.gpu_name = "N/A - CPU only"

    def _get_gpu_snapshot(self) -> Optional[Tuple[float, float]]:
        if not self.gpu_available:
            return None
        try:
            cmd = [
                "nvidia-smi",
                "--query-gpu=utilization.gpu,memory.used",
                "--format=csv,noheader,nounits",
            ]
            out = subprocess.check_output(
                cmd, text=True, stderr=subprocess.DEVNULL, creationflags=0x08000000
            ).strip()
            if out:
                parts = [float(x.strip()) for x in out.split(",")]
                return parts[0], parts[1]
        except Exception:
            pass
        return None

    def _run_sampling(self) -> None:
        try:
            self.proc.cpu_percent(interval=None)
            psutil.cpu_percent(interval=None)
        except Exception:
            pass

        while not self._stop_event.is_set():
            try:
                proc_cpu = self.proc.cpu_percent(interval=None)
                sys_cpu = psutil.cpu_percent(interval=None)
                ram_mb = self.proc.memory_info().rss / (1024.0 * 1024.0)

                self.proc_cpu_samples.append(proc_cpu)
                self.sys_cpu_samples.append(sys_cpu)
                self.ram_samples.append(ram_mb)

                if self.gpu_available:
                    gpu_snap = self._get_gpu_snapshot()
                    if gpu_snap is not None:
                        self.gpu_util_samples.append(gpu_snap[0])
                        self.gpu_mem_samples.append(gpu_snap[1])
            except Exception:
                pass

            time.sleep(self.interval)

    def start(self) -> None:
        self.proc_cpu_samples.clear()
        self.sys_cpu_samples.clear()
        self.ram_samples.clear()
        self.gpu_util_samples.clear()
        self.gpu_mem_samples.clear()
        self._stop_event.clear()

        self.initial_ram_mb = self.proc.memory_info().rss / (1024.0 * 1024.0)
        gpu_snap = self._get_gpu_snapshot()
        self.initial_gpu_mem_mb = gpu_snap[1] if gpu_snap else 0.0

        self._thread = threading.Thread(target=self._run_sampling, daemon=True)
        self._thread.start()

    def stop(self) -> Tuple[float, float, float, float, float, float, float, float, float]:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=1.0)

        avg_proc_cpu = (
            sum(self.proc_cpu_samples) / len(self.proc_cpu_samples)
            if self.proc_cpu_samples
            else 0.0
        )
        peak_proc_cpu = max(self.proc_cpu_samples, default=0.0)
        avg_sys_cpu = (
            sum(self.sys_cpu_samples) / len(self.sys_cpu_samples)
            if self.sys_cpu_samples
            else 0.0
        )
        peak_sys_cpu = max(self.sys_cpu_samples, default=0.0)

        avg_gpu_util = (
            sum(self.gpu_util_samples) / len(self.gpu_util_samples)
            if self.gpu_util_samples
            else 0.0
        )
        peak_gpu_util = max(self.gpu_util_samples, default=0.0)
        avg_gpu_mem = (
            sum(self.gpu_mem_samples) / len(self.gpu_mem_samples)
            if self.gpu_mem_samples
            else self.initial_gpu_mem_mb
        )
        peak_gpu_mem = max(self.gpu_mem_samples, default=self.initial_gpu_mem_mb)
        gpu_mem_delta = max(0.0, peak_gpu_mem - self.initial_gpu_mem_mb)

        return (
            round(avg_proc_cpu, 2),
            round(peak_proc_cpu, 2),
            round(avg_sys_cpu, 2),
            round(peak_sys_cpu, 2),
            round(avg_gpu_util, 2),
            round(peak_gpu_util, 2),
            round(avg_gpu_mem, 2),
            round(peak_gpu_mem, 2),
            round(gpu_mem_delta, 2),
        )
```

`StorageAuditor` digunakan untuk memeriksa ukuran penyimpanan yang dipakai oleh sistem, meliputi ukuran berkas `bm25_index.pkl`, ukuran folder *cache* model `BAAI/bge-m3` di direktori Hugging Face, serta ukuran kolom vektor `embedding` dan total tabel `lexicons` di PostgreSQL.

```python
# StorageAuditor()
class StorageAuditor:
    @staticmethod
    def get_file_size_bytes(file_path: str | Path) -> int:
        p = Path(file_path)
        return p.stat().st_size if p.exists() else 0

    @staticmethod
    def get_directory_size_bytes(dir_path: str | Path) -> int:
        p = Path(dir_path)
        if not p.exists() or not p.is_dir():
            return 0
        total = 0
        for entry in p.rglob("*"):
            if entry.is_file():
                try:
                    total += entry.stat().st_size
                except Exception:
                    pass
        return total

    @classmethod
    def get_hf_model_size_bytes(cls, model_name: str = "BAAI/bge-m3") -> int:
        hf_home = os.environ.get(
            "HF_HOME", str(Path.home() / ".cache" / "huggingface" / "hub")
        )
        hub_path = Path(hf_home)
        sanitized = "models--" + model_name.replace("/", "--")
        target_dir = hub_path / sanitized
        if target_dir.exists():
            return cls.get_directory_size_bytes(target_dir)
        for d in hub_path.glob(f"*{model_name.split('/')[-1]}*"):
            if d.is_dir():
                return cls.get_directory_size_bytes(d)
        return 0

    @staticmethod
    def get_db_vector_storage_bytes(db: Session) -> Tuple[int, int]:
        try:
            res = db.execute(
                text(
                    "SELECT sum(pg_column_size(embedding)) as emb_bytes, "
                    "pg_total_relation_size('lexicons') as table_bytes "
                    "FROM lexicons"
                )
            ).fetchone()
            if res:
                emb_bytes = int(res[0] or 0)
                tbl_bytes = int(res[1] or 0)
                return emb_bytes, tbl_bytes
        except Exception as e:
            logger.warning(f"Could not query PostgreSQL storage size: {e}")
        return 0, 0

    @classmethod
    def audit_method_storage(cls, method_name: str, db: Optional[Session] = None) -> Dict[str, Any]:
        bm25_bytes = cls.get_file_size_bytes(settings.INDEX_CACHE_PATH)
        bge_sparse_bytes = cls.get_file_size_bytes(settings.BGE_SPARSE_INDEX_CACHE_PATH)
        hf_model_bytes = cls.get_hf_model_size_bytes(settings.EMBEDDING_MODEL_NAME)
        emb_bytes, table_bytes = cls.get_db_vector_storage_bytes(db) if db else (0, 0)

        method = method_name.lower()
        if "bm25" in method and "hybrid" not in method:
            return {
                "method": "BM25",
                "bm25_index_file_bytes": bm25_bytes,
                "bm25_index_file_kb": round(bm25_bytes / 1024.0, 2),
                "bge_sparse_index_file_bytes": 0,
                "bge_sparse_index_file_kb": 0.0,
                "model_weights_bytes": 0,
                "model_weights_mb": 0.0,
                "db_vector_column_bytes": 0,
                "db_vector_column_kb": 0.0,
                "total_footprint_mb": round(bm25_bytes / (1024.0 * 1024.0), 4),
            }
        elif "sparse" in method and "bge" in method:
            total_mb = (bge_sparse_bytes + hf_model_bytes) / (1024.0 * 1024.0)
            return {
                "method": "BGE-M3 Sparse",
                "bm25_index_file_bytes": bge_sparse_bytes,
                "bm25_index_file_kb": round(bge_sparse_bytes / 1024.0, 2),
                "bge_sparse_index_file_bytes": bge_sparse_bytes,
                "bge_sparse_index_file_kb": round(bge_sparse_bytes / 1024.0, 2),
                "model_weights_bytes": hf_model_bytes,
                "model_weights_mb": round(hf_model_bytes / (1024.0 * 1024.0), 2),
                "db_vector_column_bytes": 0,
                "db_vector_column_kb": 0.0,
                "total_footprint_mb": round(total_mb, 2),
            }
        elif "hybrid" in method and "bge" in method:
            total_mb = (bge_sparse_bytes + hf_model_bytes + emb_bytes) / (1024.0 * 1024.0)
            return {
                "method": "BGE-M3 Hybrid",
                "bm25_index_file_bytes": bge_sparse_bytes,
                "bm25_index_file_kb": round(bge_sparse_bytes / 1024.0, 2),
                "bge_sparse_index_file_bytes": bge_sparse_bytes,
                "bge_sparse_index_file_kb": round(bge_sparse_bytes / 1024.0, 2),
                "model_weights_bytes": hf_model_bytes,
                "model_weights_mb": round(hf_model_bytes / (1024.0 * 1024.0), 2),
                "db_vector_column_bytes": emb_bytes,
                "db_vector_column_kb": round(emb_bytes / 1024.0, 2),
                "db_table_total_bytes": table_bytes,
                "db_table_total_mb": round(table_bytes / (1024.0 * 1024.0), 2),
                "total_footprint_mb": round(total_mb, 2),
            }
        elif ("bge" in method or "semantic" in method) and "hybrid" not in method:
            total_mb = (hf_model_bytes + emb_bytes) / (1024.0 * 1024.0)
            return {
                "method": "BGE-M3",
                "bm25_index_file_bytes": 0,
                "bm25_index_file_kb": 0.0,
                "bge_sparse_index_file_bytes": 0,
                "bge_sparse_index_file_kb": 0.0,
                "model_weights_bytes": hf_model_bytes,
                "model_weights_mb": round(hf_model_bytes / (1024.0 * 1024.0), 2),
                "db_vector_column_bytes": emb_bytes,
                "db_vector_column_kb": round(emb_bytes / 1024.0, 2),
                "db_table_total_bytes": table_bytes,
                "db_table_total_mb": round(table_bytes / (1024.0 * 1024.0), 2),
                "total_footprint_mb": round(total_mb, 2),
            }
        else:  # BM25 + BGE-M3 Hybrid
            total_mb = (bm25_bytes + hf_model_bytes + emb_bytes) / (1024.0 * 1024.0)
            return {
                "method": "Hybrid Search",
                "bm25_index_file_bytes": bm25_bytes,
                "bm25_index_file_kb": round(bm25_bytes / 1024.0, 2),
                "bge_sparse_index_file_bytes": 0,
                "bge_sparse_index_file_kb": 0.0,
                "model_weights_bytes": hf_model_bytes,
                "model_weights_mb": round(hf_model_bytes / (1024.0 * 1024.0), 2),
                "db_vector_column_bytes": emb_bytes,
                "db_vector_column_kb": round(emb_bytes / 1024.0, 2),
                "db_table_total_bytes": table_bytes,
                "db_table_total_mb": round(table_bytes / (1024.0 * 1024.0), 2),
                "total_footprint_mb": round(total_mb, 2),
            }
```

`ResourceMonitor` digunakan untuk menghentikan pencatatan latar belakang setelah seluruh 60 kueri selesai dijalankan, lalu merangkum statistik waktu proses. Data latensi yang dicatat berupa rata-rata, median, P95, P99, nilai terendah, nilai tertinggi, standar deviasi, total waktu, dan QPS. Data ini dicatat bersama data pemakaian RAM, CPU, GPU, dan ruang penyimpanan ke dalam objek `ResourceProfile`.

```python
# ResourceMonitor()
class ResourceMonitor:
    """Orchestrates resource sampling, timing, and storage auditing."""

    def __init__(self, db: Optional[Session] = None):
        self.db = db
        self.sampler = ResourceSampler()

    def start_monitoring(self) -> None:
        self.sampler.start()

    def stop_monitoring(
        self,
        latencies_ms: List[float],
        method_name: str,
    ) -> ResourceProfile:
        (
            avg_proc_cpu,
            peak_proc_cpu,
            avg_sys_cpu,
            peak_sys_cpu,
            avg_gpu_util,
            peak_gpu_util,
            avg_gpu_mem,
            peak_gpu_mem,
            gpu_mem_delta,
        ) = self.sampler.stop()

        # RAM
        proc = psutil.Process()
        final_ram_mb = proc.memory_info().rss / (1024.0 * 1024.0)
        peak_ram_mb = max(self.sampler.ram_samples, default=final_ram_mb)
        ram_delta_mb = max(0.0, peak_ram_mb - self.sampler.initial_ram_mb)

        # Latency statistics
        if latencies_ms:
            sorted_lat = sorted(latencies_ms)
            n = len(sorted_lat)
            mean_ms = sum(sorted_lat) / n
            median_ms = sorted_lat[n // 2]
            p95_idx = min(int(n * 0.95), n - 1)
            p99_idx = min(int(n * 0.99), n - 1)
            p95_ms = sorted_lat[p95_idx]
            p99_ms = sorted_lat[p99_idx]
            min_ms = sorted_lat[0]
            max_ms = sorted_lat[-1]
            variance = sum((x - mean_ms) ** 2 for x in sorted_lat) / n
            std_ms = variance ** 0.5
            total_time_ms = sum(sorted_lat)
            qps = (n / (total_time_ms / 1000.0)) if total_time_ms > 0 else 0.0
        else:
            mean_ms = median_ms = p95_ms = p99_ms = min_ms = max_ms = std_ms = total_time_ms = qps = 0.0
            n = 0

        latency_summary = LatencySummary(
            count=n,
            mean_ms=round(mean_ms, 3),
            median_ms=round(median_ms, 3),
            p95_ms=round(p95_ms, 3),
            p99_ms=round(p99_ms, 3),
            min_ms=round(min_ms, 3),
            max_ms=round(max_ms, 3),
            std_ms=round(std_ms, 3),
            total_time_ms=round(total_time_ms, 3),
            qps=round(qps, 2),
        )

        storage = StorageAuditor.audit_method_storage(method_name, self.db)

        return ResourceProfile(
            latency=latency_summary,
            avg_process_cpu_percent=avg_proc_cpu,
            peak_process_cpu_percent=peak_proc_cpu,
            avg_system_cpu_percent=avg_sys_cpu,
            peak_system_cpu_percent=peak_sys_cpu,
            gpu_available=self.sampler.gpu_available,
            gpu_name=self.sampler.gpu_name,
            avg_gpu_utilization_percent=avg_gpu_util,
            peak_gpu_utilization_percent=peak_gpu_util,
            avg_gpu_memory_used_mb=avg_gpu_mem,
            peak_gpu_memory_used_mb=peak_gpu_mem,
            gpu_memory_delta_mb=gpu_mem_delta,
            baseline_ram_mb=round(self.sampler.initial_ram_mb, 2),
            peak_ram_mb=round(peak_ram_mb, 2),
            final_ram_mb=round(final_ram_mb, 2),
            ram_delta_mb=round(ram_delta_mb, 2),
            storage_footprint=storage,
        )
```
