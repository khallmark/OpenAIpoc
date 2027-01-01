// What a fight leaves lying about. The original keeps this in three places:
//  - FEATMAP.DAT, LEFTMAP.DAT, RIGHTMAP.DAT and GROUNMAP.DAT hold 86 bytes a part.
//    The u16 at byte 60 is its damaged form, which takes its place when it is destroyed.
//  - A part without one falls when an explosion destroys it, as does whatever loses
//    its support.
//  - RUBBLE.DAT lists five heaps for props and floors, and five for each wall. Where a
//    part lands, the first heap appears. Each later one turns it into the next.

import {FALL} from './collapse.js';

// The library model of each damaged prop, and the atlas numbers of the props on the
// maps that become it. A prop whose damaged form has no model here just vanishes. A number
// after @ is the turn of a wreck that has only one; the others turn from tile to tile.
const remains={
    '01':{
        'senate-rubble-cairn':'168 174 184 190 196 201 207 213 219 228 234 240 246 253 258 282 298 308 314 320 330 336 342 346 350 363',
        'senate-rubble-fin':'166 172 178 182 188 194 199 205 211 217 232 238 244 249 252 256 274 286 292 296 302 306 312 318 324 328 334 340',
        'senate-rubble-scatter':'167 173 183 189 195 200 206 212 218 227 233 239 245 251 257 263 269 281 287 293 297 303 307 313 319 325 329 335 341 345 349',
        'senate-rubble-shards':'163 169 175 179 185 191 202 208 214 220 229 235 241 254 259 265 271 299 309 315 321 331 337 343 347 364',
        'senate-rubble-spire':'165 171 177 181 187 193 198 204 210 216 231 237 243 248 255 261 267 273 285 291 295 301 305 311 317 323 327 333 339 344',
        'senate-rubble-stump':'164 170 176 180 186 192 197 203 209 215 221 230 236 242 247 284 290 294 300 310 316 322 332 338 348 365',
        'shattered-brush':'355 357 359 361',
        'shattered-elbow':'356 358 360 362',
        'shattered-pollard':'351'
    },
    '02':{
        'police-rubble-boulder':'207 213 219 231 237 243 249 254 259 265 276 282 294 322 328 334 338 344 350 356 362 368 372 384 386 392 398 410 415',
        'police-rubble-clump':'206 212 224 230 236 242 248 253 258 264 275 281 287 291 293 298 304 309 321 327 333 343 349 355 361 367 379 385 391 397 409 414',
        'police-rubble-prong':'388',
        'police-rubble-split':'205 211 217 229 235 241 247 252 257 263 269 274 280 286 303 308 320 326 332 336 342 348 354 360 366 378 390 396 408',
        'police-rubble-tusk':'337 373',
        'senate-rubble-cairn':'218 374 380',
        'senate-rubble-fin':'204 216 222 234 240 246 251 262 268 279 285 297 302 307 325 331 341 347 353 359 365 371 377 383 389 395 407 413',
        'senate-rubble-scatter':'369',
        'senate-rubble-spire':'203 209 215 221 227 233 239 245 256 261 267 273 278 284 290 296 301 306 324 330 340 346 352 358 364 370 376 382 394 400 406 412',
        'senate-rubble-stump':'202 208 214 226 232 238 244 250 255 260 266 272 277 283 295 323 329 339 345 351 357 363 375 381 387 393 399 411'
    },
    '03':{
        'hospital-rubble-mound':'86 92 99 122 128 134 147 153 157 163 169 178 192 210 216',
        'hospital-rubble-pillar':'87 93 98 100 109 114 118 123 129 135 140 143 148 154 158 164 170 179 181 190 193 204 211',
        'hospital-rubble-scatter':'88 94 101 110 115 119 130 136 141 144 149 155 159 165 171 175 180 182 185',
        'hospital-rubble-slabs':'89-90 95-96 102-103 105-106 111 116 120-121 131-132 137-138 145 150-151 160-161 166-167 183 186 194 205 212-214',
        'hospital-rubble-spike':'85 91 97 104 107 117 133 139 142 146 152 156 162 168 174 177 184 188 195 215'
    },
    '04':{
        'astrodome-rubble-mound':'160 166 172 178 184 189 195 201 207 213 224 229 235 246 252 278 282 287 295 300 306 311',
        'lifter-rubble-spike':'159 165 171 177 183 194 200 206 218 223 228 234 240 245 251 277 281 286 290 294 299 305 310 321',
        'police-rubble-tusk':'187',
        'school-rubble-prong':'163 169 175 181 192 198 204 210 216 221 226 232 238 243 249 255 275 285 293 297 303 308 314',
        'school-rubble-scatter':'162 168 180 186 191 197 209 215 220 231 237 242 248 274 280 284 288 292 296 302 313',
        'shattered-ash':'258 260 262 264',
        'shattered-elbow':'266',
        'shattered-pollard':'267',
        'shop-rubble-slabs':'158 164 170 176 182 188 199 205 211 217 222 227 233 239 244 250 276 289 298 304 309 315',
        'tubes-rubble-pillar':'161 167 173 179 185 190 196 208 219 225 230 236 241 247 253 273 279 283 291 301 307 312'
    },
    '05':{
        'astrodome-rubble-pillar':'143 155 161 179 194 205 211 214 225 231 237 243 249 255 261 273 278 293 299 317 323 328 334 350 354 360 364',
        'broken-pedestal':'151',
        'rescue-rubble-fork':'142 150 154 160 166 178 184 193 199 204 210 219 224 230 236 242 248 254 260 272 277 282 292 298 304 310 316 322 333 339 349 353 356 363',
        'rescue-rubble-scatter':'156 162 174 180 186 189 195 200 206 212 215 220 226 232 238 244 250 256 262 268 294 300 306 312 318 324 329 335 341 345 358 361-362 365',
        'rescue-rubble-stump':'141 149 153 159 165 177 183 192 198 203 209 218 223 229 235 241 247 253 259 271 276 281 297 303 309 315 321 327 332 338 344 348 352',
        'rescue-rubble-uprights':'148 152 157-158 163-164 175-176 181-182 187-188 190-191 196-197 201-202 207-208 213 221-222 227-228 233 239-240 245-246 251-252 257-258 263 269-270 274-275 295 302 307 314 319-320 325-326 330-331 336-337 342-343 346-347 351 355 359'
    },
    '06':{
        'lifter-rubble-spike':'211 217 221 223 233 235 241 245 251 255 257 261 263 267 269 279 285 287 291 312 318 322 324 329 335 337 355 357 361 363 365 373 375',
        'office-rubble-wedge':'213 219 225 231 237 243 249 253 259 265 277 283 289 295 301 306 309 314 320 327 333 339 345 351 359 367 377',
        'office-scrap-nail':'212 218 224 227 230 236 242 248 258 264 270 276 282 288 294 300 308 313 319 326 332 338 350 358 366 372 376',
        'office-scrap-pyre':'220 222 226 232 234 238 244 250 256 260 262 266 268 278 284 286 290 304 310-311 317 321 323 325 328 334 336 340 354 356 360 362 364 374'
    },
    '07':{
        'astrodome-rubble-pillar':'213 225 231 249 255 260 265 270 276 286 293 299 310 316 322 332 338 344 352 358 364 367 398',
        'broken-pedestal':'258',
        'corporate-rubble-fin':'215 221 233 239 245 251 257 261 267 272 278 284 290 295 301 306 312 318 324 328 334 340 346 354 360 369',
        'corporate-rubble-needle':'218 230 248 254 259 264 269 281 288 292 298 304 309 315 321 326 331 337 343 351 357 363 366 372',
        'corporate-rubble-scatter':'210 214 220 226 232 238 250 256 266 271 277 289 294 300 311 317 323 327 333 339 345 353 359 368 399',
        'corporate-rubble-stump':'212 217 223 229 235 247 253 263 268 274 280 297 303 314 320 325 330 336 342 348 350 356 362 365 371',
        'rescue-rubble-uprights':'211 216 228 234 246 252 262 273 279 291 296 302 313 319 329 335 341 347 349 355 361 370',
        'shattered-ash':'373 375 377 381 383 385 389-394',
        'shattered-spire':'379 387 395',
        'shattered-thicket':'380 388 396'
    },
    '08':{
        'collapse-rubble-leaner':'180 184 190 196 202 208 214 220 225 238 244 250 262 268 273 279 285 291 303 309 313 319 325 331 346 358 364 370 376',
        'office-rubble-wedge':'174 179 189 195 201 207 213 219 231 237 249 255 261 267 272 278 284 290 302 308 318 324 330 333 339 345 351 357 363 369 375',
        'port-scrap-arch':'173 178 188 194 200 206 218 223-224 236 242 248 254 260 266 271 277 307 317 323 329 356 362 368',
        'port-scrap-glow':'176 182 186 192 198 204 210 216 221 227-228 234 240 246 252 264 269 275 281 287 293 299 305 311 321 327 348 360 366 372 378 381',
        'port-scrap-nail':'172 177 183 187 193 199 205 211 217 222 229 235 241 247 253 259 265 270 276 282 288 294 300 306 312 322 328 355 361 367 373 379 382',
        'rescue-rubble-uprights':'175 181 185 191 197 203 209 215 226 233 239 245 251 263 274 280 286 292 310 314 320 326 332 341 347 353 359 365 371 377 380'
    },
    '10':{
        'astrodome-rubble-mound':'221 227 231 237 249 255 261 273 285 297 301 309 353 355 361 367 371 377 382 386 392 398 410',
        'astrodome-rubble-pillar':'222 228 232 244 256 262 274 286 302 310 350 354 356 362 378 387 393 405 417',
        'broken-pedestal':'230',
        'lifter-rubble-spike':'220 226 254 260 266 272 278 284 296 308 360 366 376 381 391 397 403',
        'park-rubble-fang':'202-203 205 207 210-211 213-215 218 224 234 236 240 242 246 248 250 252 258 264 267 269 276 279 282-283 294 299 304 306 312 314 316 318 320 322 324-325 327 329 331 333 335 337 339 341 345 349 352 358 364 368 372 374 384-385 396 401 407 409 413 415 418 420',
        'park-rubble-wedge':'204 206 208-209 212 216-217 223 229 233 238-239 243 245 251 257 263 268 275 280-281 287-288 298 300 303 305 311 313 315 317 319 321 323 328 330 334 336 338 342 348 351 357 363 373 375 379 383 388 390 394 400 406 411-412 414 416 419 421',
        'shop-rubble-slabs':'219 225 235 241 247 253 259 265 271 277 307 326 359 365 369 402 408'
    },
    '11':{
        'broken-pedestal':'120',
        'park-rubble-arch':'111 117 125 129 134 140 146 154 160 166 175 197 209 215 221 227 233 239 245 251 257 263 265',
        'park-rubble-buttress':'109 115 124 128 132 144 152 158 164 173 207 213 219 225 231 237 243 249 255 261 267',
        'park-rubble-crest':'110 116 121 133 139 145 148 153 159 165 174 208 214 220 226 238 244 250 256 262',
        'park-rubble-fang':'107 113 119 123 150 156 171 199 205 217 223 229 235 241 247 253 259',
        'park-rubble-wedge':'112 118 130 142 147 149 155 161 167 170 198 216 228 234 240 246 252 258 264',
        'police-rubble-clump':'108 114 131 141 143 151 157 172 200 206 218 224 236 248 254 260 266',
        'shattered-brush':'182 195',
        'shattered-elbow':'196',
        'shattered-fan':'176 183 188-191',
        'shattered-pollard':'185 192-193',
        'shattered-twin':'181 194'
    },
    '12':{
        'park-rubble-buttress':'197 203 208 212 218 224 230 236 242 248 254 260 265 268 274 282 288 294 303 309 315 320 326 331 337 343 349 355 361 367 373 379 385',
        'park-rubble-crest':'193 198 204 213 219 225 231 237 243 249 255 266 269 275 277 283 289 295 298 304 310 321 332 338 344 350 356 362 368 374 380 386 392',
        'police-rubble-clump':'196 202 207 211 217 223 229 235 241 247 253 259 264 267 273 281 287 293 302 308 314 319 325 330 336 342 348 354 360 366 372 378 384',
        'shop-rubble-cairn':'194 199 205 214 220 226 232 238 244 250 256 261 270 276 278 284 290 299 305 316 322 327 333 339 345 351 357 363 369 375 381',
        'shop-rubble-prong':'192 195 201 210 216 228 234 240 252 258 263 272 280 286 292 297 301 307 318 324 329 335 341 347 353 359 365 371 377 383',
        'shop-rubble-slabs':'200 206 215 221 227 233 239 245 251 257 262 271 279 285 291 296 300 306 312 317 323 328 334 340 346 352 358 364 370 376 382'
    },
    '14':{
        'broken-pedestal':'92',
        'collapse-rubble-leaner':'93 104 108 120 125 131 137 139 143 149 155 160 166 172 178 184',
        'district-rubble-cairn':'103 107 119 124 130 136 148 154 165 171 177 183 187',
        'district-rubble-shards':'94 99 105 109 126 132 140 144 150 156 161 167 173 179 185',
        'district-rubble-splinter':'101 111 117 122 134 138 142 146 152 158 163 169 175 181',
        'district-rubble-stump':'100 106 110 121 127 133 141 145 151 157 162 168 174 180 186',
        'district-rubble-tusk':'102 112 118 123 129 135 147 153 159 164 170 176 182'
    },
    '15':{
        'district-rubble-scatter':'158 164 170 172 194 200 205 223 229 235 246 252 257 263 269 275 285 291 297 303 309 315 320 326 344 349 355 361 366 375',
        'district-rubble-splinter':'371',
        'residence-rubble-scatter':'163 169 193 199 204 222 228 234 240 245 251 256 262 268 274 284 290 296 302 308 314 319 325 331 348 354 360 365 374 380'
    },
    '18':{
        'collapse-rubble-leaner':'103 109 129 141 217 223',
        'district-rubble-scatter':'102 108 128 140 222 228',
        'district-rubble-shards':'104 110 114 130 136 142 218 224',
        'hydro-rubble-fork':'107 113 133 139 155 221 227',
        'hydro-rubble-splinter':'106 112 116 132 138 154 220 226',
        'hydro-rubble-stump':'105 111 115 131 137 143 153 219 225',
        'round-vat-water':'193',
        'shattered-brush':'215',
        'shattered-elbow':'209 216',
        'shattered-fan':'204 211-212',
        'shattered-slender':'208 214',
        'shattered-snag':'200 202 206 210 213'
    },
    '19':{
        'collapse-rubble-leaner':'108 113 119 125 129 132 138 148 153 159 165 173 179 184 214 220 226 232 238 243 245 251 257',
        'district-rubble-cairn':'107 112 118 124 128 137 147 152 158 164 172 178 183 213 219 225 231 237 250',
        'district-rubble-shards':'109 114 120 126 130 133 139 143 149 154 160 166 174 180 185 215 221 227 233 246 258-259',
        'district-rubble-tusk':'106 111 117 123 146 151 157 163 168 177 182 212 218 224 230 236 242 249',
        'hydro-rubble-stump':'110 115 121 127 131 134 140 144 155 161 175 181 186 216 222 228 234 247 260',
        'round-vat-grate':'207',
        'sewage-rubble-boulder':'116 122 135 145 150 156 162 167 176 187 211 217 223 229 235 241 248 261',
        'sewage-rubble-fin':'171'
    },
    '20':{
        'water-scrap-arch':'108 118-119 124 130 156 162 168 174 180 186 192 198',
        'water-scrap-cone':'107 113 117 123 129 161 167 173 179 185 191',
        'water-scrap-crag':'106 112 116 122 128 160 166 172 178 184 190 196 203',
        'water-scrap-dome':'105 111 114-115 127 133 159 165 171 177 183 189 195 201 205',
        'water-scrap-knot':'104 110 120 126 132 158 164 170 176 182 188 200 204',
        'water-scrap-mast':'103 109 125 131 157 163 169 175 181 187 193 199'
    },
    '21':{
        'appliance-scrap-arch':'115 121 127 132 140 147 153 159 165 167 171 176 182 189 195 201 207 212 219 225 231 237 243 249',
        'appliance-scrap-bank':'119 125 131 138 145 151 155 157 163 174 187 193 199 205 217 253 265',
        'appliance-scrap-dome':'117-118 123-124 129-130 133 136-137 143-144 149-150 161-162 169-170 173 178-179 185-186 191-192 197-198 203-204 209-210 213-214 227 233-234 239 245-246 251-252 263-264 270',
        'appliance-scrap-mast':'116 122 128 135 141-142 148 154 156 160 168 172 177 183-184 190 196 202 208 226 232 250 262',
        'appliance-scrap-stack':'114 120 126 139 146 152 164 166 175 188 194 200 206 211 218 230'
    },
    '22':{
        'armory-rubble-splinter':'124 135 140 146 152 158 164 170 176 181 187 198 204 214 220 226 241 247 253 259 265 271 277 283 289 299 305 317 323 329 335',
        'armory-rubble-stump':'123 129 134 139 145 151 157 163 169 175 186 192 197 203 213 219 225 246 252 258 264 270 276 282 288 298 304 310 316 322 328 334',
        'armory-scrap-horn':'121 127 132 138 143 149 155 161 167 173 179 184 190 195 211 217 223 244 250 256 262 268 274 280 286 296 302 308 314 320 326 332',
        'armory-scrap-shards':'122 128 133 144 150 156 162 168 174 185 191 196 202 212 218 224 245 251 257 263 269 275 281 287 309 315 321 333',
        'broken-pedestal':'180',
        'water-scrap-cone':'120 126 131 137 142 148 154 160 166 172 183 189 194 200 206 216 222 243 249 255 261 267 273 279 285 291 295 301 307 313 319 325 331 337',
        'water-scrap-crag':'125 130 136 147 153 159 165 171 177 182 188 193 199 205 215 221 242 248 254 260 266 272 278 284 290 318 324 330'
    },
    '23':{
        'hospital-rubble-slabs':'121 127 133 139 145 151 157 163 169 175 180 186 192 198 204 210 216 221 227 232 238 248 253 259 265 270 276 282 288 294 300 306 312 318 330',
        'robotics-rubble-fin':'120 126 132 138 144 150 156 162 168 174 185 191 197 203 209 215 220 226 231 237 243 247 252 258 264 269 275 281 287 293 299 305 311 317 323 329',
        'robotics-rubble-shards':'141 147 153 171 177 182 188 194 200 206 212 218 223 229 234 240 244 249 255 261 272 278 284 290 296 302 308 314 320 332 337',
        'robotics-rubble-spike':'122 128 146 152 158 164 170 193 199 205 217 222 228 239 260 266 283 289 295 301 307 313 319 331',
        'robotics-rubble-splinter':'119 131 137 143 149 155 161 167 173 179 184 190 196 202 214 225 230 236 242 246 251 257 263 268 274 280 286 292 298 304 310 316 322 328',
        'robotics-rubble-stump':'118 124 130 136 142 148 154 160 172 183 189 195 201 207 213 219 224 235 241 245 250 256 262 267 273 285 291 297 303 309 315 321 333 338'
    },
    '25':{
        'flyer-rubble-boulder':'96 101 105 111 117 120 123 128 133 139 145 152 155 161 171 177 183 187 193 198 204 218 224 230 236 242',
        'flyer-rubble-pillar':'93 98 107 113 124 130 135 147 162 173 179 184 189 195 200 220 226 232 238 244',
        'flyer-rubble-prong':'94 100 109 115 118 126 137 143 149 153 159 169 175 181 185 191 196 202 210 216 222 228 234 240',
        'flyer-rubble-scatter':'95 99 108 114 122 125 131 136 142 148 158 163 168 174 180 190 201 207 215 221 227 233 239 245',
        'flyer-rubble-tusk':'92 97 106 112 121 129 134 140 146 156 172 178 188 194 199 205 219 225 231 237 243',
        'police-rubble-clump':'110 116 119 127 132 138 144 150-151 154 160 170 176 182 186 192 197 203 217 223 229 235 241'
    },
    '26':{
        'astrodome-rubble-mound':'100 104 106 112 118 121 127 133 143 146 152 157 163 169 175 181 186 198 204 210 216 222 228 240 252 258 264 270 276 282 288 297 303',
        'broken-pedestal':'120',
        'flyer-rubble-scatter':'101 108 114 119 123 129 139 148 154 159 165 171 177 183 188 194 200 206 212 218 224 230 236 242 248 254 260 266 272 278 284 290 293 299 305',
        'hospital-rubble-pillar':'107 113 122 128 134 138 144 147 153 158 164 170 176 182 187 199 205 211 217 223 229 235 241 247 253 259 271 277 283 289 292 298 304',
        'hospital-rubble-slabs':'102 105 110 116 125 131 135 141 145 150 161 167 173 179 185 196 202 208 214 220 226 232 238 250 256 262 274 280 286 291 295 301 307 312',
        'lifter-rubble-apron':'109 115 124 130 140 149 155 160 166 172 178 184 189 195 201 207 213 219 225 231 237 243 249 255 261 267 273 279 285 294 300 306 311',
        'lifter-rubble-spike':'99 103 111 117 126 132 142 151 156 162 168 174 180 197 203 209 215 221 227 233 239 245 251 257 263 269 275 281 287 296 302 308'
    },
    '27':{
        'construction-rubble-shards':'145 151 157 165 171 177 183 195 201 207 215 221 227 233 239 245 251 257 269 275 287 317 322 328 340',
        'construction-rubble-splinter':'141 147 153 159 167 173 179 185 191 197 203 209 217 223 229 235 241 247 253 259 265 271 277 289 307 313 318 330 336 342 348',
        'construction-rubble-split':'143 149 155 161 163 169 175 181 187 193 199 205 211 213 225 231 237 243 249 255 261 267 285 291 303 315 320 326 332 338 344',
        'construction-rubble-stump':'140 146 152 158 166 172 178 184 189 196 202 208 216 222 228 234 240 246 252 258 270 276 306 312 323 329 335 341 347',
        'sewage-rubble-fin':'142 148 154 160 168 174 186 192 198 204 210 218 224 230 236 242 248 254 260 266 272 284 290 319 325 331 337 343 349',
        'shop-rubble-slabs':'144 150 156 162 164 170 176 182 194 200 206 212 214 220 226 232 238 244 250 256 262 268 286 292 304 316 321 327 333 339 345'
    },
    '28':{
        'bare-sapling-brushy':'343',
        'bare-sapling-stump':'333 335 339-341',
        'bare-sapling-wishbone':'338 342 344',
        'slum-scrap-cone':'245 255 261 279 289 295 301 307 318 324 329 357-358 364 369 375 381 387 403 407',
        'slum-scrap-crag':'244 254 260 294 300 306 312 317 328 356 361 363 368 374 380 386 392 397 402',
        'slum-scrap-dome':'243 293 299 305 311 316 327 360 362 367 373 379 385 391 401',
        'slum-scrap-horn':'256 262 280 290 296 302 308 319 325 330 353 359 365 370 376 382 388 394 398 404 408',
        'slum-scrap-knot':'242 247 258 270 292 298 304 310 315 321 332 355 366 372 378 384 390 396 400 406 409',
        'slum-scrap-mast':'257 269 291 297 303 309 314 320 326 331 354 371 377 383 389 395 405'
    },
    '30':{
        'hydro-rubble-stump':'59 69 75 81 87 91 96 101 113 115 121 127 133 137 142 148 154 159 161',
        'sewage-rubble-fin':'60 65 82 92 97 102 116 122 128 134 138 143 149',
        'warehouse-rubble-pillar':'73 79 85 89 105 119 125 131 141 146 152 157',
        'warehouse-rubble-shards':'58 64 80 86 90 95 100 114 120 126 132 147 153 158 160',
        'warehouse-rubble-splinter':'61 71 77 83 93 98 103 117 123 129 135 139 144 150 155',
        'warehouse-rubble-split':'67 78 84 94 99 104 118 124 130 136 140 145 151 156 162'
    },
    '32':{
        'district-rubble-cairn':'101 105 111 117 138 144 156 160 164 166 176 182 188 194 200 212 224 230 236 242 248 254',
        'district-rubble-scatter':'106 112 118 129 139 145 151 157 161 165 167 171 177 183 189 207 219 237 243 249 255-256',
        'district-rubble-tusk':'100 104 110 116 128 137 143 155 159 163 175 181 187 193 196 199 211 223 241 247 253',
        'police-rubble-clump':'102 108 114 126 130 135 141 153 169 173 179 185 191 203 209 221 233 239 245',
        'power-rubble-prong':'107 113 125 140 146 152 158 168 172 178 184 208 214 220 228 232 238 244 250 257',
        'salvage-rubble-boulder':'103 109 115 127 136 142 154 162 180 186 192 198 204 210 226 229 234 240 246 252 258'
    },
    '33':{
        'police-rubble-clump':'71 77 83 89 95 101 106 112 124 127 141 144 150 156 162 169 175 178 182 194 200',
        'salvage-rubble-boulder':'72 78 84 90 96 102 107 113 121 130 142 145 151 157 163-164 170 179 183 189 195 201 205',
        'salvage-rubble-cairn':'74 80 86 92 98 104 109 115 123 128 131 133 149 153 159 166 172 185 191 197 203',
        'salvage-rubble-prong':'70 76 82 88 94 100 105 111 117 120 129 140 143 147 155 161 168 174 187 193 199',
        'salvage-rubble-scatter':'75 81 87 93 99 110 116 119 122 126 146 154 160 167 173 177 181 192 198',
        'salvage-rubble-tusk':'73 79 85 91 97 103 108 114 118 125 132 148 152 158 165 171 180 184 190 204'
    },
    '35':{
        'police-rubble-clump':'135 141 145 151 156 158 163 171 177 183 189 196 242 267 273',
        'salvage-rubble-prong':'134 140 155 162 165 170 176 182 188 195 241 266 272',
        'salvage-rubble-scatter':'133 139 144 169 175 181 187 193-194 240 271',
        'shattered-silver':'245 247 249 253-255',
        'tubes-rubble-boulder':'136 142 152 157 159 166 172 178 184 190 197 237 243 261 268',
        'tubes-rubble-pillar':'138 143 148 154 168 174 180 186 192 239 263 270',
        'tubes-rubble-tusk':'137 147 160 164 167 173 179 185 191 238 244 262 269'
    },
    '36':{
        'church-rubble-fin':'103 111 115 123 135 140 144 150 161 165 171 177',
        'church-rubble-shards':'101 106 114 116 121 138 143 155 158 162 168 174 180',
        'church-rubble-splinter':'108-110 112 118 126 132 139 149 153 157 160 164 170 176',
        'church-rubble-stump':'102 107 117 122 125 146 148 156 159 163 169 175 181',
        'salvage-rubble-scatter':'104 119 133 136 141 145 147 151 166 178',
        'ufo-rubble-leaner':'100 105 113 120 124 137 142 152 154 167 173 179'
    },
    '39':{
        'burnt-tissue-block':'67 92',
        'burnt-tissue-column':'68-70 75 82-83',
        'burnt-tissue-heap':'71-74 76-79 177-188'
    },
    '40':{
        'burnt-tissue-block':'82 99-100',
        'burnt-tissue-column':'83-85 90 96-98',
        'burnt-tissue-heap':'86-89 91-94 145-156'
    },
    '41':{
        'burnt-tissue-block':'83',
        'burnt-tissue-column':'88 94-95',
        'burnt-tissue-heap':'84-87 89-92 144-155'
    },
    '42':{
        'burnt-tissue-block':'108',
        'burnt-tissue-column':'109-110 115 121-122',
        'burnt-tissue-heap':'111-114 116-119 212-223'
    },
    '43':{
        'burnt-tissue-block':'73 112-113',
        'burnt-tissue-column':'77-83 88 95-96 99-100',
        'burnt-tissue-frame':'74-76',
        'burnt-tissue-heap':'84-87 90-93 175-186'
    },
    '44':{
        'burnt-tissue-block':'96 123',
        'burnt-tissue-column':'97-99 104 114-116',
        'burnt-tissue-heap':'100-103 109-112 200-211'
    },
    '45':{
        'burnt-tissue-block':'70 100-101',
        'burnt-tissue-column':'71-73 78 85-86 88-89',
        'burnt-tissue-heap':'74-77 79-82 137-148'
    },
    '46':{
        'burnt-tissue-block':'98',
        'burnt-tissue-column':'100-101 106 111-114',
        'burnt-tissue-frame':'99',
        'burnt-tissue-heap':'102-105 107-110 115 191-202'
    },
    '47':{
        'burnt-tissue-block':'67 112-113',
        'burnt-tissue-column':'74-77 79-82 87-90 97 100-101',
        'burnt-tissue-frame':'68-73 78',
        'burnt-tissue-heap':'83-86 91-94 165 179-190'
    },
    '48':{
        'alien-gate-beam@0':'105',
        'alien-gate-beam@90':'106',
        'gate-quarter-bulb@0':'98',
        'gate-quarter-bulb@180':'97',
        'gate-quarter-bulb@270':'99',
        'gate-quarter-bulb@90':'100',
        'gate-quarter-crown@0':'101',
        'gate-quarter-crown@180':'104',
        'gate-quarter-crown@270':'102',
        'gate-quarter-crown@90':'103',
        'gate-quarter-guns@0':'60 94',
        'gate-quarter-guns@270':'62 95',
        'gate-quarter-guns@90':'61 96'
    },
    '50':{
        'police-rubble-clump':'174 180 186 203 209 215 221 242 248 257 261 272 276 282 288 296 302 314 320 325 337 344 367',
        'salvage-rubble-boulder':'175 181 187 197 210 216 222 243 249 258 262 273 277 289 291 297 303 309 321 326 338 345 351',
        'salvage-rubble-cairn':'177 183 199 201 205 207 212 218 230 245 251 254 260 263 269 279 285 293 299 305 317 341 347 353 371',
        'salvage-rubble-prong':'173 179 185 195 208 214 220 225 241 247 253 256 271 281 287 295 301 307 313 330 336 343 349',
        'salvage-rubble-scatter':'178 184 189 202 206 213 219 224 231 240 246 252 255 264 270 280 286 294 300 306 312 323 329 335 342 348 354',
        'salvage-rubble-tusk':'340 346 352 369',
        'shattered-slender':'227 236 238-239'
    }
};

// The same models by the picture of the wreck, for the game, which draws every part by its
// picture. A heap has the model of the first tileset that uses its picture.
const wrecks={
    'appliance-scrap-arch':'21F150',
    'appliance-scrap-bank':'21F148',
    'appliance-scrap-dome':'21F153',
    'appliance-scrap-mast':'21F151',
    'appliance-scrap-stack':'21F149',
    'armory-rubble-splinter':'11F247 22F245 35F208 37F227',
    'armory-rubble-stump':'15F233 22F244',
    'armory-scrap-horn':'22F242',
    'armory-scrap-shards':'22F243',
    'astrodome-rubble-mound':'01F248 04F209 07F222 08F3 10F251 11F236 12F227 14F142 19F193 26F251 32F213',
    'astrodome-rubble-pillar':'05F160 07F223 10F252',
    'broken-pedestal':'05F16 07F52 10F37 11F16 14F15 22F64 26F37',
    'burnt-tissue-block':'39F32 41F32 43F32 44F32',
    'burnt-tissue-column':'39F30 43F30',
    'burnt-tissue-frame':'43F31 44F31',
    'burnt-tissue-heap':'39F29 41F29 43F29 44F29',
    'church-rubble-fin':'36F135',
    'church-rubble-shards':'36F132',
    'church-rubble-splinter':'36F134',
    'church-rubble-stump':'36F133',
    'collapse-rubble-leaner':'07F226 08F7 14F150 15F231 18F62 19F201',
    'construction-rubble-shards':'27F249',
    'construction-rubble-splinter':'12F238 19F204 27F251 32F224',
    'construction-rubble-split':'27F253',
    'construction-rubble-stump':'27F250',
    'corporate-rubble-fin':'07F225 11F248 12F239 22F246 32F225 35F209 37F228',
    'corporate-rubble-needle':'07F229',
    'corporate-rubble-scatter':'07F224',
    'corporate-rubble-stump':'07F228',
    'district-rubble-cairn':'14F149 19F200 32F220',
    'district-rubble-scatter':'15F230 18F61 32F215',
    'district-rubble-shards':'14F151 18F63 19F202',
    'district-rubble-splinter':'14F153 15F234',
    'district-rubble-stump':'14F152',
    'district-rubble-tusk':'14F148 19F199 32F219',
    'flyer-rubble-boulder':'25F110',
    'flyer-rubble-pillar':'25F116',
    'flyer-rubble-prong':'25F118',
    'flyer-rubble-scatter':'25F117 26F253',
    'flyer-rubble-tusk':'25F111',
    'gate-quarter-bulb':'48F4@180 48F5@0 48F6@270 48F7@90',
    'gate-quarter-crown':'48F9@0 48F10@270 48F11@90 48F12@180',
    'gate-quarter-guns':'48F1@0 48F2@270 48F3@90',
    'hospital-rubble-mound':'03F7',
    'hospital-rubble-pillar':'03F8 26F252',
    'hospital-rubble-scatter':'03F9',
    'hospital-rubble-slabs':'03F5 23F245 26F249',
    'hospital-rubble-spike':'03F6',
    'hydro-rubble-fork':'18F66',
    'hydro-rubble-splinter':'18F65',
    'hydro-rubble-stump':'18F64 19F203 30F248',
    'lifter-rubble-apron':'26F254',
    'lifter-rubble-spike':'04F208 06F194 10F250 22F233 26F250 35F196 50F210',
    'office-rubble-wedge':'06F196 08F6',
    'park-rubble-arch':'11F243',
    'park-rubble-buttress':'11F241 12F232',
    'park-rubble-crest':'11F242 12F233',
    'park-rubble-fang':'10F254 11F239',
    'park-rubble-wedge':'10F253 11F238',
    'police-rubble-boulder':'02F240',
    'police-rubble-clump':'02F239 04F213 11F240 12F231 21F152 25F109 32F217 33F250 35F201 50F215',
    'police-rubble-prong':'02F238',
    'police-rubble-split':'01F245 02F232 32F226',
    'police-rubble-tusk':'02F241 04F215',
    'power-rubble-prong':'32F216',
    'rescue-rubble-fork':'05F86',
    'rescue-rubble-scatter':'05F161',
    'rescue-rubble-stump':'05F85',
    'rescue-rubble-uprights':'05F84 07F227 08F8',
    'residence-rubble-scatter':'15F229',
    'robotics-rubble-fin':'23F244',
    'robotics-rubble-shards':'15F232 23F241',
    'robotics-rubble-spike':'23F246 32F212 33F245 36F127',
    'robotics-rubble-splinter':'23F243',
    'robotics-rubble-stump':'23F242',
    'salvage-rubble-boulder':'32F218 33F251 50F216',
    'salvage-rubble-cairn':'33F253 50F218',
    'salvage-rubble-prong':'33F249 35F200 50F214',
    'salvage-rubble-scatter':'33F248 35F199 36F130 50F213',
    'salvage-rubble-tusk':'33F252 50F217',
    'school-rubble-prong':'04F212',
    'school-rubble-scatter':'04F211',
    'senate-rubble-cairn':'01F255 02F242',
    'senate-rubble-fin':'01F244 02F231',
    'senate-rubble-scatter':'01F250 02F237',
    'senate-rubble-shards':'01F241',
    'senate-rubble-spire':'01F243 02F230',
    'senate-rubble-stump':'01F242 02F229',
    'sewage-rubble-boulder':'19F198',
    'sewage-rubble-fin':'19F205 27F252 30F250',
    'shattered-ash':'04F130 07F211',
    'shattered-brush':'01F228 11F148 18F228',
    'shattered-elbow':'01F229 04F137 11F149 18F229',
    'shattered-fan':'11F142 18F222',
    'shattered-pollard':'01F225 04F132 11F144',
    'shattered-silver':'35F154',
    'shattered-slender':'18F226 50F95',
    'shattered-snag':'18F224',
    'shattered-spire':'01F226',
    'shattered-thicket':'07F212',
    'shattered-twin':'01F227',
    'shop-rubble-cairn':'12F234',
    'shop-rubble-prong':'12F230 14F145 19F196 22F237',
    'shop-rubble-slabs':'01F246 04F207 10F249 12F225 27F254 30F252 35F195 50F209',
    'tubes-rubble-boulder':'04F214 35F202',
    'tubes-rubble-pillar':'04F210 35F198',
    'tubes-rubble-tusk':'35F203',
    'ufo-rubble-cairn':'51F97',
    'ufo-rubble-fin':'51F100',
    'ufo-rubble-leaner':'36F131 51F98',
    'ufo-rubble-pillar':'51F95',
    'ufo-rubble-prong':'51F96',
    'ufo-rubble-slabs':'51F94',
    'ufo-rubble-splinter':'51F99',
    'ufo-rubble-split':'51F101',
    'warehouse-rubble-pillar':'02F236 08F4 11F237 14F143 30F255 33F247 36F129',
    'warehouse-rubble-shards':'30F247',
    'warehouse-rubble-splinter':'30F249',
    'warehouse-rubble-split':'12F240 30F251 35F210',
    'water-scrap-arch':'20F249',
    'water-scrap-cone':'20F254 22F241',
    'water-scrap-crag':'20F253 22F240',
    'water-scrap-dome':'20F252',
    'water-scrap-knot':'20F251',
    'water-scrap-mast':'20F250'
};

// The five heaps of props and floors. Tilesets repaint fifteen of the sixteen shapes in
// nearly the same colors, so each takes the model closest to its own sprite. The Police
// Station is left out: debris.js breaks it into concrete that already piles up.
const heaps={
    '01':'senate-rubble-spire senate-rubble-fin police-rubble-split shop-rubble-slabs astrodome-rubble-mound',
    '02':'police-rubble-clump senate-rubble-cairn police-rubble-boulder police-rubble-prong warehouse-rubble-pillar',
    '03':'hospital-rubble-scatter hospital-rubble-spike hospital-rubble-mound hospital-rubble-pillar hospital-rubble-slabs',
    '04':'police-rubble-clump tubes-rubble-boulder school-rubble-prong tubes-rubble-pillar astrodome-rubble-mound',
    '05':'rescue-rubble-scatter rescue-rubble-stump rescue-rubble-uprights rescue-rubble-fork astrodome-rubble-pillar',
    '06':'office-scrap-nail office-rubble-wedge lifter-rubble-spike office-scrap-pyre office-scrap-pyre',
    '07':'corporate-rubble-needle corporate-rubble-stump rescue-rubble-uprights collapse-rubble-leaner astrodome-rubble-mound',
    '08':'office-rubble-wedge rescue-rubble-uprights collapse-rubble-leaner astrodome-rubble-mound warehouse-rubble-pillar',
    '10':'park-rubble-wedge park-rubble-fang shop-rubble-slabs lifter-rubble-spike astrodome-rubble-mound',
    '11':'armory-rubble-splinter corporate-rubble-fin park-rubble-fang astrodome-rubble-mound warehouse-rubble-pillar',
    '12':'construction-rubble-splinter corporate-rubble-fin warehouse-rubble-split shop-rubble-slabs astrodome-rubble-mound',
    '14':'district-rubble-splinter district-rubble-shards shop-rubble-prong astrodome-rubble-mound warehouse-rubble-pillar',
    '15':'district-rubble-splinter armory-rubble-stump robotics-rubble-shards collapse-rubble-leaner district-rubble-scatter',
    '18':'hydro-rubble-fork hydro-rubble-splinter hydro-rubble-stump district-rubble-shards collapse-rubble-leaner',
    '19':'construction-rubble-splinter sewage-rubble-fin collapse-rubble-leaner shop-rubble-prong astrodome-rubble-mound',
    '20':'water-scrap-knot water-scrap-crag water-scrap-dome water-scrap-cone water-scrap-mast',
    '21':'police-rubble-clump appliance-scrap-arch appliance-scrap-dome appliance-scrap-mast appliance-scrap-stack',
    '22':'armory-rubble-splinter corporate-rubble-fin armory-scrap-horn shop-rubble-prong lifter-rubble-spike',
    '23':'robotics-rubble-stump robotics-rubble-splinter robotics-rubble-fin hospital-rubble-slabs robotics-rubble-spike',
    '25':'flyer-rubble-scatter police-rubble-clump flyer-rubble-boulder flyer-rubble-prong flyer-rubble-pillar',
    '26':'flyer-rubble-scatter lifter-rubble-apron hospital-rubble-slabs lifter-rubble-spike astrodome-rubble-mound',
    '27':'construction-rubble-splinter construction-rubble-stump construction-rubble-split construction-rubble-shards shop-rubble-slabs',
    '28':'scorched-scrap-glow scorched-scrap-nail scorched-scrap-sail scorched-scrap-teeth slum-scrap-mast',
    '30':'warehouse-rubble-splinter warehouse-rubble-shards warehouse-rubble-split shop-rubble-slabs warehouse-rubble-pillar',
    '32':'construction-rubble-splinter corporate-rubble-fin police-rubble-split robotics-rubble-spike astrodome-rubble-mound',
    '33':'police-rubble-clump salvage-rubble-boulder salvage-rubble-prong robotics-rubble-spike warehouse-rubble-pillar',
    '35':'armory-rubble-splinter corporate-rubble-fin warehouse-rubble-split lifter-rubble-spike shop-rubble-slabs',
    '36':'church-rubble-splinter church-rubble-shards ufo-rubble-leaner robotics-rubble-spike warehouse-rubble-pillar',
    '37':'armory-rubble-splinter corporate-rubble-fin base-scrap-shards base-scrap-mast base-scrap-stack',
    '50':'police-rubble-clump salvage-rubble-boulder salvage-rubble-prong lifter-rubble-spike shop-rubble-slabs',
    '51':'ufo-rubble-splinter ufo-rubble-fin ufo-rubble-split ufo-rubble-pillar ufo-rubble-slabs',
    '52':'ufo-rubble-splinter ufo-rubble-fin ufo-rubble-split ufo-rubble-pillar ufo-rubble-slabs',
    '53':'ufo-rubble-splinter ufo-rubble-fin ufo-rubble-split ufo-rubble-slabs ufo-rubble-pillar',
    '54':'ufo-rubble-splinter ufo-rubble-leaner ufo-rubble-prong ufo-rubble-pillar ufo-rubble-slabs',
    '55':'ufo-rubble-splinter ufo-rubble-cairn ufo-rubble-prong ufo-rubble-pillar ufo-rubble-slabs',
    '56':'ufo-rubble-splinter ufo-rubble-fin ufo-rubble-leaner ufo-rubble-prong ufo-rubble-pillar',
    '58':'ufo-rubble-splinter ufo-rubble-fin ufo-rubble-leaner ufo-rubble-prong ufo-scrap-stack'
};
// Every tileset but the UFOs lists the same five at its walls.
const wallHeaps=['crumbs','ridge','leaning','bank','boulders'].map(name=>`wall-rubble-${name}`);
// Their pictures follow each other in every tileset. This is the first at the left and at the right
// walls of each; the Corporate Headquarters and the Space Port share those of the Senate. At right
// walls the list of tileset 15 begins at its second picture, so each heap there looks one step larger.
const wallRuns='01L82 01R67 02L102 02R82 03L80 03R59 04L82 04R67 05L77 05R66 06L161 06R117 10L92 10R71 11L74 11R59 '+
    '12L101 12R77 14L72 14R51 15L84 15R65 18L51 18R45 19L71 19R56 20L66 20R51 21L79 21R61 22L78 22R61 23L80 23R56 '+
    '25L70 25R63 26L73 26R59 27L82 27R67 28L104 28R84 30L75 30R59 32L56 32R47 33L52 33R41 35L57 35R49 36L134 36R107 '+
    '37L116 37R97 50L79 50R57';

// The floors, left walls, right walls and props on the maps without a damaged form.
const brittle={
    '01':['64-68','70-116 120-123','124-162','222-226 250 260 262 264 266 268 270 272 275-276 283 288-289 304 326 352-354'],
    '03':['21-25','26-53 56','57-81 84','108 112-113 124-127 172-173 176 187 189 191 196-203 206'],
    '04':['41-49','50-105 109-111','112-151 155-157','174 193 202-203 212 214 254 256-257 259 261 263 265 268-272 316'],
    '05':['7 34-38 42-43','45-93 97-98','99-136 140','144-147 167 172-173 185 216-217 234 264-267 279-280 283-291 296 301 305 308 311 313 340 357 366'],
    '06':['24 51-55','57-128 132-143','144-202 206-210','214-216 228-229 239-240 246-247 252 254 271-275 280-281 292-293 296-299 302-303 305 307 315-316 330-331 341-344 346-349 352-353 368-371 378-382'],
    '07':['55-59 64-70','72-148 152','153-203 207-209','219 222 224 227 236-237 240 275 282-283 285 287 305 307-308 374 376 378 382 384 386 397'],
    '08':['54-58 63 82-85','86-127 131','132-164 168','169-171 212 230 232 243 256-258 283 289 295 301 304 315-316 334-338 340 342-344 349-350 352 354 374'],
    '10':['33 36-38 67-76','77-136 138 141-149','150-194 198-200','270 289 295 332 340 343-344 346-347 370 380 389 395 399 404'],
    '11':['28-32','33-61 65-72','73-94 98-106','122 126-127 135-138 162-163 168-169 177-180 184 186-187 201-204 210-212 222 230 232 242 268 273-274'],
    '12':['57-61','70-137','142-186 190','191 209 222 246 311 313 387 393-399'],
    '14':['28-31','32-62 65','66-88 91','95-98 113-116 128'],
    '15':['0 5-6 8-10 14-18','50-63 67-83 86-110','111-124 128-148 150-156','157 159-162 165-168 171 173-192 195-198 201-203 206-208 213-221 224-227 230-233 236-239 241-244 247-250 253-255 258-261 264-267 270-273 276-283 286-289 292-295 298-301 304-307 310-313 316-318 321-324 327-330 332-343 345-347 350-353 356-359 362-364 367 372-373 376-379 381-382'],
    '18':['3 55-70','71-74 76-87 90','91-94 96-98 101','126-127 134-135 144-152 156-179 201 203 205 207 229'],
    '19':['0-3 11-12 25 38-44','45-74 78','79-101 105','136 141-142 169-170 239-240 244 252'],
    '20':['0-3 17 29-41','48-74 78','79-98 102','121 139-155 194 197 206-208 212-222'],
    '21':['25-27','33-78 80','81-111 113','134 158 180-181 215-216 220-224 228-229 235-236 238 240-242 244 247-248 254-261 266-269 271-275'],
    '22':['30-34 37-38','39-79 83-87','88-115 119','141 178 201 207 227-240 293-294 297 300 303 306 311-312 327 336 338'],
    '23':['27-33','34-76 80','81-113 117','123 125 129 134-135 140 159 165-166 176 178 181 187 208 211 233 254 271 277 279 324-327 334-336 339-342'],
    '25':['19-22','44-69 72','73-88 91','102-104 141 157 164 206 208-209 211-214 246-261'],
    '26':['0-14 19-25','26-61 65','66-94 98','136-137 190-193 234 244 246 265 268 309-310 313'],
    '27':['36-41','42-93 96-97','98-136 139','180 188 190 219 263-264 273-274 278-283 288 293-302 305 308-311 314 324 334 346 350-351'],
    '28':['18 47 63 77 81-84 89-90','93-171 174','175-228 231-241','246 248-253 259 263-268 271-278 281-288 313 322-323 334 336-337 345-352 393 399 410 414-423'],
    '30':['5-8','20-37 40','41-54 57','62-63 66 68 70 72 74 76 88 106-112 163'],
    '32':['5-9 33-34 38-39','41-46 50-73','74-78 82-99','119 124 131-134 147-150 170 174 190 195 197 201-202 205-206 213 215-218 222 225 227 231 235 251'],
    '33':['1-9 20-26','27-48 52','53-65 69','138-139 176 186 188 196 202'],
    '35':['0 32-34 56-60','65-98 102','103-132','146 149-150 153 161 198-236 246 248 250-252 256-260 264-265 274'],
    '36':['19-23','24-58 62','63-95 99','127 134 172'],
    '37':['34-42 97-105','106-195','199-272','276-346 351-458 460-461'],
    '50':['4-6 42-46 49-50','71-117 121-131','132-142 146-172','176 182 188 194 196 198 200 204 211 217 223 226 228-229 232-235 237 244 250 259 265-268 274-275 278 283-284 290 292 298 304 308 310-311 315-316 318-319 322 324 327-328 331-334 339 350 355-366 368 370'],
    '51':['0-9 29-35 38-46 53-58','59-88','89-109','110-244'],
    '52':['0-6 25-32 43-47','48-68','69-91','92-196'],
    '53':['0-1 22-27 31-34 39-44','45-74','75-104','105-250'],
    '54':['0-13 32-37 40-55 64-69','70-95','96-124','125-272'],
    '55':['0-4 16-19 28-33','34-66','67-97','98-260'],
    '56':['0-1 16-22 26-38 44-48','49-76','77-96','97-249'],
    '58':['4-16 36-48 69-80 88-93','94-121','122-150','151-305']
};

const numbers=runs=>runs.split(' ').filter(Boolean).flatMap(run=>{
    const [from,to=from]=run.split('-').map(Number);
    return Array.from({length:to-from+1},(_,i)=>from+i);
});

/** Each model a tileset's props can turn into, with the atlas numbers of those props. */
export const remainsOf=set=>Object.entries(remains[set] ?? {}).map(([model,runs])=>{
    const [id,yaw]=model.split('@');
    return yaw ? [id,numbers(runs),Number(yaw)] : [id,numbers(runs)];
});
/** The wrecks and heaps by picture, each with its model and turn. */
export const wreckage=Object.entries(wrecks).flatMap(([model,tags])=>tags.split(' ').map(tag=>[tag.split('@')[0],model,Number(tag.split('@')[1] ?? 0)]));
/** The heaps at walls by picture, each with its model. */
export const wallWreckage=wallRuns.split(' ').flatMap(first=>wallHeaps.map((model,i)=>[first.slice(0,3)+(Number(first.slice(3))+i),model]));
/** The models of a tileset's heaps by kind of part: 1 and 2 for walls, 3 for the rest. */
export const heapsOf=set=>heaps[set] ? {...(set<'51' && {1:wallHeaps,2:wallHeaps}),3:heaps[set].split(' ')} : {};
/** Every rubble model, for the list on the Models page. */
export const rubble=[...new Set([...Object.keys(wrecks),...Object.values(remains).flatMap(Object.keys).map(model=>model.split('@')[0]),...wallHeaps,...Object.values(heaps).flatMap(list=>list.split(' '))])];
/** The parts that fall when they are blown up, as the maps number them. */
export const brittleOf=set=>new Set((brittle[set] ?? []).flatMap((runs,kind)=>numbers(runs).map(n=>n<<3|kind)));

const STOREY=20;
/** Follows a fight's `removals` through the map. `lies` lists each change to what lies
 *  on a floor: from time t, `mesh` is in slot `id`, or nothing is. Ids are those of
 *  world(). `hushed` holds when a part's own heap takes the place of its loose boxes. */
export function settle({size:[w,h],instances,remains,heaps={},brittle}, removals) {
    const lies=[], hushed=new Map(), lying=new Map(), stands=new Set(), falls=[];
    if (!remains?.size && !heaps[3]) return {lies,hushed};
    const slots=instances.length/4, idOf=s=>4*((instances[4*s+2]*h+instances[4*s+1])*w+instances[4*s])+(instances[4*s+3]&3);
    for (let s=0;s<slots;s++) stands.add(idOf(s));
    const lay=(t,id,mesh)=>{
        mesh ? lying.set(id,mesh) : lying.delete(id);
        lies.push({t,id,mesh});
    };
    const drop=(t,id,part,size)=>{ if (heaps[id&3 || 3]) falls.push({t,id,part,size,start:t,down:0}); };
    // One tile down each time, until a floor or a part of the same kind is in the way.
    function fall({t,id,part,size,start,down}) {
        const kind=id&3, cell=id-kind, slot=cell+(kind || 3);
        if (!stands.has(cell) && !(kind && (stands.has(id) || lying.has(id))) && cell>=4*w*h) {
            falls.push({t:start+Math.sqrt(2*STOREY*(down+1)/FALL),id:id-4*w*h,part,size,start,down:down+1});
            return;
        }
        if (stands.has(slot)) return;
        const list=heaps[slot&3], there=lying.get(slot);
        // Bigger parts leave bigger heaps. What fell without a size counts as one step.
        const next=list[Math.min(4,there ? list.indexOf(there)+(size===undefined ? 1 : size>>1) : (size ?? 0)>>1)];
        // Remains that aren't in the list stay as they are.
        if (next!==there && (!there || list.includes(there))) lay(t,slot,next);
        if (part!==undefined) hushed.set(part,t);
    }
    const events=removals.toSorted((a,b)=>a.t-b.t);
    for (let e=0;e<events.length || falls.length;) {
        const first=falls.reduce((best,f,i)=>best<0 || f.t<falls[best].t ? i : best,-1);
        if (first>=0 && !(events[e]?.t<=falls[first].t)) { fall(...falls.splice(first,1)); continue; }
        const {t,part:s,cause,explosive,hit,lands,size}=events[e++], id=idOf(s), kind=id&3, code=instances[4*s+3];
        stands.delete(id);
        // What lay on a floor goes down with it.
        if (!kind) for (const slot of [id+1,id+2,id+3]) if (lying.has(slot)) {
            lay(t,slot,null);
            drop(t,slot);
        }
        // What came loose is already followed to where it lands. See collapse.js.
        if (cause==='collapse') { drop(hit,id%(4*w*h)+lands*4*w*h,id,size); continue; }
        const mesh=kind===3 && remains.get(code>>3);
        if (mesh && stands.has(id-3)) {
            lay(t,id,mesh);
            hushed.set(id,t);
        } else if (mesh || explosive && brittle?.has(code&~4)) drop(t,id,id);
    }
    return {lies,hushed};
}

/** The heaps on the map at time t, each with its tile. */
export function piles({size:[w,h]}, {lies}, t) {
    const now=new Map();
    for (const {t:from,id,mesh} of lies) {
        if (from>t) break;
        mesh ? now.set(id,mesh) : now.delete(id);
    }
    return [...now].map(([id,mesh])=>{
        const key=id>>2, {turns=[mesh]}=mesh, turn=(Math.imul(key+1,2654435761)>>>16)%turns.length;
        return {...turns[turn],cell:[key%w,Math.floor(key/w)%h,Math.floor(key/(w*h))]};
    });
}
