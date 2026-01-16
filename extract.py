import re
from typing import List, Dict, Tuple

TECH_KEYWORDS = {
    "sql": "SQL",
    "python": "Python",
    "r": "R",
    "excel": "Excel",
    "tableau": "Tableau",
    "power bi": "Power BI",
    "powerbi": "Power BI",
    "looker": "Looker",
    "google analytics": "Google Analytics",
    "ga4": "GA4",
    "amplitude": "Amplitude",
    "mixpanel": "Mixpanel",
    "redash": "Redash",
    "databricks": "Databricks",
    "spark": "Spark",
    "airflow": "Airflow",
    "etl": "ETL",
    "bigquery": "BigQuery",
    "big query": "BigQuery",
    "a/b 테스트": "A/B Test",
    "a/b테스트": "A/B Test",
    "ab 테스트": "A/B Test",
    "ab테스트": "A/B Test",
    "통계분석": "통계분석",
    "통계 분석": "통계분석",
    "퍼널분석": "퍼널분석",
    "퍼널 분석": "퍼널분석",
    "리텐션": "리텐션분석",
    "hadoop": "Hadoop",
    "hive": "Hive",
    "kafka": "Kafka",
    "mysql": "MySQL",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",
    "aws": "AWS",
    "gcp": "GCP",
    "azure": "Azure",
    "java": "Java",
    "node.js": "Node.js",
    "nodejs": "Node.js",
    "spring": "Spring",
    "django": "Django",
    "react": "React",
    "vue.js": "Vue.js",
    "vuejs": "Vue.js",
    "typescript": "TypeScript",
    "javascript": "JavaScript",
    "next.js": "Next.js",
    "nextjs": "Next.js",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "ci/cd": "CI/CD",
    "terraform": "Terraform",
    "jenkins": "Jenkins",
    "restful api": "RESTful API",
    "rest api": "RESTful API",
    "api": "API",
    "마이크로서비스": "마이크로서비스",
    "google ads": "Google Ads",
    "facebook ads": "Facebook Ads",
    "네이버 광고": "네이버 광고",
    "appsflyer": "AppsFlyer",
    "braze": "Braze",
    "figma": "Figma",
    "adobe": "Adobe Creative",
    "canva": "Canva",
    "wordpress": "WordPress",
    "이메일 마케팅": "이메일 마케팅",
    "카카오 알림톡": "카카오 알림톡",
    "roas": "ROAS",
    "crm": "CRM",
    "sns": "SNS"
}

TECH_WEIGHTS = {
    "SQL": 1.5,
    "Python": 1.5,
    "R": 1.2,
    "Excel": 0.8,
    "Tableau": 1.3,
    "Power BI": 1.3,
    "Looker": 1.2,
    "Google Analytics": 1.0,
    "GA4": 1.0,
    "Amplitude": 1.2,
    "Mixpanel": 1.2,
    "Redash": 1.0,
    "Databricks": 1.4,
    "Spark": 1.4,
    "Airflow": 1.3,
    "ETL": 1.2,
    "BigQuery": 1.3,
    "A/B Test": 1.3,
    "통계분석": 1.2,
    "퍼널분석": 1.2,
    "리텐션분석": 1.2,
    "Hadoop": 1.3,
    "Hive": 1.2,
    "Kafka": 1.3,
    "MySQL": 1.0,
    "PostgreSQL": 1.0,
    "MongoDB": 1.0,
    "AWS": 1.1,
    "GCP": 1.1,
    "Azure": 1.1,
    "Java": 1.4,
    "Node.js": 1.4,
    "Spring": 1.3,
    "Django": 1.3,
    "React": 1.4,
    "Vue.js": 1.3,
    "TypeScript": 1.3,
    "JavaScript": 1.2,
    "Next.js": 1.3,
    "Docker": 1.4,
    "Kubernetes": 1.5,
    "CI/CD": 1.3,
    "Terraform": 1.3,
    "Jenkins": 1.2,
    "RESTful API": 1.2,
    "API": 1.0,
    "마이크로서비스": 1.3,
    "Google Ads": 1.3,
    "Facebook Ads": 1.3,
    "네이버 광고": 1.2,
    "AppsFlyer": 1.2,
    "Braze": 1.2,
    "Figma": 1.1,
    "Adobe Creative": 1.1,
    "Canva": 0.9,
    "WordPress": 1.0,
    "이메일 마케팅": 1.1,
    "카카오 알림톡": 1.1,
    "ROAS": 1.2,
    "CRM": 1.2,
    "SNS": 1.0
}

ACTION_KEYWORDS = [
    "분석", "추출", "설계", "구축", "개발", "운영", "관리", "생성",
    "모델링", "시각화", "자동화", "최적화", "측정", "예측", "도출",
    "기획", "실행", "배포", "통합", "협업"
]

OBJECT_KEYWORDS = [
    "데이터", "지표", "대시보드", "리포트", "파이프라인", "시스템",
    "유저", "고객", "매출", "전환율", "KPI", "성과", "트래픽",
    "서버", "API", "웹", "앱", "캠페인", "광고", "콘텐츠", "브랜드"
]


def extract_tech_mentions(text: str) -> List[str]:
    text_lower = text.lower()
    found_techs = set()
    
    for keyword, normalized in TECH_KEYWORDS.items():
        if keyword in text_lower:
            found_techs.add(normalized)
    
    return list(found_techs)


def extract_action_object_tool(text: str) -> List[Dict[str, str]]:
    results = []
    sentences = re.split(r'[.•\n]', text)
    
    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) < 5:
            continue
        
        action = None
        obj = None
        tool = None
        
        for act in ACTION_KEYWORDS:
            if act in sentence:
                action = act
                break
        
        for o in OBJECT_KEYWORDS:
            if o in sentence:
                obj = o
                break
        
        techs = extract_tech_mentions(sentence)
        if techs:
            tool = techs[0]
        
        if action or obj or tool:
            results.append({
                "action": action or "-",
                "object": obj or "-",
                "tool": tool or "-",
                "sentence": sentence[:50] + "..." if len(sentence) > 50 else sentence
            })
    
    return results[:5]


def get_tech_vector(tech_list: List[str]) -> Dict[str, float]:
    vector = {}
    all_techs = list(TECH_WEIGHTS.keys())
    
    for tech in all_techs:
        if tech in tech_list:
            vector[tech] = TECH_WEIGHTS.get(tech, 1.0)
        else:
            vector[tech] = 0.0
    
    return vector


def get_all_tech_names() -> List[str]:
    return list(TECH_WEIGHTS.keys())


if __name__ == "__main__":
    sample_text = """
    [주요 업무]
    • SQL을 활용한 데이터 추출 및 분석 업무를 수행합니다.
    • Tableau를 활용한 대시보드 구축 및 운영을 담당합니다.
    • A/B 테스트 설계 및 결과 분석을 담당합니다.
    
    [자격 요건]
    • Python, SQL, Tableau 활용 능력
    """
    
    techs = extract_tech_mentions(sample_text)
    print("Extracted techs:", techs)
    
    aot = extract_action_object_tool(sample_text)
    print("\nAction-Object-Tool:")
    for item in aot:
        print(item)
