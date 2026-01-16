WORKNET_TAXONOMY = {
    "경영·사무": {
        "id": "01",
        "subcategories": {
            "경영·기획": {"id": "0101", "keywords": ["경영", "기획", "전략", "사업개발"]},
            "인사·총무": {"id": "0102", "keywords": ["인사", "총무", "HR", "채용"]},
            "재무·회계": {"id": "0103", "keywords": ["재무", "회계", "세무", "결산"]},
            "마케팅·광고": {"id": "0104", "keywords": ["마케팅", "광고", "브랜드", "홍보", "퍼포먼스", "디지털마케팅"]}
        }
    },
    "IT·인터넷": {
        "id": "02",
        "subcategories": {
            "데이터·AI": {"id": "0201", "keywords": ["데이터", "분석", "AI", "머신러닝", "빅데이터", "분석가", "사이언티스트", "애널리스트"]},
            "개발·프로그래밍": {"id": "0202", "keywords": ["개발", "프로그래밍", "엔지니어", "백엔드", "프론트엔드", "풀스택", "서버"]},
            "시스템·네트워크": {"id": "0203", "keywords": ["시스템", "네트워크", "인프라", "클라우드"]},
            "보안": {"id": "0204", "keywords": ["보안", "정보보호", "침해대응"]}
        }
    },
    "연구·R&D": {
        "id": "03",
        "subcategories": {
            "연구개발": {"id": "0301", "keywords": ["연구", "R&D", "연구원", "임상", "실험", "논문", "프로토콜", "CRF", "IRB", "GCP", "RA", "인허가", "바이오", "신약"]},
            "품질관리": {"id": "0302", "keywords": ["품질", "QA", "QC", "검증", "밸리데이션", "GMP", "품질보증"]}
        }
    },
    "금융·보험": {
        "id": "04",
        "subcategories": {
            "금융·투자": {"id": "0401", "keywords": ["금융", "투자", "증권", "은행", "자산운용", "펀드", "리스크", "심사", "여신"]},
            "보험": {"id": "0402", "keywords": ["보험", "손해사정", "언더라이팅", "보험심사", "계리"]}
        }
    }
}


def get_main_categories():
    return list(WORKNET_TAXONOMY.keys())


def get_main_category_id(main_category):
    if main_category in WORKNET_TAXONOMY:
        return WORKNET_TAXONOMY[main_category]["id"]
    return None


def get_subcategories(main_category):
    if main_category in WORKNET_TAXONOMY:
        return list(WORKNET_TAXONOMY[main_category]["subcategories"].keys())
    return []


def get_subcategory_id(main_category, sub_category):
    if main_category in WORKNET_TAXONOMY:
        subcats = WORKNET_TAXONOMY[main_category]["subcategories"]
        if sub_category in subcats:
            return subcats[sub_category]["id"]
    return None


def get_category_id(main_category, sub_category=None):
    if main_category not in WORKNET_TAXONOMY:
        return None
    
    if sub_category is None:
        return WORKNET_TAXONOMY[main_category]["id"]
    
    subcats = WORKNET_TAXONOMY[main_category]["subcategories"]
    if sub_category in subcats:
        return subcats[sub_category]["id"]
    return None


def map_job_to_worknet(job_title, job_description):
    text = (job_title + " " + job_description).lower()
    
    best_match = None
    best_score = 0
    
    for main_cat, main_data in WORKNET_TAXONOMY.items():
        for sub_cat, sub_data in main_data["subcategories"].items():
            score = 0
            for keyword in sub_data["keywords"]:
                if keyword.lower() in text:
                    score += 1
            
            if score > best_score:
                best_score = score
                best_match = {
                    "main_category": main_cat,
                    "main_id": main_data["id"],
                    "sub_category": sub_cat,
                    "sub_id": sub_data["id"],
                    "category_name": f"{main_cat} > {sub_cat}"
                }
    
    if best_match is None:
        best_match = {
            "main_category": "미분류",
            "main_id": "99",
            "sub_category": "미분류",
            "sub_id": "9999",
            "category_name": "미분류"
        }
    
    return best_match


def get_all_subcategory_options():
    options = []
    for main_cat, main_data in WORKNET_TAXONOMY.items():
        for sub_cat in main_data["subcategories"].keys():
            options.append(f"{main_cat} > {sub_cat}")
    return options
