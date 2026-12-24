import sys
p=sys.argv[1]; s=open(p).read()
A="https://ampcode.com/user-content/artifacts/"
new=f"""**The same kind of flight on an M2 Max Mac**, at f577719c7: the flame grows as the craft speeds up and lights the ground. The clip plays at an even 60 frames a second, so it says nothing about speed.

![Valkyrie leaving the warehouse at dusk on the Mac]({A}94c114859990a4c8967d1a8fc8ee6c8618553975c563490ab37e74e6098c4f24-mac-valkyrie-flight.gif)

[Video, MP4]({A}434caf613dfe536938012be1c3a74f45a74d7d5bcd89ee2d56f06ca42aa47597-mac-valkyrie-flight.mp4)

![Flame at speed 2 and at speed 13]({A}27c32f102c459f3c69df97df861a85fddbae86d5f4ad6c590c0eae3273f74f08-mac-flame-slow-full.png)

"""
a="**The same moment of that flight**"
assert s.count(a)==1; s=s.replace(a,new+a)
b="## Testing\n"; assert s.count(b)==1
s=s.replace(b,"""At f577719c7 the swap frame took 38, 31 and 28 ms at zoom 0.25, 1 and 6, one run each. 3D stayed on in every frame.

A Valkyrie flight at f577719c7, about 10 seconds and one run per zoom:

| Zoom | Frames per second | Draw, median | Draw, 95th percentile | Slowest |
| --- | --- | --- | --- | --- |
| 0.25 | 83 | 11.0 ms | 16.7 ms | 24.9 ms |
| 1 | 87 | 10.4 ms | 15.2 ms | 32.4 ms |
| 6 | 98 | 8.4 ms | 14.8 ms | 24.1 ms |

"""+b)
c="- The ignored-binaries check"; assert s.count(c)==1
s=s.replace(c,"- On the Mac, `test_ambient_traffic_lifecycle` fails at f577719c7 because this branch lacks #293. It passes with that change applied. The other 83 passed there on 600239a17 plus the collapse change and were not rerun on this commit.\n"+c)
open(p,"w").write(s)
