import hashlib

from .graph import ancestors as graph_ancestors
from .graph import shortest_path, topo_order
from .index import InvertedIndex
from .models import Commit, InvalidArgs, UnknownBranch, UnknownCommit
from .sorting import sort_commits_by_author, sort_commits_by_date


# git 의 빈 트리 객체 해시. Mini Git 은 파일을 저장하지 않으므로 모든 커밋의 tree 는 이 값이다.
EMPTY_TREE_HASH: str = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
MIN_PREFIX_LENGTH: int = 4


class Repository:
    """In-memory mini git repository state and command operations."""

    def __init__(self) -> None:
        self.commits: dict[str, Commit] = {}
        self.branches: dict[str, str | None] = {}
        self.head: str | None = None
        self.current_branch: str | None = None
        self.author: str | None = None
        self.index: InvertedIndex = InvertedIndex()
        self._commit_counter: int = 0

    def init(self, author: str) -> str:
        self.commits = {}
        self.branches = {"main": None}
        self.head = None
        self.current_branch = "main"
        self.author = author
        self.index = InvertedIndex()
        self._commit_counter = 0
        return "Initialized repository."

    def branch(self, name: str) -> str:
        if name.strip() == "":
            raise InvalidArgs()
        self.branches[name] = self.head
        return f"Created branch: {name}"

    def switch(self, name: str) -> str:
        if name not in self.branches:
            raise UnknownBranch(name)
        self.current_branch = name
        self.head = self.branches[name]
        return f"Switched to branch: {name}"

    def commit(self, message: str) -> Commit:
        if self.current_branch is None or self.author is None:
            raise InvalidArgs()

        timestamp: str = self._next_timestamp()
        parents: list[str] = []
        if self.head is not None:
            parents.append(self.head)
        commit_hash: str = self._compute_hash(message, self.author, timestamp, parents)

        new_commit = Commit(
            hash=commit_hash,
            message=message,
            author=self.author,
            timestamp=timestamp,
            parents=parents,
        )
        self.commits[new_commit.hash] = new_commit
        self.head = new_commit.hash
        self.branches[self.current_branch] = new_commit.hash
        self.index.add(new_commit)
        return new_commit

    def merge(self, name: str) -> Commit:
        if self.current_branch is None or self.author is None:
            raise InvalidArgs()
        if name not in self.branches:
            raise UnknownBranch(name)

        timestamp: str = self._next_timestamp()
        parents: list[str] = []

        if self.head is not None:
            parents.append(self.head)

        other_head: str | None = self.branches[name]
        if other_head is not None and other_head not in parents:
            parents.append(other_head)

        merge_message: str = f"Merge branch {name}"
        commit_hash: str = self._compute_hash(merge_message, self.author, timestamp, parents)

        new_commit = Commit(
            hash=commit_hash,
            message=merge_message,
            author=self.author,
            timestamp=timestamp,
            parents=parents,
        )
        self.commits[new_commit.hash] = new_commit
        self.head = new_commit.hash
        self.branches[self.current_branch] = new_commit.hash
        self.index.add(new_commit)
        return new_commit

    def log(self, sort_by: str | None = None) -> list[Commit]:
        commits_list: list[Commit] = []
        if sort_by is None:
            for commit_hash in topo_order(self.commits):
                commits_list.append(self.commits[commit_hash])
            return commits_list
        if sort_by == "date":
            for commit_hash in topo_order(self.commits):
                commits_list.append(self.commits[commit_hash])
            return sort_commits_by_date(commits_list)
        if sort_by == "author":
            for commit_hash in topo_order(self.commits):
                commits_list.append(self.commits[commit_hash])
            return sort_commits_by_author(commits_list)
        raise InvalidArgs()

    def path(self, src: str, dst: str) -> list[str] | None:
        src_hash: str = self.resolve(src)
        dst_hash: str = self.resolve(dst)
        return shortest_path(self.commits, src_hash, dst_hash)

    def ancestors(self, hash: str) -> list[Commit]:
        full_hash: str = self.resolve(hash)
        result: list[Commit] = []
        for commit_hash in graph_ancestors(self.commits, full_hash):
            result.append(self.commits[commit_hash])
        return result

    def search_keyword(self, keyword: str) -> list[Commit]:
        hashes: list[str] = self.index.by_keyword(keyword)
        ordered_hashes: list[str] = self._sort_hashes(hashes)
        result: list[Commit] = []
        for commit_hash in ordered_hashes:
            if commit_hash in self.commits:
                result.append(self.commits[commit_hash])
        return result

    def search_author(self, author: str) -> list[Commit]:
        hashes: list[str] = self.index.by_author(author)
        ordered_hashes: list[str] = self._sort_hashes(hashes)
        result: list[Commit] = []
        for commit_hash in ordered_hashes:
            if commit_hash in self.commits:
                result.append(self.commits[commit_hash])
        return result

    def current_branch_of(self, hash: str) -> str | None:
        for branch_name, commit_hash in self.branches.items():
            if commit_hash == hash:
                return branch_name
        return None

    def resolve(self, ref: str) -> str:
        """Return the full hash for a full hash or a unique prefix (git style)."""
        if ref in self.commits:
            return ref
        if len(ref) < MIN_PREFIX_LENGTH:
            raise UnknownCommit(ref)
        matches: list[str] = []
        for commit_hash in self.commits:
            if commit_hash.startswith(ref):
                matches.append(commit_hash)
        if len(matches) != 1:
            raise UnknownCommit(ref)
        return matches[0]

    def _compute_hash(
        self, message: str, author: str, timestamp: str, parents: list[str]
    ) -> str:
        """Hash the commit content the way git does: SHA-1 of a typed header plus body."""
        lines: list[str] = [f"tree {EMPTY_TREE_HASH}"]
        for parent_hash in parents:
            lines.append(f"parent {parent_hash}")
        lines.append(f"author {author} {timestamp}")
        lines.append(f"committer {author} {timestamp}")
        body: bytes = ("\n".join(lines) + "\n\n" + message + "\n").encode("utf-8")
        header: bytes = b"commit " + str(len(body)).encode("ascii") + b"\x00"
        return hashlib.sha1(header + body).hexdigest()

    def _next_timestamp(self) -> str:
        sequence: int = self._commit_counter
        self._commit_counter += 1
        total_seconds: int = sequence * 60
        hour: int = 9 + (total_seconds // 3600)
        minute: int = (total_seconds % 3600) // 60
        second: int = total_seconds % 60
        return (
            "2024-01-15 "
            + self._two_digits(hour)
            + ":"
            + self._two_digits(minute)
            + ":"
            + self._two_digits(second)
        )
    def _two_digits(self, value: int) -> str:
        if value < 10:
            return "0" + str(value)
        return str(value)

    def _sort_hashes(self, hashes: list[str]) -> list[str]:
        items: list[str] = hashes[:]
        i: int = 1
        while i < len(items):
            current: str = items[i]
            j: int = i - 1
            while j >= 0 and items[j] > current:
                items[j + 1] = items[j]
                j -= 1
            items[j + 1] = current
            i += 1
        return items
