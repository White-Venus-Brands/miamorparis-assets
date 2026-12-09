import numpy as np, math, json, sys
from seg import chunks
LINES = {
1: ["In 1926, Paris banned a perfume.","Not because it smelled bad.","Because no one could forget the person wearing it.","Élise, a young perfumer, made it for one man.","Henri.","But Henri was marrying someone else.","The night before the wedding, she gave him the bottle.","\"Wear it tomorrow.\"","At the wedding, the bride leaned in close…","…and froze.","Then every guest turned to look at him.","A week later, police sealed Élise's shop.","The formula vanished.","100 years later. Delhi.","Riya finds an old bottle in her nani's almirah.","The label says: É.","She sprays it once.","Her phone buzzes. Unknown number:","\"Take it off. Now.\"","Part 2 tomorrow.","You don't need a lost formula to be remembered.","Comment SCENT for the quiz."],
2: ["Previously: a banned perfume, a frozen bride, and a text:","\"Take it off. Now.\"","Riya didn't take it off.","She replied: \"Who is this?\"","\"Someone who knows what really happened at that wedding.\"","Paris, 1926. The bride didn't freeze because of Henri.","She froze because she knew that scent.","The bride was Élise's sister.","She took off her veil…","…and walked out.","Henri's father, the police chief, blamed Élise.","He shut her shop and sent her far away.","Delhi. Riya asks her nani about the bottle.","\"It was my nani's. She sailed from Paris…","to Pondicherry.\"","Élise was Riya's great-great-grandmother.","\"I'm outside.\"","At the gate stood a man in a hat.","Part 3 tomorrow.","Every family has a scent story. Start yours.","Comment SCENT for the quiz."],
3: ["Previously: Élise's lost bottle, a family secret… and a man at Riya's gate.","He took off his hat.","\"I'm Théo. Henri was my great-grandfather.\"","\"How did you get my number?\"","\"Your society WhatsApp group.\"","\"I moved in next door. Last night, I smelled it from my balcony.\"","\"Sorry about the text. Whoever smells it never forgets the wearer.\"","\"I didn't want you to waste it on a stranger.\"","Then he gave her a letter Henri never sent.","\"Élise, I wore it so the whole room would know who I loved.\"","\"Not her. You.\"","Henri never found her.","But 100 years later, the scent found its way home.","So Riya sprayed it once more.","This time, she didn't take it off.","The end.","Find the scent they'll remember.","Comment SCENT for the quiz."]}
def w(s): return len(s.replace('"','').replace('…',''))+ (8 if '1926' in s or '100' in s else 0)
def align(fn, lines):
    C,T = chunks(fn); M=len(C); K=len(lines)
    ch=[w(l) for l in lines]; tot=C[-1][1]-C[0][0]; rate=tot/sum(ch)
    INF=1e18; dp=np.full((K+1,M+1),INF); bk=np.zeros((K+1,M+1),int); dp[0][0]=0
    for k in range(K):
        for s in range(M):
            if dp[k][s]>=INF: continue
            for e in range(s+1,M+1):
                if K-k-1 > M-e: break
                if k==K-1 and e!=M: continue
                d=C[e-1][1]-C[s][0]; exp=rate*ch[k]
                gap = (C[e][0]-C[e-1][1]) if e<M else 0.5
                cost=math.log(max(d,0.05)/exp)**2 - 0.15*min(gap,0.8)
                if dp[k][s]+cost<dp[k+1][e]: dp[k+1][e]=dp[k][s]+cost; bk[k+1][e]=s
    e=M; res=[]
    for k in range(K,0,-1):
        s=bk[k][e]; res.append((C[s][0],C[e-1][1])); e=s
    res=res[::-1]; return res,T
if __name__=="__main__":
    out={}
    for p in (1,2,3):
        res,T=align(f"p{p}.mp3",LINES[p]); out[p]=dict(T=T,lines=[(l,s,e) for l,(s,e) in zip(LINES[p],res)])
        print("PART",p,T)
        for l,(s,e) in zip(LINES[p],res): print(f"{s:6.2f}-{e:6.2f} ({e-s:4.2f}s, {w(l)/(e-s):4.1f}c/s) {l}")
    json.dump(out,open("align.json","w"),ensure_ascii=False,indent=0)
