from .graph import ancestors as graph_ancestors
from .graph import shortest_path, topo_order
from .index import InvertedIndex
from .models import Commit, InvalidArgs, UnknownBranch, UnknownCommit
from .sorting import sort_commits_by_author, sort_commits_by_date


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

        commit_hash: str = self._next_hash()
        timestamp: str = self._next_timestamp()
        parents: list[str] = []
        if self.head is not None:
            parents.append(self.head)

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

        commit_hash: str = self._next_hash()
        timestamp: str = self._next_timestamp()
        parents: list[str] = []

        if self.head is not None:
            parents.append(self.head)

        other_head: str | None = self.branches[name]
        if other_head is not None and other_head not in parents:
            parents.append(other_head)

        new_commit = Commit(
            hash=commit_hash,
            message=f"Merge branch {name}",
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
        if src not in self.commits:
            raise UnknownCommit(src)
        if dst not in self.commits:
            raise UnknownCommit(dst)
        return shortest_path(self.commits, src, dst)

    def ancestors(self, hash: str) -> list[Commit]:
        if hash not in self.commits:
            raise UnknownCommit(hash)
        result: list[Commit] = []
        for commit_hash in graph_ancestors(self.commits, hash):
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

    def _next_hash(self) -> str:
        self._commit_counter += 1
        return format(self._commit_counter, "06x")

    def _next_timestamp(self) -> str:
        sequence: int = self._commit_counter - 1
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
