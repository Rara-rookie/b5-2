# Mini Git 설계 및 구현 문서

## 개요

이 프로그램은 메모리 상에서 동작하는 CLI 기반 Mini Git이다. 저장소 초기화, 브랜치 생성/전환, 커밋 생성, 로그 출력, 경로 탐색, 조상 조회, 키워드/작성자 검색을 지원한다. 실행 진입점은 `minigit.main`이며, 실행 명령은 `python main.py`이다.

패키지 내부 import 는 모두 상대 import 를 사용한다.

## 요구사항 분해

### 1. CLI 공통 규칙
- 명령어 키워드는 대소문자를 구분하지 않고 `upper()` 비교로 처리한다.
- 한 줄 입력은 따옴표 안의 공백을 유지하도록 직접 토큰화한다.
- 잘못된 입력은 `Invalid args` 로 처리한다.
- 존재하지 않는 브랜치는 `Unknown branch: <name>` 형식으로 처리한다.
- 존재하지 않는 커밋은 `Unknown commit: <hash>` 형식으로 처리한다.
- `exit`, `quit` 입력 시 REPL 을 종료한다.

### 2. 저장소 및 브랜치 관리
- `INIT <author>`
  - 저장소를 초기화한다.
  - `main` 브랜치를 만들고 HEAD 를 설정한다.
  - 현재 사용자를 설정한다.
- `BRANCH <name>`
  - 현재 HEAD 를 가리키는 브랜치를 생성한다.
- `SWITCH <name>`
  - 지정 브랜치로 HEAD 를 이동한다.

### 3. 커밋 그래프
- 커밋 노드는 `hash`, `message`, `author`, `timestamp`, `parents` 를 가진다.
- 커밋은 부모 해시 목록으로 연결된다.
- 일반 커밋은 현재 HEAD 를 부모로 사용한다.
- 구현에는 merge commit 생성 기능도 포함되어 부모 2개를 가질 수 있다.
- 커밋 저장소는 `dict[str, Commit]` 으로 관리한다.

### 4. 해시와 시간 규칙
- 커밋 hash 는 Git 과 같은 방식(커밋 내용의 SHA-1, 40자리 16진수 소문자)으로 생성한다.
  - 예: `60c5cbb4d52f811a9e4bd8620b75844028012ad2`
- timestamp 는 실제 현재 시간이 아니라 고정 규칙으로 생성한다.
- 기준 시각은 `2024-01-15 09:00:00` 이고, 커밋마다 60초씩 증가한다.
- 형식은 `YYYY-MM-DD HH:MM:SS` 문자열이다.

### 5. 로그 및 탐색
- `LOG`
  - 부모가 자식보다 항상 먼저 나오도록 출력한다.
  - 위상 정렬 성격의 순서를 사용한다.
- `LOG --sort-by=date`
  - timestamp 오름차순 정렬이다.
- `LOG --sort-by=author`
  - author 오름차순 정렬이다.
- `PATH <src> <dst>`
  - 부모 연결을 무방향 간선으로 간주한 최단 경로를 구한다.
  - 경로가 없으면 `No path` 를 출력한다.
  - 여러 최단 경로가 있으면 경로 문자열 사전순 최소를 선택한다.
- `ANCESTORS <hash>`
  - 해당 커밋의 모든 조상을 출력한다.

### 6. 검색 및 역색인
- 메시지는 공백 기준 분리 후 `lower()` 정규화한 토큰으로 인덱싱한다.
- 최소 2종 인덱스를 유지한다.
  - `keyword -> commit_hash 목록`
  - `author -> commit_hash 목록`
- `SEARCH <keyword>`
  - 키워드 역색인으로 조회한다.
- `SEARCH --author=<author>`
  - 작성자 역색인으로 조회한다.
- 검색 결과는 hash 오름차순으로 출력한다.

### 7. 정렬 제약
- `sorted()` 와 `list.sort()` 를 사용하지 않는다.
- 직접 구현한 안정 병합정렬로 정렬한다.

## 모듈 계약과 설계 결정

## 패키지 구조
- 패키지: `minigit`
- 진입점: `minigit.main`
- 실행 명령: `python main.py`

## 설계 결정

### 해시 생성
- 커밋 hash 는 tree/parent/author/committer/메시지에 `commit <길이>\0` 헤더를 붙여 SHA-1 으로 계산한다.
- 세션 내 유일성은 `_commit_counter` 로 보장한다.

### timestamp 생성
- 기준 시각 `2024-01-15 09:00:00` 부터 커밋 순서대로 60초씩 증가시킨 문자열을 만든다.
- 첫 커밋은 `09:00:00`, 둘째는 `09:01:00` 이다.

### 명령 파싱
- 명령어 키워드는 대소문자를 무시하고 `upper()` 비교한다.
- 입력 토큰화는 따옴표 안 공백을 유지한다.
- 따옴표가 닫히지 않으면 `Invalid args` 를 발생시킨다.

### LOG 순서
- 기본 `LOG` 는 Kahn 알고리즘으로 위상 정렬한다.
- in-degree 0 후보가 여러 개면 hash 오름차순으로 가장 작은 해시를 먼저 선택한다.
- 결과는 결정적이다.

### PATH 선택 규칙
- 무방향 BFS 로 최단 거리 레벨을 계산한다.
- 여러 최단 경로가 가능하면 `hash1->hash2->...` 문자열 기준 사전순 최소 경로를 고른다.

### SEARCH 결과 규칙
- 키워드는 `lower()` 정규화 후 keyword 역색인을 조회한다.
- 작성자는 author 역색인을 그대로 조회한다.
- 결과 해시는 오름차순으로 정렬해 출력한다.

### 정렬 방식
- `date`, `author` 정렬은 직접 구현한 안정 병합정렬을 사용한다.
- 동률일 때는 입력 순서가 유지된다.

### 에러 메시지 형식
- `Invalid args`
- `Unknown branch: <name>`
- `Unknown commit: <hash>`

### import 규칙
- 패키지 내부 import 는 모두 상대 import 를 사용한다.

## 모듈 계약

### `models.py`
커밋 모델과 공용 예외를 정의한다.
- `Commit.__init__(hash: str, message: str, author: str, timestamp: str, parents: list[str]) -> None`
- `MiniGitError.__init__(message: str) -> None`
- `UnknownBranch.__init__(name: str) -> None`
- `UnknownCommit.__init__(hash: str) -> None`
- `InvalidArgs.__init__(message: str = 'Invalid args') -> None`

### `sorting.py`
안정 병합정렬과 커밋 정렬 함수를 제공한다.
- `merge_sort(items: list, key: callable) -> list`
- `sort_commits_by_date(commits: list[Commit]) -> list[Commit]`
- `sort_commits_by_author(commits: list[Commit]) -> list[Commit]`

### `graph.py`
커밋 DAG 위의 알고리즘을 제공한다.
- `topo_order(commits: dict[str, Commit]) -> list[str]`
- `shortest_path(commits: dict[str, Commit], src: str, dst: str) -> list[str] | None`
- `ancestors(commits: dict[str, Commit], start: str) -> list[str]`

### `index.py`
역색인을 관리한다.
- `tokenize(message: str) -> list[str]`
- `InvertedIndex.__init__() -> None`
- `InvertedIndex.add(commit: Commit) -> None`
- `InvertedIndex.by_keyword(keyword: str) -> list[str]`
- `InvertedIndex.by_author(author: str) -> list[str]`

### `repo.py`
저장소 상태와 명령 동작을 담당한다.
- 상태
  - `commits`
  - `branches`
  - `head`
  - `current_branch`
  - `author`
  - `index`
  - `_commit_counter`
- 메서드
  - `Repository.__init__() -> None`
  - `Repository.init(author: str) -> str`
  - `Repository.branch(name: str) -> str`
  - `Repository.switch(name: str) -> str`
  - `Repository.commit(message: str) -> Commit`
  - `Repository.merge(name: str) -> Commit`
  - `Repository.log(sort_by: str | None = None) -> list[Commit]`
  - `Repository.path(src: str, dst: str) -> list[str] | None`
  - `Repository.ancestors(hash: str) -> list[Commit]`
  - `Repository.search_keyword(keyword: str) -> list[Commit]`
  - `Repository.search_author(author: str) -> list[Commit]`
  - `Repository.current_branch_of(hash: str) -> str | None`

### `commands.py`
입력 파싱과 출력 문자열 생성을 담당한다.
- `tokenize_line(line: str) -> list[str]`
- `dispatch(repo: Repository, line: str) -> str`
- `format_commit(commit: Commit, branch: str | None = None) -> str`

### `main.py`
REPL 을 실행한다.
- `main() -> None`
- `run_repl(input_fn: callable = input, output_fn: callable = print) -> None`

## 단계별 실행 계획

### 1단계: 데이터 모델과 예외 정의
- `Commit` 클래스 정의
- 공통 예외와 표준 메시지 정의

### 2단계: 저장소 상태 구현
- 커밋 맵, 브랜치 맵, HEAD, 현재 브랜치, 사용자, 카운터 초기화
- `init`, `branch`, `switch`, `commit` 동작 구현

### 3단계: 해시와 timestamp 생성 규칙 구현
- SHA-1 기반 40자리 hash 생성, 접두어 조회(resolve)
- 고정 기준 시각 + 60초 증가 timestamp 생성

### 4단계: 역색인 구현
- 메시지 토큰화
- keyword / author 인덱스 추가 및 조회 구현

### 5단계: 그래프 알고리즘 구현
- 위상 정렬
- 무방향 BFS 최단 경로
- 조상 탐색

### 6단계: 정렬 알고리즘 구현
- 안정 병합정렬 작성
- date / author 기준 커밋 정렬 함수 작성

### 7단계: 명령 파서와 디스패처 구현
- 따옴표 보존 토큰화
- 각 명령을 `Repository` 메서드에 연결
- 출력 포맷 구성

### 8단계: REPL 구현
- 프롬프트 출력
- 반복 입력 처리
- `exit`, `quit`, EOF 종료 처리

### 9단계: 인수 시험 검증
- 요구된 명령 시나리오를 실행
- 출력 문자열과 에러 메시지 확인
- 금지 정렬 API 미사용 확인

## 인수 시험 목록과 각 시험이 확인하는 것

### 1. 첫 커밋 해시 생성
- 확인값: `60c5cbb4d52f811a9e4bd8620b75844028012ad2`(Alice, `Initial commit`)
- 확인 내용: 커밋 hash 가 Git 방식 SHA-1 40자리 16진수인지 확인한다.

### 2. 둘째 커밋 timestamp 생성
- 확인값: `2024-01-15 09:01:00`
- 확인 내용: 커밋마다 60초씩 증가하는 고정 timestamp 규칙을 확인한다.

### 3. 직선 경로 PATH
- 확인값: `60c5cbb… -> 7e6ceaf…`
- 확인 내용: 같은 라인의 커밋 사이 최단 경로 계산이 올바른지 확인한다.

### 4. 분기 포함 PATH
- 확인값: `7e1a49d… -> 60c5cbb… -> 7e6ceaf…`
- 확인 내용: 부모 연결을 무방향 간선으로 처리하는 BFS 경로 탐색을 확인한다.

### 5. ANCESTORS
- 확인값: `60c5cbb…` (Initial commit)
- 확인 내용: 특정 커밋의 모든 조상을 빠짐없이 찾는지 확인한다.

### 6. SEARCH 키워드
- 확인값: `bf1f379…` (Add login feature)
- 확인 내용: 메시지 토큰 기반 keyword 역색인 조회가 동작하는지 확인한다.

### 7. LOG --sort-by=date
- 확인값: `2024-01-15 09:00:00`
- 확인 내용: date 기준 정렬과 출력 포맷을 확인한다.

### 8. 초기화 전 COMMIT
- 확인값: `Invalid args`
- 확인 내용: 저장소가 준비되지 않은 상태의 명령 오류 처리를 확인한다.

### 9. 존재하지 않는 브랜치 SWITCH
- 확인값: `Unknown branch: nope`
- 확인 내용: 브랜치 존재 여부 검증과 표준 에러 메시지를 확인한다.

### 10. 존재하지 않는 커밋 ANCESTORS
- 확인값: `Unknown commit: ffffff`
- 확인 내용: 커밋 존재 여부 검증과 표준 에러 메시지를 확인한다.

## 실제 실행으로 확인된 동작

### REPL 기본 동작
- 프롬프트는 `mini-git>` 이다.
- `init`, `commit`, `log`, `path`, `search`, `switch`, `ancestors` 시나리오가 실행되었다.
- `exit` 로 종료된다.

### 로그 출력
- 단일 커밋 로그에서 현재 브랜치 표시가 함께 출력된다.
- 여러 커밋 로그에서 부모가 먼저, 자식이 나중에 출력된다.
- `LOG --sort-by=author` 실행이 확인되었다.

### 검색 출력
- 키워드 검색 시 `Found 1 commit:` 형식이 출력된다.
- 결과 커밋 본문이 함께 출력된다.

### 금지 규칙 준수
- `py_compile` 통과
- `sorted(`, `.sort` 사용 금지 검사 통과

## 위험 요소와 대응

### 1. 따옴표 파싱 오류
- 위험: 공백 포함 인자를 잘못 분리하면 명령 전체가 오작동한다.
- 대응: `tokenize_line` 에서 따옴표 상태를 추적하고, 닫히지 않은 경우 `Invalid args` 를 발생시킨다.

### 2. 비결정적 출력 순서
- 위험: 딕셔너리 순회나 탐색 순서에 따라 `LOG`, `PATH`, `SEARCH` 결과가 달라질 수 있다.
- 대응:
  - `LOG` 는 hash 기준 Kahn 알고리즘을 사용한다.
  - `PATH` 는 인접 정점을 hash 오름차순으로 구성하고, 최단 경로 중 사전순 최소를 선택한다.
  - `SEARCH` 결과는 hash 오름차순으로 정렬한다.

### 3. 정렬 API 사용 금지 위반
- 위험: 내장 정렬을 사용하면 과제 제약을 위반한다.
- 대응: 병합정렬과 삽입 정렬만 직접 구현해 사용한다.

### 4. 초기화 전 명령 처리
- 위험: 저장소 상태가 없는 경우 `commit`, `branch`, `log` 등이 비정상 동작할 수 있다.
- 대응: `Repository.commit` 에서 현재 브랜치와 사용자를 검사해 `Invalid args` 로 처리한다.

### 5. 브랜치/커밋 참조 오류
- 위험: 존재하지 않는 이름이나 해시 접근 시 런타임 오류가 발생할 수 있다.
- 대응: `UnknownBranch`, `UnknownCommit` 예외를 사용해 명확하게 차단한다.

### 6. 조상/경로 탐색 중 중복 방문
- 위험: 그래프 순회에서 중복 방문으로 비효율 또는 잘못된 결과가 생길 수 있다.
- 대응:
  - `ancestors` 는 `visited` 집합으로 중복 방문을 막는다.
  - `shortest_path` 는 BFS 거리 맵을 사용해 최단 거리만 유지한다.

### 7. 브랜치 표시의 해석 차이
- 위험: 한 커밋이 현재 브랜치가 아닌 다른 브랜치 HEAD 일 때 어떤 브랜치를 표시할지 혼동될 수 있다.
- 대응: `current_branch_of` 는 해당 해시를 가리키는 브랜치가 있으면 그 이름을 반환하고, 없으면 표시하지 않는다.

## 실행 방법

- 실행: `python main.py`

## 지원 명령

- `INIT "<author>"`
- `BRANCH <name>`
- `SWITCH <name>`
- `COMMIT "<message>"`
- `MERGE <name>`
- `LOG`
- `LOG --sort-by=date`
- `LOG --sort-by=author`
- `PATH <src> <dst>`
- `ANCESTORS <hash>`
- `SEARCH "<keyword>"`
- `SEARCH --author=<author>`
- `exit`
- `quit`
