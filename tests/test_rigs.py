import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'fixtures/rigs'))
try:
    import bake
    import sweep
finally:
    sys.path.pop(0)


class RigContracts(unittest.TestCase):
    def test_roundtrip(self):
        for name,count in zip(bake.NAMES,(36,30)):
            faces,atlas,code = bake.inspect(name)
            self.assertEqual(len(faces), count)
            self.assertEqual(atlas.size,(64,64))
            self.assertIn('bakeRoot()',code)
            sweep.sweep(name)

    def test_fail_closed(self):
        read = bake.read
        for suffix,path in [
            ('.geo.json', ['minecraft:geometry',0,'bones',1,'pivot',0]),
            ('.geo.json', ['minecraft:geometry',0,'bones',1,'parent']),
            ('.bbmodel',['elements',0,'faces','up','uv',1]),
            ('.animation.json',['animations','animation.reedling.cycle','bones','head','rotation','0.6',0]),
            ('.animation.json',['animations','animation.reedling.cycle','loop']),
        ]:
            target = 'reedling'+suffix
            data = read(target)
            node = data
            for field in path[:-1]:
                node = node[field]
            node[path[-1]] = 99
            with self.subTest(path=path), patch.object(bake,'read',lambda p: copy.deepcopy(data) if p==target else read(p)):
                with self.assertRaises(ValueError):
                    bake.inspect('reedling')
