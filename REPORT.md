# 판정 보고서

| 항목 | 결과 |
|---|---|
| 인수 시험 | 전부 통과 |
| 자기 점검 미흡 | 2건 |
| 사람 확인 필요 | 0건 |
| 모듈 / 줄 수 | 7개 / 658줄 |
| 요구사항 커버리지 | 12개 중 1개 시험됨 |
| 이번 실행 차감 | 201,183 |

## 어느 시험도 건드리지 않은 요구사항

- 기능1 CLI 공통 규칙
- 기능1 에러 표준화
- 기능3 역색인
- 기능4 정렬 직접 구현
- 기능4-2 커밋 노드 필드
- 기능4-4 REPL
- 기능4-4 REPL 파싱
- 기능5 INIT/BRANCH/SWITCH/COMMIT/LOG/PATH/ANCESTORS/SEARCH
- 기능5 LOG/PATH/ANCESTORS
- 기능5-5 엔트리 포인트
- 커밋 그래프 DAG

## 설계 결정

- 커밋 hash 는 Git 과 같은 방식으로 만든다. tree/parent/author/committer/메시지에 'commit <길이>\0' 헤더를 붙여 SHA-1 을 계산한 40자리 16진수 소문자다. 부모 해시와 타임스탬프가 내용에 들어가 세션 내에서 유일하다. git hash-object 결과와 일치함을 확인했다.
- timestamp 는 커밋 생성 순서대로 기준시각 2024-01-15 09:00:00 에서 커밋마다 60초씩 더한 값을 'YYYY-MM-DD HH:MM:SS' 형식 문자열로 고정한다(첫 커밋 09:00:00, 둘째 09:01:00).
- 명령어 키워드(INIT/BRANCH 등)는 대소문자 무시하여 upper() 비교. 인자 파싱은 따옴표(") 안 공백 유지.
- LOG 위상 정렬 출력은 hash 오름차순으로 in-degree 0 후보 중 가장 작은 것을 먼저 선택하는 Kahn 알고리즘으로 결정적으로 출력한다.
- PATH 는 무방향 BFS, 최단 경로가 여러 개면 경로 문자열 사전순 최소 선택. 없으면 'No path'.
- SEARCH 키워드는 lower() 정규화하여 keyword 역색인 조회. 결과 커밋은 hash 오름차순 출력.
- 정렬은 직접 구현한 안정 병합정렬(merge sort)로 date/author 정렬 수행.
- 에러 메시지: 'Invalid args', 'Unknown branch: <name>', 'Unknown commit: <hash>' 형식 고정.
- 패키지 내부 import 는 전부 상대 import(from .models import X) 로 한다.

## 인수 시험 결과

```
[통과] py_compile


[통과] 금지 규칙 2개: \bsorted\(, \.sort\(

[통과] python main.py stdin='init "Alice"\ncommit "Initial commit"\nlog\nexit\n'
mini-git> Initialized repository.
Current branch: main
Current user: Alice
mini-git> [main 60c5cbb] Initial commit
mini-git> commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00) [main]
Initial commit
mini-git>

[통과] python main.py stdin='init "Alice"\ncommit "Initial commit"\ncommit "Add payment 
mini-git> Initialized repository.
Current branch: main
Current user: Alice
mini-git> [main 60c5cbb] Initial commit
mini-git> [main 09fe3eb] Add payment feature
mini-git> commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00)
Initial commit
commit 09fe3eb7b9e5a54c65177f4345225a37a484e28b (Alice, 2024-01-15 09:01:00) [main]
Add payment feature
mini-git>

[통과] python main.py stdin='init "Alice"\ncommit "Initial commit"\nbranch feature\nswit
mini-git> Initialized repository.
Current branch: main
Current user: Alice
mini-git> [main 60c5cbb] Initial commit
mini-git> Created branch: feature
mini-git> Switched to branch: feature
mini-git> [feature 7e1a49d] Add login feature
mini-git> Switched to branch: main
mini-git> [main 7e6ceaf] Add payment feature
mini-git> Path: 60c5cbb4d52f811a9e4bd8620b75844028012ad2 -> 7e6ceaf665f4e3781b7b8274db9680a4603bfb46
mini-git>

[통과] python main.py stdin='init "Alice"\ncommit "Initial commit"\nbranch feature\nswit
mini-git> Initialized repository.
Current branch: main
Current user: Alice
mini-git> [main 60c5cbb] Initial commit
mini-git> Created branch: feature
mini-git> Switched to branch: feature
mini-git> [feature 7e1a49d] Add login feature
mini-git> Switched to branch: main
mini-git> [main 7e6ceaf] Add payment feature
mini-git> Path: 7e1a49d04a4468e07531f4b4d8186be9e9fe8570 -> 60c5cbb4d52f811a9e4bd8620b75844028012ad2 -> 7e6ceaf665f4e3781b7b8274db9680a4603bfb46
mini-git>

[통과] python main.py stdin='init "Alice"\ncommit "Initial commit"\nbranch feature\nswit
mini-git> Initialized repository.
Current branch: main
Current user: Alice
mini-git> [main 60c5cbb] Initial commit
mini-git> Created branch: feature
mini-git> Switched to branch: feature
mini-git> [feature 7e1a49d] Add login feature
mini-git> commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00) [main]
Initial commit
mini-git>

[통과] python main.py stdin='init "Alice"\ncommit "Add login feature"\ncommit "Fix payme
mini-git> Initialized repository.
Current branch: main
Current user: Alice
mini-git> [main bf1f379] Add login feature
mini-git> [main face537] Fix payment bug
mini-git> Found 1 commit:

commit bf1f3796ded7062b2ed2b4855dd5d4511673d525 (Alice, 2024-01-15 09:00:00)
Add login feature
mini-git>

[통과] python main.py stdin='init "Alice"\ncommit "zeta commit"\ncommit "alpha commit"\n
mini-git> Initialized repository.
Current branch: main
Current user: Alice
mini-git> [main e538098] zeta commit
mini-git> [main ada1486] alpha commit
mini-git> [main 87bcc83] middle commit
mini-git> commit e53809803b2ecce3dbfa1b5d4fc1e10bd1a3b5e9 (Alice, 2024-01-15 09:00:00)
zeta commit
commit ada1486d3396afbf91678d90d545d1258153ca5a (Alice, 2024-01-15 09:01:00)
alpha commit
commit 87bcc8366c4dfdd77cd07ad1bbeb8046985c3b3e (Alice, 2024-01-15 09:02:00) [main]
middle commit
mini-git>

[통과] python main.py stdin='commit "no repo"\nexit\n'
mini-git> Invalid args
mini-git>

[통과] python main.py stdin='init "Alice"\ncommit "Initial commit"\nswitch nope\nexit\n'
mini-git> Initialized repository.
Current branch: main
Current user: Alice
mini-git> [main 60c5cbb] Initial commit
mini-git> Unknown branch: nope
mini-git>

[통과] python main.py stdin='init "Alice"\ncommit "Initial commit"\nancestors ffffff\nex
mini-git> Initialized repository.
Current branch: main
Current user: Alice
mini-git> [main 60c5cbb] Initial commit
mini-git> Unknown commit: ffffff
mini-git>
```

## 자기 점검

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
