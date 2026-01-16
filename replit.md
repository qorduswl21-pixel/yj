# 채용공고 역량 기반 유사도 분석 PoC

## Overview
이 앱은 채용 공고 텍스트에서 요구 역량을 구조화하여, 기존 직무명(Job Title) 기반 판단보다 업무 유사도 판단 정확도를 개선할 수 있는지 PoC 수준에서 검증하는 Streamlit 웹앱입니다.

## Project Structure
```
├── app.py           # Streamlit 메인 UI (입력/출력 패널, 탭 구조)
├── dummy_data.py    # 40개 더미 채용공고 생성 (job_id, company_name, job_title, job_description, role_type)
├── extract.py       # 기술 키워드 추출 + Action/Object/Tool 구조 추출
├── similarity.py    # 유사도 계산 (title-only, rule-based, tfidf)
├── README.md        # 사용 설명서
└── replit.md        # 프로젝트 문서
```

## Key Features
- **2-Step 사용**: 더미데이터 생성 → 분석 실행
- **3가지 유사도 알고리즘**: Baseline (직무명), Rule-based (기술 키워드 가중치), TF-IDF (NLP)
- **시각화**: 유사도 분포 박스플롯, PCA 2D 산점도, 기술 빈도 Top 10 차트
- **상세 보기**: 원문, 추출 기술, Action-Object-Tool 구조, 유사도 설명

## Tech Stack
- Python 3.11
- Streamlit (웹 프레임워크)
- pandas, numpy (데이터 처리)
- scikit-learn (TF-IDF, PCA, 코사인 유사도)
- matplotlib (시각화)

## Running the App
```bash
streamlit run app.py --server.port 5000
```

## Recent Changes
- 2026-01-16: 초기 PoC 구현 완료
  - 더미 데이터 생성 (40개 채용공고, 4가지 역할 타입 혼재)
  - 3가지 유사도 알고리즘 구현
  - 시각화 차트 3종 (박스플롯, PCA, 바차트)
  - 상세 보기 기능 (Action-Object-Tool 추출)

## User Preferences
- 한국어 UI
- 2단계로 간단한 사용 (더미데이터 생성 → 분석 실행)
- 직무명 기반 vs 역량 기반 비교가 핵심

## Architecture Notes
- 모든 데이터는 메모리/세션 상태에서 처리 (DB 없음)
- 기술 추출은 보수적 키워드 사전 매칭 방식
- Rule-based 유사도는 기술별 가중치가 부여된 원핫 벡터의 코사인 유사도
