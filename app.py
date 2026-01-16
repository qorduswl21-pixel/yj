import streamlit as st
import pandas as pd
import numpy as np
from sklearn.decomposition import PCA

from dummy_data import generate_dummy_data
from extract import extract_tech_mentions, extract_action_object_tool
from similarity import (
    calculate_all_similarities,
    get_tech_one_hot_matrix,
    get_tech_frequency,
    get_pca_projection
)
from worknet_taxonomy import (
    get_main_categories,
    get_subcategories,
    get_all_subcategory_options,
    WORKNET_TAXONOMY
)

st.set_page_config(
    page_title="스킬루트",
    page_icon="🎯",
    layout="wide"
)

st.markdown("""
<style>
:root {
    --primary: #0F766E;
    --tint-a: #F0FDFA;
    --tint-b: #CCFBF1;
    --accent: #F59E0B;
    --text-dark: #1a1a1a;
    --text-muted: #555;
    --border-light: #e0e0e0;
}

/* 히어로 영역 */
.hero-section {
    background: linear-gradient(135deg, var(--tint-a) 0%, var(--tint-b) 100%);
    padding: 24px 28px;
    border-radius: 14px;
    margin-bottom: 20px;
    border: 1px solid #d1fae5;
}
.hero-title {
    color: var(--text-dark);
    font-size: 1.9rem;
    font-weight: 700;
    margin: 0 0 6px 0;
}
.hero-subtitle {
    color: var(--text-muted);
    font-size: 1rem;
    margin: 0 0 14px 0;
}
.hero-badges {
    display: flex;
    gap: 10px;
    margin-bottom: 14px;
    flex-wrap: wrap;
}
.hero-badge {
    background: #ffffff;
    border: 1.5px solid var(--primary);
    color: var(--primary);
    padding: 5px 12px;
    border-radius: 16px;
    font-size: 0.82rem;
    font-weight: 500;
}
.hero-message {
    background: #fffbeb;
    border-left: 3px solid var(--accent);
    padding: 10px 14px;
    border-radius: 0 8px 8px 0;
    color: #92400e;
    font-weight: 500;
    font-size: 0.9rem;
}

/* 스텝 카드 스타일 */
.step-card {
    background: #ffffff;
    border: 1px solid var(--border-light);
    border-radius: 10px;
    padding: 12px 14px;
    margin-bottom: 12px;
}
.step-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--text-dark);
    margin-bottom: 6px;
}
.step-caption {
    font-size: 0.78rem;
    color: var(--text-muted);
    margin: 0;
}

/* KPI 섹션 */
.kpi-section {
    background: var(--tint-a);
    border: 1px solid #d1fae5;
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 14px;
}
.kpi-header {
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-dark);
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 6px;
}
.kpi-header::before {
    content: "";
    display: inline-block;
    width: 4px;
    height: 16px;
    background: var(--primary);
    border-radius: 2px;
}

/* 결론 박스 */
.conclusion-box {
    background: var(--tint-a);
    border-left: 4px solid var(--primary);
    padding: 12px 14px;
    border-radius: 0 8px 8px 0;
    margin: 12px 0;
}
.conclusion-box p {
    margin: 0;
    color: var(--primary);
    font-weight: 500;
    font-size: 0.9rem;
}

/* 상태 배지 */
.status-badge {
    display: inline-block;
    padding: 4px 10px;
    background: var(--tint-b);
    color: var(--primary);
    border-radius: 12px;
    font-size: 0.8rem;
    font-weight: 500;
}

/* 캡션 스타일 */
.layer-caption {
    font-size: 0.8rem;
    color: var(--text-muted);
    line-height: 1.5;
}

/* 테이블 컨테이너 */
.table-container {
    background: #ffffff;
    border: 1px solid var(--border-light);
    border-radius: 10px;
    padding: 12px;
}

/* Streamlit 버튼 스타일 오버라이드 */
div[data-testid="stButton"] > button[kind="primary"] {
    background-color: var(--primary) !important;
    border-color: var(--primary) !important;
}
div[data-testid="stButton"] > button[kind="secondary"] {
    background-color: #ffffff !important;
    border-color: var(--border-light) !important;
    color: var(--text-dark) !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-section">
    <h1 class="hero-title">🎯 스킬루트</h1>
    <p class="hero-subtitle">원하는 직무의 요구 역량 한눈에 보기</p>
    <div class="hero-badges">
        <span class="hero-badge">🔍 탐색: 워크넷 직무</span>
        <span class="hero-badge">📊 판단: 공고 텍스트 역량</span>
    </div>
    <div class="hero-message">
        💡 핵심: 직무명보다 공고 텍스트(역량)가 업무 유사성을 더 잘 설명합니다
    </div>
</div>
""", unsafe_allow_html=True)

if "dummy_data" not in st.session_state:
    st.session_state.dummy_data = None
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "tfidf_matrix" not in st.session_state:
    st.session_state.tfidf_matrix = None
if "filtered_data" not in st.session_state:
    st.session_state.filtered_data = None

left_col, right_col = st.columns([1, 2])

with left_col:
    st.markdown("### 📥 입력 (Input)")
    
    st.markdown("""
    <div class="step-card">
        <div class="step-title">🔍 STEP 1: 탐색 범위 설정</div>
        <div class="step-caption">워크넷 직무 분류로 분석 공고 범위를 지정합니다.</div>
    </div>
    """, unsafe_allow_html=True)
    
    main_categories = get_main_categories()
    selected_main = st.selectbox(
        "워크넷 대분류",
        options=["전체"] + main_categories,
        index=0,
        help="워크넷 직무 분류는 '탐색 범위'로만 사용됩니다."
    )
    
    if selected_main != "전체":
        subcategories = get_subcategories(selected_main)
        selected_sub = st.selectbox(
            "워크넷 중분류",
            options=["전체"] + subcategories,
            index=0
        )
    else:
        selected_sub = "전체"
    
    st.markdown("""
    <div class="step-card">
        <div class="step-title">📝 STEP 2: 분석 설정</div>
        <div class="step-caption">검색할 직무명과 비교 알고리즘을 선택합니다.</div>
    </div>
    """, unsafe_allow_html=True)
    
    query_title = st.text_input(
        "검색 직무명",
        value="데이터 분석가",
        help="유사한 공고를 찾을 기준 직무명"
    )
    
    query_text = st.text_area(
        "공고 텍스트 (선택)",
        placeholder="분석할 채용 공고 텍스트를 붙여넣으세요. 비워두면 필터된 데이터의 첫 번째 공고를 사용합니다.",
        height=100
    )
    
    st.markdown("**비교 알고리즘:**")
    use_baseline = st.checkbox(
        "Baseline: Title-only (직무명)", 
        value=True,
        help="직무명 문자열만 비교"
    )
    use_rule = st.checkbox(
        "Rule-based (역량 기반)", 
        value=True,
        help="기술 스택 기반 유사도"
    )
    use_tfidf = st.checkbox(
        "TF-IDF (역량 기반)", 
        value=True,
        help="텍스트 전체 분석"
    )
    
    st.markdown("""
    <div class="step-card">
        <div class="step-title">▶️ STEP 3: 실행</div>
        <div class="step-caption">더미 데이터 생성 후 분석을 실행합니다.</div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🎲 더미생성", use_container_width=True, type="secondary"):
            st.session_state.dummy_data = generate_dummy_data(40)
            st.session_state.analysis_result = None
            st.session_state.filtered_data = None
            st.success("40개 공고 생성 완료!")
            
            main_counts = st.session_state.dummy_data['worknet_main'].value_counts()
            dist_text = " | ".join([f"{k}: {v}" for k, v in main_counts.items()])
            st.caption(f"📊 {dist_text}")
    
    with col2:
        if st.button("🔍 분석실행", use_container_width=True, type="primary"):
            if st.session_state.dummy_data is None:
                st.error("먼저 더미데이터를 생성해주세요.")
            elif not (use_baseline or use_rule or use_tfidf):
                st.error("최소 하나의 알고리즘을 선택해주세요.")
            else:
                df = st.session_state.dummy_data.copy()
                
                if selected_main != "전체":
                    df = df[df["worknet_main"] == selected_main]
                    if selected_sub != "전체":
                        df = df[df["worknet_sub"] == selected_sub]
                
                if len(df) == 0:
                    st.error("선택한 직무군에 해당하는 공고가 없습니다.")
                else:
                    st.session_state.filtered_data = df
                    
                    if query_text.strip():
                        query_desc = query_text.strip()
                    else:
                        query_desc = df.iloc[0]["job_description"]
                    
                    with st.spinner("분석 중..."):
                        result_df, tfidf_matrix = calculate_all_similarities(
                            df.reset_index(drop=True), query_desc, query_title
                        )
                        st.session_state.analysis_result = result_df
                        st.session_state.tfidf_matrix = tfidf_matrix
                        st.session_state.query_desc = query_desc
                        st.session_state.query_title = query_title
                        st.session_state.selected_worknet = f"{selected_main}" if selected_sub == "전체" else f"{selected_main} > {selected_sub}"
                    
                    st.success("분석 완료!")
    
    if st.session_state.dummy_data is not None:
        st.markdown("---")
        st.markdown("##### 📋 생성된 더미 데이터")
        
        display_df = st.session_state.dummy_data
        if selected_main != "전체":
            display_df = display_df[display_df["worknet_main"] == selected_main]
            if selected_sub != "전체":
                display_df = display_df[display_df["worknet_sub"] == selected_sub]
        
        st.markdown(f"""
        <span class="status-badge">선택 범위: {len(display_df)}개 / 전체 {len(st.session_state.dummy_data)}개</span>
        """, unsafe_allow_html=True)
        
        st.dataframe(
            display_df[["job_id", "company_name", "job_title", "worknet_category_name"]],
            height=160,
            use_container_width=True
        )

with right_col:
    st.markdown("### 📤 출력 (Output)")
    
    if st.session_state.analysis_result is not None:
        result_df = st.session_state.analysis_result
        query_title_used = st.session_state.get("query_title", "데이터 분석가")
        selected_worknet = st.session_state.get("selected_worknet", "전체")
        
        baseline_top10 = set(result_df.nlargest(10, "title_similarity")["job_id"].tolist())
        rule_top10 = set(result_df.nlargest(10, "rule_similarity")["job_id"].tolist())
        tfidf_top10 = set(result_df.nlargest(10, "tfidf_similarity")["job_id"].tolist())
        
        overlap_baseline_rule = baseline_top10 & rule_top10
        swap_rate_rule = (1 - len(overlap_baseline_rule) / 10) * 100
        
        overlap_baseline_tfidf = baseline_top10 & tfidf_top10
        swap_rate_tfidf = (1 - len(overlap_baseline_tfidf) / 10) * 100
        
        same_title_df = result_df[result_df["job_title"] == query_title_used]
        if len(same_title_df) > 1:
            rule_variance = same_title_df["rule_similarity"].var()
            baseline_variance = same_title_df["title_similarity"].var()
        else:
            rule_variance = 0
            baseline_variance = 0
        
        st.markdown("""
        <div class="kpi-section">
            <div class="kpi-header">📊 KPI 요약</div>
        </div>
        """, unsafe_allow_html=True)
        
        kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
        
        with kpi_col1:
            st.metric(
                label="Top-10 교체율 (Baseline→Rule)",
                value=f"{swap_rate_rule:.0f}%",
                delta=f"{10 - len(overlap_baseline_rule)}개 교체",
                delta_color="normal"
            )
        
        with kpi_col2:
            st.metric(
                label="Top-10 교체율 (Baseline→TF-IDF)",
                value=f"{swap_rate_tfidf:.0f}%",
                delta=f"{10 - len(overlap_baseline_tfidf)}개 교체",
                delta_color="normal"
            )
        
        with kpi_col3:
            if baseline_variance == 0:
                variance_msg = "N/A"
                variance_delta = "동일 직무명 부족"
            else:
                variance_ratio = rule_variance / baseline_variance if baseline_variance > 0 else float('inf')
                variance_msg = f"{rule_variance:.3f}"
                variance_delta = f"Baseline 대비 {variance_ratio:.1f}배"
            
            st.metric(
                label="동일 직무명 내 분산 (Rule)",
                value=variance_msg,
                delta=variance_delta,
                delta_color="off"
            )
        
        st.markdown("""
        <div class="conclusion-box">
            <p>💡 직무명만으로는 구분되지 않는 업무 차이가 역량 기반 비교에서 드러납니다.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <p class="layer-caption">
        • 탐색(워크넷)은 범위를 정하고, 판단(역량)은 유사도를 계산합니다.<br>
        • Baseline은 동일 직무명 내부 순위를 만들기 어렵습니다.
        </p>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        st.caption(f"📍 분석 범위: **{selected_worknet}** | 분석 공고 수: **{len(result_df)}개**")
        
        tab1, tab2, tab3 = st.tabs(["📊 Top-10 비교", "📈 시각화", "🔎 상세 보기"])
        
        with tab1:
            st.markdown("#### 알고리즘별 Top-10 유사 공고")
            st.warning(
                "⚠️ **Baseline 한계**: 직무명 문자열만 비교하므로 동일 직무명 내 순위 생성 불가"
            )
            
            algo_cols = st.columns(3)
            
            if use_baseline:
                with algo_cols[0]:
                    st.markdown("**❌ Baseline (직무명)**")
                    st.caption("동일 직무명 = 동일 유사도")
                    baseline_top = result_df.nlargest(10, "title_similarity")[
                        ["company_name", "job_title", "title_similarity"]
                    ].reset_index(drop=True)
                    baseline_top.index = baseline_top.index + 1
                    baseline_top.columns = ["회사", "직무", "유사도"]
                    
                    def highlight_top3(s):
                        return ['background-color: #F0FDFA' if i < 3 else '' for i in range(len(s))]
                    
                    styled_baseline = baseline_top.style.apply(highlight_top3).format({"유사도": "{:.2f}"})
                    st.dataframe(styled_baseline, use_container_width=True, height=380)
            
            if use_rule:
                with algo_cols[1]:
                    st.markdown("**✅ Rule-based (역량)**")
                    st.caption("기술 스택 기반 세부 순위")
                    rule_top = result_df.nlargest(10, "rule_similarity")[
                        ["company_name", "job_title", "rule_similarity", "common_techs"]
                    ].reset_index(drop=True)
                    rule_top.index = rule_top.index + 1
                    rule_top["핵심기술"] = rule_top["common_techs"].apply(
                        lambda x: ", ".join(x[:3]) if x else "-"
                    )
                    rule_top = rule_top[["company_name", "job_title", "rule_similarity", "핵심기술"]]
                    rule_top.columns = ["회사", "직무", "유사도", "핵심기술"]
                    
                    styled_rule = rule_top.style.apply(highlight_top3).format({"유사도": "{:.2f}"})
                    st.dataframe(styled_rule, use_container_width=True, height=380)
            
            if use_tfidf:
                with algo_cols[2]:
                    st.markdown("**✅ TF-IDF (NLP)**")
                    st.caption("텍스트 전체 맥락 반영")
                    tfidf_top = result_df.nlargest(10, "tfidf_similarity")[
                        ["company_name", "job_title", "tfidf_similarity"]
                    ].reset_index(drop=True)
                    tfidf_top.index = tfidf_top.index + 1
                    tfidf_top.columns = ["회사", "직무", "유사도"]
                    
                    styled_tfidf = tfidf_top.style.apply(highlight_top3).format({"유사도": "{:.2f}"})
                    st.dataframe(styled_tfidf, use_container_width=True, height=380)
            
            st.caption("💡 Baseline과 역량 기반 결과를 비교해보세요. 동일 직무명도 역량에 따라 순위가 달라집니다.")
        
        with tab2:
            st.markdown("#### 시각화")
            
            viz_col1, viz_col2 = st.columns(2)
            
            with viz_col1:
                st.markdown("##### 알고리즘별 유사도 분포")
                
                import matplotlib.pyplot as plt
                import matplotlib
                matplotlib.rcParams['font.family'] = 'DejaVu Sans'
                
                fig, ax = plt.subplots(figsize=(8, 5))
                
                data_to_plot = []
                labels = []
                
                if use_baseline:
                    data_to_plot.append(result_df["title_similarity"].values)
                    labels.append("Baseline\n(Title)")
                if use_rule:
                    data_to_plot.append(result_df["rule_similarity"].values)
                    labels.append("Rule-based\n(Tech)")
                if use_tfidf:
                    data_to_plot.append(result_df["tfidf_similarity"].values)
                    labels.append("TF-IDF\n(NLP)")
                
                if data_to_plot:
                    bp = ax.boxplot(data_to_plot, labels=labels, patch_artist=True)
                    colors = ['#94a3b8', '#0F766E', '#0d9488']
                    for patch, color in zip(bp['boxes'], colors[:len(data_to_plot)]):
                        patch.set_facecolor(color)
                        patch.set_alpha(0.7)
                    
                    ax.set_ylabel("Similarity Score")
                    ax.set_title("Similarity Distribution")
                    ax.grid(axis='y', alpha=0.3)
                
                st.pyplot(fig)
                plt.close()
                
                st.caption("📌 Baseline은 0 또는 1로 극단적 — 역량 기반은 연속 분포로 세밀한 차이 구별 가능")
            
            with viz_col2:
                st.markdown("##### 공고 벡터 2D 투영 (PCA)")
                
                tech_matrix, tech_names = get_tech_one_hot_matrix(result_df)
                
                if tech_matrix.shape[0] > 2 and np.any(tech_matrix):
                    pca = PCA(n_components=2)
                    projected = pca.fit_transform(tech_matrix)
                    
                    fig2, ax2 = plt.subplots(figsize=(8, 5))
                    
                    role_types = result_df["role_type"].unique()
                    colors_map = {
                        "분석": "#0F766E",
                        "리포팅": "#14b8a6",
                        "제품분석": "#0d9488",
                        "파이프라인": "#5eead4"
                    }
                    
                    for role in role_types:
                        mask = result_df["role_type"] == role
                        ax2.scatter(
                            projected[mask, 0],
                            projected[mask, 1],
                            c=colors_map.get(role, "#999999"),
                            label=role,
                            alpha=0.7,
                            s=80
                        )
                    
                    ax2.set_xlabel("PC1")
                    ax2.set_ylabel("PC2")
                    ax2.set_title("Job Postings (Tech Vector)")
                    ax2.legend(title="Role Type", fontsize=8)
                    ax2.grid(alpha=0.3)
                    
                    st.pyplot(fig2)
                    plt.close()
                    
                    st.caption("📌 동일 직무명도 역량 기반으로 보면 다른 클러스터로 분리 — 직무명은 업무 성격을 대표하지 못함")
                else:
                    st.warning("PCA 시각화를 위한 데이터가 충분하지 않습니다.")
            
            st.markdown("##### 기술 빈도 Top 10")
            tech_freq = get_tech_frequency(result_df)
            
            if tech_freq:
                top_techs = dict(list(tech_freq.items())[:10])
                
                fig3, ax3 = plt.subplots(figsize=(10, 4))
                bars = ax3.barh(list(top_techs.keys())[::-1], list(top_techs.values())[::-1], color='#0F766E')
                ax3.set_xlabel("Frequency")
                ax3.set_title("Top 10 Tech Skills")
                ax3.grid(axis='x', alpha=0.3)
                
                for bar, val in zip(bars, list(top_techs.values())[::-1]):
                    ax3.text(val + 0.3, bar.get_y() + bar.get_height()/2, str(val), va='center')
                
                st.pyplot(fig3)
                plt.close()
                
                st.caption("📌 실제 요구 기술 역량 분포 — 직무명에서는 드러나지 않지만 역량 분석의 핵심 근거")
        
        with tab3:
            st.markdown("#### 공고 상세 보기")
            
            selected_job = st.selectbox(
                "공고 선택",
                options=result_df["job_id"].tolist(),
                format_func=lambda x: f"{x} - {result_df[result_df['job_id']==x]['company_name'].values[0]} ({result_df[result_df['job_id']==x]['job_title'].values[0]})"
            )
            
            if selected_job:
                job_row = result_df[result_df["job_id"] == selected_job].iloc[0]
                
                detail_col1, detail_col2 = st.columns(2)
                
                with detail_col1:
                    st.markdown("**📄 원문 (Job Description)**")
                    st.text_area(
                        "원문",
                        value=job_row["job_description"],
                        height=200,
                        disabled=True,
                        label_visibility="collapsed"
                    )
                    
                    st.markdown("**🔧 추출된 기술 (Tech Mentions)**")
                    techs = extract_tech_mentions(job_row["job_description"])
                    if techs:
                        st.write(", ".join(techs))
                    else:
                        st.write("-")
                    
                    st.markdown("**🏷️ 워크넷 분류 (탐색용)**")
                    st.caption(f"{job_row.get('worknet_category_name', 'N/A')}")
                
                with detail_col2:
                    st.markdown("**📋 Action-Object-Tool 구조**")
                    aot = extract_action_object_tool(job_row["job_description"])
                    if aot:
                        aot_df = pd.DataFrame(aot)
                        st.dataframe(aot_df, use_container_width=True)
                    else:
                        st.write("추출된 구조가 없습니다.")
                    
                    st.markdown("**💡 유사도 분석 결과**")
                    st.write(f"- **Baseline (직무명)**: {job_row['title_similarity']:.2f}")
                    st.write(f"- **Rule-based (역량)**: {job_row['rule_similarity']:.2f}")
                    st.write(f"- **TF-IDF (NLP)**: {job_row['tfidf_similarity']:.2f}")
                    
                    if job_row["common_techs"]:
                        st.markdown("**🔗 공통 기술 (유사 근거)**")
                        st.write(", ".join(job_row["common_techs"]))
                    
                    st.markdown("**📝 유사도 설명**")
                    if job_row["rule_similarity"] > job_row["title_similarity"]:
                        st.success(
                            f"역량 기반에서 더 높은 유사도({job_row['rule_similarity']:.2f})를 보입니다. "
                            f"공통 기술: {', '.join(job_row['common_techs'][:3]) if job_row['common_techs'] else '-'}"
                        )
                    elif job_row["title_similarity"] > job_row["rule_similarity"]:
                        st.warning(
                            f"직무명 기반에서 더 높은 유사도({job_row['title_similarity']:.2f})를 보입니다. "
                            "그러나 실제 역량은 다를 수 있습니다."
                        )
                    else:
                        st.info("직무명 기반과 역량 기반 유사도가 비슷합니다.")
    
    else:
        st.markdown("""
        <div style="
            background-color: #f8f9fa;
            padding: 40px;
            border-radius: 12px;
            text-align: center;
            border: 1px solid #e9ecef;
        ">
            <h3 style="color: #495057;">👈 왼쪽 패널에서 시작하세요</h3>
            <p style="color: #6c757d;"><strong>3단계로 분석을 진행합니다:</strong></p>
            <ol style="text-align: left; max-width: 400px; margin: 0 auto; color: #495057;">
                <li><strong>STEP 1</strong>: 워크넷 직무군 선택</li>
                <li><strong>STEP 2</strong>: 검색 직무명 및 알고리즘 선택</li>
                <li><strong>STEP 3</strong>: 더미생성 → 분석실행</li>
            </ol>
            <p style="margin-top: 16px; color: #868e96; font-size: 0.9rem;">
                결과 화면에서 <strong>직무명 기반 vs 역량 기반</strong>의 차이를 확인하세요.
            </p>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")
st.caption(
    "PoC 한계: 더미 데이터(40개) 사용. 실제 채용 시장의 다양성을 충분히 반영하지 못할 수 있음. "
    "워크넷 분류는 PoC용 더미 taxonomy. LLM 기반 분석은 본 PoC 범위 외."
)
