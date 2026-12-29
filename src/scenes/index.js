// The order of the story. A scene file exports {id, title, places, sounds, exposure, fog, run(ctx, s)}; run returns the next id, null (back to the title) or nothing (next in this list).
const FILES = import.meta.glob('./s*.js', { import: 'default' }), T = import.meta.glob('./title.js', { import: 'default' });
const WANT = ['s01', 's02', 's02b', 's03', 's04', 's05', 's06', 's07', 's08', 's09', 's10', 's10b', 's11', 's12', 's13', 's14', 's14b', 's14c', 's15', 's16', 's17', 's19', 's20', 's21', 's21b', 's22', 's23', 's24', 's25', 's26', 's27', 's28'];
const path = (id) => Object.keys(FILES).find((p) => p.startsWith(`./${id}_`) || p === `./${id}.js`);
const SCENES = WANT.filter(path); export default SCENES; export const order = SCENES;
/** a scene that is not written yet: the next one that is */
const near = (id) => { let i = WANT.indexOf(id); while (i >= 0 && i < WANT.length && !path(WANT[i])) i++; return i < 0 ? id : WANT[i]; };
export const scene = async (id) => { if (id === 'title') return T['./title.js']?.() ?? null; const p = path(id) ?? path(near(id)); return p ? FILES[p]() : null; };

