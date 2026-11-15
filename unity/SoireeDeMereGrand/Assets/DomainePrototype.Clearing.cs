using System.Collections.Generic;
using UnityEngine;

public sealed partial class DomainePrototype
{
    private const float ClearingHalfWidth = 31f;
    private const float ClearingSouth = -28f;
    private const float ClearingNorth = 26f;
    private readonly List<Mesh> landscapeMeshes = new();

    private GameObject PlaceScenery(string asset, Vector3 position, float height, float yaw = 0f)
    {
        GameObject model = AddImportedModel(asset, transform);
        if (model == null) return null;
        model.name = asset;
        model.transform.localPosition = position;
        model.transform.localScale = Vector3.one * height;
        model.transform.localRotation = Quaternion.Euler(0f, yaw, 0f);
        return model;
    }

    private GameObject PlaceSizedScenery(string asset, Vector3 position, Vector3 size, float yaw = 0f)
    {
        GameObject model = PlaceScenery(asset, position, 1f, yaw);
        if (model == null) return null;
        Vector3 original = model.GetComponent<ImportedModel>().Size;
        model.transform.localScale = new Vector3(size.x / original.x, size.y / original.y, size.z / original.z);
        return model;
    }

    private void CreateFinalClearing()
    {
        GameObject ground = Box("Terrain de la clairière", new Vector3(0f, -0.22f, 0f),
            new Vector3(72f, 0.44f, 64f), Grass);
        Texture2D grassSurface = Resources.Load<Texture2D>("Terrain/SolHerbe");
        if (grassSurface != null)
        {
            Material grass = SceneMaterial(Color.white);
            grass.mainTexture = grassSurface;
            grass.mainTextureScale = new Vector2(12f, 12f);
            ground.GetComponent<Renderer>().sharedMaterial = grass;
        }

        CreateClearingPaths();
        CreatePond();
        CreateHouse();
        PlaceScenery("PuitsSerpents", new Vector3(-19f, 0f, -18f), 1.5f, 25f);
        CreateForestBorder();
        CreateOrchard();
        CreateCollectionArea();
        CreateLanternTask();
        GameObject bush = Shape("Buisson-cachette", PrimitiveType.Sphere, Bush + Vector3.up * 0.65f,
            new Vector3(2f, 1.4f, 1.65f), Foliage, false);
        ReplaceProp("Buisson", bush);
        foreach (float x in new[] { -2.4f, 2.4f })
            PlaceSizedScenery("Cloture", new Vector3(x, 0f, -25.5f), new Vector3(1.9f, 1.35f, 0.18f), 90f);
    }

    private static Vector3 GroundPoint(float x, float z) => new Vector3(x, 0f, z);

    private void CreateClearingPaths()
    {
        PathRibbon("Chemin · entrée et maison", 2.5f, new[]
        {
            GroundPoint(0,-28), GroundPoint(0,-21), GroundPoint(-2,-14),
            GroundPoint(-1,-8), GroundPoint(-5,-2), GroundPoint(-8,4.7f)
        });
        PathRibbon("Chemin · boucle du jardin", 2.35f, new[]
        {
            GroundPoint(-5,-2), GroundPoint(-10,-9), GroundPoint(-19,-12),
            GroundPoint(-25,-7), GroundPoint(-26,2), GroundPoint(-24,10),
            GroundPoint(-18,15), GroundPoint(-14,15)
        });
        PathRibbon("Chemin · verger et collecte", 2.5f, new[]
        {
            GroundPoint(-1,-8), GroundPoint(6,-10), GroundPoint(16,-9),
            GroundPoint(23,-13), GroundPoint(28,-9), GroundPoint(27,-2),
            GroundPoint(23,3), GroundPoint(19,4)
        });
        PathRibbon("Chemin · maison vers mare", 2.1f, new[]
        {
            GroundPoint(-8,4.7f), GroundPoint(-3,7), GroundPoint(3,10), GroundPoint(5.4f,12)
        });
        PathRibbon("Chemin · tour de la mare", 2.1f, new[]
        {
            GroundPoint(5.4f,12), GroundPoint(8.3f,18.1f), GroundPoint(15,20),
            GroundPoint(22,18.1f), GroundPoint(24.6f,12), GroundPoint(22,5.9f),
            GroundPoint(15,4), GroundPoint(8.3f,5.9f), GroundPoint(5.4f,12)
        });
        PathRibbon("Chemin · passage du verger", 2.0f, new[]
        {
            GroundPoint(6,-10), GroundPoint(1,-5), GroundPoint(1,0),
            GroundPoint(6,4)
        });
    }

    private void PathRibbon(string name, float width, Vector3[] points)
    {
        var smooth = new List<Vector3>();
        for (int segment = 0; segment < points.Length - 1; segment++)
        {
            Vector3 a = points[Mathf.Max(0, segment - 1)];
            Vector3 b = points[segment];
            Vector3 c = points[segment + 1];
            Vector3 d = points[Mathf.Min(points.Length - 1, segment + 2)];
            for (int step = 0; step < 12; step++)
            {
                float t = step / 12f;
                smooth.Add(0.5f * ((2f * b) + (-a + c) * t +
                    (2f * a - 5f * b + 4f * c - d) * t * t +
                    (-a + 3f * b - 3f * c + d) * t * t * t));
            }
        }
        smooth.Add(points[points.Length - 1]);
        CreateRibbonMesh(name + " · bordure", smooth, width + 0.55f, 0.027f,
            new Color(0.49f, 0.37f, 0.15f));
        CreateRibbonMesh(name, smooth, width, 0.038f, new Color(0.40f, 0.235f, 0.105f));
    }

    private void CreateRibbonMesh(string name, List<Vector3> points, float width, float elevation, Color color)
    {
        var vertices = new Vector3[points.Count * 2];
        var uv = new Vector2[vertices.Length];
        var triangles = new int[(points.Count - 1) * 6];
        for (int i = 0; i < points.Count; i++)
        {
            Vector3 tangent = points[Mathf.Min(i + 1, points.Count - 1)] - points[Mathf.Max(0, i - 1)];
            Vector3 side = Vector3.Cross(Vector3.up, tangent.normalized) * (width * 0.5f);
            vertices[i * 2] = points[i] - side + Vector3.up * elevation;
            vertices[i * 2 + 1] = points[i] + side + Vector3.up * elevation;
            // World coordinates keep texture scale and alignment across junctions.
            uv[i * 2] = new Vector2(vertices[i * 2].x, vertices[i * 2].z) / 3f;
            uv[i * 2 + 1] = new Vector2(vertices[i * 2 + 1].x, vertices[i * 2 + 1].z) / 3f;
            if (i == points.Count - 1) continue;
            int triangle = i * 6;
            triangles[triangle] = i * 2;
            triangles[triangle + 1] = i * 2 + 2;
            triangles[triangle + 2] = i * 2 + 1;
            triangles[triangle + 3] = i * 2 + 1;
            triangles[triangle + 4] = i * 2 + 2;
            triangles[triangle + 5] = i * 2 + 3;
        }
        Mesh mesh = new Mesh { name = name, vertices = vertices, uv = uv, triangles = triangles };
        landscapeMeshes.Add(mesh);
        mesh.RecalculateNormals();
        var obj = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer));
        obj.transform.SetParent(transform, false);
        obj.GetComponent<MeshFilter>().sharedMesh = mesh;
        Material finish = SceneMaterial(color);
        Texture2D dirt = Resources.Load<Texture2D>("Terrain/SolTerre");
        if (dirt != null)
        {
            finish.mainTexture = dirt;
            finish.color = name.EndsWith("bordure") ? new Color(0.8f, 0.78f, 0.58f) : Color.white;
        }
        obj.GetComponent<MeshRenderer>().sharedMaterial = finish;
    }

    private Material SceneMaterial(Color color)
    {
        if (!materials.TryGetValue(color, out Material material))
        {
            material = new Material(Shader.Find("Standard")) { color = color };
            material.SetFloat("_Glossiness", 0.12f);
            materials.Add(color, material);
        }
        return material;
    }

    private void CreateForestBorder()
    {
        int index = 0;
        for (float x = -32f; x <= 32f; x += 4f)
        {
            ForestTree(x, 27.5f, index++);
            ForestTree(x + 1.6f, 30.5f, index++);
            if (Mathf.Abs(x) < 5f) continue;
            ForestTree(x, -29f, index++);
        }
        for (float z = -24f; z < 26f; z += 4f)
        {
            ForestTree(-32f, z, index++);
            ForestTree(32f, z + 1.4f, index++);
        }
        foreach (Vector3 point in new[]
        {
            GroundPoint(-25,18), GroundPoint(-27,-17), GroundPoint(-19,-22),
            GroundPoint(24,-22), GroundPoint(27,-17), GroundPoint(28,23)
        })
            ForestTree(point.x, point.z, index++);
        PlaceSizedScenery("TroncCouche", new Vector3(-25, 0, -13),
            new Vector3(5.2f, 1.65f, 2.2f), 28f);
        PlaceSizedScenery("TroncCouche2", new Vector3(-27, 0, 7),
            new Vector3(4.8f, 1.6f, 2.0f), -25f);
        PlaceSizedScenery("TroncCouche", new Vector3(22, 0, 24),
            new Vector3(5f, 1.6f, 2f), 12f);
    }

    private void ForestTree(float x, float z, int index)
    {
        float height = 6.4f + (index % 5) * 0.48f;
        Vector3 position = new Vector3(x + Mathf.Sin(index * 2.1f) * 0.65f, 0f, z);
        GameObject model = PlaceScenery("ArbreForet" + (index % 13 + 1).ToString("00"),
            position, height, index * 57f);
        if (model == null) model = PlaceScenery(index % 4 == 0 ? "Feuillu" : "Sapin", position, height, index * 57f);
        GameObject trunk = Shape("Collision du tronc", PrimitiveType.Capsule,
            position + Vector3.up * (height * 0.22f), new Vector3(0.75f, height * 0.22f, 0.75f), Wood, true);
        trunk.GetComponent<Renderer>().enabled = false;
        RegisterForestResource(model, trunk.GetComponent<Collider>());
    }

    private void CreateOrchard()
    {
        int index = 0;
        foreach (Vector3 position in new[]
        {
            GroundPoint(4,-1), GroundPoint(7,1), GroundPoint(11,-1),
            GroundPoint(12,-5), GroundPoint(7,-6)
        })
        {
            PlaceScenery("ArbreForet04", position, 3.0f, index * 71f);
            GameObject trunk = Shape("Tronc du verger", PrimitiveType.Capsule,
                position + Vector3.up * 0.65f, new Vector3(0.35f, 0.65f, 0.35f), Wood, true);
            trunk.GetComponent<Renderer>().enabled = false;
            for (int fruit = 0; fruit < 7; fruit++)
            {
                float angle = fruit * 2.4f + index;
                PlaceScenery("Pomme", position + new Vector3(Mathf.Sin(angle) * 0.72f,
                    1.85f + (fruit % 3) * 0.23f, Mathf.Cos(angle) * 0.72f), 0.19f);
            }
            index++;
        }
    }

    private void CreateCollectionArea()
    {
        PlaceScenery("TasBois", new Vector3(24f,0f,-10.5f), 0.9f, -12f);
        ForestTree(23f, -17f, 23);
        ForestTree(27f, -14f, 17);
        ForestTree(20f, -17f, 12);
        foreach (Vector3 position in GrassPatches)
            PlaceSizedScenery("HautesHerbes", position, new Vector3(3.1f, 1.2f, 3.1f));
        foreach (Vector3 position in new[] { GroundPoint(19,-6), GroundPoint(27,1), GroundPoint(-24,-15) })
            PlaceSizedScenery("Rocher", position, new Vector3(1.4f, 0.85f, 1.2f), position.x * 12f);
    }

    private bool CreateFinalHouseExterior()
    {
        GameObject house = PlaceScenery("MaisonFinale", Vector3.zero, 8.5f, 180f);
        if (house == null) return false;
        foreach (Transform node in house.GetComponentsInChildren<Transform>(true))
            if (node.name == "DoorAnchor")
            {
                house.transform.position += DoorFireSpot - node.position;
                break;
            }
        Renderer[] renderers = house.GetComponentsInChildren<Renderer>();
        Bounds bounds = renderers[0].bounds;
        foreach (Renderer item in renderers) bounds.Encapsulate(item.bounds);
        gardenDoorOutside = new Vector3(bounds.min.x - 0.75f, 0f, 10f);
        float back = bounds.max.z;
        GameObject volume = Box("Volume de la maison", new Vector3(bounds.center.x, 1.65f, (5.825f + back) / 2f),
            new Vector3(bounds.size.x - 0.2f, 3.3f, back - 5.825f), Wood);
        volume.GetComponent<Renderer>().enabled = false;
        foreach (bool left in new[] { true, false })
        {
            float start = left ? bounds.min.x : DoorFireSpot.x + 1.1f;
            float end = left ? DoorFireSpot.x - 1.1f : bounds.max.x;
            GameObject wall = Box("Collision de façade", new Vector3((start + end) / 2f, 1.5f, 5f),
                new Vector3(end - start, 3f, 0.25f), Wood);
            wall.GetComponent<Renderer>().enabled = false;
        }
        return true;
    }

    private void CreateFinalGarden()
    {
        PlaceScenery("BalancoireCadre", new Vector3(-21f, 0f, 2.2f), 2.25f);
        foreach (float x in new[] { -22.15f, -19.85f })
        {
            GameObject support = Box("Collision du portique", new Vector3(x, 1.05f, 2.2f),
                new Vector3(0.2f, 2.1f, 0.3f), Wood);
            support.GetComponent<Renderer>().enabled = false;
        }
        PlaceSizedScenery("Toboggan", new Vector3(-14f, 0f, -0.4f),
            new Vector3(3.1f, 1.6f, 1.15f), 90f);
        PlaceScenery("MassifFleurs", new Vector3(-21f, 0f, -6f), 0.70f, 15f);
        PlaceScenery("MassifFleurs", new Vector3(-17.5f, 0f, -7.3f), 0.70f, -25f);
        PlaceScenery("MassifFleurs", new Vector3(-22.5f, 0f, -2.5f), 0.65f, 90f);
        PlaceScenery("MassifFleurs", new Vector3(-11.4f, 0f, 4.8f), 0.50f);
        PlaceScenery("MassifFleurs", new Vector3(-4.5f, 0f, 5.1f), 0.50f);
        PlaceScenery("Lanterne", new Vector3(-12.5f, 0f, 3.7f), 2.2f);
        for (int i = 0; i < 5; i++)
            PlaceScenery("Cloture", new Vector3(-24f, 0f, -4.2f + i * 1.9f), 1.05f, 90f);
        CreateGardenRides();
    }

    private void TileHouseFloor(float left, float right, float start, float end, float level, string asset = "Parquet")
    {
        for (float x = left; x < right - 0.01f; x += 2f)
            for (float z = start; z < end - 0.01f; z += 2f)
            {
                float width = Mathf.Min(2f, right - x);
                float depth = Mathf.Min(2f, end - z);
                PlaceSizedScenery(asset, InteriorPoint(new Vector3(x + width / 2f,
                    level - 0.035f, z + depth / 2f)), new Vector3(width, 0.05f, depth));
            }
    }

    private void DressHouseWall(GameObject wall, Vector3 size)
    {
        bool alongZ = size.z > size.x;
        int pieces = Mathf.Max(1, Mathf.CeilToInt((alongZ ? size.z : size.x) / 2f));
        for (int i = 0; i < pieces; i++)
        {
            GameObject model = AddImportedModel("MurInterieur", wall.transform);
            Vector3 source = model.GetComponent<ImportedModel>().Size;
            model.transform.localPosition = alongZ
                ? new Vector3(0f, -0.5f, (i + 0.5f) / pieces - 0.5f)
                : new Vector3((i + 0.5f) / pieces - 0.5f, -0.5f, 0f);
            model.transform.localScale = new Vector3(1f / (pieces * source.x), 1f / source.y, 1f / source.z);
            model.transform.localRotation = Quaternion.Euler(0f, alongZ ? 90f : 0f, 0f);
        }
        wall.GetComponent<Renderer>().enabled = false;
    }
}
