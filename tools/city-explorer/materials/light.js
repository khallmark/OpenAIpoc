// Lamps, illuminated signs and screens, which show their own paint, and paper. See index.js.

// One material for all palette blocks but these.
const around=(name,...blocks)=>Array.from({length:16},(_,block)=>block).filter(block=>!blocks.includes(block))
    .map(block=>`${block}:${name}`).join(' ');
const lit=inks=>inks.split(' ').map(run=>`${run}:light`).join(' ');
// The keys and indicators of a control panel.
const dark='6-12 96-96 110-111 161-163 184-192 199-202 209-217 249-249', keys=`${dark} 149-151 245-245`;
// The painted insets in the steel walls of the factories.
const inset='0:paint 6:paint 9:paint 10:paint 11:paint 12:paint';

export default {
    finish: {light: [1,0,0,0], paper: [.85,.02,0,0]},
    ground: {
        // Lift fields, the bars of the Spawning Chamber and the beams of the Dimension Gate.
        'light':'01F126 01L55 01R39 15F64 35F190 35L50 35R42 37R92 40L6 40R6 48F178-179',
        // Lift fields over the white rim of their shaft. People Tubes has its own palette.
        [`light ${around('plastic',15)} 240-244:plastic`]:'01F127-130 01L52-54 01R36-38 02L98-100 04F205 04L65 05L72 12L97-99 15F60-63 15L16 '+
            '20L54 22L53 23L61 26L69 33L46',
        [`light ${around('plastic',14)}`]:'35F191-194 35L47-49 35R39-41',
        // Lava and acid, and the hot rim of their basin. The basin itself is dark.
        [`light ${around('stone',13,15)} 218-223:stone ${lit('1-1 18-18 158-159 162-164')}`]:
            '39G208-211 40G208-211 42G208-211 43G208-211 44G208-211 46G208-211 47G208-211',
        [`light ${around('stone',13)} 218-223:stone ${lit('1-1 18-18 139-140 149-150 158-158')}`]:'48G208-211',

        // From here on, the case covers more of the picture than its light does.
        // Bulbs on the pads of the lifts.
        [`steel ${lit('158-159 161-163 209-217')}`]:'01G128-130 01G132',
        [`steel ${lit('1-1 18-18 158-159 161-163 209-217')}`]:'01G131',
        [`steel ${lit('102-102 119-119 157-157 166-166 176-177')}`]:'35G67-69 35G71',
        [`steel ${lit('62-66 77-77 102-102 119-119 157-157 166-166 176-177')}`]:'35G70',
        // Strips in the steel walls of the factories, the warehouses and the base.
        [`steel ${inset} ${lit('200-202')}`]:'26R31-33',
        [`steel ${inset} ${lit('204-205')}`]:'26L29-31',
        [`steel ${inset} ${lit('158-159 245-245')}`]:'30L33-35 30R33-35',
        [`steel ${lit('158-159 245-245 249-249')}`]:'37F19-20 37L15 37R6',
        [`steel ${lit('80-80 88-90 162-166 216-218')}`]:'32L26 32R27',
        // Fungus lamps and glowing spores.
        [`foliage ${lit('1-1 96-96 137-139 149-152 209-212')}`]:'42L20-21 43L20-22 43R20-21 46L21 46R21 47F61 47F64-69 47F80',
        [`foliage ${lit('96-96 137-139 149-152 209-212')}`]:'43R22',
        // The white lamp shades on the pillars of the spaceport.
        [`light ${around('stone',0,8,13)} 128-136:stone`]:'08F95',
        [`stone ${lit('1-1 137-138 209-212')}`]:'08F97 08F99',
        // Growing lamps, table lamps, stage lamps, and the letters over the stadium.
        [`steel ${lit('209-214 245-245 249-249')}`]:'18F77',
        [`steel ${lit('161-162 209-215')}`]:'18F85',
        [`plastic ${lit('1-1 95-95 114-114 137-138 158-159 169-170 209-212')}`]:'06F41',
        [`paint ${lit('1-1 184-192')}`]:'10F235 10F244',
        [`paint ${lit('137-137 209-212')}`]:'50F235-236',
        [`matte ${lit('149-151')}`]:'10L82-89',
        // Consoles, control desks and scanners.
        [`plastic ${lit(keys)}`]:'03F158 03F166-167 03F170 04F206 05F47 05F65 05F80-83 08F238-241 11F202-205 11F213-216 '+
            '19F2-3 19F9-11 20F1-4 20F9-11 33F7 33F10',
        // The side of these is painted in one of the inks that shine elsewhere.
        [`plastic ${lit(`${dark} 149-151`)}`]:'19F1 19F4',
        [`plastic ${lit(`${dark} 245-245`)}`]:'33F8-9',
        [`plastic ${lit('6-12 110-111 161-163 184-190 213-217')}`]:'03F159 05F77 11F191 33F2',
        [`plastic ${lit('149-151 158-159 161-163 169-169 184-192 209-217 245-245')}`]:'03F164-165 05F78 11F198-199 33F5-6',
        [`steel ${lit(`${keys} 139-140 152-153`)}`]:'32F102',
        [`steel ${lit('12-13 163-163 216-217')}`]:'32F99',
        // Slot machines and the pictures on the front of drink machines.
        [`plastic ${lit('98-101 213-216')}`]:'05F149 08F190-191 10F210 28F164-165',
        [`plastic ${lit('16-18 184-187 209-212 230-233')}`]:'21F30-31 27F48',
        [`plastic ${lit('92-92 108-108 133-133 178-178')}`]:'35F188',
        // Shop signs, and the letters and figure of the video shop's window.
        [`paint ${lit('96-96 137-138 158-159')}`]:'12F36-37 12F39',
        [`paint ${lit('12-12 96-96 99-100 110-111 152-152 163-163 201-202 213-217')}`]:'12R52-53 28R3-4',

        // Cardboard boxes, newspapers and torn posters.
        'paper':'21F1-10 21F16-17 22F156-157 22F163-164 22F167-168 22F171-172 23F196 23F198 23F205 23F212 26F216 26F225 07F29 28R1-2'
    }
};
