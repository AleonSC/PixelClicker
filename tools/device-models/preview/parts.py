"""Lists the parts of machines as the game builds them: name, shape, where it stands and its size in the RECIPE's axes (x, depth, up), turn, colour (E = shines). parts.sh -old Name first."""
import json,sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+'/.cache/old/'
for n in sys.argv[1:]:
    d=json.load(open(H+n+'.json')); print('==',n)
    for q in d['nodes']:
        m=np.array(q['m'],float).reshape(3,4); L=m[:,:3]; s=np.linalg.norm(L,axis=0); at=m[:,3]
        col=q.get('mats') or []; c=''
        if col and col[0]: c='#%02x%02x%02x'%tuple(int(255*max(0,min(1,x))) for x in col[0]['c'][:3])+('' if col[0]['c'][3]>.99 else '/%.2f'%col[0]['c'][3])+(' E' if col[0]['e'] and max(col[0]['e'])>.05 else '')
        rot='' if np.allclose(L/np.maximum(s,1e-9),np.eye(3),atol=.002) else ' R(%s)'%','.join('%g'%round(x,1) for x in q['le'])
        mk=q.get('mesh','-'); sz=np.array([s[0],s[2],s[1]])
        ext=''
        if mk=='custom':
            v=np.array(q['v'],float).reshape(-1,3); w=(m@np.c_[v,np.ones(len(v))].T).T if len(v) else np.zeros((1,3)); ext=' box %s..%s'%(np.round(w.min(0)[[0,2,1]],3),np.round(w.max(0)[[0,2,1]],3))
        elif mk=='Cylinder': ext=' r%.3f len%.3f'%(s[0]/2,s[1]*2)
        elif mk=='Sphere': ext=' r%s'%np.round(sz/2,3)
        elif mk!='-': ext=' size %s'%np.round(sz,3)
        print(('' if q['on'] else 'OFF ')+q['path'],mk[:4],'at',np.round(at[[0,2,1]],3),ext,rot,c,'TEXT '+q['text'] if q.get('text') else '',end='\n')
