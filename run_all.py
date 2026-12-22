"""Runs everything in the right order: python3 run_all.py"""
import os,subprocess,sys,time
H=os.path.dirname(os.path.abspath(__file__))
for s in ('get_shares_data','tests','tests_extra','tests_new','tests_review','tests_books','tests_more','check','check_books','check_more','figures','countries','verify_book'):
    t=time.time(); r=subprocess.run([sys.executable,os.path.join(H,s+'.py')],capture_output=True,text=True,cwd=H)
    print(f'{s:16} {"ok" if r.returncode==0 else "FAILED"}  {time.time()-t:5.1f} s',flush=True)
    if s in('check','check_books','check_more'): open(os.path.join(H,'results',s+'.txt'),'w',encoding='utf-8').write(r.stdout)
    if s=='verify_book' or r.returncode: print(r.stdout[-6000:],r.stderr[-3000:])
    if r.returncode: raise SystemExit(1)
