using UnityEngine;

/// <summary>A separate cloth effect around the supplied character models.</summary>
public sealed class ShawlMetamorphosis : MonoBehaviour
{
    public GameObject Rubine;
    public GameObject Pelerine;
    public const float Duration = 1.8f;
    private GameObject clothRoot;
    private Mesh cloth;
    private Material fabric;
    private Material gold;
    private LineRenderer[] trim;
    private float started = -100f;
    private const int Around = 6;
    private const int Rows = 144;
    private Vector3[] vertices;
    private readonly Color burgundy = new Color(.34f, .035f, .055f);

    private void Start() => Play();

    public void Play() { started = Time.time; Evaluate(0f); }

    private void Update()
    {
        if (!Application.isPlaying) return;
        if (Input.GetKeyDown(KeyCode.Space)) Play();
        Evaluate(Mathf.Clamp01((Time.time - started) / Duration));
    }

    public void Evaluate(float progress)
    {
        if (Rubine == null || Pelerine == null) return;
        EnsureCloth();
        float p = Mathf.Clamp01(progress);
        Rubine.SetActive(p < .5f);
        Pelerine.SetActive(p >= .5f);
        clothRoot.SetActive(p > 0f && p < 1f);
        if (p <= 0f || p >= 1f) return;
        float rise = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(p / .35f));
        float release = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((p - .61f) / .39f));
        float coverage = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(p / .36f)) * (1f - release);
        float angleStart = -p * Mathf.PI * 5.6f;
        for (int row = 0; row <= Rows; row++)
        {
            float along = (float)row / Rows;
            float y = release + (1f - release) * rise * along;
            float angle = angleStart + y * Mathf.PI * 5f;
            for (int column = 0; column <= Around; column++)
            {
                float u = (float)column / Around;
                float across = u - .5f;
                float flutter = .018f * Mathf.Sin(angle * 3f - p * 19f + across * 6f);
                float radius = .43f + .035f * Mathf.Sin(y * Mathf.PI) +
                    .025f * Mathf.Sin(across * Mathf.PI * 3f + angle * 2f) + release * .30f;
                vertices[row * (Around + 1) + column] = new Vector3(
                    Mathf.Cos(angle) * radius,
                    .14f + y * 1.55f + across * (.10f + .59f * coverage) * (1f-release) + flutter + release * .4f,
                    Mathf.Sin(angle) * radius);
            }
        }
        cloth.vertices = vertices;
        cloth.RecalculateNormals();
        cloth.RecalculateBounds();
        fabric.color = Color.Lerp(burgundy, new Color(.24f, .39f, .20f), Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((p-.5f)/.16f)));
        for (int edge = 0; edge < trim.Length; edge++)
        {
            int column = edge == 0 ? 0 : edge == 1 ? Around : Around / 2;
            trim[edge].startWidth = trim[edge].endWidth = (edge==2 ? .007f : .014f) * (1f-release);
            for (int point = 0; point <= Rows; point++)
                trim[edge].SetPosition(point, vertices[point * (Around + 1) + column]);
        }
    }

    private void EnsureCloth()
    {
        if (clothRoot != null) return;
        clothRoot = new GameObject("Châle tourbillonnant · effet") { hideFlags = HideFlags.DontSave };
        clothRoot.transform.SetParent(transform, false);
        cloth = new Mesh { name = "Tissu et plis du châle", hideFlags = HideFlags.DontSave };
        cloth.MarkDynamic();
        vertices = new Vector3[(Rows + 1) * (Around + 1)];
        var uv = new Vector2[vertices.Length];
        var triangles = new int[Rows * Around * 6];
        for (int row = 0; row <= Rows; row++)
            for (int col = 0; col <= Around; col++)
                uv[row * (Around + 1) + col] = new Vector2((float)col / Around, (float)row / Rows);
        int index = 0;
        for (int row = 0; row < Rows; row++)
            for (int col = 0; col < Around; col++)
            {
                int a = row * (Around + 1) + col, b = a + Around + 1;
                triangles[index++] = a; triangles[index++] = b; triangles[index++] = a + 1;
                triangles[index++] = a + 1; triangles[index++] = b; triangles[index++] = b + 1;
            }
        cloth.vertices = vertices; cloth.uv = uv; cloth.triangles = triangles;
        clothRoot.AddComponent<MeshFilter>().sharedMesh = cloth;
        fabric = new Material(Shader.Find("MereGrand/Decor")) { color = burgundy, hideFlags = HideFlags.DontSave };
        fabric.SetFloat("_Glossiness", .12f);
        clothRoot.AddComponent<MeshRenderer>().sharedMaterial = fabric;
        gold = new Material(Shader.Find("Unlit/Color")) { color = new Color(1f,.72f,.27f), hideFlags = HideFlags.DontSave };
        trim = new LineRenderer[3];
        for (int i = 0; i < trim.Length; i++)
        {
            var edge = new GameObject("Liseré doré") { hideFlags = HideFlags.DontSave };
            edge.transform.SetParent(clothRoot.transform, false);
            trim[i] = edge.AddComponent<LineRenderer>();
            trim[i].sharedMaterial = gold;
            trim[i].useWorldSpace = false;
            trim[i].positionCount = Rows + 1;
            trim[i].startWidth = trim[i].endWidth = i == 2 ? .007f : .014f;
            trim[i].numCornerVertices = 2;
        }
    }

    private void OnDestroy()
    {
        if (clothRoot != null) DestroyImmediate(clothRoot);
        if (cloth != null) DestroyImmediate(cloth);
        if (fabric != null) DestroyImmediate(fabric);
        if (gold != null) DestroyImmediate(gold);
    }

    private void OnGUI()
    {
        GUI.Box(new Rect(12,12,570,63), "VALIDATION · APPEL DE PÈLERINE");
        GUI.Label(new Rect(24,39,540,25), "Espace ou Rejouer · châle, métamorphose, révélation de Pèlerine");
        if (GUI.Button(new Rect(12,85,140,35), "Rejouer")) Play();
    }
}
