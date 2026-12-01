#!/usr/bin/env python3
"""Run the frozen Alpine control cohort using the measured #102 launcher."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import signal
import subprocess
import sys


HERE = Path(__file__).resolve().parent
WORK = HERE.parent
REPO = WORK / 'Snack-smash'
FROZEN = WORK / '104-prefix-control-plan'
CHECKER = WORK / '104-prefix-control-audit/check_run.py'
ARCHIVED = REPO / 'docs/verification/alpine_prefix_policy_ablation/launch'
CORE = ARCHIVED / 'run-ablation.py'
STOCK = ARCHIVED / 'run-stock.py'
BASE = ARCHIVED / 'run-full.py'
ENGINE = WORK / 'toolchain/bin/Godot_v4.6-stable_linux.x86_64'
BOX = Path('/tmp/ssbox/lead')
ORDER = ((110, 9111, 'on'), (110, 9111, 'off'), (111, 9105, 'off'), (111, 9105, 'on'))
FIXTURE_SHA = {'110-9111': '0976eeea767d0844b409f4c3bc88d63618966ac63342331a5142a77ec50d8fb4',
               '111-9105': '7c248c79e33dd695b8e4cafcbd729373efa14db74a0cb348db68cdf06c378365'}
FREEZE_SHA = '20aac12ded5b28dd9b6f007240068b63e9d4661f742605b74e4fc4664de000ce'
HELPERS = {CORE: '621d5281ce5fddd62cba410d2d313041cf6b457302a09507134f34287335b2af',
           STOCK: '11c0ef8f447bcfabc8fd276f7c5882b6bbd311fe04a5910bf9673841d570267a',
           BASE: 'a30427192b7ed6c0db883b18c521693ec44ccc782df854271eb3b5d2dcce5af8'}


def load_runner():
    # Check every imported historical host helper before evaluating its Python source.
    for path, digest in HELPERS.items():
        if path.is_symlink() or sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Exact #102 host helper differs: {path.name}')
    core = runpy.run_path(str(CORE))
    stock = runpy.run_path(str(STOCK))
    base = runpy.run_path(str(BASE))
    # Archived copies reside under docs. The original code derives these paths from its location.
    core['run'].__globals__.update(HERE=HERE, ORDER=ORDER, ENGINE=ENGINE, BOX=BOX, REPO=REPO)
    stock['git'].__globals__['REPO'] = REPO
    return core, stock, base


def source_identity(git, source, revision, need):
    base = source['merged_base_at_freeze']
    runtime = source['canonical_101_runtime_revision']
    need(re.fullmatch(r'[0-9a-f]{40}', revision) and git('rev-parse', 'HEAD').decode().strip() == revision
         and not git('status', '--porcelain'), 'Use the exact clean checked-out revision')
    expected_trees = ((base, source['merged_base_tree']), (runtime, source['canonical_101_runtime_tree']))
    need(all(git('rev-parse', f'{commit}^{{tree}}').decode().strip() == tree for commit, tree in expected_trees)
         and source['canonical_101_runtime_tree'] == source['reviewed_candidate_tree'], 'Pinned source trees differ')
    git('merge-base', '--is-ancestor', runtime, base)
    git('merge-base', '--is-ancestor', base, revision)
    allowed = set(source['launch_allowed_non_docs_paths'])
    need(allowed == {'tests/gameplay/test_turntable.gd'}, 'Frozen test-only exception differs')
    changed = set(git('diff', '--name-only', base, revision, '--', '.', ':!docs').decode().splitlines())
    need(changed <= allowed and not git('diff', '--name-only', runtime, base, '--', '.', ':!docs'),
         'Launch source differs beyond reviewed documentation and test-only scope')
    return git('rev-parse', f'{revision}^{{tree}}').decode().strip(), sorted(changed)


def preflight(revision, manifest_sha, core, stock, base):
    need, sha = core['need'], core['sha']
    manifest, freeze = HERE / 'launcher.sha256', FROZEN / 'freeze.sha256'
    need(sha(manifest) == manifest_sha and sha(freeze) == FREEZE_SHA, 'Launcher manifest or scientific freeze differs')
    launcher = base['pins'](manifest, HERE, sha)
    pins = base['pins'](freeze, FROZEN, sha)
    plan_path = FROZEN / 'plan.json'
    need(set(pins) == {plan_path, FROZEN / 'method.md'}, 'Scientific freeze inventory differs')
    plan = base['decode'](plan_path.read_bytes())
    source, command_templates = plan['source'], plan['command_templates']
    cohort = plan['cohort']
    need(plan['order'] == [list(row) for row in ORDER] and cohort['eligible_slots'] == [[110, 9111], [111, 9105]]
         and cohort['paired_fixture_denominator'] == 2 and core['command_templates']() == command_templates,
         'Frozen cohort, order or command controls differ')
    cases = {core['case_key'](row['seed'], row['level']): {key: row[key] for key in ('seed', 'level', 'fixture', 'controls')}
             for row in cohort['inventory'] if row['selected']}
    need({key: row['fixture']['sha256'] for key, row in cases.items()} == FIXTURE_SHA, 'Frozen selected fixtures differ')
    drivers = {name: {'source': str(REPO / row['path']), 'sha256': row['sha256'], 'resource': row['resource']}
               for name, row in plan['driver_files'].items()}
    need(set(drivers) == set(core['DRIVERS']) and all(
        Path(row['source']) == ARCHIVED / name and row['resource'] == f'tools/verification/{name}'
        and launcher[Path(row['source'])] == row['sha256'] for name, row in drivers.items()
    ), 'Pinned common #102 overlays differ')
    need(launcher.keys() == {Path(__file__).resolve(), freeze, CHECKER, *HELPERS,
                             *(Path(row['source']) for row in drivers.values())}, 'Launcher manifest inventory differs')
    need(all(launcher[path] == digest for path, digest in HELPERS.items()), 'Historical host helper pins differ')
    git = stock['git']
    tree, changed = source_identity(git, source, revision, need)
    evidence_count = core['pinned_blobs'](plan, git)
    need(evidence_count == 46, 'Frozen evidence inventory differs')
    source_sha = {item['path']: item['sha256'] for item in source['anchor_blobs']}
    active = shutil.which('godot')
    need(active is not None and Path(active).resolve() == ENGINE and sha(ENGINE) == plan['engine']['sha256']
         and os.access(ENGINE, os.X_OK), 'Activate the pinned Godot toolchain')
    need(core['vacant'](HERE / 'run-1'), 'The single frozen series already exists')
    pre = {'revision': revision, 'tree': tree, 'reviewed_101_candidate': source['reviewed_101_candidate'],
           'canonical_101_runtime_revision': source['canonical_101_runtime_revision'],
           'canonical_101_runtime_tree': source['canonical_101_runtime_tree'],
           'merged_base_at_freeze': source['merged_base_at_freeze'], 'merged_base_tree': source['merged_base_tree'],
           'allowed_non_docs_changes': changed, 'reuse_runner_sha256': launcher[CORE],
           'protected_paths': source['protect'], 'source_sha256': source_sha,
           'launcher_manifest_sha256': manifest_sha, 'freeze_sha256': launcher[freeze], 'plan_sha256': pins[plan_path],
           'checker_sha256': launcher[CHECKER], 'scope': cases, 'command_templates': command_templates,
           'order': [core['arm_key'](*row) for row in ORDER], 'fixed_denominator': 2, 'frozen_evidence_files': evidence_count,
           'sandbox': str(BOX), 'engine': str(ENGINE), 'engine_version': plan['engine']['version'],
           'engine_sha256': plan['engine']['sha256'], 'campaign_index_sha256': source_sha['data/levels/index.json'],
           'driver_files': drivers, 'common': plan['common'], 'replay': plan['replay']}
    # Use the canonical merged #101 identity when comparing trees in a checkout with no PR object.
    runtime = pre | {'reviewed_101_candidate': pre['canonical_101_runtime_revision']}
    core['check_source'](runtime, stock, protected=True)
    return pre


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('preflight', 'run'))
    parser.add_argument('--revision', required=True)
    parser.add_argument('--manifest-sha256', required=True)
    args = parser.parse_args()
    try:
        core, stock, base = load_runner()
        if args.action == 'preflight':
            value = preflight(args.revision, args.manifest_sha256, core, stock, base)
            print(json.dumps(value, sort_keys=True), flush=True)
            return 0
        with base['lead_lock']():
            value = preflight(args.revision, args.manifest_sha256, core, stock, base)
            tools = REPO / 'tools/verification'
            sys.dont_write_bytecode = True
            sys.path.insert(0, str(tools))
            host = runpy.run_path(str(tools / 'prefix_full_solver.py'))
            staged = runpy.run_path(str(tools / 'staged_full_solver.py'))
            signal.signal(signal.SIGTERM, stock['interrupted'])
            return core['run'](value, stock, base, host, staged)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, subprocess.SubprocessError, KeyboardInterrupt) as error:
        parser.exit(2, f'Control cohort launcher: {error or "interrupted"}\n')


if __name__ == '__main__':
    raise SystemExit(main())
