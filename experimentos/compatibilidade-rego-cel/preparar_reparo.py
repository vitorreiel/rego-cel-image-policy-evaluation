from pathlib import Path
import json,itertools,hashlib,shutil
r=Path(__file__).resolve().parent;o=r/'reparo';o.mkdir()
s=(r/'fontes/kyverno/disallow-latest-tag.yaml').read_text()
def expr(tag):
 clauses=[]
 for p in ['containers','initContainers','ephemeralContainers']:
  v='container.image';cond=f"{v}.split('/')[{v}.split('/').size()-1].contains(':')" if tag else f"!{v}.endsWith(':latest')"
  a=f'object.spec.{p}.all(container, {cond})'
  if p!='containers':a=f'(!has(object.spec.{p}) || {a})'
  clauses.append(a)
 return ' && '.join(clauses)
s=s.replace("object.spec.containers.all(container, container.image.contains(':'))",expr(True)).replace("object.spec.containers.all(container, !container.image.endsWith(':latest'))",expr(False))
(o/'disallow-latest-tag.yaml').write_text(s)
rows=[]
for pref,tag,pos,order in itertools.product(['artifact.example:8443/','[2001:db8:2::4]/'],['','latest','v2','RC1'],['containers','initContainers','ephemeralContainers'],[0,1]):
 image=pref+'nested/services/api'+(':'+tag if tag else '');ident=f'h{len(rows):03d}'
 target={'name':'target','image':image};peer={'name':'peer','image':'artifact.example/peer:v2'}
 obj={'apiVersion':'v1','kind':'Pod','metadata':{'name':ident,'namespace':'default'},'spec':{'containers':[{'name':'anchor','image':'artifact.example/anchor:v2'}]}}
 obj['spec'][pos]=[target,peer] if order==0 else [peer,target]
 rows.append(dict(id=ident,prefix=pref,path='nested/services/api',tag=tag,position=pos,order=order,image=image,expected_violation=tag in ['', 'latest'],object=obj))
(o/'inputs.json').write_text(json.dumps(rows,indent=2)+'\n')
(o/'freeze.json').write_text(json.dumps({str(p.relative_to(r)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [o/'disallow-latest-tag.yaml',o/'inputs.json',r/'PROTOCOLO_REPARO.md']},indent=2)+'\n')
shutil.copytree(r/'fontes/kyverno/.kyverno-test',o/'.kyverno-test')
