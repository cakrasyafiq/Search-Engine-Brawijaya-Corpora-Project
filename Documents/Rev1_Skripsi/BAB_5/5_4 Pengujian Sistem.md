## 5.4 Pengujian Sistem

Tahap pengujian sistem mencakup pembuatan layanan pencarian untuk tiga metode lokal (BM25, BGE-M3, dan *Hybrid Retrieval*), pencarian nilai bobot $\alpha$ terbaik melalui *grid search*, pelaksanaan pengujian sistem termasuk pemanasan (*warmup*) dan perbandingan dengan sistem pembanding *BCP Lexical Search*, serta pemantauan penggunaan sumber daya komputer secara langsung.

### 5.4.1 Implementasi Layanan Penelusuran BM25

Layanan pencarian BM25 diimplementasikan pada metode `BM25InvertedIndex.search` di berkas `app/search/bm25_index.py`. Saat pengguna memasukkan kata kunci pencarian, teks kueri dipecah menjadi kata-kata (token) menggunakan `tokenize(query)` dan diambil kata yang unik saja (`set(query_tokens)`). Untuk setiap kata yang ditemukan di dalam indeks (`self.postings`), sistem menghitung skor Okapi BM25 pada setiap dokumen yang cocok. Setelah itu, sistem memberi nilai tambah jika judul istilah dokumen persis sama dengan kueri ($\times 1{,}4$ jika `normalize_text(doc.term) == normalized_q`) atau mengandung kueri tersebut ($\times 1{,}15$). Terakhir, hasil diurutkan dari skor tertinggi ke terendah dan diambil sebanyak `top_k` dokumen teratas.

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

### 5.4.2 Implementasi Layanan Penelusuran Semantic Search

Layanan pencarian semantik (*Semantic Search*) dengan model BGE-M3 diimplementasikan pada `SemanticService.search` di berkas `app/services/semantic_service.py`. Teks kueri dari pengguna diubah terlebih dahulu oleh `encode_query(query)` menjadi vektor 1024 dimensi yang sudah dinormalisasi L2 (`normalize_embeddings=True`). Vektor kueri tersebut kemudian dibandingkan langsung dengan vektor data di PostgreSQL melalui `search_by_vector` menggunakan operator jarak kosinus `<=>` dari `pgvector`. Hasil pencarian diurutkan dari jarak yang paling kecil atau paling mirip (`ORDER BY embedding <=> CAST(:query_vec AS vector) ASC`) dan dibatasi sebanyak `top_k`.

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

### 5.4.3 Implementasi Layanan Penelusuran Hybrid Retrieval

Layanan pencarian gabungan (*Hybrid Retrieval*) diimplementasikan di berkas `app/services/hybrid_service.py`. Karena skor dari BM25 dan BGE-M3 memiliki skala angka yang berbeda, fungsi `min_max_normalize(scores)` digunakan untuk menyamakan skala skor keduanya ke rentang $0$ sampai $1$. Fungsi ini juga menangani kondisi khusus, seperti saat data kosong atau semua nilai skor sama persis (`max_val == min_val` menghasilkan `1.0` jika `max_val > 0.0`, atau `0.0` jika `<= 0.0`).

Selanjutnya, metode `HybridService.search` mengambil daftar kandidat yang lebih banyak dari masing-masing metode, yaitu `max(top_k * 3, 50) = 50` dokumen dari BM25 dan 50 dokumen dari BGE-M3 secara terpisah. Skor dari kedua metode tersebut dinormalisasi untuk setiap kueri, lalu digabungkan menjadi satu daftar kandidat menggunakan bobot $\alpha$ (`w_dense`) untuk BGE-M3 dan $1 - \alpha$ (`w_sparse`) untuk BM25.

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

### 5.4.4 Implementasi Grid Search Parameter $\alpha$

Pencarian nilai bobot $\alpha$ terbaik dilakukan oleh kelas `AlphaOptimizer` di berkas `evaluation/alpha_optimizer.py`. Agar proses pengujian pada 15 kueri di `validation_set.csv` lebih cepat dan tidak mengulang pencarian dari awal, metode `optimize` mengambil `candidate_pool = max(k * 3, 50)` kandidat beserta hasil normalisasi Min-Max cukup satu kali untuk setiap kueri. Setelah itu, sistem mencoba 21 nilai $\alpha$ dari `0.00` hingga `1.00` dengan selisih `alpha_step = 0.05`, lalu menilai hasilnya menggunakan metrik utama `NDCG@5`.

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

Berdasarkan hasil validasi pada Subbab 6.1, nilai $\alpha = 0{,}60$ ($w_{\text{dense}} = 0{,}60$; $w_{\text{sparse}} = 0{,}40$) dipilih sebagai pengaturan utama *Hybrid Retrieval*. Pengaturan ini kemudian dipakai untuk pengujian perbandingan pada `test_set.csv` melalui skrip `Run_scripts/run_evaluation.py` (`evaluator.evaluate_method(method_name="Hybrid Search", ..., alpha=0.60)`).

### 5.4.5 Implementasi Pengujian

Proses pengujian dijalankan melalui kelas `SearchEvaluator` di berkas `evaluation/evaluator.py` dan skrip `Run_scripts/run_evaluation.py`. Untuk setiap metode lokal (`BM25`, `BGE-M3`, dan `Hybrid Search`), metode `evaluate_method` memastikan indeks dan model sudah siap di memori. Sebelum pengukuran dimulai, sistem menjalankan satu kali kueri pemanasan (`"warmup query"`) agar waktu muat awal (*cold-start*) tidak memengaruhi hasil pengukuran kecepatan. Setelah itu, sistem menjalankan seluruh 60 kueri dari `test_set.csv` dengan batas 5 hasil teratas ($k = 5$) sambil mencatat waktu proses tiap kueri menggunakan `time.perf_counter()`.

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

Sementara itu, untuk sistem pembanding eksternal *BCP Lexical Search*, metode `evaluate_external_bcp` membaca berkas CSV hasil pencarian dari sistem BCP (`query_id, response(k=5)`). Teks hasil pencarian tersebut disamakan formatnya menggunakan `normalize_text` agar perbedaan huruf besar/kecil dan tanda baca minor tidak mengganggu pencocokan, sekaligus tetap menghitung skor kecocokan karakter persis (*strict character-exact*) pada `metadata` agar hasil laporan tetap transparan.

### 5.4.6 Implementasi Pemantauan Sumber Daya

Pemantauan penggunaan sumber daya komputer selama pengujian dilakukan oleh berkas `evaluation/resource_monitor.py` melalui tiga bagian utama:
1. **`ResourceSampler`**: mencatat penggunaan sumber daya di latar belakang setiap `0.05` detik. Bagian ini merekam persentase pemakaian CPU dan memori RAM (`self.proc.memory_info().rss`) menggunakan pustaka `psutil`, serta penggunaan GPU dan memori VRAM (MiB) melalui perintah `nvidia-smi`.
2. **`StorageAuditor`**: memeriksa ukuran penyimpanan yang dipakai oleh sistem, meliputi ukuran berkas `bm25_index.pkl`, ukuran folder *cache* model `BAAI/bge-m3` di direktori Hugging Face, serta ukuran kolom vektor `embedding` dan total tabel `lexicons` di PostgreSQL (`sum(pg_column_size(embedding))` dan `pg_total_relation_size('lexicons')`).
3. **`ResourceMonitor`**: menghentikan pencatatan latar belakang setelah seluruh 60 kueri selesai dijalankan, lalu merangkum statistik waktu proses (`LatencySummary`: rata-rata, median, P95, P99, nilai terendah, nilai tertinggi, standar deviasi, total waktu, dan QPS) bersama data pemakaian RAM, CPU, GPU, dan ruang penyimpanan ke dalam objek `ResourceProfile`.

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
