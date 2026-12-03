## 5.4 Pengujian Sistem

Implementasi pengujian sistem mencakup layanan penelusuran untuk ketiga metode lokal (BM25, BGE-M3, dan *Hybrid Retrieval*), optimasi bobot $\alpha$ melalui *grid search*, orkestrasi pengujian dan *warmup* beserta pencocokan *baseline* eksternal *BCP Lexical Search*, serta pemantauan beban komputasi secara *real-time*.

### 5.4.1 Implementasi Layanan Penelusuran Tunggal dan *Hybrid*

1. **Penelusuran BM25 (`BM25InvertedIndex.search` di `app/search/bm25_index.py`):**  
   Kueri pengguna ditokenisasi dengan `tokenize(query)` dan disaring menjadi himpunan token unik (`set(query_tokens)`). Untuk setiap token yang terdapat di `self.postings`, sistem menghitung komponen skor Okapi BM25 terhadap masing-masing dokumen kandidat, menerapkan *exact match boost* ($\times 1{,}4$ jika `normalize_text(doc.term) == normalized_q`, atau $\times 1{,}15$ jika *substring*), lalu mengurutkan kandidat menurun dan memotong sebanyak `top_k`.

```python
# app/search/bm25_index.py
        for token in unique_tokens:
            if token not in self.postings:
                continue
            token_idf = self.idf.get(token, 0.0)
            for doc_id, tf in self.postings[token].items():
                dl = self.doc_lengths[doc_id]
                numerator = tf * (self.k1 + 1.0)
                denominator = tf + self.k1 * (1.0 - self.b + self.b * (dl / self.avgdl))
                scores[doc_id] = scores.get(doc_id, 0.0) + token_idf * (numerator / denominator)

        for doc_id, base_score in scores.items():
            doc = self.documents[doc_id]
            final_score = base_score
            doc_term_norm = normalize_text(doc.term)
            if doc_term_norm == normalized_q:
                final_score *= 1.4
            elif normalized_q in doc_term_norm:
                final_score *= 1.15
```

2. **Penelusuran Semantik Padat BGE-M3 (`SemanticService.search` di `app/services/semantic_service.py`):**  
   Kueri teks disandikan oleh `encode_query(query)` menjadi vektor 1024 dimensi ternormalisasi L2 (`normalize_embeddings=True`), kemudian dicocokkan langsung di PostgreSQL melalui `search_by_vector` menggunakan operator jarak kosinus `<=>` (`pgvector`) dan diurutkan menaik berdasarkan jarak terkecil (`ORDER BY embedding <=> CAST(:query_vec AS vector) ASC`).

```python
# app/services/semantic_service.py
        vec_str = "[" + ",".join(str(f) for f in query_vector) + "]"
        sql_parts = [
            "SELECT id, (1.0 - (embedding <=> CAST(:query_vec AS vector))) AS similarity",
            "FROM lexicons",
            "WHERE embedding IS NOT NULL",
            "AND (1.0 - (embedding <=> CAST(:query_vec AS vector))) >= :min_sim",
            "ORDER BY embedding <=> CAST(:query_vec AS vector) ASC",
            "LIMIT :top_k",
        ]
        rows = db.execute(text(" ".join(sql_parts)), {"query_vec": vec_str, "top_k": top_k, "min_sim": min_similarity}).fetchall()
```

3. **Penelusuran *Hybrid Retrieval* (`app/services/hybrid_service.py`):**  
   Fungsi `min_max_normalize(scores)` menyetarakan skala skor kedua jalur ke rentang $[0, 1]$, disertai penanganan *edge case* apabila masukan kosong atau seluruh skor kandidat identik (`max_val == min_val` menghasilkan `1.0` jika `max_val > 0.0`, atau `0.0` jika `<= 0.0`). Selanjutnya, `HybridService.search` memperluas *candidate pool* menjadi `max(top_k * 3, 50) = 50` dokumen pada jalur BM25 dan BGE-M3 secara terpisah, menormalkan keduanya per kueri, lalu menggabungkan gabungan kandidat (*candidate union*) dengan bobot $\alpha$ (`w_dense`) dan $1 - \alpha$ (`w_sparse`).

```python
# app/services/hybrid_service.py
def min_max_normalize(scores: Dict[int, float]) -> Dict[int, float]:
    if not scores:
        return {}
    values = list(scores.values())
    min_val, max_val = min(values), max(values)
    if max_val == min_val:
        normalized_val = 1.0 if max_val > 0.0 else 0.0
        return {doc_id: normalized_val for doc_id in scores}
    range_val = max_val - min_val
    return {doc_id: round((score - min_val) / range_val, 6) for doc_id, score in scores.items()}

# Potongan HybridService.search
        candidate_pool = max(top_k * 3, 50)
        bm25_results = search_service.search(query=query, top_k=candidate_pool, min_score=0.0)
        semantic_results = semantic_service.search(db=db, query=query, top_k=candidate_pool, min_similarity=0.0)

        norm_bm25 = min_max_normalize({r.document.id: float(r.score) for r in bm25_results})
        norm_dense = min_max_normalize({lex.id: float(sim) for lex, sim in semantic_results})

        all_ids = set(norm_bm25.keys()) | set(norm_dense.keys())
        fused_items = []
        for doc_id in all_ids:
            hybrid_score = round((w_sparse * norm_bm25.get(doc_id, 0.0)) + (w_dense * norm_dense.get(doc_id, 0.0)), 6)
            fused_items.append((doc_id, hybrid_score))
        fused_items.sort(key=lambda x: x[1], reverse=True)
```

### 5.4.2 Implementasi *Grid Search* Parameter $\alpha$

Pencarian parameter $\alpha$ diimplementasikan pada kelas `AlphaOptimizer` di `evaluation/alpha_optimizer.py`. Untuk menghemat komputasi selama penyetelan pada 15 kueri `validation_set.csv`, metode `optimize` melakukan pra-pengambilan (*pre-retrieval*) sebanyak `candidate_pool = max(k * 3, 50)` kandidat beserta normalisasi Min-Max satu kali per kueri validasi, kemudian menyapu 21 titik $\alpha \in [0{,}00, 1{,}00]$ dengan interval `alpha_step = 0.05` berdasarkan metrik utama `NDCG@5`.

```python
# evaluation/alpha_optimizer.py
        for alpha in alphas:
            w_dense = alpha
            w_sparse = round(1.0 - alpha, 4)
            ...
            for qid, data in query_candidates.items():
                fused = []
                for doc_id in data["all_ids"]:
                    score = (w_sparse * data["norm_bm25"].get(doc_id, 0.0)) + (
                        w_dense * data["norm_dense"].get(doc_id, 0.0)
                    )
                    term = data["id_to_term"].get(doc_id, "")
                    if term:
                        fused.append((term, score))
                fused.sort(key=lambda x: x[1], reverse=True)
                retrieved_terms = [item[0] for item in fused[: self.k]]
```

Sesuai penetapan pada analisis validasi (Subbab 6.1), konfigurasi $\alpha = 0{,}60$ ($w_{\text{dense}} = 0{,}60$; $w_{\text{sparse}} = 0{,}40$) ditetapkan sebagai konfigurasi representatif *Hybrid Retrieval* dalam pengujian komparatif pada `test_set.csv` melalui orkestrasi `Run_scripts/run_evaluation.py` (`evaluator.evaluate_method(method_name="Hybrid Search", ..., alpha=0.60)`).

### 5.4.3 Implementasi Orkestrasi Pengujian dan *Warmup*

Orkestrasi pengujian diimplementasikan melalui kelas `SearchEvaluator` di `evaluation/evaluator.py` dan skrip pelaksana `Run_scripts/run_evaluation.py`. Pada setiap metode lokal (`BM25`, `BGE-M3`, dan `Hybrid Search`), metode `evaluate_method` memastikan indeks dan model telah termuat di memori, mengeksekusi satu kali `"warmup query"` sebelum pemantauan dimulai untuk mengeliminasi bias *cold-start*, lalu mengiterasi seluruh 60 kueri pada `test_set.csv` pada cutoff $k = 5$ sambil mengukur latensi tiap kueri menggunakan `time.perf_counter()`.

```python
# evaluation/evaluator.py
        if warmup:
            warmup_q = "warmup query"
            if method_name == "BM25":
                _ = self._execute_bm25_query(warmup_q)
            elif "bge" in m_low or "semantic" in m_low:
                _ = self._execute_bge_m3_query(warmup_q)
            else:
                _ = self._execute_hybrid_query(warmup_q, alpha=alpha if alpha is not None else 0.5)

        monitor = ResourceMonitor(db=self.db)
        monitor.start_monitoring()

        for q in dataset.queries:
            if method_name == "BM25":
                terms, lat_ms = self._execute_bm25_query(q.query_text)
            elif "bge" in m_low or "semantic" in m_low:
                terms, lat_ms = self._execute_bge_m3_query(q.query_text)
            elif "hybrid" in m_low:
                terms, lat_ms = self._execute_hybrid_query(q.query_text, alpha=alpha if alpha is not None else 0.5)
            latencies_ms.append(lat_ms)
            res = compute_query_metrics(
                query_id=q.query_id, query_type=q.query_type, query_text=q.query_text,
                retrieved_terms=terms, ground_truth=q.ground_truth_labels, latency_ms=lat_ms, k=self.k,
            )
```

Untuk *baseline* eksternal *BCP Lexical Search*, metode `evaluate_external_bcp` membaca berkas CSV keluaran sistem produksi BCP (`query_id, response(k=5)`), melakukan pemetaan terstandar dengan `normalize_text` untuk menyelaraskan perbedaan kapitalisasi dan diakritik minor, sekaligus menghitung skor *strict character-exact* pada kamus `metadata` untuk transparansi pelaporan.

### 5.4.4 Implementasi Pemantauan Sumber Daya (`ResourceMonitor`)

Pemantauan beban komputasi direalisasikan pada `evaluation/resource_monitor.py` melalui tiga komponen:
1. **`ResourceSampler`**: menjalankan *background daemon thread* dengan interval pencuplikan `0.05` detik untuk merekam persentase CPU proses dan sistem serta memori RAM RSS (`self.proc.memory_info().rss`) melalui `psutil`, serta utilisasi GPU dan pemakaian VRAM (MiB) melalui pemanggilan `nvidia-smi`.
2. **`StorageAuditor`**: mengaudit ukuran berkas `bm25_index.pkl`, total ukuran folder *cache* bobot `BAAI/bge-m3` di direktori Hugging Face, serta ukuran kolom vektor `embedding` dan total tabel `lexicons` di PostgreSQL (`sum(pg_column_size(embedding))` dan `pg_total_relation_size('lexicons')`).
3. **`ResourceMonitor`**: menghentikan *thread* pencuplikan setelah 60 kueri selesai dieksekusi, lalu menghitung ringkasan statistik latensi (`LatencySummary`: *mean*, *median*, P95, P99, *min*, *max*, *std*, *total time*, dan QPS) beserta puncak/delta RAM, CPU, GPU, dan *storage footprint* ke dalam objek `ResourceProfile`.

```python
# evaluation/resource_monitor.py
class ResourceSampler:
    def _run_sampling(self) -> None:
        self.proc.cpu_percent(interval=None)
        psutil.cpu_percent(interval=None)
        while not self._stop_event.is_set():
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
            time.sleep(self.interval)
```
