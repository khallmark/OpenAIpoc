# /// script
# dependencies=["pycdlib","numpy"]
# ///
import sys,io,numpy as np,pycdlib
cd=pycdlib.PyCdlib(); cd.open(sys.argv[1])
for i in range(1,6):
    b=io.BytesIO(); cd.get_file_from_iso_fp(b,iso_path=f"/XCOM3/UFODATA/CITYMAP{i};1"); a=np.frombuffer(b.getvalue(),'<u2').reshape(10,100,100); a[0].astype('<i4').tofile(f'layout-{i}.i32'); print(i,(a[0]>=169).sum())
