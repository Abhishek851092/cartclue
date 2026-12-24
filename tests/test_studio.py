import csv, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import studio as s
from mix import graph

class TestStudio(unittest.TestCase):
    def example(self):
        return json.loads((ROOT/'studio/examples/vertical.json').read_text())

    def test_all_profiles(self):
        for profile in s.PROFILES:
            for fmt in [*s.SIZES,'1440x1080']:
                s.validate(s.new(profile,15,fmt,'24000/1001'))

    def test_examples(self):
        for path in (ROOT/'studio/examples').glob('*.json'):
            s.validate(json.loads(path.read_text()))

    def test_fractional_clock(self):
        self.assertEqual(s.sample(s.new('custom',1100,fps='30000/1001'),30000),48048000)

    def test_offset(self):
        p=json.loads((ROOT/'studio/examples/visitor.json').read_text())
        self.assertEqual(s.sample(p,192,30),385440)

    def test_curve(self):
        self.assertEqual(list(s.values([[0,1,'hold'],[2,4,'smooth'],[4,8,'hold']])),
                         [(0,1),(1,1),(2,4),(3,6),(4,8)])

    def test_invalid(self):
        for field,value in [('frames',0),('audio',False),('fps','1/0'),('shots',[]),('size',[0,1])]:
            p=self.example()
            p[field]=value
            with self.assertRaises((ValueError,ZeroDivisionError)): s.validate(p)

    def test_bad_timeline(self):
        for name,field,val in [('cues','bus','bad'),('cues','offset_ms',-5000),('shots','end',5),
                               ('tracks','keys',[[0,0,'bad'],[0,1,'linear']]),('tracks','id','S01')]:
            p=self.example()
            p[name][0][field]=val
            with self.assertRaises(ValueError): s.validate(p)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/'csv'
            s.export(self.example(),dest)
            with (dest/'motion.csv').open() as stream:
                self.assertEqual(len(list(csv.DictReader(stream))),360)
            with self.assertRaises(FileExistsError): s.export(self.example(),dest)

    def test_rights(self):
        with self.assertRaises(ValueError): graph(self.example(),ROOT)

    @unittest.skipUnless((ROOT/'private/sound.wav').exists() and shutil.which('ffmpeg'),'Full private archive and FFmpeg required')
    def test_decode_existing(self):
        p=self.example()
        for c in p['cues']:
            c.update(source='private/sound.wav',rights='owned',gain_db=-18)
        subprocess.run(graph(p,ROOT),check=True)

if __name__=='__main__': unittest.main()
