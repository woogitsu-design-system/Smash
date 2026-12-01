#!/usr/bin/env python3
"""Verify the frozen 121/9107 witness archive or replay its exact four aims once."""

import argparse
from hashlib import file_digest, sha256
import json
from math import isfinite
import os
from pathlib import Path
import runpy
import struct
import subprocess
import tempfile

ARCHIVE = Path(__file__).resolve().parent
REVISION = '82360685664437fa4de3a659f11354b85d70ccd7'
TREE = 'ccab15b2fe6f5fb17699c151a29f08bf2ac7a42c'
PRE_104 = 'c3d9146c291d50b47469e59a3337dbc3e67922e2'
FREEZE = 'c15edfb448e6db02272cae169b1547ee6153f2359de903dabc76daafc1de8aca'
LAUNCHER = '5d0ea2f4cee8ebaead0f9dcabae7024b795484f393393ac659b181ee08006e11'
TERMINAL = '74a25019b04fb2c1c1723257c6113e969845511f4c5f6720987de48e66a846bd'
ORIGINAL_RUN = Path('/workspace/work/106-early-witness-launcher/run-1')
XDG = ['XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME']


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    need(path.is_file() and not path.is_symlink(), f'Pinned regular file is missing: {path}')
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def pinned(path, expected):
    need(digest(path) == expected, f'Pinned SHA-256 differs: {path}')
    return path


def git_args(repo, *args):
    return ['git', '--no-optional-locks', '-C', str(repo), *args]


def git(repo, *args):
    return subprocess.check_output(git_args(repo, *args))


def blob(repo, revision, path):
    return git(repo, 'show', f'{revision}:{path}')


def verify_source(repo, plan):
    source = plan['source']
    base = source['original_104_base']
    need(git(repo, 'rev-parse', f'{REVISION}^{{tree}}').decode().strip() == source['reviewed_105_tree'] == TREE
         and git(repo, 'rev-parse', f'{REVISION}^').decode().strip() == base,
         'Measured #105 tree or exact parent differs')
    git(repo, 'merge-base', '--is-ancestor', PRE_104, base)
    need(not git(repo, 'diff', '--name-only', PRE_104, base, '--', '.', ':!docs')
         and not git(repo, 'diff', '--name-only', PRE_104, REVISION, '--', *source['protected_paths']),
         'Unexpected protected source change since #103')
    changed = {'tests/gameplay/test_prefix_full_solver.py', 'tools/gameplay/gen/README.md',
               'tools/verification/prefix_full_solver.py', 'tools/verification/prefix_route_solver.gd',
               'tools/verification/run_prefix_route_solver.gd'}
    need(set(git(repo, 'diff', '--name-only', base, REVISION).decode().splitlines()) == changed,
         'Unexpected #105 changes')
    for path, expected in source['pinned_files'].items():
        need(sha256(blob(repo, REVISION, path)).hexdigest() == expected, f'Pinned source blob differs: {path}')
    refs = [plan['fixture'], *(ref for row in plan['comparators'].values() for ref in row.values()
                                if isinstance(ref, dict) and 'source_path' in ref)]
    for ref in refs:
        need(pinned(ARCHIVE / ref['path'], ref['sha256']).read_bytes() ==
             blob(repo, ref['source_revision'], ref['source_path']), f"Published evidence differs: {ref['path']}")


def verify_trace(plan, check):
    trace = {name: check['read'](ref) for name, ref in plan['trace_source'].items()}
    report = json.loads(trace['search-report.json'])
    summary = json.loads(trace['summary.json'])
    proof = json.loads(trace['solution_9107.json'])
    source_hash = plan['trace_source']['search-report.json']['sha256']
    search, replay = (summary[stage] for stage in ('search', 'replay'))
    source_pins = plan['source']['pinned_files']
    need(summary['status'] == 'verified_win' and summary['trace_shortlist'] is True and report['status'] == 'provisional_win'
         and summary['engine'] == plan['engine']['version'] and summary['fixture_sha256'] == plan['fixture']['sha256']
         and search['report_sha256'] == proof['source_report_sha256'] == source_hash
         and search['proof_sha256'] == plan['trace_source']['solution_9107.json']['sha256']
         and check['bits'](proof['shots']) == check['bits'](report['shots'])
         and search['prefix_counts'] == report['prefix_counts'] and search['search_simulations'] == report['search_simulations']
         and search['argv'][-1] == '--trace-shortlist'
         and '--trace-shortlist' not in replay['argv'], '#105 traced proof provenance differs')
    for stage, row in (('search', search), ('replay', replay)):
        need(row['exit'] == 0 and row['user_data_removed'] is True
             and row['log_sha256'] == plan['trace_source'][f'{stage}.log']['sha256']
             and row['driver_sha256_before'] == row['driver_sha256_after']
             and all(source_pins[path] == value for path, value in row['driver_sha256_before'].items()),
             f'#105 traced {stage} receipt differs')
    hits = [json.loads(line[7:]) for line in trace['replay.log'].decode().splitlines() if line.startswith('REPLAY ')]
    expected = [i for i, (a, b) in enumerate(zip(check['bits'](proof['shots']), plan['witness']['aim_f32_be_hex']), 1)
                if a == b]
    need(hits == [replay['record']] and replay['record']['won'] is True
         and expected == plan['witness']['shared_current_trace_winner_positions'], 'Traced replay or overlap differs')


def command(plan, engine, sandbox, proof):
    substitutions = {'<pinned-godot>': str(engine), '<private-project>': str(sandbox),
                     '<exact-witness-proof>': str(proof)}
    return [substitutions.get(argument, argument) for argument in plan['command']['argv']]


def verify(repo, engine):
    freeze = pinned(ARCHIVE / 'freeze.sha256', FREEZE)
    for line in freeze.read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        pinned(ARCHIVE / name, expected)
    launcher = pinned(ARCHIVE / 'launcher.sha256', LAUNCHER)
    for line in launcher.read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        name = Path(name).name
        if name in {'run-stock.py', 'run-full.py'}:
            raw = blob(repo, REVISION, f'docs/verification/alpine_prefix_policy_ablation/launch/{name}')
            need(sha256(raw).hexdigest() == expected, f'Historical launcher dependency differs: {name}')

    check = runpy.run_path(str(ARCHIVE / 'check.py'))
    plan = check['checked_plan']()
    verify_source(repo, plan)
    verify_trace(plan, check)
    if engine is not None:
        need(os.access(engine, os.X_OK), 'Pinned executable is not accessible')
        pinned(engine, plan['engine']['sha256'])
    run = ARCHIVE / 'run'
    terminal = json.loads(pinned(run / 'terminal.json', TERMINAL).read_bytes())
    files = {path.name: digest(path) for path in run.iterdir() if path.name != 'terminal.json'}
    need(files == terminal['artifact_sha256'], 'Sealed native file inventory differs')
    pre = json.loads((run / 'preflight.json').read_bytes())
    need(pre == terminal['preflight'] and pre['revision'] == REVISION and pre['tree'] == TREE
         and pre['freeze_sha256'] == FREEZE and pre['launcher_manifest_sha256'] == LAUNCHER
         and pre['engine_sha256'] == plan['engine']['sha256'] and pre['command'] == plan['command']
         and pre['aim_f32_be_hex'] == plan['witness']['aim_f32_be_hex'], 'Measured source or command receipt differs')
    ci = pre['ci']
    need(ci['headSha'] == REVISION and ci['event'] == 'push' and ci['headBranch'] == 'main'
         and ci['conclusion'] == 'success' and
         {job['name'] for job in ci['jobs'] if job['status'] == 'completed' and job['conclusion'] == 'success'}
         == {'Import + headless tests', 'Android debug APK'}, 'Measured final-main CI provenance differs')
    names = ('level_9107.json', 'witness_9107.json')
    fixture_sha, proof_sha = (plan[key]['sha256'] for key in ('fixture', 'proof'))
    need((files[names[0]], files[names[1]]) == (fixture_sha, proof_sha)
         and (pre['fixture_sha256'], pre['proof_sha256']) == (fixture_sha, proof_sha), 'Sealed fixture/proof differs')
    native = terminal['native']
    clear = plan['command']['clear_env_prefixes'] + plan['command']['clear_env_names']
    need(native['argv'] == command(plan, pre['engine'], pre['sandbox'], ORIGINAL_RUN / names[1])
         and native['environment'] == plan['command']['env'] and native['cleared_environment'] == clear
         and native['timeout_s'] == plan['command']['timeout_s']
         and native['quiet_before'] is native['quiet_after'] is True
         and type(native['wall_s']) in (int, float) and isfinite(native['wall_s']) and native['wall_s'] >= 0
         and native['raw_log_sha256'] == files['replay.log'], 'Native replay receipt differs')
    need(all(native[f'{phase}_sha256_{moment}'] == expected for phase, expected in
             (('fixture', fixture_sha), ('proof', proof_sha)) for moment in ('before', 'after')),
         'Fixture or proof changed during measured replay')
    paths = native['user_data_environment']
    home = Path(paths['XDG_DATA_HOME']).parent
    need(paths.keys() == set(XDG) and home.parent == ORIGINAL_RUN and home.name.startswith('.replay-userdata-')
         and all(Path(paths[key]) == home / key.split('_')[1].lower() for key in XDG)
         and not (run / home.name).exists(), 'Measured XDG receipt differs')
    cleanup = terminal['cleanup']
    need(cleanup['status'] == 'complete' and cleanup['fixture_absent'] is cleanup['shadow_absent']
         is cleanup['user_data_removed'] is cleanup['quiet'] is True and cleanup['private_files_verified'] > 0,
         'Measured private project did not restore')
    install = json.loads((run / 'fixture.json').read_bytes())
    need(install == {'source': str(ORIGINAL_RUN / names[0]), 'path': pre['fixture_installed'],
                     'installed_sha256': fixture_sha, 'previous_sha256': None, 'restored': True},
         'Measured fixture installation receipt differs')
    checked = check['classify']((run / 'replay.log').read_bytes(), str(native['exit']), plan)
    need(checked == terminal['classification'] and checked['status'] == terminal['status'] and terminal['exit'] == 0,
         'Measured terminal classification differs from fresh readback')
    return plan, check, checked


def run_native(argv, log, ambient, options, timeout):
    with tempfile.TemporaryDirectory(prefix=f'.{log.stem}-userdata-', dir=log.parent) as temp:
        private = {key: str(Path(temp) / key.split('_')[1].lower()) for key in XDG}
        for path in private.values():
            Path(path).mkdir()
        with log.open('xb') as stream:
            try:
                result = subprocess.run(argv, env=ambient | private | options, stdout=stream, stderr=subprocess.STDOUT,
                                        timeout=timeout)
            except subprocess.TimeoutExpired:
                return 'timeout'
        return str(result.returncode)


def quiet_window():
    rows = subprocess.check_output(['ps', '-eo', 'stat=,comm='], text=True).splitlines()
    need(not any(state[0] not in 'ZX' and name.casefold().startswith('godot')
                 for state, name in (line.split(maxsplit=1) for line in rows if line.strip())),
         'Another Godot process is running')


def replay_once(repo, out, engine, plan, check, recorded):
    root = Path(git(repo, 'rev-parse', '--show-toplevel').decode().strip()).resolve()
    need(not out.is_relative_to(root) and not out.is_relative_to(ARCHIVE),
         'Choose a new output directory outside the checkout and archive')
    out.mkdir()
    frozen = plan['command']
    ambient = {key: value for key, value in os.environ.items()
               if key not in frozen['clear_env_names'] and not key.startswith(tuple(frozen['clear_env_prefixes']))}
    result = {'status': 'incomplete', 'revision': REVISION, 'tree': TREE}
    try:
        quiet_window()
        fixture, proof = (out / Path(plan[key]['path']).name for key in ('fixture', 'proof'))
        for key, path in (('fixture', fixture), ('proof', proof)):
            with path.open('xb') as stream:
                stream.write(check['read'](plan[key]))
        with tempfile.TemporaryDirectory(prefix='.project-', dir=out) as home:
            project = Path(home)
            with subprocess.Popen(git_args(repo, 'archive', REVISION), stdout=subprocess.PIPE) as archive:
                extract = subprocess.run(['tar', '-xf', '-', '-C', str(project)], stdin=archive.stdout)
                archive.stdout.close()
                need(archive.wait() == extract.returncode == 0, 'Could not materialize the pinned project')
            verify_engine = lambda: pinned(engine, plan['engine']['sha256'])
            verify_engine()
            version_log = out / 'version.log'
            need(run_native([str(engine), '--version'], version_log, ambient, {}, 30) == '0'
                 and version_log.read_text().strip() == plan['engine']['version'], 'Pinned engine banner differs')
            import_log = out / 'import.log'
            need(run_native([str(engine), '--headless', '--path', str(project), '--import'],
                            import_log, ambient, {}, 600) == '0'
                 and (project / '.godot/imported').is_dir()
                 and not any('SCRIPT ERROR:' in line or 'Parse Error' in line
                             for line in import_log.read_text().splitlines()), 'Private project import failed')
            target = project / 'tests/gameplay/levels/level_9107.json'
            shadow = project / 'data/levels/level_9107.json'
            need(not target.exists() and not target.is_symlink(), 'Private fixture destination is occupied')
            with target.open('xb') as stream:
                stream.write(fixture.read_bytes())

            def verify_inputs():
                verify_engine()
                pinned(target, plan['fixture']['sha256'])
                pinned(proof, plan['proof']['sha256'])
                need(check['bits'](json.loads(proof.read_bytes())['shots']) == plan['witness']['aim_f32_be_hex'],
                     'Ordered proof aim bits differ')
                need(not shadow.exists() and not shadow.is_symlink(), 'Private campaign shadows the fixture')
                for name, expected in plan['source']['pinned_files'].items():
                    pinned(project / name, expected)
                index = json.loads((project / 'data/levels/index.json').read_bytes())
                need(not any(row['id'] == 9107 for row in index['levels']), 'Campaign index contains the fixture ID')

            argv = command(plan, engine, project, proof)
            result['native'] = {'argv': argv, 'environment': frozen['env'], 'timeout_s': frozen['timeout_s'],
                                'fixture_sha256': plan['fixture']['sha256'], 'proof_sha256': plan['proof']['sha256']}
            verify_inputs()
            quiet_window()
            replay_log = out / 'replay.log'
            code = run_native(argv, replay_log, ambient, frozen['env'], frozen['timeout_s'])
            result['native']['exit'] = code
            quiet_window()
            verify_inputs()
            classification = check['classify'](replay_log.read_bytes(), code, plan)
        result.update(status=classification['status'], classification=classification,
                      recorded_status_matches=classification['status'] == recorded['status'],
                      recorded_counts_match=classification['record'] == recorded['record'])
    except (OSError, ValueError, TypeError, KeyError, IndexError, struct.error,
            subprocess.SubprocessError, KeyboardInterrupt) as error:
        result['error'] = str(error) or 'Interrupted'
    with (out / 'terminal.json').open('x') as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, sort_keys=True))
    return 2 if result['status'] == 'incomplete' else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path, help='Git checkout containing measured #105 and its history')
    parser.add_argument('--godot', type=Path, help='Exact pinned Linux Godot executable')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--verify-only', action='store_true', help='Verify bytes offline without Godot or output writes')
    mode.add_argument('--out', type=Path, help='Run one fresh exact replay and keep evidence at this unused path')
    args = parser.parse_args()
    try:
        engine = args.godot.resolve() if args.godot else None
        need(args.verify_only or engine is not None, 'Supply the exact pinned Godot executable with --godot')
        repo = args.repo.resolve()
        plan, check, recorded = verify(repo, engine)
        if args.verify_only:
            print(json.dumps({'status': 'verified', 'revision': REVISION, 'classification': recorded}, sort_keys=True))
            return 0
        return replay_once(repo, args.out.resolve(), engine, plan, check, recorded)
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, struct.error,
            subprocess.SubprocessError) as error:
        parser.exit(2, f'Verification or replay incomplete: {error}\n')


if __name__ == '__main__':
    raise SystemExit(main())
