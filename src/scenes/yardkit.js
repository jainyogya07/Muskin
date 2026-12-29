// What the garden scenes share: the merry-go-round, still a toy. It never moves while you look at it.
import * as THREE from 'three';
import { createCarousel } from '../actors/carousel.js';
import { v3, rad } from '../core/space.js';

export const RIDE = [-12.6, -21.7, -1.2, 62]; // where it stands in the grass behind the swings, and which way it looks

/** the merry-go-round as it is on the first night. The heads of the horses are turned to you each time you look again */
export async function plant(ctx, s, { wet = 1, still = true } = {}) {
  const car = await createCarousel(ctx, { still }), wall = still ? ctx.world.add({ c: [RIDE[0], RIDE[1], 1.78], z: [-2.2, 3] }) : null; car.wall = wall; s.keep(() => { wall?.remove(); ctx.actorsCA = null; car.free(); }); ctx.actorsCA = car;
  car.place(v3(RIDE[0], RIDE[1], RIDE[2]), rad(RIDE[3])).show(); car.wet = wet; car.gust = 1.1; const eye = new THREE.Vector3(), d = new THREE.Vector3(), f = new THREE.Vector3(); car.toy = still; car.look = eye;
  s.loop((dt) => { const cam = ctx.camera; if (car.toy) { cam.getWorldDirection(f); d.copy(car.pos).setY(car.pos.y + 1.4).sub(cam.position); const l = d.length(), seen = d.dot(f) / l > Math.cos(rad(cam.fov * 0.5 * Math.max(1, cam.aspect * 0.8) + 14)); if (!seen) { eye.copy(cam.position); car.heads = car.headsTo = l < 26 ? 1 : 0; } if (l > 42) return; } else if (car.look === eye) eye.copy(cam.position); car.update(dt, cam.position); });
  return car;
}
