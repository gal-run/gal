"""Which tasks cannot contribute a question in this snapshot? No execution."""
def excluded(graph, refused):
    """Graph is an ordered iterable of (task name, required earlier task names)."""
    refused = set(refused)
    seen, out = set(), set()
    for name, dependencies in graph:
        parents = tuple(dependencies)
        if name in seen or any(p not in seen for p in parents):
            raise ValueError('requires unique tasks and earlier prerequisites')
        if name in refused or any(p in out for p in parents):
            out.add(name)
        seen.add(name)
    if not refused <= seen:
        raise ValueError('refusal must refer to a task in this plan')
    return frozenset(out)


def remaining(groups, closed, due):
    """Retain only questions with at least one possible owner. Do not mutate inputs."""
    result = {}
    for key, item in groups.items():
        owners = {k: v for k, v in item['owners'].items() if k not in closed}
        if owners:
            result[key] = {**item, 'owners': owners, 'due': min(due[k] for k in owners)}
    return result
