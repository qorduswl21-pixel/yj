# 채용공고 역량 기반 유사도 분석 PoC

## Overview
이 앱은 채용 공고 텍스트에서 요구 역량을 구조화하여, 기존 직무명(Job Title) 기반 판단보다 업무 유사도 판단 정확도를 개선할 수 있는지 PoC 수준에서 검증하는 Streamlit 웹앱입니다.

## 핵심 설계 원칙
1. **워크넷 직무 분류**: 탐색을 위한 상위 구조(필터/범위 설정)로만 사용
2. **유사도 판단/랭킹**: 공고 텍스트 기반 역량으로만 수행
3. 워크넷 분류는 정답 라벨이 아니며, 분류 성능 평가 대상이 아님

## Project Structure
```
├── app.py              # Streamlit 메인 UI (3-step 흐름)
├── dummy_data.py       # 40개 더미 채용공고 생성 + 워크넷 매핑
├── extract.py          # 기술 키워드 추출 + Action/Object/Tool 구조 추출
├── similarity.py       # 유사도 계산 (title-only, rule-based, tfidf)
├── worknet_taxonomy.py # 워크넷 직무 분류 더미 taxonomy
├── README.md           # 사용 설명서
└── replit.md           # 프로젝트 문서
```

## Key Features
- **3-Step 사용 흐름**: 워크넷 직무군 선택 → 분석 설정 → 더미데이터 생성/분석 실행
- **워크넷 직무 분류**: 탐색 범위 필터로 사용 (대분류→중분류)
- **3가지 유사도 알고리즘**: Baseline (직무명), Rule-based (기술 키워드 가중치), TF-IDF (NLP)
- **KPI 요약**: Top-10 교체율, 타직무명 비율, 동일 직무명 내 분산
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
- 2026-01-16: 워크넷 직무 분류 탐색 레이어 추가
  - 워크넷 대분류/중분류 선택 UI 추가
  - 레이어 역할 선언 박스 추가 (탐색 vs 유사도 판단 구분)
  - Baseline 한계 설명 강화 ("동일 직무명 내 순위 생성 불가")
  - 3-step UI 흐름으로 개선
- 2026-01-16: KPI 요약 박스 및 설명 문구 추가
  - Top-10 교체율, 타직무명 비율, 동일 직무명 내 분산
  - 각 시각화별 증명 설명 추가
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
