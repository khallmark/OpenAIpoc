# Flora: state of the work

Rebuilds the 29 `flora/*` models (tiles 573 to 579) of the Alien Dimension.

```sh
cd tools/city-explorer
blender -b --factory-startup -P alien/source/flora.py   # writes alien/models/flora-plants.glb
```

The pack is called `flora-plants.glb` because the old `flora.glb` also holds the 24 `moss/*` models. Remove only the `flora/*` nodes from the old pack before baking, or the loader reports duplicate names.

## Decide before merging

The plants now stand where the original picture shows them: 10, 6, 5, 3 and 3 on tiles 575 to 579. The old models had 1, 5, 4, 4 and 4, in other places. This changes low flight:

- Of 60,000 random legs near the ground, the Hoverbike loses 6,074 and gains 2,445.
- Of 4,936 straight crossings of a single tile, 107 close for the Hoverbike. They are level slots between the old plants, 1 to 8 units high, and 63 others open.
- Every tile can still be crossed above the plants, and nothing hangs over any of them. The Valkyrie and Scout lose no one-tile crossing, but fly higher over tiles 577 to 579.
- Between the centers of neighboring tiles, the reviewer counted 1,782 lost and 60 gained hops for the Valkyrie, and 2,396 lost and 188 gained for the Scout. No place is cut off for any of the three sizes.

Commit `a25af520` keeps the old places and outline, with almost no change in flight. Its plants have the same mat but the wrong number, places and sizes.

## Limits

26,844 triangles, at most 2.99 times the old count of a model. The bake grows by 96 paint rows and 0.42 MB.

## Inferred

The original shows one side only. The far sides, the foot of the plant that stands behind another on tile 577, and small differences between the four variants are guesses.
