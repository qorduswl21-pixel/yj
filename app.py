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
    page_title="스킬루트 | 원하는 직무의 요구 역량 한눈에 보기",
    page_icon="🎯",
    layout="wide"
)

st.title("🎯 스킬루트")
st.markdown("### 원하는 직무의 요구 역량 한눈에 보기")

st.info(
    "**공고에서 공통 역량을 모읍니다.** "
    "직무명만으로는 알 수 없는 실제 요구 역량을 "
    "채용 공고에서 추출하여 비교해보세요."
)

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
    st.subheader("📥 입력 (Input)")
    
    st.markdown("---")
    st.markdown("#### 🔍 STEP 1: 탐색 범위 설정")
    st.caption("워크넷 직무 분류를 활용하여 분석할 공고 범위를 지정합니다.")
    
    main_categories = get_main_categories()
    selected_main = st.selectbox(
        "워크넷 대분류",
        options=["전체"] + main_categories,
        index=0,
        help="워크넷 직무 분류는 '탐색 범위'로만 사용됩니다. 유사도 판단에는 영향을 주지 않습니다."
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
    
    st.markdown("---")
    st.markdown("#### 📝 STEP 2: 분석 설정")
    st.caption("검색할 직무명과 비교 알고리즘을 선택합니다.")
    
    query_title = st.text_input(
        "검색 직무명",
        value="데이터 분석가",
        help="유사한 공고를 찾을 기준 직무명"
    )
    
    query_text = st.text_area(
        "공고 텍스트 (선택)",
        placeholder="분석할 채용 공고 텍스트를 붙여넣으세요. 비워두면 필터된 데이터의 첫 번째 공고를 사용합니다.",
        height=120
    )
    
    st.markdown("**비교 알고리즘 선택:**")
    use_baseline = st.checkbox(
        "Baseline: Title-only (직무명만 비교)", 
        value=True,
        help="직무명 문자열만 비교 — 실제 업무 내용을 전혀 반영하지 못함"
    )
    use_rule = st.checkbox(
        "Rule-based: 기술 키워드 가중치 (역량 기반)", 
        value=True,
        help="공고에서 추출한 기술 스택을 기반으로 유사도 계산"
    )
    use_tfidf = st.checkbox(
        "NLP-based: TF-IDF (역량 기반)", 
        value=True,
        help="공고 전체 텍스트의 단어 빈도 기반 유사도 계산"
    )
    
    st.markdown("---")
    st.markdown("#### ▶️ STEP 3: 실행")
    st.caption("더미 데이터를 생성하고 분석을 실행합니다.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🎲 더미데이터 생성", use_container_width=True):
            st.session_state.dummy_data = generate_dummy_data(40)
            st.session_state.analysis_result = None
            st.session_state.filtered_data = None
            st.success("40개의 더미 채용공고가 생성되었습니다!")
            
            main_counts = st.session_state.dummy_data['worknet_main'].value_counts()
            dist_text = " | ".join([f"{k}: {v}개" for k, v in main_counts.items()])
            st.caption(f"📊 대분류별 분포: {dist_text}")
    
    with col2:
        if st.button("🔍 분석 실행", use_container_width=True):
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
                    
                    st.success("분석이 완료되었습니다!")
    
    if st.session_state.dummy_data is not None:
        st.markdown("---")
        st.subheader("📋 생성된 더미 데이터")
        
        display_df = st.session_state.dummy_data
        if selected_main != "전체":
            display_df = display_df[display_df["worknet_main"] == selected_main]
            if selected_sub != "전체":
                display_df = display_df[display_df["worknet_sub"] == selected_sub]
        
        st.caption(f"📌 선택된 범위 내 공고 수: **{len(display_df)}개** / 전체 {len(st.session_state.dummy_data)}개")
        
        st.dataframe(
            display_df[["job_id", "company_name", "job_title", "worknet_category_name"]],
            height=180,
            use_container_width=True
        )

with right_col:
    st.subheader("📤 출력 (Output)")
    
    if st.session_state.analysis_result is not None:
        result_df = st.session_state.analysis_result
        query_title_used = st.session_state.get("query_title", "데이터 분석가")
        selected_worknet = st.session_state.get("selected_worknet", "전체")
        
        st.markdown(
            """
            <div style="
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 15px 20px;
                border-radius: 10px;
                margin-bottom: 20px;
            ">
                <h4 style="color: white; margin: 0 0 10px 0;">🏗️ 레이어 역할 선언</h4>
                <p style="color: white; margin: 0; font-size: 14px;">
                    <strong>① 워크넷 직무 분류</strong>: 탐색을 위한 상위 구조(필터/범위)로만 사용<br>
                    <strong>② 유사도 판단</strong>: 공고 텍스트 기반 역량으로만 수행 (워크넷 분류는 정답 라벨 아님)
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown("## 🎯 역량 분석 요약")
        st.caption(f"📍 분석 범위: **{selected_worknet}** | 분석 공고 수: **{len(result_df)}개**")
        st.markdown("---")
        
        baseline_top10 = set(result_df.nlargest(10, "title_similarity")["job_id"].tolist())
        rule_top10 = set(result_df.nlargest(10, "rule_similarity")["job_id"].tolist())
        tfidf_top10 = set(result_df.nlargest(10, "tfidf_similarity")["job_id"].tolist())
        
        baseline_only = baseline_top10 - rule_top10
        rule_only = rule_top10 - baseline_top10
        swap_rate = len(rule_only) / 10 * 100
        
        rule_top10_df = result_df[result_df["job_id"].isin(rule_top10)]
        diff_title_in_rule = len(rule_top10_df[rule_top10_df["job_title"] != query_title_used])
        diff_title_rate = diff_title_in_rule / 10 * 100
        
        same_title_df = result_df[result_df["job_title"] == query_title_used]
        if len(same_title_df) > 1:
            rule_variance = same_title_df["rule_similarity"].var()
            baseline_variance = same_title_df["title_similarity"].var()
        else:
            rule_variance = 0
            baseline_variance = 0
        
        kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
        
        with kpi_col1:
            st.metric(
                label="Top-10 공고 교체율",
                value=f"{swap_rate:.0f}%",
                delta=f"{len(rule_only)}개 신규 진입",
                delta_color="normal"
            )
            st.caption(
                "역량 기반 분석 시, Baseline과 다른 공고가 추천됨 → "
                "**직무명만으로는 놓치는 유사 공고가 존재**"
            )
        
        with kpi_col2:
            st.metric(
                label="역량 기반 Top-10 내 타직무명 비율",
                value=f"{diff_title_rate:.0f}%",
                delta=f"{diff_title_in_rule}개 타직무명",
                delta_color="normal"
            )
            st.caption(
                "직무명이 달라도 역량이 유사하면 추천됨 → "
                "**직무명이 실제 업무를 대표하지 못함**"
            )
        
        with kpi_col3:
            if baseline_variance == 0:
                variance_msg = "N/A"
                variance_delta = None
            else:
                variance_ratio = rule_variance / baseline_variance if baseline_variance > 0 else float('inf')
                variance_msg = f"{rule_variance:.3f}"
                variance_delta = f"Baseline 대비 {variance_ratio:.1f}배"
            
            st.metric(
                label="동일 직무명 내 역량 유사도 분산",
                value=variance_msg,
                delta=variance_delta,
                delta_color="off"
            )
            st.caption(
                "같은 직무명이라도 역량 유사도는 다양함 → "
                "**'같은 직무명 = 같은 업무' 가정은 틀림**"
            )
        
        st.markdown("---")
        
        st.success(
            "**📌 핵심 인사이트**: 직무명만으로는 실제 업무 유사성을 판단하기 어렵습니다. "
            "역량 기반 접근은 직무명이 같아도 다른 역할을, "
            "직무명이 달라도 유사한 역할을 구별해냅니다."
        )
        
        st.markdown("---")
        
        tab1, tab2, tab3 = st.tabs(["📊 Top-10 비교", "📈 시각화", "🔎 상세 보기"])
        
        with tab1:
            st.markdown("### 알고리즘별 Top-10 유사 공고 비교")
            st.warning(
                "⚠️ **Baseline(직무명 기반)의 근본적 한계**: "
                "직무명 문자열만 비교하므로, **동일 직무명 내에서는 순위를 매길 수 없습니다.** "
                "같은 직무명을 가진 공고들은 모두 동일한 유사도(1.0)를 가지며, "
                "이는 분류 수준의 기준일 뿐 세부적인 유사도 판단이 불가능합니다."
            )
            
            algo_cols = st.columns(3)
            
            if use_baseline:
                with algo_cols[0]:
                    st.markdown("**❌ Baseline (직무명)**")
                    st.caption("직무명만 비교 — 내부 순위 생성 불가")
                    baseline_top = result_df.nlargest(10, "title_similarity")[
                        ["company_name", "job_title", "title_similarity"]
                    ].reset_index(drop=True)
                    baseline_top.columns = ["회사", "직무", "유사도"]
                    baseline_top["유사도"] = baseline_top["유사도"].apply(lambda x: f"{x:.2f}")
                    st.dataframe(baseline_top, use_container_width=True, height=380)
            
            if use_rule:
                with algo_cols[1]:
                    st.markdown("**✅ Rule-based (역량 기반)**")
                    st.caption("기술 스택 기반 — 세부 순위 생성 가능")
                    rule_top = result_df.nlargest(10, "rule_similarity")[
                        ["company_name", "job_title", "rule_similarity", "common_techs"]
                    ].reset_index(drop=True)
                    rule_top["핵심기술"] = rule_top["common_techs"].apply(
                        lambda x: ", ".join(x[:3]) if x else "-"
                    )
                    rule_top = rule_top[["company_name", "job_title", "rule_similarity", "핵심기술"]]
                    rule_top.columns = ["회사", "직무", "유사도", "핵심기술"]
                    rule_top["유사도"] = rule_top["유사도"].apply(lambda x: f"{x:.2f}")
                    st.dataframe(rule_top, use_container_width=True, height=380)
            
            if use_tfidf:
                with algo_cols[2]:
                    st.markdown("**✅ TF-IDF (역량 기반)**")
                    st.caption("텍스트 전체 분석 — 맥락 반영")
                    tfidf_top = result_df.nlargest(10, "tfidf_similarity")[
                        ["company_name", "job_title", "tfidf_similarity"]
                    ].reset_index(drop=True)
                    tfidf_top.columns = ["회사", "직무", "유사도"]
                    tfidf_top["유사도"] = tfidf_top["유사도"].apply(lambda x: f"{x:.2f}")
                    st.dataframe(tfidf_top, use_container_width=True, height=380)
            
            st.markdown("---")
            st.info(
                "💡 **해석 가이드**: Baseline 결과와 역량 기반 결과를 비교해보세요. "
                "동일한 직무명을 가진 공고들이 Baseline에서는 높은 유사도를 보이지만, "
                "역량 기반에서는 실제 업무 내용에 따라 순위가 달라집니다."
            )
        
        with tab2:
            st.markdown("### 시각화")
            
            viz_col1, viz_col2 = st.columns(2)
            
            with viz_col1:
                st.markdown("#### 알고리즘별 유사도 분포")
                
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
                    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
                    for patch, color in zip(bp['boxes'], colors[:len(data_to_plot)]):
                        patch.set_facecolor(color)
                        patch.set_alpha(0.7)
                    
                    ax.set_ylabel("Similarity Score")
                    ax.set_title("Similarity Distribution by Algorithm")
                    ax.grid(axis='y', alpha=0.3)
                
                st.pyplot(fig)
                plt.close()
                
                st.caption(
                    "📌 **이 그래프가 증명하는 것**: Baseline(직무명)은 유사도가 0 또는 1로 극단적으로 나뉘어 "
                    "세밀한 유사도 판단이 불가능합니다. 반면 역량 기반은 연속적인 분포를 보여 "
                    "공고 간 미세한 차이를 구별할 수 있습니다."
                )
            
            with viz_col2:
                st.markdown("#### 공고 벡터 2D 투영 (PCA)")
                
                tech_matrix, tech_names = get_tech_one_hot_matrix(result_df)
                
                if tech_matrix.shape[0] > 2 and np.any(tech_matrix):
                    pca = PCA(n_components=2)
                    projected = pca.fit_transform(tech_matrix)
                    
                    fig2, ax2 = plt.subplots(figsize=(8, 5))
                    
                    role_types = result_df["role_type"].unique()
                    colors_map = {
                        "분석": "#FF6B6B",
                        "리포팅": "#4ECDC4",
                        "제품분석": "#45B7D1",
                        "파이프라인": "#96CEB4"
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
                    ax2.set_title("Job Postings in 2D (Tech Vector PCA)")
                    ax2.legend(title="Role Type")
                    ax2.grid(alpha=0.3)
                    
                    st.pyplot(fig2)
                    plt.close()
                    
                    st.caption(
                        "📌 **이 그래프가 증명하는 것**: 동일한 '데이터 분석가' 직무명을 가진 공고들도 "
                        "역량 기반으로 보면 분석/리포팅/제품분석/파이프라인 등 서로 다른 클러스터로 분리됩니다. "
                        "**직무명은 업무 성격을 대표하지 못합니다.**"
                    )
                else:
                    st.warning("PCA 시각화를 위한 데이터가 충분하지 않습니다.")
            
            st.markdown("#### 기술 빈도 Top 10")
            tech_freq = get_tech_frequency(result_df)
            
            if tech_freq:
                top_techs = dict(list(tech_freq.items())[:10])
                
                fig3, ax3 = plt.subplots(figsize=(10, 4))
                bars = ax3.barh(list(top_techs.keys())[::-1], list(top_techs.values())[::-1], color='#45B7D1')
                ax3.set_xlabel("Frequency")
                ax3.set_title("Top 10 Tech Skills Mentioned")
                ax3.grid(axis='x', alpha=0.3)
                
                for bar, val in zip(bars, list(top_techs.values())[::-1]):
                    ax3.text(val + 0.3, bar.get_y() + bar.get_height()/2, str(val), va='center')
                
                st.pyplot(fig3)
                plt.close()
                
                st.caption(
                    "📌 **이 그래프가 증명하는 것**: 채용 공고에서 실제로 요구하는 기술 역량의 분포입니다. "
                    "이러한 기술 정보는 직무명에서는 전혀 드러나지 않지만, "
                    "역량 기반 분석에서는 핵심 유사도 판단 근거가 됩니다."
                )
        
        with tab3:
            st.markdown("### 공고 상세 보기")
            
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
                            f"역량 기반 분석에서 더 높은 유사도({job_row['rule_similarity']:.2f})를 보입니다. "
                            f"공통 기술: {', '.join(job_row['common_techs'][:3]) if job_row['common_techs'] else '-'}"
                        )
                    elif job_row["title_similarity"] > job_row["rule_similarity"]:
                        st.warning(
                            f"직무명 기반에서 더 높은 유사도({job_row['title_similarity']:.2f})를 보입니다. "
                            "그러나 실제 역량은 다를 수 있습니다 — 직무명의 한계입니다."
                        )
                    else:
                        st.info("직무명 기반과 역량 기반 유사도가 비슷합니다.")
    
    else:
        st.markdown(
            """
            <div style="
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 15px 20px;
                border-radius: 10px;
                margin-bottom: 20px;
            ">
                <h4 style="color: white; margin: 0 0 10px 0;">🏗️ 레이어 역할 선언</h4>
                <p style="color: white; margin: 0; font-size: 14px;">
                    <strong>① 워크넷 직무 분류</strong>: 탐색을 위한 상위 구조(필터/범위)로만 사용<br>
                    <strong>② 유사도 판단</strong>: 공고 텍스트 기반 역량으로만 수행 (워크넷 분류는 정답 라벨 아님)
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown(
            """
            <div style="
                background-color: #f0f2f6;
                padding: 50px;
                border-radius: 10px;
                text-align: center;
                margin: 20px 0;
            ">
                <h3>👈 왼쪽 패널에서 시작하세요</h3>
                <p><strong>3단계로 분석을 진행합니다:</strong></p>
                <ol style="text-align: left; max-width: 500px; margin: 0 auto;">
                    <li><strong>STEP 1</strong>: 워크넷 직무군 선택 (탐색 범위 설정)</li>
                    <li><strong>STEP 2</strong>: 검색 직무명 및 알고리즘 선택</li>
                    <li><strong>STEP 3</strong>: 더미데이터 생성 → 분석 실행</li>
                </ol>
                <p style="margin-top: 20px; color: #666;">
                    결과 화면에서 <strong>직무명 기반 vs 역량 기반</strong>의<br>
                    유사도 판단 차이를 한눈에 확인할 수 있습니다.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

st.markdown("---")
st.caption(
    "PoC 한계: 본 데모는 더미 데이터(40개)를 사용하며, 실제 채용 시장의 다양성을 충분히 반영하지 못할 수 있습니다. "
    "워크넷 분류는 PoC용 더미 taxonomy이며, 실제 워크넷 API와 연동되지 않습니다. "
    "LLM 기반 분석은 본 PoC 범위에 포함되지 않습니다."
)
