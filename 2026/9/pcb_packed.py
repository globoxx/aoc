"""Two-phase deterministic PCB solver, with packed constraint states.
N/E/S/W = 1/2/4/8. Requires no third-party modules.
"""
from pathlib import Path
from time import perf_counter
import sys

MASK = {'#':0,'.':15,'|':5,'-':10,'F':6,'7':12,'L':3,'J':9}
TRANSLATE = bytes(MASK.get(chr(i),255) for i in range(256))
COST = (0,0,0,11,0,2,5,0,0,13,3,0,7,0,0,0)
DEG = tuple(i.bit_count() for i in range(16))
BITS = tuple(tuple(b for b in (1,2,4,8) if m & b) for m in range(16))
NEIGH = tuple(tuple((b if m & rev else 0) | ((b << 4) if m != 15 and m & rev else 0) for m in range(16)) for b,rev in ((1,4),(2,8),(4,1),(8,2)))
# 0: no work; -1: inconsistent; positive: final shape mask.
ACTION = tuple(-1 if r & ~a or DEG[a]<2 or DEG[r]>2 else 0 if a==r else r if DEG[r]==2 else a if DEG[a]==2 else 0 for r in range(16) for a in range(16))
RESOLVED = tuple(DEG[s>>4]==2 for s in range(256))
STATE_COST = tuple(COST[s>>4] for s in range(256))
OPP = (0,4,8,0,1,0,0,0,2)
BYTE_NEIGH = tuple(bytes(t[m] if m<16 else 0 for m in range(256)) for t in NEIGH)
UNKNOWN_HIGH = bytes(240 if m==15 else 0 for m in range(256))
KNOWN_HIGH = bytes((m<<4) if m<15 else 0 for m in range(256))
INVALID = bytes(1 if ACTION[s]<0 and s else 0 for s in range(256))
ACTIVE = bytes(1 if ACTION[s]>0 else 0 for s in range(256))


def solve(lines, *, verify=False, packed=True, selective=True, contract=False, fast_init=False, bulk=False, dedup=False):
    """Return part1, part2, stats; report if deductions are insufficient."""
    t0=perf_counter()
    h,w=len(lines),len(lines[0]); stride=w+2
    if not w or any(len(row)!=w for row in lines): raise ValueError('Nonrectangular board')
    border=bytes(stride)
    raw=border+b''.join(b'\0'+row.encode('ascii').translate(TRANSLATE)+b'\0' for row in lines)+border
    if max(raw)>15: raise ValueError('Unknown tile')
    n=len(raw); cells=[p for p,m in enumerate(raw) if m]; total=len(cells)
    state=bytearray(n) if packed else [0]*n
    delta=(0,-stride,1,0,stride,0,0,0,-1)
    direction={-stride:1,1:2,stride:4,-1:8}
    tn,te,ts,tw=NEIGH; pending=[]
    if bulk:
        # Bulk byte-wise operations implemented by CPython's native routines.
        # The 4 neighbor states occupy distinct bits in every byte.
        bn,be,bs,bw=BYTE_NEIGH
        v=(int.from_bytes(raw.translate(bn),'little') << (8*stride)) | (int.from_bytes(raw.translate(be),'little') >> 8) | (int.from_bytes(raw.translate(bs),'little') >> (8*stride)) | (int.from_bytes(raw.translate(bw),'little') << 8)
        ri=int.from_bytes(raw,'little')
        v=(v&ri)|(v&int.from_bytes(raw.translate(UNKNOWN_HIGH),'little'))|int.from_bytes(raw.translate(KNOWN_HIGH),'little')
        state=bytearray(v.to_bytes(n,'little')) if packed else list(v.to_bytes(n,'little'))
        states=bytes(state)
        if b'\x01' in states.translate(INVALID): raise ValueError('Invalid initial constraints')
        # A non-obstruction with no connections is also invalid.
        if any(not state[p] for p in cells): raise ValueError('Isolated trace')
        pending=[p for p,a in enumerate(states.translate(ACTIVE)) if a]
    elif fast_init:
        # Known cells already have their final state; check them at the end.
        for p in cells:
            m=raw[p]
            if m!=15:
                state[p]=m*17
                continue
            s=tn[raw[p-stride]]|te[raw[p+1]]|ts[raw[p+stride]]|tw[raw[p-1]]
            state[p]=s
            if ACTION[s]: pending.append(p)
    else:
        for p in cells:
            m=raw[p]
            s=tn[raw[p-stride]]|te[raw[p+1]]|ts[raw[p+stride]]|tw[raw[p-1]]
            a=s&m; r=m if m!=15 else s>>4
            if r&~a or DEG[a]<2 or DEG[r]>2: raise ValueError('Invalid initial constraints')
            s=(r<<4)|a; state[p]=s
            if ACTION[s]: pending.append(p)
    pops1=0
    while pending:
        p=pending.pop(); pops1+=1
        s=state[p]; chosen=ACTION[s]
        if not chosen: continue
        if chosen<0: raise ValueError('Phase 1 contradiction')
        state[p]=chosen*17
        for bit in BITS[(s&15)^(s>>4)]:
            q=p+delta[bit]; rev=OPP[bit]
            old=state[q]
            new=old|(rev<<4) if chosen&bit else old&~rev
            state[q]=new
            if (not selective or ACTION[new]) and new!=old and (not dedup or not ACTION[old]): pending.append(q)
    part1=0; unknown=[]
    for p in cells:
        s=state[p]; cost=STATE_COST[s]
        if cost: part1+=cost*(p//stride+1000*(p%stride-1))
        else: unknown.append(p)
    t1=perf_counter()
    # The optional contraction walks each forced path once from its endpoint.
    # Only the two endpoint entries remain relevant after phase 1.
    mate=list(range(n)); edges=0; forbidden=0
    if contract:
        # All resolved vertices have degree two; all remaining ones degree 0 or 1.
        # Walk only from degree-one vertices, marking the other endpoint in mate.
        for p in unknown:
            r=state[p]>>4
            if not r or mate[p]!=p: continue
            q=p+delta[r]; back=OPP[r]; edges+=1
            while RESOLVED[state[q]]:
                b=(state[q]>>4)^back
                if b not in (1,2,4,8): raise ValueError('Invalid required path')
                q+=delta[b]; back=OPP[b]; edges+=1
                if edges>=total: raise ValueError('Premature cycle')
            if state[q]>>4 != back: raise ValueError('Invalid endpoint')
            mate[p]=q; mate[q]=p
        expected=total-len(unknown)+sum((state[p]>>4)!=0 for p in unknown)//2
        if edges!=expected:
            if unknown: raise ValueError('Closed component')
            # Fully solved in phase 1; verify below even if verify=False.
            edges=total; verify=True
    else:
        for p in cells:
            r=state[p]>>4
            if r&2:
                q=p+1; u,v=mate[p],mate[q]
                if u==q and edges!=total-1: raise ValueError('Premature cycle')
                mate[u],mate[v]=v,u; edges+=1
            if r&4:
                q=p+stride; u,v=mate[p],mate[q]
                if u==q and edges!=total-1: raise ValueError('Premature cycle')
                mate[u],mate[v]=v,u; edges+=1
    def forbid_closure(u,v):
        nonlocal forbidden
        if edges>=total-1: return
        b=direction.get(v-u,0)
        if b and state[u]&b and not state[u]&(b<<4):
            state[u]&=~b; state[v]&=~OPP[b]
            if not selective or ACTION[state[u]]: pending.append(u)
            if not selective or ACTION[state[v]]: pending.append(v)
            forbidden+=1
    for p in unknown:
        if state[p]>>4: forbid_closure(p,mate[p])
    pops2=0
    while pending:
        p=pending.pop(); pops2+=1
        s=state[p]; chosen=ACTION[s]
        if not chosen: continue
        if chosen<0: raise ValueError('Phase 2 contradiction')
        a,r=s&15,s>>4
        if chosen==r:
            for b in BITS[a^r]:
                q=p+delta[b]; state[p]&=~b; state[q]&=~OPP[b]
                if not selective or ACTION[state[q]]: pending.append(q)
        else:
            for b in BITS[a^r]:
                q=p+delta[b]; rev=OPP[b]
                if not state[p]&b or DEG[state[q]>>4]>=2: raise ValueError('Invalid required edge')
                state[p]|=b<<4; state[q]|=rev<<4
                u,v=mate[p],mate[q]
                if u==q and edges!=total-1: raise ValueError('Premature cycle')
                mate[u],mate[v]=v,u; edges+=1
                if not selective or ACTION[state[q]]: pending.append(q)
                forbid_closure(u,v)
    if edges!=total or any(not RESOLVED[state[p]] for p in unknown): raise ValueError('Propagation insufficient')
    part2=part1+sum(STATE_COST[state[p]]*(p//stride+1000*(p%stride-1)) for p in unknown)
    t2=perf_counter()
    if verify or fast_init:
        # Independent validation: check degree, reciprocal edges and all original clues,
        # then walk exactly one circuit using the direction of arrival.
        for p in cells:
            r=state[p]>>4
            if DEG[r]!=2 or (raw[p]!=15 and r!=raw[p]): raise ValueError('Invalid final shape')
            for b in BITS[r]:
                if not state[p+delta[b]]&(OPP[b]<<4): raise ValueError('Asymmetric edge')
        start=cells[0]; b=BITS[state[start]>>4][0]; p=start+delta[b]; count=1
        while p!=start and count<total:
            b=(state[p]>>4)^OPP[b]; p+=delta[b]; count+=1
        if p!=start or count!=total: raise ValueError('Not a single loop')
    t3=perf_counter()
    return part1,part2,dict(unknown=len(unknown),pops1=pops1,pops2=pops2,forbidden=forbidden,phase1=t1-t0,phase2=t2-t1,verification=t3-t2,total=t3-t0)

if __name__=='__main__':
    lines = (Path(__file__).parent / "input.txt").read_text().splitlines()
    a,b,stats=solve(lines,bulk=True,packed=False,verify='--no-verify' not in sys.argv)
    print('Part 1:',a,'\nPart 2:',b)
    for k,v in stats.items(): print(f'{k}: {v:.6f}s' if isinstance(v,float) else f'{k}: {v:,}')
