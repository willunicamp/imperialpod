import json,glob,sys
ROOT=sys.argv[1]
idx={}
for f in glob.glob(ROOT+'/**/*.json',recursive=True):
    try: d=json.load(open(f))
    except: continue
    if isinstance(d,dict) and 'name' in d: idx.setdefault(d['name'],f)
def flat(name):
    d=json.load(open(idx[name]))
    if d.get('inherits'):
        b=flat(d['inherits']); b.update(d); d=b
    return d
ESUN='/home/will/.var/app/com.bambulab.BambuStudio/config/BambuStudio/user/1582130162/filament/base/eSUN PLA Basic @Bambu Lab A1 0.4 nozzle.json'
SLOTS=[("1_pla_preto","Bambu PLA Basic @BBL A1","#161616"),
       ("2_pla_cinza_escuro","Generic PLA @BBL A1","#5E6266"),
       ("3_pla_vermelho",None,"#C1271D"),
       ("4_petg_cinza_chumbo","Generic PETG @BBL A1","#3B3E42"),
       ("5_petg_preto","Generic PETG @BBL A1","#101010"),
       ("6_petg_branco","Generic PETG @BBL A1","#F2F2F2")]
for fn,name,cor in SLOTS:
    d=json.load(open(ESUN)) if name is None else flat(name)
    d.pop('inherits',None); d['filament_colour']=[cor]; d['from']='User'
    json.dump(d,open(fn+'.json','w'),indent=1)
    print(fn,d['name'],d.get('filament_type'),d.get('nozzle_temperature'))
