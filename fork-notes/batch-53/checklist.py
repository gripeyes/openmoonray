#!/usr/bin/env python3
"""Regenerate the native source-gate checklist. Run with --check to verify it.

OPEN covers native limits on valid CPU scenes. SAFETY is reserved for hardware,
real memory/addressing constraints, invalid CPU data, failure and cancellation.
Forwarding rows show where already detected problems leave the compiler.
Family rows identify known members of a dynamic rejection in its own group.

This scanner targets the local C++ sources below. It inventories refusal calls,
refusal-helper calls and error returns, with a small explicit inventory of
upstream Metal eligibility and unlabelled failure predicates. It ignores C++
comments when scanning and leaves string literals intact in the TSV.
"""

import argparse
import bisect
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
RENDERING = Path('moonray/moonray/lib/rendering')
SCENE = RENDERING / 'rndr/native/NativeScene.cc'
FILTERS = RENDERING / 'rndr/native/NativeFilters.cc'
METAL = RENDERING / 'rt/gpu/metal/MetalGPUAccelerator.mm'
OUTPUT = Path(__file__).with_name('checklist.tsv')
BASELINE = '4625c52e68049523c00453dfb9a13b3f842bb32a'
GROUPS = {
    1: 'volume/VDB', 2: 'curves/hair', 3: 'glitter/toon', 4: 'combinations',
    5: 'maps/geometry/lights', 6: 'outputs',
}
TOKEN = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|'
                   r'[A-Za-z_]\w*|&&|\|\||->|::|\S')
CALLS = {'refuse', 'requireOff', 'requireUnbound', 'unsupported', 'fail'}
REFUSAL_DEFINITIONS = {'requireOff', 'requireUnbound'}


class Source:
    def __init__(self, path, revision):
        self.path = path
        if revision is None:
            self.text = (ROOT / path).read_text()
        else:
            repo = ROOT / 'moonray/moonray'
            relative = path.relative_to('moonray/moonray')
            self.text = subprocess.check_output(
                ['git', '-C', str(repo), 'show', f'{revision}:{relative}'], text=True,
            )
        self.tokens = [token for token in TOKEN.finditer(self.text)
                       if not token.group().startswith(('//', '/*'))]
        self.words = [token.group() for token in self.tokens]
        self.positions = [token.start() for token in self.tokens]
        self.newlines = [match.start() for match in re.finditer('\n', self.text)]
        self.functions = [(match.start(), match[1]) for match in re.finditer(
            r'(?m)^((?:NativeScene|NativeFilters|MetalGPUAccelerator)::\w+|addFilmResponse|refineFilmInterval)\(',
            self.text)]
        stack = []
        self.close = {}
        for i, word in enumerate(self.words):
            if word in ('(', '[', '{'):
                stack.append(i)
            elif word in (')', ']', '}'):
                start = stack.pop()
                if '([{'.index(self.words[start]) != ')]}'.index(word):
                    raise ValueError(f'{path}: delimiter mismatch on line {self.line(i)}')
                self.close[start] = i
        if stack:
            raise ValueError(f'{path}: unclosed delimiters')
        self.guards = []
        for i, word in enumerate(self.words):
            if word == 'if' and self.words[i + 1] == '(':
                condition_end = self.close[i + 1]
                first = condition_end + 1
                last = self.statement_end(first)
                guard = self.code(i + 2, condition_end - 1)
                self.guards.append((first, last, guard))
                if self.words[last + 1] == 'else':
                    first = last + 2
                    last = self.statement_end(first)
                    self.guards.append((first, last, f'!({guard})'))

    def statement_end(self, i):
        if self.words[i] == '{':
            return self.close[i]
        while self.words[i] != ';':
            i = self.close.get(i, i) + 1
        return i

    def line(self, i):
        return bisect.bisect_left(self.newlines, self.positions[i]) + 1

    def code(self, start, end):
        if end < start:
            return ''
        parts = []
        for i in range(start, end + 1):
            if i > start and self.tokens[i - 1].end() != self.positions[i]:
                parts.append(' ')
            parts.append(self.words[i])
        return ''.join(parts)

    def find(self, snippet):
        position = self.text.index(snippet)
        if self.text.count(snippet) != 1:
            raise ValueError(f'Ambiguous source anchor: {snippet}')
        return bisect.bisect_left(self.positions, position)

    def context(self, i):
        return next((name for position, name in reversed(self.functions)
                     if position < self.positions[i]), 'MaterialReader')

    def guard(self, i):
        conditions = [test for start, end, test in self.guards if start <= i <= end]
        if self.words[i - 2:i] == ['default', ':'] or self.words[i - 3:i] == ['default', ':', 'return']:
            conditions.append('default case')
        return ' && '.join(f'({test})' for test in conditions)


def make_row(source, i, expression, reason, *, kind='gate', group=None, safety='', guard=None):
    context = source.context(i)
    if guard is None:
        guard = source.guard(i)
    if group is None:
        group = category(context, reason)
    name = context.split('::')[-1]
    description = re.sub(r'[^a-z0-9]+', '-', reason.lower()).strip('-')[:43].rstrip('-')
    identity = '\0'.join((source.path.name, context, expression, reason, kind, guard))
    digest = hashlib.sha256(identity.encode()).hexdigest()[:10]
    return (f'{name}.{description}.{digest}', group, GROUPS[group], 'SAFETY' if safety else 'OPEN',
            kind, str(source.path), source.line(i), context, guard, expression, reason, safety)


def category(context, reason):
    if reason in ('volumes', 'VDB', 'volume surface') or reason.startswith(('unsupported VDB filter', 'VDB filter')):
        return 1
    if reason == 'curves':
        return 2
    if reason == 'glitter':
        return 3
    if context.endswith(('::addPhysicalLayers', '::addBlend', '::addMaterial')):
        return 4
    if context.endswith(('::addLayers', '::addLightPaths', '::update')) or reason in (
        'render outputs of too many different values', 'time-varying integer attributes or Cryptomatte IDs',
    ):
        return 6
    return 5


# Document actual hardware, memory/addressing and invalid-input safeguards.
# Native software budgets and predicates that also reject valid CPU cases stay
# OPEN. A separately identifiable invalid-input component can have its own row.
SAFETY = {
    'nonfinite repeat or wave values': 'Invalid numeric map coordinates.',
    'invalid ramp points': 'Invalid ramp control points.',
    'non-finite controls': 'Invalid numeric map controls.',
    'nonfinite ProjectTriplanarMap_v2 settings': 'Invalid numeric projection controls.',
    'a nonfinite ProjectTriplanarMap_v2 face transform': 'Invalid numeric face transform.',
    'missing DWA blend background': 'Required material input is missing.',
    'DwaSwitchMaterial choice outside 0 to 63': 'CPU DwaSwitchMaterial accepts indices from 0 to 63.',
    'nonpositive spectral refractive index': 'Nonphysical spectral eta.',
    'invalid iridescence ramp size': 'Invalid ramp extent for packed storage.',
    'invalid iridescence ramp': 'Invalid ramp control points.',
    'mesh emitter without finite area': 'Emitter has no valid sampling distribution.',
    'invalid subsurface trace set': 'Expected an authored TraceSet object.',
    'invalid aperture density': 'Aperture image has no valid sampling distribution.',
    'motion vectors with a zero shutter interval': 'Zero shutter duration in motion-vector normalization.',
    'non-positive resolution scale': 'Invalid resolution scale.',
    'invalid autobump vertex storage': 'Empty/invalid storage or 32-bit storage index overflow.',
    'more than a billion triangles': '32-bit corner index overflow.',
    'render outputs of too many different values': '32-bit attribute storage index overflow.',
    'an invalid intensity filter path selection': 'Invalid light path selection enum.',
}


def scene_rows(source):
    require_dial = 'requireUnbound(dialName)'
    for i, word in enumerate(source.words[:-1]):
        if word not in CALLS or source.words[i + 1] != '(':
            continue
        if word in REFUSAL_DEFINITIONS and source.words[i - 1] == 'void':
            continue
        end = source.close[i + 1]
        argument = source.code(i + 2, end - 1)
        expression = source.code(i, end)
        context = source.context(i)
        kind = 'gate'
        guard = None
        group = None
        if word == 'requireOff':
            attribute, label = re.fullmatch(r'("[^"]+"),\s*("[^"]+")', argument).groups()
            reason = label.strip('"')
            expression = f'{expression} → nonzero/nonempty {attribute}'
        elif word == 'requireUnbound':
            reason = f'a map on {argument.strip(chr(34))}'
            expression = f'{expression} → binding({argument})'
        else:
            reason = argument.strip('"') if re.fullmatch(r'"[^"]+"', argument) else argument
        if word == 'refuse' and argument in ('what', 'std::string("a map on ") + name',
                                             'std::string("RampMap with ") + what',
                                             'std::string("NoiseMap_v2 with ") + what', 'reason'):
            kind = 'helper'
        if argument == 'problem':
            kind = 'forwarding'
        if 'VDB' in reason:
            group = 1
        if argument == 'type':
            noun = {'NativeScene::addMapInstruction': 'map', 'NativeScene::addTexture': 'texture',
                    'NativeScene::addMaterial': 'material', 'NativeScene::addLight': 'light'}[context]
            reason = f'unsupported {noun} class'
        if word == 'unsupported':
            family = 'NoiseMap_v2' if 'NoiseMap_v2' in source.guard(i) else 'RampMap'
            expression += f' → {family} with {reason}'
        if source.code(i, end) == require_dial:
            guard = '!(!map || dial == 0.f)'
        yield make_row(source, i, expression, reason, kind=kind, group=group,
                       safety=SAFETY.get(reason, ''), guard=guard)

    for match in re.finditer(r'normalMap\([^;]*?, "([a-z_]+)", "([a-z_]+)",', source.text):
        i = bisect.bisect_left(source.positions, match.start())
        map_name, dial_name = match.groups()
        yield make_row(source, i, f'requireUnbound("{dial_name}")', f'a map on {dial_name}',
                       kind='indirect', group=4,
                       guard=f'{source.guard(i)} && source object "{map_name}" exists and dial != 0.f')
    for anchor, helper in (('for (const char* name : { "mip_bias"', 'requireUnbound'),
                           ('for (const char* name : {"translation"', 'unsupported')):
        start = source.find(anchor)
        end = source.close[start + 1]
        guard = source.guard(start)
        for attribute in re.findall(r'"([^"]+)"', source.code(start, end)):
            yield make_row(source, start, f'{helper}("{attribute}")', f'a map on {attribute}',
                           kind='indirect', group=5, guard=guard + f' && binding("{attribute}")')
    for attribute in ('diffuse_lightset', 'specular_lightset'):
        i = source.find(f'lightSetOffset(read, "{attribute}")')
        yield make_row(source, i, f'lightSetOffset(read, "{attribute}")', f'an invalid {attribute}',
                       kind='indirect', group=5, guard=f'authored {attribute} fails asA<rdl2::LightSet>()',
                       safety='Only valid LightSet objects can be compiled into light lists.')

    for snippet, expression, reason, group, safety in SCENE_EXTRA:
        i = source.find(snippet)
        yield make_row(source, i, expression, reason, kind='indirect', group=group, safety=safety)

    volume = 'if (layer.lookupVolumeShader(id)) refuse("volumes");'
    if volume in source.text:
        i = source.find(volume) + 10
        for reason in (
            'homogeneous volume absorption', 'homogeneous volume emission', 'homogeneous volume shadows',
            'volume scattering', 'overlapping media', 'heterogeneous media',
        ):
            yield make_row(source, i, 'refuse("volumes")', reason, kind='family', group=1,
                           guard='layer.lookupVolumeShader(id)')

    i = source.find('} else {\n        refuse(type);\n        return -1;') + 3
    for group, names in (
        (2, 'HairMaterial_v3 HairDiffuseMaterial HairColorCorrectMaterial HairLayerMaterial'.split()),
        (3, 'DwaToonMaterial HairToonMaterial'.split()),
    ):
        for name in names:
            yield make_row(source, i, 'refuse(type)', name, kind='family', group=group,
                           guard=f'type == "{name}"')
    i = source.find('refuse(type);\n            return -1;')
    for group, names in ((2, ('HairColumnMap', 'HairMap', 'HairColorPresetsMap')), (3, ('ToonMap',))):
        for name in names:
            yield make_row(source, i, 'refuse(type)', name, kind='family', group=group,
                           guard=f'type == "{name}"')
    i = source.find('if (fs.mDisplayFilterCount) refuse')
    yield make_row(source, i, 'refuse("display filters")', 'ToonDisplayFilter', kind='family',
                   group=3, guard='fs.mDisplayFilterCount includes ToonDisplayFilter')


SCENE_EXTRA = (
    ('if (!(v % runLength) && cancelled()) return false;', 'return false', 'bake cancelled during autobump', 5,
     'Stop a cancelled bake.'),
    ('if (cancelled()) stopped = true;', 'stopped = true → return !stopped', 'bake cancelled during attribute sampling', 5,
     'Stop a cancelled bake.'),
    ('if (!mObstacles.empty()) return false;', 'return false', 'bake propagates existing obstacles', 5, ''),
    ('return mObstacles.empty();', 'return mObstacles.empty()', 'update propagates existing obstacles', 6, ''),
    ('if (failed.load()) return -1;', 'return -1', 'film atlas refinement failed', 4,
     ''),
    ('!refineFilmInterval(atlas, sample, matrix, start, a, mid, middle, left, depth + 1)) return false;', 'return false', 'film interval refinement budget', 4,
     ''),
    ('(size += bins[i].size()) > kFilmCacheFloats)', 'failed.store(true)', 'film atlas total size budget', 4,
     ''),
    ('if (sx <= 0.f || sy <= 0.f || length(z) <= 0.f) return;', 'return', 'degenerate light transform skipped', 5,
     'Rejects nonpositive basis lengths.'),
    ('if (l.halfWidth <= 0.f || l.halfHeight <= 0.f) return;', 'return', 'degenerate light extent skipped', 5,
     'Rejects nonpositive light area.'),
)

METAL_EXTRA = (
    ('return !prim->mVolume && prim->mUserData && prim->mGeomID != ~0u;', 'prim->mVolume', 'volume surface', 1, ''),
    ('return !prim->mVolume && prim->mUserData && prim->mGeomID != ~0u;',
     '!prim->mUserData || prim->mGeomID == ~0u', 'missing surface hit metadata', 5,
     'GPU traversal requires valid Embree user data and geometry IDs.'),
    ('if (group->mHasVdb || !group->mRoundCurves.empty()', 'group->mHasVdb', 'VDB', 1, ''),
    ('if (group->mHasVdb || !group->mRoundCurves.empty()',
     '!group->mRoundCurves.empty() || !group->mRoundCurvesMB.empty()', 'curves', 2, ''),
    ('if (!supportsRegularSurface(prim) ||',
     '!(dynamic_cast<const MetalGPUPoints*>(prim) || dynamic_cast<const MetalGPUSphere*>(prim) || '
     'dynamic_cast<const MetalGPUBox*>(prim))', 'procedural primitive outside points, spheres and boxes', 5, ''),
    ('if (!inst->mInstance->mEmbreeUserData || inst->mInstance->mEmbreeGeomID == ~0u)',
     '!inst->mInstance->mEmbreeUserData || inst->mInstance->mEmbreeGeomID == ~0u', 'missing instance hit metadata', 5,
     'GPU traversal requires valid Embree instance user data and IDs.'),
    ('if (start.l[r][c] != end.l[r][c]) return false;', 'start.l[r][c] != end.l[r][c]',
     'nontranslation instance motion', 5, ''),
    ('mSupportsRegular = warningMsgs.empty()', '!warningMsgs.empty()', 'GPU BVH build warnings', 5, ''),
    ('if (!inserted) return it->second;', '!inserted → return it->second', 'instance depth cache or recursion sentinel',
     5, 'An unfinished revisit reports the over-depth sentinel.'),
    ('mSupportsRegular = mSupportsRegular && instanceDepth(',
     'instanceDepth(instanceDepth, mRootGroup) > kMaxSceneInstanceDepth', 'Metal instance depth', 5,
     'Fixed Metal intersection level count minus two reserved levels (MetalGPUParams.h).'),
)


def return_rows(source):
    for i, word in enumerate(source.words[:-1]):
        if word != 'return':
            continue
        context = source.context(i)
        if source.path == METAL and context != 'MetalGPUAccelerator::findNativeObstacle':
            continue
        end = source.statement_end(i)
        value = source.code(i + 1, end - 1)
        if value in ('""', '{}', 'first') or not (value.startswith('"') or value in (
            'problem', 'obstacle', 'filter->getRdlLightFilter()->getSceneClass().getName()',
        )):
            continue
        kind = 'forwarding' if value in ('problem', 'obstacle') else 'gate'
        reason = value.strip('"') if value.startswith('"') else value
        if value.startswith('filter->'):
            reason = 'unsupported light filter class'
        yield make_row(source, i, f'return {value}', reason, kind=kind, safety=SAFETY.get(reason, ''))
    if source.path == FILTERS and 'dynamic_cast<const pbr::VdbLightFilter*>' not in source.text:
        i = source.find('return filter->getRdlLightFilter()->getSceneClass().getName();')
        yield make_row(source, i, 'return filter->getRdlLightFilter()->getSceneClass().getName()',
                       'VdbLightFilter', kind='family', group=1,
                       guard='filter->getRdlLightFilter()->getSceneClass().getName() == "VdbLightFilter"')
    if source.path == METAL:
        for snippet, guard, reason, group, safety in METAL_EXTRA:
            i = source.find(snippet)
            yield make_row(source, i, guard, reason, kind='indirect', group=group, safety=safety, guard='')


def source_rows(revision):
    rows = list(scene_rows(Source(SCENE, revision)))
    rows.extend(return_rows(Source(FILTERS, revision)))
    rows.extend(return_rows(Source(METAL, revision)))
    ids = {row[0] for row in rows}
    if len(ids) != len(rows):
        raise ValueError('Gate IDs are not unique')
    return rows


def render(rows):
    output = io.StringIO(newline='')
    writer = csv.writer(output, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE, quotechar=None)
    writer.writerow(('id', 'group', 'group_name', 'state', 'kind', 'source', 'line', 'function',
                     'condition', 'expression', 'reason', 'safety_basis'))
    for row in sorted(rows, key=lambda row: (row[1], row[5], row[6], row[0])):
        writer.writerow(str(field).strip() or '-' for field in row)
    return output.getvalue()


def read_closures(path):
    with path.open(newline='') as stream:
        records = csv.DictReader(stream, delimiter='\t', quoting=csv.QUOTE_NONE, quotechar=None)
        required = {'gate_id', 'verdict', 'evidence'}
        if not required.issubset(records.fieldnames or []):
            raise ValueError(f'{path} requires gate_id, verdict and evidence columns')
        closed = {}
        for record in records:
            if record['verdict'] != 'CLOSED':
                continue
            gate_id = record['gate_id']
            evidence = record['evidence'].strip()
            if gate_id in closed or evidence in ('', '-'):
                raise ValueError(f'{path}: duplicate closure or missing evidence for {gate_id}')
            closed[gate_id] = evidence
    return closed


def working_rows(closed):
    # The VDB branch changed the enclosing else-if chain of these five returns.
    # Retain their Batch 52 IDs so evidence continues to refer to the same gates.
    aliases = {
        'add.cookie-image-storage-budget.5851a70d68': 'add.cookie-image-storage-budget.dea4539e77',
        'add.more-than-128-nested-filter-groups.a0d0ddbe98': 'add.more-than-128-nested-filter-groups.32e5e873ec',
        'add.too-many-live-light-filter-results.6b6eafd117': 'add.too-many-live-light-filter-results.f663b53097',
        'add.problem.e856f532f5': 'add.problem.91ecbb9d35',
        'add.unsupported-light-filter-class.38686ead70': 'add.unsupported-light-filter-class.73a4abd798',
    }
    rows = [(aliases.get(row[0], row[0]), *row[1:]) for row in source_rows('mac-houdini22')]
    live = {row[0] for row in rows}
    if len(live) != len(rows):
        raise ValueError('Historical gate aliases collide')
    previous = {row[0]: row for row in source_rows(BASELINE)}
    for gate_id in closed:
        row = previous.get(gate_id)
        if gate_id in live or row is None or row[3] != 'OPEN':
            raise ValueError(f'Closure requires a retired, previously OPEN gate: {gate_id}')
        rows.append((*row[:3], 'CLOSED', *row[4:]))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail if checklist.tsv needs regeneration')
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--revision', help='inventory this revision alone (e.g. 4625c52 for the original baseline)')
    source.add_argument('--worktree', action='store_true', help='inventory current MoonRay files')
    parser.add_argument('--output', type=Path, default=OUTPUT, help='destination TSV')
    parser.add_argument('--closures', type=Path, help='report verified gate_id/verdict/evidence results')
    args = parser.parse_args()
    if args.worktree or args.revision:
        rows = source_rows(args.revision)
    else:
        rows = working_rows(read_closures(args.closures or OUTPUT.with_name('results.tsv')))
    if args.closures:
        known = {row[0] for row in rows if row[3] in ('OPEN', 'CLOSED')}
        for gate_id, evidence in read_closures(args.closures).items():
            if gate_id not in known:
                raise ValueError(f'Unknown closure: {gate_id}')
            print(f'{gate_id}\t{evidence}')
        if not args.check:
            return
    generated = render(rows)
    if args.check:
        if generated != args.output.read_text():
            parser.exit(1, 'checklist.tsv differs from the native source inventory\n')
    else:
        args.output.write_text(generated)


if __name__ == '__main__':
    main()
