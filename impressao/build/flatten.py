import json,os,sys,glob
ROOT=sys.argv[1]  # profiles/BBL
idx={}
for f in glob.glob(ROOT+'/**/*.json',recursive=True):
    try: d=json.load(open(f))
    except: continue
    if isinstance(d,dict) and 'name' in d: idx.setdefault(d['name'],f)
def flat(name):
    d=json.load(open(idx[name]))
    if d.get('inherits'):
        base=flat(d['inherits']); base.update(d); d=base
    return d
def out(name,fn,**over):
    d=flat(name); d.pop('inherits',None); d.update(over)
    json.dump(d,open(fn,'w'),indent=1); return d
m=out('Bambu Lab A1 0.4 nozzle','machine.json')
p=out('0.20mm Standard @BBL A1','process.json')
print(m.get('type'),p.get('type'),len(m),len(p))
for k in ('sparse_infill_density','wall_loops','enable_support','support_type','brim_type','curr_bed_type','top_shell_layers','bottom_shell_layers'):
    print(k,p.get(k),m.get(k) if k=='curr_bed_type' else '')
f=flat('Generic PETG @BBL A1'); print('petg', f.get('type'), f.get('filament_type'), f.get('nozzle_temperature'), f.get('textured_plate_temp'), f.get('filament_colour'))
f=flat('Bambu PLA Basic @BBL A1'); print('pla', f.get('filament_type'), f.get('filament_colour'),f.get('textured_plate_temp'))
