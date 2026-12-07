## 5.5 Evaluasi & Pencatatan Hasil

Tahap terakhir dalam implementasi sistem adalah menghitung nilai kinerja pencarian (*information retrieval*) dan menyimpan seluruh hasil pengujian secara otomatis agar mudah dianalisis pada Bab VI.

### 5.5.1 Implementasi Metrik Evaluasi *Information Retrieval*

Seluruh perhitungan metrik evaluasi untuk 5 hasil teratas ($k = 5$) ditulis di berkas `evaluation/metrics.py`. Fungsi-fungsi ini membandingkan daftar istilah hasil pencarian (`retrieved_terms`) dengan kunci jawaban relevansi (`ground_truth` bernilai `1` atau `2`). Fungsi `precision_at_k` dan `recall_at_k` menghitung seberapa banyak dokumen relevan ($\text{rel} \ge 1$) di dalam $k$ hasil teratas, lalu membaginya dengan $k$ untuk *Precision@5* atau dengan total dokumen relevan pada kunci jawaban untuk *Recall@5*. Selanjutnya, `reciprocal_rank` mengukur seberapa cepat dokumen relevan pertama muncul melalui nilai $\frac{1}{\text{rank}}$ pada urutan $1 \dots k$ (atau $0{,}0$ jika tidak ada yang relevan), sedangkan `dcg_at_k`, `idcg_at_k`, dan `ndcg_at_k` menghitung *Discounted Cumulative Gain* (DCG) dengan bobot $(2^{\text{rel}_i} - 1)$ dibagi $\log_2(i + 1)$ lalu membandingkannya dengan skor terbaik (*IDCG@K*).

Hasil keempat metrik dan waktu proses setiap kueri kemudian digabungkan oleh fungsi `compute_query_metrics` ke dalam `QueryEvaluationResult` (dibulatkan 4 angka di belakang koma untuk metrik, dan 3 angka di belakang koma untuk waktu proses dalam milidetik). Setelah itu, `aggregate_metrics` menghitung nilai rata-rata (`AggregatedMetrics`) untuk keseluruhan **60 kueri** serta rata-rata per jenis kueri (`Query_type`), yaitu **20 *Exact term***, **20 *Conceptual***, dan **20 *Mixed***.

```python
# evaluation/metrics.py
def precision_at_k(retrieved_terms: Sequence[str], ground_truth: Dict[str, int], k: int = 5, min_relevance: int = 1) -> float:
    if k <= 0:
        return 0.0
    top_k = retrieved_terms[:k]
    relevant_retrieved = sum(1 for term in top_k if ground_truth.get(term, 0) >= min_relevance)
    return relevant_retrieved / float(k)

def recall_at_k(retrieved_terms: Sequence[str], ground_truth: Dict[str, int], k: int = 5, min_relevance: int = 1) -> float:
    total_relevant = sum(1 for label in ground_truth.values() if label >= min_relevance)
    if total_relevant == 0:
        return 0.0
    top_k = retrieved_terms[:k]
    relevant_retrieved = sum(1 for term in top_k if ground_truth.get(term, 0) >= min_relevance)
    return relevant_retrieved / float(total_relevant)

def reciprocal_rank(retrieved_terms: Sequence[str], ground_truth: Dict[str, int], k: Optional[int] = 5, min_relevance: int = 1) -> float:
    candidates = retrieved_terms[:k] if k is not None else retrieved_terms
    for rank, term in enumerate(candidates, start=1):
        if ground_truth.get(term, 0) >= min_relevance:
            return 1.0 / float(rank)
    return 0.0

def dcg_at_k(retrieved_terms: Sequence[str], ground_truth: Dict[str, int], k: int = 5) -> float:
    dcg = 0.0
    for i, term in enumerate(retrieved_terms[:k], start=1):
        rel = ground_truth.get(term, 0)
        dcg += ((2.0 ** rel) - 1.0) / math.log2(i + 1.0)
    return dcg

def ndcg_at_k(retrieved_terms: Sequence[str], ground_truth: Dict[str, int], k: int = 5) -> float:
    idcg = idcg_at_k(ground_truth, k=k)
    if idcg <= 0.0:
        return 0.0
    return dcg_at_k(retrieved_terms, ground_truth, k=k) / idcg
```

### 5.5.2 Implementasi Pencatatan dan Ekspor Hasil (`ReportGenerator`)

Penyimpanan hasil pengujian secara otomatis dilakukan oleh kelas `ReportGenerator` di berkas `evaluation/report.py` melalui metode `export_csv_and_json`. Metode ini menyimpan ringkasan hasil semua metode ke dalam berkas `test_evaluation_results.csv` dan `test_evaluation_results.json`, serta menyimpan rincian skor dan daftar 5 hasil teratas dari setiap kueri ke berkas `per_query_results.csv` di folder `Dataset/Evaluation/results/exp_3/` sebagai sumber data untuk pembahasan pada Bab VI.

```python
# evaluation/report.py (potongan export_csv_and_json)
        summary_csv = output_dir / "test_evaluation_results.csv"
        with open(summary_csv, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
            writer.writeheader()
            writer.writerows(summary_rows)

        summary_json = output_dir / "test_evaluation_results.json"
        with open(summary_json, "w", encoding="utf-8") as f:
            json.dump(summary_rows, f, indent=2)

        per_query_rows = []
        for name, rep in reports.items():
            for qr in rep.query_results:
                per_query_rows.append({
                    "method": name,
                    "query_id": qr.query_id,
                    "query_type": qr.query_type,
                    "query_text": qr.query_text,
                    "retrieved_terms": "; ".join(qr.retrieved_terms),
                    "precision@5": qr.precision_at_k,
                    "recall@5": qr.recall_at_k,
                    "reciprocal_rank": qr.reciprocal_rank,
                    "ndcg@5": qr.ndcg_at_k,
                    "latency_ms": "" if qr.latency_ms is None else qr.latency_ms,
                })
```
