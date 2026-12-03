## 5.5 Evaluasi & Pencatatan Hasil

Tahap terakhir dalam alur implementasi perangkat lunak adalah penghitungan metrik efektivitas temu balik informasi (*information retrieval*) serta ekspor otomatis seluruh keluaran eksperimen ke dalam format terstruktur untuk kebutuhan analisis pada Bab VI.

### 5.5.1 Implementasi Metrik Evaluasi *Information Retrieval*

Seluruh metrik evaluasi pada kedalaman pemeringkatan $k = 5$ diimplementasikan pada modul `evaluation/metrics.py` menggunakan fungsi-fungsi murni (*pure functions*) yang beroperasi pada urutan istilah hasil temu balik (`retrieved_terms`) dan kamus label relevansi *ground truth* (`ground_truth` dengan label `1` atau `2`):

1. **`precision_at_k` dan `recall_at_k`:** Menghitung proporsi dokumen relevan ($\text{rel} \ge 1$) pada $k$ peringkat teratas, masing-masing dibagi terhadap $k$ (untuk *Precision@5*) atau terhadap total seluruh dokumen relevan yang terdaftar pada *ground truth* kueri terkait (untuk *Recall@5*).
2. **`reciprocal_rank`:** Mengembalikan nilai $\frac{1}{\text{rank}}$ dari dokumen relevan pertama yang ditemukan pada rentang $1 \dots k$, atau $0{,}0$ apabila tidak ada dokumen relevan di dalam Top-K.
3. **`dcg_at_k`, `idcg_at_k`, dan `ndcg_at_k`:** Menghitung *Discounted Cumulative Gain* dengan *exponential gain* $(2^{\text{rel}_i} - 1)$ yang didiskon oleh $\log_2(i + 1)$, kemudian menormalisasikannya terhadap skor ideal *IDCG@K* yang diperoleh dari pengurutan menurun nilai relevansi *ground truth*.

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

Fungsi `compute_query_metrics` membungkus hasil keempat metrik beserta latensi per kueri ke dalam *dataclass* `QueryEvaluationResult` (dibulatkan ke 4 angka desimal untuk metrik IR dan 3 angka desimal untuk latensi milidetik). Selanjutnya, `aggregate_metrics` menghitung rata-rata makro (`AggregatedMetrics`) secara keseluruhan (**60 kueri**) maupun tersegmen untuk masing-masing kategori `Query_type` (**20 *Exact term***, **20 *Conceptual***, dan **20 *Mixed***).

### 5.5.2 Implementasi Pencatatan dan Ekspor Hasil (`ReportGenerator`)

Pelaporan dan penyimpanan seluruh hasil eksperimen secara otomatis diimplementasikan melalui kelas `ReportGenerator` pada `evaluation/report.py` dengan tiga metode keluaran:

1. **`print_terminal_summary`:** Mencetak tabel ringkasan metrik keseluruhan, tabel tersegmen berdasarkan tipe kueri, serta tabel beban komputasi langsung ke *standard output* segera setelah pengujian selesai.
2. **`export_csv_and_json`:** Mengekspor rekapitulasi agregat seluruh metode ke dalam berkas `test_evaluation_results.csv` dan `test_evaluation_results.json`, serta mengekspor rincian skor dan daftar Top-5 dari setiap kueri uji untuk masing-masing metode ke berkas `per_query_results.csv`.
3. **`generate_markdown_report`:** Menyusun dokumen laporan komprehensif `evaluation_report.md` yang memadukan ringkasan eksekutif, tabel metrik keseluruhan dan per segmen, persentase peningkatan relatif (*relative gains*) terhadap *baseline* *BCP Lexical Search*, profil latensi/CPU/GPU/RAM/penyimpanan, serta hasil *grid search* parameter $\alpha$ dari `alpha_tuning_results.csv`/`.json`.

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

Seluruh artefak keluaran dari eksekusi eksperimen akhir tersimpan rapi pada direktori `Dataset/Evaluation/results/exp_3/` (meliputi `evaluation_report.md`, `alpha_tuning_results.csv`, `alpha_tuning_results.json`, `test_evaluation_results.csv`, `test_evaluation_results.json`, dan `per_query_results.csv`) yang menjadi sumber data empiris bagi pemaparan dan pembahasan pada Bab VI.
