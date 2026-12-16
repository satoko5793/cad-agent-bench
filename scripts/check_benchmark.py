"""Validate the public catalog and build the human-readable indexes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SHA256 = re.compile(r'[0-9a-f]{64}')
CASE_ID = re.compile(r'DR-(?:PDF|MATCH|SW|ASM|BUILD|EDIT|CAD2D)-\d{3,}')
TASKS = {
    'drawing-reading': '单页图纸理解',
    'drawing-model-check': '二维图纸与三维核对',
    'native-drawing-delivery': 'SOLIDWORKS 工程图交付',
    'assembly-drawing-reading': '跨图与装配理解',
    'drawing-driven-modeling': '按图建模与联动改型',
    'existing-model-edit': '已有模型原位改型与装配',
    'cad2d-3d-bridge': '2D CAD 图纸与三维联动',
}
STATUS = {'completed': '已结束', 'incomplete': '部分完成', 'deadline': '到达实验截止',
          'awaiting-confirmation': '等待确认', 'infrastructure-blocked': '服务或环境阻断'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(file):
    value = json.loads(file.read_text(encoding='utf-8-sig'))
    require(value['schemaVersion'] == 1, f'Unsupported schema in {file.name}')
    return value


def keyed(items, identifier):
    mapping = {}
    for item in items:
        key = identifier(item)
        require(key not in mapping, f'Duplicate key {key}')
        mapping[key] = item
    return mapping


def case_key(item):
    return item['id'], item['revision']


def revision_key(item):
    return item['caseId'], item['caseRevision']


def valid_digest(value):
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


def count(value):
    return type(value) is int and value >= 0


def check_case(case):
    key = case_key(case)
    require(CASE_ID.fullmatch(case['id']) and count(case['revision']) and case['revision'] > 0, f'Invalid case {key}')
    require(case['task'] in TASKS and case['inputs'] and case['prompt'].strip(), f'Missing task inputs or prompt in {key}')
    for asset in case['inputs']:
        require(valid_digest(asset['sha256']), f'Bad input hash in {key}')
        if asset['availability'] == 'public':
            file = (ROOT / asset['path']).resolve()
            require(file.is_relative_to(ROOT) and file.is_file(), f'Public input missing or outside repo in {key}')
            require(sha256(file.read_bytes()).hexdigest() == asset['sha256'], f'Public input hash differs in {key}')
        else:
            require(asset['availability'] == 'restricted' and 'path' not in asset, f'Unexpected restricted input path in {key}')
    rubric = case['rubric']
    require(rubric['kind'] in {'item', 'native'} and rubric['items'], f'Invalid rubric in {key}')
    items = keyed(rubric['items'], lambda item: item['id'])
    require(set(case.get('keyChecks', [])) <= items.keys(), f'Unknown key criterion in {key}')
    if rubric['kind'] == 'item':
        require(rubric['scale'] == [0, 0.5, 1], f'Unexpected score scale in {key}')


def check_run(run, cases, versions, protocols):
    rid = run['id']
    case = cases.get(revision_key(run))
    require(case is not None and run['agentVersion'] in versions and run['protocol'] in protocols, f'Unknown reference in {rid}')
    require(run['status'] in STATUS and run['model'] and run['provider'], f'Invalid status or model in {rid}')
    prompt = run.get('promptOverride', case['prompt'])
    require(sha256(prompt.encode('utf-8')).hexdigest() == run['promptSha256'], f'Prompt fingerprint differs in {rid}')
    for skill in run.get('skillsPinned', []) + run.get('skillsRecommended', []):
        require(skill['id'] and valid_digest(skill['revision']), f'Invalid Skill identity in {rid}')
    metrics = run['metrics']
    for key in ('clientTurns', 'runtimeTurns', 'elapsedSeconds', 'toolCalls', 'loops', 'meteredLoops'):
        require(metrics[key] is None or count(metrics[key]), f'Invalid {key} in {rid}')
    if metrics['loops'] is not None and metrics['meteredLoops'] is not None:
        require(metrics['meteredLoops'] <= metrics['loops'], f'Metered loops exceed total in {rid}')
    usage = metrics['usage']
    require(usage.keys() == {'input', 'cacheRead', 'cacheWrite', 'output', 'total'}, f'Invalid usage fields in {rid}')
    require(all(value is None or count(value) for value in usage.values()), f'Invalid usage in {rid}')
    evaluation = run['evaluation']
    require(evaluation.get('summary'), f'Missing evaluation summary in {rid}')
    if evaluation['kind'] == 'qualitative':
        require('score' not in evaluation, f'Qualitative results should leave the score empty in {rid}')
        return
    rubric = case['rubric']
    items = evaluation['items']
    require(evaluation['kind'] == rubric['kind'] and set(items) == {item['id'] for item in rubric['items']}, f'Rubric items differ in {rid}')
    valid = all(type(value) is bool for value in items.values()) if rubric['kind'] == 'native' else all(
        type(value) in (int, float) and value in rubric['scale'] for value in items.values())
    require(valid and sum(items.values()) == evaluation['score'] and len(items) == evaluation['maxScore'], f'Scores differ in {rid}')
    require(evaluation.get('evidenceScore') in (None, 0, 1, 2), f'Invalid evidence score in {rid}')


def load():
    case_data = read(ROOT / 'cases/drawing.json')
    version_data = read(ROOT / 'versions/registry.json')
    protocols = keyed(read(ROOT / 'protocols/registry.json')['protocols'], lambda item: item['id'])
    cases = keyed(case_data['cases'], case_key)
    versions = keyed(version_data['versions'], lambda item: item['id'])
    require(version_data['currentReference'] in versions, 'Unknown current version reference')
    for version in versions.values():
        revision = version['gitBase']
        require(revision is None or re.fullmatch(r'[a-f0-9]{40}', revision), f'Invalid Git base in {version["id"]}')
        fingerprint = version.get('sourceFingerprint')
        if fingerprint:
            require(valid_digest(fingerprint['sha256']) and fingerprint['fileCount'] > 0, f'Invalid source fingerprint in {version["id"]}')
    for case in cases.values():
        check_case(case)
    runs = {}
    batches = {}
    for file in sorted((ROOT / 'results').glob('*.json')):
        batch = read(file)
        batch_id = batch['batch']
        require(file.stem == batch_id, f'Batch filename differs in {file.name}')
        batches[batch_id] = batch['runs']
        for run in batch['runs']:
            require(run['id'] not in runs and run['batch'] == batch_id, f'Duplicate or mismatched batch for {run["id"]}')
            check_run(run, cases, versions, protocols)
            runs[run['id']] = run
    observed = {(revision_key(run), run['model']) for run in runs.values() if run['status'] != 'infrastructure-blocked'}
    planned = 0
    for file in sorted((ROOT / 'plans').glob('*.json')):
        plan = read(file)
        require(plan['protocol'] in protocols, f'Unknown protocol in {file.name}')
        require(plan['state'] in {'pending-review', 'in-progress', 'completed'}, f'Unknown plan state in {file.name}')
        if plan.get('newAgentVersion'):
            require(plan['newAgentVersion'] in versions, f'Unknown Agent version in {file.name}')
        for key, item in keyed(plan['items'], revision_key).items():
            require(key in cases, f'Unknown case in {file.name}')
            require(all(run_id in runs and revision_key(runs[run_id]) == key for run_id in item.get('reuseRunIds', [])), f'Unknown or unrelated reused run for {key}')
            models = item['modelsToRun']
            require(bool(models) and len(set(models)) == len(models), f'Duplicate or empty planned model list for {key}')
            if plan['state'] == 'pending-review':
                for model in models:
                    allow_version = plan.get('newAgentVersion')
                    if allow_version:
                        require(not any(revision_key(run) == key and run['model'] == model and run['agentVersion'] == allow_version and run['status']!='infrastructure-blocked' for run in runs.values()), f'Already tested in planned Agent version for {key}')
                    else:
                        require((key, model) not in observed, f'Already recorded {model} for {key}')
                    planned += 1
    return cases, version_data, batches, planned


def cell(value):
    return str(value).replace('|', r'\|').replace('\n', ' ') if value is not None else '—'


def table(headers, rows):
    return '\n'.join('| ' + ' | '.join(cell(value) for value in row) + ' |' for row in
                     [headers, ['---'] * len(headers), *rows])


def anchor(case):
    return f'{case["id"].lower()}-r{case["revision"]}'


def write_cases(cases):
    entries = list(cases.values())
    lines = ['# 工程图题库', '', f'当前有 {len(entries)} 个题目修订。题面和完整结构见 [drawing.json](drawing.json)。', '']
    for task, title in TASKS.items():
        lines.extend([f'## {title}', '', table(['题号', '名称', '输入'], [
            [f'[{entry["id"]}](#{anchor(entry)})', entry['title'], ', '.join(asset['format'].upper() for asset in entry['inputs'])]
            for entry in entries if entry['task'] == task]), ''])
    for case in entries:
        lines.extend([f'## {case["id"]} r{case["revision"]}', '', f'**{case["title"]}**', '', case['prompt'], '', '**验收条件**', ''])
        key_checks = set(case.get('keyChecks', []))
        lines.extend(f'- {item["criterion"]}'+(' **（关键项）**' if item['id'] in key_checks else '') for item in case['rubric']['items'])
        lines.append('')
    return '\n'.join(lines)


def historical_rows(batches):
    rows = []
    for label, prefix in [('首轮 6 题', '014-a'), ('第二轮 6 题', '014-b')]:
        sides = [[run for run in batches[f'{prefix}-{model}'] if run['skillPreset'] == 'builtIn'] for model in ('deepseek', 'gpt')]
        identity = lambda run: (revision_key(run), run['protocol'], run['promptSha256'], run['agentVersion'], run['skillsPinned'])
        sides = [sorted(side, key=revision_key) for side in sides]
        require([identity(run) for run in sides[0]] == [identity(run) for run in sides[1]], f'Historical model arms differ in {prefix}')
        values = []
        for side in sides:
            score = sum(run['evaluation']['score'] for run in side)
            total = sum(run['evaluation']['maxScore'] for run in side)
            completed = sum(run['status'] == 'completed' for run in side)
            values.append(f'{score:g}/{total} · 完整 {completed}/{len(side)}')
        rows.append([label, *values])
    return rows


def write_results(cases, batches, planned):
    lines = ['# 测试结果', '', f'已登记 {sum(map(len, batches.values()))} 次真实运行。目前有 {planned} 次待确认运行。', '',
             '## 历史同题对照', '', '按同题、同一 014 历史协议、内置 Skill 汇总。两批各自使用当时的结束条件。', '',
             table(['批次', 'DeepSeek Flash', 'GPT-6.2 Sol'], historical_rows(batches)), '',
             '原生工程图的 GPT 和 DeepSeek 历史记录来自不同输入或阶段，在下面按实际任务阅读。', '']
    if '017' in batches:
        comparable = [run for run in batches['017'] if run['caseId'] != 'DR-MATCH-003']
        summary = []
        for model in ('deepseek-flash', 'gpt-6.2-sol'):
            runs = [run for run in comparable if run['model'] == model]
            score = sum(run['evaluation']['score'] for run in runs)
            total = sum(run['evaluation']['maxScore'] for run in runs)
            summary.append([model, f'{score:g}/{total}', sum(run['status'] == 'completed' for run in runs),
                            sum(run['metrics']['loops'] for run in runs)])
        lines.extend(['## 017 六道同题对照', '', table(['模型', '逐项得分', '完整回合', 'Agent 循环'], summary), '',
                      '小门板只补 GPT，单列在 017 逐题结果。', ''])
    for batch, runs in batches.items():
        lines.extend([f'## {batch}', '', f'[完整结构化结果]({batch}.json)', ''])
        rows = []
        for run in runs:
            case = cases[revision_key(run)]
            evaluation = run['evaluation']
            score = f'{evaluation["score"]:g}/{evaluation["maxScore"]}' if 'score' in evaluation else '定性'
            metrics = run['metrics']
            rows.append([f'[{case["id"]}](../cases/README.md#{anchor(case)})', run['model'],
                         run.get('arm') or run['skillPreset'], f'[{run["agentVersion"]}](../versions/README.md#{run["agentVersion"]})',
                         STATUS[run['status']], score, metrics['elapsedSeconds'], metrics['clientTurns'], metrics['loops'],
                         metrics['usage']['total'], evaluation['summary']])
        lines.extend([table(['题目', '模型', '分组', 'Agent 版本', '状态', '评分', '秒', '用户消息', '循环', '已计 token', '结果与评价'], rows), ''])
    return '\n'.join(lines)


def write_versions(version_data):
    current = version_data['currentReference']
    lines = ['# Agent 版本登记', '', f'建库时的源码参考为 [{current}](#{current})。', '',
             '版本号与 Git 基准都相同的源码运行，也可能使用不同的工作树。每个批次引用实际留存的版本证据。', '']
    for record in version_data['versions']:
        base = record['gitBase'] or '未记录'
        lines.extend([f'## {record["id"]}', '', f'- 应用版本 `{record["appVersion"] or "未记录"}`。',
                      f'- Git 基准 `{base}`。', f'- 源码状态 `{record["sourceState"]}`。',
                      f'- DSH 运行时 `{record["runtimeVersion"] or "未记录"}`。', f'- {record["note"]}'])
        if record.get('sourceFingerprint'):
            fingerprint = record['sourceFingerprint']
            lines.append(f'- 当前指纹 `{fingerprint["sha256"]}`，覆盖 {fingerprint["fileCount"]} 个文件。')
        lines.append('')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-index', action='store_true')
    options = parser.parse_args()
    cases, versions, batches, planned = load()
    outputs = {'cases/README.md': write_cases(cases), 'results/README.md': write_results(cases, batches, planned),
               'versions/README.md': write_versions(versions)}
    for name, markdown in outputs.items():
        path = ROOT / name
        if options.write_index:
            path.write_text(markdown, encoding='utf-8')
        else:
            require(path.is_file() and path.read_text(encoding='utf-8') == markdown, f'Stale index {name}; run --write-index')
    print(f'PASS {len(cases)} cases, {sum(map(len, batches.values()))} runs, {len(versions["versions"])} versions, {planned} planned runs')


if __name__ == '__main__':
    main()
