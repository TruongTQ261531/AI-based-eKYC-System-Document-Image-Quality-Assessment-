"""Synthetic tests only, using dummy observations."""
import unittest
from . import identifier_contract as c
from .identifier_cache import q


def token(text, x=0, y=0):
    return dict(text=text, box=[[x,y],[x+100,y],[x+100,y+20],[x,y+20]])


def draft(number=None, dob=None):
    return {role:q.mapped_field(role,v) if v else {"status":"missing"}
            for role,v in zip(q.ROLES,(number,dob,None))}


class Contract(unittest.TestCase):
    def test_exhaustive(self):
        accepted = []
        for mask in range(512):
            text = "0"+"".join((" " if mask & 1<<i else "")+"0" for i in range(9))
            if c.canonical(text) is not None:
                self.assertEqual(c.canonical(text),"0"*10)
                accepted.append(c.form(text))
        self.assertCountEqual(accepted,c.FORMS)
        self.assertNotEqual(c.canonical("00 00 000001"),c.canonical("0000 000000"))

    def test_reject(self):
        for v in ("","0"*9,"0"*11,"0000-000000","00 00\n000000","00  00 000000",
                  " 0000000000","0000000000 ","０"*10,"000O000000",None,"0000\t000000",
                  "0000000000\n","0000\u00a0000000"):
            self.assertIsNone(c.canonical(v))

    def test_gate(self):
        z = draft("00 00 000001","2000-02-01")
        self.assertTrue(c.typed_gate(z,True))
        self.assertFalse(q.operational_gates(z,True)["combined"])
        self.assertFalse(c.typed_gate(z,False))
        self.assertFalse(c.typed_gate(draft("0000000001"),True))
        self.assertFalse(c.typed_gate(draft("0000000001","2000-02-31"),True))
        self.assertFalse(c.typed_gate(draft(None,"2000-02-01"),True))

    def test_b2_only_emitted(self):
        old = draft("0000000001","2000-02-01")
        z,g,_,_ = c.policies(c.RU,old,True,True,{"pp":[token("00 00 000001")]})
        self.assertEqual(z["B0"],z["B1"])
        self.assertEqual(z["B2"][c.ID]["value"],"00 00 000001")
        self.assertTrue(g["B2"])
        self.assertEqual(c.canonical(z["B1"][c.ID]["value"]),c.canonical(z["B2"][c.ID]["value"]))
        self.assertEqual(c.policies(c.RU,old,True,True,{"pp":[token("00 00 000002")]})[0]["B2"],old)

    def test_unsupported_and_no_stitching(self):
        for streams in ({"pp":[token("00 00 000001"),token("01.02.2000")]},
                        {"pp":[token("Номер паспорта: 00 00"),token("000001")]},
                        {"pp":[token("Номер паспорта: 00 00")],"cy":[token("000001")]},
                        {"pp":[token("Номер паспорта: 00 00 000001 2")]},
                        {"pp":[token("Дата выдачи: 01.02.2000")]}):
            z,g,_,_ = c.policies(c.RU,draft(),False,True,streams)
            self.assertEqual(z["B3"],draft())
            self.assertFalse(g["B3"])

    def test_inline_geometry(self):
        streams = {"cy":[token("Номер паспорта: 00 00 000001")],
                   "6_0":[token("Дата рождения"),token("01.02.2000",110)]}
        z,g,e,_ = c.policies(c.RU,draft(),False,True,streams)
        self.assertEqual(z["B3"],draft("00 00 000001","2000-02-01"))
        self.assertTrue(g["B3"])
        self.assertEqual({t.binding for t in e},{"inline","geometry"})
        self.assertEqual(z["B2"],draft())

    def test_ambiguity(self):
        streams = {"pp":[token("Passport number: 00 00 000001"),token("Date of birth: 2000-01-01")],
                   "cy":[token("Passport number: 00 00 000002"),token("Date of birth: 2000-01-02")]}
        for order in (streams,dict(reversed(list(streams.items())))):
            z,g,_,_ = c.policies(c.RU,draft(),False,True,order)
            self.assertEqual(z["B3"],draft())
            self.assertFalse(g["B3"])

    def test_no_cross_type_or_overwrite(self):
        old = draft("0000000001","2000-01-01")
        for typ in ("esp_id",c.RU):
            outputs,_,_,_ = c.policies(typ,old,True,True,{"cy":[token("Passport number: 0000000002")]})
            self.assertTrue(all(x==old for x in outputs.values()))
        z,g,_,_ = c.policies("alb_id",draft(),False,True,{"pp":[token("Passport number: 0000000002")]})
        self.assertEqual(z["B3"],draft())
        self.assertFalse(any(g.values()))

    def test_canonical_endpoint_and_hold(self):
        from .identifier_evaluate import canonical_judge
        spec = {"kind":"identifier","truth":"00 00 000001"}
        pred = {"status":"value","value":"0000000001"}
        self.assertEqual(q.judge(pred,spec)[0],"wrong_value")
        self.assertEqual(canonical_judge(pred,spec),"correct")
        self.assertEqual(canonical_judge(dict(pred,value="0000000002"),spec),"wrong_value")
        self.assertEqual(canonical_judge(dict(pred,value="0000000001 "),spec),"malformed")
        self.assertIsNone(canonical_judge(pred,dict(spec,truth="00    00    000001")))

    def test_no_recovery_from_endpoint_change(self):
        from .identifier_evaluate import measure
        old = draft("0000000001","2000-01-01")
        outputs, gates, _, _ = c.policies(c.RU,old,True,True,{"pp":[token("00 00 000001")]})
        d = dict(outputs=outputs,gates=gates,legacy={k:q.operational_gates(z,True)["combined"]
                                                    for k,z in outputs.items()})
        specs = {c.ID:dict(kind="identifier",truth="00 00 000001"),
                 c.DOB:dict(kind="date",truth="2000-01-01")}
        group = [(dict(kind=c.RU,pid=0),d,specs)]
        self.assertEqual(measure(group,"B0",False)["correct_fields"],1)
        for arm in ("B1","B2","B3"):
            result = measure(group,arm,True)
            self.assertEqual(result["correct_fields"],2)
            self.assertEqual(result["additional_correct_fields"],0)
            self.assertEqual(result["new_correct_admissions"],0)
