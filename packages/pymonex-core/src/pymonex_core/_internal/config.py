"""Configuration constants for 銘柄スカウター endpoints."""

SCOUTER_BASE = "https://monex.ifis.co.jp"
JSON_BASE = "https://img-sec.ifis.co.jp"

# Page actions (sa parameter) for each tab
PAGES = {
    "企業分析": "report_zaimu",
    "チャート": "report_chart",
    "セグメント・海外": "report_segment",
    "業績予想修正": "report_announce_hist",
    "配当・株主還元": "report_dps",
    "アナリスト予想": "report_est",
    "株価指標": "report_index",
    "理論株価": "report_theory_dps",
    "業績ニュース": "report_topix",
    "適時開示": "report_disclose",
}

# JSONP endpoints per tab: (data_type, callback_pattern, realtime)
JSONP_ENDPOINTS = {
    "report_zaimu": [
        ("stock_price", "stock_price{code}", False),
        ("stock_chart_prog_all", "prog{code}", False),
        ("stock_chart_prog_n_all", "prog_n{code}", False),
        ("zaimu_fy_all", "z_fy_all{code}", False),
        ("zaimu_4q_all", "z_4q_all{code}", False),
        ("zaimu_4q_acc", "z_4q_acc{code}", False),
        ("zaimu_fa", "z_fa{code}", False),
        ("zaimu_bs", "z_bs{code}", False),
        ("zaimu_fnc", "z_fnc{code}", False),
        ("zaimu_itd", "z_itd{code}", False),
        ("zaimu_ive", "z_ive{code}", False),
        ("zaimu_turnover_rate", "turnover_rate{code}", False),
        ("employee", "employee{code}", False),
    ],
    "report_chart": [
        ("stock_price", "stock_price{code}", False),
    ],
    "report_segment": [
        ("stock_price", "stock_price{code}", False),
        ("seg_sales_pct", None, False),
        ("segment_fy", "segment_fy{code}", False),
        ("segment_4q", "segment_4q{code}", False),
        ("foreign_sales", "foreign_sales{code}", False),
    ],
    "report_announce_hist": [
        ("stock_price", "stock_price{code}", False),
        ("act_est_hist_n", "act_est_hist_n{code}", True),
    ],
    "report_dps": [
        ("stock_price", "stock_price{code}", False),
        ("zaimu_dps", None, False),
        ("zaimu_dps_table", None, False),
        ("stock_chart_dpsr", None, False),
        ("stock_chart_dpr", None, False),
    ],
    "report_est": [
        ("stock_price", "stock_price{code}", False),
        ("cons_chart", "cons_chart{code}", False),
    ],
    "report_index": [
        ("stock_price", "stock_price{code}", False),
        ("stock_index", "stock_index{code}", False),
        ("stock_chart_eveb", "eveb{code}", False),
    ],
    "report_theory_dps": [
        ("stock_price", "stock_price{code}", False),
        ("theory_per_est", "theory_per_est{code}", False),
        ("theory_per_base", "theory_per_base{code}", False),
        ("theory_eps_est", "theory_eps_est{code}", False),
        ("theory_pbr_base", "theory_pbr_base{code}", False),
        ("theory_pbr_est", "theory_pbr_est{code}", False),
        ("theory_bps_move", "theory_bps_move{code}", False),
    ],
}
