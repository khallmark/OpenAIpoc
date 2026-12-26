"""simfollow.py: like simsame.py, but both runs follow the car behind the towers of fade.save, so models fade in the 3D one."""
s = open('/home/user/workspace/repo/.amp/in/orb-backup/simsame.py').read()
s = s.replace("'ramp-down.save'", "'fade.save'").replace("print(name, h('gs view3d')[:60]); h(f'gs trace", "h('control BUTTON_FOLLOW_VEHICLE toggle'); time.sleep(1); print(name, h('gs view3d')[:60]); h(f'gs trace").replace("h('gs trace off'); print(name,", "h('gs trace off'); print(h('gs view3d')); print(name,").replace('sim-', 'simf-').replace("aim(225, 15, 6)", "aim(45, 15, 5)")
exec(s)
