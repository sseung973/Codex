import assert from "node:assert/strict";
import test from "node:test";
import { Mesh, NullEngine, Ray, Scene, Vector3 } from "@babylonjs/core";
import { Level } from "../src/world/Level";
import { pickWorld } from "../src/world/WorldQuery";

type Sign = { text: string; pos: Vector3; w: number; h: number; yaw: number };
const signs = new WeakMap<Level, Sign[]>();

class HeadlessLevel extends Level {
  override sign(
    text: string,
    pos: Vector3,
    w: number,
    h: number,
    _color: string,
    ground = false,
    yaw = 0,
  ): void {
    if (ground) return;
    const entries = signs.get(this) ?? [];
    entries.push({ text, pos, w, h, yaw });
    signs.set(this, entries);
  }
}

for (const map of ["foundry", "cargo", "nexus"] as const) {
  test(`${map}: every wall label has a backing surface and the entry is clear of seams`, () => {
    const engine = new NullEngine();
    const scene = new Scene(engine);
    try {
      const level = new HeadlessLevel(scene, map);
      const meshes = level.root
        .getChildMeshes()
        .filter((m) => m instanceof Mesh);
      for (const mesh of meshes) mesh.computeWorldMatrix(true);

      for (const sign of signs.get(level) ?? []) {
        const front = new Vector3(-Math.sin(sign.yaw), 0, -Math.cos(sign.yaw));
        const across = new Vector3(Math.cos(sign.yaw), 0, -Math.sin(sign.yaw));
        for (const x of [-0.45, 0, 0.45])
          for (const y of [-0.325, 0, 0.325]) {
            const position = sign.pos.add(across.scale(sign.w * x));
            position.y += sign.h * y;
            const ray = new Ray(position, front.negate(), 0.03);
            const backed = meshes.some((mesh) => {
              const hit = ray.intersectsMesh(mesh);
              return hit.hit && hit.distance > 0 && hit.distance < 0.03;
            });
            assert.ok(backed, `${sign.text}: no backing at ${position}`);
          }
        if (sign.text === "SECTOR 07") {
          const eye = level.spawn.add(new Vector3(0, 1.65, 0));
          const toSign = sign.pos.subtract(eye);
          const blocked = pickWorld(
            scene,
            new Ray(eye, toSign.normalizeToNew(), toSign.length() - 0.02),
          );
          assert.ok(
            !blocked?.hit,
            "the relay tower does not hide the title seen from the entry",
          );
        }
      }
      for (const mesh of meshes.filter((m) => m.name === "floor seam")) {
        const { minimumWorld: lo, maximumWorld: hi } =
          mesh.getBoundingInfo().boundingBox;
        assert.ok(
          hi.x <= -2.3 || lo.x >= 2.3 || hi.z <= -15.3 || lo.z >= -13,
          "the entry stencil has an uncluttered floor",
        );
      }
    } finally {
      scene.dispose();
      engine.dispose();
    }
  });
}

for (const [map, floor, edge, deck] of [
  ["foundry", -8.4, -12.5, -16],
  ["cargo", 8.9, 13, 16],
] as const) {
  test(`${map}: collision ramp meets both surfaces and deck rail blocks a horizontal ray`, () => {
    const engine = new NullEngine();
    const scene = new Scene(engine);
    try {
      new HeadlessLevel(scene, map);
      for (const z of [-19.7, -17, -14.3])
        for (let i = -1; i <= 21; i++) {
          const t = i / 20;
          const x = floor + (edge - floor) * t;
          const hit = pickWorld(
            scene,
            new Ray(new Vector3(x, 2.5, z), Vector3.Down(), 3),
          );
          const expected = Math.max(0, Math.min(1, t)) * 1.1;
          assert.ok(hit?.pickedPoint, `no ramp collision at ${x}, ${z}`);
          assert.ok(Math.abs(hit.pickedPoint.y - expected) < 0.005);
        }
      for (const end of [-1, 1]) {
        const rail = pickWorld(
          scene,
          new Ray(new Vector3(deck, 1.8, -17), new Vector3(0, 0, end), 3),
        );
        assert.equal(rail?.pickedMesh?.name, "deck perimeter rail");
      }
    } finally {
      scene.dispose();
      engine.dispose();
    }
  });
}
