"""Check the two fixture contracts and bake the lab's native ModelParts."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
NAMES = ('reedling','semaphore')
COLORS = dict(reed='#659480', ink='#36485b', amber='#ffb645', copper='#df794a', slate='#889aaa')


def read(name):
    return json.loads((HERE/name).read_text(encoding='utf8'))


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def inspect(name):
    spec = read(name+'.json')
    bb = read(name+'.bbmodel')
    geo, = read(name+'.geo.json')['minecraft:geometry']
    desc = geo['description']
    check(desc['identifier']=='geometry.'+name and desc['texture_width']==desc['texture_height']==64
          and bb['resolution']==dict(width=64,height=64), 'atlas')
    expected = spec['clip']['animations']
    key = 'animation.'+name+'.cycle'
    if name=='reedling':
        pose = read('pose.json')
        expected[key]['bones']['head']['rotation']['0.6'][0] = -pose['degrees']
    clip = read(name+'.animation.json')['animations']
    check(clip==expected and clip[key]['loop'] and clip[key]['animation_length']==2, 'pose/clip')
    parts = spec['parts']
    groups = {g['name']:g for g in bb['groups']}
    children = {None:bb['outliner']}
    anim, = bb['animations']
    check(anim['name']==key and anim['length']==2 and anim['loop']=='loop','editor clip')
    for n,track in clip[key]['bones'].items():
        frames = anim['animators'][groups[n]['uuid']]['keyframes']
        check(len(frames)==len(track['rotation']), 'key count')
        for frame in frames:
            point, = frame['data_points']
            xyz = [-float(point['x']),-float(point['y']),float(point['z'])]
            check(frame['interpolation']=='linear' and frame['channel']=='rotation' and
                  track['rotation'][str(float(frame['time']))]==xyz, 'editor key')
    check(len(parts)==len(geo['bones'])==len(bb['elements'])==len(bb['groups']), 'count')
    atlas = Image.new('RGBA',(64,64))
    faces, pivots, paths = {}, {None:[0,0,0]}, {None:'root'}
    code = [f'    static Rig {name}() {{', '        MeshDefinition mesh = new MeshDefinition();',
            '        var baseRoot = mesh.getRoot();']
    for part,bone,cube in zip(parts,geo['bones'],bb['elements'],strict=True):
        n,parent,pivot,low,size,uv,mat = part
        group = groups[n]
        node, = [g for g in children[parent] if isinstance(g,dict) and g['uuid']==group['uuid']]
        children[n] = node['children']
        check(cube['uuid'] in children[n] and group.get('origin',[0,0,0])==pivot
              and not any(group.get('rotation',[])), 'editor parent/pivot')
        x,y,z = low
        w,h,d = size
        pos = [-pivot[0],pivot[1],pivot[2]]
        check(n not in pivots and parent in pivots and bone.get('parent')==parent and bone['name']==cube['name']==n,'hierarchy')
        check(bone['pivot']==pos and all(a<=b<=a+c for a,b,c in zip(low,pivot,size)), 'pivot')
        check(bone['cubes']==[dict(origin=[-x-w,y,z],size=size,uv=uv)] and cube['from']==low
              and cube['to']==[x+w,y+h,z+d] and cube['box_uv'], 'cube')
        u,v = uv
        rects = dict(east=[u,v+d,u+d,v+d+h],north=[u+d,v+d,u+d+w,v+d+h],
                     west=[u+d+w,v+d,u+2*d+w,v+d+h],south=[u+2*d+w,v+d,u+2*d+2*w,v+d+h],
                     up=[u+d+w,v+d,u+d,v],down=[u+d+2*w,v,u+d+w,v+d])
        for side,coords in rects.items():
            check(cube['faces'][side]['uv']==coords and all(0<=i<=64 for i in coords),'oriented UV')
            a,b,c,e = coords
            rect = [min(a,c),min(b,e),max(a,c),max(b,e)]
            check(not atlas.crop(rect).getbbox(),'overlap')
            atlas.paste(COLORS[mat],rect)
            ImageDraw.Draw(atlas).point((rect[0],rect[1]),fill='white')
            faces[n+'.'+side] = dict(rect=rect, directed=coords, material=mat)
        dx,dy,dz = [a-b for a,b in zip(pos,pivots[parent])]
        source = parent or 'baseRoot'
        code.append(f'        var {n} = {source}.addOrReplaceChild("{n}", CubeListBuilder.create().texOffs({u},{v})'
                    f'.addBox({-x-w-pos[0]},{pos[1]-y-h},{z-pos[2]},{w},{h},{d}),PartPose.offset({dx},{-dy},{dz}));')
        pivots[n] = pos
        paths[n] = paths[parent]+f'.getChild("{n}")'
    code.append('        var root = LayerDefinition.create(mesh,64,64).bakeRoot();')
    tracks = []
    for n,track in clip[key]['bones'].items():
        keys = track['rotation']
        ticks = [float(k)*20 for k in keys]
        check(ticks==sorted(set(ticks)) and ticks[0]==0 and ticks[-1]==40 and
              keys['0.0']==keys['2.0']==[0,0,0], 'loop')
        axis = 0 if name=='reedling' else 2
        check(all(v[1]==v[2-axis]==0 for v in keys.values()),'axis')
        pairs = ', '.join(f'{t:g}f,{v[axis]}f' for t,v in zip(ticks,keys.values()))
        tracks.append(f"""new Track({paths[n]}, '{"xyz"[axis]}', new float[]{{{pairs}}})""")
    code.append(f'        return new Rig(root,"{name}",'+',\n            '.join(tracks)+');\n    }')
    return faces,atlas,'\n'.join(code)


def install(lab):
    src = lab/'src/main'
    dest = src/'resources/assets/mqdkart/textures/rig'
    dest.mkdir(parents=True)
    methods = []
    for name in NAMES:
        _,atlas,method = inspect(name)
        atlas.save(dest/(name+'.png'))
        methods.append(method)
    template = (HERE/'RigBench.java').read_text()
    (src/'java/dev/mqdk/artlab/RigBench.java').write_text(template.replace('    // GENERATED','\n'.join(methods)))


if __name__=='__main__':
    install(Path(sys.argv[1]))
