# Authored inputs only. Keep local experiments and private exports out of releases.
set(inputs
	ground/props/decor.js ground/props/enhanced/arcade.js ground/props/enhanced/autotrans.js
	ground/props/enhanced/bookcase.js ground/props/enhanced/burnt-out-car.js
	ground/props/enhanced/cabinet-television.js ground/props/enhanced/cantilever-chair.js
	ground/props/enhanced/celadon-urn.js ground/props/enhanced/cement-mixer.js
	ground/props/enhanced/coat-stand.js ground/props/enhanced/cocktail-table.js
	ground/props/enhanced/construction-vehicle.js ground/props/enhanced/desk-drawer-end.js
	ground/props/enhanced/desk-leg-end.js ground/props/enhanced/domed-lamp.js
	ground/props/enhanced/drip-stand.js ground/props/enhanced/filing-cabinet.js
	ground/props/enhanced/filing-drawer.js ground/props/enhanced/floodlight.js
	ground/props/enhanced/folding-screen.js ground/props/enhanced/four-poster-bed.js
	ground/props/enhanced/generator-quarter.js ground/props/enhanced/gilt-dining-chair.js
	ground/props/enhanced/group-alien-plants.js ground/props/enhanced/group-alien-ribs.js
	ground/props/enhanced/group-alien-tubes.js ground/props/enhanced/group-arcade-gym.js
	ground/props/enhanced/group-base-equipment.js ground/props/enhanced/group-beds.js
	ground/props/enhanced/group-belt-goods.js ground/props/enhanced/group-bodies.js
	ground/props/enhanced/group-cabinets.js ground/props/enhanced/group-cartons.js
	ground/props/enhanced/group-chairs.js ground/props/enhanced/group-containers.js
	ground/props/enhanced/group-counters.js ground/props/enhanced/group-escalators.js
	ground/props/enhanced/group-exam-tables.js ground/props/enhanced/group-fairground.js
	ground/props/enhanced/group-film-sets.js ground/props/enhanced/group-garden.js
	ground/props/enhanced/group-ground-vehicles.js ground/props/enhanced/group-kitchen-bath.js
	ground/props/enhanced/group-machines.js ground/props/enhanced/group-ordnance.js
	ground/props/enhanced/group-park-figures.js ground/props/enhanced/group-power-fans.js
	ground/props/enhanced/group-railings.js ground/props/enhanced/group-robots.js
	ground/props/enhanced/group-shop-stock.js ground/props/enhanced/group-small-room.js
	ground/props/enhanced/group-sofas.js ground/props/enhanced/group-station-shrubs.js
	ground/props/enhanced/group-statues.js ground/props/enhanced/group-tables.js
	ground/props/enhanced/group-temple-pipework.js ground/props/enhanced/group-ufo-fittings.js
	ground/props/enhanced/group-vats.js ground/props/enhanced/group-wall-lamps.js
	ground/props/enhanced/group-wreckage.js ground/props/enhanced/index.js
	ground/props/enhanced/keyboard-console.js ground/props/enhanced/kitchen.js
	ground/props/enhanced/lamp-table.js ground/props/enhanced/library.js
	ground/props/enhanced/litter-bin.js ground/props/enhanced/marble-bust.js
	ground/props/enhanced/operating-table.js ground/props/enhanced/park-bench.js
	ground/props/enhanced/parked-vehicles.js ground/props/enhanced/parts.js
	ground/props/enhanced/payphone.js ground/props/enhanced/pedestal-fan.js
	ground/props/enhanced/photocopier.js ground/props/enhanced/pines.js
	ground/props/enhanced/planters.js ground/props/enhanced/porcelain-vase.js
	ground/props/enhanced/red-car.js ground/props/enhanced/rescue-transport.js
	ground/props/enhanced/robot-loader.js ground/props/enhanced/round-stool.js
	ground/props/enhanced/round-table.js ground/props/enhanced/school-jar.js
	ground/props/enhanced/sculpture.js ground/props/enhanced/senate-cushion.js
	ground/props/enhanced/shrubs.js ground/props/enhanced/steel-shelf-table.js
	ground/props/enhanced/steel-table.js ground/props/enhanced/surface.js
	ground/props/enhanced/table-ferns.js ground/props/enhanced/teaching-robot.js
	ground/props/enhanced/tiered-plinth.js ground/props/enhanced/toilet.js
	ground/props/enhanced/treatment-bed.js ground/props/enhanced/ufo-devices.js
	ground/props/enhanced/ufo-fittings.js ground/props/enhanced/washbasin.js
	ground/props/enhanced/white-side-chair.js ground/props/enhanced/white-tub.js
	ground/props/enhanced/wooden-crates.js ground/props/machines.js ground/props/office.js
	ground/props/plants.js ground/props/seating.js ground/props/tables.js ground/props/washroom.js
	materials/alien.js materials/cloth.js materials/glass.js materials/index.js materials/light.js
	materials/metal.js materials/paint.js materials/plants.js materials/stone.js materials/wood.js
)

set(live3d_models
	40mm-auto-cannon-turret 40mm-auto-cannon advanced-control-system airguard-anti-air-cannon airtaxi
	airtrans alien-amber-mound alien-assault-ship alien-ball-heap alien-bark-column alien-bark-stump
	alien-barrel-egg alien-battleship alien-bead-pins alien-bell-stump alien-bomber alien-brown-column
	alien-brown-cut-trunk alien-brown-spiked-column alien-brown-tube-column alien-buds-dense
	alien-buds-few alien-buds-low alien-buds-tall alien-bulb-vines alien-bullet-trunk
	alien-candles-dense alien-candles-few alien-candles-low alien-candles-tall alien-column
	alien-cord-worm alien-corner-arm alien-crowned-bush alien-crust-block alien-crust-stump
	alien-cupped-egg alien-cut-trunk alien-destroyer alien-detector alien-dim-horn alien-egg-stand
	alien-escort alien-fast-attack-ship alien-gas-grenade alien-gate-back alien-gate-beam
	alien-gate-bulb alien-gate-guns-firing alien-gate-guns alien-gloss-foot alien-gloss-knob
	alien-glow-heap alien-glow-stalks-dense alien-glow-stalks-low alien-glow-stalks-tall
	alien-glow-stems alien-glow-vines-loose alien-glow-vines-sparse alien-glow-vines-thick
	alien-great-dome alien-grey alien-hanging-lamp alien-heart alien-hive alien-hooded-lantern
	alien-horn alien-jointed-arm-left alien-jointed-arm alien-lamp-vines-sparse alien-lamp-vines-thick
	alien-lantern-pod alien-large-cupped-egg alien-large-gloss-knob alien-leaf-ramp-lower
	alien-leaf-ramp-pale-top alien-leaf-ramp-tip alien-leaf-ramp-top alien-leaf-ramp-upper
	alien-lit-drum alien-low-egg-stand alien-lumpy-tusk alien-moon-goblet alien-mothership
	alien-pale-bullet-trunk alien-pale-mound alien-pin-bars alien-pink-bullet-trunk alien-pink-mound
	alien-probe alien-purple-vines-loose alien-purple-vines-sparse alien-purple-vines-thick
	alien-rib-gate alien-root-lamp alien-root-mound alien-scout alien-shelled-bulb alien-shoots-few
	alien-shoots-many alien-slit-cap-left alien-slit-cap alien-slit-column-left alien-slit-column
	alien-slit-sack alien-small-moon-goblet alien-spiked-column alien-stalked-eye alien-stump-vines
	alien-tall-crust-block alien-tall-tusk alien-tassels-crowded alien-tassels-dense alien-tassels-long
	alien-tassels-short alien-tassels-sparse alien-teal-bush alien-teal-curtain alien-teal-grove
	alien-teal-sapling alien-teal-tree-and-bush alien-teal-tree alien-transporter alien-tube-bend-down
	alien-tube-bend-up alien-tube-bend alien-tube-column alien-tube-cross alien-tube-riser
	alien-tube-tee-down alien-tube-tee-up alien-tube-tee alien-tube alien-vines-loose
	alien-vines-sparse alien-vines-thick alien-wall-maw-left alien-wall-maw alien-wall-organs-left
	alien-wall-organs alien-wall-web-left alien-wall-web alien-window-pod alien-wishbone-trunk
	amber-stand android-1 android-2 android-3 android-4 annihilator anthropod arch-lounger
	arch-phone-brown arch-phone-cream arch-phone-gray arch-phone-tan arched-footstool arena-lamp-bank
	arena-loudspeaker arena-twin-posts armory-rubble-splinter armory-rubble-stump
	astrodome-rubble-mound astrodome-rubble-pillar auto-cannon-ap-clip auto-cannon-he-clip
	auto-cannon-in-clip autotaxi autotrans balloon-armchair balloon-loveseat baluster-vase barbell-pair
	barbell-set barbell-trio bare-sapling-brushy bare-sapling-crooked bare-sapling-forked
	bare-sapling-rambling bare-sapling-slender bare-sapling-stump bare-sapling-twin
	bare-sapling-wishbone base-arched-cover base-coolant-pump base-coolant-tank-brown base-coolant-tank
	base-crest-block-left base-crest-block-right base-drum-quarter base-duct-bend base-duct-junction
	base-duct-straight base-firing-target base-floor-fan base-floor-pipe-corner
	base-floor-pipe-junction base-floor-pipe-turn base-great-machine base-hoist-end-left
	base-hoist-end-right base-hoist-rail base-hull-block base-hull-louver base-instrument-pylon
	base-launch-fin base-machine-arm base-machine-nozzle base-pillar-quarter base-pipe-rack base-rocket
	base-roof-hatch base-roof-vent base-scrap-arch base-scrap-bank base-scrap-blade base-scrap-cone
	base-scrap-crag base-scrap-dome base-scrap-horn base-scrap-knot base-scrap-mast base-scrap-pyre
	base-scrap-shards base-scrap-stack base-scrap-teeth base-tube-frame-end base-tube-frame
	base-turret-stand base-twin-lamp base-wall-buttress base-wall-elbow base-wall-gun beaded-coil
	bed-scanner-bed bed-scanner-cabinet bed-scanner-desk bedside-cabinet-worn bedside-cabinet
	bio-transport-module biotrans black-holdall blank-air-unit blazer-turbo-bike blighted-bush-crown
	blighted-bush-dark-hedge blighted-bush-hedge blighted-bush-mound blighted-bush-small
	blighted-bush-spire blue-arcade-cabinet blue-bar-armchair blue-barrel-machine-gray
	blue-barrel-machine blue-cooker blue-fridge blue-high-toilet blue-luggage-pile blue-ribbed-canister
	blue-round-table blue-sink-unit-dark blue-sink-unit blue-suitcase-pair blue-suitcase
	body-blue-crouched body-cultist-arms-up body-gangster-arms-out body-officer-arms-up
	body-officer-knee-up body-teal-crouched body-white-crouched body-white-knee-up bolter-4000
	bookcase-bright-left bookcase-bright-right bookcase-bright bookcase-burgundy-right
	bookcase-burgundy bookcase-corner-east bookcase-corner-inside bookcase-corner-outside
	bookcase-corner-west bookcase-dark bookcase-empty-left bookcase-empty-right bookcase-green-left
	bookcase-navy-right boomeroid brainsucker-launcher brainsucker-pod brainsucker
	broken-pedestal-basin brown-mound brown-pool-table-runners brown-pool-table bullseye-target
	burnt-out-car-boot burnt-out-car cabinet-television-dark cabinet-television cafe-stand
	cafe-table-grey cafe-table-teal camp-bed-blanket cane-bed cantilever-chair-black
	cantilever-chair-coal cantilever-chair-graphite cantilever-chair-sand cantilever-chair-silver
	cantilever-chair-slate cantilever-chair-umber cantilever-z-chair-small cantilever-z-chair
	cargo-module carton-single-marked carton-single carton-stack-base-marked-askew
	carton-stack-base-marked carton-stack-base-right carton-stack-side-marked
	carton-stack-top-back-left carton-stack-top-back carton-stack-top-left carton-stack-top-marked
	carton-stack-top-torn carton-stack-top-twisted cash-desk cement-mixer chrysalis-budded chrysalis
	civilian-car civilian-female-1 civilian-female-2 civilian-female civilian-male-1 civilian-male-2
	civilian-male clawfoot-bath clipped-hedge cloaking-field clothes-carousel-black
	clothes-carousel-coats clothes-carousel-gowns clothes-carousel-green clothes-carousel-navy
	club-table-round club-table-row club-table-square cocktail-table coffee-machine
	coffee-maker-slanted coffee-maker collapse-rubble-leaner console-android-mirrored console-android
	construction-rubble-splinter construction-rubble-stump construction-vehicle control-wall-yellow
	control-wall copper-pans corner-console-table corporate-rubble-fin corporate-rubble-scatter
	council-table-end council-table-middle council-table-post crash-ruin-corner crash-ruin-fan
	crash-ruin-pile crash-ruin-shard crash-ruin-slab cream-high-toilet cream-side-table
	crook-stand-short crook-stand cue-rack cult-leader cultist curtained-cot-foot curtained-cot-head
	curved-desk-long-office curved-desk-long-senate curved-desk-short-office curved-desk-short-senate
	curved-desk-tip-office curved-desk-tip-senate curved-shop-desk cylinder-mixer-twin cylinder-mixer
	dark-floor-unit-tall dark-floor-unit dark-side-table debris debugger-cannon
	deck-railing-stairs-above deck-railing-stairs-below deck-railing-stairs deck-railing
	desk-drawer-books desk-drawer-fan desk-drawer-open desk-drawer-papers desk-drawer desk-fan
	desk-legs-folders desk-legs-stack desk-legs devastator-cannon dimension-destabiliser
	dimension-force-field dimension-gate dimension-missile-launcher dimension-missile dimension-probe
	dimension-shifter dinner-table-round-dark dinner-table-round dinner-table-square
	dinosaur-mascot-turned dinosaur-mascot directors-chair display-case-table display-stand-mirrored
	display-stand disruptor-bomb-launcher-fitted disruptor-bomb-launcher disruptor-gun
	disruptor-multi-bomb-launcher-fitted disruptor-multi-bomb-launcher domed-console-robot-mirrored
	domed-console-robot domed-lamp drab-low-toilet draped-counter-corner-ne draped-counter-corner-nw
	draped-counter-corner-se draped-counter-corner-sw draped-counter-front draped-counter-run
	drip-stand-square drip-stand drum-pump-blue drum-pump drum-toilet-unchained drum-toilet
	electrical-shop-sign elerium energy-pod entropy-launcher entropy-pod exam-lamp
	exercise-bike-round-front exercise-bike explorer factory-copier factory-robot filing-cabinet-blue
	filing-cabinet filing-drawer film-camera-front-arm film-camera-rear-arm film-camera-tripod
	film-city-block-180 film-city-block-181 film-city-block-182 film-city-block-183 film-city-block-185
	film-city-block-186 film-city-block-187 film-city-block-188 film-city-block-189 film-city-block-190
	film-city-block-192 film-city-block-193 film-city-table-159 film-city-table-160 film-city-table-161
	film-city-table-162 film-city-table-163 film-city-table-164 film-city-table-165 film-city-table-166
	film-city-table-167 film-city-table-168 film-city-table-169 film-city-table-170 film-city-table-171
	film-city-table-172 film-city-table-173 film-city-table-174 film-city-table-175 film-city-table-176
	film-city-table-177 film-city-table-178 film-city-table-179 film-cot film-curio-airliner
	film-curio-bear film-curio-box film-curio-hovercraft film-curio-insect film-curio-puppet
	film-curio-satellite film-curio-slipper film-curio-soldier film-curio-star film-curio-wig
	film-dragon film-grand-piano film-lamp-boxy film-lamp-round film-landmark-monster-corner
	film-landmark-monster film-landmark film-lizard film-prop-bench film-trunk-dark film-trunk-square
	film-trunk-tall film-truss-spotlight film-wind-machine-head film-wind-machine-stand floor-intake
	floor-polisher flower-trellis folding-screen-black-rose folding-screen-black-tan
	folding-screen-black folding-screen-blue folding-screen-grey folding-screen-lilac
	folding-screen-oak folding-screen-teal folding-screen-walnut folding-table-books folding-table-half
	forceweb fountain-mall-sign four-poster-bed frame-tank-copper frame-tank-gas frame-tank-silver
	frame-tank-steel frame-tank-trough gallery-crook gallery-lovers gaming-island gang-leader
	gangster-1 gangster-2 garden-pavilion-columns garden-pavilion-roof-brown garden-pavilion-roof-red
	gas-bottles gem-canister-low gem-canister-medium gem-canister generator-lower-left-back
	generator-lower-left-front generator-lower-left-middle generator-lower-right-back
	generator-lower-right-front generator-lower-right-middle generator-upper-left-back
	generator-upper-left-front generator-upper-left-middle generator-upper-right-back
	generator-upper-right-front generator-upper-right-middle gilt-bath gilt-chair-stack
	gilt-dining-chair gilt-settee glad-rags-sign glass-card-table-cracked glass-card-table
	glass-coffee-table-half glass-coffee-table-slumped glass-coffee-table-tipped
	glass-front-cabinet-mirrored glass-front-cabinet-short glass-front-cabinet glm-air-defense
	glm-array globe-pillar golf-bag gray-lockers-smashed green-lockers-open green-lockers-smashed
	green-lockers griffon-afv grow-tray-across grow-tray gun-shop-sign gunman-target gym-rings
	gym-ropes hand-dryer hawk-air-warrior heavy-disruptor-beam-fitted heavy-disruptor-beam
	heavy-launcher-ag-missile heavy-launcher-he-missile heavy-launcher-in-missile heavy-weapons-control
	helmet-cleaner-teal helmet-cleaner hood-dryer-chair-teal hood-dryer-chair hooded-arcade-cabinet
	hooded-console-cool-mirrored hooded-console-cool hooded-console-mirrored hooded-console
	hospital-rubble-mound hospital-rubble-pillar hospital-rubble-scatter hospital-rubble-slabs
	hospital-rubble-spike hospital-sofa hoverbike humanoid-clips hyperworm incendiary-grenade
	infested-bush-crown infested-bush-dark-hedge infested-bush-hedge infested-bush-mound
	infested-bush-small infested-bush-spire infested-sapling-brushy infested-sapling-crooked
	infested-sapling-forked inlaid-drum-table inlaid-table-corner inlaid-table-run
	insulated-pipe-length ivory-high-toilet janitor-missile-array justice-factory-booster
	justice-factory-warhead justice-missile-launcher key-wall-grey key-wall keyboard-console-armory
	keyboard-console-astrodome keyboard-console-construction keyboard-console-corporate
	keyboard-console-police keyboard-console-residence keyboard-console-robotics
	keyboard-console-school keyboard-console-warehouse kitchen-worktable-coffee
	kitchen-worktable-kettle kitchen-worktable-pots lab-flask-desk lab-monitor-desk lancer-7000
	large-disruption-shield-fitted large-disruption-shield laser-defense-array lattice-armchair
	leaning-weights leather-counter-corner-letters leather-counter-corner-phone leather-counter-corner
	leather-counter-fan-side leather-counter-fan leather-counter-phone leather-counter-printer-east
	leather-counter-printer leather-counter-straight legged-cabinet-broken legged-cabinet-open
	legged-cabinet lever-till-brown lever-till-gold lever-till-gray lever-till-red
	lidded-flask-small-gold lidded-flask-small-grey lidded-flask-small-teal lidded-flask-tall-blue
	lidded-flask-tall-copper lidded-flask-tall-grey lidded-flask-wide-olive lidded-flask-wide-rose
	lifter-rubble-spike light-disruptor-beam-fitted light-disruptor-beam light-weapons-control
	lime-counter-corner lime-counter-run line-jet-engine lineage-plasma-cannon lit-capsule-boxed
	lit-capsule loose-bottle-tip loose-gas-bottle lounge-table-bottle lounge-table-glasses
	lounge-table-sculpture louvered-counter louvred-air-unit low-padded-stool lower-class-female-1
	lower-class-female-2 lower-class-female lower-class-male-1 lower-class-male-2 lower-class-male
	m4000 marble-vanity-mirrored marble-vanity maroon-slot-machine-grille maroon-slot-machine
	marsec-heavy-launcher marsec-high-explosive marsec-m4000-gun-clip marsec-minilauncher
	marsec-proximity-mine marsec medi-kit medium-disruptor-beam-fitted medium-disruptor-beam
	medium-weapons-control meeting-table-coffee meeting-table-end meeting-table-folder
	meeting-table-middle meeting-table-post meeting-table-report meeting-table-tray megapol-ap-grenade
	megapol-auto-cannon megapol-laser-pod megapol-laser-sniper megapol-lawpistol-clip megapol-lawpistol
	megapol-plasma-gun megapol-plasma-pod megapol-smoke-grenade megapol-stun-grapple
	megapol-stun-grenade megapol-tracker-gun megapol megaspawn metro-multipower-plus
	metro-powergrav-fitted-lower metro-powergrav-fitted-upper metro-powergrav-fitted metro-powergrav
	metro-roadgrav metro-roadhog metro-turbograv micronoid-aggregate mind-bender mind-shield
	minilauncher-ag-missile minilauncher-he-missile minilauncher-in-missile mirror-cabinet-pale
	mirror-cabinet missile-evasion-matrix missile-guidance-core-wired missile-guidance-core
	mop-and-bucket mop-and-red-bucket mossy-girder-post mossy-girder motion-scanner multi-tracker
	multiworm-egg-turned multiworm-egg multiworm office-scrap-nail office-scrap-pyre olive-crates-right
	olive-crates-square operating-table orange-control-booth-mirrored orange-control-booth overspawn
	packing-line-machine painted-side-table painted-sideboard pale-bar-corner pale-bar-drinks
	pale-bar-run parallel-bars park-bench park-coated-man park-crested-youth park-officer park-statue
	park-stout-man park-table-grooved park-table-plain partitioned-booths-mirrored partitioned-booths
	passenger-module patchwork-bed peach-tiled-basin pedestal-basin pedestal-stool-teal pedestal-stool
	personal-cloaking-field personal-disruptor-shield personal-teleporter phoenix-hovercar
	picnic-table-furled picnic-table-parasol pine-bed pink-lamp-table pipe-post-footed pipe-post
	plank-coffee-table plank-settle plank-sideboard-left-bay plank-sideboard-wrecked plank-sideboard
	plank-topped-table-orange plank-topped-table plasma-defense-array plasma-multi-system
	plasma-turret-cannon plinth-robot-raised plinth-robot-teal plinth-robot police-bunk-navy-ends
	police-bunk police-car police-hovercar police-rubble-clump police-rubble-split police pool-cue-rack
	pool-table-full-frame pool-table popper port-crate-low port-crate-stack-low port-crate-stack-tall
	port-crate-tall port-number-1 port-number-2 port-number-3 port-number-4 port-number-5 port-number-6
	port-number-7 port-number-8 port-pylon-base port-pylon-shaft port-scrap-arch port-scrap-glow
	port-scrap-nail port-seating-left port-seating-middle port-seating-right port-tub-cart
	power-dome-shallow power-dome power-fan-lid power-fan-storey power-sword prophet-missile-array
	psi-grenade psiclone psimorph purple-bed quarters-bed queenspawn ramp-rail reception-desk-left
	reception-desk-right recycling-channel red-lacquer-cabinet red-roll-bath red-topped-tub
	rendor-plasma-gun rescue-fin-long rescue-fin rescue-transport residence-rubble-scatter retaliator
	retribution-factory-booster retribution-factory-plumbed-stage retribution-factory-stage
	retribution-factory-warhead retribution-missile-launcher ring-base-robot-mirrored
	ring-base-robot-teal-mirrored ring-base-robot-teal ring-base-robot ring-bench-left
	ring-bench-middle ring-bench-right ring-goal-leg ring-goal robot-loader-fork robot-loader-rear
	robot-loader robotics-rubble-shards robotics-rubble-spike rod-lounger-torn rod-lounger rod-sofa
	rose-tiled-basin round-stool-blue round-stool-gray round-stool-tan round-vat-grate round-vat-water
	rubble-crate ruined-bathtub ruined-girder-post ruined-girder ruined-pier-bracket ruined-pier
	rumble-cannon sand-tiled-basin school-rubble-prong school-rubble-scatter scorched-scrap-glow
	scorched-scrap-nail scorched-scrap-sail scorched-scrap-teeth scrap-recliner-fallen
	scrap-recliner-slumped scrap-recliner-upright scrap-ring-bench-folded-left
	scrap-ring-bench-folded-middle scrap-ring-bench-sagging-left scrap-ring-bench-sagging-middle
	scrap-tiled-basin scroll-leg-side-table scroll-leg-table-broken scroll-leg-table sd-deluxe sd-elite
	sd-special sd-sports sd-standard sd-turbo-fitted sd-turbo seamed-lid security senate-counter-corner
	senate-counter-run senate-cushion-high-step senate-cushion-low-step senate-cushion-middle-step
	senate-cushion-pile senate-cushion-tall-pile senso-bush-mound senso-bush-small
	server-cabinet-vented server-cabinet sewage-tunnel sewer-tiled-basin sheet-printer shelf-table
	shell-armchair-cream-left shell-armchair-cream-right shell-armchair-grey-right
	shell-sofa-cream-left shell-sofa-cream-right shell-sofa-grey-left shell-sofa-grey-right
	shop-record-player shop-rubble-cairn shop-rubble-prong shop-rubble-slabs shop-table-antiques
	shop-table-bust shop-table-candles shop-table-caskets shop-table-china shop-table-conifers
	shop-table-curios shop-table-figurines shop-table-gift-boxes shop-table-homeware
	shop-table-menagerie shop-table-perfume shop-table-record-player shop-table-silver-skull
	shop-table-treasure-chest shop-table-urns shop-television-louvred shop-television shrub-deep-bush
	shrub-deep-cone shrub-deep-mound shrub-deep-small shrub-deep-vase shrub-green-ball
	shrub-green-column shrub-green-cone shrub-green-crown shrub-green-hedge-1 shrub-green-hedge-2
	shrub-green-hedge-3 shrub-green-hedge-4 shrub-green-spire shrub-green-sprig shrub-olive-ball
	shrub-olive-column shrub-rust-ball shrub-rust-bush shrub-rust-mound shrub-rust-small
	shrub-teal-ball shrub-teal-bush shrub-teal-column shrub-teal-cone shrub-teal-mound shrub-teal-sprig
	shrub-teal-vase site-lamp-housing skeletoid slanted-shop-heater slate-tiled-basin sled-stool-broken
	sled-stool sliding-door-sideboard-mirrored sliding-door-sideboard slim-drink-machine-small
	slim-drink-machine sloped-shop-griddle slot-machine-grille slot-machine slot-toaster
	slum-counter-across slum-counter-left slum-counter-right slum-ring-bench-folded-left
	slum-ring-bench-folded-middle slum-ring-bench-folded-right slum-ring-bench-sagging-left
	slum-ring-bench-sagging-middle slum-ring-bench-sagging-right slum-ruin-corner slum-ruin-fan
	slum-ruin-heap slum-ruin-pile slum-ruin-shard slum-ruin-slab slum-ruin-stump slum-scrap-cone
	slum-scrap-crag slum-scrap-dome slum-scrap-horn slum-scrap-knot slum-scrap-mast slum-tiled-basin
	small-disruption-shield smashed-cooker-torn smashed-cooker smashed-fridge-torn smashed-fridge
	space-liner spaceport-crate-low spaceport-crate-narrow-low spaceport-crate-narrow-tall
	spaceport-crate-tall spaceport-sofa specimen-jar specimen-tank spire-pillar spitter
	splayed-bar-corner splayed-bar-golden-corner splayed-bar-golden-run splayed-bar-run spoked-dumbbell
	sports-shelves-blue sports-shelves-teal spring-fin-missile-folded spring-fin-missile-open
	square-pad-stool-dull square-pad-stool stacked-stools stasis-bomb-launcher-fitted
	stasis-bomb-launcher station-ball station-climber-ragged station-climber-tip station-climber
	station-hedge-ragged station-hedge station-mound station-shrub steel-frame steel-shelf-table
	steel-stack-pipe steel-table step-rim-pot-small step-rim-pot-white-small step-rim-pot-white
	step-rim-pot stone-power-core stoppered-jar stormdog strut-robot swept-fin-missile-amber
	swept-fin-missile-red swoop-armchair swoop-sofa-checked swoop-sofa tall-ladder-chair tan-cooker
	tan-fridge tan-low-toilet tan-luggage-pile tan-suitcase-turned tan-suitcase tank-cleaner-pink
	tank-cleaner tapestry-loveseat teaching-robot teleporter-fitted teleporter temple-brazier-bowl
	temple-brazier-pyramid temple-pier-capital temple-pier temple-rail-double temple-rail-single
	thorn-spire tiered-plinth-shop-back tiered-plinth-shop-front tiered-plinth-shop-middle
	tiered-plinth-tubes-back tiered-plinth-tubes-front tiered-plinth-tubes-middle toxigun-a-clip
	toxigun-b-clip toxigun-c-clip toxigun tracker-gun-clip treadmill treatment-bed-mirrored
	treatment-bed treatment-chair treatment-robot tub-armchair tubes-rubble-boulder tubes-rubble-pillar
	tubes-rubble-tusk tunnel-propeller-across tunnel-propeller turned-wood-table-dark
	turned-wood-table-phone turned-wood-table-picture turned-wood-table tweed-luggage-pile-turned
	tweed-luggage-pile tweed-suitcase-pair twin-bay-console-bars twin-bay-console-globe
	twin-bay-console-hatch twin-bay-console-meters twin-bay-console-traces twin-instrument-tower
	twin-screen-arcade-deck ufo-bomb-launcher-open ufo-bomb-launcher ufo-bone-pillar
	ufo-bone-rack-corner ufo-bone-rack-pad ufo-bone-rail ufo-bone-stand-heavy ufo-bone-stand
	ufo-bone-stool ufo-burning-wreckage ufo-eyed-console ufo-missile-gantry-short ufo-missile-gantry
	ufo-pod-chair ufo-roof-missile-box ufo-rubble-cairn ufo-rubble-fin ufo-rubble-leaner
	ufo-rubble-pillar ufo-rubble-prong ufo-rubble-slabs ufo-rubble-splinter ufo-rubble-split
	ufo-scrap-stack ufo-slatted-ramp ufo-smoked-egg ufo-tube-crown ufo-tube-floor ufo-tube-foot-teal
	ufo-tube-foot ufo-tube-side uniform-display-case-navy uniform-display-case upper-class-female-1
	upper-class-female-2 upper-class-female upper-class-male-1 upper-class-male-2 upper-class-male
	upright-arcade-cabinet valkyrie-interceptor.damaged valkyrie-interceptor vaulting-box vortex-mine
	wall-cup-lamp-warm wall-cup-lamp-white wall-globe-warm wall-globe-white wall-rubble-bank
	wall-rubble-boulders wall-rubble-crumbs wall-rubble-leaning wall-rubble-ridge
	wall-security-camera-short wall-security-camera wall-shelving-books wall-shelving-drawers
	warehouse-booster-engine warehouse-rack-low-pale warehouse-rack-low warehouse-rack-maroon
	warehouse-rack-oak warehouse-rack warehouse-rubble-pillar warehouse-rubble-split warning-pylon-red
	warning-pylon water-tunnel weight-stack wet-floor-sign-amber wet-floor-sign white-bar-corner
	white-bar-run white-side-chair-brown white-side-chair-ivory white-side-chair-olive
	white-side-chair-open white-side-chair white-tiled-basin white-tub winged-statue-landing
	winged-statue-seated wire-bar-chair wolfhound-apc wooden-crate-single wooden-crates-askew
	wooden-crates-left wooden-crates-right wooden-crates-square wooden-crates-stepped
	wooden-high-toilet wooden-kiosk wooden-round-stool-large wooden-round-stool worn-square-table
	wraparound-control-desk-left wraparound-control-desk-middle wraparound-control-desk-right
	wraparound-control-desk xcom-agent xcom-base-turret-fitted xcom-base-turret xcom-disruptor
	xcom-scientist
)
