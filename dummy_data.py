import pandas as pd
import random
from datetime import datetime, timedelta
from worknet_taxonomy import map_job_to_worknet

COMPANIES = [
    "테크스타트", "데이터랩스", "AI솔루션즈", "스마트애널리틱스", "빅데이터코리아",
    "디지털인사이트", "클라우드테크", "핀테크코리아", "이커머스허브", "헬스케어AI",
    "에듀테크", "모빌리티플러스", "게임애널리틱스", "소셜미디어랩", "리테일테크",
    "금융데이터", "보험분석", "제조AI", "물류최적화", "마케팅인사이트"
]

JOB_TITLES = [
    "데이터 분석가", "데이터 분석가", "데이터 분석가", "데이터 분석가",
    "데이터 애널리스트", "데이터 애널리스트",
    "비즈니스 분석가", "BI 분석가",
    "프로덕트 분석가", "그로스 분석가"
]

ROLE_TYPES = ["분석", "리포팅", "제품분석", "파이프라인"]

TECH_STACKS = {
    "분석": ["SQL", "Python", "R", "Excel", "통계분석", "A/B 테스트"],
    "리포팅": ["Tableau", "Power BI", "Looker", "Google Analytics", "Amplitude", "Redash"],
    "제품분석": ["Mixpanel", "Amplitude", "SQL", "Python", "A/B 테스트", "퍼널분석"],
    "파이프라인": ["Python", "SQL", "Databricks", "Spark", "Airflow", "ETL", "BigQuery"]
}

WORK_SENTENCES = {
    "분석": [
        "SQL을 활용한 데이터 추출 및 분석 업무를 수행합니다.",
        "Python을 이용한 통계 분석 및 모델링을 담당합니다.",
        "비즈니스 지표 분석 및 인사이트 도출을 수행합니다.",
        "A/B 테스트 설계 및 결과 분석을 담당합니다.",
        "데이터 기반 의사결정 지원 업무를 수행합니다.",
        "고객 세그먼트 분석 및 타겟팅 전략 수립을 지원합니다."
    ],
    "리포팅": [
        "Tableau를 활용한 대시보드 구축 및 운영을 담당합니다.",
        "정기 리포트 자동화 및 배포 시스템을 구축합니다.",
        "경영진 대상 주간/월간 성과 리포트를 작성합니다.",
        "Google Analytics 기반 웹 트래픽 분석 리포트를 제공합니다.",
        "KPI 대시보드 설계 및 유지보수를 담당합니다.",
        "Power BI를 활용한 시각화 리포트를 개발합니다."
    ],
    "제품분석": [
        "제품 사용성 분석 및 개선점 도출을 담당합니다.",
        "유저 퍼널 분석을 통한 전환율 개선 방안을 제시합니다.",
        "Amplitude를 활용한 유저 행동 분석을 수행합니다.",
        "신규 기능 출시 후 성과 측정 및 분석을 담당합니다.",
        "리텐션 분석 및 이탈 예측 모델링을 수행합니다.",
        "프로덕트 실험 설계 및 결과 해석을 담당합니다."
    ],
    "파이프라인": [
        "데이터 파이프라인 설계 및 구축을 담당합니다.",
        "Airflow를 활용한 ETL 프로세스를 운영합니다.",
        "Databricks 기반 데이터 처리 시스템을 구축합니다.",
        "BigQuery 데이터 웨어하우스를 설계하고 관리합니다.",
        "Spark를 활용한 대용량 데이터 처리를 담당합니다.",
        "데이터 품질 모니터링 시스템을 구축합니다."
    ]
}

QUALIFICATIONS = [
    "관련 분야 2년 이상 경력자 우대",
    "데이터 분석 관련 학위 소지자 우대",
    "통계학, 수학, 컴퓨터공학 전공자 우대",
    "스타트업 경험자 우대",
    "협업 및 커뮤니케이션 능력 우수자",
    "문제 해결 능력이 뛰어난 분"
]


def generate_job_description(role_type: str, mix_other_roles: bool = True) -> str:
    techs = TECH_STACKS[role_type].copy()
    sentences = WORK_SENTENCES[role_type].copy()
    
    if mix_other_roles and random.random() > 0.3:
        other_role = random.choice([r for r in ROLE_TYPES if r != role_type])
        techs.extend(random.sample(TECH_STACKS[other_role], min(2, len(TECH_STACKS[other_role]))))
        sentences.append(random.choice(WORK_SENTENCES[other_role]))
    
    random.shuffle(techs)
    random.shuffle(sentences)
    
    selected_techs = techs[:random.randint(3, 5)]
    selected_sentences = sentences[:random.randint(2, 4)]
    
    description_parts = [
        "[주요 업무]",
        *[f"• {s}" for s in selected_sentences],
        "",
        "[자격 요건]",
        f"• {', '.join(selected_techs)} 활용 능력",
        f"• {random.choice(QUALIFICATIONS)}",
        f"• {random.choice(QUALIFICATIONS)}"
    ]
    
    return "\n".join(description_parts)


def generate_dummy_data(n: int = 40) -> pd.DataFrame:
    data = []
    base_date = datetime.now()
    
    for i in range(n):
        role_type = random.choice(ROLE_TYPES)
        job_title = random.choice(JOB_TITLES)
        company = random.choice(COMPANIES)
        posted_date = (base_date - timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d")
        job_description = generate_job_description(role_type)
        
        worknet_info = map_job_to_worknet(job_title, job_description)
        
        data.append({
            "job_id": f"JOB{i+1:03d}",
            "company_name": company,
            "job_title": job_title,
            "posted_date": posted_date,
            "job_description": job_description,
            "role_type": role_type,
            "worknet_category_id": worknet_info["category_id"],
            "worknet_category_name": worknet_info["category_name"],
            "worknet_main": worknet_info["main_category"],
            "worknet_sub": worknet_info["sub_category"]
        })
    
    return pd.DataFrame(data)


if __name__ == "__main__":
    df = generate_dummy_data(40)
    print(df.head())
    print(f"\nTotal: {len(df)} jobs")
    print(f"\nWorknet categories: {df['worknet_category_name'].unique()}")
