"""Traceable review records and source checkpoints; no invented execution results."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def checkpoint(name):
    dest = ROOT / 'reviews/version_snapshots'
    dest.mkdir(exist_ok=True, parents=True)
    files = [p for p in ROOT.rglob('*') if p.is_file()
             and not any(x in p.parts for x in ['version_snapshots', 'review_runs', '__pycache__', '.pytest_cache', 'data', 'artifacts'])]
    with zipfile.ZipFile(dest / f'{name}.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, str(path.relative_to(ROOT)))
    manifest = {'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                'files': {str(p.relative_to(ROOT)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
    (dest / f'{name}_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    import difflib
    base = name.replace('_V3', '_V2') if name.endswith('_V3') and name.startswith('Phase_') else 'V1_original'
    archive_path = dest / f'{base}.zip'
    if archive_path.exists():
        changes = []
        with zipfile.ZipFile(archive_path) as original:
            for path in files:
                relative = str(path.relative_to(ROOT)).replace('\\', '/')
                if path.suffix not in ['.py','.md','.txt','.ipynb'] or relative.startswith('reviews/'):
                    continue
                before = original.read(relative).decode('utf-8').splitlines(True) if relative in original.namelist() else []
                after = path.read_text(encoding='utf-8').splitlines(True)
                changes.extend(difflib.unified_diff(before, after, fromfile=base+'/'+relative, tofile=name+'/'+relative))
        (dest / f'{name}.diff').write_text(''.join(changes), encoding='utf-8')


def critique(phase, round_number, response, score, evidence):
    directory = next((ROOT / 'reviews').glob(f'Phase_{phase:02d}_*'))
    version = 'V1 original' if round_number == 1 else 'actual implemented V2'
    prompt = (directory / 'Critic_Prompt.md').read_text(encoding='utf-8')
    instruction = f'Review round {round_number} against {version} for this phase only. Evidence inspected: {evidence}. Identify actual weaknesses and justified corrections. Record actual identity and limits; the expert persona is a review style, not real credentials. Do not optimize on final test outcomes.'
    document = f'''# Critique {round_number}: {directory.name} - {version}

Reviewer: Codex, GPT-6-based coding agent; exact backend model identifier not exposed. One same-session reviewer, not an independent external model or an assertion of academic credentials.
Timestamp UTC: {datetime.now(timezone.utc).isoformat()}
Evidence scope: {evidence}. Notebook cell references are original zero-based indexes, retained as stable original-NN IDs after revision.

## Exact phase-specific prompt

```text
{prompt.rstrip()}
```

## Exact round instruction

```text
{instruction}
```

## Actual review response

{response}

**Overall quality score: {score}/10.** Subjective AI methodological/evidence assessment, not experimentally measured model performance or an assignment grade. No independent reviewer agreement is claimed. This document is the actual structured response authored in this Codex session; it is not a transcript attributed to a different model.
'''
    (directory / f'critique_v{round_number}.md').write_text(document, encoding='utf-8')


def revision(phase, version, text):
    directory = next((ROOT / 'reviews').glob(f'Phase_{phase:02d}_*'))
    filename = 'revision_v2.md' if version == 2 else 'final_v3.md'
    (directory / filename).write_text(f'# {directory.name}: V{version}\n\nTimestamp UTC: {datetime.now(timezone.utc).isoformat()}\nImplementer: Codex (GPT-6-based; exact backend ID unavailable).\n\n{text}\n', encoding='utf-8')
    with (ROOT / 'reports/KDD_Report.md').open('a', encoding='utf-8') as report:
        report.write(f'\n\n### Review revision {directory.name} V{version}\n\n{text}\n')


def notebook():
    return json.loads((ROOT / 'notebooks/01_KDD_Groceries_Market_Basket.ipynb').read_text(encoding='utf-8'))


def save_notebook(book):
    for index, cell in enumerate(book['cells']):
        cell['id'] = f'original-{index:02d}'
        if cell['cell_type'] == 'code':
            cell['outputs'] = []
            cell['execution_count'] = None
    (ROOT / 'notebooks/01_KDD_Groceries_Market_Basket.ipynb').write_text(json.dumps(book, indent=1, ensure_ascii=False)+'\n', encoding='utf-8')


def set_cell(book, index, text):
    book['cells'][index]['source'] = text.splitlines(keepends=True)


def cell(book, index):
    return ''.join(book['cells'][index]['source'])
