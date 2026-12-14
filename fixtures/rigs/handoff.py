"""Freeze face bindings, produce technical guides and feed the existing art_pack pipeline."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from bake import HERE, NAMES, COLORS, inspect, read

ROOT = HERE.parents[1]
PACK = ROOT/'.agents/skills/mc-art-orchestrator/scripts/art_pack.py'


def fingerprint(name):
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [HERE/(name+s) for s in ('.json','.geo.json','.animation.json','.bbmodel')]}


def guides(name, folder, faces, atlas):
    islands = folder/'islands'
    islands.mkdir(parents=True)
    chart = atlas.resize((768,768),Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(chart)
    for index,(label,face) in enumerate(faces.items(),1):
        mask = Image.new('L',(64,64))
        mask.paste(255,face['rect'])
        mask.save(islands/(label+'.png'))
        x,y,r,b = face['rect']
        draw.rectangle((12*x,12*y,12*r-1,12*b-1),outline='black')
        draw.text((12*x,12*y),str(index),fill='white',stroke_width=1,stroke_fill='black',font_size=9)
    board = Image.new('RGB',(1152,768),'#192330')
    board.paste(chart,mask=chart.getchannel('A'))
    draw = ImageDraw.Draw(board)
    for index,(label,face) in enumerate(faces.items(),1):
        draw.text((775,index*20),f"{index} {label} {face['material']} {face['directed']}",font_size=14)
    board.save(folder/'map.png')
    views = Image.new('RGB',(1024,256),'#192330')
    draw = ImageDraw.Draw(views)
    for i,(title,axis,sign) in enumerate([('N',0,1),('E',2,-1),('S',0,-1),('W',2,1)]):
        draw.text((256*i+6,6),title,font_size=20)
        depth = 2-axis
        parts = read(name+'.json')['parts']
        for n,_,_,low,size,_,mat in sorted(parts,key=lambda p:-sign*(p[3][depth]+p[4][depth]/2)):
            x = 256*i+128+8*sign*low[axis]
            y = 200-8*low[1]
            x2 = x+8*sign*size[axis]
            draw.rectangle((min(x,x2),y-8*size[1],max(x,x2)-1,y-1),fill=COLORS[mat],outline='black')
    views.save(folder/'views.png')


def build(name,folder):
    faces,atlas,_ = inspect(name)
    guides(name,folder,faces,atlas)
    lock = dict(inputs=fingerprint(name),faces=faces)
    (folder/'lock.json').write_text(json.dumps(lock,indent=2))
    bird = name=='reedling'
    motif = ('Marsh bird, jade mantle, dark tail, one amber wedge bill. Pair eyes across side faces and align feet.'
             if bird else 'Dock semaphore, slate post, copper arm, hanging amber paddle. Single dark notch on paddle north.')
    materials = {p[0]:p[-1] for p in read(name+'.json')['parts']}
    palette = dict(reed=['#294B47','#518373','#92B195'],ink=['#1B2836','#36485B','#647485'],
                   amber=['#8C481E','#DE8824','#FFD16C'],copper=['#773F30','#C46D43','#EAA16A'],
                   slate=['#293443','#526474','#92A0AE'])
    refs = [dict(id=rid,title=title,kind='appearance',origin='file',path=(folder/file).relative_to(ROOT).as_posix(),
                 source=name+'.bbmodel',version='r01',license='MQDK',author='MQDK',section='models-uv',
                 aspect='geometry',principle=lesson,observation=lesson,
                 rights=dict(redistribute=True,upload=True,basis='Original technical diagram'))
            for rid,title,file,lesson in [('R001','Orthographic','views.png','N E S W at equal scale, diagnostic colors only.'),
                                         ('R002','Face IDs','map.png','Numbers identify islands. Directed UV endpoints indicate flips.')]]
    ids = ['R001','R002']
    direction = dict(version='r01',fantasy=motif,style='Vanilla+ pixel art',user_requirements=['64x64 locked box UV'],
        director_decisions=['One texel per model unit. No shared UV.'],official_cues='Fox color masses and piston material bands.',
        original_cues=motif,silhouette=motif,proportions='Use R001 volumes.',perspective='Flat UV only.',
        lighting='Restrained upper edges, no cast shadows.',contrast='Amber focal point, quiet dark joints.',
        density='1 texel/unit',geometry='Preserve R002.',alpha='Opaque islands, transparent outside.',vfx='None.',
        ui='No icon or UI commissioned. Future 16px icon retains amber wedge and palette, never atlas crops.',
        family_rules='Bilateral forms, distinct islands. Keep adjacent values continuous.',
        review='Check joints in profile, at rest and peak, grayscale and 1x.',
        palettes={m:dict(ramp=palette[m]) for m in sorted(set(materials.values()))})
    asset = dict(id='T001',family_id='F01',kind='uv',name=name,summary_pt='Pintar somente as ilhas fixas do atlas.',
        version='r01',status='missing',action='CREATE',reference_ids=ids,
        destination=dict(path=f'src/main/resources/assets/mqdkart/textures/rig/{name}.png',proposed=True,locator=name+'.bbmodel'),
        brief=dict(purpose=motif,form=motif,orientation='Follow R002 directed endpoints. N is front, up/down U reversed, up V reversed.',
            detail=str(materials),originality=motif,defects='Technical placeholder only.',restrictions='No labels, no layout changes, no perspective transfer.',
            acceptance='Every island opaque, seams continuous. No marks outside.',reference_use={r['id']:r['principle'] for r in refs}),
        evidence=[name+'.geo.json '+lock['inputs'][name+'.geo.json']],
        raster=dict(layout='uv',native=[64,64],density=dict(unit='texels/model-unit',value=1),
                    projection='box UV',alpha='binary',materials=list(direction['palettes'])),
        uv=dict(layout='R002 numbered islands in face order',lock_islands=True,
                faces=[dict(name=k,rect=v['rect']) for k,v in faces.items()]))
    plan = dict(schema_version=1,project=name,revision='r01',prompt_language='en',
        diagnosis=dict(inspected=['BB 5.2.4, fox, piston_side'],gameplay=motif,scope='UV only'),
        art_bible=direction,families=[dict(id='F01',name=name,brief=motif,scene='Lab cycle',reference_ids=ids)],
        assets=[asset],references=refs,relations=[],layouts=dict(uv=dict(canvas=[1024,1024],cell=[1024,1024],
            scale=8,padding=24,origin=[0,0],section='models-uv',objective=motif,objective_pt='Pinte na grade fixa.')))
    path = folder/'plan.json'
    path.write_text(json.dumps(plan,indent=2),encoding='utf8')
    for cmd in [['build',path,'--root',ROOT,'--out',folder],['archive',folder/name/'r01',folder/(name+'.zip')]]:
        subprocess.run([sys.executable,PACK,*cmd],check=True,cwd=ROOT)


if __name__=='__main__':
    for name in NAMES:
        folder = Path(sys.argv[1]).resolve()/name
        if '--verify' in sys.argv:
            lock = json.loads((folder/'lock.json').read_text())
            if lock!=dict(inputs=fingerprint(name),faces=inspect(name)[0]):
                raise SystemExit('Stale UV package: '+name)
        else:
            build(name,folder)
