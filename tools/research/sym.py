import sys,subprocess,bisect
F=sys.argv[1]
out=subprocess.run(['readelf','-sW','--dyn-syms',F],capture_output=True,text=True).stdout
s=[]
for l in out.splitlines():
    p=l.split()
    if len(p)>=8 and p[3] in('FUNC','NOTYPE') and p[1]!='00000000':
        s.append((int(p[1],16)&~1,int(p[2]),p[7]))
s.sort(); a=[x[0] for x in s]
for t in sys.argv[2:]:
    t=int(t,16); i=bisect.bisect_right(a,t)-1
    print(hex(t), s[i][2], f"+0x{t-s[i][0]:x}", f"(size {s[i][1]})", "next:", s[i+1][2] if i+1<len(s) else "-")
