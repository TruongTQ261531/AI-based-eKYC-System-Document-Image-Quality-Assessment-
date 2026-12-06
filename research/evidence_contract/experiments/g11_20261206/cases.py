"""Independent synthetic construction. No evaluator or annotation dependencies."""
import hashlib
import json
import random
from datetime import date, timedelta


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def digit(text):
    alphabet = '<0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    values = [max(0, alphabet.index(char) - 1) for char in text]
    return str(sum(v * w for v, w in zip(values, (7, 3, 1) * 24)) % 10)


def literal(number, birthday, personal):
    number_chunk = number + digit(number)
    birth_chunk = birthday + digit(birthday)
    expiry = '340620'
    expire_chunk = expiry + digit(expiry)
    optional = personal.ljust(14, '<')
    optional_chunk = optional + digit(optional)
    blocks = (number_chunk, birth_chunk, expire_chunk, optional_chunk)
    return [
        ('P<CANSYNTHETIC<<TEST').ljust(44, '<'),
        number_chunk + 'CAN' + birth_chunk + '<' + expire_chunk + optional_chunk + digit(''.join(blocks)),
    ]


def panel(config, split):
    spec = config[split]
    rng = random.Random(spec['seed'])
    observations, worlds = [], []
    for index in range(spec['profiles']):
        profile = f'{split}-{index:03d}'
        layout = index % 3
        number = f'X{rng.randrange(100_000_000):08d}'
        alternate = 'Y' + number[1:]
        personal = f'Q{rng.randrange(100_000_000):08d}'
        dob = date(1971, 1, 1) + timedelta(days=rng.randrange(12000))
        birthday = dob.strftime('%y%m%d')
        mrz = literal(number, birthday, personal)
        corrupt = mrz[1][:9] + str((int(mrz[1][9]) + 1) % 10) + mrz[1][10:]
        family = {
            'document_clean': ('document', number, number, alternate, mrz, number, True, True, True),
            'date_clean': ('short_dob', birthday, birthday, '500601', mrz, birthday, True, True, True),
            'date_full_century_loss': ('full_dob', dob.isoformat(), dob.isoformat(), '1950-06-01', mrz, birthday, True, True, False),
            'personal_slot': ('personal', personal, number, alternate, mrz, number, False, True, False),
            'checksum_damage': ('document', number, number, alternate, [mrz[0], corrupt], number, True, True, False),
            'agreement_mismatch': ('document', number, alternate, alternate, mrz, number, True, True, False),
            'missing_mrz': ('document', number, number, alternate, None, None, True, True, False),
            'source_unbound': ('document', number, number, alternate, mrz, number, False, True, False),
            'document_hidden_substitution': ('document', alternate, number, alternate, mrz, number, True, True, False),
            'segment_misbinding': ('document', number, number, alternate, mrz, number, True, False, False),
        }
        assert tuple(family) == tuple(config['scenarios'])
        for scenario, values in family.items():
            role, native_truth, declared, wrong, lines, visible, bound, cited, eligible = values
            source_segment = f's{layout}'
            other_segment = f's{(layout + 1) % 3}'
            segments = {source_segment: lines[1] if lines else '', other_segment: 'SYNTHETIC TEST'}
            citation = source_segment if cited else other_segment
            for mode in config['reader_modes']:
                case_id = f'{profile}/{scenario}/{mode}'
                emitted = {
                    'match_visible': declared,
                    'alternate': wrong,
                    'empty_field': '',
                    'missing_output': None,
                }[mode]
                observation = dict(
                    role=role, declared=declared, lines=lines, text_slice=visible if cited else None,
                    segments=segments, citation=citation, bound=bound, emitted=emitted,
                )
                observations.append(dict(case=case_id, observable=observation))
                worlds.append(dict(
                    case=case_id, profile=profile, layout=layout, scenario=scenario,
                    mode=mode, latent_target=native_truth, eligible=eligible,
                    fault=None if emitted is None else emitted != native_truth,
                    input_sha256=digest(observation),
                ))
    return observations, worlds
