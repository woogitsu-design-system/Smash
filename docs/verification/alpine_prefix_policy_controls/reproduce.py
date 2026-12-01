#!/usr/bin/env python3
"""Verify the frozen #104 archive or reproduce its four arms in a fresh Linux project."""

import argparse
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import runpy
import shutil
import struct
import subprocess
from types import SimpleNamespace

ARCHIVE = Path(__file__).resolve().parent
ORIGINAL_RUN = Path('/workspace/work/104-prefix-control-runner/run-1')
REVISION = 'c3d9146c291d50b47469e59a3337dbc3e67922e2'
TREE = '3612ca689abe44d5e64e869c3af4db822b40b950'
BASE = '09251c97e460b628bf496e9bd3554da9d423f709'
BASE_TREE = 'ecdc85c0b8821e78ad64fa31f19fc804f978f92f'
PAST = 'docs/verification/alpine_prefix_policy_ablation'
PORTABLE_SHA = '4f91cf1f02b24deaae4d5911e772448246c29e16e8793d890ee67104fc9cf9da'
FREEZE = '20aac12ded5b28dd9b6f007240068b63e9d4661f742605b74e4fc4664de000ce'
LAUNCHER = '67891282362fe03f0b348c8326ec28072d489e201024cf85a635a1a972f0a6c2'
MEASURED = {
    'run/preflight.json': '4c2f839472484f9566e3221d880de275dca4094004b8be87d3ec2224842e092c',
    'run/terminal.json': '1c551f2a0783a32561ce1fa02071d0ee6e650049ed1977e36dd36eafbe55fc72',
    'audit.stdout.json': 'a81320092b2fe3e8ef6de653867f97b5d27377af2088b36d491ab29fa54cb2a5',
}
ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError,
          StopIteration, struct.error, subprocess.SubprocessError, KeyboardInterrupt)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def pinned(path, expected):
    need(path.is_file() and not path.is_symlink(), f'Pinned regular file is missing: {path}')
    with path.open('rb') as stream:
        actual = file_digest(stream, 'sha256').hexdigest()
    need(actual == expected, f'Pinned file differs: {path}')
    return path


def git(repo, *args):
    return subprocess.check_output(['git', '--no-optional-locks', '-C', str(repo), *args])


def blob(repo, path, revision=BASE):
    return git(repo, 'show', f'{revision}:{path}')


def pins(path):
    for line in path.read_text().splitlines():
        yield line.split(maxsplit=1)


def load_shared(repo):
    prior = f'{PAST}/reproduce.py'
    raw = blob(repo, prior)
    need(digest(raw) == PORTABLE_SHA, 'Shared #102 reproducer bytes differ')
    namespace = {'__name__': 'pinned_102_reproducer', '__file__': str(ARCHIVE / 'reproduce.py')}
    # Load verified tracked code in memory so an offline audit creates no files.
    exec(compile(raw, prior, 'exec'), namespace)
    namespace.update(ARCHIVE=ARCHIVE, ORIGINAL_RUN=ORIGINAL_RUN, REVISION=REVISION, TREE=TREE)
    return namespace


def source_identity(repo, plan, pre):
    source = plan['source']
    canonical = source['canonical_101_runtime_revision']
    need(git(repo, 'rev-parse', f'{REVISION}^{{tree}}').decode().strip() == TREE
         and source['merged_base_at_freeze'] == BASE
         and git(repo, 'rev-parse', f'{BASE}^{{tree}}').decode().strip() == source['merged_base_tree'] == BASE_TREE
         and git(repo, 'rev-parse', f'{canonical}^{{tree}}').decode().strip() ==
             source['canonical_101_runtime_tree'] == source['reviewed_candidate_tree'],
         'Recorded Git tree differs')
    git(repo, 'merge-base', '--is-ancestor', canonical, BASE)
    git(repo, 'merge-base', '--is-ancestor', BASE, REVISION)
    changes = sorted(git(repo, 'diff', '--name-only', BASE, REVISION, '--', '.', ':!docs').decode().splitlines())
    need(changes == pre['allowed_non_docs_changes'] and set(changes) <= set(source['launch_allowed_non_docs_paths'])
         and not git(repo, 'diff', '--name-only', canonical, BASE, '--', '.', ':!docs')
         and not git(repo, 'diff', '--name-only', canonical, REVISION, '--', *source['protect'], *pre['source_sha256']),
         'Unexpected source changes between measured trees')
    for name, expected in pre['source_sha256'].items():
        need(digest(blob(repo, name, REVISION)) == expected, f'Measured source differs: {name}')


def verify_launcher(repo, plan, pre, launch, inputs):
    originals = {'run-controls.py', 'check_run.py', 'freeze.sha256'}
    drivers = set(plan['driver_files'])
    reused = {'run-ablation.py', 'run-stock.py', 'run-full.py'} | drivers
    launcher = pinned(launch / 'launcher.sha256', LAUNCHER)
    seen = set()
    native = {}
    expected_map = []
    for expected, old_path in pins(launcher):
        name = Path(old_path).name
        need(name not in seen and name in originals | reused, f'Unknown launcher dependency: {name}')
        seen.add(name)
        if name in originals:
            mapped = pinned((inputs if name == 'freeze.sha256' else launch) / name, expected)
            locator = {'location': 'archive-relative', 'path': mapped.relative_to(ARCHIVE).as_posix()}
        else:
            path = f'{PAST}/launch/{name}'
            locator = {'location': 'git', 'revision': BASE, 'path': path}
            raw = blob(repo, path)
            need(digest(raw) == expected, f'Archived launcher dependency differs: {name}')
            if name in drivers:
                spec = plan['driver_files'][name]
                need(spec['path'] == path and spec['revision'] == BASE and spec['sha256'] == expected
                     and pre['driver_files'][name]['sha256'] == expected
                     and pre['driver_files'][name]['resource'] == spec['resource'], f'Overlay identity differs: {name}')
                native[launch / name] = raw
        expected_map.append({'frozen_path': old_path, 'sha256': expected, 'resolved': locator})
    remap = json.loads((launch / 'reference-map.json').read_bytes())
    need(seen == originals | reused and remap == {'schema': 1, 'references': expected_map},
         'Launcher manifest membership or reference map differs')
    return native


def verify_archive(repo, engine):
    inputs, launch = ARCHIVE / 'inputs', ARCHIVE / 'launch'
    for name, expected in MEASURED.items():
        pinned(ARCHIVE / name, expected)
    for expected, name in pins(pinned(inputs / 'freeze.sha256', FREEZE)):
        pinned(inputs / name, expected)
    audit = runpy.run_path(str(pinned(launch / 'check_run.py',
                                     'eb9a013aebb9472a876377564931f6730c96f91f7fa76a1930d0d1f6058ae1df')))
    read = audit['read']
    plan = read(inputs / 'plan.json')
    references = sorted(audit['refs'](plan), key=lambda ref: ref['path'])
    remap = read(inputs / 'reference-map.json')
    need(len(references) == 46 and remap == {'schema': 1, 'anchor_revision': BASE, 'anchor_tree': BASE_TREE,
                                             'references': references}, 'Frozen reference map differs')
    run = ARCHIVE / 'run'
    pre = read(run / 'preflight.json')
    audit['fields'](pre, {'revision': REVISION, 'tree': TREE, 'freeze_sha256': FREEZE, 'merged_base_at_freeze': BASE,
                          'plan_sha256': digest((inputs / 'plan.json').read_bytes()),
                          'launcher_manifest_sha256': LAUNCHER, 'source_sha256':
                              {ref['path']: ref['sha256'] for ref in plan['source']['anchor_blobs']},
                          'order': list(audit['ORDER']), 'command_templates': plan['command_templates'],
                          'engine_version': plan['engine']['version'], 'engine_sha256': plan['engine']['sha256'],
                          'common': plan['common'], 'replay': plan['replay'], 'frozen_evidence_files': 46},
                    'portable preflight')
    source_identity(repo, plan, pre)
    native = verify_launcher(repo, plan, pre, launch, inputs)
    if engine is not None:
        need(os.access(engine, os.X_OK), 'Pinned Linux Godot executable is not accessible')
        pinned(engine, plan['engine']['sha256'])

    shared = load_shared(repo)
    original_restore = audit['restore_arm']
    # Preserve the archived checker. Replace only the host-specific locators.
    audit['audit'].__globals__.update(WORK=ARCHIVE, PLAN=inputs, REPO=repo,
        preflight_receipt=lambda observed, *_: need(observed == pre, 'Preflight changed during readback'),
        restore_arm=lambda folder, _run, *args: original_restore(folder, ORIGINAL_RUN, *args),
        full_receipt=lambda *args: shared['portable_receipt'](audit, *args))
    observed = audit['audit'](run)
    need(observed == read(ARCHIVE / 'audit.stdout.json'), 'Archived independent observations differ')
    _, cases = audit['load_plan']()

    def pin_with_git(path, expected):
        if path not in native:
            return pinned(path, expected)
        raw = native[path]
        need(digest(raw) == expected, f'Pinned Git overlay differs: {path.name}')
        return SimpleNamespace(read_bytes=lambda: raw)

    # The shared runner writes overlay bytes into its temporary project as needed.
    shared['pinned'] = pin_with_git
    return shared, plan, pre, cases, audit, observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path, help='Git checkout containing the recorded commit')
    parser.add_argument('--out', type=Path, help='A new output directory outside the checkout')
    parser.add_argument('--godot', type=Path, help='Exact pinned Linux Godot executable')
    parser.add_argument('--verify-only', action='store_true', help='Verify bytes offline without Godot or output writes')
    args = parser.parse_args()
    try:
        repo = args.repo.resolve()
        engine = args.godot
        if not args.verify_only:
            need(args.out is not None, 'Set --out to a fresh directory')
            engine = engine or shutil.which('godot')
            need(engine is not None, 'Specify the pinned Godot executable with --godot')
        engine = Path(engine).resolve() if engine is not None else None
        shared, plan, pre, cases, audit, observed = verify_archive(repo, engine)
        if args.verify_only:
            print(json.dumps({'status': 'verified', 'revision': REVISION, 'pairs': observed['pairs'],
                              'native_status': observed['status'], 'artifact_count': observed['artifact_count'],
                              'reference_count': pre['frozen_evidence_files']}, sort_keys=True))
            return 0
        return shared['reproduce'](repo, args.out.resolve(), engine, plan, pre, cases, audit, observed)
    except ERRORS as error:
        parser.exit(2, f'Reproduction incomplete: {str(error) or "Interrupted"}\n')


if __name__ == '__main__':
    raise SystemExit(main())
