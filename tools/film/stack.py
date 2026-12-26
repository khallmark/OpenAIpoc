import sys; from PIL import Image,ImageDraw
ims=[Image.open(f'.amp/in/reel/p-{n}.jpg') for n in sys.argv[2:]]; W=1536*1; o=[]
for n,i in zip(sys.argv[2:],ims):
    i=i.resize((2048,round(i.height*2048/i.width))); ImageDraw.Draw(i).text((6,4),n,'yellow',font_size=26); o.append(i)
s=Image.new('RGB',(2048,sum(i.height for i in o))); y=0
for i in o: s.paste(i,(0,y)); y+=i.height
s.save(sys.argv[1],quality=88)
