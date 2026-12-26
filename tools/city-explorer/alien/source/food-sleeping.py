"""The Food Chamber and Sleeping Chamber pods of the Alien Dimension city.

    blender -b --factory-startup -P alien/source/food-sleeping.py

Writes alien/models/food-sleeping.glb. Lengths are map units with y up, as in
the GLB; the baker stretches heights by sqrt(3/2). Everything is computed here,
so the file holds no original art.

The UFOpaedia plates set the look: a wrinkled four-lobed sack with a band of
pores and red veins on a rooted foot, and an orange husk crowned with bulbs.
The city's sprites set size and turn. Both show one side only. The far side
repeats what is known.

The bake copies the paint under every quad, with a border, and stores equal
rectangles once. So half a turn of paint goes round each pod twice, every quad
covers whole texels, and the four Sleeping pods share theirs. Only the roots
differ between the halves.

Craft stop at every face, so each pod keeps the outline it had before. FOOD,
SLEEP and FOOT hold that outline, measured on the first models. Ridges reach
it and the detail is cut into it."""

import base64
import math
import random
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
SHEET = 1024, 1024
WIDE = 10  # Texels across a quad. Its height is 4 or 12, which bakes tightest.
TAU = 2 * math.pi
LEVEL = 16 / math.sqrt(1.5)


def outline(sides, unit, text):
    """Radii in rows of equal height, each once round from x towards z."""
    return np.frombuffer(base64.b85decode(text), np.uint8).reshape(-1, sides) / unit


# Every 2 map units up from the ground, 36 to a turn.
FOOD = outline(36, 10, (
    '0000000000000000000000000000000000000000000000000000000009C50s{mD1qB5K1Ox*E0s#O30000000000Bq1RqBP1jwBqb&$C@Lo<'
    'DJLT&CMG8(B_bgtCMG2)CnP2%I5adiHa0XhH#s*tJwZD>J3BWxI5;>rI5jjlH#j>#J~}%$NlHpeN=ZmcO-@WsQBqM-QB6%vOifEnOiM~kOiWHt'
    'PfkuvTwGgQTw7dPU0z*UT2xqEUteHeUS3^ZU0hvVU0GLFR90GBW@ct(WMgDyXJ}?&URYaWW@%|@XlG?+W@cz;Wno%cSy*6XY;bOEYiet5aB*p2'
    'WNBz=X>fCKaBXaCZg6mMY-wd@W@Ke#a(H)kb8>Wdd3kSYb9s1laCUoocy@GkcX@evc64=jb#rWJeu061eS3U>gMxv7fP#X9fr5mDfq#8|fP#X8'
    'gMom4e|~*?jEaeeg@lHPi;a(qh>3=Xj*pFuiin1XiHeJjj*EkXhlPiXm6Vc^kB*R%l$V*2jf{wgl$e*5lai2;l9ZK~l#Pdmhl!1ro}QhWnwgoL'
    'pP-<Vj*pItmZ71bot&DRoSvVcmx_yxjF6O^rl_W+qoSmysH&%$la!X2ps1^<sHUW)rl_f@oQsi~mzbTSudlAHtg5W9u(GeFpP8Pgt+KMQu&%7F'
    'uCTGOq?VeapP{F$wzaggvaz$Zwzsyit)-@}wz{~twzadgwY9gmv#6=7sjIHDyt%lzxVX5vxxBr%w6L$WyuiJ?ySlo%y1BZ%y|%Hiv9h+g!M(e?'
    'yuH1=y}`u2w6nIm#KghAzP`V|y}Z7{#J;t)v$wm!#=^h8z`?=4!p6$Jx4OT=$;rmTz{11Bz`(-B$-=m`y1c;0%ErUO#KpwI#mddbyS&22&dtik'
    '#Ky<R#KgzS&B(j9xxvQE&B?~a$H~XW$j;HozP-iG($LMx$jQsf$H&Uf(9glPyTr=R(9Fol%FN5j%h1%zzQDxH)zi?-%goNr%F4{p)6v4Zyur%S'
    '($34v&Ckxv&eGS>$;8Lc*wxa`&d|}&&CSo!*3ien!Nkqg)zQz-(bLh-(bn43%F4^q+u7C9(bLt_(a_S?+0@L-$Hvgu+0@d~)YsM1)Y;wI)6&$~'
    '-rU&L)z;b9)YH`2+}hUD(9qS}+t<|9*V@?D*W2LW+u7RQ;osZX*xB6L*VfqE-{0BR*VWwK-rCpL+1%RL+TP;g+}Yma<l^1h+S}gT+S%LQ;^E)c'
    ')!pIY-Q3#R+S=ON-QnZm+}GdY;^N@l+}+&V+uYvZ;NaiZ)7{|U*4NwE)zZ`1+}qvX+}PgU-rL;W+t=3C+1uUP+1=mS*xuaR#KFnR%gfBq%gWZ='
    '-q_sT+RVnw&Cbux&dtim(%RhD*WB6Fy|TE!#LURRw!P5T*VftB)xos5zs1hV!@jn-%h%P?&ehb>xwE#nzsbP4u)4|0$;!*i%f7U@x5CTDytuNq'
    '$H~dW#K*_Tu&bt{tFo)5sIs)Qw6(OgwY09Pq^Pm5rl_p3v$M0Zva+(WkB*IujFFCwkdTm-nVOlFl9G~;jf{|xj*pR$kdl>`n3j@{b#--hb#`@i'
    'c6N4peSdv?d3bnuczAescXxMpcX)bye0q3xS6EnAR#sP8T3K3JU0YpSTU%ROT3J|FSz1|HSy)<ISz1_E0000000000000000RjUA1Ox;F0|Np9'
    '00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    '00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    '00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    '000000000000000000000000000000000000000000000'))
SLEEP = outline(36, 10, (
    '00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    '00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'
    '00000Bqk{^GBPVCBqJjtBO@XrAtNIvC@(TBDJLW&BO)UsBO)RrI66K>PDnpHI5speFfcJPH8V3eIYv%GJUcfwHZw3UGcYwZNKaH)UszC2M?pP1'
    'KuAD7Lq$eQO;%r4QcFceLOni6Mm|DCRb**wZfs^@Sx-+@XKZ0wPf}W9W@v3}WnfrUQdnqhWM5NJV{vwPczAPeW?EWmad2^GSzBy#b$4}la&Bi{'
    'U~F=5ac^N*Zg_ZkczJhtab#t5b8>WXWNLPKcX)PpczAJUWpQ(Jb8}~7d3||%d3t$#d}?cXbaQujZE$^id3twwd3=0qY;<vSczSPcfq#8}eSdy`'
    'fOdI)dU|_&d3t|-eSUm?et&><c6@hzeSmy<g@1j6frEj8go1^Me|LL{gMx#BfP#R6fPsX7gNc87eujpFiGzHCg@%HJiHVMedT?`yjERVWfQ5vH'
    'fP;yNj)i@AeT$BYkc)zah>3)UkC2jtetLR{l97&tf{2KTg^7=llYf7HevOinmXeH(jgE_umYJ4>h>(nsn3$A~i;awpjggj_nTm{wiIkd|o|=@E'
    'la!R0ouHtLjF*?0p`e_Yl#`N^l$f2Mp`MwLlb)fWqn?|anVOrOqo=5vl$f2PsHLHunwgoJnw_JjsHUEjnW3krsH2~ro}Qngr>d=|nwX}nt*NG>'
    'o}HeZo}s6zt*N1(o~Es;s-~l&qoSjws;#f9p`WF$udAn|qM@Urqot~>udAe^rLVEBtEi`^r>Cf<tgo}NrJ$*_u&$}5r>3T+sHd#2v#+F}rmV8C'
    't*WZ3si~@|t*^DOq@Jg<vaqYDsi~-`s;aKAwXC3|r?9oLudA!8s;jK4uCceXsh^~_wy~|MtE#E1tgEiEx2&U}sJFMXu&b@DtF5i6tF^ecuBNTI'
    'wz93OtgNc7t*foHxwfmNsI$1WtEjH8t*@`Cs<pScu&T7Vx3Q<FuCA=EuB)uIxVW>it+Keaq@}O1ud%SJsj|4bud2DZwXC72uduGLu&b)Ewz{*f'
    'x4O5nrm3*9u(7eNs<61budBMbw5zABu&}SOu&t}GwY#ybw!F5nt*x)Iv9YkOud}ziv8=ecw6U$Mud%VQt*frHwY#;cvAVRgudA%Fv9YYFud}(m'
    'v8%bewy~|Nt+BANs;IBBx4pQiu)Vjlu&b`Jv9YbFthBnmuBo`ZxU#ORud%VQt*NfGy1uriufV&suB@@Lv9hwMtF^kkuc))UwzaLSv9YnSv8=AO'
    'y1urhuE4vsrlzv8v9hzOr?9!Xv8AuNw6LbDvazwTvaPDHxxKimu)n&rprx|0v9YtPrmncUu&T7XwWyz~vaqqRvaP4BxV^covA?*nr>d~9v9YkM'
    'tFXAZvaGhew5p`6uduMNu&t}GxV*Qjvc0#kt*NQ7udt`4uCcefr=GaEv#+eDrmwHBtE;ZDwY;vOv%Ivjsivi^r>mr-s;;%VqnWI^v#h6~p{l2;'
    'sHv*1w7R9AuDP_ZqN1s#nWw3!rK_>Ctf8&5uc)D<r=pjntEr`{vb3wBuC}tQk(sHQji9QblbEEfudTAIqL`4Ks+WkHs-TsarLC>2u&}0{g^s0^'
    'h?=IDijkeDtgEf0n~sK<rjmq}rkIJ6ou{m-t*V`tfr_1vf{~q)gpZq|qobprmxzOvoQ{H!osNZ%m!PAgq@tRUW^{>kWO#~qYH@>>mzS57f@@`b'
    'h;?Ooigjmkd5)HsmzITbTwGvPQd(kSVPtK4f`NZ|Zev?pU|3gOVqIKhW^#dlgL`aaP*74*Qd3q^P+C}9S5Q@1Tvkm`Qc_Y<RZ&n_SX)<2Pgh%4'
    'Dk>%&At59xD=H-=8x<TQDJm)|CL9<bCMqi`B_$pa79%Mu'))
# The crown's distance from the fan point, every 3 degrees up, 72 to a turn.
CROWN_AT = outline(72, 10, (
    'r>Cy5va_+Vv9htUv$C$LsI0KGxVyWzva+(Vw!6K!v#_tIr>d>7vaztSv9YkRvaqeHsI0KGxVyc-y0x>jx4gf-xU{jXrKYa1v9htTv9YnTvaznJsI'
    '9QHxVpNww6d<Swz|8wv9GPCsH?58v9YkQv9YkRvahYGsjaZIxVyc+y0x;ix4XW)xU{gWsj089v9htTva+(WvaqhLtFE!Nxw^W!xvr|VxVpNywXv<'
    'MtE;ZCu(7eRv9YnSv9GSJtgf-Oxw^c*y0){kw!6N(xV5pZt*)=Hu(7hUva_?Zv97JHuCTMVxx2i*x~i$Rw!6EzwzILWt*)-Fud%YSv9hwVu&%DIu'
    'CTMVxVpW-yR@*dw!FW)xVE#fv9PbNu(7nXva__av8}GKu(P$dyS=}_x~QhMxxT%-x3#peudlAHt+BJRva_?Yudc7Ku(P$dxV*o?yRogYx4po;y12'
    'Env$C<Tu(P$ava__bv9GYQvbDCkyuZP~xu>SMzQDk}xwo~mvaztLs<N}Pv9hzWuduPPvbDCjyT8G~x~!<RxxK=^yt=ovw6d|Vv9!0du(P$bv$3+X'
    'w6(aqzQM!4xu&JJy}!c1yt%iuv$L|QtFyGSv9h$Yv9YqVv$eOny}`r4xvsIdxxT}}zr4A&wzRdhwzs&jt+ThcwzRgkwYIvwz{JA7wXCqVy~4!8zP'
    '!1%wY0OZueP<Yud=nawY0XiwYIsuz{A15xVE^tyuro8!M(e<xVO5wyt})tskFGdySlr%wz<5(!o<P6xw^T$zQDu7z`eY<x3##pxVpEmt+KbdySlo'
    '!wz#{$!o<SEzq`1%y~M}G!oa<{xw^f-!N9()skXbmz`?(}xx2o>!^FhK#K6GC!NkSH!oR(_xw^i;z`nY#thBnm!N9$_xVyf=#KgzR#k{$`zQf4I#'
    'KOP3y1Kr?#Kpj_tGB(t#l*n8xx2l<#Ky_Y%E-vc&CJNf!oR$_xx2o=#lpO>uD89y#lye5xx2l;!NthT%EQCS$H~dY#lgS4xw*i`$;ra8t-8O&%E-'
    'aHxw^c-#mLOi(9g}#(ap%k!@#_{xw^l_$;Q63vAMv-$;QCExw*W)!^g|e(9O-z(a_Dv#KFG2xVgm1%*(~Ju)M*@&CJ2OySu)^$ji{v)Y8+`)6mPv'
    '#=*V1x4FX0&B(yEw7kR0%*evMy1Ko=#mLUn)X~z^)Y8w&$HTt8yS&HD&(6rWwZO&9(ay%ey}-lA%+S=<*4Eb6*3{9?$;H9GxxC5G(8|QRxWLEG(9'
    'Fiby}!f8%FWT%*VotA*VWX|%*e#RzQ4)O($LJjxWmcL($UPsz{SYS(9_r0*x1<E*w)q3&dSEXzr@VZ(ap!cyTi)Q)6vMo!NthS&Ck}^+1c6I+1S_'
    '9(9Foh!o$qc)zZ(vyvEGX)6>nw!p6zY(%0MD+uPgQ+uGUH(aXuf!pF_j)6dGnzsAha)Y8hu!^X+Z&(zr4+uPgQ+uPdL)6dJt!^g_d)Y8zyzsSwe)'
    '78wz#mCFe)7abF+}zyU+}qpN(ap)l#K+Il)6mSs!pF?f)6&hz#mCCc(bn19+}zyU+}+#Q)6mSu!N$qX($USr!N<(d($UMs!pF+a(%IYF-QC>X+}q'
    'pN(96idy~51V(a+1nz{ktb($UPu!N$tX(bd=6-QC>W-QC;Q)6dJp!N$wa(9X-o#mCFf&d|)o!^g?X(bn19-P_#V+uGOC%*w~Vyu{7V&dtlgzsAeW'
    '&(F-o!o$PL(A3!5+uYsV+}zpL(#^=i$I8sj&CJQh#KgwR&CSfn$jr^q)Y#bA+T7gR+1S<6&(6!p$jZ&l&CJQczr@MR&CScm$;Zgi)z{eB+T7jT+u'
    'GRH)6mY!)6ve&&CJTk$H&LY%+1Zr(AC%3+S%FJ+}_^Y+1c3H+1J(8(9O-w%*)Bf#>dLb%+1Zs(bd@5+S%FJ+uh#X+}qjN*xA|F)X~q*&CAQn&CSf'
    'q%+Jlw*4f+K+uGaQ-re2Z+uPdP+}qjL)6vh*&dkis&dkcm%g@cu)!5qG+uGaQ+}+*Y+}qmP+uPdM*3{C|($mt@)YQ__)6>w>*Vx+J+uPjT-QC^Y+'
    '}zyU+}qmM)YQ__)6&z_)YH(=(bLb-*4WzH+uPjT-QC^Y-Q3&U+}qmN+1c9L+uYmQ+S=ON+uGUK*xK6L+uPgR+Sk_F+uYmR+uGXL*xA|H+S%IK*xB'
    '0K+uGUK*xK6L+uPgR+S}XP+uPgQ+uPdO+}+*Y-rn5X+uPgR-QL{X+}+*W+uPgP*woe7+1lIN+uYmR+}z#W-Q3&S+1lIP-QC>W+}+*W+uPgP*w@(D'
    '*Vx+I+uYpU;Nalk;NRWc+}zyW-{9ci-{0Tg-rd~W+Su9J+uPjT-rnEe;Nalj-`?HZ+T7mX-{9ci-{0Tg-rn8Y+1T0H+1lLR-rwKf;Nalk;NRWd-Q'
    'C^Z-{9cj;Nalj-rnBc+}qpS+}+;Z-{9cj;Nalk-{0Nb+uh#Y-{9cj;Nalj-rnBc+}zvS+}+;Z-{9cj;Nalk-`?Kd-rnBc-r(Ti;Nalj-{0Tg-`?N'
    'f-{0Tg;Nalk;Nalk-`?Kc+}_^a-{9cj;Nalk-{0Tg-`?Kd-{0Tg;Nalk-{0Tg-`?Kd-rnBc-rwKf-{0Tg-{0Tg-{0Tg-{0Tg-{0Tg-{0Tg-rnBb-'
    'QM2b-{0Tg-{0Tg-{0Tg-{0Tg-{0Tg-{0Tg-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBb-QM2b-rnBc-rnBc-rnBc-rn'
    'Bc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc-rnBc'))
# The nine roots round the stem, every 1.5 units, 144 to a turn. Between the
# roots, where the old foot had gaps, it holds 0.
FOOT = outline(144, 9.5, (
    '000000002H)a2yh00000005t|xwf+a0000000000000000K(hr>gNCe00000007nM^zi@y0000000000000000I|~M@$CQr0001+v%$o{z5oCK'
    '0000000000!P)EZ?EnA(000000001#s<yecvH$=800000000000HLn4udDz70000000000000000JX@{+vVuv00000q^hyEy}i1w0000000000'
    '0002G&e-DY?&bgh00000&e-Ga_V(fc00000000000001>%+=rN^77#T0HUzBzQxGMzW@LL00000006ho+2if=^Va|X000000HUa_w7R{#wEzGB'
    '00000005Ywr>(QMwzH=I00000000000001|u(`v{)6>()xTThyqpGp7u(7M6ng9R*000000IapY$<x`{+RM8D006bV$kX27;N8f%0000000000'
    '0Eo1`#?jl|-P^{tqNuO7yt}%(uA=||0001LtGB?))ZN_N(!Kxy004HCo1v$!v9PePrJIrf00000kCdCBr>v{1tE8Kg0000000000TauZfs<XYo'
    'z`((_s-T#gqNk^)r>CQulZ=OBN&o<jou;q3#Ky+P$GNSeou#g~!pzLe%*MB?qIduR002{Yo~5q0z{<(V$;7m%pQf#_udlDJqneS6RBxD|sIa-j'
    '$jHdZyRD*_b%%_Sn4hMnrlzK*o0E%$TV;WUjFOq4qoSdqp`4S9hJaK600000g^QA!qO7m3uCK4DpO%l8ot>PVot>PMjE91Kd3}kGmY%1wwY0Rg'
    'wXLF>mYt@sy1BWzxwfjHn30QfU3ZI+m!77uxVN{rx3s98nxdtoq@<*zo05x#hm4Y$psBL9wY9aite}^Vh=YiZl$@QMo12@Ql#GRcdU<_=h>w<;'
    'n3$NDn3au&fO~gyUQJ|xe}s#Yo1dPZo}QncmXC^(l9G~=l9QB<h=P52d3}S4kC&jOq@<*zrJ|aWkCvXOsHmu@sHvcsk&1<Ydw_+Cke8pRr>CZ-'
    'rl+2jm71BDn3$NEl#GRdfrg8cnW3emq@$yxpqGz_fqsLDkdl#+kdTm(jfQ}Gc6E7vgo=-jjg5_sj*o|de0OtiY;kpZczuM6k&uv(kdTp*j)#Vb'
    'h=+%Vh>3}bgMN8+a(8@!h>(|-mX(&4mza`^hmV(<nVFfHnVOi8iGzN5b$Nb+iIA9?n3$NDn3<N1kdKayjg5_tj)#DIdVhtBl9!g1l$4Z}m5zsi'
    'dU}6_h=+!ThK7cQhk<)`ad35dfQ5vFgM)*EgoT5BcXMxRXlrhBadv!zf`Wm8fr5gAgn)j1eSLg=eSUv{etC3oZE$sZfryBRhlhuVh>41XfQO8W'
    'ii(Pgii?bif_!&#Z*zBif{2TXiiwGdiHeJcgoA>Dfq{a8gMoW>b9jA&iHC-Ug@uKNhK7H5b98xreSCX+dwY9(e0+9sY;16KdV6|#d3bnvd3t+z'
    'b8c#9WMyb<YHxLQbaQiab8~ccc6W4ga&mHVa&vTbc6D)WYHDtCd3$<!d3kwxdV73*cz%6+dwY9(dwhL<dv<YdYHe|KdwzU;dwP0$dwYC+cz1Vp'
    'c6N4mcX)MiZE<#bd3bksc6N4lcX)SkY;bgQadB{PZ*OpLadL5NXlQJ3ad2;LZf<UFZ*OpMZfa*_VPIosWoc+<XJ%$*W@cw+Yinz2X=rF@X=!R}'
    'Y;J980A*=yZf$LBY;0_7ZEbFFad2;LZf$LCZf<XIad2#C0BCG*ad2;LZf$LCZE$dJacymEY;0_7ZEkOEX>4w6Yiem}XlQ6@X=-b0XlrU|XlG_-'
    'W@ct)XJ~0@Wo2k+XJ%$)Wo2b$WoBn+X=eZc0001C'))
# The stem fills the ring that the roots close above height 6. Below that the
# slits between them stay as deep as they were: (height, radius).
STEM = [(-1, 0.3), (1, 0.4), (3, 2.6), (5, 4.4), (5.5, 5.5), (6, 8.3), (7, 10.6), (9, 10.6), (11, 10.2), (13, 9.7), (14, 9.9), (15, 10.8)]
# The original pod stands on one flared foot. This skirt closes the gaps between
# the roots, short of every place that a hull of radius 5, 17 or 21 can reach.
SKIRT = [(-1, 17.6), (0, 17.6), (1, 15.6), (2, 14.6), (4, 13.5), (6, 12.6), (8, 11.8), (10, 11.0), (12, 10.2), (13.4, 9.7)]
# Bulbs as (right, towards, height, radius, half height), seen as in the
# sprite. The far side is the near one turned round.
BULBS = [(-7.9, 1.4, 78.2, 4.5, 7.2), (-2.9, 6.9, 77.6, 4.2, 6.6), (5.4, 6.0, 78.0, 4.4, 7.0),
         (-1.8, 12.6, 72.2, 4.7, 8.6), (-10.2, 7.6, 71.2, 4.9, 8.8), (7.4, 10.5, 70.0, 4.3, 9.6), (12.8, 2.4, 71.4, 4.4, 8.6),
         (3.4, 13.4, 66.4, 2.7, 5.2), (-6.4, 11.8, 65.4, 2.7, 4.8), (11.4, 7.6, 65.4, 2.6, 4.8), (-13.4, 3.4, 65.4, 2.6, 4.8)]
BULBS = [(0.0, 0.0, 81.0, 5.0, 6.9), *BULBS, *((-r, -t, *size) for r, t, *size in BULBS)]
FAN = 66.0  # Above this height the husk is seen from one point on its axis.


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def rgb(h):
    return np.array([h >> 16 & 255, h >> 8 & 255, h & 255], float)


def reach(table, step, a, y):
    """The outline at an angle and height."""
    rows, sides = table.shape
    u, v = np.asarray(a) / TAU * sides, np.clip(np.asarray(y) / step, 0, rows - 1.001)
    i, k = np.floor(u).astype(int), np.floor(v).astype(int)
    f, g = u - i, v - k
    i, j = i % sides, (i + 1) % sides
    return (table[k, i] * (1 - f) + table[k, j] * f) * (1 - g) + (table[k + 1, i] * (1 - f) + table[k + 1, j] * f) * g


# ------------------------------------------------------------------ noise


def lattice(i, seed):
    """Three repeatable random numbers for whole points."""
    i = i.astype(np.int64)
    h = (i[..., 0] * 73856093 ^ i[..., 1] * 19349663 ^ i[..., 2] * 83492791 ^ seed * 2654435761) & 0xFFFFFFFF
    out = []
    for k in (0x85EBCA6B, 0xC2B2AE35, 0x27D4EB2F):
        h = (h ^ h >> 15) * k & 0xFFFFFFFF
        h ^= h >> 13
        out.append(h / 4294967296)
    return np.stack(out, -1)


def noise(p, seed, octaves=1):
    """Soft noise, about 0 to 1."""
    total, size = 0, 0
    for o in range(octaves):
        q = p * 2 ** o + 17.3 * o
        i = np.floor(q)
        f = q - i
        f = f * f * (3 - 2 * f)
        v = 0
        for c in np.ndindex(2, 2, 2):
            v = v + lattice(i + c, seed + o)[..., 0] * np.prod(np.where(c, f, 1 - f), -1)
        total, size = total + v / 2 ** o, size + 1 / 2 ** o
    return total / size


def cells(p, seed):
    """Distance to the nearest random point and to the border of its cell."""
    i = np.floor(p)
    near, next_ = np.full(p.shape[:-1], 9.0), np.full(p.shape[:-1], 9.0)
    for c in np.ndindex(3, 3, 3):
        q = i + c - 1
        d = np.linalg.norm(q + lattice(q, seed) - p, axis=-1)
        next_ = np.where(d < near, near, np.minimum(next_, d))
        near = np.minimum(near, d)
    return near, next_ - near


def leather(p, seed):
    """Crinkled hide. 0 in the creases, 1 on the folds. Creases wander and
    fork where the noise crosses its middle; finer ones run between them."""
    drift = np.stack([noise(p * 0.7, seed + k, 2) for k in (1, 2, 3)], -1) - 0.5
    q = p + drift * 1.2
    out = 1
    for k, (size, deep) in enumerate(((0.85, 0.48), (1.7, 0.42), (2.9, 0.32))):
        out = out * (1 - deep * (1 - smooth(0.0, 0.11, np.abs(noise(q * size, seed + 7 + k) - 0.5))))
    return smooth(0.18, 1, out)


# ----------------------------------------------------------------- shapes


def food_radius(a, y):
    """The sack's distance from its axis, and how deep its creases are."""
    limit = np.where(y < 15, np.interp(y, *zip(*STEM)), reach(FOOD, 2, a, y)) - 0.05
    # Round the corner where the old crown met its sides, without leaving it.
    near = np.mean([reach(FOOD, 2, a, np.clip(y + k, 15, 73.4)) for k in np.linspace(-3, 3, 9)], 0)
    limit = np.where(y > 18, np.minimum(limit, near), limit)
    # Lobes face along the map's axes, so a crease faces the city camera.
    s = np.abs(np.sin(2 * a + 0.12 * np.sin(y / 9)))
    crease = s ** 36
    body = smooth(13, 27, y) * (1 - smooth(66, 74, y))
    cords = np.abs(np.sin(6 * a + 0.5 * np.sin(y / 3.1) + 1.1 * np.sin(2 * a)))
    stem = 1 - smooth(14, 25, y)
    r = limit * (1 - 0.045 * body * crease) * (1 - 0.06 * stem * (1 - cords) ** 2)
    deep = body * crease + 0.6 * stem * (1 - cords) ** 3
    # Each root is a ridge that sinks as it leaves the stem.
    root = reach(FOOT, 1.5, a, y) * (1 - 0.05 * np.abs(np.sin(11 * a + y / 4)) ** 3)
    skirt = np.interp(y, *zip(*SKIRT)) * (1 - 0.03 * (1 - cords) ** 2)
    return np.where(y < 13.4, np.maximum(np.maximum(r, skirt), root), r), deep


def food_point(a, t):
    """t runs from the ground, 0, to the crown, 1."""
    y = np.interp(t, FOOD_T, FOOD_Y)
    r, deep = food_radius(a, y)
    wander = noise(np.stack([np.cos(2 * a), y / 11, np.sin(2 * a)], -1), 5, 2) - 0.5
    r = r * (1 - 0.015 * smooth(10, 24, y) * np.clip(wander + 0.3, 0, 1))
    pit = pores(a, y)
    r = np.where(t < 1, r - 1.5 * pit, 0)  # The crown closes flat.
    lean = 1 - smooth(70, 73, y)
    return np.stack([0.42 * lean + r * np.cos(a), y, -0.28 * lean + r * np.sin(a)], -1), deep, pit


def band(a, y):
    """The dark band under the crown, all round the pod: 1 in its middle."""
    line = 57.6 - 1.6 * np.sin(2 * a) ** 2 + 0.6 * np.sin(4 * a + 0.8)
    return np.clip(1 - np.abs(y - line) / 3.7, 0, 1)


def pores(a, y):
    """The honeycomb in the band."""
    near, edge = cells(np.stack([4.3 * np.cos(2 * a), y * 0.40, 4.3 * np.sin(2 * a)], -1), 21)
    return smooth(0.10, 0.30, edge) * smooth(0.0, 0.30, band(a, y))


def sleep_point(a, t):
    """t runs from the hanging tip, 0, to the crown, 1."""
    fan = t > SPLIT
    y = np.where(fan, FAN, np.interp(t, SLEEP_T, SLEEP_Y))
    tilt = np.where(fan, (t - SPLIT) / (1 - SPLIT) * math.pi / 2, 0)
    limit = np.maximum(np.where(fan, reach(CROWN_AT, math.pi / 60, a, tilt), reach(SLEEP, 2, a, y)) - 0.05, 0)
    d = np.stack([np.cos(a) * np.cos(tilt), np.sin(tilt), np.sin(a) * np.cos(tilt)], -1)
    # The husk below the bulbs, with a hem where the legs leave it.
    swell = 0.028 * np.sin(2 * a + 0.6) + 0.02 * np.sin(6 * a - y / 13)
    wander = noise(np.stack([np.cos(2 * a), y / 9, np.sin(2 * a)], -1), 11, 2)
    r = limit * (1 - 0.012 * wander + 0.12 * np.minimum(0, swell) * smooth(24, 34, y))
    hem = 27.6 + 1.1 * np.sin(4 * a + 0.5) + 0.6 * np.sin(10 * a)
    r = r * (1 - 0.07 * (1 - smooth(hem - 1.3, hem, y)) * smooth(8, 16, y))
    r = r * np.where(fan, 1 - 0.22 * smooth(-0.1, 0.4, tilt), 1 - 0.01 * smooth(57, FAN, y))
    husk, first, second = r.copy(), np.zeros_like(r), np.zeros_like(r)
    for right, towards, high, wide, tall in BULBS:
        wide, tall = 1.18 * wide, 1.18 * tall
        c = np.array([(right + towards) / math.sqrt(2), high, (towards - right) / math.sqrt(2)]) * (1.04, 1, 1.04)
        o = np.stack([0 * y, y, 0 * y], -1) - c
        k = 1 / np.array([wide, tall, wide])
        A, B, C = ((d * k) ** 2).sum(-1), (d * k * o * k).sum(-1), ((o * k) ** 2).sum(-1) - 1
        D = B * B - A * C
        # A soft rim, or the grid would cut each bulb's edge into steps.
        far = np.where(D > 0, (-B + np.sqrt(np.maximum(D, 0))) / A, 0)
        far = np.where(far > husk, husk + (far - husk) * smooth(0, 0.4, D / A), far)
        second = np.where(far > first, first, np.maximum(second, far))
        first = np.maximum(first, far)
    # Each bulb is round, and its top reaches the outline.
    first = first * 1.05 / np.maximum(limit, 0.1)
    first = limit * np.where(first > 1.12, 1, first - np.maximum(first - 0.88, 0) ** 2 / 0.48)
    r = np.minimum(np.maximum(husk, first), limit)
    bulb = smooth(-0.1, 0.7, first - husk)
    deep = np.where(fan | (y > 56), smooth(0.1, 1.5, limit - r), 0)
    deep = np.maximum(deep, 0.75 * smooth(hem - 2.6, hem - 1.0, y) * (1 - smooth(hem - 1.0, hem - 0.2, y)))
    # Creases in the husk stay too shallow for a craft to sink in, and the paint
    # keeps them dark. Those between the bulbs are too narrow for one.
    most = 0.6 + 4 * np.where(fan, 1, smooth(55, 60, y))
    r = limit - most * np.tanh((limit - r) / most)
    return np.stack([0 * y - 0.31, y, 0 * y + 0.27], -1) + d * r[..., None], deep, bulb


def rows(*runs):
    """Heights of the rows from runs of (to, rows, texels in each), and where
    each row starts on the picture."""
    y, v = [runs[0][0]], [0]
    for (low, *_), (high, count, texels) in zip(runs, runs[1:]):
        y += [low + (high - low) * (k + 1) / count for k in range(count)]
        v += [v[-1] + texels * (k + 1) for k in range(count)]
    return np.array(y), np.array(v)


# Steps along each pod are its rows, 0 to 1. The husk's go on over its crown.
FOOD_Y, FOOD_V = rows((-0.3, 0, 0), (3, 5, 4), (14, 9, 4), (26, 10, 4), (52, 11, 12), (64, 12, 4), (70, 7, 4), (71.943, 4, 4))
FOOD_T = np.linspace(0, 1, len(FOOD_Y))
CROWN = 34
SLEEP_Y, SLEEP_V = rows((8.6, 0, 0), (12, 3, 4), (26, 8, 4), (30, 5, 4), (3 * LEVEL, 4, 12), (4 * LEVEL, 5, 12), (5 * LEVEL, 11, 4), (FAN, 1, 4))
SPLIT = (len(SLEEP_Y) - 1) / (len(SLEEP_Y) - 1 + CROWN)
SLEEP_T = np.linspace(0, SPLIT, len(SLEEP_Y))
SLEEP_ROWS = np.r_[SLEEP_T, np.linspace(SPLIT, 1, CROWN + 1)[1:]]
SLEEP_V = np.r_[SLEEP_V, SLEEP_V[-1] + 4 * np.arange(1, CROWN + 1)]

# ------------------------------------------------------------------ veins


def branch(rnd, start, heading, length, wide, wild, forks):
    """A crooked vein as (angle, height, half width), with its twigs."""
    a, y = start
    line, out = [], []
    steps = max(4, int(length / 1.5))
    for i in range(steps + 1):
        left = 1 - i / steps
        line.append((a, y, wide * (0.32 + 0.68 * left)))
        if forks and 2 < i < steps - 1 and rnd.random() < 0.26:
            turn = heading + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.15)
            out += branch(rnd, (a, y), turn, length * left * rnd.uniform(0.4, 0.75), wide * (0.32 + 0.6 * left) * 0.72, wild, forks - 1)
        bend = heading + rnd.gauss(0, wild)
        a, y = a + 1.5 * math.sin(bend) / 17, y + 1.5 * math.cos(bend)
    return [line] + out


def food_veins():
    rnd = random.Random(8)
    out = []
    for i in range(5):
        a = i * math.pi / 5 + rnd.uniform(-0.15, 0.15)
        out += branch(rnd, (a, 7), rnd.uniform(-0.25, 0.25), rnd.uniform(34, 56), 0.30, 0.62, 2)
    for i in range(3):
        out += branch(rnd, (rnd.uniform(0, math.pi), rnd.uniform(38, 50)), rnd.uniform(-1.4, 1.4), 15, 0.21, 0.7, 2)
    return [[p for p in line if p[1] < 54] for line in out]


def sleep_veins():
    rnd = random.Random(23)
    out = []
    for i in range(4):
        a = i * math.pi / 4 + rnd.uniform(-0.25, 0.25)
        out += branch(rnd, (a, rnd.uniform(21, 33)), rnd.uniform(-0.7, 0.7), rnd.uniform(22, 40), 0.38, 0.75, 2)
    return [[p for p in line if 12 < p[1] < 61] for line in out]


# ------------------------------------------------------------------ paint


def near_veins(veins, a, y, reach=2.2):
    """How much of each texel a vein covers, and the shadow beside it."""
    on, halo = np.zeros(a.shape), np.zeros(a.shape)
    for line in veins:
        for (a0, y0, w0), (a1, y1, w1) in zip(line, line[1:]):
            low, high = min(y0, y1) - reach, max(y0, y1) + reach
            rows = np.flatnonzero((y[:, 0] > low) & (y[:, 0] < high))
            if not len(rows):
                continue
            s = slice(rows[0], rows[-1] + 1)
            u = ((a[s] - a0 + math.pi / 2) % math.pi - math.pi / 2) * 17
            v, p, q = y[s] - y0, (a1 - a0) * 17, y1 - y0
            t = np.clip((u * p + v * q) / (p * p + q * q + 1e-9), 0, 1)
            d = np.hypot(u - t * p, v - t * q)
            w = w0 + (w1 - w0) * t
            on[s] = np.maximum(on[s], 1 - smooth(0.75 * w, 1.35 * w + 0.12, d))
            halo[s] = np.maximum(halo[s], 1 - smooth(w, w * 2.6 + 0.4, d))
    return on, halo


def chart(point, start, sides, steps, texels):
    """Half a turn of a pod: angle and height of every texel, and a place in
    the noise that closes after half a turn and keeps true lengths."""
    a, v = np.meshgrid(start + (np.arange(sides // 2 * WIDE) + 0.5) / (sides * WIDE) * TAU, texels[-1] - np.arange(texels[-1]) - 0.5)
    t = np.interp(v, texels, steps)
    p, deep, mark = point(a, t)
    r = np.hypot(p[..., 0], p[..., 2])
    line = np.c_[r.mean(1), p[..., 1].mean(1)]
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    r = r.mean(1)[:, None] / 2
    q = np.stack([r * np.cos(2 * a), 0 * a - run[:, None], r * np.sin(2 * a)], -1)
    return a, p[..., 1], q, deep, mark


def food_paint():
    a, y, p, deep, pit = chart(food_point, TAU / 8, FOOD_SIDES, FOOD_T, FOOD_V)
    shell = smooth(58, 62, y)  # The crown above the band is smooth and shiny.
    fold = leather(p * (0.62, 0.40, 0.62), 31)
    blot = noise(p * 0.11, 41, 3)
    c = mix(rgb(0x867260), rgb(0xA28D77), smooth(0.35, 0.65, blot))
    c = mix(c, rgb(0x74807F), 0.7 * smooth(0.52, 0.7, noise(p * 0.17, 47, 2)) * smooth(0.4, 0.6, noise(p * 1.3, 49, 2)))
    c = mix(c, rgb(0x5E5A48), 0.55 * (1 - smooth(13, 25, y)))
    c = mix(rgb(0x463B31), c, 0.45 + 0.55 * fold)
    c = mix(c, rgb(0xB49E86), 0.15 * smooth(0.6, 1.0, fold) * smooth(0.40, 0.7, noise(p * 0.8, 43, 2)))
    # The game's light darkens the hide, so its paint is lighter than it looks there.
    c = c * (1 + 0.25 * (y < 57) * (1 - smooth(0, 0.1, band(a, y))))[..., None]
    # Raw and wet at the foot.
    c = mix(c, rgb(0xA08078), 0.45 * (1 - smooth(6, 15, y)))
    c = mix(c, rgb(0xF0DCD4), 0.55 * (1 - smooth(1, 10, y)) * smooth(0.5, 0.75, fold))
    on, halo = near_veins(food_veins(), a, y)
    c = mix(c, rgb(0x3C2824), 0.20 * halo)
    c = mix(c, mix(rgb(0x6E221E), rgb(0x92362E), noise(p * 1.4, 53)), 0.5 * on)
    c = mix(c, crown_paint(a, y, p), shell)
    c = mix(c, rgb(0x2C2422), 0.36 * np.clip(deep, 0, 1) * (1 - smooth(48, 60, y)))
    c = mix(c, rgb(0x54493E), 0.65 * smooth(0.0, 0.5, band(a, y)))
    rim = smooth(0.02, 0.2, pit) * (1 - smooth(0.2, 0.55, pit))
    c = mix(c, rgb(0x88786A), 0.5 * rim)
    return mix(c, rgb(0x1C1613), smooth(0.30, 0.75, pit))


def crown_paint(a, y, p):
    """Grey, glossy skin with pink flecks. The city is dark, so the viewer
    makes no highlights of its own there: these are painted."""
    c = mix(rgb(0x8C8078), rgb(0x7A6D5C), smooth(63, 68, y) * (0.7 + 0.6 * noise(p * 0.4, 55, 2)))
    c = mix(c, rgb(0x90685E), 0.25 * smooth(0.58, 0.70, noise(p * 1.7, 57, 2)) * smooth(63, 65, y))
    rough = noise(p * 1.6, 59, 2) - 0.5
    # A long glint, a round one by the crease, and a sheen between them and beyond.
    for turn, high, wide, tall, much, white in ((68, 63.8, 34, 3.2, 0.75, 0xA4A2A0), (10, 63.6, 22, 2.4, 0.5, 0xA4A2A0), (80, 64.0, 12, 1.5, 1.0, 0xFFF0EA), (50, 62.4, 5, 1.7, 1.0, 0xFFFAF6)):
        across = (np.degrees(a) - turn + 90) % 180 - 90
        d = np.hypot(across / wide, (y - high) / tall) + 1.3 * rough
        c = mix(c, rgb(white), much * (1 - smooth(0.45, 1.05, d)))
    # The scene keeps four bits of each color, so scatter the steps.
    c = c + (lattice(np.stack([a * 997, y * 97, 0 * y], -1).astype(int), 63)[..., :1] - 0.5) * 14
    return c


def sleep_paint():
    a, y, p, deep, bulb = chart(sleep_point, 0, SLEEP_SIDES, SLEEP_ROWS, SLEEP_V)
    fold = leather(p * (0.60, 0.36, 0.60), 61)
    blot = noise(p * 0.10, 71, 3)
    c = mix(rgb(0xB24A3A), rgb(0xCC6242), smooth(0.35, 0.65, blot))
    c = mix(c, rgb(0x9C3E40), 0.6 * smooth(0.48, 0.7, noise(p * 0.15, 73, 2)))
    c = mix(rgb(0x64241A), c, 0.30 + 0.70 * fold)
    c = mix(c, rgb(0xF2A060), 0.32 * smooth(0.6, 1.0, fold) * smooth(0.40, 0.7, noise(p * 0.8, 79, 2)))
    # The bulbs are smoother and glow a little where they are thickest.
    skin = mix(rgb(0xCC6238), rgb(0xF29C58), smooth(0.25, 0.8, noise(p * 0.35, 83, 3)))
    skin = mix(rgb(0x94402A), skin, 0.45 + 0.55 * fold)
    c = mix(c, skin, 0.85 * bulb)
    c = mix(c, rgb(0x6E2A1E), 0.55 * (1 - smooth(12, 27, y)))
    on, halo = near_veins(sleep_veins(), a, y)
    c = mix(c, rgb(0x481820), 0.5 * halo)
    c = mix(c, mix(rgb(0xB04C94), rgb(0xE68AC4), noise(p * 1.4, 89)), 0.92 * on)
    c = mix(c, rgb(0x2A0E0C), 0.86 * np.clip(deep, 0, 1) ** 1.2)
    # A few small breathing holes in the husk.
    near, _ = cells(p * 0.17, 97)
    hole = 1 - smooth(0.055, 0.10, near)
    return mix(c, rgb(0x1C0A0A), hole * smooth(29, 33, y) * (1 - smooth(56, 60, y)))


def strip_paint(dark, light, seed):
    """A few loose patches that cords and legs use over and over."""
    u, v = np.meshgrid(np.arange(PATCHES * 12) / 5.0, np.arange(4) / 4.0)
    return mix(rgb(dark), rgb(light), np.clip(0.2 + 0.8 * leather(np.stack([u, v, 0 * u], -1), seed), 0, 1))


FOOD_SIDES, SLEEP_SIDES, PATCHES = 144, 120, 24
# Left and top of each picture on the sheet, in texels.
FOOD_AT = 4, 4
SLEEP_AT = 4, 400
LEG_AT, RED_AT, PINK_AT = ((4, y) for y in (970, 982, 994))


def sheet():
    w, h = SHEET
    out = np.zeros((h, w, 3))
    for (x, y), paint in ((FOOD_AT, food_paint()), (SLEEP_AT, sleep_paint()), (LEG_AT, strip_paint(0x782C26, 0xB55B49, 101)), (RED_AT, strip_paint(0x4E201B, 0x702E27, 103)), (PINK_AT, strip_paint(0xA04684, 0xE488C2, 107))):
        out[y:y + len(paint), x:x + paint.shape[1]] = paint
    image = bpy.data.images.new("food-sleeping", w, h, alpha=False)
    pixels = np.ones((h, w, 4), np.float32)
    pixels[..., :3] = np.clip(out, 0, 255)[::-1] / 255
    image.pixels.foreach_set(pixels.ravel())
    image.file_format = "PNG"
    image.pack()
    return image


# ---------------------------------------------------------------- meshes


class Part:
    def __init__(self):
        self.points, self.uvs, self.faces, self.count = [], [], [], 0

    def grid(self, points, uv, flip=False):
        """Rows of points, each as long as the next, joined by quads."""
        n, m = points.shape[:2]
        i = self.count + np.arange(n * m).reshape(n, m)
        q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        self.faces += (q[:, ::-1] if flip else q).tolist()
        self.points.append(points.reshape(-1, 3))
        self.uvs.append(uv.reshape(-1, 2))
        self.count += n * m

    def wrap(self, point, start, sides, steps, texels, at, drop=0.0):
        """Both halves of a pod over the same paint. at gives each half's."""
        n = sides // 2
        for half, (x, y) in enumerate(at):
            turn, t = np.meshgrid(np.arange(n + 1), steps)
            # Both ends of the turn must be the very same points.
            a = start + (half * n + turn) % sides / sides * TAU
            p = point(a, t)[0]
            p[..., 1] -= drop
            v = np.broadcast_to(np.asarray(texels)[:, None], a.shape)
            self.grid(p, np.stack([x + turn * WIDE, y - v], -1), flip=True)

    def tube(self, path, sides, at, run=0, knots=0.0):
        """A round cord through (x, y, z, radius)."""
        path = np.array(path, float)
        p, r = path[:, :3], path[:, 3]
        along = np.gradient(p, axis=0)
        along /= np.linalg.norm(along, axis=1)[:, None] + 1e-9
        up = np.array([0.0, 1, 0]) if abs(along[0][1]) < 0.9 else np.array([1.0, 0, 0])
        rows = []
        for k, d in enumerate(along):
            up = up - d * up.dot(d)
            up /= np.linalg.norm(up)
            side = np.cross(d, up)
            b = np.linspace(0, TAU, sides + 1)
            w = r[k] * (1 - knots * np.abs(np.sin(1.5 * b + k)))
            rows.append(p[k] + np.outer(np.cos(b) * w, side) + np.outer(np.sin(b) * w, up))
        x, y = at
        ring = np.array(rows)
        for k in range(len(ring) - 1):
            for b in range(sides):
                u = x + 12 * ((run + 5 * k + b) % PATCHES)
                corners = ring[[k, k, k + 1, k + 1], [b, b + 1, b + 1, b]]
                self.grid(corners[[0, 1, 3, 2]].reshape(2, 2, 3), np.array([[[u, y], [u, y + 4]], [[u + 12, y], [u + 12, y + 4]]], float))

    def veins(self, point, heights, lines, at, drop=0.0, low=-9.0, least=0.2):
        """Raise the thicker veins off the skin."""
        t, y = heights
        lines = [[(a + turn, *q) for a, *q in line] for turn in (0, math.pi) for line in lines]
        for n, line in enumerate(lines):
            line = [q for q in line if q[1] > low and q[2] > least]
            if len(line) < 4:
                continue
            a, h, w = np.array(line).T
            skin = point(a, np.interp(h, y, t))[0]
            axis = skin.copy()
            axis[:, [0, 2]] = 0
            out = skin - axis
            out /= np.linalg.norm(out, axis=1)[:, None]
            path = np.c_[skin - out * (np.minimum(w * 0.8, 0.36) - 0.16)[:, None], np.minimum(w * 0.8, 0.36)]
            path[:, 1] -= drop
            path[-1, 3] = 0.03
            self.tube(path, 5, at, run=7 * n)

    def object(self, name, material, x):
        points, uvs = np.concatenate(self.points), np.concatenate(self.uvs)
        mesh = bpy.data.meshes.new(name)
        # Blender's z is up, and its y runs away from the map's.
        mesh.from_pydata(points[:, [0, 2, 1]] * (1, -1, 1), [], self.faces)
        layer = mesh.uv_layers.new(name="UVMap")
        corner = np.empty(len(mesh.loops), np.int64)
        mesh.loops.foreach_get("vertex_index", corner)
        layer.data.foreach_set("uv", (uvs[corner] / SHEET * (1, -1) + (0, 1)).astype(np.float32).ravel())
        mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
        mesh.materials.append(material)
        thing = bpy.data.objects.new(name, mesh)
        thing.location = (x, 0, 0)
        bpy.context.scene.collection.objects.link(thing)


def legs(part):
    """Four thin legs with clawed feet, along the ones the pod had."""
    leg = [(5.9, 27.4, 3.3, 1.5), (6.83, 24, 3.76, 1.6), (7.58, 20, 4.16, 1.5), (8.29, 16, 4.55, 1.35), (8.6, 14, 4.7, 1.4), (8.86, 12, 4.83, 1.25), (9.14, 8, 4.8, 1.35), (9.25, 6, 4.85, 1.4), (9.34, 4, 4.94, 1.5), (9.75, 2.5, 5.7, 1.2), (10.7, 1.55, 7.3, 0.95), (11.9, 0.95, 9.1, 0.72), (12.8, 0.55, 10.4, 0.4), (13.2, 0.15, 10.9, 0.05)]
    toes = [[(9.35, 3.6, 4.7, 1.0), (10.6, 2.95, 4.4, 1.05), (12.2, 2.35, 3.1, 0.95), (13.6, 1.75, 1.6, 0.85), (15.7, 1.15, 0.1, 0.62), (17.5, 0.75, -1.1, 0.4), (18.7, 0.4, -1.85, 0.05)],
            [(9.4, 3.4, 5.1, 0.9), (8.6, 1.9, 5.5, 0.75), (7.9, 0.75, 5.8, 0.5), (7.5, 0.0, 6.0, 0.05)]]
    for n in range(4):
        c, s = round(math.cos(n * math.pi / 2)), round(math.sin(n * math.pi / 2))
        for m, path in enumerate([leg, *toes]):
            keys = np.array(path)
            fine = np.array([[np.interp(k, range(len(keys)), keys[:, j]) for j in range(4)] for k in np.linspace(0, len(keys) - 1, 2 * len(keys) - 1)])
            fine[:, 0], fine[:, 2] = c * fine[:, 0] - s * fine[:, 2], s * fine[:, 0] + c * fine[:, 2]
            part.tube(fine, 9, LEG_AT, run=5 * m, knots=0.14)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    image = sheet()
    material = bpy.data.materials.new("flesh")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    picture = nodes.new("ShaderNodeTexImage")
    picture.image = image
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Roughness"].default_value = 0.5
    links.new(picture.outputs[0], shader.inputs["Base Color"])

    food, (x, y) = Part(), FOOD_AT
    y += FOOD_V[-1]
    food.wrap(food_point, TAU / 8, FOOD_SIDES, FOOD_T, FOOD_V, ((x, y), (x, y)))
    food.veins(food_point, (FOOD_T, FOOD_Y), food_veins(), RED_AT, low=15)
    food.object("food", material, 0)

    # The original cuts one husk at the ground, one map level at a time. Only
    # the tallest stands clear of it.
    x, y = SLEEP_AT[0], SLEEP_AT[1] + SLEEP_V[-1]
    for n, place in ((2, 60), (3, 105), (4, 150), (7, 196)):
        part, drop = Part(), (7 - n) * LEVEL
        k = np.searchsorted(SLEEP_Y, drop - 1e-6)
        part.wrap(sleep_point, 0, SLEEP_SIDES, SLEEP_ROWS[k:], SLEEP_V[k:], ((x, y), (x, y)), drop)
        part.veins(sleep_point, (SLEEP_T, SLEEP_Y), sleep_veins(), PINK_AT, drop, low=max(drop, 14))
        if not drop:
            legs(part)
        part.object(f"sleeping/{n}", material, place)
    bpy.ops.export_scene.gltf(filepath=str(HERE.parent / "models/food-sleeping.glb"), export_format="GLB", export_yup=True, export_normals=False, export_animations=False)


main()
