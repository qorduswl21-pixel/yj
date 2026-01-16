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

st.set_page_config(
    page_title="채용공고 역량 기반 유사도 분석 PoC",
    page_icon="📊",
    layout="wide"
)

st.title("📊 채용공고 역량 기반 유사도 분석 PoC")

st.info(
    "**본 데모는 직무 자동 분류가 아니라, "
    "공고 텍스트에서 추출한 역량 프로필이 "
    "직무명 대비 유사도 판단을 어떻게 바꾸는지 보여줍니다.**"
)

if "dummy_data" not in st.session_state:
    st.session_state.dummy_data = None
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "tfidf_matrix" not in st.session_state:
    st.session_state.tfidf_matrix = None

left_col, right_col = st.columns([1, 2])

with left_col:
    st.subheader("📥 입력 (Input)")
    
    query_title = st.text_input(
        "검색 직무명",
        value="데이터 분석가",
        help="유사한 공고를 찾을 기준 직무명"
    )
    
    query_text = st.text_area(
        "공고 텍스트 (선택)",
        placeholder="분석할 채용 공고 텍스트를 붙여넣으세요. 비워두면 더미 데이터의 첫 번째 공고를 사용합니다.",
        height=150
    )
    
    st.markdown("**비교 알고리즘 선택:**")
    use_baseline = st.checkbox("Baseline: Title-only (직무명 기반)", value=True)
    use_rule = st.checkbox("Rule-based: 기술 키워드 가중치 (역량 기반)", value=True)
    use_tfidf = st.checkbox("NLP-based: TF-IDF (역량 기반)", value=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🎲 더미데이터 생성", use_container_width=True):
            st.session_state.dummy_data = generate_dummy_data(40)
            st.session_state.analysis_result = None
            st.success("40개의 더미 채용공고가 생성되었습니다!")
    
    with col2:
        if st.button("🔍 분석 실행", use_container_width=True):
            if st.session_state.dummy_data is None:
                st.error("먼저 더미데이터를 생성해주세요.")
            elif not (use_baseline or use_rule or use_tfidf):
                st.error("최소 하나의 알고리즘을 선택해주세요.")
            else:
                df = st.session_state.dummy_data
                
                if query_text.strip():
                    query_desc = query_text.strip()
                else:
                    query_desc = df.iloc[0]["job_description"]
                
                with st.spinner("분석 중..."):
                    result_df, tfidf_matrix = calculate_all_similarities(
                        df, query_desc, query_title
                    )
                    st.session_state.analysis_result = result_df
                    st.session_state.tfidf_matrix = tfidf_matrix
                    st.session_state.query_desc = query_desc
                
                st.success("분석이 완료되었습니다!")
    
    if st.session_state.dummy_data is not None:
        st.markdown("---")
        st.subheader("📋 생성된 더미 데이터")
        st.dataframe(
            st.session_state.dummy_data[["job_id", "company_name", "job_title", "posted_date"]],
            height=200,
            use_container_width=True
        )

with right_col:
    st.subheader("📤 출력 (Output)")
    
    if st.session_state.analysis_result is not None:
        result_df = st.session_state.analysis_result
        
        tab1, tab2, tab3 = st.tabs(["📊 유사도 비교", "📈 시각화", "🔎 상세 보기"])
        
        with tab1:
            st.markdown("### 알고리즘별 Top-10 유사 공고 비교")
            
            algo_cols = st.columns(3)
            
            if use_baseline:
                with algo_cols[0]:
                    st.markdown("**Baseline (직무명)**")
                    baseline_top = result_df.nlargest(10, "title_similarity")[
                        ["company_name", "job_title", "title_similarity"]
                    ].reset_index(drop=True)
                    baseline_top.columns = ["회사", "직무", "유사도"]
                    baseline_top["유사도"] = baseline_top["유사도"].apply(lambda x: f"{x:.2f}")
                    st.dataframe(baseline_top, use_container_width=True, height=400)
            
            if use_rule:
                with algo_cols[1]:
                    st.markdown("**Rule-based (역량 기반)**")
                    rule_top = result_df.nlargest(10, "rule_similarity")[
                        ["company_name", "job_title", "rule_similarity", "common_techs"]
                    ].reset_index(drop=True)
                    rule_top["핵심기술"] = rule_top["common_techs"].apply(
                        lambda x: ", ".join(x[:3]) if x else "-"
                    )
                    rule_top = rule_top[["company_name", "job_title", "rule_similarity", "핵심기술"]]
                    rule_top.columns = ["회사", "직무", "유사도", "핵심기술"]
                    rule_top["유사도"] = rule_top["유사도"].apply(lambda x: f"{x:.2f}")
                    st.dataframe(rule_top, use_container_width=True, height=400)
            
            if use_tfidf:
                with algo_cols[2]:
                    st.markdown("**TF-IDF (역량 기반)**")
                    tfidf_top = result_df.nlargest(10, "tfidf_similarity")[
                        ["company_name", "job_title", "tfidf_similarity"]
                    ].reset_index(drop=True)
                    tfidf_top.columns = ["회사", "직무", "유사도"]
                    tfidf_top["유사도"] = tfidf_top["유사도"].apply(lambda x: f"{x:.2f}")
                    st.dataframe(tfidf_top, use_container_width=True, height=400)
        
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
                            "실제 역량은 다를 수 있습니다."
                        )
                    else:
                        st.info("직무명 기반과 역량 기반 유사도가 비슷합니다.")
    
    else:
        st.markdown(
            """
            <div style="
                background-color: #f0f2f6;
                padding: 50px;
                border-radius: 10px;
                text-align: center;
                margin: 50px 0;
            ">
                <h3>👈 왼쪽 패널에서 시작하세요</h3>
                <p><strong>2단계로 간단하게 분석할 수 있습니다:</strong></p>
                <ol style="text-align: left; max-width: 400px; margin: 0 auto;">
                    <li><strong>더미데이터 생성</strong> 버튼 클릭</li>
                    <li><strong>분석 실행</strong> 버튼 클릭</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True
        )

st.markdown("---")
st.caption(
    "PoC 한계: 본 데모는 더미 데이터(40개)를 사용하며, 실제 채용 시장의 다양성을 충분히 반영하지 못할 수 있습니다. "
    "LLM 기반 분석은 본 PoC 범위에 포함되지 않습니다."
)
