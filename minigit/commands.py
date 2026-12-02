from .models import Commit, InvalidArgs, MiniGitError
from .repo import Repository

SHORT_HASH_LENGTH: int = 7


def tokenize_line(line: str) -> list[str]:
    """Split a command line into tokens while preserving quoted text."""
    tokens: list[str] = []
    current: str = ""
    in_quotes: bool = False
    i: int = 0

    while i < len(line):
        ch: str = line[i]
        if ch == '"':
            in_quotes = not in_quotes
        elif ch in (" ", "\t", "\n", "\r") and not in_quotes:
            if current != "":
                tokens.append(current)
                current = ""
        else:
            current += ch
        i += 1

    if in_quotes:
        raise InvalidArgs()

    if current != "":
        tokens.append(current)

    return tokens


def format_commit(commit: Commit, branch: str | None = None) -> str:
    """Format a commit for CLI output."""
    header: str = f"commit {commit.hash} ({commit.author}, {commit.timestamp})"
    if branch is not None:
        header += f" [{branch}]"
    return header + "\n" + commit.message



def dispatch(repo: Repository, line: str) -> str:
    """Parse one command line, execute it, and return display text."""
    try:
        tokens: list[str] = tokenize_line(line)
        if len(tokens) == 0:
            return ""

        command: str = tokens[0].upper()

        if command == "INIT":
            if len(tokens) != 2:
                raise InvalidArgs()
            message: str = repo.init(tokens[1])
            branch: str = repo.current_branch if repo.current_branch is not None else ""
            author: str = repo.author if repo.author is not None else ""
            return message + "\n" + f"Current branch: {branch}" + "\n" + f"Current user: {author}"

        if command == "BRANCH":
            if len(tokens) != 2:
                raise InvalidArgs()
            return repo.branch(tokens[1])

        if command == "SWITCH":
            if len(tokens) != 2:
                raise InvalidArgs()
            return repo.switch(tokens[1])

        if command == "COMMIT":
            if len(tokens) != 2:
                raise InvalidArgs()
            commit: Commit = repo.commit(tokens[1])
            branch_name: str = repo.current_branch if repo.current_branch is not None else ""
            return f"[{branch_name} {commit.hash[:SHORT_HASH_LENGTH]}] {commit.message}"

        if command == "MERGE":
            if len(tokens) != 2:
                raise InvalidArgs()
            commit = repo.merge(tokens[1])
            branch_name = repo.current_branch if repo.current_branch is not None else ""
            return f"[{branch_name} {commit.hash[:SHORT_HASH_LENGTH]}] {commit.message}"

        if command == "LOG":
            sort_by: str | None = None
            if len(tokens) == 2:
                option: str = tokens[1]
                if option == "--sort-by=date":
                    sort_by = "date"
                elif option == "--sort-by=author":
                    sort_by = "author"
                else:
                    raise InvalidArgs()
            elif len(tokens) != 1:
                raise InvalidArgs()

            commits: list[Commit] = repo.log(sort_by)
            lines: list[str] = []
            for commit in commits:
                branch = repo.current_branch_of(commit.hash)
                lines.append(format_commit(commit, branch))
            return "\n".join(lines)

        if command == "PATH":
            if len(tokens) != 3:
                raise InvalidArgs()
            path = repo.path(tokens[1], tokens[2])
            if path is None:
                return "No path"
            return "Path: " + " -> ".join(path)

        if command == "ANCESTORS":
            if len(tokens) != 2:
                raise InvalidArgs()
            commits: list[Commit] = repo.ancestors(tokens[1])
            lines: list[str] = []
            for commit in commits:
                branch = repo.current_branch_of(commit.hash)
                lines.append(format_commit(commit, branch))
            return "\n".join(lines)

        if command == "SEARCH":
            if len(tokens) != 2:
                raise InvalidArgs()

            arg: str = tokens[1]
            commits: list[Commit]
            if arg.startswith("--author="):
                author = arg[len("--author=") :]
                commits = repo.search_author(author)
            else:
                commits = repo.search_keyword(arg)

            if len(commits) == 0:
                return "Found 0 commit:"

            if len(commits) == 1:
                header = "Found 1 commit:"
            else:
                header = f"Found {len(commits)} commits:"

            lines: list[str] = [header, ""]
            for commit in commits:
                branch = repo.current_branch_of(commit.hash)
                lines.append(format_commit(commit, branch))
            return "\n".join(lines)

        raise InvalidArgs()
    except MiniGitError as error:
        return str(error)
