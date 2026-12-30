"""Portable integration and refusal tests. All inputs are abstract software fixtures."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from rebound import main, read, analyse, restore, compare
import restricted


class Workflow(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.file = self.root/'fixture.csv'
        self.file.write_text('second,spo2\n10,78\n12,79\n16,79\n18,80\n')
        self.req = self.root/'request.csv'
        self.cmd = ['audit',self.file,'--step',2,'--duration',8,'--json']

    def runcli(self,*flags):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            main([str(x) for x in self.cmd+list(flags)])
        return json.loads(out.getvalue())

    def test_roundtrip(self):
        a = self.runcli('--request',self.req)
        self.assertEqual(a['request'],[[14,16]])
        self.assertEqual(a['counts']['min'],0)
        self.assertEqual(a['counts']['max'],1)
        self.assertRaises(SystemExit,self.runcli,'--request',self.req)
        raw = self.req.read_text()
        self.assertRaises(SystemExit,self.runcli,'--answers',self.req)
        for state,answer in [('?',None),('H',0),('L',1)]:
            self.req.write_text(raw.rstrip()+state+'\n')
            z=self.runcli('--answers',self.req)
            self.assertEqual(z['after_reply']['count'],answer)
        for change in [raw.replace('14,16','12,16'),raw.replace('14,16','15,16')]:
            self.req.write_text(change.rstrip()+'L\n')
            self.assertRaises(SystemExit,self.runcli,'--answers',self.req)
        self.req.write_text(raw.rstrip()+'L\n')
        self.file.write_text(self.file.read_text().replace('78','79'))
        self.assertRaises(SystemExit,self.runcli,'--answers',self.req)

    def test_unsupported(self):
        z = self.runcli('--recovery',3)
        self.assertIsNone(z['request'])
        self.assertRaises(SystemExit,self.runcli,'--recovery',3,'--request',self.req)
        self.assertRaises(SystemExit,self.runcli,'--until',17)
        self.assertRaises(SystemExit,self.runcli,'--step',3)
        self.assertRaises(SystemExit,self.runcli,'--duration',0)
        self.assertRaises(SystemExit,self.runcli,'--threshold','NaN')

    def test_missing(self):
        x=analyse([('?',100000000000)])
        self.assertTrue(x['entirely_missing'])
        self.assertEqual(x['counts']['supported_max'],0)
        self.assertEqual(x['restricted']['max'],0)
        self.assertFalse(x['exact'])

    def test_boundary_and_conflicts(self):
        self.file.write_text('second,spo2\n4,80\n4,80.0\n6,75\n6,76\n6,\n8,?\n12,78\n12,NA\n')
        x,m=read(self.file,step=2,start=0,until=16)
        self.assertEqual(m['conflicts'],1)
        self.assertEqual(m['duplicates'],4)
        self.assertEqual(x,[('?',2),('H',1),('?',3),('L',1),('?',1)])
        self.assertEqual(analyse(x,2,5)['duration_bins'],3)

    def test_refusal(self):
        for item in ('', '0,0','0,-1','0,101','0,inf','0,-Inf','1,78\n0,77','0.5,80','0,bad','0,50,92'):
            self.file.write_text('second,spo2\n'+item)
            self.assertRaises(ValueError,read,self.file)
        for item in ('?,0','H,1\nX,10','?,2.5'):
            self.file.write_text('state,units\n'+item)
            self.assertRaises(ValueError,read,self.file)

    def test_reply_segments(self):
        x=[('L',4),('?',5),('H',2)]
        self.assertEqual(restore(x,[(4,9)],[(4,7,'L'),(7,9,'H')]),[('L',7),('H',4)])
        self.assertRaises(ValueError,restore,x,[(4,9)],[(4,7,'L'),(6,9,'H')])
        self.assertRaises(ValueError,restore,x,[(4,9)],[(4,7,'L'),(8,9,'H')])

    def test_directions(self):
        a=analyse([('L',60),('?',1),('L',30),('?',1),('L',30)])
        b=analyse([('H',122)])
        self.assertEqual(a['restricted']['block_min'],a['restricted']['block_max'])
        self.assertEqual(a['restricted']['max'],2)
        self.assertEqual(compare(a,b)['all']['direction'],'lower')
        self.assertEqual(compare(b,a)['restricted']['direction'],'higher')
        self.assertEqual(compare(a,a)['all']['direction'],'unresolved')
        self.assertRaises(ValueError,compare,a,analyse([('?',121)]))

    def test_restricted(self):
        self.assertEqual(restricted.exhaustive(),39364)
