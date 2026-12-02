# Mini Git

CLI 기반으로 커밋 이력, 브랜치, 검색, 그래프 탐색을 다루는 메모리 상 Mini Git 프로그램이다. Git의 핵심인 커밋 DAG, 해시 기반 조회, 역색인, BFS, 위상 정렬, 안정 정렬을 직접 구현해 동작을 확인할 수 있다.

## 실행 방법

- 실행 명령: `python main.py`
- 실제 진입점: `minigit.main`
- REPL 종료: `exit` 또는 `quit`

근거 파일:
- `minigit/main.py`
- `minigit/commands.py`

## 파일 구조와 역할

- `minigit/models.py`
  - `Commit`
  - `MiniGitError`, `UnknownBranch`, `UnknownCommit`, `InvalidArgs`
- `minigit/sorting.py`
  - 안정 병합정렬 `merge_sort`
  - `sort_commits_by_date`
  - `sort_commits_by_author`
- `minigit/graph.py`
  - 위상 정렬 `topo_order`
  - 최단 경로 `shortest_path`
  - 조상 탐색 `ancestors`
- `minigit/index.py`
  - 메시지 토큰화 `tokenize`
  - 역색인 `InvertedIndex`
- `minigit/repo.py`
  - 저장소 상태와 명령 동작 `Repository`
- `minigit/commands.py`
  - 한 줄 명령 파싱 `tokenize_line`
  - 명령 실행 `dispatch`
  - 출력 포맷 `format_commit`
- `minigit/main.py`
  - REPL 실행 `run_repl`, `main`

## 지원 명령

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

명령어 키워드는 대소문자를 구분하지 않으며 `upper()` 비교로 처리한다. 공백이 포함된 인자는 큰따옴표로 묶어서 입력한다.

근거 파일:
- `minigit/commands.py: tokenize_line, dispatch`

## 이 과제로 배우는 개념의 원리와 이유

### 1. 커밋 그래프가 DAG인 이유
커밋은 부모를 가리키며 만들어진다. 새 커밋은 이미 존재하는 이전 커밋만 부모로 삼기 때문에 시간상 뒤의 커밋이 앞의 커밋의 부모가 될 수 없다. 그래서 방향은 부모 → 자식으로 잡을 수 있고, 사이클이 생기지 않는 DAG가 된다.

이 구현에서:
- 각 `Commit`은 `parents` 목록을 가진다.
- 일반 커밋은 현재 `HEAD`를 부모로 삼는다.
- `MERGE`는 현재 `HEAD`와 대상 브랜치 `HEAD`를 부모로 둘 수 있다.

근거 파일:
- `minigit/models.py`
- `minigit/repo.py: commit, merge`

### 2. 해시 기반 조회가 필요한 이유
커밋을 hash로 빠르게 찾아야 `PATH`, `ANCESTORS`, 브랜치 이동 같은 명령이 효율적이다. 리스트 순회보다 딕셔너리 조회가 직접적이다.

이 구현에서:
- `Repository.commits`가 `dict[str, Commit]`이다.
- 커밋 hash는 Git 과 같은 방식으로 만든다. 커밋 내용(tree, parent, author, committer, 메시지)에 `commit <길이>\0` 헤더를 붙여 SHA-1 을 계산한 40자리 16진수다.
- 예: `60c5cbb4d52f811a9e4bd8620b75844028012ad2`. `git hash-object -t commit --literally --stdin` 으로 같은 내용을 해시하면 같은 값이 나온다.
- 내용에 부모 해시와 타임스탬프(커밋마다 60초 증가)가 들어가므로 세션 안에서 두 커밋의 입력이 같을 수 없어 해시가 유일하다. 파일을 저장하지 않으므로 tree 는 Git 의 빈 트리 해시를 쓴다.
- 커밋·병합 직후 한 줄 출력은 앞 7자리만 보이고, `PATH`/`ANCESTORS` 인자는 전체 해시나 4자리 이상 유일한 접두어를 받는다.

근거 파일:
- `minigit/repo.py: self.commits, _compute_hash, resolve`

### 3. 부모가 먼저 출력되는 로그의 이유
일반적인 최신순 로그가 아니라 학습 목적상 부모가 항상 자식보다 먼저 나오게 하면 DAG의 구조가 눈에 보인다. 이 성질은 위상 정렬이 보장한다.

이 구현에서:
- `LOG` 기본 출력은 `graph.topo_order()`를 사용한다.
- Kahn 알고리즘으로 in-degree 0 후보 중 hash가 가장 작은 커밋부터 선택해 결정적으로 출력한다.

근거 파일:
- `minigit/graph.py: topo_order`
- `minigit/repo.py: log`

### 4. 최단 경로를 BFS로 찾는 이유
`PATH`는 부모 링크를 무방향 간선으로 보고 간선 수가 가장 적은 경로를 찾아야 한다. 무가중치 그래프의 최단 경로는 BFS가 기본 해법이다.

이 구현에서:
- 부모/자식 관계를 양방향 인접 리스트로 만든다.
- BFS로 각 노드까지의 최소 거리부터 계산한다.
- 같은 길이의 경로가 여러 개면 `a->b->c` 문자열 사전순이 가장 작은 경로를 재구성해서 선택한다.

근거 파일:
- `minigit/graph.py: shortest_path`

### 5. 조상 탐색이 필요한 이유
특정 커밋이 어떤 이력 위에 쌓였는지 확인하려면 부모를 따라 도달 가능한 모든 조상을 수집해야 한다. 이는 DFS/스택 탐색으로 구현할 수 있다.

이 구현에서:
- 시작 커밋의 부모부터 스택에 넣고 상위 부모들을 계속 방문한다.
- 결과는 hash 오름차순으로 정리한다.

근거 파일:
- `minigit/graph.py: ancestors`
- `minigit/repo.py: ancestors`

### 6. 역색인이 순회 검색보다 빠른 이유
검색 때마다 모든 커밋 메시지를 다시 훑으면 비효율적이다. 미리 `키워드 -> 커밋 목록`, `작성자 -> 커밋 목록`을 저장해 두면 검색 시 후보를 바로 가져올 수 있다.

이 구현에서:
- 메시지는 공백 기준 `split()` 후 `lower()`로 정규화한다.
- 같은 커밋에서 같은 토큰은 한 번만 색인한다.
- 검색 결과 hash는 오름차순으로 출력한다.

근거 파일:
- `minigit/index.py: tokenize, InvertedIndex.add, by_keyword, by_author`
- `minigit/repo.py: search_keyword, search_author`

### 7. 안정 정렬을 직접 구현한 이유
과제 조건상 `sorted()`와 `.sort()`를 쓰지 않고 정렬 알고리즘을 직접 구현해야 한다. 안정 정렬은 같은 키를 가진 원소의 기존 상대 순서를 보존하므로, 이미 만든 위상 순서나 입력 순서를 깨지 않는 데 유리하다.

이 구현에서:
- 병합정렬 `merge_sort`를 사용한다.
- 병합 시 `<=` 비교로 왼쪽 원소를 먼저 두어 안정성을 유지한다.
- `LOG --sort-by=date|author`에 사용한다.

근거 파일:
- `minigit/sorting.py`

## 구현이 개념을 어디서 어떻게 쓰는지

### 저장소와 브랜치
- `INIT`는 저장소를 초기화하고 `main` 브랜치를 만들고 현재 사용자(author)를 설정한다.
- `BRANCH`는 현재 `HEAD`를 가리키는 새 브랜치를 만든다.
- `SWITCH`는 해당 브랜치의 커밋으로 `HEAD`를 옮긴다.

근거 파일:
- `minigit/repo.py: init, branch, switch`

### 커밋 생성
- `COMMIT`은 현재 `HEAD`를 부모로 하는 새 커밋을 만든다.
- 생성 즉시 `commits` 딕셔너리, 현재 브랜치 포인터, 역색인을 갱신한다.
- timestamp는 실제 현재 시간이 아니라 고정 기준시각 `2024-01-15 09:00:00`에서 커밋마다 60초씩 증가한 문자열이다.

근거 파일:
- `minigit/repo.py: commit, _next_timestamp`

### 로그 출력
- 기본 `LOG`는 위상 정렬 결과로 출력한다.
- `LOG --sort-by=date|author`는 위상 순서로 모은 뒤 병합정렬한다.
- 출력은 `commit hash (author, timestamp)` 형식이며, 어떤 브랜치가 그 커밋을 현재 가리키고 있으면 `[branch]`가 붙는다.

근거 파일:
- `minigit/repo.py: log, current_branch_of`
- `minigit/commands.py: format_commit`

### 경로와 조상 탐색
- `PATH`는 두 커밋 hash가 없으면 `Unknown commit: <hash>`를 반환한다.
- 경로가 없으면 `No path`
- `ANCESTORS`는 조상 커밋들을 출력 형식에 맞춰 나열한다.

근거 파일:
- `minigit/repo.py: path, ancestors`
- `minigit/graph.py`

### 검색
- `SEARCH "keyword"`는 keyword 역색인을 쓴다.
- `SEARCH --author=name`은 author 역색인을 쓴다.
- 결과가 없으면 `Found 0 commit:`를 출력한다.

근거 파일:
- `minigit/commands.py: dispatch`
- `minigit/repo.py: search_keyword, search_author`
- `minigit/index.py`

## 출력과 에러 규칙

고정된 에러 메시지:
- `Invalid args`
- `Unknown branch: <name>`
- `Unknown commit: <hash>`

근거 파일:
- `minigit/models.py`
- `minigit/commands.py`

## 실제 실행 출력

### 1. 초기화, 커밋, 로그
실행:
- `python main.py`

입력:
- `init "Alice"`
- `commit "Initial commit"`
- `log`
- `exit`

출력:
- `mini-git> Initialized repository.`
- `Current branch: main`
- `Current user: Alice`
- `mini-git> [main 60c5cbb] Initial commit`
- `mini-git> commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00) [main]`
- `Initial commit`

근거 파일:
- `minigit/repo.py: init, commit, log`
- `minigit/commands.py: dispatch, format_commit`

### 2. 날짜 정렬 로그
입력:
- `init "Alice"`
- `commit "Initial commit"`
- `commit "Add payment feature"`
- `log --sort-by=date`

출력:
- `mini-git> Initialized repository.`
- `Current branch: main`
- `Current user: Alice`
- `mini-git> [main 60c5cbb] Initial commit`
- `mini-git> [main 09fe3eb] Add payment feature`
- `mini-git> commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00)`
- `Initial commit`
- `commit 09fe3eb7b9e5a54c65177f4345225a37a484e28b (Alice, 2024-01-15 09:01:00) [main]`
- `Add payment feature`

근거 파일:
- `minigit/sorting.py`
- `minigit/repo.py: log`

### 3. 최단 경로
입력:
- `init "Alice"`
- `commit "Initial commit"`
- `branch feature`
- `switch feature`
- `commit "Add login feature"`
- `switch main`
- `commit "Add payment feature"`
- `path 60c5cbb 7e6ceaf`

출력:
- `mini-git> Path: 60c5cbb4d52f811a9e4bd8620b75844028012ad2 -> 7e6ceaf665f4e3781b7b8274db9680a4603bfb46`

입력:
- 같은 이력에서 `path 7e1a49d 7e6ceaf`

출력:
- `mini-git> Path: 7e1a49d04a4468e07531f4b4d8186be9e9fe8570 -> 60c5cbb4d52f811a9e4bd8620b75844028012ad2 -> 7e6ceaf665f4e3781b7b8274db9680a4603bfb46`

근거 파일:
- `minigit/graph.py: shortest_path`
- `minigit/repo.py: path`

### 4. 조상 조회
입력:
- `init "Alice"`
- `commit "Initial commit"`
- `branch feature`
- `switch feature`
- `commit "Add login feature"`
- `ancestors 7e1a49d`

출력:
- `mini-git> commit 60c5cbb4d52f811a9e4bd8620b75844028012ad2 (Alice, 2024-01-15 09:00:00) [main]`
- `Initial commit`

근거 파일:
- `minigit/graph.py: ancestors`
- `minigit/repo.py: ancestors`

### 5. 키워드 검색
입력:
- `init "Alice"`
- `commit "Add login feature"`
- `commit "Fix payment bug"`
- `search "login"`

출력:
- `mini-git> Found 1 commit:`
- ``
- `commit bf1f3796ded7062b2ed2b4855dd5d4511673d525 (Alice, 2024-01-15 09:00:00)`
- `Add login feature`

근거 파일:
- `minigit/index.py`
- `minigit/repo.py: search_keyword`

### 6. 작성자 정렬 로그
입력:
- `init "Alice"`
- `commit "zeta commit"`
- `commit "alpha commit"`
- `commit "middle commit"`
- `log --sort-by=author`

출력:
- `mini-git> commit e53809803b2ecce3dbfa1b5d4fc1e10bd1a3b5e9 (Alice, 2024-01-15 09:00:00)`
- `zeta commit`
- `commit ada1486d3396afbf91678d90d545d1258153ca5a (Alice, 2024-01-15 09:01:00)`
- `alpha commit`
- `commit 87bcc8366c4dfdd77cd07ad1bbeb8046985c3b3e (Alice, 2024-01-15 09:02:00) [main]`
- `middle commit`

근거 파일:
- `minigit/sorting.py: sort_commits_by_author`

### 7. 에러 처리
입력:
- `commit "no repo"`

출력:
- `mini-git> Invalid args`

입력:
- `init "Alice"`
- `commit "Initial commit"`
- `switch nope`

출력:
- `mini-git> Unknown branch: nope`

입력:
- `init "Alice"`
- `commit "Initial commit"`
- `ancestors ffffff`

출력:
- `mini-git> Unknown commit: ffffff`

근거 파일:
- `minigit/models.py`
- `minigit/repo.py`
- `minigit/commands.py`

## 평가자가 물을 만한 질문과 답

### Q1. 왜 커밋 구조를 그래프로 보나?
A. 각 커밋이 부모 commit hash 목록을 가지기 때문이다. 노드는 커밋이고, 간선은 부모 관계다. `merge`는 부모가 2개일 수 있어 트리가 아니라 일반 DAG가 된다.

근거:
- `minigit/models.py`
- `minigit/repo.py: merge`

### Q2. 왜 DAG라고 말할 수 있나?
A. 새 커밋은 이미 존재하는 이전 커밋만 부모로 삼는다. 미래 커밋을 부모로 삼지 않으므로 순환 간선이 생기지 않는다. 이 구현에서도 `commit()`과 `merge()`는 현재 저장소 안의 기존 `HEAD`들만 부모로 사용한다.

근거:
- `minigit/repo.py: commit, merge`

### Q3. `LOG`에서 왜 위상 정렬을 쓰나?
A. 요구사항이 “부모가 항상 자식보다 먼저 출력”이기 때문이다. 이 조건을 만족하는 전형적인 방법이 위상 정렬이다. 여기서는 Kahn 알고리즘으로 in-degree 0부터 처리한다.

근거:
- `minigit/graph.py: topo_order`

### Q4. 위상 정렬 결과가 항상 같게 나오도록 한 방법은?
A. in-degree 0 후보가 여러 개면 hash 오름차순으로 가장 작은 것을 먼저 선택한다. 그래서 실행마다 순서가 달라지지 않는다.

근거:
- `minigit/graph.py: _insert_sorted_hash, topo_order`

### Q5. `PATH`는 왜 BFS인가?
A. 간선 가중치가 모두 1인 무방향 그래프의 최단 경로는 BFS가 최소 간선 수를 보장한다. 이 프로그램의 `PATH` 정의와 정확히 맞다.

근거:
- `minigit/graph.py: shortest_path`

### Q6. 최단 경로가 여러 개면 어떻게 하나?
A. dst 에서 BFS로 모든 커밋까지의 최소 거리를 구한 뒤, src 에서 거리가 1 줄어드는 이웃 중 해시가 가장 작은 것을 반복해서 고른다. 해시가 고정 폭이라 이렇게 고른 경로가 `hash1->hash2->...` 문자열 기준 사전순 최소 최단 경로와 같다. 반복문이라 이력이 길어도 재귀 깊이 제한에 걸리지 않는다.

근거:
- `minigit/graph.py: shortest_path`

### Q7. 검색이 왜 역색인 기반이라고 할 수 있나?
A. 검색 시 전체 커밋을 순회하지 않고, 미리 만들어 둔 `keyword -> [hash]`, `author -> [hash]` 맵에서 바로 후보 hash 목록을 가져오기 때문이다.

근거:
- `minigit/index.py: InvertedIndex`

### Q8. 키워드 검색에서 토큰 기준은 무엇인가?
A. 메시지를 공백 기준으로 `split()`하고 각 토큰을 `lower()`로 정규화한다.

근거:
- `minigit/index.py: tokenize`

### Q9. 같은 메시지 토큰이 한 커밋에서 여러 번 나오면 어떻게 처리하나?
A. 한 커밋 안에서는 같은 토큰을 한 번만 색인한다. `seen_tokens` 집합으로 중복 등록을 막는다.

근거:
- `minigit/index.py: InvertedIndex.add`

### Q10. 정렬 알고리즘은 무엇이고 왜 안정 정렬인가?
A. 병합정렬이다. 병합 시 `left_key <= right_key`일 때 왼쪽을 먼저 넣어 같은 키의 상대 순서를 유지하므로 안정 정렬이다.

근거:
- `minigit/sorting.py: merge_sort, _merge`

### Q11. 금지된 정렬 API를 쓰지 않았다는 근거는?
A. 인수 시험에서 `sorted(`, `.sort` 금지 규칙을 통과했고, 코드에도 병합정렬과 삽입 방식 정렬만 있다.

근거 실행 출력:
- `[통과] 금지 규칙 2개: \bsorted\(, \.sort\(`

### Q12. 커밋 hash와 timestamp는 어떻게 결정되나?
A. hash는 세션 카운

### Q13. 커밋이 아주 많아지면 어디가 먼저 병목이 되나?
A. 직접 잰 결과 `ANCESTORS` 가 가장 먼저 느려진다. 커밋 4,000개 사슬에서 0.265초이고 n 이 2배가 될 때 시간이 약 4배라 O(n²)다. 결과 해시를 하나씩 정렬 삽입하기 때문이며, 모아서 병합정렬하면 O(n log n)이 된다. `LOG` 의 위상 정렬도 후보를 정렬 리스트로 유지해 최악 O(V²)이고, 힙으로 바꾸면 O(V log V)다.
키워드 인덱스는 커밋 수에 선형으로 메모리가 늘고, 모든 데이터가 한 프로세스 메모리의 딕셔너리라 수백만 개 이상이면 샤딩이나 외부 저장소(SQLite·키-값 DB)가 필요하다. 표와 개선안은 README 의 "규모가 커질 때의 병목과 개선" 에 있다.

### Q14. 규모를 키워 보다가 발견한 결함은?
A. `PATH` 가 재귀로 경로를 만들어 커밋 약 1,000개 이상 이어진 이력에서 `RecursionError` 가 났다. dst 기준 BFS 거리와 반복문으로 바꿔 5,000개 사슬에서도 동작한다. 바꾼 구현이 이전과 같은 결과를 내는지 합병이 있는 무작위 DAG 3,000개에서 두 구현의 경로를 비교해 차이 0건을 확인했다.
