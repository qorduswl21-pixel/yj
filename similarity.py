import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import PCA
from extract import extract_tech_mentions, get_tech_vector, get_all_tech_names, TECH_WEIGHTS


def title_similarity(title1: str, title2: str) -> float:
    if title1 == title2:
        return 1.0
    
    t1_words = set(title1.replace(" ", ""))
    t2_words = set(title2.replace(" ", ""))
    
    if not t1_words or not t2_words:
        return 0.0
    
    intersection = len(t1_words & t2_words)
    union = len(t1_words | t2_words)
    
    return intersection / union if union > 0 else 0.0


def rule_based_similarity(desc1: str, desc2: str) -> Tuple[float, List[str]]:
    techs1 = set(extract_tech_mentions(desc1))
    techs2 = set(extract_tech_mentions(desc2))
    
    if not techs1 and not techs2:
        return 0.0, []
    
    common_techs = techs1 & techs2
    
    vec1 = get_tech_vector(list(techs1))
    vec2 = get_tech_vector(list(techs2))
    
    all_techs = get_all_tech_names()
    v1 = np.array([vec1.get(t, 0) for t in all_techs])
    v2 = np.array([vec2.get(t, 0) for t in all_techs])
    
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0, list(common_techs)
    
    similarity = np.dot(v1, v2) / (norm1 * norm2)
    
    return float(similarity), list(common_techs)


def tfidf_similarity(descriptions: List[str], query_idx: int = 0) -> Tuple[np.ndarray, np.ndarray]:
    vectorizer = TfidfVectorizer(
        max_features=500,
        ngram_range=(1, 2),
        min_df=1
    )
    
    tfidf_matrix = vectorizer.fit_transform(descriptions)
    
    query_vector = tfidf_matrix[query_idx:query_idx+1]
    similarities = cosine_similarity(query_vector, tfidf_matrix).flatten()
    
    return similarities, tfidf_matrix.toarray()


def calculate_all_similarities(
    df: pd.DataFrame,
    query_description: str,
    query_title: str = "데이터 분석가"
) -> pd.DataFrame:
    descriptions = df["job_description"].tolist()
    titles = df["job_title"].tolist()
    
    title_sims = []
    rule_sims = []
    common_techs_list = []
    
    for i, (desc, title) in enumerate(zip(descriptions, titles)):
        title_sim = title_similarity(query_title, title)
        title_sims.append(title_sim)
        
        rule_sim, common_techs = rule_based_similarity(query_description, desc)
        rule_sims.append(rule_sim)
        common_techs_list.append(common_techs)
    
    all_descs = [query_description] + descriptions
    tfidf_sims, tfidf_matrix = tfidf_similarity(all_descs, query_idx=0)
    tfidf_sims = tfidf_sims[1:]
    
    result_df = df.copy()
    result_df["title_similarity"] = title_sims
    result_df["rule_similarity"] = rule_sims
    result_df["tfidf_similarity"] = tfidf_sims
    result_df["common_techs"] = common_techs_list
    
    return result_df, tfidf_matrix


def get_pca_projection(tfidf_matrix: np.ndarray) -> np.ndarray:
    pca = PCA(n_components=2)
    projected = pca.fit_transform(tfidf_matrix)
    return projected


def get_tech_one_hot_matrix(df: pd.DataFrame) -> Tuple[np.ndarray, List[str]]:
    all_techs = get_all_tech_names()
    matrix = []
    
    for desc in df["job_description"]:
        techs = extract_tech_mentions(desc)
        row = [TECH_WEIGHTS.get(t, 1.0) if t in techs else 0.0 for t in all_techs]
        matrix.append(row)
    
    return np.array(matrix), all_techs


def get_tech_frequency(df: pd.DataFrame) -> Dict[str, int]:
    freq = {}
    
    for desc in df["job_description"]:
        techs = extract_tech_mentions(desc)
        for tech in techs:
            freq[tech] = freq.get(tech, 0) + 1
    
    return dict(sorted(freq.items(), key=lambda x: x[1], reverse=True))


if __name__ == "__main__":
    from dummy_data import generate_dummy_data
    
    df = generate_dummy_data(10)
    query = df.iloc[0]["job_description"]
    
    result_df, tfidf_matrix = calculate_all_similarities(df, query)
    
    print("Title similarities:", result_df["title_similarity"].tolist())
    print("Rule similarities:", result_df["rule_similarity"].tolist())
    print("TF-IDF similarities:", result_df["tfidf_similarity"].tolist())
