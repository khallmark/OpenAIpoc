// Which material each ink stands for. A key is an ink's name, or its palette
// index where a family uses the color directly. A pair also repaints the ink,
// for highlights and streaks that vanilla paints on by hand.
export const pick=(table,rest)=>(key,ink)=>table[key] ?? (typeof rest==='function' ? rest(key,ink) : rest);
export const all=(inks,material)=>Object.fromEntries(String(inks).split(' ').map(ink=>[ink,material]));
