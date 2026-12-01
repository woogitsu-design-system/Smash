"""Verify the packaged 121/9107 qualification attempt offline."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parent


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(name):
    return json.loads((ROOT / name).read_bytes())


def sha(name):
    return sha256((ROOT / name).read_bytes()).hexdigest()


def exact_vector(vector):
    return len(vector) == 3 and tuple(vector) == struct.unpack('>fff', struct.pack('>fff', *vector))


def qualification(counts, plan):
    stalls = longest = previous = 0
    for count in counts:
        stalls = stalls + 1 if count == previous else 0
        longest = max(longest, stalls)
        previous = count
    lower, upper = plan['inclusive_window']
    checks = {'depth': len(counts), 'first_shot_removals': counts[0],
              'within_window': lower <= len(counts) <= upper,
              'opening_pass': counts[0] <= plan['opening_share_limit'] * plan['required'],
              'progress_pass': longest <= plan['max_consecutive_stalls']}
    checks['qualified'] = all(checks[field] for field in ('within_window', 'opening_pass', 'progress_pass'))
    return checks


def check_source(repo, plan, pre):
    historical = 'docs/verification/alpine_heldout_f6_shadow'

    def git(*args):
        return subprocess.check_output(['git', '-C', str(repo), *args])

    def blob(path, revision=pre['revision']):
        return sha256(git('show', f'{revision}:{path}')).hexdigest()

    changed = git('diff', '--name-only', plan['baseline_revision'], pre['revision'], '--', '.', ':!docs').decode().splitlines()
    need(changed == plan['allowed_non_docs_changes'] == pre['changed_non_docs_paths']
         and not git('diff', '--name-only', plan['historical_runtime_revision'], pre['revision'], '--', *pre['engine_runtime_paths']),
         'Staged or protected runtime source differences changed')
    need(blob('tools/verification/staged_full_solver.py') == pre['solver_sha256'], 'Pinned staged solver differs')
    old = plan['historical_first_stage']
    need(blob(f'{historical}/SHA256SUMS') == plan['archive_manifest_sha256']
         and blob(f'{historical}/121/raw.json') == plan['fixture_sha256']
         and blob(f'{historical}/121/full/beam1-offset1/solution_9107.json') == old['proof_sha256']
         and blob(f'{historical}/121/full/beam1-offset1/replay.log') == old['replay_log_sha256']
         and blob(f'{historical}/121/full/verification.json') == old['verification_sha256'], 'Historical archive identity differs')


def verify(repo):
    plan, pre, summary, outcome, ledger = map(read, ('plan.json', 'preflight.json', 'summary.json', 'readback.json', 'ledger.json'))
    status = ledger['status']
    need(status in ('verified_win', 'exhausted') and status == summary['status'] == outcome['status']
         and ledger['native_cli']['exit'] == int(status == 'exhausted') and ledger['cleanup']['status'] == 'complete'
         and all(ledger['cleanup'][key] for key in ('fixture_absent','shadow_absent','user_data_removed','quiet')),
         'Attempt is incomplete or unrestored')
    need(sha('level_9107.json') == outcome['fixture_sha256'] == plan['fixture_sha256'] == summary['fixture_sha256'] == ledger['fixture_sha256']
         == ledger['restoration']['installed_sha256'] and ledger['restoration']['restored'] is True
         and sha('plan.json') == pre['plan_sha256'] and sha('summary.json') == ledger['portable_summary_sha256']
         and outcome['solver_summary_sha256'] == ledger['original_summary_sha256']
         and sha('staged.log') == ledger['native_cli']['log_sha256']
         and (ROOT / 'engine.log').read_text().strip() == summary['engine'] == plan['engine_version'], 'Sealed file identity differs')
    if repo is not None:
        check_source(repo, plan, pre)
    reached, qualifiers, count, prefixes = [], [], 0, 0
    for stage, record in zip(summary['stages'], outcome['stages'], strict=True):
        pair = [stage['beam'], stage['offsets']]
        reached.append(pair)
        prefix = f'beam{pair[0]}-offset{pair[1]}'
        original = f'{prefix}/result.json'
        proof_name = f'{prefix}/solution_9107.json'
        proof = read(proof_name)
        need(read(original) == stage and sha(original) == record['stage_result_sha256']
             and sha(proof_name) == stage['proof_sha256'] == record['solver_proof_sha256']
             and sha(f'{prefix}/solve.log') == record['solve_log_sha256']
             and proof['level'] == plan['level'] and proof['hash'] == '' and proof['required'] == plan['required']
             and proof['three_star_max_shots'] == plan['three_star_max_shots']
             and all(exact_vector(point) for point in proof['shots'])
             and proof['sims'] == stage['search_sims'] == record['search_simulations'], f'Exact search receipt differs: {prefix}')
        count += proof['sims']
        if 'replay_readback' not in record:
            need(stage['status'] == 'completed_miss' and stage['search_exit'] == 1 and not proof['solved']
                 and not (ROOT / f'{prefix}/replay.log').exists(), f'Unexpected missing replay: {prefix}')
            continue
        replay_name = f'{prefix}/replay.log'
        replay = record['replay_readback']
        lines = [line[7:] for line in (ROOT / replay_name).read_text().splitlines() if line.startswith('REPLAY ')]
        need(len(lines) == 1 and json.loads(lines[0]) == replay['replay'] == stage['replay']
             and sha(replay_name) == replay['replay_log_sha256'] and stage['search_exit'] == stage['replay_exit'] == 0,
             f'Exact replay receipt differs: {prefix}')
        counts = replay['replay']['removed']
        prefixes += len(counts)
        need(counts == sorted(counts) and replay['outcome'] == stage['status'], f'Unexpected replay protocol: {prefix}')
        if replay['strict_win']:
            need(replay['replay'] == {'removed': counts, 'won': True} and len(counts) == len(proof['shots']) == proof['shots_used']
                 and proof['solved'] and proof['stars'] == 3 and [i for i,n in enumerate(counts,1) if n >= plan['required']] == [len(counts)],
                 f'Exact goal crossing differs: {prefix}')
            checks = qualification(counts, plan)
            need(checks == stage['route_checks'] == record['route_checks'], f'Recomputed qualification differs: {prefix}')
            if checks['qualified']:
                qualifiers.append(pair)
    need(reached == ledger['reached'] == plan['stage_order'][:len(reached)]
         and count == ledger['search_simulations'] == outcome['search_simulations'] == summary['search_simulations']
         and prefixes == outcome['independent_replayed_prefixes'] == ledger['independent_replayed_prefixes']
         and ledger['historical_comparison'] == outcome['historical_first_stage'], 'Stage schedule or cost disagrees')
    need((status == 'verified_win' and qualifiers == [reached[-1]] and ledger['qualifying_stage'] == reached[-1])
         or (status == 'exhausted' and not qualifiers and reached == plan['stage_order'] and ledger['qualifying_stage'] is None),
         'Attempt stopped at the wrong stage')
    independent = read('verification.json')
    need(sha('verification.json') == ledger['independent_raw_verification']['receipt_sha256'],
         'Independent raw verification digest differs')
    fields = ('status', 'terminal_sha256', 'qualifying_stage', 'search_simulations',
              'independent_replayed_prefixes', 'unfired_prefix_attempts')
    need(all(independent[key] == ledger[key] for key in fields), 'Independent overall readback disagrees')
    for checked, stage, row in zip(independent['stages'], summary['stages'], outcome['stages'], strict=True):
        need(checked['mode'] == [stage['beam'], stage['offsets']] and checked['status'] == stage['status']
             and checked['proof_sha256'] == stage['proof_sha256']
             and checked['solve_log_sha256'] == row['solve_log_sha256']
             and checked['search_simulations'] == stage['search_sims']
             and checked.get('replay') == stage.get('replay')
             and checked.get('route_checks') == stage.get('route_checks'), 'Independent stage readback disagrees')
    print(status, 'reached', reached, 'search simulations', count, 'independent prefixes', prefixes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, help='Also verify source equality and historical archive blobs')
    args = parser.parse_args()
    try:
        verify(args.repo)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(2, f'Archive error: {error}\n')


if __name__ == '__main__':
    main()
