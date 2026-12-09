"""Compare SWE-bench v2 reports on their shared submitted instances."""
import argparse
import json
from pathlib import Path


def load_report(path):
    return parse_report(Path(path).read_text(encoding='utf-8'))


def parse_report(text):
    report = json.loads(text)
    if not isinstance(report, dict) or report.get('schema_version') != 2:
        raise ValueError('Expected SWE-bench report schema version 2')
    fields = ('submitted_ids', 'resolved_ids', 'unresolved_ids', 'error_ids', 'empty_patch_ids', 'infra_failure_ids', 'ambiguous_failure_ids')
    result = {}
    for key in fields:
        values = report.get(key)
        if not isinstance(values, list) or not all(isinstance(v, str) and v for v in values) or len(set(values)) != len(values):
            raise ValueError(f'Invalid or missing {key}')
        result[key] = set(values)
    submitted = result['submitted_ids']
    for key in fields[1:]:
        if not result[key] <= submitted:
            raise ValueError(f'{key} contains non-submitted instances')
    if result['resolved_ids'] & (result['unresolved_ids'] | result['error_ids'] | result['empty_patch_ids'] | result['infra_failure_ids'] | result['ambiguous_failure_ids']):
        raise ValueError('Conflicting resolved statuses')
    return result


def compare(a, b):
    shared = a['submitted_ids'] & b['submitted_ids']
    excluded = shared & (a['infra_failure_ids'] | b['infra_failure_ids'] | a['ambiguous_failure_ids'] | b['ambiguous_failure_ids'] | a['error_ids'] | b['error_ids'])
    eligible = shared - excluded
    old = a['resolved_ids'] & eligible
    new = b['resolved_ids'] & eligible
    return {'shared_submitted': len(shared), 'comparable_instances': len(eligible),
            'excluded_uncertain': sorted(excluded), 'baseline_only': sorted(a['submitted_ids'] - shared),
            'candidate_only': sorted(b['submitted_ids'] - shared), 'improved': sorted(new - old),
            'regressed': sorted(old - new), 'both_resolved': sorted(old & new),
            'neither_resolved': sorted(eligible - (old | new)),
            'baseline_rate': len(old) / len(eligible) if eligible else None,
            'candidate_rate': len(new) / len(eligible) if eligible else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline'); parser.add_argument('candidate'); parser.add_argument('-o', '--output')
    args = parser.parse_args()
    try:
        result = json.dumps(compare(load_report(args.baseline), load_report(args.candidate)), indent=2)
        if args.output:
            Path(args.output).write_text(result + '\n', encoding='utf-8')
        else:
            print(result)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

if __name__ == '__main__':
    main()
