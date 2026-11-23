from collections import deque
from .models import Commit


def _insert_sorted_hash(items: list[str], value: str) -> None:
    index: int = 0
    while index < len(items) and items[index] < value:
        index += 1
    items.insert(index, value)


def topo_order(commits: dict[str, Commit]) -> list[str]:
    """
    Return a deterministic topological order where every parent appears
    before its children, choosing the smallest hash first among available
    zero in-degree nodes.
    """
    in_degree: dict[str, int] = {}
    children: dict[str, list[str]] = {}

    for commit_hash in commits:
        in_degree[commit_hash] = 0
        children[commit_hash] = []

    for commit_hash, commit in commits.items():
        parent_count: int = 0
        for parent_hash in commit.parents:
            if parent_hash in commits:
                parent_count += 1
                children[parent_hash].append(commit_hash)
        in_degree[commit_hash] = parent_count

    for parent_hash in children:
        child_list: list[str] = children[parent_hash]
        i: int = 1
        while i < len(child_list):
            current: str = child_list[i]
            j: int = i - 1
            while j >= 0 and child_list[j] > current:
                child_list[j + 1] = child_list[j]
                j -= 1
            child_list[j + 1] = current
            i += 1

    zero_in_degree: list[str] = []
    for commit_hash, degree in in_degree.items():
        if degree == 0:
            _insert_sorted_hash(zero_in_degree, commit_hash)

    order: list[str] = []
    while zero_in_degree:
        current_hash: str = zero_in_degree.pop(0)
        order.append(current_hash)

        for child_hash in children[current_hash]:
            in_degree[child_hash] -= 1
            if in_degree[child_hash] == 0:
                _insert_sorted_hash(zero_in_degree, child_hash)

    if len(order) != len(commits):
        return []
    return order


def shortest_path(commits: dict[str, Commit], src: str, dst: str) -> list[str] | None:
    """
    Return the shortest path between two commits when parent links are treated
    as undirected edges. If multiple shortest paths exist, return the one whose
    'a->b->c' string is lexicographically smallest.
    """
    if src not in commits or dst not in commits:
        return None
    if src == dst:
        return [src]

    adjacency: dict[str, list[str]] = {}
    for commit_hash in commits:
        adjacency[commit_hash] = []

    for commit_hash, commit in commits.items():
        for parent_hash in commit.parents:
            if parent_hash in commits:
                _insert_sorted_hash(adjacency[commit_hash], parent_hash)
                _insert_sorted_hash(adjacency[parent_hash], commit_hash)

    # dst 에서 BFS 를 돌려 각 커밋의 dst 까지 거리를 구한다.
    distances: dict[str, int] = {dst: 0}
    queue: deque[str] = deque([dst])

    while queue:
        current_hash: str = queue.popleft()
        current_distance: int = distances[current_hash]

        for neighbor_hash in adjacency[current_hash]:
            if neighbor_hash not in distances:
                distances[neighbor_hash] = current_distance + 1
                queue.append(neighbor_hash)

    if src not in distances:
        return None

    # src 에서 dst 쪽으로 한 칸씩 내려간다. 거리가 1 줄어드는 이웃 중 해시가 가장 작은 것을 고르면
    # 해시 길이가 같으므로 'a->b->c' 문자열이 사전순으로 가장 작은 최단 경로가 된다.
    # 반복문이라 경로가 길어도(커밋 수천 개) 재귀 깊이 제한에 걸리지 않는다.
    path: list[str] = [src]
    current_hash = src
    while current_hash != dst:
        next_distance: int = distances[current_hash] - 1
        for neighbor_hash in adjacency[current_hash]:
            if distances.get(neighbor_hash) == next_distance:
                current_hash = neighbor_hash
                break
        path.append(current_hash)
    return path


def ancestors(commits: dict[str, Commit], start: str) -> list[str]:
    """
    Return all ancestor commit hashes reachable from the given commit by
    following parent links, in ascending hash order.
    """
    if start not in commits:
        return []

    visited: set[str] = set()
    stack: list[str] = []
    for parent_hash in commits[start].parents:
        if parent_hash in commits:
            stack.append(parent_hash)

    while stack:
        current_hash: str = stack.pop()
        if current_hash in visited:
            continue
        visited.add(current_hash)

        for parent_hash in commits[current_hash].parents:
            if parent_hash in commits and parent_hash not in visited:
                stack.append(parent_hash)

    result: list[str] = []
    for commit_hash in visited:
        _insert_sorted_hash(result, commit_hash)
    return result
