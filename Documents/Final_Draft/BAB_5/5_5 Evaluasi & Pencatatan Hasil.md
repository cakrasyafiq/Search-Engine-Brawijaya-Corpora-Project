## 5.5 Evaluasi & Pencatatan Hasil

Tahap terakhir dalam alur implementasi perangkat lunak adalah penghitungan metrik efektivitas IR serta ekspor otomatis seluruh keluaran eksperimen ke dalam format terstruktur untuk kebutuhan analisis pada Bab VI.

### 5.5.1 Implementasi Metrik Evaluasi IR

Seluruh perhitungan metrik evaluasi untuk 5 hasil teratas ditulis di `metrics.py`. Fungsi-fungsi ini membandingkan daftar istilah hasil pencarian dengan kunci jawaban dari `ground_truth`. Hasil keempat metrik dan waktu proses setiap kueri kemudian digabungkan. Setelah itu, `aggregate_metrics` menghitung nilai rata-rata untuk keseluruhan 60 kueri serta rata-rata per jenis kueri.

```python
# metrics.py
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

### 5.5.2 Implementasi Pencatatan dan Keluaran Hasil

Penyimpanan hasil pengujian dilakukan oleh kelas `report.py` melalui metode `export_csv_and_json`. Metode ini menyimpan ringkasan hasil semua metode ke dalam berkas `test_evaluation_results.csv` dan `test_evaluation_results.json`, serta menyimpan rincian skor dan daftar 5 hasil teratas dari setiap kueri ke berkas `per_query_results.csv` di folder `Dataset/Evaluation/results/exp_3/` sebagai sumber data untuk pembahasan pada Bab VI.

```python
# export_csv_and_json()
def export_csv_and_json(
    reports: Dict[str, MethodEvaluationReport],
    output_dir: Path,
) -> None:
    """Export tabular evaluation metrics, computational costs, and per-query logs."""
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Test evaluation results summary CSV & JSON
    has_hybrid = any(rep.hybrid_metrics.total_queries > 0 for rep in reports.values())
    summary_rows = []
    for name, rep in reports.items():
        om = rep.overall_metrics
        cm = rep.conceptual_metrics
        em = rep.exact_metrics
        hm = rep.hybrid_metrics
        res = rep.resources
        lat = res.latency if res is not None else None
        row = {
            "method": name,
            "dataset": rep.dataset_name,
            "total_queries": rep.total_queries,
            "k": rep.k,
            "alpha": rep.alpha,
            # Overall IR Metrics
            "overall_ndcg@5": om.ndcg_at_k,
            "overall_mrr": om.mrr,
            "overall_precision@5": om.precision_at_k,
            "overall_recall@5": om.recall_at_k,
            # Conceptual IR Metrics
            "conceptual_ndcg@5": cm.ndcg_at_k,
            "conceptual_mrr": cm.mrr,
            "conceptual_precision@5": cm.precision_at_k,
            "conceptual_recall@5": cm.recall_at_k,
            # Exact IR Metrics
            "exact_ndcg@5": em.ndcg_at_k,
            "exact_mrr": em.mrr,
            "exact_precision@5": em.precision_at_k,
            "exact_recall@5": em.recall_at_k,
        }
        if has_hybrid:
            row.update({
                # Hybrid IR Metrics
                "hybrid_ndcg@5": hm.ndcg_at_k,
                "hybrid_mrr": hm.mrr,
                "hybrid_precision@5": hm.precision_at_k,
                "hybrid_recall@5": hm.recall_at_k,
            })
        row.update({
            # Latency
            "mean_latency_ms": lat.mean_ms if lat else None,
            "median_latency_ms": lat.median_ms if lat else None,
            "p95_latency_ms": lat.p95_ms if lat else None,
            "p99_latency_ms": lat.p99_ms if lat else None,
            "min_latency_ms": lat.min_ms if lat else None,
            "max_latency_ms": lat.max_ms if lat else None,
            "std_latency_ms": lat.std_ms if lat else None,
            "total_latency_ms": lat.total_time_ms if lat else None,
            "qps": lat.qps if lat else None,
            # CPU
            "avg_process_cpu_percent": res.avg_process_cpu_percent if res else None,
            "peak_process_cpu_percent": res.peak_process_cpu_percent if res else None,
            "avg_system_cpu_percent": res.avg_system_cpu_percent if res else None,
            "peak_system_cpu_percent": res.peak_system_cpu_percent if res else None,
            # GPU
            "gpu_available": res.gpu_available if res else False,
            "gpu_name": res.gpu_name if res else None,
            "avg_gpu_utilization_percent": res.avg_gpu_utilization_percent if res else None,
            "peak_gpu_utilization_percent": res.peak_gpu_utilization_percent if res else None,
            "avg_gpu_memory_used_mb": res.avg_gpu_memory_used_mb if res else None,
            "peak_gpu_memory_used_mb": res.peak_gpu_memory_used_mb if res else None,
            "gpu_memory_delta_mb": res.gpu_memory_delta_mb if res else None,
            # RAM
            "baseline_ram_mb": res.baseline_ram_mb if res else None,
            "peak_ram_mb": res.peak_ram_mb if res else None,
            "final_ram_mb": res.final_ram_mb if res else None,
            "ram_delta_mb": res.ram_delta_mb if res else None,
            # Storage
            "storage_footprint_mb": res.storage_footprint.get("total_footprint_mb", 0.0) if res else None,
        })
        summary_rows.append(row)

    summary_csv = output_dir / "test_evaluation_results.csv"
    with open(summary_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    summary_json = output_dir / "test_evaluation_results.json"
    with open(summary_json, "w", encoding="utf-8", newline="") as f:
        json.dump(summary_rows, f, indent=2)

    # 2. Per-query breakdown CSV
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

    per_query_csv = output_dir / "per_query_results.csv"
    with open(per_query_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(per_query_rows[0].keys()))
        writer.writeheader()
        writer.writerows(per_query_rows)
```
