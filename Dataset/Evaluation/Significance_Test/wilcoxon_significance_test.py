"""
Perhitungan Manual Wilcoxon Signed-Rank Test (Two-Sided, alpha = 0.05)
untuk evaluasi metrik NDCG@5 antar-metode Information Retrieval.

Sumber data:
    Dataset/Evaluation/results/exp_3/per_query_results.csv

Keluaran di Dataset/Evaluation/Significance_Test/:
    1. wilcoxon_summary.csv
       Ringkasan statistik seluruh 24 kombinasi (6 pasangan metode x 4 cakupan kueri),
       mencakup semua komponen perhitungan manual (W+, W-, W, mu_W, koreksi tie, sigma_W, z, p-value).
    2. manual_calculations/<scope>__<method_a>_vs_<method_b>.csv
       Tabel perhitungan manual langkah-demi-langkah per kueri (d_i, |d_i|, tanda, rank,
       signed_rank, kontribusi W+, dan kontribusi W-).

Catatan:
    - Metode `Hybrid Search (alpha=1.0)` identik 100% dengan `BGE-M3` pada seluruh 60 kueri
      (selisih = 0 pada setiap kueri), sehingga tidak diuji terpisah sesuai Subbab 6.1-6.2.
    - Skrip ini hanya menggunakan pustaka standar Python (tanpa dependensi eksternal).
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
INPUT_CSV = BASE_DIR.parent / "results" / "exp_3" / "per_query_results.csv"
MANUAL_DIR = BASE_DIR / "manual_calculations"
SUMMARY_CSV = BASE_DIR / "wilcoxon_summary.csv"

ALPHA = 0.05
EPS = 1e-12

# 4 metode utama (Hybrid alpha=1.0 identik dengan BGE-M3)
METHOD_PAIRS = [
    ("BM25", "BCP Lexical Search (Baseline)"),
    ("BGE-M3", "BCP Lexical Search (Baseline)"),
    ("Hybrid Search (alpha=0.60)", "BCP Lexical Search (Baseline)"),
    ("BGE-M3", "BM25"),
    ("Hybrid Search (alpha=0.60)", "BM25"),
    ("BGE-M3", "Hybrid Search (alpha=0.60)"),
]

SHORT_NAMES = {
    "BCP Lexical Search (Baseline)": "BCP_Baseline",
    "BM25": "BM25",
    "BGE-M3": "BGE-M3",
    "Hybrid Search (alpha=0.60)": "Hybrid_a0.60",
}

SCOPES = [
    ("Overall", None),
    ("Exact term", "Exact term"),
    ("Conceptual", "Conceptual"),
    ("Mixed", "Mixed"),
]


def normal_cdf(x: float) -> float:
    """Cumulative distribution function (CDF) distribusi normal standar N(0, 1)."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def load_per_query_data(csv_path: Path):
    """Membaca per_query_results.csv menjadi struktur indeks [method][query_id]."""
    by_method: dict[str, dict[str, float]] = defaultdict(dict)
    query_meta: dict[str, dict[str, str]] = {}

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            method = row["method"]
            qid = row["query_id"]
            by_method[method][qid] = float(row["ndcg@5"])
            if qid not in query_meta:
                query_meta[qid] = {
                    "query_id": qid,
                    "query_type": row["query_type"],
                    "query_text": row["query_text"],
                }

    return by_method, query_meta


def compute_wilcoxon_manual(
    method_a: str,
    method_b: str,
    qids: list[str],
    by_method: dict[str, dict[str, float]],
    query_meta: dict[str, dict[str, str]],
):
    """
    Menghitung Wilcoxon Signed-Rank Test secara manual (two-sided, dengan koreksi tie)
    dan mengembalikan:
      - rows: daftar baris per kueri untuk diekspor ke CSV perhitungan manual
      - summary: kamus ringkasan statistik lengkap
    """
    records = []
    for qid in qids:
        score_a = by_method[method_a][qid]
        score_b = by_method[method_b][qid]
        diff = score_a - score_b
        abs_diff = abs(diff)
        records.append(
            {
                "query_id": qid,
                "query_type": query_meta[qid]["query_type"],
                "query_text": query_meta[qid]["query_text"],
                "score_a": score_a,
                "score_b": score_b,
                "diff": diff,
                "abs_diff": abs_diff,
            }
        )

    # Pisahkan kueri dengan selisih != 0 untuk pemeringkatan |d_i|
    nonzero = [r for r in records if r["abs_diff"] > EPS]
    nonzero_sorted = sorted(nonzero, key=lambda r: r["abs_diff"])

    m = len(nonzero_sorted)
    tie_correction_sum = 0.0  # sum(t_k^3 - t_k)
    ranks_by_qid: dict[str, float] = {}

    i = 0
    while i < m:
        j = i
        while (
            j + 1 < m
            and abs(nonzero_sorted[j + 1]["abs_diff"] - nonzero_sorted[i]["abs_diff"])
            <= EPS
        ):
            j += 1
        # Peringkat berbasis 1: (i+1) hingga (j+1)
        avg_rank = ((i + 1) + (j + 1)) / 2.0
        t_k = j - i + 1
        if t_k > 1:
            tie_correction_sum += t_k * (t_k * t_k - 1)
        for k in range(i, j + 1):
            ranks_by_qid[nonzero_sorted[k]["query_id"]] = avg_rank
        i = j + 1

    # Susun tabel manual per kueri (urut berdasarkan query_id)
    manual_rows = []
    wins = 0
    losses = 0
    ties = 0
    w_plus = 0.0
    w_minus = 0.0

    for r in records:
        qid = r["query_id"]
        d = r["diff"]
        if abs(d) <= EPS:
            ties += 1
            sign_label = "0 (Seri - Dikeluarkan)"
            rank_str = ""
            signed_rank_str = ""
            rank_pos = 0.0
            rank_neg = 0.0
        else:
            rank = ranks_by_qid[qid]
            if d > 0:
                wins += 1
                sign_label = "+"
                signed_rank = rank
                rank_pos = rank
                rank_neg = 0.0
                w_plus += rank
            else:
                losses += 1
                sign_label = "-"
                signed_rank = -rank
                rank_pos = 0.0
                rank_neg = rank
                w_minus += rank
            rank_str = f"{rank:.2f}"
            signed_rank_str = f"{signed_rank:+.2f}"

        manual_rows.append(
            {
                "query_id": qid,
                "query_type": r["query_type"],
                "query_text": r["query_text"],
                f"ndcg5_{SHORT_NAMES[method_a]}": f"{r['score_a']:.4f}",
                f"ndcg5_{SHORT_NAMES[method_b]}": f"{r['score_b']:.4f}",
                "diff_d (A-B)": f"{d:+.4f}",
                "abs_diff |d|": f"{r['abs_diff']:.4f}",
                "sign": sign_label,
                "rank": rank_str,
                "signed_rank": signed_rank_str,
                "W_plus_contrib": f"{rank_pos:.2f}" if rank_pos > 0 else "0.00",
                "W_minus_contrib": f"{rank_neg:.2f}" if rank_neg > 0 else "0.00",
            }
        )

    n_total = len(records)
    mean_a = sum(r["score_a"] for r in records) / n_total
    mean_b = sum(r["score_b"] for r in records) / n_total
    mean_diff = mean_a - mean_b

    w_stat = min(w_plus, w_minus)
    mean_w = m * (m + 1) / 4.0
    var_w = (m * (m + 1) * (2 * m + 1) - 0.5 * tie_correction_sum) / 24.0
    sd_w = math.sqrt(var_w) if var_w > 0 else 0.0

    if m == 0 or sd_w == 0.0:
        z_stat = 0.0
        p_value = 1.0
    else:
        z_stat = (w_stat - mean_w) / sd_w
        p_value = 2.0 * normal_cdf(-abs(z_stat))

    is_sig = p_value < ALPHA
    if is_sig:
        winner = method_a if mean_diff > 0 else method_b
        conclusion = f"Signifikan ({winner} unggul)"
    else:
        conclusion = "Tidak signifikan (setara secara statistik)"

    summary = {
        "scope": "",
        "method_a": method_a,
        "method_b": method_b,
        "n_total": n_total,
        "wins_A_gt_B": wins,
        "losses_A_lt_B": losses,
        "ties_excluded": ties,
        "m_nonzero": m,
        "mean_ndcg5_a": f"{mean_a:.4f}",
        "mean_ndcg5_b": f"{mean_b:.4f}",
        "mean_diff_a_minus_b": f"{mean_diff:+.4f}",
        "W_plus": f"{w_plus:.2f}",
        "W_minus": f"{w_minus:.2f}",
        "W_stat_min": f"{w_stat:.2f}",
        "mu_W": f"{mean_w:.2f}",
        "tie_correction_sum": f"{tie_correction_sum:.2f}",
        "sigma_W": f"{sd_w:.4f}",
        "z_stat": f"{z_stat:.4f}",
        "p_value": f"{p_value:.6f}",
        "significant_alpha_0_05": "Ya" if is_sig else "Tidak",
        "conclusion": conclusion,
        "manual_csv_file": "",
    }

    return manual_rows, summary


def main() -> None:
    MANUAL_DIR.mkdir(parents=True, exist_ok=True)
    by_method, query_meta = load_per_query_data(INPUT_CSV)

    all_summaries = []

    for scope_label, filter_type in SCOPES:
        qids = sorted(
            qid
            for qid, meta in query_meta.items()
            if filter_type is None or meta["query_type"] == filter_type
        )
        scope_slug = scope_label.lower().replace(" ", "_")

        for method_a, method_b in METHOD_PAIRS:
            manual_rows, summary = compute_wilcoxon_manual(
                method_a, method_b, qids, by_method, query_meta
            )

            file_name = (
                f"{scope_slug}__{SHORT_NAMES[method_a]}_vs_{SHORT_NAMES[method_b]}.csv"
            )
            out_path = MANUAL_DIR / file_name

            with out_path.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(manual_rows[0].keys()))
                writer.writeheader()
                writer.writerows(manual_rows)

            summary["scope"] = scope_label
            summary["manual_csv_file"] = f"manual_calculations/{file_name}"
            all_summaries.append(summary)

    with SUMMARY_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_summaries[0].keys()))
        writer.writeheader()
        writer.writerows(all_summaries)

    print(f"Selesai! Dihasilkan {len(all_summaries)} file perhitungan manual di: {MANUAL_DIR}")
    print(f"Ringkasan lengkap disimpan di: {SUMMARY_CSV}")


if __name__ == "__main__":
    main()
