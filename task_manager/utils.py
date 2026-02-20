from typing import List, Callable, Any, Optional


def merge_sort(items: List[Any], key: Optional[Callable[[Any], Any]] = None) -> List[Any]:
    """Stable merge sort implementation returning a new sorted list.

    `key` behaves like the `key` param in built-in `sorted`.
    """
    if len(items) <= 1:
        return items[:]

    mid = len(items) // 2
    left = merge_sort(items[:mid], key=key)
    right = merge_sort(items[mid:], key=key)

    merged: List[Any] = []
    i = j = 0
    while i < len(left) and j < len(right):
        a = key(left[i]) if key else left[i]
        b = key(right[j]) if key else right[j]
        if a <= b:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def filter_tasks(items: List[Any], **criteria) -> List[Any]:
    """Filter a list of task-like objects by given criteria.

    Supported criteria: status, priority, due_before (datetime), due_after (datetime)
    """
    result = []
    for it in items:
        ok = True
        status = criteria.get("status")
        priority = criteria.get("priority")
        due_before = criteria.get("due_before")
        due_after = criteria.get("due_after")

        if status and getattr(it, "status", None) != status:
            ok = False
        if priority and getattr(it, "priority", None) != priority:
            ok = False
        due = getattr(it, "due_date", None)
        if due_before and (due is None or due > due_before):
            ok = False
        if due_after and (due is None or due < due_after):
            ok = False

        if ok:
            result.append(it)
    return result
