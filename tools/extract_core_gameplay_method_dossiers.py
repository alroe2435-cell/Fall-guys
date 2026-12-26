#!/usr/bin/env python3
import argparse, json, re
from pathlib import Path
TARGETS = {
 'FallGuysCharacterController': ['Update','LateUpdate','FixedUpdate','UpdateGravity','InferAnimationState','HandleCollision','WasCollisionLandingFromJump','ApplyPushingVelocity','CalculateMovingObjectInheritedVelocity','OnCollisionEnter','OnCollisionStay','OnCollisionExit','ResetToDefaultState'],
 'MotorAgent': ['Update','RequestStateChange','CanGetResource','CanGetResources','OnStateBegin','OnStateEnd','RegisterWaitingState','SetResourceOwner','RecalculateMotorFunctionStatesSignature'],
 'MotorFunctionMovement': ['Start','OnUpdate','FixedUpdate','CanMove','GetTargetVelocity','ApplyNormalMovement','ApplyMovementDirect','UpdateVelocityDirect','DetermineNewVelocity','ModifyTargetVelocityOnCurrentSurface','UpdateVelocity','SlowToStop','GetVelocityScaleCurve'],
 'MotorFunctionJump': ['CanJump','get_JumpForce'],
 'MotorFunctionDiveStateDive': ['Begin','End','UpdateState','FixedUpdate','Dive'],
 'MotorFunctionGrab': ['get_CanPerformGrabAction','set_IsPerformingGrabAction','StartGrabCooldown','OnUpdate','FixedUpdate','CheckValidGrabTarget','IsValidTarget']}
def parse_methods(s):
 h=list(re.finditer(r'^Method: (.+)$',s,re.M))
 for i,m in enumerate(h):
  yield m.group(1).strip(),s[m.end():h[i+1].start() if i+1<len(h) else len(s)].strip()
def main():
 p=argparse.ArgumentParser(); p.add_argument('--isil-root',type=Path,required=True); p.add_argument('--out',type=Path,required=True); a=p.parse_args()
 if not a.isil_root.is_dir(): raise SystemExit('ISIL root missing: '+str(a.isil_root))
 a.out.mkdir(parents=True,exist_ok=True); catalog=[]; chosen=[]; missing=[]
 for typ,wanted in TARGETS.items():
  fs=list(a.isil_root.rglob(typ+'.txt'))
  if len(fs)!=1: raise SystemExit('Expected one '+typ+'.txt, found '+str(len(fs)))
  methods=list(parse_methods(fs[0].read_text(encoding='utf-8',errors='replace'))); byname={}
  for sig,body in methods:
   m=re.search(r'([A-Za-z_][A-Za-z0-9_]*)\\s*(?:\\([^\\n]*\\))$',sig); name=m.group(1) if m else sig.split('(')[0].split()[-1]
   byname.setdefault(name,[]).append((sig,body))
   dis=body.split('ISIL:')[0]; il=body.split('ISIL:')[-1] if 'ISIL:' in body else ''
   catalog.append({'type':typ,'signature':sig,'has_disassembly':'Disassembly:' in body,'has_isil':'ISIL:' in body,'disassembly_lines':len(re.findall(r'(?m)^\\s+\\S',dis)),'isil_rows':len(re.findall(r'(?m)^\\s+\\d+\\s+',il))})
  for name in wanted:
   if name not in byname: missing.append(typ+'.'+name)
   for sig,body in byname.get(name,[]): chosen.append((typ,sig,body))
 (a.out/'core-gameplay-method-catalog.json').write_text(json.dumps(catalog,indent=2),encoding='utf-8')
 out=['# Core gameplay method dossiers','', '**Native disassembly and ISIL evidence only; not reconstructed C# or a playable build.**','', 'The selected method bodies are preserved from the supplied Windows x64 IL2CPP binary. ISIL may contain unresolved control flow. No gameplay constants or formulas are invented.','', 'Types scanned: '+str(len(TARGETS)), 'Methods catalogued: '+str(len(catalog)), 'Selected method bodies: '+str(len(chosen)), 'Missing requested methods: '+str(len(missing)), '']
 for typ,sig,body in chosen: out += ['## '+typ+'.'+sig,'','```text',body,'```','']
 if missing: out += ['## Missing requested methods','']+['- '+x for x in missing]+['']
 (a.out/'CORE-GAMEPLAY-METHOD-DOSSIERS.md').write_text('\\n'.join(out),encoding='utf-8')
 summary={'status':'METHOD_EVIDENCE_EXTRACTED_NOT_SOURCE_RECONSTRUCTED','types_scanned':len(TARGETS),'methods_catalogued':len(catalog),'selected_method_bodies':len(chosen),'missing_requested_methods':missing,'limitations':['Windows x64 native disassembly only','ISIL is evidence, not original C# source','Unity Editor import, compilation, gameplay and APK build are not performed']}
 (a.out/'method-dossier-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8'); print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
