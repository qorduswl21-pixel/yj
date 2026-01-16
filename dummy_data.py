import pandas as pd
import random
from datetime import datetime, timedelta
from worknet_taxonomy import get_main_category_id, get_subcategory_id

COMPANIES = [
    "테크스타트", "데이터랩스", "AI솔루션즈", "스마트애널리틱스", "빅데이터코리아",
    "디지털인사이트", "클라우드테크", "핀테크코리아", "이커머스허브", "헬스케어AI",
    "에듀테크", "모빌리티플러스", "게임스튜디오", "소셜미디어랩", "리테일테크",
    "금융데이터", "광고에이전시", "제조솔루션", "물류최적화", "마케팅인사이트",
    "스타트업허브", "테크벤처", "디자인랩", "크리에이티브", "브랜드컴퍼니",
    "바이오팜", "헬스케어솔루션", "신약연구소", "메디컬텍", "파이낸스랩",
    "증권테크", "보험솔루션", "투자파트너스", "품질연구원", "클리니컬CRO"
]

JOB_CONFIGS = {
    "IT·인터넷": {
        "데이터·AI": {
            "titles": ["데이터 분석가", "데이터 애널리스트", "BI 분석가", "프로덕트 분석가", "그로스 분석가"],
            "role_types": ["분석", "리포팅", "제품분석", "파이프라인"],
            "tech_stacks": {
                "분석": ["SQL", "Python", "R", "Excel", "통계분석", "A/B 테스트"],
                "리포팅": ["Tableau", "Power BI", "Looker", "Google Analytics", "Amplitude", "Redash"],
                "제품분석": ["Mixpanel", "Amplitude", "SQL", "Python", "A/B 테스트", "퍼널분석"],
                "파이프라인": ["Python", "SQL", "Databricks", "Spark", "Airflow", "ETL", "BigQuery"]
            },
            "work_sentences": {
                "분석": [
                    "SQL을 활용한 데이터 추출 및 분석 업무를 수행합니다.",
                    "Python을 이용한 통계 분석 및 모델링을 담당합니다.",
                    "비즈니스 지표 분석 및 인사이트 도출을 수행합니다.",
                    "A/B 테스트 설계 및 결과 분석을 담당합니다."
                ],
                "리포팅": [
                    "Tableau를 활용한 대시보드 구축 및 운영을 담당합니다.",
                    "정기 리포트 자동화 및 배포 시스템을 구축합니다.",
                    "경영진 대상 주간/월간 성과 리포트를 작성합니다."
                ],
                "제품분석": [
                    "제품 사용성 분석 및 개선점 도출을 담당합니다.",
                    "유저 퍼널 분석을 통한 전환율 개선 방안을 제시합니다.",
                    "Amplitude를 활용한 유저 행동 분석을 수행합니다."
                ],
                "파이프라인": [
                    "데이터 파이프라인 설계 및 구축을 담당합니다.",
                    "Airflow를 활용한 ETL 프로세스를 운영합니다.",
                    "Databricks 기반 데이터 처리 시스템을 구축합니다."
                ]
            }
        },
        "개발·프로그래밍": {
            "titles": ["백엔드 개발자", "프론트엔드 개발자", "풀스택 개발자", "서버 엔지니어", "웹 개발자"],
            "role_types": ["백엔드", "프론트엔드", "풀스택", "DevOps"],
            "tech_stacks": {
                "백엔드": ["Java", "Python", "Node.js", "Spring", "Django", "PostgreSQL", "MySQL"],
                "프론트엔드": ["React", "Vue.js", "TypeScript", "JavaScript", "HTML/CSS", "Next.js"],
                "풀스택": ["React", "Node.js", "Python", "MongoDB", "AWS", "Docker"],
                "DevOps": ["Docker", "Kubernetes", "AWS", "GCP", "CI/CD", "Terraform", "Jenkins"]
            },
            "work_sentences": {
                "백엔드": [
                    "RESTful API 설계 및 개발을 담당합니다.",
                    "서버 아키텍처 설계 및 성능 최적화를 수행합니다.",
                    "데이터베이스 설계 및 쿼리 최적화를 담당합니다.",
                    "마이크로서비스 아키텍처 구축을 수행합니다."
                ],
                "프론트엔드": [
                    "React 기반 웹 애플리케이션 개발을 담당합니다.",
                    "사용자 인터페이스 설계 및 구현을 수행합니다.",
                    "웹 성능 최적화 및 접근성 개선을 담당합니다."
                ],
                "풀스택": [
                    "프론트엔드부터 백엔드까지 전체 개발을 담당합니다.",
                    "서비스 기획부터 배포까지 전 과정을 수행합니다.",
                    "빠른 프로토타이핑 및 MVP 개발을 담당합니다."
                ],
                "DevOps": [
                    "CI/CD 파이프라인 구축 및 운영을 담당합니다.",
                    "클라우드 인프라 설계 및 관리를 수행합니다.",
                    "컨테이너 오케스트레이션 환경을 구축합니다."
                ]
            }
        }
    },
    "경영·사무": {
        "마케팅·광고": {
            "titles": ["마케팅 매니저", "디지털 마케터", "퍼포먼스 마케터", "브랜드 마케터", "콘텐츠 마케터"],
            "role_types": ["퍼포먼스", "브랜드", "콘텐츠", "CRM"],
            "tech_stacks": {
                "퍼포먼스": ["Google Ads", "Facebook Ads", "네이버 광고", "GA4", "AppsFlyer", "SQL"],
                "브랜드": ["Figma", "Adobe Creative", "Canva", "SNS 운영", "PR"],
                "콘텐츠": ["WordPress", "YouTube", "Instagram", "TikTok", "카피라이팅"],
                "CRM": ["Braze", "Amplitude", "SQL", "이메일 마케팅", "카카오 알림톡"]
            },
            "work_sentences": {
                "퍼포먼스": [
                    "디지털 광고 캠페인 기획 및 운영을 담당합니다.",
                    "광고 성과 분석 및 ROAS 최적화를 수행합니다.",
                    "A/B 테스트를 통한 광고 소재 최적화를 담당합니다.",
                    "매체별 예산 관리 및 효율 개선을 수행합니다."
                ],
                "브랜드": [
                    "브랜드 전략 수립 및 실행을 담당합니다.",
                    "브랜드 캠페인 기획 및 운영을 수행합니다.",
                    "브랜드 가이드라인 관리 및 업데이트를 담당합니다."
                ],
                "콘텐츠": [
                    "SNS 콘텐츠 기획 및 제작을 담당합니다.",
                    "블로그/유튜브 콘텐츠 전략을 수립합니다.",
                    "바이럴 마케팅 및 인플루언서 협업을 수행합니다."
                ],
                "CRM": [
                    "고객 세그먼트별 맞춤 메시지 발송을 담당합니다.",
                    "리텐션 마케팅 전략 수립 및 실행을 수행합니다.",
                    "고객 생애주기 기반 마케팅 자동화를 구축합니다."
                ]
            }
        }
    },
    "연구·R&D": {
        "연구개발": {
            "titles": ["임상 연구원", "연구원", "R&D 연구원", "바이오 연구원", "RA 담당자"],
            "role_types": ["임상연구", "기초연구", "인허가", "데이터관리"],
            "tech_stacks": {
                "임상연구": ["GCP", "프로토콜", "CRF", "IRB", "임상시험", "SAS"],
                "기초연구": ["실험설계", "논문작성", "통계분석", "R", "Python", "SPSS"],
                "인허가": ["RA", "허가서류", "규제대응", "CTD", "GMP", "식약처"],
                "데이터관리": ["EDC", "CDMS", "데이터검증", "SAE 관리", "SQL", "SAS"]
            },
            "work_sentences": {
                "임상연구": [
                    "임상시험 프로토콜 작성 및 검토를 담당합니다.",
                    "IRB 승인 절차 및 규제 준수 업무를 수행합니다.",
                    "GCP 기준에 따른 임상시험 모니터링을 담당합니다.",
                    "CRF 설계 및 데이터 수집 관리를 수행합니다."
                ],
                "기초연구": [
                    "실험 설계 및 데이터 분석을 담당합니다.",
                    "연구 결과 논문 작성 및 발표를 수행합니다.",
                    "통계 분석을 통한 연구 가설 검증을 담당합니다."
                ],
                "인허가": [
                    "신약 허가 서류 작성 및 제출을 담당합니다.",
                    "식약처 규제 대응 및 질의 응답을 수행합니다.",
                    "CTD 문서 작성 및 관리를 담당합니다."
                ],
                "데이터관리": [
                    "임상 데이터 수집 및 검증을 담당합니다.",
                    "EDC 시스템 운영 및 관리를 수행합니다.",
                    "SAE 보고 및 안전성 데이터 관리를 담당합니다."
                ]
            }
        },
        "품질관리": {
            "titles": ["QA 담당자", "QC 담당자", "품질관리 연구원", "밸리데이션 담당자", "품질보증 매니저"],
            "role_types": ["품질보증", "품질검사", "밸리데이션", "문서관리"],
            "tech_stacks": {
                "품질보증": ["GMP", "ISO", "품질시스템", "CAPA", "내부감사"],
                "품질검사": ["HPLC", "분석기기", "시험법", "규격관리", "샘플링"],
                "밸리데이션": ["IQ/OQ/PQ", "CSV", "공정밸리데이션", "세척밸리데이션"],
                "문서관리": ["SOP", "변경관리", "일탈관리", "문서통제", "기록관리"]
            },
            "work_sentences": {
                "품질보증": [
                    "GMP 기준에 따른 품질시스템 운영을 담당합니다.",
                    "내부 감사 및 CAPA 관리를 수행합니다.",
                    "품질 관련 규정 준수 여부를 검토합니다."
                ],
                "품질검사": [
                    "원료/완제품 품질 시험을 담당합니다.",
                    "HPLC 등 분석기기를 활용한 시험을 수행합니다.",
                    "시험 결과 보고서 작성 및 검토를 담당합니다."
                ],
                "밸리데이션": [
                    "설비/공정 밸리데이션 계획 및 실행을 담당합니다.",
                    "CSV(컴퓨터시스템밸리데이션)를 수행합니다.",
                    "밸리데이션 보고서 작성 및 관리를 담당합니다."
                ],
                "문서관리": [
                    "SOP 작성 및 개정 관리를 담당합니다.",
                    "변경관리 및 일탈관리 업무를 수행합니다.",
                    "품질 문서 통제 및 기록 관리를 담당합니다."
                ]
            }
        }
    },
    "금융·보험": {
        "금융·투자": {
            "titles": ["금융 분석가", "투자 심사역", "리스크 매니저", "자산운용 담당자", "여신심사역"],
            "role_types": ["투자분석", "리스크관리", "여신심사", "자산운용"],
            "tech_stacks": {
                "투자분석": ["Excel", "Bloomberg", "Python", "재무모델링", "밸류에이션"],
                "리스크관리": ["VaR", "신용리스크", "시장리스크", "Basel", "SQL"],
                "여신심사": ["재무분석", "신용평가", "담보평가", "여신규정", "Excel"],
                "자산운용": ["포트폴리오", "펀드운용", "성과분석", "리밸런싱", "Bloomberg"]
            },
            "work_sentences": {
                "투자분석": [
                    "투자 대상 기업 분석 및 밸류에이션을 수행합니다.",
                    "재무모델링을 통한 투자 수익률 분석을 담당합니다.",
                    "산업 동향 및 시장 분석 리포트를 작성합니다."
                ],
                "리스크관리": [
                    "시장리스크 및 신용리스크 측정을 담당합니다.",
                    "VaR 모델링 및 스트레스 테스트를 수행합니다.",
                    "Basel 규제 대응 업무를 담당합니다."
                ],
                "여신심사": [
                    "기업/개인 여신 심사 및 승인을 담당합니다.",
                    "재무제표 분석을 통한 신용평가를 수행합니다.",
                    "담보 평가 및 여신 한도 산정을 담당합니다."
                ],
                "자산운용": [
                    "펀드 포트폴리오 구성 및 리밸런싱을 담당합니다.",
                    "투자 성과 분석 및 보고를 수행합니다.",
                    "시장 동향 모니터링 및 투자 전략 수립을 담당합니다."
                ]
            }
        },
        "보험": {
            "titles": ["보험심사역", "언더라이터", "손해사정사", "보험계리사", "보험상품 개발자"],
            "role_types": ["언더라이팅", "손해사정", "계리", "상품개발"],
            "tech_stacks": {
                "언더라이팅": ["리스크평가", "보험약관", "심사기준", "의료심사", "Excel"],
                "손해사정": ["손해조사", "보상산정", "현장조사", "분쟁조정", "보험법규"],
                "계리": ["보험수리", "IFRS17", "책임준비금", "요율산정", "R", "Python"],
                "상품개발": ["상품설계", "요율산정", "인가서류", "시장분석", "Excel"]
            },
            "work_sentences": {
                "언더라이팅": [
                    "보험 가입자 리스크 평가 및 심사를 담당합니다.",
                    "의료기록 검토 및 심사 의견서 작성을 수행합니다.",
                    "언더라이팅 가이드라인 수립 및 개선을 담당합니다."
                ],
                "손해사정": [
                    "보험사고 현장 조사 및 손해액 산정을 담당합니다.",
                    "보상 심사 및 지급 결정을 수행합니다.",
                    "보험 분쟁 조정 및 해결을 담당합니다."
                ],
                "계리": [
                    "보험료 산정 및 책임준비금 계산을 담당합니다.",
                    "IFRS17 기준 회계 처리를 수행합니다.",
                    "손해율 분석 및 요율 적정성 검토를 담당합니다."
                ],
                "상품개발": [
                    "신규 보험상품 설계 및 개발을 담당합니다.",
                    "상품 인가 서류 작성 및 제출을 수행합니다.",
                    "시장 조사 및 경쟁 상품 분석을 담당합니다."
                ]
            }
        }
    }
}

QUALIFICATIONS = [
    "관련 분야 2년 이상 경력자 우대",
    "관련 학위 소지자 우대",
    "스타트업 경험자 우대",
    "협업 및 커뮤니케이션 능력 우수자",
    "문제 해결 능력이 뛰어난 분",
    "빠른 학습 능력을 갖춘 분"
]


def generate_job_description_for_category(main_cat: str, sub_cat: str, role_type: str) -> str:
    config = JOB_CONFIGS[main_cat][sub_cat]
    
    techs = config["tech_stacks"][role_type].copy()
    sentences = config["work_sentences"][role_type].copy()
    
    if random.random() > 0.3:
        other_roles = [r for r in config["role_types"] if r != role_type]
        if other_roles:
            other_role = random.choice(other_roles)
            techs.extend(random.sample(config["tech_stacks"][other_role], min(2, len(config["tech_stacks"][other_role]))))
            if config["work_sentences"].get(other_role):
                sentences.append(random.choice(config["work_sentences"][other_role]))
    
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
    
    category_distribution = [
        ("IT·인터넷", "데이터·AI", int(n * 0.25)),
        ("IT·인터넷", "개발·프로그래밍", int(n * 0.20)),
        ("경영·사무", "마케팅·광고", int(n * 0.15)),
        ("연구·R&D", "연구개발", int(n * 0.15)),
        ("연구·R&D", "품질관리", int(n * 0.10)),
        ("금융·보험", "금융·투자", int(n * 0.10)),
        ("금융·보험", "보험", int(n * 0.05))
    ]
    
    current_total = sum([c[2] for c in category_distribution])
    remaining = n - current_total
    if remaining > 0:
        category_distribution[0] = (
            category_distribution[0][0], 
            category_distribution[0][1], 
            category_distribution[0][2] + remaining
        )
    
    job_id = 1
    
    for main_cat, sub_cat, count in category_distribution:
        config = JOB_CONFIGS[main_cat][sub_cat]
        main_id = get_main_category_id(main_cat)
        sub_id = get_subcategory_id(main_cat, sub_cat)
        
        for _ in range(count):
            role_type = random.choice(config["role_types"])
            job_title = random.choice(config["titles"])
            company = random.choice(COMPANIES)
            posted_date = (base_date - timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d")
            job_description = generate_job_description_for_category(main_cat, sub_cat, role_type)
            
            data.append({
                "job_id": f"JOB{job_id:03d}",
                "company_name": company,
                "job_title": job_title,
                "posted_date": posted_date,
                "job_description": job_description,
                "role_type": role_type,
                "worknet_main_id": main_id,
                "worknet_sub_id": sub_id,
                "worknet_main": main_cat,
                "worknet_sub": sub_cat,
                "worknet_category_name": f"{main_cat} > {sub_cat}"
            })
            job_id += 1
    
    random.shuffle(data)
    
    for i, item in enumerate(data):
        item["job_id"] = f"JOB{i+1:03d}"
    
    df = pd.DataFrame(data)
    
    print("\n========== 더미 데이터 생성 완료 ==========")
    print(f"총 공고 수: {len(df)}개")
    print("\n[대분류별 공고 수]")
    main_counts = df['worknet_main'].value_counts()
    for main_cat in main_counts.index:
        print(f"  - {main_cat}: {main_counts[main_cat]}개")
    print("\n[중분류별 공고 수]")
    sub_counts = df['worknet_category_name'].value_counts()
    for sub_cat in sub_counts.index:
        print(f"  - {sub_cat}: {sub_counts[sub_cat]}개")
    print("=" * 45 + "\n")
    
    return df


def get_category_distribution_summary(df: pd.DataFrame) -> dict:
    summary = {
        "total": len(df),
        "by_main": df['worknet_main'].value_counts().to_dict(),
        "by_sub": df['worknet_category_name'].value_counts().to_dict()
    }
    return summary


if __name__ == "__main__":
    df = generate_dummy_data(40)
    print(df.head(10))
