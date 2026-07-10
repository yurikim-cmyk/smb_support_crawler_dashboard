import os
# pyrefly: ignore [missing-import]
import streamlit as st
import pandas as pd
from datetime import datetime, date

# 1. 페이지 초기 설정 및 미려한 레이아웃 테마
st.set_page_config(
    page_title="SMB 경기 극복 맞춤형 지원사업 통합 대시보드",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. 경로 설정 및 대용량 데이터 로드
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECOMMENDED_DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "recommended_smb_support.csv")
CLEANED_DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "cleaned_smb_support.csv")

@st.cache_data
def load_recommended_data():
    if not os.path.exists(RECOMMENDED_DATA_PATH):
        return None
    df = pd.read_csv(RECOMMENDED_DATA_PATH)
    # 수집 일시 포맷 통일
    df["collected_at"] = pd.to_datetime(df["collected_at"]).dt.strftime("%Y-%m-%d %H:%M")
    return df

@st.cache_data
def load_cleaned_data():
    if not os.path.exists(CLEANED_DATA_PATH):
        return None
    df = pd.read_csv(CLEANED_DATA_PATH)
    # 수집 일시 포맷 통일
    df["collected_at"] = pd.to_datetime(df["collected_at"]).dt.strftime("%Y-%m-%d %H:%M")
    return df

df_rec = load_recommended_data()
df_all = load_cleaned_data()

# 오늘 기준 날짜 (2026-07-10 KST)
today = date(2026, 7, 10)

# 3. 프리미엄 CSS 스타일 주입
st.markdown("""
<style>
    /* 전체 배경 흰색 통일 및 고급스러운 서체 적용 */
    .stApp {
        background-color: #FFFFFF;
        color: #2B2D42;
        font-family: 'Inter', 'Outfit', 'Malgun Gothic', sans-serif;
    }
    
    /* 사이드바 프리미엄 스타일링 */
    section[data-testid="stSidebar"] {
        background-color: #F8F9FA;
        border-right: 1px solid #E9ECEF;
    }
    
    /* 타이틀 영역 임원 보고용 남색 그라디언트 헤더 */
    .header-banner {
        background: linear-gradient(135deg, #0B1D3A 0%, #1F4068 100%);
        color: white;
        padding: 30px 25px;
        border-radius: 12px;
        margin-bottom: 25px;
        box-shadow: 0 4px 15px rgba(11, 29, 58, 0.15);
    }
    .header-banner h1 {
        color: white !important;
        margin: 0;
        font-size: 2.2rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    .header-banner p {
        margin: 8px 0 0 0;
        font-size: 1.1rem;
        opacity: 0.9;
    }
    
    /* 비즈니스 경영 상황 브리핑 카드 */
    .briefing-card {
        background-color: #F4F6F9;
        border-left: 5px solid #00D2C4; /* 프리미엄 민트 컬러 포인트 */
        padding: 18px 20px;
        border-radius: 0 10px 12px 0;
        margin-bottom: 25px;
    }
    .briefing-card h3 {
        color: #0B1D3A !important;
        margin-top: 0;
        font-weight: 700;
    }
    
    /* 개별 지원사업 공고 추천 카드 (탭 1 적용) */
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
        box-shadow: 0 10px 20px rgba(11, 29, 58, 0.08);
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
        color: #0B1D3A;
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
        background-color: #F77F00; /* 주황 - 조기종료 주의 */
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
        color: #0B1D3A;
        margin: 0 0 10px 0;
        line-height: 1.4;
    }
    
    /* 가중치 사유 박스 */
    .score-reason-box {
        background-color: #F0F4F8;
        border-left: 4px solid #0B1D3A;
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
        background-color: #0B1D3A;
        color: white !important;
        text-decoration: none !important;
        padding: 6px 16px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.85rem;
        transition: background-color 0.2s;
    }
    .btn-apply:hover {
        background-color: #00D2C4;
        color: #0B1D3A !important;
    }
    
    /* 상세 정보 컨테이너 내부 스타일 (탭 2 적용) */
    .detail-container {
        padding: 15px;
        background-color: #FAFAFA;
        border: 1px solid #EAEAEA;
        border-radius: 8px;
    }
    .reason-box {
        background-color: #F0F4F8;
        border-left: 4px solid #0B1D3A;
        padding: 12px 16px;
        border-radius: 0 6px 6px 0;
        margin: 15px 0;
        font-size: 0.9rem;
        color: #2B2D42;
        line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)

# 4. 상단 네이비 컬러 헤더 배너
st.markdown("""
<div class="header-banner">
    <h1>💼 SMB 경영 돌파 지원사업 통합 대시보드</h1>
    <p>중소기업 대표님을 위한 상위 핵심 공고 추천 및 다차원 통합 필터 검색 원스톱 매칭 시스템</p>
</div>
""", unsafe_allow_html=True)

# 데이터 에러 예외 분기 처리
if df_rec is None or df_all is None:
    st.error("🚨 필수 추천 데이터셋(`recommended_smb_support.csv`) 또는 정제 데이터셋(`cleaned_smb_support.csv`)을 찾을 수 없습니다.")
    st.info("💡 `data/processed/` 경로에 가공 완료된 CSV 파일들이 위치하고 있는지 확인해 주세요.")
else:
    # 5. 사이드바(Sidebar) 영역 구성 - 전용 필터임을 안내
    st.sidebar.markdown("""
    ### 🛠️ 맞춤 검색 필터
    <span style='font-size:0.82rem; color:#6C757D; font-weight:bold; background-color:#E8F1F5; padding:3px 8px; border-radius:5px;'>
        💡 아래 필터는 [전체 사업 맞춤 검색] 탭에 적용됩니다.
    </span>
    <br><br>
    """, unsafe_allow_html=True)
    
    # 가. 지원 분야 (selectbox)
    categories_list = ["전체"] + sorted(df_all["category"].dropna().unique().tolist())
    selected_category = st.sidebar.selectbox(
        "📂 지원 분야 선택",
        options=categories_list,
        index=0
    )
    
    # 나. 기업 애로상황 (multiselect)
    situation_options = [
        "💸 고금리 극복 / 자금 조달 및 대출 지원",
        "⚙️ 기술 개발 / 신제품 연구 및 R&D 역량 강화",
        "🤖 디지털 전환(DX) / AI 솔루션 및 스마트공장 도입",
        "✈️ 수출 다변화 / 글로벌 전시회 및 해외 시장 개척",
        "👥 인력 채용 / 직원 교육 및 인건비 보조",
        "🔒 특허 취득 / 지식재산권 보호 및 지식서비스"
    ]
    selected_situations = st.sidebar.multiselect(
        "🚨 현재 우리 기업의 상황",
        options=situation_options,
        default=[]
    )
    
    # 다. 추천 매칭 점수 슬라이더
    min_score_val = int(df_all["score"].min())
    max_score_val = int(df_all["score"].max())
    score_range = st.sidebar.slider(
        "⭐ 맞춤 적합 매칭 점수 범위",
        min_value=min_score_val,
        max_value=max_score_val,
        value=(min_score_val, max_score_val)
    )

    # 6. st.tabs()를 이용한 깔끔한 화면 분할 설계
    tab1, tab2 = st.tabs(["🔥 핵심 추천 사업 (TOP 20)", "🔍 전체 사업 맞춤 검색"])

    # =========================================================================
    # 탭 1: 핵심 추천 사업 TOP 20 (recommended_smb_support.csv 활용)
    # =========================================================================
    with tab1:
        # 상반기 경제 리스크 경영 브리핑 카드
        st.markdown("""
        <div class="briefing-card">
            <h3>🔍 2026년 하반기 중소기업(SMB) 경영 생존 가이드</h3>
            <p style="margin: 5px 0 0 0; line-height: 1.6; font-size: 0.95rem;">
                지속되는 <b>고금리 기조</b>에 따른 금융 이자 부담액 증가, <b>AI 가속화 및 DX(디지털 전환) 미이행</b> 시의 생산 경쟁력 저하 등 기업 생존 여건이 급변하고 있습니다.<br>
                이에 본 탭에서는 수집된 데이터 중 <b>[금융 지원] [디지털/AI 고도화] [원자재 수급] [해외 수출 보강]</b> 점수 가중치를 높게 반영한 <b>상위 추천 20대 핵심 공고</b>와 정합 사유를 강조하여 밀착 매칭합니다.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.subheader("🔥 경제 위기 극복을 위한 고추천 매칭 사업 TOP 20")
        
        # 상위 20개 선정
        top_20_rec = df_rec.sort_values(by="score", ascending=False).head(20)
        
        for index, row in top_20_rec.iterrows():
            # 마감기한 판단 논리 연산
            closing_text = str(row["closing_date"]).strip()
            badge_class = "badge-blue"
            badge_text = "상시 모집"
            
            try:
                if closing_text and closing_text not in ["상시모집", "상시 모집", "모집 마감시", "연중 상시"]:
                    closing_date = datetime.strptime(closing_text, "%Y-%m-%d").date()
                    delta_days = (closing_date - today).days
                    
                    if delta_days < 0:
                        badge_class = "badge-red"
                        badge_text = f"접수 마감 (D{delta_days})"
                    elif delta_days <= 7:
                        badge_class = "badge-red"
                        badge_text = f"마감 임박 (D-{delta_days})"
                    elif delta_days <= 14:
                        badge_class = "badge-orange"
                        badge_text = f"신청 요망 (D-{delta_days})"
                    else:
                        badge_class = "badge-green"
                        badge_text = f"접수중 (D-{delta_days})"
            except Exception:
                badge_class = "badge-orange"
                badge_text = f"기한확인: {closing_text}"
                
            # HTML 카드식 UI 동적 렌더링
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
                    💡 <b>매칭 지수: {row['score']}점</b><br>
                    {row['recommendation_reason']}
                </div>
                <div class="card-footer">
                    <span>📅 신청 마감: <b>{row['closing_date']}</b> | 분석일자: {row['collected_at']}</span>
                    <a class="btn-apply" href="{row['source_url']}" target="_blank">상세 공고 원본 바로가기 ↗</a>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # =========================================================================
    # 탭 2: 전체 사업 맞춤 검색 (cleaned_smb_support.csv 약 50개 이상 전체 활용)
    # =========================================================================
    with tab2:
        st.markdown("""
        <div style='background-color:#F8F9FA; padding:15px; border-radius:8px; border-left:4px solid #0B1D3A; margin-bottom:20px;'>
            <span style='font-size:0.95rem; font-weight:bold; color:#0B1D3A;'>⚙️ 전체 사업 다차원 필터링 및 직접 키워드 검색 엔진</span><br>
            <span style='font-size:0.88rem; color:#4A4A4A;'>사이드바에서 선택하신 지원 분야, 우리 기업의 애로사항, 매칭 점수 범위에 따라 만족하는 공고 리스트가 자동 반영됩니다.</span>
        </div>
        """, unsafe_allow_html=True)
        
        # 가. 메인 텍스트 검색창 배치
        st.markdown("### 🔎 키워드 검색")
        search_query = st.text_input(
            "원하는 사업 명칭, 지원 대상 요건, 지역 등 키워드를 직접 입력하여 필터링해 보세요 (예: 특허, 바우처, 청년)", 
            placeholder="검색어를 입력하고 Enter 키를 눌러주세요",
            key="tab2_search_query"
        )
        
        # 나. 데이터 필터링 연산
        filtered_df = df_all.copy()
        
        # 1) 카테고리 필터 적용
        if selected_category != "전체":
            filtered_df = filtered_df[filtered_df["category"] == selected_category]
            
        # 2) 점수 범위 필터 적용
        filtered_df = filtered_df[
            (filtered_df["score"] >= score_range[0]) &
            (filtered_df["score"] <= score_range[1])
        ]
        
        # 3) 기업 애로사항 (multiselect) 매칭 필터 적용
        if selected_situations:
            situation_mask = pd.Series(False, index=filtered_df.index)
            for sit in selected_situations:
                if "💸" in sit:  # 금융/자금
                    situation_mask |= filtered_df["category"].str.contains("금융", case=False, na=False) | \
                                      filtered_df["title"].str.contains("금융|자금|대출|융자|이자|보증|보조|보전|상환", case=False, na=False) | \
                                      filtered_df["content"].str.contains("금융|자금|대출|융자|이자|보증|보조|보전|상환", case=False, na=False)
                elif "⚙️" in sit:  # 기술/R&D
                    situation_mask |= filtered_df["category"].str.contains("기술", case=False, na=False) | \
                                      filtered_df["title"].str.contains("기술|R&D|연구|개발|장비|PoC|혁신", case=False, na=False) | \
                                      filtered_df["content"].str.contains("기술|R&D|연구|개발|장비|PoC|혁신", case=False, na=False)
                elif "🤖" in sit:  # 디지털/AI/DX
                    situation_mask |= filtered_df["title"].str.contains("AI|디지털|DX|인공지능|스마트|소프트웨어|솔루션|플랫폼", case=False, na=False) | \
                                      filtered_df["content"].str.contains("AI|디지털|DX|인공지능|스마트|소프트웨어|솔루션|플랫폼", case=False, na=False)
                elif "✈️" in sit:  # 수출/해외
                    situation_mask |= filtered_df["category"].str.contains("수출", case=False, na=False) | \
                                      filtered_df["title"].str.contains("수출|해외|전시회|바이어|글로벌|현지", case=False, na=False) | \
                                      filtered_df["content"].str.contains("수출|해외|전시회|바이어|글로벌|현지", case=False, na=False)
                elif "👥" in sit:  # 인력/교육
                    situation_mask |= filtered_df["category"].str.contains("인력", case=False, na=False) | \
                                      filtered_df["title"].str.contains("인력|채용|인건비|일자리|청년|교육|훈련|멘토", case=False, na=False) | \
                                      filtered_df["content"].str.contains("인력|채용|인건비|일자리|청년|교육|훈련|멘토", case=False, na=False)
                elif "🔒" in sit:  # 지식재산/특허
                    situation_mask |= filtered_df["title"].str.contains("특허|지식재산|출원|IP|등록|상표|인증", case=False, na=False) | \
                                      filtered_df["content"].str.contains("특허|지식재산|출원|IP|등록|상표|인증", case=False, na=False)
            filtered_df = filtered_df[situation_mask]
            
        # 4) 키워드 텍스트 검색 필터 적용
        if search_query:
            filtered_df = filtered_df[
                filtered_df["title"].str.contains(search_query, case=False, na=False) |
                filtered_df["content"].str.contains(search_query, case=False, na=False) |
                filtered_df["target_audience"].str.contains(search_query, case=False, na=False)
            ]
            
        # 가공 및 정렬: 상위 50개 추출로 고성능 보장
        display_all_df = filtered_df.sort_values(by="score", ascending=False).head(50)
        
        # 다. 통계 지표 카드 레이아웃 (필터 조건부 갱신)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📋 전체 가공 사업수", f"{len(df_all)} 건")
        with col2:
            st.metric("🎯 만족하는 매칭 사업수", f"{len(filtered_df)} 건")
        with col3:
            st.metric("🚀 추천 뷰어 노출수 (최대 50)", f"{len(display_all_df)} 건")
        with col4:
            st.metric("⭐ 최고 매칭 지수", f"{int(filtered_df['score'].max()) if len(filtered_df) > 0 else 0} 점")
            
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("📊 한눈에 보는 맞춤 지원사업 리스트 (정렬/검색 가능)")
        st.markdown("표의 컬럼 헤더를 선택하면 조건에 맞는 순서대로 오름차순/내림차순 즉각 정렬됩니다.")
        
        if display_all_df.empty:
            st.warning("🔍 조건에 만족하는 지원사업 공고가 존재하지 않습니다. 사이드바 필터링 조건을 변경하시거나 검색어를 지워보세요.")
        else:
            # st.dataframe 요약용 데이터 준비
            table_display = display_all_df[["category", "title", "closing_date", "score"]].copy()
            table_display.columns = ["지원분야", "지원사업 공고명", "신청 마감일", "매칭 적합도"]
            
            # Interactive DataFrame 출력
            st.dataframe(table_display, use_container_width=True, hide_index=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("🔍 개별 지원사업 상세 신청 요건 및 매칭 AI 소견")
            st.markdown("각 항목을 클릭해 펼쳐서 자격 요건과 정밀 분석 내용을 확인하세요.")
            
            # st.expander를 이용한 아코디언형 요약 상세 뷰어 출력
            for index, row in display_all_df.iterrows():
                closing_text = str(row["closing_date"]).strip()
                badge_color = "badge-blue"
                badge_label = "상시 모집"
                
                try:
                    if closing_text and closing_text not in ["상시모집", "상시 모집", "모집 마감시", "연중 상시"]:
                        closing_date = datetime.strptime(closing_text, "%Y-%m-%d").date()
                        delta_days = (closing_date - today).days
                        
                        if delta_days < 0:
                            badge_color = "badge-red"
                            badge_label = f"접수 마감 (D{delta_days})"
                        elif delta_days <= 7:
                            badge_color = "badge-red"
                            badge_label = f"마감 임박 (D-{delta_days})"
                        elif delta_days <= 14:
                            badge_color = "badge-orange"
                            badge_label = f"신청 요망 (D-{delta_days})"
                        else:
                            badge_color = "badge-green"
                            badge_label = f"접수중 (D-{delta_days})"
                except Exception:
                    badge_color = "badge-orange"
                    badge_label = f"기한확인: {closing_text}"
                    
                expander_title = f"🏷️ [{row['category']}] {row['title']} (적합도: {row['score']}점) | ⏳ {badge_label}"
                
                with st.expander(expander_title):
                    st.markdown(f"""
                    <div class="detail-container">
                        <p style="margin-top: 0;"><b>🏢 지원대상 및 상세 자격 요건</b><br>{row['target_audience']}</p>
                        
                        <div class="reason-box">
                            💡 <b>맞춤형 경영 매칭 분석 소견:</b><br>
                            {row['recommendation_reason']}
                        </div>
                        
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 15px; padding-top: 15px; border-top: 1px solid #EAEAEA; font-size: 0.88rem; color: #6C757D;">
                            <span>📅 마감 일시: <b>{row['closing_date']}</b> | 데이터 수집 시점: {row['collected_at']}</span>
                            <a href="{row['source_url']}" target="_blank" style="background-color: #0B1D3A; color: white !important; text-decoration: none !important; padding: 8px 18px; border-radius: 6px; font-weight: 700; font-size: 0.88rem; transition: background-color 0.2s;">상세 공고 원본 바로가기 ↗</a>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

st.markdown("<br><hr><div style='text-align: center; color: #6C757D; font-size: 0.8rem;'>Copyright © 2026 SMB Support Matching System & Dashboard. All rights reserved.</div>", unsafe_allow_html=True)
