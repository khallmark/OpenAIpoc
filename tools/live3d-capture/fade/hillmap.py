import zipfile,re,os,collections
z=zipfile.ZipFile(os.path.expanduser('~/private/ref/corner.save'))
n=[(i.filename,i.file_size) for i in z.infolist()]; print(sorted(n,key=lambda q:-q[1])[:12])
