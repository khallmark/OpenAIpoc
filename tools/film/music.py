# Cuts the 33 tracks the game plays out of the disc's MUSIC file, and measures their energy over time.
import re,wave,numpy as np
D='data/mods/base/data/playlists/'; f=open('data/cd.iso','rb')
for l in('city','tactical','action','alien'):
    for i,(o,n) in enumerate(re.findall(r'music:(\d+):(\d+)',open(D+l+'.xml').read())):
        f.seek(51200+int(o)); b=f.read(int(n)); w=wave.open(f'.amp/in/music/{l}{i}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(22050); w.writeframes(b); w.close()
        x=np.frombuffer(b,'<i2').reshape(-1,2).mean(1)/32768; R=22050; h=512
        fr=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,1024)[::h]*np.hanning(1024),axis=1)); fl=np.maximum(0,np.diff(np.log1p(20*fr),axis=0)).sum(1); fl-=np.convolve(fl,np.ones(43)/43,'same')
        ac=np.correlate(fl,fl,'full')[len(fl)-1:]; fps=R/h; best=max(np.arange(70,170,.25),key=lambda b_:sum(np.interp(k*60*fps/b_,np.arange(len(ac)),ac) for k in(1,2,4,8)))
        rms=[20*np.log10(np.sqrt((x[k:k+10*R]**2).mean())+1e-6) for k in range(0,len(x)-R,10*R)]
        print(f'{l}{i} {len(x)/R:6.1f}s bpm {best:6.2f} onset {fl.clip(0).mean():5.1f} rms',' '.join('%d'%r for r in rms))
