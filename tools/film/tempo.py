import wave,numpy as np,glob
for f in sorted(glob.glob('.amp/in/music/*.wav')):
    w=wave.open(f); r=w.getframerate(); a=np.frombuffer(w.readframes(1<<30),'<i2').reshape(-1,w.getnchannels()).mean(1)/32768.
    h=r//100; n=len(a)//512; 
    S=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,1024)[::h]*np.hanning(1024),axis=1)); on=np.maximum(np.diff(np.log1p(S*20),axis=0),0).sum(1); on-=np.convolve(on,np.ones(50)/50,'same'); fps=r/h
    ac=np.correlate(on,on,'full')[len(on)-1:]; best=[]
    for bpm in np.arange(80,170,.25):
        p=60/bpm*fps; best.append((sum(np.interp(p*k,np.arange(len(ac)),ac) for k in(1,2,4,8))/ac[0],bpm))
    s,b=max(best); p=60/b*fps; ph=max((sum(np.interp(np.arange(x,len(on),p),np.arange(len(on)),on)),x) for x in np.arange(0,p,.5))[1]/fps
    m=len(a)//r; db=20*np.log10(np.sqrt((a[:m*r].reshape(m,r)**2).mean(1))+1e-6)
    print(f.split('/')[-1][:-4].ljust(10),'%.1fs bpm %.2f conf %.2f first beat %.2f'%(len(a)/r,b,s,ph),'|',' '.join('%d'%-x for x in db[::6]))
