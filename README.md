# 💼 SMB 경기 극복 맞춤형 지원사업 매칭 대시보드

> **실시간 비즈인포(Bizinfo) 크롤링 데이터 분석 기반 중소기업 위기 극복 솔루션**  
> 본 프로젝트는 고금리 장기화, 자금난, 원자재 가격 폭등, 디지털 격차(DX/AI 도입), 수출 규제 등 급변하는 경제 여건 속에서 소상공인 및 중소벤처기업(SMB)이 생존할 수 있도록 맞춤형 정부 지원사업 정보를 실시간으로 수집하고, 상황 적합도에 따른 지능형 추천 점수를 산출하여 미려한 대시보드로 시각화해 주는 원스톱 솔루션입니다.

---

## ✨ 핵심 기능

1. **지능형 합법 크롤러 (`crawler.py`)**
   - 기업지원정보 포털(Bizinfo)을 대상으로 `robots.txt` 가이드라인과 딜레이 정책을 준수하며, 동적 렌더링에 강한 스크래핑 엔진을 통해 120건 이상의 청정 공고 데이터를 실시간 수집합니다.
2. **상황 맞춤형 추천 점수 모델러 (`recommender.py`)**
   - HTML 태그 및 중복 공고를 완벽히 클리닝합니다.
   - 금융지원/디지털전환(AI)/원자재상승/수출다변화 등 4대 극복 키워드 가중치 매커니즘을 부여하여 적합도 점수(Score)와 점수 산정 근거를 자동 연산합니다.
3. **듀얼 탭 통합 대시보드 (`dashboard.py`)**
   - **탭 1 (🔥 핵심 추천 사업 TOP 20)**: 점수가 가장 우수하고 실질적 극복에 기여하는 20선 사업을 엄선하여 고전적이고 세련된 남색-회색 HTML 카드형 리포트로 시각화합니다.
   - **탭 2 (🔍 전체 사업 맞춤 검색)**: 전체 120개 수집 사업에 대하여 통합 검색, 분야별 다중체크 필터, 적합 점수 범위 지정 슬라이더 및 아코디언식 상세정보(Expander) 펼쳐보기를 지원합니다.

---

## 📂 폴더 구조

```text
smb_support_crawler_dashboard/
├── app/
│   ├── crawler.py           # 비즈인포 기반 중소기업 지원공고 합법 크롤러
│   ├── recommender.py       # 데이터 정제(Cleaning) 및 경제 4대 키워드 가중치 점수화 엔진
│   └── dashboard.py         # Streamlit 기반 프리미엄 듀얼 탭 웹 대시보드
├── data/
│   ├── raw/                 # 수집된 날것의 원본 CSV 폴더 (.gitkeep 수록)
│   │   └── crawled_smb_support.csv
│   └── processed/           # 정제 및 점수가 부여된 최공 산출 CSV 폴더 (.gitkeep 수록)
│       ├── cleaned_smb_support.csv
│       └── recommended_smb_support.csv
├── logs/                    # 시스템 및 프로세스 보관 로그 폴더 (.gitkeep 수록)
├── reports/                 # 지원사업 보고서 산출 폴더 (.gitkeep 수록)
├── .gitignore               # GitHub 업로드 제외 대상 지정 파일
├── requirements.txt         # 파이썬 종속 패키지 리스트
└── README.md                # 프로젝트 안내 가이드라인 (본 파일)
```

---

## 🚀 로컬 실행 방법

본 프로젝트를 컴퓨터에 내려받아 직접 가동하는 방법입니다.

### 1. 개발 환경 설정 및 가상환경 구성
프로젝트 폴더 안에서 다음 명령을 실행하여 고유한 가상환경을 마련하고 활성화합니다.

```bash
# 가상환경 만들기
python -m venv venv

# 가상환경 활성화 (Windows Powershell 기준)
.\venv\Scripts\Activate.ps1

# 가상환경 활성화 (Mac / Linux 기준)
source venv/bin/activate
```

### 2. 패키지 라이브러리 설치
대시보드와 정제 엔진 구동에 요구되는 필수 라이브러리를 가상환경 내부로 원스톱 설치합니다.

```bash
pip install -r requirements.txt
```

### 3. 데이터 파이프라인 가동 (수집 및 가공)
크롤링 엔진을 실행해 최신 데이터를 포털로부터 불러온 뒤, 추천 점수 산정 모델로 가공 처리합니다.

```bash
# 1단계: 비즈인포 최신 공고 실시간 120건 수집
python app/crawler.py

# 2단계: 수집된 원본 정제 및 경제 극복 점수 가중 연산
python app/recommender.py
```

### 4. 프리미엄 Streamlit 대시보드 실행
로컬 가상 웹 서버를 실행하여 최신 결과를 모니터에서 관람합니다.

```bash
streamlit run app/dashboard.py --server.port 8501
```
*실행이 완료되면 자동으로 브라우저에 `http://localhost:8501`이 로드되어 듀얼 탭 대시보드를 사용할 수 있습니다.*

---

## 🛠 기술 스택 및 오픈소스 조건

- **Language**: Python 3.12+
- **Data Engine**: Pandas, Beautiful Soup 4, Requests
- **UI Platform**: Streamlit (with Custom Responsive Premium CSS styling)
- **Ethics**: Compliance with `robots.txt` crawler politeness policies (built-in delay)
