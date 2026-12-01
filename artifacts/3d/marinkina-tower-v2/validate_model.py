"""Проверка структуры и геометрии GLB без внешних зависимостей."""
from pathlib import Path
import struct,json,math
ROOT=Path(__file__).resolve().parent
path=ROOT/'marinkina-tower.glb';blob=path.read_bytes()
magic,version,total=struct.unpack_from('<4sII',blob,0)
assert magic==b'glTF' and version==2 and total==len(blob)
offset=12;chunks=[]
while offset<len(blob):
 length,kind=struct.unpack_from('<II',blob,offset);offset+=8
 assert length%4==0 and offset+length<=len(blob)
 chunks.append((kind,blob[offset:offset+length]));offset+=length
assert chunks[0][0]==0x4e4f534a and chunks[1][0]==0x004e4942
g=json.loads(chunks[0][1]);binary=chunks[1][1]
assert g['asset']['version']=='2.0'
assert len(g['buffers'])==1 and 'uri' not in g['buffers'][0]
assert not g.get('images') and not g.get('textures') and not g.get('animations')
assert not g.get('extensionsRequired') and not g.get('cameras')
for view in g['bufferViews']:
 assert view.get('byteOffset',0)+view['byteLength']<=len(binary)
components={5126:('f',4),5125:('I',4),5123:('H',2),5121:('B',1)}
widths={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def values(index):
 a=g['accessors'][index];v=g['bufferViews'][a['bufferView']]
 code,size=components[a['componentType']];width=widths[a['type']]
 stride=v.get('byteStride',width*size);start=v.get('byteOffset',0)+a.get('byteOffset',0)
 assert a['count']==0 or start+(a['count']-1)*stride+width*size<=v.get('byteOffset',0)+v['byteLength']
 return [struct.unpack_from('<'+code*width,binary,start+i*stride) for i in range(a['count'])]
triangles=vertices=0;bounds=[]
for mesh in g['meshes']:
 for p in mesh['primitives']:
  assert p.get('mode',4)==4 and set(p['attributes'])=={'POSITION','NORMAL'}
  pos=values(p['attributes']['POSITION']);normals=values(p['attributes']['NORMAL']);indices=values(p['indices'])
  assert len(pos)==len(normals) and len(indices)%3==0
  assert all(all(math.isfinite(v) for v in row) for row in pos+normals)
  assert all(0<=i[0]<len(pos) for i in indices)
  assert all(.8<sum(v*v for v in n)<1.2 for n in normals)
  triangles+=len(indices)//3;vertices+=len(pos);bounds+=pos
bbox={'min':[min(p[i] for p in bounds) for i in range(3)],'max':[max(p[i] for p in bounds) for i in range(3)]}
assert all(bbox['max'][i]-bbox['min'][i]<15 for i in range(3)), 'Studio geometry accidentally exported'
metrics={'file_bytes':len(blob),'file_kb_decimal':round(len(blob)/1000,1),'triangles':triangles,'gltf_vertices':vertices,'meshes':len(g['meshes']),'primitives':sum(len(m['primitives']) for m in g['meshes']),'materials':len(g['materials']),'textures':0,'animations':0,'required_extensions':[],'bbox_gltf_local':bbox,'structural_check':'passed'}
(ROOT/'metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(metrics,ensure_ascii=False,indent=2))
