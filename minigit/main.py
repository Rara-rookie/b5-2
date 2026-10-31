from .commands import dispatch
from .repo import Repository


def run_repl(input_fn: "callable" = input, output_fn: "callable" = print) -> None:
    repo = Repository()
    while True:
        try:
            line = input_fn("mini-git> ")
        except EOFError:
            break

        if line.strip().lower() in ("exit", "quit"):
            break

        result = dispatch(repo, line)
        if result != "":
            output_fn(result)


def main() -> None:
    run_repl()


if __name__ == "__main__":
    main()
