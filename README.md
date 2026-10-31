# Mini Git

메모리 상에서 동작하는 CLI 기반 Mini Git 프로그램이다. 커밋 DAG, 브랜치, 로그, 경로 탐색, 조상 탐색, 역색인 검색을 구현한다.

## 실행 방법

루트에서 실행한다.

`python main.py`

실행 후 프롬프트가 반복 출력된다.

`exit` 또는 `quit`로 종료한다.

## 명령어 목록

- `INIT "author"`
- `BRANCH name`
- `SWITCH name`
- `COMMIT "message"`
- `MERGE name`
- `LOG`
- `LOG --sort-by=date`
- `LOG --sort-by=author`
- `PATH <src> <dst>`
- `ANCESTORS <hash>`
- `SEARCH "keyword"`
- `SEARCH --author=name`

명령어 키워드는 대소문자를 구분하지 않는다.  
따옴표 안의 공백은 그대로 유지된다.

## 주요 명령 예시와 실제 출력

### 저장소 초기화와 첫 커밋

입력:
`init "Alice"`
`commit "Initial commit"`
`log`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 000001] Initial commit`
`mini-git> commit 000001 (Alice, 2024-01-15 09:00:00) [main]`
`Initial commit`

### 날짜 정렬 로그

입력:
`init "Alice"`
`commit "Initial commit"`
`commit "Add payment feature"`
`log --sort-by=date`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 000001] Initial commit`
`mini-git> [main 000002] Add payment feature`
`mini-git> commit 000001 (Alice, 2024-01-15 09:00:00)`
`Initial commit`
`commit 000002 (Alice, 2024-01-15 09:01:00) [main]`
`Add payment feature`

### 브랜치 전환과 경로 탐색

입력:
`init "Alice"`
`commit "Initial commit"`
`branch feature`
`switch feature`
`commit "Add login feature"`
`switch main`
`commit "Add payment feature"`
`path 000001 000003`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 000001] Initial commit`
`mini-git> Created branch: feature`
`mini-git> Switched to branch: feature`
`mini-git> [feature 000002] Add login feature`
`mini-git> Switched to branch: main`
`mini-git> [main 000003] Add payment feature`
`mini-git> Path: 000001 -> 000003`

### 분기된 커밋 사이 경로 탐색

입력:
`init "Alice"`
`commit "Initial commit"`
`branch feature`
`switch feature`
`commit "Add login feature"`
`switch main`
`commit "Add payment feature"`
`path 000002 000003`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 000001] Initial commit`
`mini-git> Created branch: feature`
`mini-git> Switched to branch: feature`
`mini-git> [feature 000002] Add login feature`
`mini-git> Switched to branch: main`
`mini-git> [main 000003] Add payment feature`
`mini-git> Path: 000002 -> 000001 -> 000003`

### 조상 조회

입력:
`init "Alice"`
`commit "Initial commit"`
`branch feature`
`switch feature`
`commit "Add login feature"`
`ancestors 000002`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 000001] Initial commit`
`mini-git> Created branch: feature`
`mini-git> Switched to branch: feature`
`mini-git> [feature 000002] Add login feature`
`mini-git> commit 000001 (Alice, 2024-01-15 09:00:00) [main]`
`Initial commit`

### 키워드 검색

입력:
`init "Alice"`
`commit "Add login feature"`
`commit "Fix payment bug"`
`search "login"`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 000001] Add login feature`
`mini-git> [main 000002] Fix payment bug`
`mini-git> Found 1 commit:`

`commit 000001 (Alice, 2024-01-15 09:00:00)`
`Add login feature`

### 작성자 정렬 로그

입력:
`init "Alice"`
`commit "zeta commit"`
`commit "alpha commit"`
`commit "middle commit"`
`log --sort-by=author`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 000001] zeta commit`
`mini-git> [main 000002] alpha commit`
`mini-git> [main 000003] middle commit`
`mini-git> commit 000001 (Alice, 2024-01-15 09:00:00)`
`zeta commit`
`commit 000002 (Alice, 2024-01-15 09:01:00)`
`alpha commit`
`commit 000003 (Alice, 2024-01-15 09:02:00) [main]`
`middle commit`

### 오류 출력

입력:
`commit "no repo"`

출력:
`mini-git> Invalid args`

입력:
`init "Alice"`
`commit "Initial commit"`
`switch nope`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 000001] Initial commit`
`mini-git> Unknown branch: nope`

입력:
`init "Alice"`
`commit "Initial commit"`
`ancestors ffffff`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 000001] Initial commit`
`mini-git> Unknown commit: ffffff`

## 모듈 구조와 각 모듈의 책임

### `minigit.main`
- REPL 실행
- 프롬프트 출력
- `exit`, `quit` 처리
- `commands.dispatch()` 호출

### `minigit.commands`
- 한 줄 명령 토큰화
- 명령어/옵션 파싱
- `Repository` 메서드 호출
- 커밋 출력 문자열 생성
- 예외를 사용자 메시지로 변환

### `minigit.repo`
- 저장소 전체 상태 관리
- 커밋 맵, 브랜치, HEAD, 현재 사용자, 역색인 보관
- `init`, `branch`, `switch`, `commit`, `merge`, `log`, `path`, `ancestors`, `search` 동작 수행
- 해시 생성, 타임스탬프 생성, 현재 브랜치 판별

### `minigit.graph`
- 커밋 DAG 알고리즘 제공
- 위상 정렬
- 무방향 최단 경로 탐색
- 조상 탐색

### `minigit.sorting`
- 표준 정렬 API 없이 안정 병합정렬 구현
- 날짜 기준 정렬
- 작성자 기준 정렬

### `minigit.index`
- 메시지 키워드 역색인
- 작성자 역색인
- 토큰화 및 인덱스 조회

### `minigit.models`
- `Commit` 모델 정의
- 공용 예외 및 오류 메시지 클래스 정의

## 요구사항별 구현 위치

### CLI 공통 규칙
- 명령어 대소문자 무시: `minigit.commands.dispatch`
- 따옴표 포함 토큰 파싱: `minigit.commands.tokenize_line`
- 옵션 처리:
  - `LOG --sort-by=date|author`: `minigit.commands.dispatch`
  - `SEARCH --author=`: `minigit.commands.dispatch`
- 표준 오류 메시지:
  - `Invalid args`: `minigit.models.InvalidArgs`
  - `Unknown branch: <name>`: `minigit.models.UnknownBranch`
  - `Unknown commit: <hash>`: `minigit.models.UnknownCommit`

### 커밋 그래프
- 커밋 노드 필드: `minigit.models.Commit`
- 커밋 저장소 해시맵: `minigit.repo.Repository.commits`
- 부모 연결 유지: `minigit.repo.Repository.commit`, `merge`
- DAG 탐색:
  - 위상 정렬: `minigit.graph.topo_order`
  - 경로 탐색: `minigit.graph.shortest_path`
  - 조상 탐색: `minigit.graph.ancestors`

### 역색인
- 토큰화: `minigit.index.tokenize`
- 인덱스 저장/갱신: `minigit.index.InvertedIndex.add`
- 키워드 조회: `minigit.index.InvertedIndex.by_keyword`
- 작성자 조회: `minigit.index.InvertedIndex.by_author`
- 검색 명령 연결: `minigit.repo.search_keyword`, `minigit.repo.search_author`

### 정렬 알고리즘 직접 구현
- 안정 병합정렬: `minigit.sorting.merge_sort`
- 날짜 정렬: `minigit.sorting.sort_commits_by_date`
- 작성자 정렬: `minigit.sorting.sort_commits_by_author`

### 명령어 기능
- `INIT`: `minigit.repo.Repository.init`
- `BRANCH`: `minigit.repo.Repository.branch`
- `SWITCH`: `minigit.repo.Repository.switch`
- `COMMIT`: `minigit.repo.Repository.commit`
- `MERGE`: `minigit.repo.Repository.merge`
- `LOG`: `minigit.repo.Repository.log`
- `PATH`: `minigit.repo.Repository.path`
- `ANCESTORS`: `minigit.repo.Repository.ancestors`
- `SEARCH`: `minigit.repo.Repository.search_keyword`, `search_author`

## 커밋 그래프 구조 설명

커밋은 `Commit(hash, message, author, timestamp, parents)` 형태의 노드다.  
각 커밋은 부모 해시 목록 `parents`를 가진다.

저장소는 다음 상태를 유지한다.

- `commits: dict[str, Commit]` — 해시로 커밋 조회
- `branches: dict[str, str | None]` — 브랜치가 가리키는 커밋
- `head: str | None` — 현재 HEAD 커밋
- `current_branch: str | None` — 현재 브랜치 이름

### 해시와 타임스탬프
- 커밋 해시는 1부터 증가하는 값을 6자리 16진수 소문자로 만든다.
- 예: `000001`, `00000a`
- 세션 내 카운터로 유일성이 보장된다.
- 타임스탬프는 `2024-01-15 09:00:00`부터 시작하고 커밋마다 60초씩 증가한다.
- 형식은 `YYYY-MM-DD HH:MM:SS` 문자열이다.

### `LOG`의 위상 정렬
기본 `LOG`는 최신순이 아니라 부모가 항상 먼저 나오도록 출력한다.  
구현은 Kahn 알고리즘 기반 위상 정렬이며, in-degree 0 후보가 여러 개면 해시 오름차순으로 가장 작은 것을 먼저 선택한다.  
구현 위치는 `minigit.graph.topo_order`이다.

### `PATH`
`PATH src dst`는 부모 링크를 무방향 간선으로 보고 BFS로 최단 경로를 찾는다.  
최단 경로가 여러 개면 `hash1->hash2->...` 문자열 기준 사전순으로 가장 작은 경로를 선택한다.  
구현 위치는 `minigit.graph.shortest_path`이다.

### `ANCESTORS`
지정 커밋에서 부모 방향으로 도달 가능한 모든 조상을 탐색한다.  
결과는 해시 오름차순으로 반환된다.  
구현 위치는 `minigit.graph.ancestors`이다.

## 정렬 알고리즘 설명

정렬은 Python의 `sorted()`나 `list.sort()`를 사용하지 않고 직접 구현한 안정 병합정렬을 사용한다.

구현:
- `minigit.sorting.merge_sort`
- 내부 병합 함수 `_merge`

특징:
- 입력 리스트를 반씩 나누어 재귀적으로 정렬한 뒤 병합한다.
- 병합 시 `left_key <= right_key` 조건으로 왼쪽 원소를 먼저 선택해 안정성을 유지한다.
- 기준 함수 `key`를 받아 비교 기준을 바꿀 수 있다.

적용:
- 날짜 정렬: `commit.timestamp` 기준 오름차순
- 작성자 정렬: `commit.author` 기준 오름차순

`Repository.log()`는 먼저 위상 순서 목록을 만든 뒤, 정렬 옵션이 있으면 그 목록에 병합정렬을 적용한다.

## 역색인 설명

역색인은 모든 커밋을 매번 순회하지 않고 검색 후보를 바로 찾기 위한 구조다.

구현체는 `minigit.index.InvertedIndex`이다.

### 저장 구조
- `keyword -> commit_hash 목록`
- `author -> commit_hash 목록`

### 키워드 인덱싱
- 메시지를 `split()`으로 공백 기준 분리
- 각 토큰을 `lower()`로 소문자 정규화
- 한 커밋 안에서 같은 토큰은 `seen_tokens`로 중복 등록하지 않음

예:
- 메시지: `Add login feature`
- 저장 토큰: `add`, `login`, `feature`

### 검색 동작
- `SEARCH "login"`: 키워드를 소문자로 바꿔 keyword 인덱스 조회
- `SEARCH --author=Alice`: author 인덱스 조회
- 조회된 해시 목록은 `Repository._sort_hashes()`로 해시 오름차순 정렬 후 커밋 객체로 변환해 출력한다.

## 출력 형식

커밋 출력 형식:

`commit <hash> (<author>, <timestamp>)`
`<message>`

브랜치가 해당 커밋을 가리키고 있으면 헤더 끝에 `[branch]`가 붙는다.

예:
`commit 000001 (Alice, 2024-01-15 09:00:00) [main]`
`Initial commit`

## 패키지 구성

- `minigit/main.py`
- `minigit/commands.py`
- `minigit/repo.py`
- `minigit/graph.py`
- `minigit/sorting.py`
- `minigit/index.py`
- `minigit/models.py`

패키지 내부 import는 모두 상대 import를 사용한다.
