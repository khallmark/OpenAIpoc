// Video poker, video blackjack and slot reels, drawn on the casino props' screens.
// A model names the game in its glow material: `screen-poker`, `screen-blackjack`
// or `screen-reels`. Its texture coordinates then run across the screen, from the
// top left. A number after the game, 1 to 3, keeps one clock for a screen that lies
// over a tile edge; without one, every tile plays its own round.
const GAMES=['poker','blackjack','reels'];

/** Game screens take the place of the last picture layers, counted back from 255. */
export const GAME_CODES=16;
export function gameCode(name) {
    const [kind,game,clock=0]=name.split('-'), n=GAMES.indexOf(game);
    return kind==='screen' && n>=0 ? n+4*clock : undefined;
}

// Five by five letters. The first 14 are blank and the ranks, so 2 to 9 are also digits.
const FONT={
    ' ':'..... ..... ..... ..... .....', A:'.###. #...# ##### #...# #...#', 2:'####. ....# .###. #.... #####',
    3:'####. ....# .###. ....# ####.', 4:'#..#. #..#. ##### ...#. ...#.', 5:'##### #.... ####. ....# ####.',
    6:'#.... #.... ##### #...# #####', 7:'##### ....# ...#. ..#.. ..#..', 8:'##### #...# ##### #...# #####',
    9:'##### #...# ##### ....# ....#', '⑩':'#.### #.#.# #.#.# #.#.# #.###', J:'....# ....# ....# #...# .###.',
    Q:'.###. #...# #.#.# #..#. .##.#', K:'#...# #..#. ###.. #..#. #...#', 0:'.###. #...# #...# #...# .###.',
    1:'..#.. .##.. ..#.. ..#.. .###.', B:'####. #...# ####. #...# ####.', C:'.#### #.... #.... #.... .####',
    D:'####. #...# #...# #...# ####.', E:'##### #.... ####. #.... #####', F:'##### #.... ####. #.... #....',
    G:'.#### #.... #.### #...# .###.', H:'#...# #...# ##### #...# #...#', I:'.###. ..#.. ..#.. ..#.. .###.',
    L:'#.... #.... #.... #.... #####', N:'#...# ##..# #.#.# #..## #...#', O:'.###. #...# #...# #...# .###.',
    P:'####. #...# ####. #.... #....', R:'####. #...# ####. #..#. #...#', S:'.#### #.... .###. ....# ####.',
    T:'##### ..#.. ..#.. ..#.. ..#..', U:'#...# #...# #...# #...# .###.', V:'#...# #...# #...# .#.#. ..#..',
    W:'#...# #...# #.#.# ##.## #...#', Y:'#...# .#.#. ..#.. ..#.. ..#..',
};
const letters=[' ',...'A23456789⑩JQK01',...Object.keys(FONT).filter(c=>!' A23456789⑩JQK01'.includes(c))];
const bits=c=>[...FONT[c].replaceAll(' ','')].reduce((n,dot,i)=>n+(dot==='#' ? 2**i : 0),0);

// The rounds, played in turn. A card is its rank and suit. Held cards stay for the draw.
const POKER=[
    {deal:'Ks 4h Kd 9c 2s',draw:'Ks Kh Kd 7c 2d',name:'3 OF A KIND',pays:'WIN 15'},
    {deal:'Ah ⑩h 4h 9h Jc',draw:'Ah ⑩h 4h 9h 2h',name:'FLUSH',pays:'WIN 30'},
    {deal:'⑩s Jh Qd 3c Ks',draw:'⑩s Jh Qd 9c Ks',name:'STRAIGHT',pays:'WIN 20'},
    {deal:'Qs Qd 7h 7c 5s',draw:'Qs Qd 7h 7c Qh',name:'FULL HOUSE',pays:'WIN 45'},
];
// The dealer's first card lies open, stands on 17 and only plays on against a live hand.
const BLACKJACK=[
    {you:'8h 5s 7d',dealer:'Kc 9d -',name:'YOU WIN'},
    {you:'⑩c 9h -',dealer:'6s Jd 8c',name:'DEALER BUST'},
    {you:'⑩d 6c 9s',dealer:'Qh 7c -',name:'BUST'},
    {you:'As Kh -',dealer:'9c 7h -',name:'BLACKJACK'},
];
// The symbol of each reel that stops on the line.
const REELS=[[0,2,4],[0,0,0],[2,5,1],[2,2,2]];

const card=c=>c==='-' ? 0 : letters.indexOf(c[0])+16*'shdc'.indexOf(c[1]);
const cards=(rounds,...keys)=>rounds.flatMap(r=>keys.flatMap(k=>r[k].split(' ').map(card)));
const TEXT=['DRAW POKER','BET 5','HOLD','DEALER','YOU','LUCKY 7','JACKPOT','WINNER','BAR',
    ...POKER.flatMap(r=>[r.name,r.pays]),...BLACKJACK.map(r=>r.name)];
const says=text=>TEXT.indexOf(text);
const list=(name,values)=>`const int ${name}[${values.length}]=int[${values.length}](${values.join()});`;

export const casinoGLSL=`
${list('FONT',letters.map(bits))}
${list('TEXT',TEXT.flatMap(t=>Array.from({length:12},(_,i)=>letters.indexOf(t[i] ?? ' '))))}
${list('LENGTH',TEXT.map(t=>t.length))}
${list('POKER',cards(POKER,'deal','draw'))}
${list('BLACKJACK',cards(BLACKJACK,'dealer','you'))}
${list('REELS',REELS.flat())}
bool letter(int g, vec2 p) {
    ivec2 q=ivec2(floor(p));
    return q.x>=0 && q.x<5 && q.y>=0 && q.y<5 && (FONT[g]>>(q.y*5+q.x)&1)==1;
}
// One line of text, centered on x=0, with its top at y=0.
bool words(int line, vec2 p) {
    p.x+=3.*float(LENGTH[line])-.5;
    int i=int(floor(p.x/6.));
    return i>=0 && i<LENGTH[line] && letter(TEXT[line*12+i],vec2(p.x-6.*float(i),p.y));
}
bool number(int n, vec2 p) {
    int tens=n/10, ones=n%10;
    return tens>0 && letter(tens>1 ? tens : tens+14,p) || letter(ones>1 ? ones : ones+14,p-vec2(tens>0 ? 6. : 3.,0.));
}
bool heart(vec2 p) {
    return length(vec2(abs(p.x)-.48,p.y+.3))<.52 || (p.y>-.3 && abs(p.x)<.88*(1.-p.y) && abs(p.x)<.98);
}
bool suit(int s, vec2 p) {
    if (s==1) return heart(p);
    if (s==2) return abs(p.x)*1.3+abs(p.y)<1.;
    bool stem=p.y>.1 && p.y<1. && abs(p.x)<.1+.35*max(0.,p.y-.45);
    if (s==0) return stem || heart(vec2(p.x,-p.y-.15));
    return stem || length(p+vec2(0.,.5))<.46 || length(vec2(abs(p.x)-.5,p.y-.18))<.46;
}
// A card of 15 by 26 that turns over as \`open\` goes from 0 to 1. Alpha is its outline.
vec4 card(int c, float open, vec2 p) {
    if (c==0 || open<=0.) return vec4(0.);
    p.x=(p.x-7.5)/max(.05,abs(cos(3.14159*min(open,1.))))+7.5;
    vec2 edge=abs(p-vec2(7.5,13.))-vec2(7.5,13.);
    if (max(edge.x,edge.y)>0. || edge.x+edge.y>-1.5) return vec4(0.);
    if (max(edge.x,edge.y)>-.6) return vec4(.1,.1,.16,1.);
    if (open<.5) {
        bool weave=mod(floor(p.x*.5)+floor(p.y*.5),2.)<1.;
        return vec4(max(edge.x,edge.y)>-1.8 ? vec3(.92) : weave ? vec3(.72,.1,.12) : vec3(.45,.04,.08),1.);
    }
    int s=c>>4;
    bool mark=letter(c&15,(p-vec2(2.,3.))*.5) || suit(s,(p-vec2(7.5,19.))/4.8);
    return vec4(mark ? (s==1 || s==2 ? vec3(.8,.04,.06) : vec3(.05,.05,.09)) : vec3(.95,.94,.88),1.);
}
vec3 poker(vec2 p, int hand, float s) {
    bool won=s>5.2;
    vec3 c=won && mod(s,.9)<.45 ? vec3(.62,.4,.04) : mix(vec3(.08,.16,.56),vec3(.03,.06,.3),p.y/61.);
    int top=won ? ${says(POKER[0].name)}+2*hand : ${says('DRAW POKER')};
    float size=min(2.,78./(6.*float(LENGTH[top])));
    if (words(top,(p-vec2(42.,8.5-2.5*size))/size)) return won ? vec3(1.,.95,.55) : vec3(.98,.82,.2);
    if (words(${says('BET 5')},p-vec2(18.,53.))) return vec3(.95);
    if (won && words(${says(POKER[0].pays)}+2*hand,p-vec2(62.,53.))) return vec3(1.,.9,.3);
    int i=int(floor((p.x-2.5)/16.));
    if (i<0 || i>4) return c;
    vec2 q=vec2(p.x-2.5-16.*float(i),p.y-17.);
    int now=POKER[hand*10+i], drawn=POKER[hand*10+5+i];
    float open=(s-.2-.25*float(i))*3.;
    if (now==drawn) {
        // The player keeps this one.
        if (s>2.+.15*float(i) && q.x<15. && q.y>27.5 && q.y<32.5) return words(${says('HOLD')},(q-vec2(7.5,28.5))/.6) ? vec3(.1,.06,.02) : vec3(1.,.8,.12);
    } else if (s>3.4) {
        now=drawn;
        open=(s-3.6-.15*float(i))*3.;
    }
    vec4 face=card(now,open,q);
    return mix(c,face.rgb,face.a);
}
vec3 blackjack(vec2 p, int hand, float s) {
    bool done=s>5.4, lost=hand==2;
    vec3 c=mix(vec3(.03,.36,.17),vec3(.01,.2,.1),length((p-vec2(42.,30.))/vec2(60.,45.)));
    if (done && mod(s,.9)<.45) c=lost ? vec3(.42,.05,.05) : vec3(.62,.4,.04);
    int side=p.x<42. ? 0 : 1, sum=0;
    bool ace=false;
    float left=side==0 ? 1.5 : 43.5;
    if (words(side==0 ? ${says('DEALER')} : ${says('YOU')},p-vec2(left+19.5,6.))) return vec3(.97,.86,.4);
    for (int i=0;i<3;i++) {
        int now=BLACKJACK[hand*6+side*3+i], rank=now&15;
        float at=i==2 ? (side==0 ? 4.6 : 2.6) : .6*float(i)+(side==0 ? .5 : .2), open=(s-at)*3.;
        // The dealer's second card stays face down until the player is done.
        if (side==0 && i==1) open=s<3.8 ? min(open,.01) : (s-3.8)*3.+.01;
        vec4 face=card(now,open,p-vec2(left+12.*float(i),17.));
        c=mix(c,face.rgb,face.a);
        if (open>=.5) { sum+=min(rank,10); ace=ace || rank==1; }
    }
    if (ace && sum<=11) sum+=10;
    if (done) {
        int line=${says(BLACKJACK[0].name)}+hand;
        float size=min(1.3,66./(6.*float(LENGTH[line])));
        if (words(line,(p-vec2(42.,56.5-2.5*size))/size)) return vec3(1.,.95,.6);
    }
    if (sum>0 && number(sum,p-vec2(left+14.,45.))) return vec3(1.);
    return c;
}
// One picture of a reel in a cell of 24 by 18, from its middle.
vec4 fruit(int n, vec2 p) {
    if (n==0) return letter(7,(p+vec2(7.5))/3.) ? vec4(.85,.04,.05,1.) : vec4(0.);
    if (n==2) return abs(p.x)<11. && abs(p.y)<5.5 ? vec4(words(${says('BAR')},(p+vec2(0.,3.5))/1.2) ? vec3(1.,.85,.3) : vec3(.08,.08,.2),1.) : vec4(0.);
    float shine=length(p+vec2(2.5,2.))<1.2 ? .5 : 0.;
    if (n==3) return length(p*vec2(.72,1.))<6. ? vec4(vec3(.98,.82,.1)+shine,1.) : vec4(0.);
    if (n==4) {
        bool bell=p.y<4. && p.y>-7. && abs(p.x)<3.2+3.6*smoothstep(-3.,4.,p.y)-max(0.,-4.-p.y);
        return bell || length(p-vec2(0.,5.))<2. ? vec4(p.y>2. && p.y<4. ? vec3(.7,.38,.04) : vec3(.93,.62,.08)+shine,1.) : vec4(0.);
    }
    if (n==6) return length(p*vec2(.95,1.))<6.5 ? vec4(vec3(.42,.12,.55)+shine,1.) : vec4(0.);
    if (length(vec2(abs(p.x)-4.,p.y-3.))<3.7) return vec4(vec3(.85,.05,.1)+(length(vec2(abs(p.x)-3.,p.y-1.8))<.9 ? .5 : 0.),1.);
    return p.y<0. && p.y>-7. && abs(abs(p.x)-.55*(p.y+7.))<.7 ? vec4(.12,.45,.12,1.) : vec4(0.);
}
vec3 reels(vec2 p, int hand, float s) {
    bool won=s>4.6 && (hand&1)==1, lit=won && mod(s,.9)<.45;
    vec3 c=lit ? vec3(.8,.5,.05) : vec3(.4,.03,.08);
    int top=won ? (hand==1 ? ${says('JACKPOT')} : ${says('WINNER')}) : ${says('LUCKY 7')};
    if (words(top,(p-vec2(42.,2.))/1.6)) return vec3(1.,.9,.4);
    if (words(${says('BET 5')},p-vec2(42.,53.))) return vec3(.95);
    int i=int(floor((p.x-3.)/26.5));
    float x=p.x-3.-26.5*float(i)-12.5;
    if (i<0 || i>2 || abs(x)>12.4 || p.y<13. || p.y>49.) return c;
    // Every reel runs on from its last stop, and the left one stops first.
    int from=REELS[(hand+3&3)*3+i], to=REELS[hand*3+i];
    float way=float((to-from+7)%7+7*(2+i)), run=1.-clamp((s-.3)/(1.8+.9*float(i)),0.,1.);
    float spot=float(from)+way*(1.-run*run), y=p.y-31.;
    float row=floor(spot-y/18.+.5);
    vec4 face=fruit((int(row)+7)%7,vec2(x,y-(spot-row)*18.));
    vec3 paper=lit ? vec3(1.,.93,.6) : vec3(.95,.93,.86);
    c=mix(paper,face.rgb,face.a)*(1.-.62*pow(abs(y)/18.,2.));
    return abs(y)<.45 && face.a==0. ? vec3(.85,.1,.1) : c;
}
// The picture at one place of the screen, 84 by 61 steps from the top left.
vec3 gameAt(int game, vec2 at, float t) {
    vec2 p=at*vec2(84.,61.);
    int hand=int(mod(floor(t/9.),4.));
    float s=mod(t,9.);
    return game==0 ? poker(p,hand,s) : game==1 ? blackjack(p,hand,s) : reels(p,hand,s);
}
vec3 gameScreen(int code, vec2 at, float seconds, float chance) {
    // At rest, as with reduced motion, a screen shows the end of a round.
    float t=seconds+(code>>2>0 ? 5.6+10.*float(code>>2) : 5.6+3.*fract(chance*37.)+9.*floor(chance*4.));
    vec2 dx=dFdx(at), dy=dFdy(at);
    vec3 sum=vec3(0.);
    for (int i=0;i<4;i++) {
        vec2 o=vec2(float(i)/4.-.375,float((i*2+1)%5)/4.-.375);
        sum+=gameAt(code&3,at+o.x*dx+o.y*dy,t);
    }
    return sum*.25;
}
`;
