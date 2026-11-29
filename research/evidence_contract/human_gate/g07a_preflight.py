"""Read-only G07A/1. All inputs are in-memory synthetic fixtures; no reader entry point."""
from io import BytesIO

import numpy as np
from PIL import Image

from ..reviewer_tools.strict import digest, exact, need, sha_bytes, sha_value
from ..source_graph import pixel_sha256
from .integration37 import bind_case
from .integration37_fixture import fixture_only

SIDES = ('before', 'after')
READER = ('name', 'version', 'checkpoint', 'preprocessing', 'config', 'runtime')
CACHE = 'EXISTING_CACHE'
NEW = 'SYNTHETIC_AUTHORIZED_NEW_OUTPUT'


def frame_errors(binding, raw):
    if not isinstance(raw, bytes) or sha_bytes(raw) != binding['file']:
        return ['INPUT_BYTE_MISMATCH']
    try:
        with Image.open(BytesIO(raw)) as im:
            if im.format != 'PNG' or im.mode != 'RGB' or im.width * im.height > 1000000:
                return ['INVALID_FIXTURE_RASTER']
            pixel = pixel_sha256(np.asarray(im))
    except (OSError, ValueError, Image.DecompressionBombError):
        return ['INVALID_FIXTURE_RASTER']
    return [] if pixel == binding['pixel'] else ['INPUT_PIXEL_MISMATCH']


def inspect_side(item, side, reader, frames, outputs, index, gates):
    cid = item['candidate_id']
    binding = item['full'][side]
    errors = frame_errors(binding, frames.get((cid, side)))
    key = digest(dict(input=binding, reader=reader))
    record = outputs.get((cid, side))
    if record is None:
        return key, None, errors + ['OUTPUT_MISSING']
    exact(record, ('input', 'reader', 'payload', 'origin'))
    if record['input'] != binding:
        errors.append('OUTPUT_INPUT_MISMATCH')
    exact(record['reader'], READER)
    for field in READER:
        if reader[field] != record['reader'][field]:
            errors.append('READER_' + field.upper() + '_MISMATCH')
    origin = record['origin']
    if origin not in (CACHE, NEW):
        errors.append('INVALID_OUTPUT_ORIGIN')
    elif origin == NEW and not all(gates):
        errors.append('NEW_OUTPUT_WITHOUT_FIXTURE_GATES')
    witness = index.get(key)
    if witness is None:
        errors.append('OUTPUT_INDEX_MISSING')
    elif (not isinstance(record['payload'], bytes) or
          witness != dict(origin=origin, output_sha256=sha_bytes(record['payload']))):
        errors.append('OUTPUT_INDEX_MISMATCH')
    return key, origin, errors


def preflight(manifest, expected_digest, frames, outputs, *, operation='PREFLIGHT'):
    """Caller supplies an independent fixture seal, never an authorization credential.

    Frames and outputs are keyed by (candidate_id, side). The sealed output index
    binds opaque historical payloads to exact inputs and reader fingerprints.
    """
    result = dict(schema='g07a-preflight/1', status='BLOCKED', execution_permitted=False,
                  blockers=[], execution_blockers=['READ_ONLY'], rows=[], verified_unique_outputs=0)
    try:
        need(operation == 'PREFLIGHT', 'EXECUTION_OPERATION_FORBIDDEN')
        need(digest(manifest) == expected_digest, 'MANIFEST_DIGEST_MISMATCH')
        exact(manifest, ('schema', 'scope', 'cases', 'reader', 'index', 'authorization', 'scientific_go'))
        need(manifest['schema'] == 'g07a-manifest/1' and manifest['scope'] == 'SYNTHETIC_ONLY',
             'UNSUPPORTED_SCOPE')
        reader = manifest['reader']
        exact(reader, READER)
        for field in ('name', 'version'):
            need(isinstance(reader[field], str) and reader[field].strip(), 'INVALID_READER_' + field.upper())
        for field in READER[2:]:
            sha_value(reader[field])
        gates = (manifest['authorization'], manifest['scientific_go'])
        need(all(type(value) is bool for value in gates), 'INVALID_FIXTURE_GATE')
        for ok, reason in zip(gates, ('AUTHORIZATION_MISSING', 'SCIENTIFIC_GO_MISSING')):
            if not ok:
                result['execution_blockers'].append(reason)
        cases = manifest['cases']
        need(isinstance(cases, list) and cases, 'EMPTY_PANEL')
        ids = [c['item']['candidate_id'] for c in cases]
        need(len(set(ids)) == len(ids), 'DUPLICATE_CANDIDATE')
        clusters = {c['item']['physical_id'] for c in cases}
        need(len(ids) == 37 and len(clusters) == 18, 'PANEL_SCOPE_MISMATCH')
        slots = {(cid, s) for cid in ids for s in SIDES}
        need(all(isinstance(m, dict) and set(m) <= slots for m in (frames, outputs)), 'UNENROLLED_SLOT')
        index = manifest['index']
        need(isinstance(index, dict), 'INVALID_OUTPUT_INDEX')
        unique = set()
        for case in cases:
            item = case['item']
            row = dict(candidate_id=item['candidate_id'], physical_id=item['physical_id'],
                       compatibility='INVALID_BINDING', eligibility='UNASSESSED', truth='NOT_SUPPLIED',
                       sides={}, verified_pair=False)
            result['rows'].append(row)
            try:
                fixture_only(item)
                exact(item['full'], SIDES)
                need(item['full']['before']['file'] != item['full']['after']['file'], 'AMBIGUOUS_FRAME_ROLES')
                for binding in item['full'].values():
                    exact(binding, ('file', 'pixel'))
                    sha_value(binding['file'])
                    sha_value(binding['pixel'])
                row['compatibility'] = bind_case(item, case['regions']).compatibility
            except (KeyError, TypeError, ValueError, IndexError, AttributeError) as exc:
                row['blocker'] = 'INVALID_CASE_BINDING: ' + str(exc)
                result['blockers'].append(row['blocker'])
                continue
            for side in SIDES:
                try:
                    key, origin, errors = inspect_side(item, side, reader, frames, outputs, index, gates)
                except (TypeError, KeyError, ValueError) as exc:
                    key, origin, errors = None, None, ['INVALID_SIDE_BINDING: ' + str(exc)]
                row['sides'][side] = dict(origin=origin, blockers=errors)
                if errors:
                    result['blockers'].extend(errors)
                else:
                    unique.add(key)
            row['verified_pair'] = all(not s['blockers'] for s in row['sides'].values())
        result.update(enrolled=len(ids), physical_ids=len({r['physical_id'] for r in result['rows']}),
                      verified_unique_outputs=len(unique))
        if not result['blockers']:
            result['status'] = 'PASS_TECHNICAL'
    except (KeyError, TypeError, ValueError, IndexError, AttributeError) as exc:
        result['blockers'].append('INVALID_PREFLIGHT: ' + str(exc))
    result['blockers'] = sorted(set(result['blockers']))
    return result
