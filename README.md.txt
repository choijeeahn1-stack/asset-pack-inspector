# 창작 에셋 검수·패키징 도구
## 환경 및 의존성
- Python 3.10 이상 권장(표준 라이브러리만 사용, 외부 패키지 없음)
## 파일 구성
- `before.py`: 구조 개선 전 기본 프로그램
- `after.py`: Strategy 패턴(`PackPolicy`) 및 `mobile_demo` 전략 추가 프로그램
- `test_assets.py`: 개선 전후 비교 및 기능 변경 단위 검사
- `sample_assets.json`: 테스트 및 실행용 에셋 예시 데이터
- `README.md`: 실행 및 검사 안내
## 실행 및 검사 방법
1. 단위 검사 실행:
   `python -m unittest discover -s . -p "test_*.py" -v`