import streamlit as st
import pandas as pd
import json
from datetime import datetime

st.set_page_config(page_title="お施餓鬼・法要管理表", layout="wide")

# --- 初期データ ---
if "data" not in st.session_state:
    st.session_state.data = {
        "people": ["ご先祖様", "〇〇家"],
        "events": ["月次法要", "お盆", "お彼岸"],
        "records": {}
    }

data = st.session_state.data

def month_list(start_year=2026, count=12):
    # 2026-01 〜 2027-12 のような月キー一覧を生成
    keys = []
    for offset in range(24):
        y = 2026 + (offset // 12)
        m = (offset % 12) + 1
        keys.append(f"{y}-{m:02d}")
    return keys

all_months = month_list()

def ensure_month(m_key):
    if m_key not in data["records"]:
        data["records"][m_key] = {
            "kanki": False,
            "goma": {event: False for event in data["events"]},
            "matrix": {}
        }
    return data["records"][m_key]

st.title("🙏 お施餓鬼・法要管理表（月別比較対応）")

# --- サイドバー：保存・読込・マスタ ---
with st.sidebar:
    st.header("💾 データ保存・読込")
    st.caption("編集後はJSONをダウンロードして保管してください。")
    json_str = json.dumps(data, ensure_ascii=False, indent=2)
    st.download_button(
        label="📥 現在のデータを保存 (JSON)",
        data=json_str,
        file_name=f"segaki_data_{datetime.now().strftime('%Y%m%d')}.json",
        mime="application/json",
        use_container_width=True
    )
    uploaded_file = st.file_uploader("📤 保存したデータを読み込む", type=["json"])
    if uploaded_file is not None:
        try:
            st.session_state.data = json.load(uploaded_file)
            st.success("読み込みました")
            st.rerun()
        except Exception as e:
            st.error(f"読み込みエラー: {e}")

    st.divider()
    st.header("⚙️ 項目の設定")
    people_text = st.text_area("施餓鬼する方（1行に1名）", value="\n".join(data["people"]), height=120)
    if st.button("名前リストを更新"):
        new_people = [p.strip() for p in people_text.split("\n") if p.strip()]
        if new_people:
            data["people"] = new_people
            st.rerun()

    events_text = st.text_area("法要名（1行に1つ）", value="\n".join(data["events"]), height=120)
    if st.button("法要リストを更新"):
        new_events = [e.strip() for e in events_text.split("\n") if e.strip()]
        if new_events:
            data["events"] = new_events
            st.rerun()

# --- 比較する月（複数選択）と、今回入力する月の指定 ---
default_compare = ["2026-11", "2026-12", "2027-01"]
compare_months = st.multiselect(
    "👀 先月〜今月を並べて確認する月（複数選択可）",
    options=all_months,
    default=[m for m in default_compare if m in all_months]
)

target_month = st.selectbox(
    "✏️ 今回入力・編集する月",
    options=all_months,
    index=all_months.index("2026-12") if "2026-12" in all_months else 0
)

for m in set(compare_months + [target_month]):
    ensure_month(m)

# --- 1. 複数月の「歓喜」「お護摩」「合計金額」一覧 ---
if compare_months:
    st.subheader("📊 選択月の確認（歓喜・お護摩・合計）")
    summary_rows = []
    for m in compare_months:
        rec = ensure_month(m)
        goma_done = [ev for ev, flag in rec.get("goma", {}).items() if flag and ev in data["events"]]
        total = 0
        for p in data["people"]:
            for ev in data["events"]:
                total += int(rec.get("matrix", {}).get(p, {}).get(ev, 0) or 0)
        summary_rows.append({
            "月": m,
            "歓喜": "✅" if rec.get("kanki") else "—",
            "お護摩（法要）": "、".join(goma_done) if goma_done else "なし",
            "合計金額": f"{total:,} 円"
        })
    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

    # --- 2. 複数月の「誰にいくら・どの法要か」比較マトリクス（閲覧用） ---
    st.subheader("🔍 比較表（縦：お名前 ／ 横：月 × 法要）")
    comp_rows = []
    for p in data["people"]:
        r = {"お名前": p}
        for m in compare_months:
            rec = ensure_month(m)
            for ev in data["events"]:
                val = int(rec.get("matrix", {}).get(p, {}).get(ev, 0) or 0)
                r[f"{m} {ev}"] = val
        comp_rows.append(r)
    comp_df = pd.DataFrame(comp_rows)
    st.dataframe(
        comp_df,
        column_config={"お名前": st.column_config.TextColumn("お名前", pinned=True)},
        use_container_width=True,
        hide_index=True
    )

st.divider()

# --- 3. 対象月のチェック＆金額入力 ---
st.subheader(f"✏️ {target_month} の入力・チェック")
target_rec = ensure_month(target_month)

col_k, col_g = st.columns([1, 2])
with col_k:
    target_rec["kanki"] = st.checkbox(
        f"{target_month} の「歓喜」完了",
        value=bool(target_rec.get("kanki", False)),
        key=f"kanki_{target_month}"
    )
with col_g:
    st.markdown("**お護摩を申し込んだ法要**")
    g_cols = st.columns(min(max(len(data["events"]), 1), 3))
    target_rec.setdefault("goma", {})
    for i, ev in enumerate(data["events"]):
        with g_cols[i % len(g_cols)]:
            target_rec["goma"][ev] = st.checkbox(
                ev,
                value=bool(target_rec["goma"].get(ev, False)),
                key=f"goma_{target_month}_{ev}"
            )

edit_rows = []
for p in data["people"]:
    r = {"お名前": p}
    for ev in data["events"]:
        r[ev] = int(target_rec.get("matrix", {}).get(p, {}).get(ev, 0) or 0)
    edit_rows.append(r)
edit_df = pd.DataFrame(edit_rows)

col_cfg = {"お名前": st.column_config.TextColumn("お名前", disabled=True, pinned=True)}
for ev in data["events"]:
    col_cfg[ev] = st.column_config.NumberColumn(ev, min_value=0, step=500, format="%d 円")

edited = st.data_editor(
    edit_df,
    column_config=col_cfg,
    use_container_width=True,
    hide_index=True,
    key=f"editor_{target_month}"
)

target_total = 0
target_rec.setdefault("matrix", {})
for _, row in edited.iterrows():
    p = row["お名前"]
    target_rec["matrix"][p] = {}
    for ev in data["events"]:
        v = int(row[ev]) if pd.notna(row[ev]) else 0
        target_rec["matrix"][p][ev] = v
        target_total += v

st.metric(f"{target_month} 合計金額", f"{target_total:,} 円")
