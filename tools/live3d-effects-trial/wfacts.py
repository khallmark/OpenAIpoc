import re,glob,sys
S="".join(open(f,errors="ignore").read() for f in glob.glob(sys.argv[1]+"/**/*",recursive=True) if __import__("os").path.isfile(f))
for w in "HEAVY_LAUNCHER_HE_MISSILE HEAVY_LAUNCHER_AG_MISSILE HEAVY_LAUNCHER_IN_MISSILE MINILAUNCHER_HE_MISSILE VORTEX_MINE DIMENSION_MISSILE DEVASTATOR_CANNON DISRUPTOR_GUN MEGAPOL_AP_GRENADE MEGAPOL_SMOKE_GRENADE INCENDIARY_GRENADE".split():
    for m in re.finditer("AEQUIPMENTTYPE_"+w+"<",S):
        b=S[m.start():m.start()+9000]
        if "<damage_type>" in b[:7000]:
            print(w,{t:(re.findall(r"<%s>(.*?)</%s>"%(t,t),b) or ["-"])[0] for t in("damage_type","damage","explosion_graphic","explosion_depletion_rate","guided")}); break
