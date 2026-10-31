from .models import Commit


def tokenize(message: str) -> list[str]:
    """Split a commit message into lowercase whitespace-separated tokens."""
    if message == "":
        return []
    parts: list[str] = message.split()
    tokens: list[str] = []
    for part in parts:
        tokens.append(part.lower())
    return tokens


class InvertedIndex:
    """In-memory inverted indexes for commit keyword and author lookup."""

    def __init__(self) -> None:
        self._keyword_index: dict[str, list[str]] = {}
        self._author_index: dict[str, list[str]] = {}

    def add(self, commit: Commit) -> None:
        author_key: str = commit.author
        if author_key not in self._author_index:
            self._author_index[author_key] = []
        self._author_index[author_key].append(commit.hash)

        seen_tokens: set[str] = set()
        for token in tokenize(commit.message):
            if token in seen_tokens:
                continue
            seen_tokens.add(token)
            if token not in self._keyword_index:
                self._keyword_index[token] = []
            self._keyword_index[token].append(commit.hash)

    def by_keyword(self, keyword: str) -> list[str]:
        key: str = keyword.lower()
        if key not in self._keyword_index:
            return []
        return list(self._keyword_index[key])

    def by_author(self, author: str) -> list[str]:
        if author not in self._author_index:
            return []
        return list(self._author_index[author])
