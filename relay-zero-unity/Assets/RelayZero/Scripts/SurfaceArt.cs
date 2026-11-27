using UnityEngine;
using UnityEngine.Rendering;

namespace RelayZero
{
    static class SurfaceArt
    {
        public static Vector2 Project(Vector3 position, Vector3 normal)
        {
            var x = Mathf.Abs(normal.x);
            var y = Mathf.Abs(normal.y);
            var z = Mathf.Abs(normal.z);
            if (y >= x && y >= z)
                return new Vector2(position.x, position.z);
            return x >= z ? new Vector2(position.z, position.y) : new Vector2(position.x, position.y);
        }

        public static void Configure(Material material, string model, string name)
        {
            bool arena = model == "foundry" || model == "cargo" || model == "nexus";
            float repeat = arena ? .63f : model.StartsWith("weapon-") ? 4f : 2f;
            float strength = arena ? .7f : .5f;
            string texture = "enamel";
            if (name.Contains("rubber") || name.Contains("joints"))
            {
                texture = "grip";
                repeat *= 1.8f;
            }
            else if (name.StartsWith("cargo "))
            {
                texture = "cargo";
                repeat = .54f;
                strength = .91f;
            }
            else if (arena && (name == "floor panel" || name is "wall" or "graphite" ||
                              name.Contains("concrete") || name.Contains("porcelain")))
            {
                texture = model == "cargo" ? "enamel" : model;
                strength = model == "foundry" ? .83f : .71f;
            }
            else if (name.Contains("titanium") || name.Contains("steel") ||
                     name == "metal" || name == "detail metal")
            {
                texture = "alloy";
                repeat *= 1.4f;
            }

            if (name.Contains("glass") || name.Contains("energy") || name.Contains("visor"))
                strength = .09f;

            // Robot export materials carry zero for both PBR channels. Give armor and joints different finishes.
            if (model.StartsWith("robot-") || model.StartsWith("operative-"))
            {
                bool joints = texture == "grip";
                material.SetFloat("_Metallic", joints ? .04f : .24f);
                material.SetFloat("_Glossiness", joints ? .16f : .39f);
            }

            material.SetTexture("_DetailTex", Resources.Load<Texture2D>("Surfaces/" + texture));
            material.SetTextureScale("_DetailTex", Vector2.one * repeat);
            material.SetFloat("_DetailStrength", strength);
        }

        public static void PlaceEntryStencil(Transform parent, string arena)
        {
            var texture = Resources.Load<Texture2D>("Surfaces/" + arena + "-mark");
            var shader = Resources.Load<Shader>("RelayStencil");
            if (!texture || !shader)
                return;

            // The three exported floors all have y=0 and an open entry in front of (0, 0, -17).
            var stencil = new GameObject("Painted floor / " + arena);
            stencil.transform.SetParent(parent, false);
            stencil.transform.localPosition = new Vector3(0, .018f, -14.15f);
            var mesh = new Mesh { name = arena + " floor stencil" };
            mesh.vertices = new[]
            {
                new Vector3(-2.3f, 0, 1.15f), new Vector3(2.3f, 0, 1.15f),
                new Vector3(-2.3f, 0, -1.15f), new Vector3(2.3f, 0, -1.15f)
            };
            mesh.uv = new[] { Vector2.up, Vector2.one, Vector2.zero, Vector2.right };
            mesh.triangles = new[] { 0, 1, 2, 1, 3, 2 };
            mesh.UploadMeshData(true);
            var material = new Material(shader) { mainTexture = texture };
            var renderer = stencil.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            stencil.AddComponent<MeshFilter>().sharedMesh = mesh;
            var owned = stencil.AddComponent<RuntimeOwnedAssets>();
            owned.Assets.Add(mesh);
            owned.Assets.Add(material);
        }
    }
}
