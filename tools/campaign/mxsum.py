import json,glob,sys,os
for t in sys.argv[1:]:
    print(t); S=K=0
    for f in sorted(glob.glob(os.path.expanduser(f'~/runs/mx-{t}/*/results.jsonl'))):
        for l in open(f):
            r=json.loads(l); print('  ',f.split('/')[-2],r['result_kind'],r['outcome'],r['started_with'],'->',r['survivors'],r['mission_type'],r['seconds'],r['reason'])
            S+=r['started_with'];K+=r['survivors'] or 0
    print('  total',S,'->',K)
