## 5.4 Pengujian Sistem

<!-- Kerangka Subbab 5.4:
Jelaskan implementasi kode layanan penelusuran, optimasi parameter alpha, orkestrasi pengujian, dan pemantauan sumber daya:
1. Implementasi Penelusuran Metode Tunggal dan Hybrid:
   - **BM25 Retrieval** (`BM25InvertedIndex.search` di `app/search/bm25_index.py`): penghitungan skor BM25, penerapan *exact match boost* (`1.4` / `1.15`), dan pemeringkatan Top-K.
   - **Dense Retrieval** (`SemanticService.search` & `search_by_vector` di `app/services/semantic_service.py`): *query encoding* dan eksekusi kueri SQL `pgvector` menggunakan operator jarak kosinus `<=>` (`1.0 - (embedding <=> query_vec)`).
   - **Hybrid Retrieval** (`app/services/hybrid_service.py`): fungsi `min_max_normalize(scores)` beserta penanganan *edge case*, perluasan *candidate pool* (`max(top_k * 3, 50)`), serta `HybridService.search` untuk fusi skor linier terbobot.
2. Implementasi Grid Search Parameter Alpha (`evaluation/alpha_optimizer.py`):
   - Kelas `AlphaOptimizer.optimize` yang melakukan pra-pengambilan kandidat untuk 15 kueri *validation set*, lalu mengevaluasi 21 titik $\alpha \in [0{,}00, 1{,}00]$ dengan interval `0.05` berdasarkan metrik utama `NDCG@5`.
3. Implementasi Orkestrasi Pengujian dan Warmup (`evaluation/evaluator.py` & `Run_scripts/run_evaluation.py`):
   - Kelas `SearchEvaluator.evaluate_method` (eksekusi *warmup query*, iterasi 60 kueri *test set* pada $k=5$, pengukuran latensi per kueri menggunakan `time.perf_counter()`).
   - Evaluasi baseline eksternal (`BCP Lexical Search`) dari berkas CSV hasil sistem BCP.
4. Implementasi Pemantauan Sumber Daya (`evaluation/resource_monitor.py`):
   - Kelas `ResourceMonitor` dan `ResourceSampler` (*background thread* menggunakan `psutil` untuk CPU/RAM RSS dan `nvidia-smi` untuk utilisasi GPU/VRAM, serta perhitungan *disk footprint* `bm25_index.pkl`, bobot model HF cache, dan ukuran kolom/indeks `pgvector`).
- Sertakan potongan kode (*code snippet*) inti untuk tiap komponen di atas.
-->
