주의: 문서에서 진입점이 `minigit.main`, 파일 경로가 `minigit/*.py`로 기술되었으나, 제출 파일은 최상위에 있고 상대 import(`.models`)를 사용한다. 실행 결과는 `python main.py`로 통과했으므로 실제 패키지 구조로 판단.

| 요구사항 | 상태 | 근거 |
|---|---|---|
| 명령어 대소문자 무시 | 충족 | commands.py `command = tokens[0].upper()` 비교 |
| 공백 포함 인자 따옴표 처리 | 충족 | commands.py `tokenize_line` in_quotes 추적, 실행 `init "Alice"` 정상 |
| 옵션 표기 통일 (`--author=`, `--sort-by=`) | 충족 | commands.py `arg.startswith("--author=")`, `--sort-by=date/author` 처리 |
| 표준 에러 메시지 (`Invalid args`, `Unknown branch:`, `Unknown commit:`) | 충족 | models.py 예외 클래스, 실행 출력 `Invalid args`/`Unknown branch: nope`/`Unknown commit: ffffff` |
| 커밋 노드 필드 (hash/message/author/timestamp/parents) | 충족 | models.py `Commit.__init__` 5개 필드 |
| 각 커밋 0개 이상 부모 | 충족 | repo.py `commit`에서 head 있으면 parents 추가, `merge`에서 부모 2개 |
| DAG 구조 | 충족 | repo.py commit/merge는 기존 커밋만 부모로 사용, 순환 불가 |
| 해시맵 기반 조회 | 충족 | repo.py `self.commits: dict[str, Commit]` |
| 커밋 hash 세션 내 유일 | 충족 | repo.py `_compute_hash` (SHA-1, Git 커밋 객체 형식), 부모 해시·타임스탬프가 내용에 포함 |
| 역색인: 순회 없이 후보 조회 | 충족 | index.py `by_keyword`/`by_author` dict 조회 |
| 키워드 추출 (split+lower) | 충족 | index.py `tokenize` `message.split()` + `part.lower()` |
| 2종 인덱스 (keyword/author) | 충족 | index.py `_keyword_index`, `_author_index` |
| 표준 정렬 API 금지 | 충족 | 금지 규칙 검사 통과, sorting.py 직접 병합정렬 구현 |
| 비교 기준 변경 가능 정렬 | 충족 | sorting.py `merge_sort(items, key)`, date/author 함수 |
| INIT: 초기화+main 브랜치+HEAD+author | 충족 | repo.py `init`, 실행 `Current branch: main`/`Current user: Alice` |
| BRANCH: HEAD 가리키는 새 브랜치 | 충족 | repo.py `branch` `self.branches[name]=self.head` |
| SWITCH: HEAD 이동 | 충족 | repo.py `switch`, 실행 `Switched to branch: feature` |
| COMMIT: HEAD 부모 커밋+역색인 갱신 | 충족 | repo.py `commit` parents=[head], `self.index.add` |
| LOG: 부모가 자식보다 먼저 출력 | 충족 | graph.py `topo_order` Kahn 알고리즘, 실행 로그 확인 |
| LOG --sort-by=date | 충족 | repo.py `log` date분기, sorting.py `sort_commits_by_date` |
| LOG --sort-by=author | 충족 | 실행 `log --sort-by=author` 출력 확인 |
| PATH: 무방향 최단 경로 | 충족 | graph.py `shortest_path` BFS, 실행 `Path: 7e1a49d… -> 60c5cbb… -> 7e6ceaf…` (전체 40자리 해시) |
| PATH: 경로 없으면 No path | 충족 | commands.py `if path is None: return "No path"` |
| PATH: 사전순 최소 경로 선택 | 충족 | graph.py `build_path` candidate_str < best_str 비교 |
| ANCESTORS: 모든 조상 출력 | 충족 | graph.py `ancestors` 스택 탐색, repo.py 검증 |
| SEARCH keyword (역색인) | 충족 | repo.py `search_keyword`, 실행 `Found 1 commit:` |
| SEARCH --author= (역색인) | 충족 | repo.py `search_author` `self.index.by_author` |
| REPL 프롬프트 반복+exit/quit 종료 | 충족 | main.py `run_repl` while 루프, `in ("exit","quit")` break |
| 엔트리포인트 main.py + README.md | 충족 | main.py 존재, README.md 생성됨 |
| 알고리즘 로직 함수/클래스 분리 | 충족 | graph.py/sorting.py/index.py 별도 모듈 |
| 주요 함수/클래스 docstring | 충족 | 각 모듈 함수에 docstring 존재 |
| 보너스: diff | 미흡 | diff 명령 미구현, commands.py에 없음 |
| 보너스: merge | 충족 | repo.py `merge` 부모 2개 커밋 생성, commands.py MERGE 처리 |
| 보너스: 정렬 알고리즘 2개 비교 | 미흡 | merge_sort와 삽입정렬(_sort_hashes) 존재하나 실행시간 비교 기능 없음 |
