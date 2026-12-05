import sys,tempfile,unittest,json,hashlib,subprocess,shutil
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import studio
class StudioTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(); self.w=Path(self.t.name)/'work'; self.i=Path(self.t.name)/'identity.json'; self.i.write_text('{"name":"Test","features":{},"style":{}}'); studio.init(self.w,self.i); self.f=Path(self.t.name)/'sample.png'; self.f.write_bytes(b'fixture')
 def tearDown(self): self.t.cleanup()
 def approved(self,role):
  asset=studio.add(self.w,role,self.f); studio.decide(self.w,asset['id'],True); return asset
 def command(self,*args,success=True):
  result=subprocess.run([sys.executable,'-I',str(studio.ROOT/'scripts/studio.py'),*map(str,args)],capture_output=True,text=True,encoding='utf-8')
  self.assertEqual(result.returncode==0,success,result.stdout+result.stderr)
  return json.loads(result.stdout) if success else result.stderr
 def test_approval(self):
  a=studio.add(self.w,'face',self.f); self.assertEqual(studio.load(self.w)['step'],'face'); self.assertEqual(studio.decide(self.w,a['id'],True)['step'],'front')
 def test_reject(self):
  a=studio.add(self.w,'face',self.f); studio.decide(self.w,a['id'],False); self.assertEqual(studio.active(studio.load(self.w)),[])
 def test_pending(self):
  studio.add(self.w,'face',self.f)
  with self.assertRaises(ValueError): studio.add(self.w,'front',self.f)
 def test_critical(self):
  a=studio.add(self.w,'face',self.f)
  with self.assertRaises(ValueError): studio.decide(self.w,a['id'],True,critical=True)
 def test_compile(self):
  a=studio.add(self.w,'face',self.f); studio.decide(self.w,a['id'],True); p=studio.compile_prompt(studio.load(self.w),'portrait',{'description':'office','pose':'auto'}); self.assertEqual(p['references'][0]['id'],a['id']); self.assertIn('office',p['prompt'])
 def test_revision(self):
  a=studio.add(self.w,'face',self.f); studio.decide(self.w,a['id'],True); studio.revise(self.w,self.i); self.assertFalse(studio.active(studio.load(self.w))); self.assertEqual(studio.rollback(self.w,1)['step'],'front')
 def test_portrait_prompt_preserves_requested_style_without_unrelated_materials(self):
  m=studio.load(self.w); m['identities']['1']['features']={'hair':'short red bob'}; m['identities']['1']['style']={'medium':'flat ink drawing'}
  p=studio.compile_prompt(m,'portrait',{'description':'Keep the original portrait composition; simplify the hair interior.'})['prompt']
  self.assertIn('short red bob',p); self.assertIn('flat ink drawing',p); self.assertIn('Keep the original portrait composition',p)
  self.assertNotIn('satin',p); self.assertNotIn('velvet',p); self.assertNotIn('cotton',p); self.assertNotIn('Invent a new composition',p)
 def test_invalid_ref(self):
  with self.assertRaises(ValueError): studio.add(self.w,'face',self.f,['missing'])
 def test_styles_compile_independently_without_changing_identity(self):
  m=studio.load(self.w); m['identities']['1']['features']={'hair':'short red bob'}; m['identities']['1']['style']={'medium':'charcoal drawing'}; before=json.loads(json.dumps(m))
  ruins=studio.compile_prompt(m,'portrait',{'style_profile':'ruins-at-dusk','description':'Curious expression'})
  lantern=studio.compile_prompt(m,'portrait',{'style_profile':'lantern-noir','description':'Curious expression'})
  self.assertEqual(ruins['style_profile'],'ruins-at-dusk'); self.assertEqual(lantern['style_profile'],'lantern-noir')
  self.assertIn('texture',ruins['prompt'].lower()); self.assertIn('bilinear',ruins['prompt'].lower()); self.assertIn('charcoal',lantern['prompt'].lower())
  self.assertNotEqual(ruins['prompt'],lantern['prompt'])
  for result in (ruins,lantern):
   self.assertIn('low-poly',result['prompt'].lower())
   self.assertIn('short red bob',result['prompt']); self.assertIn('Curious expression',result['prompt']); self.assertNotIn('charcoal drawing',result['prompt'])
  self.assertEqual(m,before)
  self.assertIn('charcoal drawing',studio.compile_prompt(m,'portrait',{})['prompt'])
 def test_unknown_or_multiple_styles_are_rejected(self):
  for selection in ('unknown-style',['ruins-at-dusk','lantern-noir']):
   with self.subTest(selection=selection):
    with self.assertRaises(ValueError): studio.compile_prompt(studio.load(self.w),'portrait',{'style_profile':selection})

 def test_catalog_and_scene_schema_offer_only_the_two_current_named_styles(self):
  expected={'ruins-at-dusk','lantern-noir'}; catalog=studio.read(studio.ROOT/'references/style-profiles.json')
  schema=studio.read(studio.ROOT/'templates/scene.schema.json'); allowed=schema['properties']['style_profile']['enum']
  self.assertEqual(set(catalog),expected); self.assertEqual(set(allowed)-{None,'','auto','source'},expected)
  self.assertTrue({None,'','auto','source'}<=set(allowed))

 def test_removed_style_ids_are_rejected_instead_of_silently_redirected(self):
  scene=Path(self.t.name)/'removed-style.json'; before=(self.w/'manifest.json').read_bytes()
  for removed in ('gilded-folklore','mischief-adventure'):
   with self.subTest(style=removed):
    with self.assertRaises(ValueError): studio.compile_prompt(studio.load(self.w),'portrait',{'style_profile':removed})
    studio.write(scene,{'description':'Portrait','style_profile':removed}); self.command('compile',self.w,'portrait',scene,success=False)
  self.assertEqual((self.w/'manifest.json').read_bytes(),before)

 def test_lantern_noir_is_a_distinct_dark_low_poly_profile(self):
  m=studio.load(self.w); m['identities']['1']['features']={'head':'rectangular white casing','eye':'one cyan square eye','mouth':'absent','hands':'two-finger pincers'}
  p=studio.compile_prompt(m,'portrait',{'style_profile':'lantern-noir','description':'Keep the robot courier design unchanged.'})
  self.assertEqual(p['style_profile'],'lantern-noir')
  self.assertIn('low-poly',p['prompt'].lower()); self.assertIn('charcoal',p['prompt'].lower()); self.assertIn('polygon',p['prompt'].lower())
  self.assertIn('rectangular white casing',p['prompt']); self.assertIn('two-finger pincers',p['prompt'])
 def test_finalize_guard(self):
  with self.assertRaises(ValueError): studio.advance(self.w)
 def test_sheet(self):
  from PIL import Image
  Image.new('RGB',(60,100),'white').save(self.f)
  for role in ['front','body_left','body_back','body_right']:
   a=studio.add(self.w,role,self.f); studio.decide(self.w,a['id'],True)
  out=Path(self.t.name)/'sheet.png'; studio.sheet(self.w,'body',out)
  with Image.open(out) as image: self.assertEqual(image.size,(432,196))

 def test_original_and_concept_are_fallbacks_for_portraits_and_scenes(self):
  original=self.approved('original')
  for task in ('portrait','scene'):
   self.assertEqual([a['id'] for a in studio.select(studio.load(self.w),task)],[original['id']])
  replacement=Path(self.t.name)/'concept-work'; studio.init(replacement,self.i,True)
  concept=studio.add(replacement,'concept',self.f); studio.decide(replacement,concept['id'],True)
  self.assertEqual(studio.select(studio.load(replacement),'portrait')[0]['id'],concept['id'])

 def test_individual_views_prefer_same_side_or_body_parent(self):
  self.approved('face'); front=self.approved('front'); left=self.approved('head_left'); right=self.approved('head_right')
  for task,want,opposite in [('head_left45',left,right),('head_right45',right,left)]:
   selected=studio.select(studio.load(self.w),task)
   self.assertEqual(selected[0]['id'],want['id']); self.assertNotIn(opposite['id'],[a['id'] for a in selected])
  body=self.approved('body_sheet')
  for task in ('body_left','body_right','body_back'):
   self.assertEqual(studio.select(studio.load(self.w),task)[0]['id'],body['id'])
  self.assertIn(front['id'],[a['id'] for a in studio.select(studio.load(self.w),'body_left')])

 def test_rejected_pending_and_historical_references_never_selected(self):
  original=self.approved('original'); rejected=studio.add(self.w,'face',self.f); studio.decide(self.w,rejected['id'],False)
  pending=studio.add(self.w,'head_sheet',self.f)
  self.assertEqual([a['id'] for a in studio.select(studio.load(self.w),'portrait')],[original['id']])
  studio.decide(self.w,pending['id'],False); studio.revise(self.w,self.i)
  self.assertEqual(studio.select(studio.load(self.w),'portrait'),[])

 def test_cli_compile_paths_are_absolute_and_assets_verified(self):
  asset=self.approved('original'); scene=Path(self.t.name)/'scene.json'; studio.write(scene,{'description':'Portrait'})
  result=self.command('compile',self.w,'portrait',scene)
  ref=result['references'][0]; self.assertTrue(Path(ref['path']).is_absolute()); self.assertEqual(Path(ref['path']).read_bytes(),b'fixture')
  self.assertEqual(ref['sha256'],hashlib.sha256(b'fixture').hexdigest())
  (self.w/asset['path']).write_bytes(b'changed')
  for args in [('compile',self.w,'portrait',scene),('select',self.w,'portrait'),('export',self.w,'portrait',scene,Path(self.t.name)/'bundle'),('add',self.w,'face',self.f,'--refs',asset['id'])]:
   self.assertIn('Asset changed',self.command(*args,success=False))
  self.assertFalse((Path(self.t.name)/'bundle').exists()); self.assertEqual(len(studio.load(self.w)['assets']),1)

 def test_export_is_reusable_after_directory_move_and_refuses_overwrite(self):
  self.approved('original'); scene=Path(self.t.name)/'scene.json'; studio.write(scene,{'description':'Portrait','style_profile':'ruins-at-dusk'})
  original_manifest=(self.w/'manifest.json').read_bytes(); output=Path(self.t.name)/'export'
  self.command('export',self.w,'portrait',scene,output)
  moved=Path(self.t.name)/'moved'; shutil.move(str(output),str(moved))
  handoff=studio.read(moved/'handoff.json'); self.assertEqual((moved/'prompt.txt').read_text(encoding='utf-8').strip(),handoff['prompt'])
  for ref in handoff['references']:
   self.assertNotIn('\\',ref['path']); self.assertFalse(Path(ref['path']).is_absolute()); self.assertEqual(hashlib.sha256((moved/ref['path']).read_bytes()).hexdigest(),ref['sha256'])
  self.assertIn('already exists',self.command('export',self.w,'portrait',scene,moved,success=False))
  self.assertEqual((self.w/'manifest.json').read_bytes(),original_manifest)

 def test_text_only_export_has_no_claimed_attachments(self):
  self.approved('original'); output=Path(self.t.name)/'text-only'; scene=Path(self.t.name)/'scene.json'; studio.write(scene,{'description':'Portrait'})
  self.command('export',self.w,'portrait',scene,output,'--text-only')
  handoff=studio.read(output/'handoff.json'); self.assertEqual(handoff['references'],[]); self.assertFalse((output/'references').exists())
  self.assertIn('lower visual fidelity',handoff['prompt']); self.assertNotIn('REFERENCE ROLES:',handoff['prompt']); self.assertNotIn('supplied rendering reference',handoff['prompt'])

 def test_init_source_imports_anchor_immutably_without_candidate(self):
  workspace=Path(self.t.name)/'imported'; source_before=self.f.read_bytes(); identity_before=self.i.read_bytes()
  result=self.command('init',workspace,self.i,'--source',self.f)
  self.assertEqual(result['step'],'face'); self.assertEqual(result['assets'][0]['status'],'approved'); self.assertEqual(result['assets'][0]['role'],'original')
  self.assertEqual((workspace/result['assets'][0]['path']).read_bytes(),source_before)
  self.assertEqual(self.f.read_bytes(),source_before); self.assertEqual(self.i.read_bytes(),identity_before)
  self.assertEqual(studio.compile_prompt(result,'portrait',{})['references'][0]['id'],result['assets'][0]['id'])

 def test_bom_json_works_in_cli_identity_and_scene(self):
  identity=Path(self.t.name)/'bom-identity.json'; identity.write_text('{"name":"Mārta 老","features":{},"style":{}}',encoding='utf-8-sig')
  workspace=Path(self.t.name)/'bom'; self.command('init',workspace,identity)
  scene=Path(self.t.name)/'bom-scene.json'; scene.write_text('{"description":"Portrait"}',encoding='utf-8-sig')
  result=self.command('compile',workspace,'portrait',scene); self.assertIn('Portrait',result['prompt']); self.assertIn('Mārta 老',result['prompt'])

 def test_review_requires_explicit_acceptance_of_every_issue(self):
  asset=studio.add(self.w,'face',self.f); report=Path(self.t.name)/'review.json'
  studio.write(report,{'critical_failure':True,'critical_issues':[{'id':'cheek-side','description':'Scar is on the wrong cheek'},{'id':'age','description':'Apparent age is too young'}]})
  self.command('review',self.w,asset['id'],report)
  for options in [[],['--reason','continue'],['--accept-critical','cheek-side','--reason','Accept scar on wrong cheek'],['--accept-critical','cheek-side','age','--reason','I accept all issues']]:
   self.command('approve',self.w,asset['id'],*options,success=False)
   self.assertEqual(studio.load(self.w)['assets'][0]['status'],'candidate')
  result=self.command('approve',self.w,asset['id'],'--accept-critical','cheek-side','age','--reason','La usuaria acepta la cicatriz en la mejilla izquierda y la edad aparente.')
  self.assertEqual(result['assets'][0]['critical_acceptance']['issue_ids'],['age','cheek-side']); self.assertEqual(result['step'],'front')

 def test_metadata_critical_failure_blocks_bare_approval(self):
  asset=studio.add(self.w,'face',self.f,metadata={'critical_failure':True})
  with self.assertRaises(ValueError): studio.decide(self.w,asset['id'],True,reason='next')
  with self.assertRaises(ValueError): studio.decide(self.w,asset['id'],True,reason='approved',accept_critical=['metadata-critical'])
  result=studio.decide(self.w,asset['id'],True,reason='User accepts the scar on the left cheek.',accept_critical=['metadata-critical'])
  self.assertEqual(result['assets'][0]['status'],'approved')

 def test_clean_review_cannot_erase_known_critical_issue(self):
  asset=studio.add(self.w,'face',self.f); report=Path(self.t.name)/'review.json'
  studio.write(report,{'critical_failure':True,'critical_issues':[{'id':'scar','description':'Wrong scar side'}]}); studio.review(self.w,asset['id'],report)
  studio.write(report,{'critical_failure':False,'critical_issues':[]}); studio.review(self.w,asset['id'],report)
  with self.assertRaises(ValueError): studio.decide(self.w,asset['id'],True,reason='approved')

 def test_invalid_review_and_legacy_critical_requirements(self):
  asset=studio.add(self.w,'face',self.f); report=Path(self.t.name)/'review.json'
  studio.write(report,{'critical_failure':'true','critical_issues':[]})
  with self.assertRaises(ValueError): studio.review(self.w,asset['id'],report)
  with self.assertRaises(ValueError): studio.decide(self.w,asset['id'],True,critical=True,reason='User accepts the scar on the wrong side.')
  with self.assertRaises(ValueError): studio.decide(self.w,asset['id'],True)
  result=studio.decide(self.w,asset['id'],True,critical=True,reason='User accepts the scar on the wrong side.',accept_critical=['legacy-critical'])
  self.assertEqual(result['assets'][0]['status'],'approved')

 def test_source_auto_and_omission_restore_source_style_without_mutation(self):
  m=studio.load(self.w); m['identities']['1']['style']={'medium':'Ink wash'}; before=json.dumps(m,sort_keys=True)
  studio.compile_prompt(m,'portrait',{'style_profile':'ruins-at-dusk'})
  for profile in (None,'auto','source'):
   scene={} if profile is None else {'style_profile':profile}
   result=studio.compile_prompt(m,'portrait',scene); self.assertIsNone(result['style_profile']); self.assertIn('Ink wash',result['prompt'])
  self.assertEqual(json.dumps(m,sort_keys=True),before)

 def test_prompt_omits_source_paths_unknown_empty_facts_but_handoff_retains_provenance(self):
  m=studio.load(self.w); identity=m['identities']['1']; identity['features']={
   'age':{'value':'Elderly woman','status':'confirmed','source':'D:\\private\\anchor.png'},
   'eyes':{'value':'guess violet','status':'unknown'},'empty':{'value':'','status':'confirmed'},
   'image':{'value':'/private/anchor.png','status':'confirmed'},'hair':{'value':'Silver hair','status':'confirmed'}}
  identity['notes']=['/private/anchor.png']; result=studio.compile_prompt(m,'portrait',{'description':'Portrait'})
  self.assertIn('Elderly woman',result['prompt']); self.assertIn('Silver hair',result['prompt'])
  for forbidden in ('private','anchor.png','guess violet','"eyes"','"empty"','"image"'):
   self.assertNotIn(forbidden,result['prompt'])
  self.assertEqual(result['provenance']['identity'],identity)

 def test_explicit_reference_ids_are_approved_current_and_ordered(self):
  original=self.approved('original'); face=self.approved('face'); pending=studio.add(self.w,'front',self.f)
  result=studio.compile_prompt(studio.load(self.w),'portrait',{'reference_ids':[original['id']]},workspace=self.w)
  self.assertEqual([a['id'] for a in result['references']],[original['id']]); self.assertNotIn('reference_ids',result['prompt'])
  for refs in ([pending['id']],['missing'],[face['id'],face['id']]):
   with self.assertRaises(ValueError): studio.compile_prompt(studio.load(self.w),'portrait',{},reference_ids=refs)

 def test_standalone_finalizes_one_approved_scene_without_reference_pipeline(self):
  workspace=Path(self.t.name)/'standalone'; m=self.command('init',workspace,self.i,'--mode','standalone','--source',self.f)
  self.assertEqual(m['step'],'optional'); self.command('finalize',workspace,success=False)
  asset=self.command('add',workspace,'scene',self.f); self.command('finalize',workspace,success=False)
  self.command('approve',workspace,asset['id']); self.assertEqual(self.command('finalize',workspace)['step'],'complete')
  with self.assertRaises(ValueError): studio.advance(self.w)

 def test_nonhumanoid_profiles_do_not_add_hair_fingers_or_human_parts(self):
  m=studio.load(self.w); m['identities']['1']['features']={'anatomy':{'value':'Hairless stone quadruped with four clawless legs, no fingers and no humanoid face','status':'confirmed'}}
  for profile in ('ruins-at-dusk','lantern-noir'):
   result=studio.compile_prompt(m,'portrait',{'style_profile':profile}); prompt=result['prompt']
   self.assertIn('Hairless stone quadruped',prompt); self.assertIn('species anatomy',prompt)
   for forbidden in ('large readable hair locks','five fingers','human hands','matte skin','specific eye and facial geometry'):
    self.assertNotIn(forbidden,prompt)

 def test_prompt_uses_readable_facts_and_attachment_order_without_storage_metadata(self):
  original=self.approved('original'); face=self.approved('face'); m=studio.load(self.w)
  m['identities']['1']['features']={'hair':{'value':'Silver hair','status':'confirmed','source':'User description'},'body':{'value':'Short stature','status':'inferred'},'eyes':{'value':{'count':1,'color':'Amber'},'status':'confirmed'}}
  result=studio.compile_prompt(m,'portrait',{'description':'Quietly amused portrait','reference_ids':[original['id'],face['id']]})
  prompt=result['prompt']; self.assertIn('Hair (confirmed): Silver hair',prompt); self.assertIn('Body (inferred): Short stature',prompt); self.assertIn('Eyes count (confirmed): 1',prompt)
  self.assertIn('Description: Quietly amused portrait',prompt)
  self.assertLess(prompt.index('Reference image 1: original.'),prompt.index('Reference image 2: face.'))
  self.assertEqual([r['id'] for r in result['references']],[original['id'],face['id']])
  for forbidden in (original['id'],face['id'],original['path'],face['path'],'"value"','"status"','"features"','reference_ids','{','}'):
   self.assertNotIn(forbidden,prompt)
  self.assertEqual(result['provenance']['reference_ids'],[original['id'],face['id']])

 def test_face_prompt_preserves_single_eye_and_does_not_require_two(self):
  m=studio.load(self.w); m['identities']['1']['features']={'anatomy':{'value':'One-eyed robot with a single central amber sensor','status':'confirmed'}}
  prompt=studio.compile_prompt(m,'face',{})['prompt']
  self.assertIn('One-eyed robot with a single central amber sensor',prompt); self.assertIn('Preserve the canonical eye or sensor count',prompt)
  for forbidden in ('both eyes visible','two eyes','second eye'):
   self.assertNotIn(forbidden,prompt)

 def test_cli_style_reference_follows_identity_and_is_rendering_only(self):
  original=self.approved('original'); face=self.approved('face'); before=(self.w/'manifest.json').read_bytes()
  style=Path(self.t.name)/'style-example.png'; style.write_bytes(b'style-example'); scene=Path(self.t.name)/'style-scene.json'; studio.write(scene,{'description':'Portrait','style_profile':'ruins-at-dusk'})
  result=self.command('compile',self.w,'portrait',scene,'--refs',face['id'],original['id'],'--style-reference',style)
  refs=result['references']; self.assertEqual([r['id'] for r in refs[:2]],[face['id'],original['id']]); self.assertEqual(refs[-1]['role'],'style')
  self.assertEqual(refs[-1]['sha256'],hashlib.sha256(b'style-example').hexdigest()); self.assertEqual(Path(refs[-1]['path']),style.resolve())
  self.assertIn('Reference image 1: face.',result['prompt']); self.assertIn('Reference image 2: original.',result['prompt']); self.assertIn('Reference image 3: rendering style only.',result['prompt'])
  self.assertIn('Do not copy its character identity, anatomy, costume, pose or composition.',result['prompt'])
  self.assertNotIn(str(style),result['prompt']); self.assertNotIn(refs[-1]['id'],result['prompt']); self.assertIsNone(result['fidelity_note'])
  self.assertEqual(result['provenance']['reference_ids'],[face['id'],original['id']]); self.assertEqual(result['provenance']['style_reference']['sha256'],refs[-1]['sha256'])
  self.assertEqual((self.w/'manifest.json').read_bytes(),before); self.assertEqual(style.read_bytes(),b'style-example')

 def test_export_copies_style_reference_portably_with_identity(self):
  self.approved('original'); style=Path(self.t.name)/'style.webp'; style.write_bytes(b'rendering'); scene=Path(self.t.name)/'scene.json'; studio.write(scene,{'description':'Portrait','style_profile':'lantern-noir'})
  output=Path(self.t.name)/'style-export'; self.command('export',self.w,'portrait',scene,output,'--style-reference',style)
  moved=Path(self.t.name)/'moved-style-export'; shutil.move(str(output),str(moved)); handoff=studio.read(moved/'handoff.json')
  self.assertEqual([r['role'] for r in handoff['references']],['original','style'])
  for ref in handoff['references']:
   self.assertNotIn('\\',ref['path']); self.assertFalse(Path(ref['path']).is_absolute()); self.assertEqual(hashlib.sha256((moved/ref['path']).read_bytes()).hexdigest(),ref['sha256'])

 def test_style_only_reference_keeps_identity_fidelity_warning(self):
  style=Path(self.t.name)/'style.png'; style.write_bytes(b'rendering')
  result=studio.compile_prompt(studio.load(self.w),'portrait',{},style_reference=style)
  self.assertEqual([r['role'] for r in result['references']],['style']); self.assertEqual(result['provenance']['reference_ids'],[])
  self.assertIn('no visual identity reference',result['fidelity_note']); self.assertIn('lower visual fidelity',result['prompt']); self.assertNotIn('No visual references are attached',result['prompt'])

 def test_text_only_suppresses_style_reference_and_does_not_read_it(self):
  self.approved('original'); missing=Path(self.t.name)/'missing-style.png'; scene=Path(self.t.name)/'scene.json'; studio.write(scene,{'description':'Portrait'})
  output=Path(self.t.name)/'text-style'; self.command('export',self.w,'portrait',scene,output,'--style-reference',missing,'--text-only')
  handoff=studio.read(output/'handoff.json'); self.assertEqual(handoff['references'],[]); self.assertNotIn('style_reference',handoff['provenance']); self.assertFalse((output/'references').exists())
  self.assertNotIn('Reference image',handoff['prompt']); self.assertIn('lower visual fidelity',handoff['fidelity_note'])

 def test_missing_style_reference_rejects_compile_and_export(self):
  scene=Path(self.t.name)/'scene.json'; studio.write(scene,{'description':'Portrait'}); missing=Path(self.t.name)/'missing.png'; output=Path(self.t.name)/'missing-style-export'
  self.command('compile',self.w,'portrait',scene,'--style-reference',missing,success=False)
  self.command('export',self.w,'portrait',scene,output,'--style-reference',missing,success=False)
  self.assertFalse(output.exists())

 def test_style_changed_between_compile_and_copy_is_rejected(self):
  style=Path(self.t.name)/'style.png'; style.write_bytes(b'original-style'); output=Path(self.t.name)/'tampered-export'; real_compile=studio.compile_prompt
  def change_after_compile(*args,**kwargs):
   result=real_compile(*args,**kwargs); style.write_bytes(b'tampered-style'); return result
  with patch.object(studio,'compile_prompt',side_effect=change_after_compile):
   with self.assertRaisesRegex(ValueError,'Asset changed during export'):
    studio.export(self.w,'portrait',{},output,style_reference=style)
  self.assertFalse((output/'handoff.json').exists())

 def test_style_example_does_not_persist_or_replace_character_facts(self):
  m=studio.load(self.w); m['identities']['1']['style']={'medium':'Original ink wash'}; m['identities']['1']['features']={'anatomy':{'value':'Elderly one-eyed robot in plain navy overalls','status':'confirmed'}}
  before=json.dumps(m,sort_keys=True); style=Path(self.t.name)/'style.png'; style.write_bytes(b'rendering')
  for profile in ('ruins-at-dusk','lantern-noir','source'):
   styled=studio.compile_prompt(m,'portrait',{'style_profile':profile},style_reference=style)
   self.assertIn('Elderly one-eyed robot in plain navy overalls',styled['prompt']); self.assertNotIn('Original ink wash',styled['prompt']); self.assertEqual(styled['references'][-1]['role'],'style')
  restored=studio.compile_prompt(m,'portrait',{}); self.assertIn('Original ink wash',restored['prompt']); self.assertEqual(restored['references'],[])
  self.assertEqual(json.dumps(m,sort_keys=True),before)

 def test_style_transfer_can_explicitly_preserve_source_pose_and_composition(self):
  self.approved('original'); style=Path(self.t.name)/'style.png'; style.write_bytes(b'rendering')
  scene={'description':'Apply the selected rendering while preserving the original source pose and composition.','pose':'Keep the exact source pose','framing':'Keep the original source framing','style_profile':'ruins-at-dusk'}
  result=studio.compile_prompt(studio.load(self.w),'portrait',scene,style_reference=style)
  prompt=result['prompt']; self.assertIn('Keep the exact source pose',prompt); self.assertIn('Keep the original source framing',prompt)
  self.assertIn('Preserve its pose or composition when the scene explicitly requests that element; otherwise follow the scene request.',prompt)
  self.assertIn('Choose action, pose or camera only where unspecified',prompt)
  self.assertNotIn('its pose and composition do not prescribe this image',prompt)
  self.assertIn('rendering style only. Use only its rendering treatment. Do not copy its character identity, anatomy, costume, pose or composition.',prompt)

 def test_named_profiles_use_neutral_header_instead_of_forced_anime(self):
  for profile in ('ruins-at-dusk','lantern-noir'):
   prompt=studio.compile_prompt(studio.load(self.w),'portrait',{'style_profile':profile})['prompt']
   self.assertTrue(prompt.startswith('Generate exactly one character image.')); self.assertNotIn('Generate exactly one original anime image',prompt)
   self.assertNotIn('default this original design',prompt)

 def test_photo_source_transfer_preserves_likeness_without_forcing_anime(self):
  self.approved('original'); m=studio.load(self.w); m['identities']['1']['style']={'medium':'Photographic rendering'}
  source=studio.compile_prompt(m,'portrait',{'style_profile':'source','description':'Keep the source photograph likeness and expression.'})['prompt']
  self.assertIn('Photographic rendering',source); self.assertNotIn('anime',source.lower())
  for phrase in ('preserve the source facial silhouette, relative feature size and spacing, and markings','Preserve the source expression unless an expression change is explicitly requested','Rendering simplification changes planes and shading, not identity geometry','only when an explicit redesign is requested'):
   self.assertIn(phrase,source)
  transfer=studio.compile_prompt(m,'portrait',{'style_profile':'lantern-noir','expression':'Quiet amusement'})['prompt']
  self.assertNotIn('anime',transfer.lower()); self.assertIn('Expression: Quiet amusement',transfer); self.assertIn('preserve the source facial silhouette',transfer)

 def test_identity_geometry_comes_from_source_not_style_reference(self):
  self.approved('original'); style=Path(self.t.name)/'rendering.png'; style.write_bytes(b'rendering')
  prompt=studio.compile_prompt(studio.load(self.w),'portrait',{},style_reference=style)['prompt']
  self.assertIn('Reference image 1: original. Use for canonical identity and design.',prompt)
  self.assertIn('Reference image 2: rendering style only.',prompt); self.assertIn('Never use it for facial geometry.',prompt)
  self.assertIn('Identity references determine the target geometry, not rendering-only examples.',prompt)

 def test_source_likeness_does_not_require_face_or_human_anatomy(self):
  self.approved('original'); m=studio.load(self.w); m['identities']['1']['features']={'anatomy':{'value':'Faceless stone quadruped with no eyes, no mouth and no human limbs','status':'confirmed'}}
  prompt=studio.compile_prompt(m,'portrait',{'style_profile':'lantern-noir'})['prompt']
  self.assertIn('Faceless stone quadruped with no eyes, no mouth and no human limbs',prompt)
  self.assertIn('For subjects with a face, preserve',prompt); self.assertIn('never add a face or human parts to a subject without them',prompt)
  for forbidden in ('both eyes visible','five fingers','human hands','give the subject a face'):
   self.assertNotIn(forbidden,prompt)

 def test_anime_default_is_only_a_conditional_original_design_fallback(self):
  m=studio.load(self.w); prompt=studio.compile_prompt(m,'concept',{})['prompt']
  self.assertTrue(prompt.startswith('Generate exactly one character image.')); self.assertIn('If no rendering treatment is specified, default this original design to deliberate 2D Japanese anime illustration.',prompt)
  m['identities']['1']['style']={'medium':'Watercolor'}
  self.assertNotIn('anime',studio.compile_prompt(m,'portrait',{})['prompt'].lower())

 def test_source_scene_transfer_uses_original_anchor_and_preserves_monochrome_layout(self):
  original=self.approved('original'); face=self.approved('face'); before=(self.w/'manifest.json').read_bytes()
  scene={'description':'Transfer the rendering of the supplied black-and-white photograph with its plain gray backdrop.','style_profile':'ruins-at-dusk','preserve_source_scene':True}
  result=studio.compile_prompt(studio.load(self.w),'portrait',scene); prompt=result['prompt']
  self.assertEqual(result['provenance']['source_scene_reference_id'],original['id']); self.assertEqual([r['id'] for r in result['references']],[face['id'],original['id']])
  self.assertIn('Reference image 2: original.',prompt); self.assertIn('source scene anchor for background, layout, framing, pose, subject placement and palette',prompt)
  self.assertIn('black-and-white or grayscale when present',prompt); self.assertIn('do not colorize a monochrome source or tint a gray backdrop',prompt)
  self.assertIn('Keep plain backgrounds plain, with no added scenery or atmospheric effects',prompt); self.assertIn('Do not reframe, crop or reposition',prompt)
  self.assertIn('Scene preservation takes priority over profile defaults',prompt); self.assertNotIn('fix identity and design only',prompt)
  self.assertNotIn('Choose action, pose or camera only where unspecified',prompt); self.assertNotIn('100%',prompt); self.assertNotIn('pixel-identical',prompt)
  self.assertNotIn('Preserve source scene:',prompt); self.assertEqual((self.w/'manifest.json').read_bytes(),before)

 def test_new_scene_false_or_omitted_keeps_composition_control(self):
  self.approved('original'); base={'description':'A new scene in a woodland clearing','style_profile':'ruins-at-dusk','framing':'Wide full-body composition'}
  omitted=studio.compile_prompt(studio.load(self.w),'scene',base)
  explicit=studio.compile_prompt(studio.load(self.w),'scene',{**base,'preserve_source_scene':False})
  self.assertEqual(omitted['prompt'],explicit['prompt']); self.assertIn('Wide full-body composition',explicit['prompt'])
  self.assertIn('Choose action, pose or camera only where unspecified',explicit['prompt']); self.assertNotIn('Scene preservation takes priority',explicit['prompt'])
  self.assertNotIn('source_scene_reference_id',explicit['provenance'])

 def test_source_scene_requires_actual_identity_attachment_not_style_or_text_only(self):
  style=Path(self.t.name)/'style.png'; style.write_bytes(b'rendering'); scene={'description':'Preserve the photo scene','preserve_source_scene':True}
  for options in ({},{'style_reference':style}):
   with self.assertRaisesRegex(ValueError,'requires an attached identity image'):
    studio.compile_prompt(studio.load(self.w),'portrait',scene,**options)
  self.approved('original')
  with self.assertRaisesRegex(ValueError,'requires an attached identity image'):
   studio.compile_prompt(studio.load(self.w),'portrait',scene,text_only=True,style_reference=style)

 def test_source_scene_style_example_cannot_supply_background_or_palette(self):
  self.approved('original'); style=Path(self.t.name)/'style.png'; style.write_bytes(b'rendering'); scene=Path(self.t.name)/'scene.json'
  studio.write(scene,{'description':'Keep the supplied photograph scene','style_profile':'lantern-noir','preserve_source_scene':True})
  output=Path(self.t.name)/'preserved-scene'; self.command('export',self.w,'portrait',scene,output,'--style-reference',style)
  handoff=studio.read(output/'handoff.json'); self.assertEqual([r['role'] for r in handoff['references']],['original','style'])
  self.assertIn('It supplies no background, layout, framing, lighting or palette for this transfer',handoff['prompt'])
  self.assertIn('Rendering-only examples supply no scene content',handoff['prompt']); self.assertEqual(handoff['provenance']['source_scene_reference_id'],handoff['references'][0]['id'])

 def test_source_scene_flag_is_boolean_and_general_template_does_not_enable_it(self):
  self.approved('original')
  for invalid in (None,'auto','true','false',0,1,[]):
   with self.subTest(value=invalid):
    with self.assertRaisesRegex(ValueError,'must be a boolean'):
     studio.compile_prompt(studio.load(self.w),'portrait',{'preserve_source_scene':invalid})
  schema=studio.read(studio.ROOT/'templates/scene.schema.json'); self.assertEqual(schema['properties']['preserve_source_scene']['type'],'boolean')
  template=studio.read(studio.ROOT/'templates/scene.json'); self.assertIs(template.get('preserve_source_scene',False),False)

 def test_source_scene_preservation_cannot_override_neutral_technical_references(self):
  self.approved('original')
  for task in ('face','front','body_sheet','head_sheet','head_left','body_back'):
   with self.subTest(task=task):
    with self.assertRaisesRegex(ValueError,'not technical neutral references'):
     studio.compile_prompt(studio.load(self.w),task,{'preserve_source_scene':True})
    prompt=studio.compile_prompt(studio.load(self.w),task,{'preserve_source_scene':False})['prompt']
    self.assertIn('neutral diffuse light, plain light background',prompt); self.assertNotIn('Scene preservation takes priority',prompt)

 def test_fixed_ruins_transfer_exports_real_source_and_bundled_example(self):
  original=self.approved('original')
  style=studio.ROOT/'assets/styles/limona-ruins-at-dusk.png'
  out=Path(self.t.name)/'fixed-transfer'
  studio.export(self.w,'style_transfer',{'style_profile':'ruins-at-dusk','preserve_source_scene':True},out,style_reference=style)
  handoff=studio.read(out/'handoff.json')
  self.assertEqual([r['role'] for r in handoff['references']],['original','style'])
  self.assertEqual(handoff['provenance']['prompt_recipe'],'templates/ruins-source-transfer.txt')
  self.assertEqual(handoff['provenance']['source_scene_reference_id'],original['id'])
  for ref in handoff['references']:
   self.assertEqual(hashlib.sha256((out/ref['path']).read_bytes()).hexdigest(),ref['sha256'])
  self.assertEqual(handoff['prompt'],(studio.ROOT/'templates/ruins-source-transfer.txt').read_text(encoding='utf-8').strip())

 def test_fixed_transfer_preserves_explicit_changes_and_confirmed_identity_facts(self):
  self.approved('original'); m=studio.load(self.w)
  m['identities']['1']['features']={'eyes':{'value':'one amber eye','status':'confirmed'},'unseen_detail':{'value':'blue scar','status':'unknown'}}
  result=studio.compile_prompt(m,'style_transfer',{'style_profile':'ruins-at-dusk','preserve_source_scene':True,'expression':'Preserve the mouth opening and visible teeth'},self.w,style_reference=studio.ROOT/'assets/styles/limona-ruins-at-dusk.png')
  self.assertEqual(result['provenance']['prompt_recipe'],'templates/ruins-source-transfer.txt')
  self.assertIn('one amber eye',result['prompt']); self.assertIn('Preserve the mouth opening and visible teeth',result['prompt']); self.assertNotIn('blue scar',result['prompt'])

 def test_different_style_reference_does_not_claim_bundled_transfer_recipe(self):
  self.approved('original'); other=Path(self.t.name)/'custom-style.png';other.write_bytes(b'custom visual example')
  result=studio.compile_prompt(studio.load(self.w),'style_transfer',{'style_profile':'ruins-at-dusk','preserve_source_scene':True},self.w,style_reference=other)
  self.assertNotIn('prompt_recipe',result['provenance']);self.assertNotIn('Image 2 is Limona',result['prompt'])

 def test_fixed_transfer_keeps_inferred_notes_provisional(self):
  self.approved('original');m=studio.load(self.w)
  m['identities']['1']['features']={'scar':{'value':'possible hidden cheek scar','status':'inferred'},'eyes':{'value':'amber','status':'confirmed'}}
  result=studio.compile_prompt(m,'style_transfer',{'style_profile':'ruins-at-dusk','preserve_source_scene':True},self.w,style_reference=studio.ROOT/'assets/styles/limona-ruins-at-dusk.png')
  self.assertIn('provisional',result['prompt']);self.assertIn('inferred',result['prompt']);self.assertIn('possible hidden cheek scar',result['prompt'])
  self.assertNotIn('Additional confirmed identity facts:',result['prompt'])

 def test_pose_reference_exports_between_identity_and_style_without_mutating_identity(self):
  self.approved('original');before=studio.load(self.w);pose=Path(self.t.name)/'pose.png';pose.write_bytes(b'pose fixture')
  scene=Path(self.t.name)/'pose-scene.json';studio.write(scene,{'description':'Retain the original room','style_profile':'ruins-at-dusk','preserve_source_scene':True,'pose':'Recline diagonally, bend both knees, touch one ankle','camera':'Match the requested low angle'})
  output=Path(self.t.name)/'pose-handoff'
  self.command('export',self.w,'scene',scene,output,'--pose-reference',pose,'--style-reference',studio.ROOT/'assets/styles/limona-ruins-at-dusk.png')
  result=studio.read(output/'handoff.json');self.assertEqual([r['role'] for r in result['references']],['original','pose_guide','style'])
  self.assertEqual(result['provenance']['pose_reference']['sha256'],hashlib.sha256(pose.read_bytes()).hexdigest())
  self.assertEqual(studio.load(self.w),before);self.assertNotIn('prompt_recipe',result['provenance'])
  self.assertIn('Keep the source environment',result['prompt']);self.assertIn('pose guide only',result['prompt']);self.assertIn('Do not copy its identity',result['prompt'])
  self.assertIn('Match the requested low angle',result['prompt']);self.assertNotIn('Do not reframe, crop or reposition the subject.',result['prompt'])
  for ref in result['references']:self.assertEqual(hashlib.sha256((output/ref['path']).read_bytes()).hexdigest(),ref['sha256'])

 def test_explicit_pose_or_camera_without_guide_bypasses_source_locked_recipe(self):
  self.approved('original');style=studio.ROOT/'assets/styles/limona-ruins-at-dusk.png'
  for change in ({'pose':'Turn over the shoulder'},{'camera':'Low angle from waist height'}):
   result=studio.compile_prompt(studio.load(self.w),'scene',{'style_profile':'ruins-at-dusk','preserve_source_scene':True,**change},self.w,style_reference=style)
   self.assertNotIn('prompt_recipe',result['provenance']);self.assertIn(next(iter(change.values())),result['prompt'])
   self.assertIn('Preserve unspecified composition features',result['prompt'])

 def test_text_only_omits_pose_image_and_does_not_read_unavailable_file(self):
  result=studio.compile_prompt(studio.load(self.w),'scene',{'pose':'Lean on one elbow'},text_only=True,pose_reference=Path(self.t.name)/'unavailable-pose.png')
  self.assertEqual(result['references'],[]);self.assertNotIn('pose_reference',result['provenance']);self.assertIn('Lean on one elbow',result['prompt'])
  self.assertNotIn('pose guide only',result['prompt']);self.assertNotIn('Pose plan:',result['prompt'])

 def test_pose_only_reference_does_not_claim_a_visual_identity_source(self):
  pose=Path(self.t.name)/'pose.png';pose.write_bytes(b'pose fixture');m=studio.load(self.w);m['identities']['1']['features']={'body':'six-legged bronze robot'}
  result=studio.compile_prompt(m,'scene',{'description':'Cross a bridge'},pose_reference=pose)
  self.assertEqual([r['role'] for r in result['references']],['pose_guide']);self.assertIn('no visual identity reference',result['fidelity_note'])
  self.assertIn('six-legged bronze robot',result['prompt']);self.assertIn('not appearance',result['fidelity_note'])
  self.assertNotIn('No visual references are attached',result['prompt']);self.assertEqual(result['provenance']['reference_ids'],[])

 def test_pose_guide_cannot_override_neutral_technical_layout(self):
  pose=Path(self.t.name)/'pose.png';pose.write_bytes(b'pose fixture')
  with self.assertRaisesRegex(ValueError,'fixed neutral layouts'):studio.compile_prompt(studio.load(self.w),'front',{},pose_reference=pose)
  out=Path(self.t.name)/'invalid-technical'
  with self.assertRaisesRegex(ValueError,'fixed neutral layouts'):studio.export(self.w,'body_sheet',{},out,pose_reference=pose)
  self.assertFalse(out.exists())

 def test_missing_pose_reference_rejects_export_before_creating_handoff(self):
  self.approved('original');before=studio.load(self.w);out=Path(self.t.name)/'missing-pose-export'
  with self.assertRaises(FileNotFoundError):studio.export(self.w,'scene',{},out,pose_reference=Path(self.t.name)/'missing.png')
  self.assertFalse(out.exists());self.assertEqual(studio.load(self.w),before)

 def test_external_pose_guide_does_not_turn_approved_pose_snapshot_into_a_second_guide(self):
  self.approved('front');snapshot=self.approved('pose');self.approved('face');original=self.approved('original')
  pose=Path(self.t.name)/'new-pose.png';pose.write_bytes(b'new pose guide')
  result=studio.compile_prompt(studio.load(self.w),'action',{'preserve_source_scene':True,'pose':'Bend both knees'},self.w,pose_reference=pose)
  self.assertEqual([r['role'] for r in result['references']].count('pose_guide'),1)
  self.assertIn(snapshot['id'],[r['id'] for r in result['references']]);self.assertIn('it does not prescribe posture',result['prompt'])
  self.assertEqual(result['provenance']['source_scene_reference_id'],original['id'])

 def test_source_scene_automatically_keeps_original_with_multiple_approved_views(self):
  original=self.approved('original');self.approved('face');self.approved('front');self.approved('body_sheet')
  result=studio.compile_prompt(studio.load(self.w),'scene',{'preserve_source_scene':True},self.w)
  self.assertIn(original['id'],[r['id'] for r in result['references']]);self.assertEqual(result['provenance']['source_scene_reference_id'],original['id'])
