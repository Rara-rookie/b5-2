from .models import Commit


def merge_sort(items: list, key: 'callable') -> list:
    """Return a new stably sorted list using merge sort."""
    if len(items) <= 1:
        return items[:]

    mid: int = len(items) // 2
    left: list = merge_sort(items[:mid], key)
    right: list = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left: list, right: list, key: 'callable') -> list:
    merged: list = []
    i: int = 0
    j: int = 0

    while i < len(left) and j < len(right):
        left_key = key(left[i])
        right_key = key(right[j])
        if left_key <= right_key:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    while i < len(left):
        merged.append(left[i])
        i += 1

    while j < len(right):
        merged.append(right[j])
        j += 1

    return merged


def sort_commits_by_date(commits: list['Commit']) -> list['Commit']:
    """Sort commits by timestamp ascending, stably."""
    return merge_sort(commits, key=lambda commit: commit.timestamp)


def sort_commits_by_author(commits: list['Commit']) -> list['Commit']:
    """Sort commits by author ascending, stably."""
    return merge_sort(commits, key=lambda commit: commit.author)
