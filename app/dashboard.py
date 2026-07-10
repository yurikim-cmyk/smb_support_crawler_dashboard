import os
import streamlit as st
import pandas as pd
from datetime import datetime, date

# 1. 페이지 초기 설정 및 미려한 레이아웃 테마
st.set_page_config(
    page_title="SMB 경기 극복 맞춤형 지원사업 매칭 대시보드",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. 경로 설정 및 파일 로딩 (No cache - 파일 즉시 동기화)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECOMMENDED_PATH = os.path.join(BASE_DIR, "data", "processed", "recommended_smb_support.csv")
CLEANED_PATH = os.path.join(BASE_DIR, "data", "processed", "cleaned_smb_support.csv")

def load_data(file_path):
    if not os.path.exists(file_path):
        return None
    df = pd.read_csv(file_path)
    # 수집 일시 포맷 통일
    if "collected_at" in df.columns:
        df["collected_at"] = pd.to_datetime(df["collected_at"]).dt.strftime("%Y-%m-%d %H:%M")
    return df

df_rec = load_data(RECOMMENDED_PATH)
df_all = load_data(CLEANED_PATH)

# 3. 프리미엄 CSS 스타일 주입 (흰색 배경, 진한 남색 헤더, 연한 회색 카드, 반응형 호버스케일)
st.markdown("""
<style>
    /* 전체 배경 흰색 통일 및 서체 지정 */
    .stApp {
        background-color: #FFFFFF;
        color: #2B2D42;
        font-family: 'Inter', 'Outfit', 'Malgun Gothic', sans-serif;
    }
    
    /* 사이드바 스타일링 */
    section[data-testid="stSidebar"] {
        background-color: #F8F9FA;
        border-right: 1px solid #E9ECEF;
    }
    
    /* 타이틀 영역 남색 헤더 */
    .header-banner {
        background: linear-gradient(135deg, #1D3557 0%, #457B9D 100%);
        color: white;
        padding: 30px 25px;
        border-radius: 12px;
        margin-bottom: 25px;
        box-shadow: 0 4px 15px rgba(29, 53, 87, 0.15);
    }
    .header-banner h1 {
        color: white !important;
        margin: 0;
        font-size: 2.1rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    .header-banner p {
        margin: 8px 0 0 0;
        font-size: 1.05rem;
        opacity: 0.9;
    }
    
    /* 경제 브리핑 카드 */
    .briefing-card {
        background-color: #F4F6F9;
        border-left: 5px solid #E63946; /* 주황/빨간 포인트 */
        padding: 18px 20px;
        border-radius: 0 10px 12px 0;
        margin-bottom: 20px;
    }
    .briefing-card h3 {
        color: #1D3557 !important;
        margin-top: 0;
        font-weight: 700;
    }
    
    /* 개별 지원사업 공고 카드 */
    .project-card {
        background-color: #FAFAFA;
        border: 1px solid #EAEAEA;
        border-radius: 10px;
        padding: 22px;
        margin-bottom: 20px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.02);
        transition: all 0.25s ease-in-out;
    }
    .project-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 20px rgba(29, 53, 87, 0.08);
        border-color: #BDE0FE;
        background-color: #FFFFFF;
    }
    
    /* 카드 내 상단 요소 정렬 */
    .card-meta {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
    }
    .category-tag {
        background-color: #E8F1F5;
        color: #1D3557;
        font-size: 0.8rem;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 15px;
        letter-spacing: -0.2px;
    }
    
    /* 마감 배지 종류 */
    .badge {
        font-size: 0.8rem;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 15px;
        color: white;
    }
    .badge-red {
        background-color: #E63946; /* 빨강 - 임박 */
    }
    .badge-orange {
        background-color: #F77F00; /* 주황 - 조기종료주의 */
    }
    .badge-green {
        background-color: #2A9D8F; /* 녹색 - 여유 */
    }
    .badge-blue {
        background-color: #457B9D; /* 남청색 - 상시 */
    }
    
    /* 공고 제목 */
    .project-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #1D3557;
        margin: 0 0 10px 0;
        line-height: 1.4;
    }
    
    /* 가중치 사유 박스 */
    .score-reason-box {
        background-color: #F0F4F8;
        border-left: 4px solid #1D3557;
        padding: 10px 14px;
        border-radius: 0 6px 6px 0;
        margin: 14px 0;
        font-size: 0.88rem;
        color: #2B2D42;
        line-height: 1.5;
    }
    
    /* 카드 하단 정보 */
    .card-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 15px;
        padding-top: 15px;
        border-top: 1px solid #F1F1F1;
        font-size: 0.85rem;
        color: #6C757D;
    }
    
    /* 바로가기 버튼 */
    .btn-apply {
        background-color: #1D3557;
        color: white !important;
        text-decoration: none !important;
        padding: 6px 16px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.85rem;
        transition: background-color 0.2s;
    }
    .btn-apply:hover {
        background-color: #E63946;
    }
</style>
""", unsafe_allow_html=True)

# 4. 상단 네이비 컬러 헤더 배너
st.markdown("""
<div class="header-banner">
    <h1>💼 SMB 경기 극복 맞춤형 지원사업 통합 대시보드</h1>
    <p>실시간 수집된 중소벤처기업 공고 분석을 바탕으로 핵심 추천 20선 및 전체 공고 검색 서비스를 제공합니다.</p>
</div>
""", unsafe_allow_html=True)

# 데이터 유무 예외 처리
if df_rec is None or df_all is None:
    st.error("🚨 가공 완료된 지원사업 데이터셋(`cleaned_smb_support.csv` 및 `recommended_smb_support.csv`)을 찾을 수 없습니다.")
    st.info("💡 `python app/crawler.py` 및 `python app/recommender.py` 코드를 순차 실행하여 수집 데이터를 셋업해 주세요.")
else:
    # 5. 좌측 사이드바 필터 컨트롤러 (두 탭에 공통 적용)
    st.sidebar.markdown("### 🛠 통합 맞춤형 필터")
    
    # 가. 키워드 검색
    search_query = st.sidebar.text_input("🔍 사업명 및 본문 키워드 검색", placeholder="예: 스마트공장, 바우처, 자금")
    
    # 나. 분야(카테고리) 다중 선택 필터
    all_categories = sorted(list(set(df_all["category"].unique().tolist())))
    selected_categories = st.sidebar.multiselect(
        "📂 분야별 필터링",
        options=all_categories,
        default=all_categories
    )
    
    # 다. 추천 점수 범위 슬라이더
    min_score_val = int(df_all["score"].min())
    max_score_val = int(df_all["score"].max())
    score_range = st.sidebar.slider(
        "⭐ 맞춤 적합 점수 범위",
        min_value=min_score_val,
        max_value=max_score_val,
        value=(min_score_val, max_score_val)
    )

    # 오늘 기준 날짜 (2026-07-10)
    today = date(2026, 7, 10)

    # 헬퍼 함수: 마감기한 배지 계산 및 HTML 반환
    def get_closing_badge(closing_text):
        badge_class = "badge-blue"
        badge_text = "상시 모집"
        
        try:
            clean_date_str = str(closing_text).strip()
            if clean_date_str and clean_date_str not in ["상시모집", "상시 모집"]:
                closing_date = datetime.strptime(clean_date_str, "%Y-%m-%d").date()
                delta_days = (closing_date - today).days
                
                if delta_days < 0:
                    badge_class = "badge-red"
                    badge_text = f"접수 마감 (D{delta_days})"
                elif delta_days <= 7:
                    badge_class = "badge-red"
                    badge_text = f"마감 임박 (D-{delta_days})"
                elif delta_days <= 14:
                    badge_class = "badge-orange"
                    badge_text = f"주의접수 (D-{delta_days})"
                else:
                    badge_class = "badge-green"
                    badge_text = f"접수중 (D-{delta_days})"
        except Exception:
            badge_class = "badge-orange"
            badge_text = f"기한확인: {closing_text}"
            
        return badge_class, badge_text

    # 6. Streamlit 탭 분리 (st.tabs)
    tab1, tab2 = st.tabs(["🔥 핵심 추천 사업 TOP 20", "🔍 전체 사업 맞춤 검색"])

    # ==================== TAB 1 ====================
    with tab1:
        # 상단 경제 브리핑 카드 배치
        st.markdown("""
        <div class="briefing-card">
            <h3>📊 2026년 하반기 중소기업(SMB) 경영 생존 가이드</h3>
            <p style="margin: 5px 0 0 0; line-height: 1.6; font-size: 0.95rem;">
                고금리 이자 부담 가중, 원가 변동 리스크 확대, 디지털화 격차 해소, 그리고 글로벌 무역 다변화 등 핵심 기업 애로사항을 해결하기 위해 개발된 추천 인덱스 모델링에 기초합니다.<br>
                아래 리스트는 전체 공고 중 <b>맞춤 가중치 점수 가중 요건(금융지원, DX/AI 도입, 원자재 대응, 수출 바우처)</b>을 가장 충족하는 우수 우선지원 사업 20선입니다.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # TAB 1 필터 연산 (df_rec 기반)
        filtered_rec = df_rec[
            (df_rec["category"].isin(selected_categories)) &
            (df_rec["score"] >= score_range[0]) &
            (df_rec["score"] <= score_range[1])
        ]
        
        if search_query:
            filtered_rec = filtered_rec[
                filtered_rec["title"].str.contains(search_query, case=False, na=False) |
                filtered_rec["content"].str.contains(search_query, case=False, na=False)
            ]
            
        st.markdown(f"💡 **맞춤 조건에 부합하는 핵심 추천 사업**: 총 **{len(filtered_rec)}**개 매칭")
        st.markdown("<br>", unsafe_allow_html=True)
        
        if filtered_rec.empty:
            st.warning("🔍 사이드바 맞춤 추천 필터 조건에 맞는 추천 사업이 없습니다. 필터를 조정해 주세요.")
        else:
            # 카드 목록 출력
            for index, row in filtered_rec.iterrows():
                badge_class, badge_text = get_closing_badge(row["closing_date"])
                
                st.markdown(f"""
                <div class="project-card">
                    <div class="card-meta">
                        <span class="category-tag">🏷️ {row['category']}</span>
                        <span class="badge {badge_class}">⏳ {badge_text}</span>
                    </div>
                    <h3 class="project-title">{row['title']}</h3>
                    <div style="font-size: 0.92rem; color: #4A4A4A; line-height: 1.6;">
                        <b>🏢 대상 요건</b>: {row['target_audience']}
                    </div>
                    <div class="score-reason-box">
                        💡 <b>적합 지수: {row['score']}점</b><br>
                        {row['recommendation_reason']}
                    </div>
                    <div class="card-footer">
                        <span>📅 마감 기한: <b>{row['closing_date']}</b> | 수집일시: {row['collected_at']}</span>
                        <a class="btn-apply" href="{row['source_url']}" target="_blank">상세 공고 원본 바로가기 ↗</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # ==================== TAB 2 ====================
    with tab2:
        st.markdown("### 🔍 전체 수집 사업 검색 및 상세 탐색")
        st.markdown("실시간으로 분석된 전체 공공 정책 목록을 데이터 테이블과 검색기를 통해 탐색합니다.")
        
        # TAB 2 필터 연산 (df_all 기반)
        filtered_all = df_all[
            (df_all["category"].isin(selected_categories)) &
            (df_all["score"] >= score_range[0]) &
            (df_all["score"] <= score_range[1])
        ]
        
        if search_query:
            filtered_all = filtered_all[
                filtered_all["title"].str.contains(search_query, case=False, na=False) |
                filtered_all["content"].str.contains(search_query, case=False, na=False)
            ]
            
        # 통계 레이아웃
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📋 전체 보유 공고", f"{len(df_all)} 건")
        with col2:
            st.metric("🎯 검색 조건 부합 공고", f"{len(filtered_all)} 건")
        with col3:
            st.metric("⭐ 최고 매칭 지수", f"{filtered_all['score'].max() if not filtered_all.empty else 0} 점")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        if filtered_all.empty:
            st.warning("🔍 필터 조건 및 검색어에 대응하는 공고가 존재하지 않습니다.")
        else:
            # 서브레이아웃 1: 데이터프레임 시각화 표 (st.dataframe)
            st.markdown("#### 📊 필터링된 공고 목록 표")
            
            # 사용자에게 불필요한 content 컬럼 등은 숨기고 직관적인 표 구성
            display_df = filtered_all[["score", "category", "title", "closing_date", "target_audience", "collected_at"]].copy()
            display_df.columns = ["적합 점수", "분야", "지원사업명 공고", "마감일", "신청 자격요건 요약", "수집 일자"]
            
            st.dataframe(
                display_df,
                use_container_width=True,
                column_config={
                    "적합 점수": st.column_config.NumberColumn(format="%d점"),
                    "지원사업명 공고": st.column_config.TextColumn(width="medium"),
                    "신청 자격요건 요약": st.column_config.TextColumn(width="large")
                },
                hide_index=True
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # 서브레이아웃 2: 펼침 영역을 통한 공고 상세 보기 (st.expander)
            st.markdown("#### 📂 조건 일치 공고 상세 보기 (펼침 가독형)")
            
            # 검색 결과 루프
            for idx, row in filtered_all.iterrows():
                badge_class, badge_text = get_closing_badge(row["closing_date"])
                
                expander_title = f"[{row['category']}] {row['title']} (적합도: {row['score']}점 | 마감일: {row['closing_date']})"
                
                with st.expander(expander_title):
                    st.markdown(f"""
                    <div style="padding: 10px; background-color: #FAFAFA; border-radius: 6px; border: 1px solid #EDEDED;">
                        <div style="margin-bottom: 12px; display:flex; gap:10px;">
                            <span class="category-tag">🏷️ {row['category']}</span>
                            <span class="badge {badge_class}">⏳ {badge_text}</span>
                        </div>
                        <h4 style="color:#1D3557; margin-top:0;">{row['title']}</h4>
                        <p style="font-size:0.9rem; color:#444444;"><b>🏢 대상 요건 요약</b>: {row['target_audience']}</p>
                        <hr style="margin:12px 0; border:none; border-top:1px solid #EAEAEA;">
                        <p style="font-size:0.88rem; color:#2B2D42; line-height:1.6; white-space:pre-wrap;"><b>📄 상세 사업개요 본문</b>:<br>{row['content']}</p>
                        <div class="score-reason-box" style="margin: 12px 0 15px 0;">
                            <b>💡 점수 산정 근거:</b> {row['recommendation_reason']}
                        </div>
                        <div style="text-align: right;">
                            <a class="btn-apply" href="{row['source_url']}" target="_blank" style="display:inline-block;">공고 신청 홈페이지 열기 ↗</a>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
st.markdown("<br><hr><div style='text-align: center; color: #6C757D; font-size: 0.8rem;'>Copyright © 2026 SMB Support Crawler and Dashboard Project. All rights reserved.</div>", unsafe_allow_html=True)
