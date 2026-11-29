import re,sys
t={'passed':0,'failed':0,'skipped':0,'xfailed':0,'error':0,'errors':0}
files=0;bad=[]
for l in open(sys.argv[1],encoding='utf-8'):
    if '|' not in l: continue
    files+=1
    for n,k in re.findall(r'(\d+) (passed|failed|skipped|xfailed|errors?)',l): t[k]+=int(n)
    if re.search(r'failed|error',l) or not re.search(r'passed',l): bad.append(l.strip())
print(files,'files',t); print('\n'.join(bad))
