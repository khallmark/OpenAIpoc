"""The Incubator Chamber and the Spawning Chamber of the Alien Dimension city.

blender -b --factory-startup -P incubator-spawning.py [-- OUTPUT.glb]

Points are map units round the model's origin: x and y as on the map, z up from
the ground. The craft of the viewers stop at every face, so both buildings keep
to the closed surface of the models they replace: LIMIT holds its radius, every
10 degrees. The outermost ridges lie on it and relief only cuts inward.

The scene keeps a separate copy of the paint under each quad and four texels
more each way. A quad therefore covers 4 x 4 whole texels, and all windows, all
roots and all forks share one patch of paint. Nothing here reads original art."""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
RISE = math.sqrt(3 / 2)  # models.mjs multiplies heights by this
SHEET, CELL = 1024, 4
STEP = 10  # degrees between the radii of a limit
TAU = math.tau

# ------------------------------------------------- the space each may fill
# (height, radius at 0, 10 ... 350 degrees from map x towards map y), in tenths.
INCUBATOR_LIMIT = """
1 465 473 444 455 452 464 435 436 467 472 446 432 454 466 451 439 451 477 457 458 478 465 468 446 454 486 463 449 473 483 461 455 470 477 461 450
4 456 470 438 460 444 456 429 421 469 465 446 435 447 456 445 436 452 466 461 459 462 446 472 436 443 488 456 443 468 472 458 455 461 470 456 449
7 447 462 430 450 439 438 441 405 462 458 444 427 431 439 430 425 447 458 456 455 426 438 466 424 439 483 444 438 462 458 461 450 453 459 449 452
10 437 442 419 428 432 419 450 393 428 441 437 411 410 429 410 412 441 449 446 441 413 444 461 417 441 474 432 439 447 449 459 439 439 445 436 445
13 431 420 413 399 426 406 443 394 407 429 434 417 418 433 423 418 441 442 436 423 405 444 443 409 442 433 416 435 426 444 446 422 427 429 416 429
16 429 407 410 387 418 392 426 395 393 420 426 424 431 435 437 432 441 432 431 414 401 452 424 397 431 411 412 420 417 443 423 411 414 415 408 412
19 416 399 399 382 402 380 405 391 379 406 418 430 431 423 434 435 437 420 417 398 394 438 406 402 422 399 411 406 411 426 410 401 402 403 398 400
22 398 393 392 386 394 389 395 386 375 394 408 422 416 406 418 425 423 406 402 383 388 418 395 406 406 392 405 397 403 404 395 392 393 393 390 391
25 387 381 383 384 383 398 388 382 370 383 391 399 392 394 394 402 398 390 386 373 382 397 394 406 392 384 397 383 388 387 386 380 382 383 380 381
28 376 368 367 375 364 384 370 370 364 371 371 369 373 381 374 370 375 375 372 367 372 374 380 388 370 373 383 368 374 380 371 371 374 374 372 370
31 361 356 349 360 345 358 349 359 358 361 360 358 364 369 364 362 361 363 363 360 365 353 354 361 347 358 359 350 360 364 360 358 361 360 360 358
34 341 343 336 341 327 334 339 351 345 343 343 350 355 352 354 351 347 344 344 344 351 344 339 333 327 339 337 335 343 342 339 342 344 344 344 341
37 318 322 322 320 309 315 330 330 322 316 314 331 332 326 335 331 321 314 319 319 326 328 326 314 309 317 318 320 321 317 319 324 326 325 327 324
40 300 300 303 295 287 301 304 292 300 293 292 301 301 296 303 300 295 291 298 302 292 298 310 299 289 294 301 305 301 300 304 311 312 309 312 307
43 278 277 280 273 265 272 269 268 280 278 269 272 275 274 274 271 268 272 281 278 272 268 275 273 267 273 278 281 278 278 284 289 289 286 288 286
46 251 251 259 258 245 242 251 258 256 252 252 256 262 266 259 255 255 249 252 253 252 253 243 238 243 253 257 257 250 249 255 260 259 256 259 260
49 217 222 234 233 224 210 225 236 224 228 239 241 243 245 240 239 237 231 221 221 232 226 211 208 217 227 231 228 221 215 219 223 224 223 225 224
51 190 197 205 206 202 193 189 198 205 210 224 229 222 219 224 227 225 215 204 203 196 192 185 190 196 200 203 200 194 188 189 192 194 196 195 192
53 163 168 176 180 178 167 160 158 166 185 198 202 197 192 198 201 200 193 180 165 156 155 157 163 173 177 177 172 165 162 160 162 165 168 166 163
55 136 140 148 154 153 143 132 124 121 126 147 166 169 165 173 167 157 134 122 119 121 126 132 143 149 151 150 144 138 134 134 135 136 138 137 136
57 98 99 102 111 111 108 102 94 89 78 82 87 103 108 101 89 87 78 81 88 93 96 102 107 108 109 106 99 96 95 95 95 97 99 98 97
58.5 59 60 61 65 67 68 66 67 67 67 68 70 73 76 73 71 70 68 67 66 66 66 65 65 66 63 61 58 57 57 56 59 60 64 61 61
59.5 28 29 30 31 34 36 38 40 42 44 46 48 50 51 50 48 48 46 44 42 40 38 36 34 32 30 28 27 27 26 25 25 25 27 28 27
"""
SPAWNING_LIMIT = """
1 306 303 305 310 315 303 303 304 313 302 310 309 302 302 304 312 303 308 304 305 303 312 311 302 301 304 315 303 313 309 300 302 310 310 306 314
6 307 304 300 306 310 297 311 306 298 302 314 299 299 297 299 306 306 296 305 312 299 311 305 300 307 307 298 303 310 299 299 298 300 311 302 301
11 298 307 310 301 306 310 309 297 300 314 295 296 302 310 300 296 306 305 295 303 315 307 301 318 313 297 301 315 296 299 307 308 299 298 311 304
15 301 318 317 299 301 318 317 299 307 307 298 308 314 315 313 301 301 310 298 316 318 303 299 314 318 300 307 308 299 310 316 316 309 299 306 304
17 309 317 314 298 304 315 316 307 315 309 307 316 307 311 310 311 310 315 309 320 314 302 298 314 316 308 315 311 312 314 310 310 314 311 312 315
19 313 316 310 303 308 309 319 313 318 314 315 311 308 313 308 312 312 315 312 321 311 304 304 311 318 314 318 314 316 310 312 312 311 317 315 318
22 319 319 300 315 309 301 317 319 318 315 313 319 322 321 320 315 315 316 317 317 302 307 320 302 317 319 319 317 314 320 323 322 320 317 315 317
25 326 316 299 323 314 299 317 326 316 308 317 327 324 317 326 325 311 311 323 319 300 310 326 303 316 327 316 309 320 329 320 320 328 321 312 311
28 324 311 299 322 315 298 312 325 305 307 321 329 316 307 326 327 313 305 321 315 298 314 325 303 310 324 307 308 325 330 313 310 328 325 308 307
30 318 304 293 318 311 291 305 319 298 302 321 324 307 300 318 324 309 297 314 308 291 309 320 296 304 318 298 302 323 324 305 303 324 323 304 300
32 305 291 283 309 302 280 293 306 284 291 313 314 302 298 307 316 301 285 303 295 281 298 310 283 292 306 284 292 315 312 301 300 313 315 293 285
34 279 270 263 290 280 261 270 278 269 270 291 292 286 283 288 295 266 269 283 271 265 275 287 262 269 278 271 268 293 292 285 285 292 291 269 269
36 254 246 240 245 241 240 246 253 252 242 236 239 247 247 243 237 234 249 256 248 241 244 248 240 246 255 252 241 237 241 246 250 242 233 243 254
38 232 225 221 223 222 220 227 230 232 222 219 219 223 228 220 220 220 230 229 228 221 221 220 220 226 230 232 223 219 220 228 224 220 220 223 231
40 214 207 204 204 204 204 208 214 209 201 202 204 208 209 206 203 200 206 213 209 202 204 204 203 207 214 210 202 203 206 210 210 206 203 202 208
42 190 182 185 191 191 184 181 191 192 186 188 189 192 193 190 189 187 190 193 183 181 191 191 187 182 190 193 187 189 191 193 193 191 189 187 193
44 173 165 173 182 183 171 165 173 175 175 179 181 183 183 181 180 178 175 175 165 169 182 181 175 165 171 175 176 181 182 183 184 183 181 174 176
46 165 158 169 177 178 166 159 166 174 175 178 178 181 182 179 178 176 174 168 159 164 178 177 171 159 166 174 176 180 180 182 183 180 178 177 175
49 167 156 164 170 172 160 156 168 175 182 179 179 182 183 179 179 183 179 169 157 159 171 168 166 156 168 174 184 181 179 183 183 181 181 184 176
52 173 161 160 167 166 158 163 173 185 192 185 185 184 180 186 184 191 190 175 162 157 165 168 161 159 174 184 192 186 186 183 182 187 187 192 183
54 176 166 163 171 168 163 167 176 187 192 186 188 181 176 186 186 190 191 178 170 161 168 172 163 166 175 188 193 187 188 180 179 188 187 192 188
56 170 160 155 167 162 155 161 169 183 186 182 184 175 172 182 181 185 187 172 163 153 162 168 156 159 169 183 187 182 184 175 174 185 182 188 183
57.5 153 138 138 156 149 137 139 154 171 173 172 173 169 167 174 173 173 173 158 146 135 147 157 139 141 154 171 174 173 175 170 169 176 172 175 170
58.5 127 111 120 138 132 119 115 131 153 158 159 163 159 157 164 161 157 157 137 117 117 129 139 117 118 130 153 158 159 166 159 159 165 160 160 153
59.5 78 88 93 110 105 96 86 83 103 133 138 146 147 144 149 140 133 103 84 84 93 102 109 92 93 80 111 133 138 151 146 146 151 140 113 91
60.5 60 62 65 69 67 64 62 58 48 66 103 121 125 122 126 110 76 39 59 61 63 68 70 64 62 59 57 64 103 124 125 124 121 100 47 37
"""

# The Incubator's crown stands to one side over its foot: (height, x, y).
LEAN = np.array([(0, -.5, 1.2), (6, 0, .3), (10, 1, -.1), (14, 2.4, -1.3), (18, 3.5, -2.4), (24, 4.5, -4.1), (30, 5.4, -5.1),
                 (36, 6.1, -6.2), (42, 6.3, -6.3), (48, 6.9, -7.3), (58, 8.4, -8.4), (62, 8.4, -8.4)])
# (degrees, height, size, sunk) of its pods, as the front of the original shows
# them. The crown pod stands clear of the lower ones round it.
PODS = [(95, 49, 15.5, 0), (-13, 42, 10, 1), (119, 18.6, 10.5, 1.2), (-22, 55, 8.7, .4), (4, 17, 9.5, .3), (-7, 28.7, 8, 1.8), (45, 7, 8.5, .2),
        (45, 30.4, 7.4, 3), (23, 10.9, 7.1, 1.4), (30, 39.2, 7, 2.4), (62, 18.6, 7, .4), (26, 27, 4.5, 2.8), (78, 6, 5, 1.6),
        (95, 4.5, 6.5, 0), (-23, 11.8, 6, 1.2), (77, 13.2, 3.5, 3), (88, 24, 5, 2.8), (113, 34, 5, 3.4), (32, 51, 5, 1.2),
        (68, 33, 3.5, 3.8), (128, 5, 7, .1)]

# (degrees, height, half width, half height, tilt) of the Spawning Chamber's
# windows. Those outside -10 to 140 degrees face away in the original: inferred.
WINDOWS = [(a, 23.4, 5.7, 10.4, .10) for a in (31, 67, 102, 137, 173, 209, 245, 281, 317, 353)] + \
    [(a, 48.6, 5.0, 8.4, .12) for a in (16, 82, 160, 232, 304)] + [(a, 37.2, 4.0, 5.6, 0) for a in (122, 196, 268, 340)]

# Its roots end in claws: the middle line at four stations, then the fork's.
ROOTS = """
25.6 0.4 36.3 0.5 43.8 2.9 50.0 6.8 / 37.4 0.6 41.4 -3.7 45.1 -9.1 47.4 -13.9
22.5 12.3 29.6 16.2 33.1 20.4 35.1 25.2 / 30.2 16.6 34.3 14.4 38.6 11.4 41.6 8.5
11.4 22.9 16.1 32.5 17.5 40.3 16.9 47.7 / 16.6 33.5 22.3 35.1 28.8 36.0 34.1 35.8
0.3 25.6 0.4 36.7 -1.8 44.7 -5.7 51.3 / 0.4 37.8 4.8 41.9 10.4 45.7 15.4 48.1
-9.6 23.8 -13.6 33.8 -18.6 40.2 -24.6 44.7 / -14.0 34.9 -11.5 40.3 -7.8 45.8 -4.1 49.8
-22.0 13.1 -29.4 17.5 -35.2 18.6 -40.8 18.1 / -30.1 17.9 -30.5 22.8 -30.2 28.2 -29.3 32.5
-25.0 5.5 -35.9 8.0 -44.3 7.5 -51.7 5.1 / -37.1 8.2 -40.2 13.5 -42.8 19.8 -44.1 25.2
-23.3 -10.5 -30.9 -14.0 -34.9 -17.9 -37.4 -22.7 / -31.6 -14.3 -35.6 -11.8 -39.7 -8.5 -42.7 -5.3
-18.0 -18.2 -23.6 -23.9 -25.8 -28.8 -26.3 -33.9 / -24.1 -24.4 -28.6 -23.5 -33.5 -21.8 -37.2 -19.9
-7.2 -24.6 -10.1 -34.3 -10.1 -41.7 -8.1 -48.3 / -10.4 -35.3 -15.5 -37.6 -21.5 -39.3 -26.6 -40.0
6.0 -24.9 8.2 -34.2 11.8 -40.1 16.5 -44.5 / 8.4 -35.2 5.2 -39.4 0.9 -43.6 -3.0 -46.4
16.7 -19.4 22.5 -26.2 27.9 -29.4 33.7 -30.8 / 23.1 -26.9 22.0 -31.8 20.0 -37.0 17.8 -41.1
22.8 -11.6 30.5 -15.5 36.3 -16.2 41.9 -15.3 / 31.2 -15.8 31.9 -20.7 32.0 -26.1 31.4 -30.5
"""

# ------------------------------------------------------------------- noise


def fade(t):
    return t * t * (3 - 2 * t)


def step(a, b, x):
    return fade(np.clip((x - a) / (b - a), 0, 1))


def dice(q, salt=0):
    """Repeatable noise from whole numbers, 0 to 1."""
    q = q.astype(np.int64)
    h = (q[..., 0] * 73856093 ^ q[..., 1] * 19349663 ^ q[..., 2] * 83492791 ^ salt * 2654435761) & 0xFFFFFFFF
    for m in (0x85EBCA6B, 0xC2B2AE35):
        h = ((h ^ h >> 15) * m) & 0xFFFFFFFF
    return (h ^ h >> 16) / 4294967296


def noise(p, size, salt=0):
    q = p / size
    i = np.floor(q)
    f = fade(q - i)
    out = 0
    for c in np.ndindex(2, 2, 2):
        out = out + np.prod(np.where(np.array(c) == 1, f, 1 - f), -1) * dice(i + np.array(c), salt)
    return out


def cloud(p, size, salt=0):
    return (noise(p, size, salt) * 4 + noise(p, size / 2, salt + 1) * 2 + noise(p, size / 4, salt + 2)) / 7


def pebbles(p, size, salt=0):
    """Round beads: 1 in the middle of each, 0 between them."""
    q = p / size
    i = np.floor(q)
    best = np.full(p.shape[:-1], 9.0)
    for c in np.ndindex(3, 3, 3):
        k = i + np.array(c) - 1
        at = k + .5 + .7 * (np.stack([dice(k, salt + s) for s in (1, 2, 3)], -1) - .5)
        best = np.minimum(best, ((q - at) ** 2).sum(-1))
    return 1 - np.clip(np.sqrt(best) / .8, 0, 1)


def mix(a, b, t):
    return a + (np.asarray(b, float) - a) * np.asarray(t)[..., None]


# ------------------------------------------------------------------- shape


class Limit:
    """The outline of a building as a radius round a (leaning) axis."""

    def __init__(self, text, top, lean=None, middle=(0, 0)):
        rows = np.array([[float(v) for v in line.split()] for line in text.strip().splitlines()])
        self.z, self.r, self.top, self.lean, self.middle = rows[:, 0], rows[:, 1:] / 10, top, lean, np.array(middle)

    def radius(self, a, z):
        a = np.asarray(a) / STEP % (360 // STEP)
        i = np.floor(a).astype(int) % (360 // STEP)
        f = a - np.floor(a)
        k = np.clip(np.searchsorted(self.z, z) - 1, 0, len(self.z) - 2)
        t = np.clip((z - self.z[k]) / (self.z[k + 1] - self.z[k]), 0, 1)
        side = lambda n: self.r[n, i] * (1 - f) + self.r[n, (i + 1) % (360 // STEP)] * f
        out = side(k) * (1 - t) + side(k + 1) * t
        last = self.z[-1]
        return np.where(z > last, side(np.full_like(k, len(self.z) - 1)) * np.sqrt(np.clip((self.top - z) / (self.top - last), 0, 1)), out)

    def axis(self, z):
        if self.lean is None:
            return np.broadcast_to(self.middle, (*np.shape(z), 2))
        return np.stack([np.interp(z, self.lean[:, 0], self.lean[:, k]) for k in (1, 2)], -1)

    def point(self, a, z, inset=0.0):
        c, r, t = self.axis(z), np.maximum(0, self.radius(a, z) - inset), np.radians(a)
        return np.stack([c[..., 0] + r * np.cos(t), c[..., 1] + r * np.sin(t), np.broadcast_to(z, r.shape)], -1)


class Model:
    def __init__(self, name, at):
        self.name, self.at = name, at  # where Blender shows it; the loader ignores this
        self.points, self.uvs, self.quads = [], [], []
        self.count = 0

    def patch(self, points, spot, turned=None):
        """A grid of points over a patch of the sheet, one cell per quad. Rows
        climb and columns turn from map y to map x, seen from outside. turned
        marks the quads that fold along their other diagonal."""
        rows, cols = points.shape[:2]
        u = spot[0] + CELL * np.arange(cols)
        v = spot[1] + CELL * np.arange(rows)
        self.points.append(points.reshape(-1, 3))
        self.uvs.append(np.stack(np.broadcast_arrays(u[None], v[:, None]), -1).reshape(-1, 2))
        i = self.count + np.arange(rows * cols).reshape(rows, cols)
        quads = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1)
        if turned is not None:
            quads = np.where(turned[..., None], np.roll(quads, -1, -1), quads)
        self.quads.append(quads.reshape(-1, 4))
        self.count += rows * cols

    def object(self, material):
        p, uv, q = np.concatenate(self.points), np.concatenate(self.uvs) / SHEET, np.concatenate(self.quads)
        # A quad with a side of no length becomes the one triangle it is.
        faces = []
        for a, b, c, d in q:
            for t in ((a, b, c), (a, c, d)):
                x, y, z = p[list(t)]
                if np.linalg.norm(np.cross(y - x, z - x)) > 1e-5:
                    faces.append(t)
        me = bpy.data.meshes.new(self.name)
        # Blender's y runs against the map's, and so does the exporter's.
        me.from_pydata(np.stack([p[:, 0], -p[:, 1], p[:, 2] / RISE], -1).tolist(), [], [tuple(int(i) for i in f) for f in faces])
        layer = me.uv_layers.new(name="UVMap")
        corner = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", corner)
        layer.data.foreach_set("uv", np.stack([uv[corner, 0], 1 - uv[corner, 1]], -1).ravel())
        me.materials.append(material)
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        ob = bpy.data.objects.new(self.name, me)
        ob.location = (self.at[0], -self.at[1], 0)
        bpy.context.scene.collection.objects.link(ob)
        return len(faces)


SURFACE = np.full((SHEET, SHEET, 3), 40, float)


def folds(points, middle):
    """Which quads lie closer to the real surface along the other diagonal."""
    a, b, c, d = points[:-1, :-1], points[1:, :-1], points[1:, 1:], points[:-1, 1:]
    return np.linalg.norm((b + d) / 2 - middle, axis=-1) < np.linalg.norm((a + c) / 2 - middle, axis=-1)


def between(grid, turned=None):
    """Values at the middle of every texel of a patch, as its triangles show them."""
    rows, cols = grid.shape[0] - 1, grid.shape[1] - 1
    v, u = [(np.arange(n * CELL) + .5) / CELL for n in (rows, cols)]
    i, j = v.astype(int), u.astype(int)
    f, g = [np.broadcast_to(q, (len(v), len(u)))[..., None] for q in ((v - i)[:, None], (u - j)[None, :])]
    a, b, c, d = [grid[np.ix_(i + y, j + x)] for y, x in ((0, 0), (1, 0), (1, 1), (0, 1))]
    straight = np.where(f >= g, a + f * (b - a) + g * (c - b), a + g * (d - a) + f * (c - d))
    if turned is None:
        return straight
    other = np.where(f + g <= 1, a + f * (b - a) + g * (d - a), c + (1 - f) * (d - c) + (1 - g) * (b - c))
    return np.where(turned[np.ix_(i, j)][..., None], other, straight)


def paint(spot, color):
    h, w = color.shape[:2]
    x, y = spot
    if x + w > SHEET or y + h > SHEET:
        raise ValueError("The sheet is full")
    SURFACE[y:y + h, x:x + w] = np.clip(color, 0, 255)


def shell(limit, cols, rows, low=0.0):
    """Angles and heights of a grid with even steps along the outline."""
    z = np.linspace(low, limit.top, 600)
    r = np.array([limit.radius(np.arange(0, 360, STEP), np.full(360 // STEP, q)).mean() for q in z])
    far = np.concatenate([[0], np.cumsum(np.hypot(np.diff(z), np.diff(r)))])
    return np.stack(np.meshgrid(np.arange(cols + 1) * 360 / cols, np.interp(np.linspace(0, far[-1], rows + 1), far, z)), -1)


# --------------------------------------------------------------- Incubator


def incubator(spot):
    limit = Limit(INCUBATOR_LIMIT, 60.0, LEAN)
    m = Model("incubator", (48, 48))
    # The far side is not in the original: more pods of the same kind.
    rnd, size, sunk = np.random.default_rng(11), [q[2] for q in PODS], [q[3] for q in PODS]
    pods = [limit.point(np.float64(a), np.float64(z)) for a, z, *_ in PODS]
    for _ in range(6000):
        a, z, r = rnd.uniform(140, 322), 57 * rnd.random() ** 1.2, rnd.choice((4.5, 6.5, 9, 12))
        p = limit.point(np.float64(a), np.float64(z))
        if all(np.linalg.norm(p - q) > .92 * (r + k) + 1.5 for q, k in zip(pods, size)):
            pods.append(p)
            size.append(r)
            sunk.append(2.8 * rnd.random() * (1 - r / 18))
    pods, size, sunk = np.array(pods), np.array(size), np.array(sunk)
    pods[:, 2] -= .45 * np.minimum(0, pods[:, 2] - 15)

    def seams(p):
        """Distance to the nearest seam between two pods, and who meets there."""
        w = p + 6 * np.stack([cloud(p, 10, s) - .5 for s in (3, 13, 23)], -1)
        # Near the ground the pods hang down like folds.
        w[..., 2] -= .45 * np.minimum(0, w[..., 2] - 15)
        d = ((w[..., None, :] - pods) ** 2).sum(-1) - size ** 2
        k = np.argsort(d, -1)[..., :3]
        a, b, c = [np.take_along_axis(d, k[..., n:n + 1], -1)[..., 0] for n in range(3)]
        gap = np.linalg.norm(pods[k[..., 0]] - pods[k[..., 1]], axis=-1)
        pair = np.stack([np.minimum(k[..., 0], k[..., 1]), np.maximum(k[..., 0], k[..., 1]), np.zeros_like(k[..., 0])], -1)
        return (b - a) / (2 * gap), (c - a) / (2 * gap), k[..., 0], k[..., 1], pair

    def vein(p):
        d, third, who, other, pair = seams(p)
        # Some seams carry no vein; it runs out a little way past the last fork.
        bare = step(.56, .60, dice(pair, 5)) * step(1.5, 6, third)
        wide = (.62 + .45 * dice(pair, 6) + .45 * (1 - step(0, 4, third))) * (.75 + .5 * noise(p, 5, 30)) * (1 - .9 * bare)
        return d, wide, who, other, bare

    def relief(p):
        d, wide, who, other, bare = vein(p)
        full = .8 * size[who]
        pod = 1 - np.clip(d / full, 0, 1)
        foot = 1 - step(2, 12, p[..., 2])
        level = .2 * sunk[who] + .2 * (sunk[other] - sunk[who]) * .5 * (1 - fade(np.clip(d / 3.5, 0, 1)))
        cut = level + (1.8 + .2 * size[who] + 1.6 * foot) * pod ** 2.4 * (1 - .6 * bare) + .35 * cloud(p, 6, 40) * (1 - pod)
        return np.maximum(0, cut - 1.15 * np.exp(-(d / (.35 + wide * 1.1)) ** 2) * (1 - bare)) + .5 * bare * np.exp(-(d / 1.3) ** 2)

    cols, rows = 160, 56
    g = shell(limit, cols, rows)
    # Move the nearest corners on to each seam, or slanting veins turn to stairs.
    for _ in range(3):
        a, z = g[..., 0], g[..., 1]
        p = limit.point(a, z)
        d = seams(p)[0]
        e = .4
        r = np.maximum(3, limit.radius(a, z))
        da, dz = np.degrees(e / r), e
        up = (seams(limit.point(a, np.minimum(limit.top - .01, z + dz)))[0] - d) / e
        side = (seams(limit.point(a + da, z))[0] - d) / e
        k = np.where(d < 1.05, -d / np.maximum(.3, up ** 2 + side ** 2), 0) * .7
        k[:2] = k[-3:] = 0
        k[:, -1] = k[:, 0]
        g = np.stack([a + np.clip(np.degrees(side * k / r), -.42 * 360 / cols, .42 * 360 / cols), z + np.clip(up * k, -.45, .45)], -1)
    a, z = g[..., 0], g[..., 1]
    a[:, -1], z[:, -1] = a[:, 0] + 360, z[:, 0]

    def surface(a, z):
        base = limit.point(a, z)
        cut, top = relief(base), step(56, 60, z)
        points = limit.point(a, z, cut * (1 - top))
        points[..., 2] -= cut * top + .1 * top
        return base, points

    base, points = [q[::-1].copy() for q in surface(a, z)]
    base[:, -1], points[:, -1] = base[:, 0], points[:, 0]
    middle = lambda q: ((q[:-1, :-1] + q[1:, :-1] + q[1:, 1:] + q[:-1, 1:]) / 4)[::-1]
    turned = folds(points, surface(middle(a), middle(z))[1])
    m.patch(points, spot, turned)
    p, q = between(points, turned), between(base, turned)
    d, wide, who, other, bare = vein(q)
    own = dice(np.stack([who] * 3, -1), 9)
    dome = np.clip(d / (.75 * size[who]), 0, 1)
    c = mix(np.broadcast_to([44, 86, 30], p.shape), [112, 158, 54], fade(np.clip(dome * 1.4, 0, 1)))
    c = mix(c, [222, 218, 112], step(.45, 1.05, dome * (.45 + .95 * cloud(q, 8, 60))) * (.25 + .75 * own))
    c = mix(c, [50, 92, 36], .75 * step(.52, .72, cloud(q, 6, 70)))
    bead = pebbles(q, 1.6, 80)
    c = c * (.78 + .42 * bead)[..., None]
    c = mix(c, [24, 38, 18], .8 * np.exp(-((d - wide * 1.2) / (.25 + .55 * wide)) ** 2) * (d > wide))
    c = mix(c, [26, 42, 20], .7 * bare * np.exp(-(d / .8) ** 2))
    on = (1 - step(.75, 1.15, d / np.maximum(.05, wide))) * (1 - bare)
    cord = mix(np.broadcast_to([168, 40, 24], p.shape), [246, 128, 86], (1 - np.clip(d / wide, 0, 1)) ** 1.3 * (.55 + .6 * noise(q, 2.6, 90)))
    c = c + (cord - c) * on[..., None]
    c = c * (1.14 - .085 * np.clip(relief(q), 0, 6) * (1 - .6 * on))[..., None]
    c = c * (.70 + .30 * step(-1, 6, p[..., 2]))[..., None]
    paint(spot, c)
    return m


# ---------------------------------------------------------------- Spawning


SHELL = np.array([134, 143, 164.0])


def spawning(spot, lens, root, fork):
    limit = Limit(SPAWNING_LIMIT, 61.6, middle=(.8, -.8))
    m = Model("spawning", (157, 52))

    def window(a, z, w):
        """Polar place in a window: 1 on its edge."""
        at, high, wide, tall, tilt = w
        x = np.radians((a - at + 180) % 360 - 180) * limit.radius(np.float64(at), np.float64(high))
        y = z - high
        x = x + tilt * y
        return np.hypot(x / (wide * (1 + .10 * np.clip(y / tall, -1, 1))), y / tall)

    feet = []
    for line in ROOTS.strip().splitlines():
        x, y = [float(v) - c for v, c in zip(line.split(), limit.middle)]
        feet.append(math.degrees(math.atan2(y, x)))

    def bell(a, z):
        # It draws in between the roots.
        near = np.min([np.abs((a - q + 180) % 360 - 180) for q in feet], 0)
        return limit.radius(a, z) - .05 - .8 * (1 - step(0, 15, z)) * step(3, 12, near)

    def relief(a, z, p):
        cut = .4 * step(.35, .75, cloud(p, 13, 100))
        near = np.min([window(a, z, w) for w in WINDOWS], 0)
        return cut + .8 * (1 - step(1.25, 1.75, near)) + 2.4 * (1 - step(.94, 1.16, near)), near

    def place(a, z, cut):
        c, r, t = limit.axis(z), np.maximum(0, bell(a, z) - cut), np.radians(a)
        return np.stack([c[..., 0] + r * np.cos(t), c[..., 1] + r * np.sin(t), z], -1)

    cols, rows = 112, 46
    g = shell(limit, cols, rows)
    a, z = g[..., 0], g[..., 1]
    base = limit.point(a, z)
    cut, _ = relief(a, z, base)
    cut[:, -1] = cut[:, 0]
    top = step(57, 61, z)
    points = place(a, z, cut * (1 - top))
    points[..., 2] -= .5 * top
    points[-1, :, :2] = limit.middle
    m.patch(points[::-1], spot)
    p = between(points[::-1])
    turn, high = between(g[::-1])[..., 0], between(g[::-1])[..., 1]
    cut, near = relief(turn, high, p)
    c = mix(np.broadcast_to(SHELL, p.shape), [204, 216, 232], step(.45, .72, cloud(p, 10, 110)) * .85)
    c = mix(c, [82, 78, 104], step(.50, .75, cloud(p, 8, 120)) * .5)
    c = c * (.86 + .22 * noise(p, 1.6, 130))[..., None]
    c = mix(c, [66, 58, 78], .5 * np.exp(-((near - 1.2) / .16) ** 2) * (1 - step(54, 58, high)))
    c = c * (.55 + .45 * step(0, 14, high))[..., None]
    paint(spot, c)

    # Every window: the shell's lip rolls in, then a leathery egg swells out.
    sides = 24
    turn = np.arange(sides + 1) * TAU / sides
    profile = [(1.26, 2.8), (1.16, 1.3), (1.08, .8), (1.01, 1.2), (.96, 2.2), (.84, 1.3), (.62, .5), (.32, .1), (0, 0)]
    for w in WINDOWS:
        at, high, wide, tall, tilt = w
        r0 = limit.radius(np.float64(at), np.float64(high))
        gx, gy = [q.ravel() for q in np.meshgrid(np.linspace(-1.1, 1.1, 9) * wide, np.linspace(-1.1, 1.1, 9) * tall)]
        near = np.hypot(gx / wide, gy / tall) < 1.15
        gx, gy = gx[near], gy[near]
        old = limit.radius(at + np.degrees(gx / r0), high + gy)
        terms = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)
        bend = np.linalg.lstsq(terms(gx, gy), old, rcond=None)[0]
        drop = max(0, np.percentile(terms(gx, gy) @ bend - old, 85)) + .05
        sheet = lambda x, y: terms(x, y) @ bend - drop
        rings = []
        for s, sink in profile:
            y = s * tall * np.sin(turn)
            x = s * wide * np.cos(turn) * (1 + .10 * np.clip(y / tall, -1, 1)) - tilt * y
            aa, zz = at + np.degrees(x / r0), high + y
            hold = limit.radius(aa, zz) - .05
            # Eggs are smooth: a curved sheet under the uneven old outline.
            r = np.minimum(hold, (hold if s > 1.2 else sheet(x, y)) - sink)
            c = limit.axis(zz)
            rings.append(np.stack([c[..., 0] + r * np.cos(np.radians(aa)), c[..., 1] + r * np.sin(np.radians(aa)), zz], -1))
        m.patch(np.array(rings)[:, ::-1], lens)
    s = between(np.broadcast_to(np.array([q[0] for q in profile])[:, None, None], (len(profile), sides + 1, 1)))[..., 0]
    t = between(np.broadcast_to(turn[::-1][None, :, None], (len(profile), sides + 1, 1)))[..., 0]
    flat = np.stack([s * np.cos(t) * 5, s * np.sin(t) * 8.6, np.zeros_like(s)], -1)
    egg = mix(np.broadcast_to([140, 90, 58], flat.shape), [244, 192, 138], np.clip(1 - s, 0, 1) ** .7 * (.65 + .5 * noise(flat, 2.4, 140)))
    egg = mix(egg, [80, 50, 48], step(.72, .96, s))
    egg = egg * (.80 + .34 * pebbles(flat, 1.5, 150))[..., None]
    lip = mix(np.broadcast_to([92, 92, 114], flat.shape), [168, 178, 198], np.exp(-((s - 1.08) / .06) ** 2))
    paint(lens, mix(egg, lip, step(.95, 1.0, s)))

    # Roots: knuckled limbs with a keel that split into two claws. These are the
    # heights and radii of the old ones, whose six flat sides leave 0.87 of it.
    main = [(9, 3.9), (7.6, 3.47), (5.6, 3.04), (4.1, 2.6), (3.3, 2.34), (2.8, 2.08), (2.4, 1.82), (1.7, 1.47), (1.1, 1.13), (.6, .78)]
    side = [(3.6, 2.08), (3.2, 1.87), (2.6, 1.65), (2, 1.43), (1.4, 1.17), (.9, .91), (.5, .65)]

    def limb(line, stations, sides, spot):
        pts = np.array(line).reshape(4, 2)
        keys = np.concatenate([[2 * pts[0] - pts[1]], pts, [2 * pts[3] - pts[2]]])
        t = np.linspace(0, 3, len(stations))
        i = np.clip(t.astype(int), 0, 2)
        f = (t - i)[:, None]
        a, b, c, d = [keys[i + k] for k in range(4)]
        flat = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
        mid = np.column_stack([flat, [q[0] for q in stations]])
        along = np.gradient(mid, axis=0)
        along /= np.linalg.norm(along, axis=1)[:, None]
        out = np.stack([-along[:, 1], along[:, 0], 0 * along[:, 0]], -1)
        out /= np.linalg.norm(out, axis=1)[:, None]
        up = np.cross(along, out)
        turn = np.arange(sides + 1) * TAU / sides
        rows = []
        for n, (_, r) in enumerate(stations):
            r = r * (.84 if n % 3 != 1 else .79)
            keel = 1 - .1 * np.cos(turn) ** 2 * (np.sin(turn) > .05)
            tip = .3 if n == len(stations) - 1 else 1
            rows.append(mid[n] + (np.cos(turn) * r * keel * tip)[:, None] * out[n] + (np.sin(turn) * r * tip)[:, None] * up[n])
        rows = np.array(rows)
        rows[..., 2] = np.maximum(0, rows[..., 2])
        m.patch(rows, spot)

    for line in ROOTS.strip().splitlines():
        first, second = [[float(v) for v in half.split()] for half in line.split("/")]
        limb(first, main, 10, root)
        limb(second, side, 6, fork)
    for spot, sides, n in ((root, 10, len(main)), (fork, 6, len(side))):
        v, u = np.mgrid[0:(n - 1) * CELL, 0:sides * CELL] + .5
        turn, far = u / (sides * CELL) * TAU, v / ((n - 1) * CELL)
        q = np.stack([np.cos(turn) * 3, np.sin(turn) * 3, far * 26], -1)
        c = mix(np.broadcast_to([92, 98, 120], q.shape), [182, 194, 214], step(-.1, 1, np.sin(turn)) * (.6 + .5 * noise(q, 3, 160)))
        c = c * (.80 + .28 * cloud(q, 5, 170))[..., None]
        paint(spot, c * (.5 + .5 * step(-1, .1, np.sin(turn)))[..., None])
    return m


# ------------------------------------------------------------------- export


def main(output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Where each patch of paint starts. Every patch lies on whole cells.
    models = [incubator((0, 0)), spawning((0, 228), (452, 228), (452, 264), (496, 264))]
    image = bpy.data.images.new("paint", SHEET, SHEET, alpha=False)
    pixels = np.ones((SHEET, SHEET, 4), np.float32)
    pixels[..., :3] = np.rint(SURFACE[::-1]) / 255
    image.pixels.foreach_set(pixels.ravel())
    image.file_format = "PNG"
    image.pack()
    mat = bpy.data.materials.new("flesh")
    mat.use_nodes = True
    mat.use_backface_culling = True
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Roughness"].default_value = .55
    texture = mat.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = image
    mat.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    for model in models:
        print(model.name, model.object(mat), "triangles")
    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB", export_yup=True, export_normals=False,
                              export_tangents=False, export_animations=False, export_image_format="AUTO", export_apply=False)
    print(output, output.stat().st_size, "bytes")


main(Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else HERE.parent / "models/incubator-spawning.glb")
