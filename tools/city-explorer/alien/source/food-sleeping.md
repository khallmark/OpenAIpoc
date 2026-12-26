# Food and Sleeping Chamber pods

Left: match the Food pod's crown, band and hide to its city sprite and repeat its flight test. The Sleeping pods passed at fea7b394 and are unchanged since.

## What works

- All five models build, bake and show in the viewer. They add 208 rows to the paint sheet and 0.73 MB to `city-alien.bin`.
- The four Sleeping pods are one husk cut one map level apart, as in the original map. The original stands only the tallest, `sleeping/7`, on legs.
- The Food pod stands on one closed, flared foot, as in the original. The first model stood on nine separate roots; they are ridges on the foot now. The foot is 17.6 units in radius at the ground, 13.5 at height 4 and 9.7 at height 13.4. A scan of standing positions found no way in from outside for hulls of radius 5, 17 or 21. Of 60,000 legs flown low around the roots, the foot blocks 10, all from inside the sealed pod.
- The pores run from the pod's left edge past the crease that faces the city camera, as in the city sprite. The hide follows the sprite's grey-tan, not the reddish UFOpaedia picture.
- In 56,155 sampled legs outside the old pods, with hulls of radius 5, 17 and 21, none is newly blocked. A second test by the stones orb found two legs near the Food pods that are now blocked, each in both directions, by 0.03 units or less. They close no route.
- 1,653 of those legs were stopped by the old pods and now pass. The grooves between the Sleeping bulbs let the deepest one 2.4 units into the old surface, and 206 go deeper than 1. None goes through a pod.
- A hull of radius 5 can now pass between the legs of `sleeping/7` at one angle where the old legs stopped it, also found by the stones orb.

## What is left

- The far sides are inferred. No original picture shows them.

Until the lead removes the five old nodes from `organisms.glb`, the bake stops because their names exist twice.
