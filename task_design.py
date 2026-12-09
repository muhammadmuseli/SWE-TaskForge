"""Validate and export task specifications; does not execute submitted code."""
import re
from urllib.parse import urlparse

KINDS = ('bugfix', 'feature', 'refactoring', 'performance')


def validate_task(task):
    errors = []
    for key in ('title', 'problem', 'expected_behavior', 'repository', 'base_commit', 'test_command'):
        if not isinstance(task.get(key), str) or not task[key].strip():
            errors.append(f'{key}: required')
    if task.get('kind') not in KINDS:
        errors.append('kind: invalid task category')
    repo = task.get('repository', '')
    if isinstance(repo, str):
        url = urlparse(repo)
        if url.scheme != 'https' or url.hostname != 'github.com' or len(url.path.strip('/').split('/')) != 2 or url.username or url.password or url.query or url.fragment:
            errors.append('repository: use an HTTPS GitHub repository URL')
    commit = task.get('base_commit', '')
    if not isinstance(commit, str) or not re.fullmatch(r'[0-9a-fA-F]{40}', commit):
        errors.append('base_commit: use a full 40-character Git commit SHA')
    criteria = task.get('acceptance_criteria')
    if not isinstance(criteria, list) or not criteria or any(not isinstance(c, str) or not c.strip() for c in criteria):
        errors.append('acceptance_criteria: provide at least one measurable criterion')
    for key in ('fail_to_pass', 'pass_to_pass'):
        values = task.get(key)
        if not isinstance(values, list) or not values or any(not isinstance(v, str) or not v.strip() for v in values):
            errors.append(f'{key}: provide at least one test identifier')
        elif len(set(values)) != len(values):
            errors.append(f'{key}: duplicate test identifiers')
    a, b = task.get('fail_to_pass'), task.get('pass_to_pass')
    if isinstance(a, list) and isinstance(b, list) and all(isinstance(v, str) for v in a+b) and set(a) & set(b):
        errors.append('Test identifiers must not overlap between fail-to-pass and pass-to-pass')
    return errors
