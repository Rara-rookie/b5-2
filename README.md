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
`mini-git> [main 60c5cbb] Initial commit`
`mini-git> commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00) [main]`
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
`mini-git> [main 60c5cbb] Initial commit`
`mini-git> [main 09fe3eb] Add payment feature`
`mini-git> commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00)`
`Initial commit`
`commit 09fe3eb7b9e5a54c65177f4345225a37a484e28b (Alice, 2024-01-15 09:01:00) [main]`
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
`path 60c5cbb 7e6ceaf`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 60c5cbb] Initial commit`
`mini-git> Created branch: feature`
`mini-git> Switched to branch: feature`
`mini-git> [feature 7e1a49d] Add login feature`
`mini-git> Switched to branch: main`
`mini-git> [main 7e6ceaf] Add payment feature`
`mini-git> Path: 60c5cbb4d52f811a9e4bd8620b75844028012ad2 -> 7e6ceaf665f4e3781b7b8274db9680a4603bfb46`

### 분기된 커밋 사이 경로 탐색

입력:
`init "Alice"`
`commit "Initial commit"`
`branch feature`
`switch feature`
`commit "Add login feature"`
`switch main`
`commit "Add payment feature"`
`path 7e1a49d 7e6ceaf`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 60c5cbb] Initial commit`
`mini-git> Created branch: feature`
`mini-git> Switched to branch: feature`
`mini-git> [feature 7e1a49d] Add login feature`
`mini-git> Switched to branch: main`
`mini-git> [main 7e6ceaf] Add payment feature`
`mini-git> Path: 7e1a49d04a4468e07531f4b4d8186be9e9fe8570 -> 60c5cbb4d52f811a9e4bd8620b75844028012ad2 -> 7e6ceaf665f4e3781b7b8274db9680a4603bfb46`

### 조상 조회

입력:
`init "Alice"`
`commit "Initial commit"`
`branch feature`
`switch feature`
`commit "Add login feature"`
`ancestors 7e1a49d`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 60c5cbb] Initial commit`
`mini-git> Created branch: feature`
`mini-git> Switched to branch: feature`
`mini-git> [feature 7e1a49d] Add login feature`
`mini-git> commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00) [main]`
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
`mini-git> [main bf1f379] Add login feature`
`mini-git> [main face537] Fix payment bug`
`mini-git> Found 1 commit:`

`commit bf1f3796ded7062b2ed2b4855dd5d4511673d525 (Alice, 2024-01-15 09:00:00)`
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
`mini-git> [main e538098] zeta commit`
`mini-git> [main ada1486] alpha commit`
`mini-git> [main 87bcc83] middle commit`
`mini-git> commit e53809803b2ecce3dbfa1b5d4fc1e10bd1a3b5e9 (Alice, 2024-01-15 09:00:00)`
`zeta commit`
`commit ada1486d3396afbf91678d90d545d1258153ca5a (Alice, 2024-01-15 09:01:00)`
`alpha commit`
`commit 87bcc8366c4dfdd77cd07ad1bbeb8046985c3b3e (Alice, 2024-01-15 09:02:00) [main]`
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
`mini-git> [main 60c5cbb] Initial commit`
`mini-git> Unknown branch: nope`

입력:
`init "Alice"`
`commit "Initial commit"`
`ancestors ffffff`

출력:
`mini-git> Initialized repository.`
`Current branch: main`
`Current user: Alice`
`mini-git> [main 60c5cbb] Initial commit`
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
- 커밋 해시는 실제 Git 과 같은 방식으로 만든다. 커밋 내용(tree, parent, author, committer, 메시지)에 `commit <길이>\0` 헤더를 붙여 SHA-1 을 계산한 40자리 16진수 소문자다.
- 예: `60c5cbb4d52f811a9e4bd8620b75844028012ad2`. 같은 내용을 `git hash-object -t commit --literally --stdin` 에 넣으면 같은 값이 나온다.
- `[main 60c5cbb]` 처럼 커밋·병합 직후 한 줄 출력은 앞 7자리만 보여 준다. `LOG`/`SEARCH`/`ANCESTORS` 는 전체 40자리를 출력한다.
- `PATH`/`ANCESTORS` 인자는 전체 해시 또는 4자리 이상의 유일한 접두어를 받는다. 접두어가 없거나 둘 이상과 겹치면 `Unknown commit: <입력값>` 이다.
- 파일을 저장하지 않으므로 모든 커밋의 tree 는 Git 의 빈 트리 해시(`4b825dc642cb6eb9a060e54bf8d69288fbee4904`)다.
- 해시가 커밋 내용에서 나오므로 같은 명령을 넣으면 항상 같은 해시가 나와 테스트와 출력 비교가 재현된다. 부모 해시와 타임스탬프가 내용에 들어가므로 이력이 다르면 해시도 다르다.
- 세션 내 유일성: 타임스탬프가 커밋마다 60초씩 늘고 부모 해시가 내용에 들어가 두 커밋의 입력이 같을 수 없다. SHA-1 충돌 확률은 이 규모에서 무시할 수 있다.
- 해시가 40자리로 고정 폭이라 문자열 비교가 곧 사전순 비교다. `LOG` 의 위상 정렬 후보 선택, `SEARCH` 결과 정렬, `PATH` 의 사전순 최소 경로가 이 성질에 기대고 있다. 해시는 내용에서 나오므로 정렬 순서가 생성 순서와 같지는 않지만 항상 같은 입력에서 같은 순서가 나온다.
- 타임스탬프는 `2024-01-15 09:00:00`부터 시작하고 커밋마다 60초씩 증가한다.
- 형식은 `YYYY-MM-DD HH:MM:SS` 문자열이다.

### `LOG`의 위상 정렬
기본 `LOG`는 최신순이 아니라 부모가 항상 먼저 나오도록 출력한다.  
구현은 Kahn 알고리즘 기반 위상 정렬이며, in-degree 0 후보가 여러 개면 해시 오름차순으로 가장 작은 것을 먼저 선택한다.  
같은 저장소 상태에서 `LOG` 는 항상 같은 순서로 나온다(후보 선택이 해시 오름차순으로 고정).
부모 링크는 이미 존재하는 커밋만 가리키므로 순환이 생길 수 없다. 만약 순환이 있어 정렬하지 못하면 `topo_order` 는 빈 리스트를 반환하고 `LOG` 는 아무것도 출력하지 않는다.
복잡도는 후보와 자식 목록을 삽입 정렬로 유지하므로 최악 O(V²)이다(병목 절 참고).
구현 위치는 `minigit.graph.topo_order`이다.

### `PATH`
`PATH src dst`는 부모 링크를 무방향 간선으로 보고 BFS로 최단 경로를 찾는다.  
최단 경로가 여러 개면 `hash1->hash2->...` 문자열 기준 사전순으로 가장 작은 경로를 선택한다.  
구현은 dst 에서 BFS 로 모든 커밋까지의 거리를 구한 뒤, src 에서 거리가 1 줄어드는 이웃 중 해시가 가장 작은 것을 골라 내려가는 반복문이다.
해시가 고정 폭이라 이렇게 고른 경로가 사전순으로 가장 작은 최단 경로와 같다. 반복문이므로 이력이 아주 길어도(커밋 5,000개 사슬에서 확인) 재귀 깊이 제한에 걸리지 않는다.
BFS 를 쓴 이유는 간선에 가중치가 없는 그래프에서 최단 경로를 방문 순서만으로 보장하기 때문이다. 복잡도는 O(V+E)이다(인접 목록을 정렬 삽입으로 만들 때는 O(V²)까지).
커밋이 존재하지 않으면 `Unknown commit: <해시>` 를 출력한다. 두 커밋이 모두 존재하지만 이어지는 경로가 없으면 `No path` 를 출력한다. 예: 첫 커밋 전에 `BRANCH other` 로 브랜치를 만들고 두 브랜치에서 각각 커밋하면 뿌리가 둘인 서로 끊긴 이력이 되어 두 커밋 사이는 `No path` 이다.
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
- 시간 복잡도는 O(n log n)이고 추가 메모리는 O(n)이다. 키가 같은 원소는 입력 순서를 유지한다(`<=` 로 왼쪽을 먼저 취하는 것이 안정성의 근거). 날짜가 같은 커밋이 위상 순서를 유지하는 것이 이 성질 덕분이다.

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

### 메모리 비용과 갱신 정책
- 인덱스는 커밋마다 (고유 토큰 수 + 1)개의 해시 참조를 저장한다. 메모리는 O(전체 토큰 수)로 커밋 수에 선형이다.
- 해시는 증가하는 순서로 추가되므로 각 목록은 이미 오름차순이다.
- 커밋은 삭제하거나 수정하지 않는 불변 이력이라 인덱스에는 추가만 있고 삭제·갱신 정책이 필요 없다. `INIT` 은 인덱스를 새로 만든다.
- `index.add` 는 딕셔너리와 리스트 추가만 하므로 정상 입력에서는 실패하지 않는다. 커밋을 저장소에 넣은 직후에 호출한다.

### 검색 동작
- `SEARCH "login"`: 키워드를 소문자로 바꿔 keyword 인덱스 조회
- `SEARCH --author=Alice`: author 인덱스 조회
- 조회된 해시 목록은 `Repository._sort_hashes()`로 해시 오름차순 정렬 후 커밋 객체로 변환해 출력한다.

## 규모가 커질 때의 병목과 개선

이 구현은 메모리 안 딕셔너리 하나로 모든 커밋을 보관하는 단일 프로세스 도구다. 커밋 수 n 이 커지면 다음 지점이 먼저 한계가 된다. 시간은 이 코드에서 직접 잰 값이다(커밋이 한 줄로 이어진 이력, `python -c` 로 측정).

| n | 커밋 n개 생성 | `LOG` | `LOG --sort-by=date` | `ANCESTORS`(마지막 커밋) | `SEARCH` 키워드 |
|---|---|---|---|---|---|
| 500 | 0.002초 | 0.000초 | 0.001초 | 0.004초 | 0.0003초 |
| 1,000 | 0.004초 | 0.001초 | 0.002초 | 0.016초 | 0.0002초 |
| 2,000 | 0.006초 | 0.001초 | 0.004초 | 0.060초 | 0.0005초 |
| 4,000 | 0.012초 | 0.003초 | 0.009초 | 0.265초 | 0.0008초 |

`ANCESTORS` 는 n 이 2배가 될 때 시간이 약 4배가 되어 O(n²) 성장이 보인다. 나머지는 이 규모에서 선형에 가깝다.

| 병목 | 원인(코드 위치) | 영향 | 개선 아이디어 |
|---|---|---|---|
| `ANCESTORS` 결과 정렬 | `graph.ancestors` 가 방문한 해시를 `_insert_sorted_hash` 로 하나씩 정렬 삽입(O(n²)) | 위 표에서 가장 먼저 느려짐 | 집합을 모은 뒤 `merge_sort` 로 한 번에 정렬(O(n log n)). 해시가 고정 폭이므로 문자열 정렬로 충분 |
| `LOG` 위상 정렬 | `zero_in_degree` 를 정렬 리스트로 두고 `pop(0)`·삽입 | 분기가 많은 이력에서 최악 O(V²) | 우선순위 큐(힙)로 교체해 O(V log V). 힙을 직접 구현하거나 허용되는 모듈 사용 |
| `PATH` 인접 목록 | 호출할 때마다 전체 커밋으로 인접 목록을 새로 만들고 정렬 삽입 | 호출 한 번이 O(V+E)~O(V²) | 커밋 생성 시 자식 목록을 함께 갱신해 캐시 |
| 키워드 인덱스 메모리 | 키워드마다 해시 목록을 전부 보관 | 토큰이 많은 메시지·흔한 단어에서 인덱스가 커짐 | 흔한 단어(불용어) 제외, 해시를 정수로 저장해 목록 압축 |
| 단일 딕셔너리·단일 프로세스 | `commits`, 인덱스가 한 프로세스 메모리에 있음 | 수백만 커밋이면 메모리 한계, 재시작하면 소실 | 해시 앞자리로 샤딩, 인덱스를 키워드 해시로 분산 보관, 외부 저장소(SQLite·키-값 DB)에 영속화 |
| `current_branch_of` | 브랜치 전체 선형 탐색 | 브랜치가 많을 때 `LOG` 출력마다 반복 | 커밋→브랜치 역방향 딕셔너리 유지 |

이미 해결한 병목: `PATH` 는 예전에 재귀로 경로를 만들어 커밋 약 1,000개 이상 이어진 이력에서 `RecursionError` 로 실패했다. 지금은 반복문이라 5,000개 사슬에서도 동작한다.

참고: `SEARCH` 의 해시 정렬(`_sort_hashes`)은 삽입 정렬이지만 인덱스 목록이 이미 오름차순이라 실제로는 O(k)로 끝난다. 이 구현의 병목은 위 표처럼 그래프 알고리즘 쪽이다.

## 출력 형식

커밋 출력 형식:

`commit <hash> (<author>, <timestamp>)`
`<message>`

브랜치가 해당 커밋을 가리키고 있으면 헤더 끝에 `[branch]`가 붙는다.

예:
`commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00) [main]`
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
