class Commit:
    """Commit node for the mini git DAG."""

    def __init__(
        self,
        hash: str,
        message: str,
        author: str,
        timestamp: str,
        parents: list[str],
    ) -> None:
        self.hash: str = hash
        self.message: str = message
        self.author: str = author
        self.timestamp: str = timestamp
        self.parents: list[str] = parents


class MiniGitError(Exception):
    """Base exception for mini git errors."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class UnknownBranch(MiniGitError):
    """Raised when a branch name does not exist."""

    def __init__(self, name: str) -> None:
        super().__init__(f"Unknown branch: {name}")


class UnknownCommit(MiniGitError):
    """Raised when a commit hash does not exist."""

    def __init__(self, hash: str) -> None:
        super().__init__(f"Unknown commit: {hash}")


class InvalidArgs(MiniGitError):
    """Raised when command arguments are invalid."""

    def __init__(self, message: str = "Invalid args") -> None:
        super().__init__(message)
