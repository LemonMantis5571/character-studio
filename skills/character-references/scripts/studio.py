#!/usr/bin/env python3
"""Local character manifest, focused prompt compiler and deterministic sheet assembly."""
import argparse, hashlib, json, re, shutil, sys, uuid
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
STEPS=['concept','face','front','body_sheet','head_sheet','optional','complete']
ROLES={'concept','original','face','front','body_sheet','head_sheet','body_left','body_right','body_back','head_front','head_left45','head_right45','head_left','head_right','head_back','detail','expression','pose','hair','costume','color','scene'}
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,d):
 p=Path(p); p.parent.mkdir(parents=True,exist_ok=True); temp=p.with_suffix(p.suffix+'.tmp'); temp.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); temp.replace(p)
def now(): return datetime.now(timezone.utc).isoformat()
def path(w): return Path(w)/'manifest.json'
def load(w): return read(path(w))
def save(w,m): validate(m); write(path(w),m)
def validate(m):
 if m['step'] not in STEPS or str(m['revision']) not in m['identities']: raise ValueError('Invalid step or identity revision')
 ids=set(); pending=0
 for a in m['assets']:
  if a['id'] in ids or a['role'] not in ROLES or a['status'] not in ('candidate','approved','rejected') or str(a['revision']) not in m['identities']: raise ValueError('Invalid asset record')
  ids.add(a['id']); pending+=a['status']=='candidate'
 if pending>1: raise ValueError('Only one pending candidate allowed')
 for a in m['assets']:
  if not set(a['reference_ids'])<=ids: raise ValueError('Unknown reference ID')
 return True
def init(w,identity,description_only=False,source=None,mode='reference'):
 if path(w).exists(): raise ValueError('Workspace already exists')
 if source and description_only: raise ValueError('--source and --description-only cannot be combined')
 if mode not in ('reference','standalone'): raise ValueError('Choose reference or standalone mode')
 identity=read(identity)
 if not isinstance(identity.get('features'),dict) or not isinstance(identity.get('style'),dict): raise ValueError('Identity needs features and style objects')
 source_bytes=Path(source).read_bytes() if source else None
 m={'version':'6.0','revision':1,'mode':mode,'identities':{'1':identity},'step':'optional' if mode=='standalone' else 'concept' if description_only else 'face','assets':[],'events':[]}
 if source:
  aid=uuid.uuid4().hex[:12]; rel=Path('assets')/(aid+Path(source).suffix.lower()); dest=Path(w)/rel; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(source_bytes)
  m['assets'].append({'id':aid,'role':'original','path':rel.as_posix(),'sha256':hashlib.sha256(source_bytes).hexdigest(),'status':'approved','revision':1,'reference_ids':[], 'metadata':{'imported_source':str(Path(source).resolve()),'approval_basis':'User-selected source anchor, not a generated candidate'},'created':now()})
 save(w,m); return m
def active(m): return [a for a in m['assets'] if a['status']=='approved' and a['revision']==m['revision']]
def verified_asset(w,a):
 base=Path(w).resolve(); candidate=(base/Path(a['path'].replace('\\','/'))).resolve()
 if not candidate.is_relative_to(base): raise ValueError('Asset path escapes workspace: '+a['id'])
 if hashlib.sha256(candidate.read_bytes()).hexdigest()!=a['sha256']: raise ValueError('Asset changed: '+a['role']+' '+a['id'])
 return candidate

def select(m,task,workspace=None):
 priorities={'face':['original','concept'],'front':['face','original','concept'],'body_sheet':['front','face','original','concept'],'head_sheet':['face','body_sheet','front','original','concept'],'portrait':['face','head_sheet','original','concept'],'profile':['head_left','head_right','head_sheet','face','original','concept'],'back':['body_back','head_back','body_sheet','head_sheet','original','concept'],'outfit':['face','front','original','concept'],'action':['front','pose','face','original','concept'],'expression':['expression','face','original','concept'],'detail':['detail','body_sheet','front','original','concept'],'scene':['face','front','body_sheet','original','concept'],'concept':[]}
 for side in ('left','right'):
  priorities['head_'+side]=['head_'+side,'head_'+side+'45','head_sheet','face','original','concept']
  priorities['head_'+side+'45']=['head_'+side+'45','head_'+side,'head_sheet','face','original','concept']
  priorities['body_'+side]=['body_'+side,'body_sheet','front','head_'+side,'face','original','concept']
 priorities['head_front']=['head_front','face','head_sheet','front','original','concept']
 priorities['head_back']=['head_back','head_sheet','body_back','body_sheet','original','concept']
 priorities['body_back']=['body_back','body_sheet','head_back','front','original','concept']
 roles=priorities.get(task, ['face','front','original']); pool=active(m); selected=[]
 for role in roles:
  found=next((a for a in reversed(pool) if a['role']==role),None)
  if found: selected.append(found)
  if len(selected)==3: break
 if workspace is not None: return [{**a,'path':str(verified_asset(workspace,a))} for a in selected]
 return selected
def add(w,role,file,refs=(),metadata=None):
 m=load(w)
 if metadata is not None and not isinstance(metadata,dict): raise ValueError('Metadata must be a JSON object')
 if role not in ROLES: raise ValueError('Unknown role')
 if any(a['status']=='candidate' for a in m['assets']): raise ValueError('Resolve pending candidate first')
 if not set(refs)<={a['id'] for a in active(m)}: raise ValueError('References must be approved in current revision')
 for a in active(m):
  if a['id'] in refs: verified_asset(w,a)
 src=Path(file); digest=hashlib.sha256(src.read_bytes()).hexdigest(); aid=uuid.uuid4().hex[:12]; rel=Path('assets')/(aid+src.suffix.lower()); dest=Path(w)/rel; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dest)
 a={'id':aid,'role':role,'path':rel.as_posix(),'sha256':digest,'status':'candidate','revision':m['revision'],'reference_ids':list(refs),'metadata':metadata or {},'created':now()}; m['assets'].append(a); save(w,m); return a

def review(w,aid,report):
 m=load(w); a=next(a for a in m['assets'] if a['id']==aid)
 if a['status']!='candidate': raise ValueError('Review requires a pending candidate')
 report=read(report)
 if not isinstance(report,dict) or type(report.get('critical_failure')) is not bool or not isinstance(report.get('critical_issues'),list): raise ValueError('Review needs critical_failure boolean and critical_issues array')
 ids=set()
 for issue in report['critical_issues']:
  if not isinstance(issue,dict) or not isinstance(issue.get('id'),str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*',issue['id']) or not isinstance(issue.get('description'),str) or not issue['description'].strip() or issue['id'] in ids: raise ValueError('Each critical issue needs a unique ID and description')
  ids.add(issue['id'])
 if bool(report['critical_issues'])!=report['critical_failure']: raise ValueError('critical_failure must match the presence of critical issues')
 a.setdefault('reviews',[]).append({**report,'recorded':now()}); save(w,m); return a

def critical_issues(a,legacy=False):
 issues={}
 metadata=a.get('metadata',{})
 listed=metadata.get('critical_issues')
 if isinstance(listed,list):
  for item in listed:
   if isinstance(item,dict) and isinstance(item.get('id'),str) and item['id'].strip(): issues[item['id']]=item.get('description','Known critical failure')
 if metadata.get('critical_failure') is True and not issues: issues['metadata-critical']='Critical failure recorded in candidate metadata'
 for report in a.get('reviews',[]):
  for item in report['critical_issues']: issues[item['id']]=item['description']
 if legacy and not issues: issues['legacy-critical']='Critical failure declared with --critical'
 return issues

def acceptance_statement(reason):
 statement=reason.strip()
 if not statement or statement.strip('"\u201c\u201d\' .!').lower() in {'approve','approved','accept','accepted','next','continue','yes','ok','okay','i accept all issues','i accept all known issues'}: raise ValueError('Record the user statement accepting the named defect; bare approval is insufficient')
 return statement
def decide(w,aid,approve,reason='',critical=False,accept_critical=()):
 m=load(w); a=next(a for a in m['assets'] if a['id']==aid)
 if a['status']!='candidate': raise ValueError('Not a candidate')
 if approve:
  if critical and not critical_issues(a):
   a.setdefault('metadata',{}).update(critical_failure=True,critical_issues=[{'id':'legacy-critical','description':'Critical failure declared with --critical'}]); save(w,m)
  issues=critical_issues(a,critical); accepted=set(accept_critical)
  if issues:
   if accepted!=set(issues): raise ValueError('Explicit --accept-critical required for every known issue: '+', '.join(issues))
   statement=acceptance_statement(reason)
   a['critical_acceptance']={'issue_ids':sorted(accepted),'user_statement':statement,'recorded':now()}
  elif accepted: raise ValueError('No matching known critical issues')
 a['status']='approved' if approve else 'rejected'; a['decision_reason']=reason; a['decided']=now()
 if approve and a['role']==m['step'] and m['step'] in STEPS[:5]: m['step']=STEPS[STEPS.index(m['step'])+1]
 save(w,m); return m
def advance(w):
 m=load(w); roles={a['role'] for a in active(m)}
 if any(a['status']=='candidate' for a in m['assets']): raise ValueError('Pending candidate')
 ready=bool(roles-{'original'}) if m.get('mode')=='standalone' else {'face','front','body_sheet','head_sheet'}<=roles
 if m['step']=='optional' and ready: m['step']='complete'
 else: raise ValueError('Cannot finalize: required references missing or wrong step')
 save(w,m); return m
def revise(w,identity):
 m=load(w)
 if any(a['status']=='candidate' for a in m['assets']): raise ValueError('Resolve candidate before revision')
 m['revision']=max(map(int,m['identities']))+1; m['identities'][str(m['revision'])]=read(identity); m['step']='optional' if m.get('mode')=='standalone' else 'face'; save(w,m); return m
def rollback(w,revision):
 m=load(w)
 if any(a['status']=='candidate' for a in m['assets']): raise ValueError('Resolve candidate before rollback')
 if str(revision) not in m['identities']: raise ValueError('Unknown revision')
 m['revision']=revision; roles={a['role'] for a in active(m)}; m['step']='optional' if m.get('mode')=='standalone' else next((s for s in ['face','front','body_sheet','head_sheet'] if s not in roles),'optional'); save(w,m); return m
def prompt_data(value):
 """Keep drawing facts in the image prompt; retain full provenance in the handoff."""
 if isinstance(value,dict):
  if value.get('status')=='unknown': return None
  if 'value' in value and value['value'] in (None,'',[],{}): return None
  cleaned={k:prompt_data(v) for k,v in value.items() if k not in {'source','provenance','metadata','path','file','filename','source_path','source_file','image_path','reference_ids'}}
  if 'value' in value and cleaned.get('value') is None: return None
  return {k:v for k,v in cleaned.items() if v is not None and v!='' and v!={} and v!=[]} or None
 if isinstance(value,list): return [v for item in value if (v:=prompt_data(item)) is not None] or None
 if isinstance(value,str):
  if re.search(r'[A-Za-z]:[\\/]|\\\\|(?:^|\s)/(?:[^\s/]+/)+|(?:^|\s)/[^\s]+\.(?:png|jpe?g|webp|json|gif|tiff?)\b',value,re.I): return None
  return None if value.strip().lower() in {'unknown','unspecified','auto'} else value.strip() or None
 return value

def contains_inference(value):
 if isinstance(value,dict): return value.get('status')=='inferred' or any(contains_inference(v) for v in value.values())
 if isinstance(value,list): return any(contains_inference(v) for v in value)
 return False

def fact_lines(value,label='',status=None):
 """Render selected drawing facts without passing storage syntax to the generator."""
 if isinstance(value,dict):
  if 'value' in value: return fact_lines(value['value'],label,value.get('status',status))
  lines=[]
  for key,item in value.items():
   if key=='status': continue
   child=key.replace('_',' ') if key!='features' else ''
   lines.extend(fact_lines(item,' '.join(part for part in (label,child) if part),status))
  return lines
 if isinstance(value,list): return [line for item in value for line in fact_lines(item,label,status)]
 display='yes' if value is True else 'no' if value is False else str(value)
 certainty=' ('+status+')' if status in ('confirmed','inferred') else ''
 return ['- '+(label[:1].upper()+label[1:] if label else 'Detail')+certainty+': '+display]

def guide_attachment(file,role):
 source=Path(file).resolve(); digest=hashlib.sha256(source.read_bytes()).hexdigest()
 return {'id':role+'-'+digest[:12],'path':str(source),'role':role,'sha256':digest}

def compile_prompt(m,task,scene,workspace=None,reference_ids=None,text_only=False,style_reference=None,pose_reference=None):
 identity=m['identities'][str(m['revision'])]
 if 'preserve_source_scene' in scene and type(scene['preserve_source_scene']) is not bool: raise ValueError('preserve_source_scene must be a boolean')
 preserve_scene=scene.get('preserve_source_scene',False)
 technical=task in {'face','front','body_sheet','head_sheet','detail','body_left','body_right','body_back','head_front','head_left45','head_right45','head_left','head_right','head_back'}
 if preserve_scene and technical: raise ValueError('preserve_source_scene is for scene transfers, not technical neutral references')
 if technical and pose_reference is not None and not text_only: raise ValueError('Pose guides are for creative scenes; technical reference views have fixed neutral layouts')
 if reference_ids is None: reference_ids=scene.get('reference_ids')
 if reference_ids is not None:
  if not isinstance(reference_ids,list) or any(not isinstance(i,str) for i in reference_ids) or len(reference_ids)!=len(set(reference_ids)): raise ValueError('reference_ids must be a list of unique approved asset IDs')
  pool={a['id']:a for a in active(m)}
  if not set(reference_ids)<=pool.keys(): raise ValueError('References must be approved in current revision')
  refs=[pool[i] for i in reference_ids]
 else: refs=select(m,task)
 if preserve_scene and reference_ids is None and not text_only:
  original=next((a for a in reversed(active(m)) if a['role']=='original'),None)
  if original and all(a['id']!=original['id'] for a in refs): refs.append(original)
 if text_only: refs=[]
 if preserve_scene and not refs: raise ValueError('preserve_source_scene requires an attached identity image; text-only or style-only references cannot preserve a source scene')
 if workspace is not None: refs=[{**a,'path':str(verified_asset(workspace,a))} for a in refs]
 style_ref=guide_attachment(style_reference,'style') if style_reference is not None and not text_only else None
 pose_ref=guide_attachment(pose_reference,'pose_guide') if pose_reference is not None and not text_only else None
 composition_change=pose_ref is not None or any(scene.get(k) not in (None,'','auto','source','canonical') for k in ('pose','camera','framing'))
 attachments=refs+([pose_ref] if pose_ref else [])+([style_ref] if style_ref else [])
 scene_anchor=next((a for a in refs if a['role']=='original'),refs[0]) if preserve_scene else None
 profile_id=scene.get('style_profile'); profile=None
 if profile_id not in (None,'','auto','source'):
  profiles=read(ROOT/'references/style-profiles.json')
  if not isinstance(profile_id,str) or profile_id not in profiles: raise ValueError('Choose one known style_profile per image: '+', '.join(profiles))
  profile=profiles[profile_id]
 else: profile_id=None
 prompt_identity=prompt_data({k:v for k,v in identity.items() if k!='style'} if profile or style_ref else identity) or {}
 if profile:
  rendering=profile['prompt']
  if preserve_scene: rendering+=' Identity reference images fix identity, design and the requested source scene; replace only their rendering with this selected profile.'
  elif refs: rendering+=' Identity reference images fix identity and design only; replace their rendering with this selected profile.'
  else: rendering+=' Preserve the described identity and design while applying this selected rendering profile.'
 elif style_ref: rendering='Match the rendering treatment of the style-only reference while preserving the target identity and requested scene.'
 else: rendering=('Match the supplied rendering reference and explicit style delta.' if refs else 'Use the identity record source style and explicit style delta.')+' Use readable large shapes and selective detail. Preserve proportions and design density; add no ornaments as a quality upgrade.'
 if not refs and not profile and not style_ref and not identity.get('style'): rendering+=' If no rendering treatment is specified, default this original design to deliberate 2D Japanese anime illustration.'
 if profile and style_ref: rendering+=' The style-only reference is a concrete rendering example for this selected profile, not a character design source.'
 if composition_change: rendering+=' Explicit requested pose, camera and framing changes take priority over unchanged-source composition defaults.'
 delta=prompt_data({k:v for k,v in scene.items() if k not in ('style_profile','reference_ids','preserve_source_scene') and v not in ('auto','')}) or {}
 fidelity_note=None if refs else 'No visual references are attached. Identity is described in text only; lower visual fidelity is expected, and exact image-specific geometry is unavailable.'
 if not refs and style_ref: fidelity_note='Only a rendering reference is attached; no visual identity reference is attached. Identity is described in text only; lower visual fidelity is expected, and exact image-specific geometry is unavailable.'
 if not refs and pose_ref: fidelity_note='A pose guide is attached, but no visual identity reference is attached. Use the described target identity; the guide supplies posture, not appearance. Exact visual likeness is unavailable.'
 reference_labels=[]
 for index,a in enumerate(attachments,1):
  if a['role']=='style':
   role='rendering style only. Use only its rendering treatment. Do not copy its character identity, anatomy, costume, pose or composition. Never use it for facial geometry.'
   if preserve_scene: role+=' It supplies no background, layout, framing, lighting or palette for this transfer.'
  elif a['role']=='pose_guide':
   role='pose guide only. Transfer posture, limb placement, joint bends, contacts, overlaps and foreshortening. Do not copy its identity, proportions, outfit, props, background or rendering. Copy its camera and framing only when the scene explicitly requests that composition.'
  else:
   role=a['role'].replace('_',' ')+'. Use for canonical identity and design. Preserve its pose or composition when the scene explicitly requests that element; otherwise follow the scene request.'
   if pose_ref and a['role']=='pose': role+=' This approved target snapshot supplies appearance only; it does not prescribe posture. Use the separately labeled pose guide for the new posture.'
   if scene_anchor and a['id']==scene_anchor['id']: role+=(' This is the source scene anchor for unchanged background objects, palette and lighting; explicit composition changes take priority.' if composition_change else ' This is the source scene anchor for background, layout, framing, pose, subject placement and palette.')
  reference_labels.append('Reference image '+str(index)+': '+role)
 reference_line='\n'.join(reference_labels)
 if fidelity_note: reference_line=(reference_line+'\n' if reference_line else '')+fidelity_note
 lines=['Generate exactly one character image. Preserve confirmed identity; inferred details are provisional. Do not treat unknown features as facts.', 'Identity facts:\n'+('\n'.join(fact_lines(prompt_identity)) or 'No additional identity facts specified.'), 'Requested image: '+task.replace('_',' '), 'Scene request:\n'+('\n'.join(fact_lines(delta)) or 'No additional scene changes specified.'),reference_line,'Rendering: '+rendering]
 if refs: lines+=['Source likeness: Identity references determine the target geometry, not rendering-only examples. For subjects with a face, preserve the source facial silhouette, relative feature size and spacing, and markings. Preserve the source expression unless an expression change is explicitly requested. Rendering simplification changes planes and shading, not identity geometry; change identity geometry only when an explicit redesign is requested. Preserve nonhuman anatomy and absent features; never add a face or human parts to a subject without them.']
 if technical: lines+=['Technical reference: neutral diffuse light, plain light background, no scene effects. '+{'face':'Head to upper chest; yaw 15–25 degrees; relaxed expression. Preserve the canonical eye or sensor count and natural occlusion; do not invent additional eyes.','front':'Straight neutral front A-pose, entire body, near-orthographic.','body_sheet':'Four equal views FRONT, LEFT PROFILE, BACK, RIGHT PROFILE; shared scale and ground; yaw 0,-90,180,+90.','head_sheet':'Six views FRONT, 3/4 LEFT, 3/4 RIGHT, LEFT PROFILE, RIGHT PROFILE, BACK; yaw 0,-45,+45,-90,+90,180; constant scale.','detail':'Close-up only of requested detail.'}.get(task,'Single requested view, matching canonical scale and angle.')]
 elif preserve_scene and composition_change: lines+=['Keep the source environment, existing objects, palette and lighting unless the scene explicitly changes them. Apply the requested posture and any explicitly requested camera or framing changes. Preserve unspecified composition features, making only the necessary framing accommodation for the new pose. Keep plain backgrounds plain and monochrome sources monochrome. Pose and style guides supply no environment or unrequested props.']
 elif preserve_scene: lines+=['Preserve the source scene anchor background, layout, framing, camera, lighting, pose and subject placement. Keep its palette, including black-and-white or grayscale when present; do not colorize a monochrome source or tint a gray backdrop. Keep plain backgrounds plain, with no added scenery or atmospheric effects. Do not reframe, crop or reposition the subject. Scene preservation takes priority over profile defaults for background, lighting, palette and composition. Apply the selected rendering treatment to the existing scene rather than inventing a new one. Rendering-only examples supply no scene content.']
 else: lines+=['Follow the requested composition, including explicit requests to retain the source pose or framing. Choose action, pose or camera only where unspecified; identity references otherwise do not prescribe the layout.']
 if pose_ref: lines+=['Pose plan: use the target character anatomy and proportions. Connect each visible limb through its joints; establish body support, hand-to-body or hand-to-prop contacts, and front-to-back overlap before detail. A hidden limb remains hidden rather than becoming an extra limb. Preserve existing appendages and keep hair, wings and clothing separate from limbs. Use only props explicitly requested in the scene. Contacts must use existing target surfaces; keep the hand visibly on the specified surface rather than inventing a garment opening. If no camera change is requested, retain the requested or source camera.']
 recipe=None
 if preserve_scene and not composition_change and profile and len(refs)==1 and style_ref and style_ref['sha256']==profile['example_sha256'] and profile.get('source_transfer_template'):
  recipe=profile['source_transfer_template']
  lines=[(ROOT/recipe).read_text(encoding='utf-8').strip()]
  extra_identity=prompt_data({k:v for k,v in prompt_identity.items() if k!='name'})
  if extra_identity:
   label='Additional identity notes. Inferred details remain provisional and do not override source evidence:' if contains_inference(extra_identity) else 'Additional confirmed identity facts:'
   lines+=[label+'\n'+'\n'.join(fact_lines(extra_identity))]
  if delta: lines+=['Explicit requested changes, which take priority where stated:\n'+'\n'.join(fact_lines(delta))]
 result={'prompt':'\n\n'.join(lines),'references':[{'id':a['id'],'path':a['path'],'role':a['role'],'sha256':a['sha256']} for a in attachments],'style_profile':profile_id,'text_only':text_only,'fidelity_note':fidelity_note,'provenance':{'identity_revision':m['revision'],'identity':identity,'scene':scene,'reference_ids':[a['id'] for a in refs],'reference_assets':[{k:a[k] for k in ('id','role','revision','reference_ids','metadata','created') if k in a} for a in refs]}}
 if recipe: result['provenance']['prompt_recipe']=recipe
 if style_ref: result['provenance']['style_reference']=dict(style_ref)
 if pose_ref: result['provenance']['pose_reference']=dict(pose_ref)
 if preserve_scene: result['provenance']['source_scene_reference_id']=scene_anchor['id']
 return result

def export(w,task,scene,out,reference_ids=None,text_only=False,style_reference=None,pose_reference=None):
 out=Path(out)
 if out.exists(): raise ValueError('Export output already exists; choose a new directory')
 result=compile_prompt(load(w),task,scene,workspace=w,reference_ids=reference_ids,text_only=text_only,style_reference=style_reference,pose_reference=pose_reference)
 # Reserve a fresh directory only after compilation and hash checks succeed.
 out.mkdir(parents=True,exist_ok=False)
 for ref in result['references']:
  source=Path(ref['path']); rel=Path('references')/(ref['id']+source.suffix.lower()); target=out/rel; target.parent.mkdir(exist_ok=True)
  content=source.read_bytes()
  if hashlib.sha256(content).hexdigest()!=ref['sha256']: raise ValueError('Asset changed during export: '+ref['id'])
  target.write_bytes(content); ref['path']=rel.as_posix()
 (out/'prompt.txt').write_text(result['prompt']+'\n',encoding='utf-8')
 write(out/'handoff.json',result)
 return {'output':str(out.resolve()),'handoff':str((out/'handoff.json').resolve()),'references':result['references'],'text_only':text_only,'fidelity_note':result['fidelity_note']}
def sheet(w,kind,out):
 from PIL import Image,ImageDraw,ImageFont
 m=load(w); roles=['front','body_left','body_back','body_right'] if kind=='body' else ['head_front','head_left45','head_right45','head_left','head_right','head_back']; labels=['FRONT','LEFT PROFILE','BACK','RIGHT PROFILE'] if kind=='body' else ['FRONT','3/4 LEFT','3/4 RIGHT','LEFT PROFILE','RIGHT PROFILE','BACK']; pool=active(m); imgs=[]
 for role in roles:
  a=next((a for a in reversed(pool) if a['role']==role),None)
  if not a: raise ValueError('Missing approved '+role)
  p=Path(w)/a['path']
  if hashlib.sha256(p.read_bytes()).hexdigest()!=a['sha256']: raise ValueError('Asset changed: '+role)
  imgs.append(Image.open(p).convert('RGBA'))
 cols=4 if kind=='body' else 3; rows=(len(imgs)+cols-1)//cols; width=max(i.width for i in imgs); height=max(i.height for i in imgs); margin=24; label_h=48; cellw=width+2*margin; cellh=height+label_h+2*margin
 canvas=Image.new('RGB',(cols*cellw,rows*cellh),'#f7f7f5'); d=ImageDraw.Draw(canvas)
 try: font=ImageFont.truetype('DejaVuSans.ttf',24)
 except OSError: font=ImageFont.load_default()
 for j,(im,label) in enumerate(zip(imgs,labels)):
  x=(j%cols)*cellw+(cellw-im.width)//2; y=(j//cols)*cellh+margin+height-im.height; canvas.paste(im,(x,y),im); d.text(((j%cols)*cellw+cellw//2,(j//cols)*cellh+height+margin+12),label,fill='#222222',font=font,anchor='mt')
 canvas.save(out); return str(out)
def main():
 sys.stdout.reconfigure(encoding='utf-8')
 p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
 for cmd,args in {'init':['workspace','identity'],'add':['workspace','role','file'],'review':['workspace','id','report'],'approve':['workspace','id'],'reject':['workspace','id'],'compile':['workspace','task','scene'],'export':['workspace','task','scene','output'],'select':['workspace','task'],'status':['workspace'],'finalize':['workspace'],'revise':['workspace','identity'],'rollback':['workspace','revision'],'sheet':['workspace','kind','output']}.items():
  s=sub.add_parser(cmd)
  for a in args: s.add_argument(a)
  if cmd=='init': s.add_argument('--description-only',action='store_true'); s.add_argument('--source'); s.add_argument('--mode',choices=['reference','standalone'],default='reference')
  if cmd=='add': s.add_argument('--refs',nargs='*',default=[]); s.add_argument('--metadata')
  if cmd in ('approve','reject'): s.add_argument('--reason',default=''); s.add_argument('--critical',action='store_true')
  if cmd=='approve': s.add_argument('--accept-critical',nargs='+',default=[])
  if cmd in ('compile','export'): s.add_argument('--refs',nargs='*'); s.add_argument('--text-only',action='store_true'); s.add_argument('--style-reference'); s.add_argument('--pose-reference')
 a=p.parse_args(); w=a.workspace
 if a.cmd=='init': result=init(w,a.identity,a.description_only,a.source,a.mode)
 elif a.cmd=='add': result=add(w,a.role,a.file,a.refs,read(a.metadata) if a.metadata else None)
 elif a.cmd=='review': result=review(w,a.id,a.report)
 elif a.cmd in ('approve','reject'): result=decide(w,a.id,a.cmd=='approve',a.reason,a.critical,getattr(a,'accept_critical',[]))
 elif a.cmd=='compile': result=compile_prompt(load(w),a.task,read(a.scene),w,a.refs,a.text_only,a.style_reference,a.pose_reference)
 elif a.cmd=='export': result=export(w,a.task,read(a.scene),a.output,a.refs,a.text_only,a.style_reference,a.pose_reference)
 elif a.cmd=='select': result=select(load(w),a.task,w)
 elif a.cmd=='status': result=load(w); validate(result)
 elif a.cmd=='finalize': result=advance(w)
 elif a.cmd=='revise': result=revise(w,a.identity)
 elif a.cmd=='rollback': result=rollback(w,int(a.revision))
 else: result=sheet(w,a.kind,a.output)
 print(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
