"""Single-axis fixture collision checks using separating axes in the moving plane."""
from itertools import combinations, product
from math import radians, sin, cos
from bake import read, NAMES, inspect


def sample(track,t):
    keys = [(float(k)*20,value) for k,value in track.items()]
    for (a,v),(b,w) in zip(keys,keys[1:]):
        if a <= t <= b:
            return radians(sum(v)+(sum(w)-sum(v))*(t-a)/(b-a))
    raise ValueError(t)


def overlap(a,b):
    for points in (a,b):
        for p in points[1:3]:
            axis = p-points[0]
            left,right = [[(v*axis.conjugate()).real for v in shape] for shape in (a,b)]
            if min(max(left),max(right))-max(min(left),min(right)) < 1e-7:
                return False
    return True


def sweep(name):
    inspect(name)
    spec = read(name+'.json')
    tracks = next(iter(read(name+'.animation.json')['animations'].values()))['bones']
    bird = name=='reedling'
    fixed = 0 if bird else 2
    def plane(v):
        return complex(-v[2] if bird else v[0],v[1])
    for frame in range(161):
        angles = {}
        bounds = {}
        for n,parent,pivot,low,size,*_ in spec['parts']:
            angle = sample(tracks[n]['rotation'],frame/4) if n in tracks else 0
            # X rotation lowers a forward bill, Z lifts the signal.
            angles[n] = [(plane(pivot),complex(cos(angle),-sin(angle) if bird else sin(angle)))]+angles.get(parent,[])
            points = []
            for x,y in product((0,1),repeat=2):
                q = plane(low)+complex(plane(size).real*x,size[1]*y)
                for center,rot in angles[n]:
                    q = center+(q-center)*rot
                if q.imag < -1e-7:
                    raise ValueError((n,'floor',frame))
                points.append(q)
            bounds[n] = (low[fixed],low[fixed]+size[fixed],points,parent)
        for a,b in combinations(bounds,2):
            x,X,A,pa = bounds[a]
            y,Y,B,pb = bounds[b]
            if a==pb or b==pa or min(X,Y)<=max(x,y):
                continue
            if overlap(A,B):
                raise ValueError((a,b,frame/4))


if __name__=='__main__':
    for name in NAMES:
        sweep(name)
        print(name,'161 samples OK')
