"""Local dashboard for comparing SWE-bench schema v2 reports."""
import csv
import io
import json
from pathlib import Path
import streamlit as st
from compare import compare, parse_report

st.set_page_config(page_title='SWE TaskForge', page_icon='📊', layout='wide')
from task_design import KINDS, validate_task

st.title('SWE TaskForge')
st.caption('Independent learning project for SWE evaluation and task design')
page = st.sidebar.radio('Workspace', ['Report comparison', 'Task design', 'Verification lab', 'History', 'Repository workspace', 'Code analyzer'])
if page == 'Report comparison':
    st.header('Report comparator')
    st.caption('Compare shared evaluation tasks and detect improvements and regressions.')
    example = st.checkbox('Use synthetic demo reports', value=True)
    if example:
        root = Path(__file__).parent / 'examples'
        inputs = [(root / name).read_text(encoding='utf-8') for name in ('baseline.json', 'candidate.json')]
        st.info('Synthetic demonstration data — not actual model results.')
    else:
        left, right = st.columns(2)
        files = [left.file_uploader('Baseline report', type='json'), right.file_uploader('Candidate report', type='json')]
        if not all(f is not None for f in files):
            st.info('Upload both schema v2 JSON reports to compare them.')
            st.stop()
        inputs = [f.getvalue() for f in files]
    try:
        result = compare(*(parse_report(value) for value in inputs))
    except (ValueError, UnicodeError) as exc:
        st.error(f'Invalid report: {exc}')
        st.stop()
    cols = st.columns(4)
    for col, label, value in zip(cols, ['Comparable tasks', 'Improved', 'Regressed', 'Excluded'], [result['comparable_instances'], len(result['improved']), len(result['regressed']), len(result['excluded_uncertain'])]):
        col.metric(label, value)
    cols = st.columns(2)
    for col, key, label in zip(cols, ['baseline_rate', 'candidate_rate'], ['Baseline resolution rate', 'Candidate resolution rate']):
        rate = result[key]
        col.metric(label, 'N/A' if rate is None else f'{rate:.1%}')
        if rate is not None:
            col.progress(rate)
    st.caption('Rates use comparable shared tasks only; they are not official benchmark scores. Both reports must use matching dataset versions and evaluation settings.')
    rows = [{'instance_id': item, 'status': key} for key in ('improved','regressed','both_resolved','neither_resolved','excluded_uncertain','baseline_only','candidate_only') for item in result[key]]
    st.subheader('Task-level outcomes')
    if rows:
        from collections import Counter
        counts = Counter(r['status'] for r in rows)
        st.bar_chart([{'status': k, 'count': v} for k,v in counts.items()], x='status', y='count')
    from history import save
    if st.button('Save comparison locally'):
        save('comparison', result); st.success('Saved')
    search = st.text_input('Filter task ID')
    statuses = st.multiselect('Filter status', sorted({r['status'] for r in rows}))
    rows = [r for r in rows if search.lower() in r['instance_id'].lower() and (not statuses or r['status'] in statuses)]
    if rows:
        st.dataframe(rows, hide_index=True)
    else:
        st.info('No task-level outcomes.')
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=['instance_id', 'status'])
    writer.writeheader()
    writer.writerows(rows)
    a, b = st.columns(2)
    a.download_button('Export JSON', json.dumps(result, indent=2), 'comparison.json', 'application/json')
    b.download_button('Export CSV', buffer.getvalue(), 'comparison.csv', 'text/csv')
elif page == 'Task design':
    st.header('SWE Task Designer')
    st.info('Specification checks only: repository, test behavior, and reference solutions are not executed or verified.')
    def lines(value):
        return [line.strip() for line in value.splitlines() if line.strip()]
    title = st.text_input('Task title')
    kind = st.selectbox('Task category', KINDS)
    repo = st.text_input('GitHub repository URL')
    commit = st.text_input('Base commit (full SHA)')
    problem = st.text_area('Problem statement')
    expected = st.text_area('Expected behavior')
    criteria = st.text_area('Acceptance criteria (one per line)')
    command = st.text_input('Test command (documentation only)', value='python -m pytest -q')
    fail = st.text_area('Fail-to-pass test IDs (one per line)')
    passed = st.text_area('Pass-to-pass test IDs (one per line)')
    task = dict(title=title, kind=kind, repository=repo, base_commit=commit, problem=problem,
                expected_behavior=expected, acceptance_criteria=lines(criteria), test_command=command,
                fail_to_pass=lines(fail), pass_to_pass=lines(passed))
    errors = validate_task(task)
    if errors:
        st.subheader('Specification checklist')
        for error in errors:
            st.write('- ' + error)
    else:
        st.success('Required specification fields are complete. Runtime verification is still required.')
        st.download_button('Export task specification (JSON)', json.dumps(task, indent=2), 'task.json', 'application/json')

elif page == 'Verification lab':
    import difflib
    from verifier import verify, CASES, ROOT
    from history import save
    st.header('Reference solution verification')
    st.info('Only trusted bundled synthetic examples are executed. No uploaded code or external repositories are run.')
    case = st.selectbox('Example task', list(CASES))
    st.write({'discount':'Prevent a discount from producing a negative total.', 'pagination':'Return the remaining items on a partial final page.', 'password_validation':'Validate passwords against all required rules.'}.get(case, 'No description available.'))
    for version in ('reference','candidate'):
        a=(ROOT/'lab'/case/'baseline.py').read_text(encoding='utf-8').splitlines()
        b=(ROOT/'lab'/case/(version+'.py')).read_text(encoding='utf-8').splitlines()
        st.subheader(version.title()+' patch')
        st.code('\n'.join(difflib.unified_diff(a,b,fromfile='baseline',tofile=version,lineterm='')) or '(unchanged)', language='diff')
    if st.button('Run deterministic checks'):
        st.session_state['verification']=verify(case)
    r=st.session_state.get('verification')
    if r and r['case']==case:
        for key in ('baseline_valid','reference_valid','candidate_valid'):
            st.metric(key.replace('_',' ').title(), 'PASS' if r[key] else 'FAIL')
        st.dataframe([{'test':t,'type':group, **{v:results[t] for v,results in r['runs'].items()}} for group, names in CASES[case].items() for t in names], hide_index=True)
        st.download_button('Export verification',json.dumps(r,indent=2),'verification.json','application/json')
        if st.button('Save verification locally'):
            save('verification',r); st.success('Saved')
elif page == 'History':
    from history import load
    st.header('Local evaluation history')
    entries=load()
    if not entries: st.info('No saved runs yet.')
    for entry in entries:
        with st.expander(f"#{entry['id']} · {entry['kind']} · {entry['created']} UTC"):
            st.json(entry['payload'])
    st.download_button('Export history',json.dumps(entries,indent=2),'history.json','application/json')
elif page == 'Repository workspace':
    from urllib.parse import urlparse
    st.header('Repository workspace')
    st.caption('Navigate to public GitHub issues and pull requests; no repository is downloaded or executed here.')
    repo=st.text_input('HTTPS GitHub repository URL',value='https://github.com/pallets/click')
    import re
    if re.fullmatch(r'https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/?',repo):
        base=repo.rstrip('/')
        st.link_button('Repository',base)
        st.link_button('Open issues',base+'/issues')
        st.link_button('Pull requests',base+'/pulls')
        st.link_button('Commit history',base+'/commits')
    else: st.warning('Enter a valid public GitHub repository URL.')

else:
    from analyzer import analyze
    st.header('Python code analyzer')
    st.info('Static analysis only. Uploaded code is never executed. Warnings are heuristic; logical correctness requires tests.')
    lang = st.selectbox('Explanation language', ['English', 'Deutsch', 'العربية'])
    file = st.file_uploader('Optional Python file', type=['py'])
    source = st.text_area('Python source', value='def calculate(a, b):\n    return a + missing\n', height=260)
    if st.button('Analyze code'):
        try:
            text = file.getvalue().decode('utf-8-sig') if file is not None else source
            findings = analyze(text, lang)
            if not findings:
                st.success('No issues found by these checks. This does not prove correctness.')
            for item in findings:
                st.markdown(f"**{item['kind']} — line {item['line']} ({item['severity']})**")
                st.write(item['reason'])
                st.write(item['suggestion'])
                if item.get('source'):
                    st.code(item['source'], language='python')
            st.download_button('Export analysis JSON', json.dumps(findings, ensure_ascii=False, indent=2), 'analysis.json', 'application/json')
        except (ValueError, UnicodeError) as exc:
            st.error(str(exc))
