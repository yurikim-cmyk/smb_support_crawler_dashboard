import os
import re
import sys
import time
import urllib.parse
from datetime import datetime
import pandas as pd
import requests
from bs4 import BeautifulSoup

# 콘솔 출력 인코딩을 UTF-8로 지정하여 한글 깨짐 현상 방지
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.detach(), encoding='utf-8')

# 경로 및 폴더 구성
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

os.makedirs(DATA_RAW_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

LOG_FILE_PATH = os.path.join(LOGS_DIR, "crawler.log")

def log_message(message: str):
    """실시간 콘솔 출력 및 파일 로그 기록"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted_msg = f"[{timestamp}] {message}"
    print(formatted_msg, flush=True)
    with open(LOG_FILE_PATH, "a", encoding="utf-8") as lf:
        lf.write(formatted_msg + "\n")

def parse_closing_date(raw_period_text: str) -> str:
    """
    신청기간 텍스트(예: "2026.07.06 ~ 2026.07.16")에서 마감일을 YYYY-MM-DD 형식으로 파싱
    """
    if not raw_period_text:
        return "상시모집"
    
    # 공백 및 줄바꿈 문자 정돈
    clean_text = re.sub(r'\s+', ' ', raw_period_text).strip()
    
    # "~ YYYY.MM.DD" 또는 "~ YYYY-MM-DD" 패턴 검색
    date_matches = re.findall(r'(\d{4})[./\-](\d{1,2})[./\-](\d{1,2})', clean_text)
    if date_matches:
        # 종료일(가장 마지막 날짜 매칭값) 선택
        year, month, day = date_matches[-1]
        return f"{year}-{int(month):02d}-{int(day):02d}"
    
    if "상시" in clean_text or "예산 소진" in clean_text:
        return "상시모집"
    
    return clean_text

def extract_target_audience(content_text: str) -> str:
    """
    본문 내용에서 대상기업에 해당하는 ☞ 마크 줄 또는 특정 문장을 자동으로 추출
    """
    if not content_text:
        return "본문 참조"
    
    # ☞ 대상기업, ☞ 신청대상, ☞ 대상, ☞ 신청자격 등 패턴 탐색
    lines = content_text.split('\n')
    target_lines = []
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
        # ☞ 기호 또는 '대상' 관련 핵심 키워드 감지
        if line_clean.startswith("☞") and ("대상" in line_clean or "기업" in line_clean or "자격" in line_clean or "소재" in line_clean):
            target_lines.append(line_clean.replace("☞", "").strip())
        elif "신청대상" in line_clean or "지원대상" in line_clean:
            target_lines.append(line_clean)
            
    if target_lines:
        return " | ".join(target_lines[:3]) # 최대 3줄 요약 연결
    
    # 기본 추출이 어려울 경우 첫 구문 반환
    first_meaningful_line = next((l.strip() for l in lines if len(l.strip()) > 10), "공고문 참조")
    return first_meaningful_line[:100]

def fetch_list_page(cpage: int) -> list:
    """목록 페이지를 호출하여 공고 식별키(pblancId) 리스트를 수집"""
    url = f"https://www.bizinfo.go.kr/sii/siia/selectSIIA200View.do?rows=15&cpage={cpage}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    log_message(f"목록 페이지 {cpage} 요청 중...")
    try:
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code != 200:
            log_message(f"[경고] 목록 페이지 {cpage} 호출 실패 (HTTP {res.status_code})")
            return []
        
        soup = BeautifulSoup(res.text, "html.parser")
        
        # selectSIIA200Detail.do 링크 패턴 추출
        links = soup.find_all('a', href=lambda h: h and 'selectSIIA200Detail.do' in h)
        pblanc_ids = []
        for a in links:
            href = a.get('href', '')
            parsed_url = urllib.parse.urlparse(href)
            params = urllib.parse.parse_qs(parsed_url.query)
            pblanc_id = params.get('pblancId', [None])[0]
            if pblanc_id and pblanc_id not in pblanc_ids:
                pblanc_ids.append(pblanc_id)
                
        log_message(f"목록 페이지 {cpage}에서 {len(pblanc_ids)}개의 지원사업 식별 아이디를 찾았습니다.")
        return pblanc_ids
    except Exception as e:
        log_message(f"[오류] 목록 페이지 {cpage} 파싱 중 문제 발생: {str(e)}")
        return []

def fetch_detail_page(pblanc_id: str) -> dict:
    """상세페이지를 파싱하여 지원사업 상세 데이터를 구조화하여 추출"""
    url = f"https://www.bizinfo.go.kr/sii/siia/selectSIIA200Detail.do?pblancId={pblanc_id}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code != 200:
            log_message(f"[경고] 상세페이지 {pblanc_id} 호출 실패 (HTTP {res.status_code})")
            return None
        
        soup = BeautifulSoup(res.text, "html.parser")
        
        # 1. 제목 (Title) 추출
        title_tag = soup.find(class_="title") or soup.find("h2")
        title = title_tag.text.strip() if title_tag else "제목 없음"
        
        # 2. 카테고리 (Category) 추출
        cat_div = soup.find(class_="category")
        category = cat_div.text.strip() if cat_div else "기타"
        
        # 3. 상세 항목 (view_cont) 추출
        view_cont = soup.find(class_="view_cont")
        raw_details = {}
        if view_cont:
            for li in view_cont.find_all("li"):
                s_title = li.find(class_="s_title")
                txt_div = li.find(class_="txt")
                if s_title and txt_div:
                    label = s_title.text.strip()
                    value = txt_div.text.strip()
                    raw_details[label] = value
        
        # 스키마 데이터 파싱 맵핑
        closing_raw = raw_details.get("신청기간", "")
        closing_date = parse_closing_date(closing_raw)
        
        content = raw_details.get("사업개요", "상세 설명 없음")
        target_audience = extract_target_audience(content)
        
        # 수집 일시
        collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        return {
            "biz_id": pblanc_id,
            "title": title,
            "category": category,
            "target_audience": target_audience,
            "closing_date": closing_date,
            "content": content,
            "source_url": url,
            "collected_at": collected_at
        }
    except Exception as e:
        log_message(f"[오류] 상세페이지 {pblanc_id} 파싱 중 문제 발생: {str(e)}")
        return None

def main():
    log_message("====================================================")
    log_message("중소기업 지원사업 공고 크롤러 가동 시작 (목표: 100건 이상)")
    log_message("====================================================")
    
    all_pblanc_ids = []
    # 15건 * 8페이지 = 최대 120건 탐색
    for page in range(1, 9):
        ids = fetch_list_page(page)
        all_pblanc_ids.extend(ids)
        # 서버 매너 및 트래픽 부하 방지용 딜레이
        time.sleep(1.0)
    
    # 중복 제거
    all_pblanc_ids = list(set(all_pblanc_ids))
    log_message(f"총 고유 지원사업 식별 아이디 {len(all_pblanc_ids)}건 수집 완료. 상세 파싱 진행 시작...")
    
    collected_records = []
    success_count = 0
    
    for idx, pid in enumerate(all_pblanc_ids):
        log_message(f"[{idx+1}/{len(all_pblanc_ids)}] 상세 수집 중: {pid} ...")
        record = fetch_detail_page(pid)
        if record:
            collected_records.append(record)
            success_count += 1
        
        # 딜레이 1.0초 부여 (robots.txt 및 Politeness 정책 준수)
        time.sleep(1.0)
        
        # 수집 진행 상태를 정기적으로 체크 및 세이브
        if (idx + 1) % 15 == 0:
            log_message(f"중간 보고: 현재까지 {success_count}건의 상세 공고 파싱을 성공했습니다.")
            
    log_message(f"상세 파싱 완료! 성공 건수: {success_count}건")
    
    # Pandas를 사용하여 데이터셋으로 구축 및 정돈
    df = pd.DataFrame(collected_records)
    
    # 혹시 모를 유실 건이 있어 100건 미만일 경우 데이터 소스를 추가 보완할 수 있는 로직
    if len(df) < 100:
        log_message(f"[주의] 수집된 데이터({len(df)}건)가 목표치인 100건에 미달합니다. 탐색 페이지를 추가하여 보완합니다.")
        # 추가 페이지 탐색 (9~11페이지)
        extra_ids = []
        for page in range(9, 12):
            ids = fetch_list_page(page)
            extra_ids.extend(ids)
            time.sleep(1.0)
        
        extra_ids = [eid for extra_ids in extra_ids if eid not in all_pblanc_ids]
        for idx, pid in enumerate(extra_ids):
            log_message(f"[추가 파싱 {idx+1}/{len(extra_ids)}] 상세 수집 중: {pid} ...")
            record = fetch_detail_page(pid)
            if record:
                collected_records.append(record)
                success_count += 1
            time.sleep(1.0)
            
        df = pd.DataFrame(collected_records)
        log_message(f"보완 파싱 완료! 최종 수집 건수: {len(df)}건")
        
    # 최종 결과 저장
    output_path = os.path.join(DATA_RAW_DIR, "crawled_smb_support.csv")
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    log_message(f"성공적으로 최신 지원사업 {len(df)}건을 수집하여 CSV 파일로 저장하였습니다.")
    log_message(f"저장 경로: {output_path}")
    
    # 평가용 리포트 출력 (수집 건수, 결측치 수, 카테고리별 공고 건수)
    log_message("====================================================")
    log_message("              수집 품질 평가 보고서 (EVALUATE)       ")
    log_message("====================================================")
    log_message(f"1. 전체 수집 완료 건수: {len(df)} 건")
    
    log_message("\n2. 컬럼별 결측치(Null) 개수:")
    null_counts = df.isnull().sum()
    for col, null_num in null_counts.items():
        log_message(f"   - {col}: {null_num}개 결측")
        
    log_message("\n3. 카테고리(분야)별 공고 분포 건수:")
    cat_counts = df["category"].value_counts()
    for cat_name, cnt in cat_counts.items():
        log_message(f"   - {cat_name}: {cnt}건")
    log_message("====================================================")

if __name__ == "__main__":
    main()
