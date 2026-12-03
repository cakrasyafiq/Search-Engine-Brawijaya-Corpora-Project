## 5.5 Evaluasi & Pencatatan Hasil

<!-- Kerangka Subbab 5.5:
Jelaskan implementasi kode perhitungan metrik evaluasi IR dan generator laporan hasil eksperimen:
1. Implementasi Metrik Evaluasi IR (`evaluation/metrics.py`):
   - `precision_at_k(retrieved_terms, ground_truth, k=5)`
   - `recall_at_k(retrieved_terms, ground_truth, k=5)`
   - `reciprocal_rank(retrieved_terms, ground_truth, k=5)`
   - `dcg_at_k`, `idcg_at_k`, dan `ndcg_at_k` dengan *exponential gain* ($2^{\text{rel}_i} - 1$).
   - `compute_query_metrics` dan `aggregate_metrics` (menghitung rata-rata keseluruhan dan tersegmen berdasarkan `Query_type`: *Exact term*, *Conceptual*, dan *Mixed*).
2. Implementasi Pencatatan dan Ekspor Hasil (`evaluation/report.py`):
   - Kelas `ReportGenerator` untuk mencetak ringkasan tabel di terminal dan menyimpan keluaran otomatis ke direktori hasil eksperimen (`Dataset/Evaluation/results/exp_3/`):
     - `evaluation_report.md` (laporan ringkasan tabel Markdown)
     - `alpha_tuning_results.csv` & `alpha_tuning_results.json`
     - `test_evaluation_results.csv` & `test_evaluation_results.json`
     - `per_query_results.csv` (skor rinci untuk setiap dari 60 kueri uji per metode).
- Sertakan potongan kode (*code snippet*) fungsi metrik dan struktur berkas keluaran hasil eksperimen.
-->
