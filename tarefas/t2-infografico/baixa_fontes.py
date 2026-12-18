import json, subprocess, urllib.request, urllib.parse, os, sys
FAM = {
 "SourceSerif4":"ofl/sourceserif4","EBGaramond":"ofl/ebgaramond","Literata":"ofl/literata",
 "CrimsonPro":"ofl/crimsonpro","Fraunces":"ofl/fraunces","PlayfairDisplay":"ofl/playfairdisplay",
 "DMSerifDisplay":"ofl/dmserifdisplay","Inter":"ofl/inter","IBMPlexSans":"ofl/ibmplexsans",
 "WorkSans":"ofl/worksans","Manrope":"ofl/manrope","PublicSans":"ofl/publicsans","Archivo":"ofl/archivo",
 "BarlowCondensed":"ofl/barlowcondensed","Oswald":"ofl/oswald","IBMPlexMono":"ofl/ibmplexmono",
 "JetBrainsMono":"ofl/jetbrainsmono","SpaceMono":"ofl/spacemono","BebasNeue":"ofl/bebasneue",
 "Syne":"ofl/syne","Orbitron":"ofl/orbitron",
}
dest="/srv/triatlo/assets/t2/fontes"
for fam,path in FAM.items():
    r=subprocess.run(["gh","api",f"repos/google/fonts/contents/{path}"],capture_output=True,text=True)
    if r.returncode!=0: print("FALHOU",fam,r.stderr[:200]); continue
    items=json.loads(r.stdout)
    d=os.path.join(dest,fam); os.makedirs(d,exist_ok=True)
    n=0
    for it in items:
        nm=it["name"]
        if nm.endswith(".ttf") or nm in ("OFL.txt","LICENSE.txt"):
            # static families: keep it reasonable — skip nothing, fonts are small
            url=it["download_url"]
            urllib.request.urlretrieve(url, os.path.join(d,nm)); n+=1
    print(fam,n)
