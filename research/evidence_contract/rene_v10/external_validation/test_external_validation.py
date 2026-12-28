"""Software fixtures only. No OCR or real enrollment."""
import json
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
import external_validation_runner as run

class TestEnrollment(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.rights=dict.fromkeys(('source','version','license','review_record'),'fixture')
        self.rights.update(dict.fromkeys(('research_authorized','aggregate_release_authorized',
                'identity_aliases_reviewed','all_exclusions_logged'),True))
        self.frames=[dict(clip='a',frame='f'+i,sha256=i*64,eligible=True) for i in ['2','1']]
    def write(self):
        (self.root/'rights.json').write_text(json.dumps(self.rights))
        (self.root/'sampling.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in self.frames))
    def test_immutable(self):
        self.assertEqual(64,len(run.check_protocol()))
        run.claim(self.root,'signed')
        with self.assertRaises(FileExistsError):
            run.claim(self.root,'changed')
    def test_order(self):
        self.write()
        self.assertEqual(2,len(run.check_sampling(self.root,self.frames[1:])))
        with self.assertRaises(ValueError):
            run.check_sampling(self.root,self.frames[:1])
    def test_missing_right(self):
        self.rights['aggregate_release_authorized']=False
        self.write()
        with self.assertRaises(ValueError):
            run.check_sampling(self.root,self.frames[1:])
    def test_duplicate(self):
        self.frames.append(self.frames[-1])
        self.write()
        with self.assertRaises(ValueError):
            run.check_sampling(self.root,self.frames[1:2])
    def test_exclusion(self):
        self.frames[0]['eligible']=False
        self.write()
        with self.assertRaises(ValueError):
            run.check_sampling(self.root,self.frames[1:])

if __name__=='__main__': unittest.main()
