h("gs centre 26 28 1", "wait 1", "scroll 512 300 2", "wait 1"); shot("before"); view(); rec(); time.sleep(1)
h("control BUTTON_SPEED1 click")
click((27, 30, 1))
for t in ((30, 31, 1), (31, 31, 1), (30, 32, 1), (31, 32, 1)):
    click(t, hold="Left Shift"); time.sleep(4)
shot("mid"); view()
click((28, 31, 1))
for t in ((31, 31, 1), (24, 27, 1), (25, 26, 1)):
    click(t, hold="Left Shift"); time.sleep(4)
shot("after"); view()
