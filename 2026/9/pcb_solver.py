"""Bit-parallel phase 1; constant-time endpoint tracking in phase 2. Python 3."""
from pathlib import Path
from time import perf_counter
from operator import mul
import re,sys
from pcb_packed import MASK,TRANSLATE,COST,DEG,BITS,OPP,ACTION,RESOLVED,STATE_COST,BYTE_NEIGH,UNKNOWN_HIGH,KNOWN_HIGH,INVALID,ACTIVE
COST_BYTES=bytes(STATE_COST)
UNKNOWN_PATTERN=re.compile(b'['+b''.join(re.escape(bytes([s])) for s in range(1,256) if not RESOLVED[s])+b']')
E_PATTERN=re.compile(b'['+b''.join(re.escape(bytes([s])) for s in range(256) if s&32)+b']')
S_PATTERN=re.compile(b'['+b''.join(re.escape(bytes([s])) for s in range(256) if s&64)+b']')

def transpose8(x, masks):
    for k,m in zip((7,14,28),masks):
        t=(x^(x>>k))&m; x^=t^(t<<k)
    return x

def solve(lines, *, verify=False, bitparallel=True, contract=True, fastcost=2, dense=True, walkfast=True, max_rounds=32):
    t0=perf_counter(); h,w=len(lines),len(lines[0]); s=w+2
    if not w or any(len(row)!=w for row in lines): raise ValueError('Nonrectangular board')
    border=bytes(s)
    raw=border+b''.join(b'\0'+row.encode('ascii').translate(TRANSLATE)+b'\0' for row in lines)+border
    if max(raw)>15: raise ValueError('Unknown tile')
    n=len(raw); total=n-raw.count(0)
    if not total: raise ValueError('Empty board')
    delta=(0,-s,1,0,s,0,0,0,-1); direction={-s:1,1:2,s:4,-1:8}
    bn,be,bs,bw=BYTE_NEIGH
    v=(int.from_bytes(raw.translate(bn),'little') << (8*s)) | (int.from_bytes(raw.translate(be),'little') >> 8) | (int.from_bytes(raw.translate(bs),'little') >> (8*s)) | (int.from_bytes(raw.translate(bw),'little') << 8)
    ri=int.from_bytes(raw,'little')
    v=(v&ri)|(v&int.from_bytes(raw.translate(UNKNOWN_HIGH),'little'))|int.from_bytes(raw.translate(KNOWN_HIGH),'little')
    states=v.to_bytes(n,'little')
    if b'\x01' in states.translate(INVALID) or states.count(0)!=raw.count(0): raise ValueError('Invalid initial constraints')
    rounds=0;pops1=0;fallback=False
    if dense:
        length=(n+7)//8*8
        masks=tuple(int.from_bytes(m.to_bytes(8,'little')*(length//8),'little') for m in (0x00AA00AA00AA00AA,0x0000CCCC0000CCCC,0x00000000F0F0F0F0))
        trans=transpose8(v,masks).to_bytes(length,'little')
        a=[int.from_bytes(trans[i::8],'little') for i in range(4)]
        r=[int.from_bytes(trans[i::8],'little') for i in range(4,8)]
        live=a[0]|a[1]|a[2]|a[3]
        while True:
            a0,a1,a2,a3=a;r0,r1,r2,r3=r
            r01=r0&r1;r23=r2&r3;ru=r0|r1;rv=r2|r3
            a01=a0&a1;a23=a2&a3;au=a0|a1;av=a2|a3
            rtwo=r01|r23|(ru&rv);rthree=(r01&rv)|(r23&ru)
            atwo=a01|a23|(au&av);athree=(a01&av)|(a23&au)
            if live&~atwo or rthree or any(ri&~ai for ai,ri in zip(a,r)):raise ValueError('Contradiction')
            atwo &= ~athree
            f0,f1,f2,f3=(rtwo&(ai^ri) for ai,ri in zip(a,r))
            q0,q1,q2,q3=(atwo&(ai^ri) for ai,ri in zip(a,r))
            if not (f0|f1|f2|f3|q0|q1|q2|q3):break
            a=[a0&~(f0|(f2<<s)),a1&~(f1|(f3>>1)),a2&~(f2|(f0>>s)),a3&~(f3|(f1<<1))]
            r=[r0|q0|(q2<<s),r1|q1|(q3>>1),r2|q2|(q0>>s),r3|q3|(q1<<1)];rounds+=1
            if rounds>=max_rounds: fallback=True;break
        trans=bytearray(length)
        for i,b in enumerate(a+r):trans[i::8]=b.to_bytes(length//8,'little')
        states=transpose8(int.from_bytes(trans,'little'),masks).to_bytes(length,'little')[:n];state=list(states)
    elif bitparallel:
        lane=int.from_bytes(b'\x01'*n,'little'); live=int.from_bytes(raw.translate(bytes(1 if x else 0 for x in range(256))),'little')
        a=v&(lane*15); r=(v>>4)&(lane*15)
        l1,l2,l4,l8=lane,lane*2,lane*4,lane*8; sh=8*s-2
        def mirror(x):
            return ((x&l1)>>sh)|((x&l2)<<10)|((x&l4)<<sh)|((x&l8)>>10)
        while True:
            r0=r&lane;r1=(r>>1)&lane;r2=(r>>2)&lane;r3=(r>>3)&lane
            a0=a&lane;a1=(a>>1)&lane;a2=(a>>2)&lane;a3=(a>>3)&lane
            r01=r0&r1;r23=r2&r3;ru=r0|r1;rv=r2|r3
            a01=a0&a1;a23=a2&a3;au=a0|a1;av=a2|a3
            rtwo=r01|r23|(ru&rv);rthree=(r01&rv)|(r23&ru)
            atwo=a01|a23|(au&av);athree=(a01&av)|(a23&au)
            if (live&~atwo) or rthree or r&~a: raise ValueError('Contradiction')
            undecided=a^r
            forbid=undecided&(rtwo*15); require=undecided&((atwo&~athree)*15)
            if not (forbid|require): break
            a &= ~(forbid|mirror(forbid)); r |= require|mirror(require); rounds+=1
            if rounds>=max_rounds: fallback=True;break
        states=(a|(r<<4)).to_bytes(n,'little'); state=list(states)
    if fallback or not (dense or bitparallel):
        if b'\x01' in states.translate(INVALID) or states.count(0)!=raw.count(0):raise ValueError('Contradiction')
        state=list(states);pending=[p for p,a in enumerate(states.translate(ACTIVE)) if a]
        while pending:
            p=pending.pop();pops1+=1;st=state[p];chosen=ACTION[st]
            if chosen<0: raise ValueError('Contradiction')
            if not chosen: continue
            state[p]=chosen*17
            for bit in BITS[(st&15)^(st>>4)]:
                q=p+delta[bit];rev=OPP[bit];old=state[q];new=old|(rev<<4) if chosen&bit else old&~rev
                state[q]=new
                if ACTION[new] and new!=old:pending.append(q)
        states=bytes(state)
    unknown=[m.start() for m in UNKNOWN_PATTERN.finditer(states)]
    if fastcost==2:
        weights=None; costs=states.translate(COST_BYTES)
        part1=sum(y*sum(costs[y*s:(y+1)*s]) for y in range(1,h+1))+1000*sum((x-1)*sum(costs[x::s]) for x in range(1,w+1))
    elif fastcost:
        weights=[y+1000*(x-1) for y in range(h+2) for x in range(s)]
        part1=sum(map(mul,states.translate(COST_BYTES),weights))
    else:
        weights=None;part1=sum(STATE_COST[st]*(p//s+1000*(p%s-1)) for p,st in enumerate(state) if STATE_COST[st])
    t1=perf_counter();mate=list(range(n));edges=0;forbidden=0;pending=[]
    if contract:
        if walkfast:
            turn=tuple(sum(delta[b] for b in BITS[st>>4]) if RESOLVED[st] else None for st in range(256))
            for p in unknown:
                r=state[p]>>4
                if not r or mate[p]!=p:continue
                step=delta[r];q=p+step;edges+=1
                while (offset:=turn[state[q]]) is not None:
                    step+=offset;q+=step;edges+=1
                if state[q]>>4!=direction[-step]:raise ValueError('Invalid endpoint')
                mate[p]=q;mate[q]=p
        else:
            for p in unknown:
                r=state[p]>>4
                if not r or mate[p]!=p:continue
                q=p+delta[r];back=OPP[r];edges+=1
                while RESOLVED[state[q]]:
                    b=(state[q]>>4)^back
                    if b not in (1,2,4,8):raise ValueError('Invalid required path')
                    q+=delta[b];back=OPP[b];edges+=1
                    if edges>=total:raise ValueError('Premature cycle')
                if state[q]>>4!=back:raise ValueError('Invalid endpoint')
                mate[p]=q;mate[q]=p
        expected=total-len(unknown)+sum((state[p]>>4)!=0 for p in unknown)//2
        if edges!=expected:
            if unknown:raise ValueError('Closed component')
            edges=total;verify=True
    else:
        for pattern,d in ((E_PATTERN,1),(S_PATTERN,s)):
            for m in pattern.finditer(states):
                p=m.start();q=p+d;u,v=mate[p],mate[q]
                if u==q and edges!=total-1:raise ValueError('Premature cycle')
                mate[u],mate[v]=v,u;edges+=1
    def forbid_closure(u,v):
        nonlocal forbidden
        if edges>=total-1:return
        b=direction.get(v-u,0)
        if b and state[u]&b and not state[u]&(b<<4):
            state[u]&=~b;state[v]&=~OPP[b]
            if ACTION[state[u]]:pending.append(u)
            if ACTION[state[v]]:pending.append(v)
            forbidden+=1
    for p in unknown:
        if state[p]>>4:forbid_closure(p,mate[p])
    pops2=0
    while pending:
        p=pending.pop();pops2+=1;st=state[p];chosen=ACTION[st]
        if chosen<0:raise ValueError('Phase 2 contradiction')
        if not chosen:continue
        a,r=st&15,st>>4
        if chosen==r:
            for b in BITS[a^r]:
                q=p+delta[b];state[p]&=~b;state[q]&=~OPP[b]
                if ACTION[state[q]]:pending.append(q)
        else:
            for b in BITS[a^r]:
                q=p+delta[b];rev=OPP[b]
                if not state[p]&b or DEG[state[q]>>4]>=2:raise ValueError('Invalid required edge')
                state[p]|=b<<4;state[q]|=rev<<4;u,v=mate[p],mate[q]
                if u==q and edges!=total-1:raise ValueError('Premature cycle')
                mate[u],mate[v]=v,u;edges+=1
                if ACTION[state[q]]:pending.append(q)
                forbid_closure(u,v)
    if edges!=total or any(not RESOLVED[state[p]] for p in unknown):raise ValueError('Propagation insufficient')
    part2=part1+sum(STATE_COST[state[p]]*(weights[p] if weights else p//s+1000*(p%s-1)) for p in unknown)
    t2=perf_counter()
    if verify:
        start=next(p for p,m in enumerate(raw) if m)
        for p,m in enumerate(raw):
            if not m:continue
            r=state[p]>>4
            if DEG[r]!=2 or (m!=15 and r!=m):raise ValueError('Invalid final shape')
            for b in BITS[r]:
                if not state[p+delta[b]]&(OPP[b]<<4):raise ValueError('Asymmetric edge')
        b=BITS[state[start]>>4][0];p=start+delta[b];count=1
        while p!=start and count<total:
            b=(state[p]>>4)^OPP[b];p+=delta[b];count+=1
        if p!=start or count!=total:raise ValueError('Not a single loop')
    t3=perf_counter()
    return part1,part2,dict(unknown=len(unknown),rounds=rounds,pops1=pops1,pops2=pops2,forbidden=forbidden,phase1=t1-t0,phase2=t2-t1,verification=t3-t2,total=t3-t0)
if __name__=='__main__':
    lines = (Path(__file__).parent / "input.txt").read_text().splitlines()
    a,b,stats=solve(lines,verify='--no-verify' not in sys.argv)
    print('Part 1:',a,'\nPart 2:',b)
    for k,v in stats.items(): print(f'{k}: {v*1000:.3f} ms' if isinstance(v,float) else f'{k}: {v:,}')
