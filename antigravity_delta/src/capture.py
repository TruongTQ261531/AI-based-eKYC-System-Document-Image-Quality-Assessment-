"""Replayable predicates for supplied scores and bound fields. No KIE or image classifier here."""
import re,unicodedata,datetime
def quality(short_side,brightness,p90,contrast,sharpness,scores,failed=False):
    if failed:return False
    assert len(scores)==5
    label=max(range(5),key=scores.__getitem__)
    return not (short_side<160 or contrast<3 or (brightness<25 and p90<60) or
        (label==3 and scores[3]>=.80 and brightness<55 and p90<110) or
        (label==1 and scores[1]>=.80 and sharpness<75))
def schema(fields):
    for role in ('id_number','dob','expiry_date'):
        field=fields[role]
        if role!='id_number' and field['status'] in ('missing','abstained'):continue
        x=field.get('value')
        if field['status']!='value' or not isinstance(x,str):return False
        if role=='id_number':
            if re.fullmatch('[A-Za-z0-9-]+',x) is None:return False
        else:
            s=unicodedata.normalize('NFC',x.strip(' \t\r\n'))
            if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',s):return False
            try:datetime.date.fromisoformat(s)
            except ValueError:return False
    return True
def presence(fields,applicable):
    return all(fields[r]['status']=='value' and isinstance(fields[r].get('value'),str)
               and bool(fields[r]['value'].strip(' \t\r\n')) for r in applicable)
