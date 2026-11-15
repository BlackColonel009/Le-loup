using UnityEngine;

public sealed partial class DomainePrototype
{
    private static readonly Vector3 PondCenter = new Vector3(15f, 0f, 12f);
    private const float PondRadiusX = 7f;
    private const float PondRadiusZ = 5.6f;
    private const float PondBreathSeconds = 8f;
    private const float PondSpeedMultiplier = 0.62f;
    private const float PondEscapeThreshold = 3f;
    private float rubineBreath;
    private float wolfBreath;
    private bool rubineDrowned;
    private bool wolfDrowned;
    private Transform rubineWaterAnchor;
    private Transform wolfWaterAnchor;
    private Material pondWaterMaterial;

    private void CreatePond()
    {
        CreatePondDisc("Berge de la mare", 1.12f, 0.024f,
            SceneMaterial(new Color(0.64f, 0.51f, 0.26f)));
        pondWaterMaterial = new Material(Shader.Find("MereGrand/Eau"));
        pondWaterMaterial.name = "Eau de la mare";
        pondWaterMaterial.SetVector("_Center", new Vector4(PondCenter.x, PondCenter.z, 0f, 0f));
        pondWaterMaterial.SetVector("_Radii", new Vector4(PondRadiusX, PondRadiusZ, 0f, 0f));
        CreatePondDisc("Eau de la mare", 1f, 0.049f, pondWaterMaterial);
        for (int i = 0; i < 9; i++)
        {
            float angle = i * 0.64f;
            Vector3 position = PondEdge(angle, 0.96f);
            PlaceScenery("Roseaux", position, 1.1f + (i % 3) * 0.22f, i * 43f);
        }
        PlaceSizedScenery("Rocher", PondEdge(2.45f, 0.93f), new Vector3(1.4f, 0.95f, 1.1f));
        PlaceSizedScenery("Rocher", PondEdge(-0.40f, 1.02f), new Vector3(1.0f, 0.65f, 0.85f));
        for (int i = 0; i < 5; i++)
            CreateLilyPad(PondEdge(i * 1.5f + 0.3f, 0.75f));
        CreatePondWildlife();
    }

    private static float PondOutline(float angle) => 1f + 0.045f * Mathf.Sin(angle * 3f + 0.8f) +
        0.035f * Mathf.Cos(angle * 5f);

    private static Vector3 PondEdge(float angle, float radius) => PondCenter + new Vector3(
        Mathf.Cos(angle) * PondRadiusX, 0f, Mathf.Sin(angle) * PondRadiusZ) * PondOutline(angle) * radius;

    private void CreatePondDisc(string name, float radius, float elevation, Material finish)
    {
        const int segments = 128;
        var vertices = new Vector3[segments + 1];
        var uv = new Vector2[vertices.Length];
        var triangles = new int[segments * 3];
        vertices[0] = PondCenter + Vector3.up * elevation;
        uv[0] = Vector2.one * 0.5f;
        for (int i = 0; i < segments; i++)
        {
            float angle = i * Mathf.PI * 2f / segments;
            vertices[i + 1] = PondEdge(angle, radius) + Vector3.up * elevation;
            Vector3 offset = vertices[i + 1] - PondCenter;
            uv[i + 1] = new Vector2(offset.x / (PondRadiusX * 2f) + 0.5f,
                offset.z / (PondRadiusZ * 2f) + 0.5f);
            triangles[i * 3] = 0;
            triangles[i * 3 + 1] = (i + 1) % segments + 1;
            triangles[i * 3 + 2] = i + 1;
        }
        Mesh mesh = new Mesh { name = name, vertices = vertices, uv = uv, triangles = triangles };
        mesh.RecalculateNormals();
        mesh.RecalculateTangents();
        landscapeMeshes.Add(mesh);
        GameObject surface = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer));
        surface.transform.SetParent(transform, false);
        surface.GetComponent<MeshFilter>().sharedMesh = mesh;
        surface.GetComponent<MeshRenderer>().sharedMaterial = finish;
    }

    private void CreateLilyPad(Vector3 position)
    {
        const int segments = 24;
        var vertices = new Vector3[segments + 2];
        var triangles = new int[segments * 3];
        for (int i = 0; i <= segments; i++)
        {
            float angle = 0.2f + i * (Mathf.PI * 2f - 0.4f) / segments;
            vertices[i + 1] = new Vector3(Mathf.Cos(angle) * 0.28f, 0f, Mathf.Sin(angle) * 0.24f);
            if (i == segments) continue;
            triangles[i * 3] = 0;
            triangles[i * 3 + 1] = i + 2;
            triangles[i * 3 + 2] = i + 1;
        }
        Mesh mesh = new Mesh { name = "Nénuphar", vertices = vertices, triangles = triangles };
        mesh.RecalculateNormals();
        landscapeMeshes.Add(mesh);
        GameObject leaf = new GameObject("Nénuphar", typeof(MeshFilter), typeof(MeshRenderer));
        leaf.transform.SetParent(transform, false);
        leaf.transform.localPosition = position + Vector3.up * 0.057f;
        leaf.GetComponent<MeshFilter>().sharedMesh = mesh;
        leaf.GetComponent<MeshRenderer>().sharedMaterial = SceneMaterial(new Color(0.22f, 0.40f, 0.12f));
    }

    private static Transform CreateWaterAnchor(Transform actor)
    {
        var anchor = new GameObject("Niveau de nage").transform;
        anchor.SetParent(actor, false);
        return anchor;
    }

    private static bool IsInPond(Vector3 position)
    {
        float x = (position.x - PondCenter.x) / PondRadiusX;
        float z = (position.z - PondCenter.z) / PondRadiusZ;
        float outline = PondOutline(Mathf.Atan2(z, x));
        return x * x + z * z <= outline * outline;
    }

    private static Vector3 PondExitDirection(Vector3 position)
    {
        Vector3 direction = position - PondCenter;
        direction.y = 0f;
        return direction.sqrMagnitude < 0.08f ? Vector3.right : direction.normalized;
    }

    private void ResetPondActors()
    {
        rubineBreath = PondBreathSeconds;
        wolfBreath = PondBreathSeconds;
        rubineDrowned = false;
        wolfDrowned = false;
    }

    private void UpdatePondActors()
    {
        if (UpdateBreath(rubine, rubineWaterAnchor, ref rubineBreath, 0.56f))
        {
            rubineDrowned = true;
            hearts = 0;
            rubineWaterAnchor.gameObject.SetActive(false);
        }

        if (wolf != null && UpdateBreath(wolf, wolfWaterAnchor, ref wolfBreath, 0.39f))
        {
            wolfDrowned = true;
            DamageWolf(wolfHalfHearts, "Le Loup s’est noyé");
        }
    }

    private static bool UpdateBreath(CharacterController actor, Transform visual, ref float breath, float depth)
    {
        bool swimming = IsInPond(actor.transform.position);
        float target = swimming ? -depth : 0f;
        float height = Mathf.MoveTowards(visual.localPosition.y, target, 3f * Time.deltaTime);
        visual.localPosition = Vector3.up * height;
        if (!swimming)
        {
            breath = PondBreathSeconds;
            return false;
        }

        breath = Mathf.Max(0f, breath - Time.deltaTime);
        return breath <= 0f;
    }

    private string PondBreathStatus()
    {
        float breath = playingWolf ? wolfBreath : rubineBreath;
        return $"Souffle · {Mathf.CeilToInt(breath)} s · Rejoins la rive";
    }

    private string DrowningResult()
    {
        if (rubineDrowned && wolfDrowned) return "Rubine et le Loup se sont noyés";
        return rubineDrowned ? "Rubine s’est noyée" : "Le Loup s’est noyé";
    }

    private void DrawPondMapLabel()
    {
        DrawMapZone("La mare", PondCenter);
        DrawMapZone("Jardin", new Vector3(-19f,0f,-3f));
        DrawMapZone("Verger", new Vector3(8f,0f,-3f));
        DrawMapZone("Zone de collecte", new Vector3(24f,0f,-7f));
    }

    private void DrawMapZone(string label, Vector3 position)
    {
        Vector3 point = sceneCamera.WorldToScreenPoint(position);
        float width = GUI.skin.box.CalcSize(new GUIContent(label)).x + 14f;
        GUI.Box(new Rect(point.x - width / 2f, Screen.height - point.y - 12f, width, 24f), label);
    }
}
