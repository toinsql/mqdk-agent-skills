import json
from pathlib import Path

# name, parent, pivot, lower corner (BB world), size, box UV, material
bird = [
    ('body', None, [0,5,0], [-3,4,-4], [6,5,8], [0,0], 'reed'),
    ('head','body',[0,8,-3],[-2,8,-6],[4,4,4],[30,0],'reed'),
    ('bill','head',[0,9,-6],[-1,9,-10],[2,1,4],[48,0],'amber'),
    ('tail','body',[0,7,4],[-2,6,4],[4,2,5],[30,10],'ink'),
    ('left','body',[2,4,0],[1,0,-1],[2,4,2],[0,16],'ink'),
    ('right','body',[-2,4,0],[-3,0,-1],[2,4,2],[10,16],'ink')]
signal = [
    ('base',None,[0,0,0],[-5,0,-4],[10,2,8],[0,0],'slate'),
    ('post','base',[0,2,0],[-2,2,-1],[4,10,2],[38,0],'slate'),
    ('arm','post',[0,10,-2],[-2,9,-3],[12,2,2],[0,14],'copper'),
    ('flag','arm',[8,10,-3],[6,5,-4],[4,6,1],[30,14],'amber'),
    ('pin','post',[0,10,-3],[-1,9,-4],[2,2,1],[44,14],'copper')]

def write(name, parts, axis, curves):
    tracks = {}
    for bone, points in curves.items():
        keys = {}
        for tick, value in points:
            xyz = [0,0,0]
            xyz[axis] = value
            keys[str(tick/20)] = xyz
        tracks[bone] = {'rotation':keys}
    data = dict(mqdkRig=1, name=name, parts=parts, clip={'format_version':'1.8.0',
        'animations':{'animation.'+name+'.cycle':dict(loop=True, animation_length=2, bones=tracks)}})
    Path(__file__).with_name(name+'.json').write_text(json.dumps(data,indent=2)+'\n')

write('reedling',bird,0,dict(
    head=[(0,0),(4,-10),(6,-8),(10,32),(12,36),(16,30),(24,-4),(29,0),(40,0)],
    tail=[(0,0),(6,6),(13,-22),(17,-20),(26,5),(32,0),(40,0)],
    bill=[(0,0),(10,0),(12,9),(16,0),(40,0)]))
write('semaphore',signal,2,dict(
    arm=[(0,0),(4,-6),(6,-4),(10,48),(12,58),(14,54),(20,54),(24,45),(30,-3),(33,0),(40,0)],
    flag=[(0,0),(6,5),(10,-34),(12,-55),(15,-65),(19,-51),(22,-54),(30,-10),(34,6),(38,0),(40,0)]))
