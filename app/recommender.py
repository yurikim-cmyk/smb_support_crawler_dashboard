import os
import re
import sys
import pandas as pd
from bs4 import BeautifulSoup

# 콘솔 출력 인코딩을 UTF-8로 지정하여 한글 깨짐 방지
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.detach(), encoding='utf-8')

# 경로 지정
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "crawled_smb_support.csv")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
CLEANED_OUTPUT_PATH = os.path.join(PROCESSED_DIR, "cleaned_smb_support.csv")
RECOMMENDED_OUTPUT_PATH = os.path.join(PROCESSED_DIR, "recommended_smb_support.csv")

os.makedirs(PROCESSED_DIR, exist_ok=True)

# 경제 상황 극복 키워드 가중치 사전 정의
ECONOMY_THEMES = {
    "금융지원 및 자금난 완화": {
        "keywords": ["금융지원", "정책자금", "이자 감면", "이자", "융자", "자금난", "보증", "경영안정자금", "이차보전"],
        "weight_title": 25,
        "weight_content": 8,
        "desc": "고금리 장기화에 따른 중소기업 이자 부담 경감 및 정책 자금 유동성 확보 지원"
    },
    "디지털 전환 및 AI 혁신": {
        "keywords": ["DX", "AI 도입", "AI", "인공지능", "스마트공장", "디지털 전환", "클라우드", "소프트웨어", "R&D", "정보보호"],
        "weight_title": 20,
        "weight_content": 6,
        "desc": "AI 고도화 및 디지털 기술 도입을 통한 운영 비용 절감 및 글로벌 경쟁력 제고"
    },
    "원자재 및 글로벌 공급망 대응": {
        "keywords": ["원자재", "공급망", "납품단가", "에너지", "탄소중립", "친환경", "환경인증"],
        "weight_title": 20,
        "weight_content": 6,
        "desc": "원가 상승 및 공급망 위기 하에서 납품 안정화 및 탄소 무역 장벽 극복 지원"
    },
    "수출 다변화 및 해외 판로개척": {
        "keywords": ["수출 바우처", "수출", "판로개척", "해외 투자", "글로벌", "바우처", "전시회", "해외인증", "통상"],
        "weight_title": 18,
        "weight_content": 5,
        "desc": "해외 판로 다변화를 통한 경기 둔화 리스크 오프셋 및 신규 성장 동력 확보"
    }
}

def clean_html(text: str) -> str:
    """HTML 태그 제거 및 공백 문자열 정형화"""
    if pd.isna(text) or not isinstance(text, str):
        return ""
    # BeautifulSoup을 이용해 HTML 엔티티 및 태그 1차 제거
    soup = BeautifulSoup(text, "html.parser")
    cleaned = soup.get_text(separator="\n")
    
    # 정규식을 이용해 잔여 태그 제거
    cleaned = re.sub(r'<[^>]*>', '', cleaned)
    
    # 연속된 여러 줄바꿈 및 공백 정돈
    cleaned = re.sub(r'\n+', '\n', cleaned)
    cleaned = re.sub(r'[ \t]+', ' ', cleaned)
    return cleaned.strip()

def calculate_recommendation_score(row: pd.Series) -> tuple:
    """
    각 지원사업의 제목과 본문 내용을 탐색하여 경제 상황 테마별 매칭 점수를 합산하고 상세 이유를 생성
    """
    title = row["title"]
    content = row["content"]
    
    total_score = 0
    reasons = []
    
    for theme_name, theme_info in ECONOMY_THEMES.items():
        matched_title_keywords = []
        matched_content_keywords = []
        
        # 제목 매칭
        for kw in theme_info["keywords"]:
            if re.search(r'\b' + re.escape(kw) + r'\b|' + re.escape(kw), title, re.IGNORECASE):
                matched_title_keywords.append(kw)
                
        # 본문 매칭
        for kw in theme_info["keywords"]:
            if re.search(r'\b' + re.escape(kw) + r'\b|' + re.escape(kw), content, re.IGNORECASE):
                # 제목에서 이미 세었으면 제외하여 중복 방지
                if kw not in matched_title_keywords:
                    matched_content_keywords.append(kw)
                    
        # 점수 누적 계산
        theme_score = (len(matched_title_keywords) * theme_info["weight_title"]) + (len(matched_content_keywords) * theme_info["weight_content"])
        
        if theme_score > 0:
            total_score += theme_score
            all_matched_kws = matched_title_keywords + matched_content_keywords
            # 테마별 요약 텍스트 추가
            reasons.append(f"[{theme_name}: {theme_info['desc']} (매칭어: {', '.join(all_matched_kws)})]")
            
    # 매칭되는 테마가 없을 경우 기본 점수 및 사유 배정
    if total_score == 0:
        total_score = 10  # 기본 공공 소상공인 지원 점수
        reason_str = "중소기업의 경영 안정과 성장을 도모하는 기본 지원 사업"
    else:
        reason_str = " | ".join(reasons)
        
    return int(total_score), reason_str

def main():
    print("====================================================")
    print("      데이터 정제 및 경제 맞춤형 추천 점수 모델링 가동  ")
    print("====================================================")
    
    if not os.path.exists(DATA_RAW_PATH):
        print(f"[오류] 원본 수집 데이터셋 파일이 존재하지 않습니다: {DATA_RAW_PATH}")
        sys.exit(1)
        
    df = pd.read_csv(DATA_RAW_PATH)
    initial_count = len(df)
    print(f"1. 원본 파일 로드 성공: {initial_count}건의 공고")
    
    # 가. HTML 태그 제거 및 텍스트 클리닝 수행
    df["title"] = df["title"].apply(clean_html)
    df["content"] = df["content"].apply(clean_html)
    df["target_audience"] = df["target_audience"].apply(clean_html)
    
    # 나. 중복 공고 제거 진행
    # 공고 식별 코드(biz_id) 또는 정형화된 제목(title)을 기준으로 중복 탐색 및 제거
    df["title_clean"] = df["title"].str.replace(r'\s+', '', regex=True).str.lower()
    duplicates_removed_by_id = df.duplicated(subset=["biz_id"]).sum()
    df = df.drop_duplicates(subset=["biz_id"], keep="first")
    
    duplicates_removed_by_title = df.duplicated(subset=["title_clean"]).sum()
    df = df.drop_duplicates(subset=["title_clean"], keep="first")
    
    df = df.drop(columns=["title_clean"])
    total_duplicates_removed = initial_count - len(df)
    
    print(f"2. 데이터 정제 완료:")
    print(f"   - 총 제거된 중복 공고 건수: {total_duplicates_removed}건")
    print(f"   - 정제 후 잔여 고유 공고 건수: {len(df)}건")
    
    # 다. 추천 점수 및 추천 이유 파악 및 컬럼 추가
    scores = []
    reasons = []
    for idx, row in df.iterrows():
        score, reason = calculate_recommendation_score(row)
        scores.append(score)
        reasons.append(reason)
        
    df["score"] = scores
    df["recommendation_reason"] = reasons
    
    # 라. 정제 완료된 고유 데이터셋 저장
    df.to_csv(CLEANED_OUTPUT_PATH, index=False, encoding="utf-8-sig")
    print(f"3. 정제 완료 데이터셋 보관 성공: {CLEANED_OUTPUT_PATH}")
    
    # 마. 추천 최상위 20건 분리 저장
    df_recommended = df.sort_values(by="score", ascending=False).head(20)
    df_recommended.to_csv(RECOMMENDED_OUTPUT_PATH, index=False, encoding="utf-8-sig")
    print(f"4. 경제 맞춤 우수 추천 20선 저장 완료: {RECOMMENDED_OUTPUT_PATH}")
    
    # 바. 결과 시각적 출력 평가 (EVALUATE)
    print("\n" + "="*52)
    print("               추천 모델링 완료 분석 리포트              ")
    print("="*52)
    print(f"* 전체 대상 공고: {initial_count}건")
    print(f"* 정제 완료 공고: {len(df)}건 (중복 제거: {total_duplicates_removed}건)")
    print(f"* 추천 상위 20개 선정 평균 추천 점수: {df_recommended['score'].mean():.1f} 점")
    
    print("\n[우수 맞춤 추천 TOP 5 공고 분석 요약]")
    top_5 = df_recommended.head(5)
    for i, (idx, row) in enumerate(top_5.iterrows(), 1):
        print(f"\n{i}위. [{row['category']}] {row['title']}")
        print(f"    - 추천 점수: {row['score']}점")
        print(f"    - 맞춤 분석 이유: {row['recommendation_reason']}")
        print(f"    - 마감 기한: {row['closing_date']} | 원본주소: {row['source_url']}")
    print("="*52)

if __name__ == "__main__":
    main()
