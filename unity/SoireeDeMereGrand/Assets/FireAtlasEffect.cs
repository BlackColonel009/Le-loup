using UnityEngine;

/// <summary>Plays the supplied six-column effects with genuine alpha transparency.</summary>
[DefaultExecutionOrder(3000)]
public sealed class FireAtlasEffect : MonoBehaviour
{
    private Material finish;
    private int rows;
    private float age;
    private bool loop;
    private Light flash;

    public static void Create(string resource, Transform parent, Vector3 position, float size,
        int rows, bool loop)
    {
        Texture2D atlas = Resources.Load<Texture2D>("Effects/" + resource);
        if (atlas == null) return;
        GameObject root = new GameObject(resource);
        root.transform.SetParent(parent, false);
        root.transform.position = position;
        GameObject plane = GameObject.CreatePrimitive(PrimitiveType.Quad);
        plane.transform.SetParent(root.transform, false);
        plane.transform.localScale = new Vector3(size, size * atlas.height * 6f / (atlas.width * rows), 1f);
        Destroy(plane.GetComponent<Collider>());
        var player = root.AddComponent<FireAtlasEffect>();
        player.rows = rows;
        player.loop = loop;
        player.finish = new Material(Shader.Find("MereGrand/FireAtlas"));
        player.finish.mainTexture = atlas;
        player.finish.mainTextureScale = new Vector2(1f / 6f, 1f / rows);
        plane.GetComponent<Renderer>().sharedMaterial = player.finish;
        player.flash = root.AddComponent<Light>();
        player.flash.color = new Color(1f, 0.36f, 0.08f);
        player.flash.range = loop ? 3f : 7f;
        player.flash.intensity = loop ? 1.5f : 4f;
        player.Update();
    }

    private void Update()
    {
        if (finish == null) return;
        age += Time.deltaTime;
        int frame = Mathf.FloorToInt(age * 24f);
        int count = rows * 6;
        if (!loop && frame >= count) { Destroy(gameObject); return; }
        frame %= count;
        finish.mainTextureOffset = new Vector2((frame % 6) / 6f, (rows - 1 - frame / 6) / (float)rows);
        if (!loop) flash.intensity = 4f * Mathf.Sin(Mathf.Clamp01(age * 24f / count) * Mathf.PI);
    }

    private void LateUpdate(){if(Camera.main!=null)AlignToCamera(Camera.main);}
    public void AlignToCamera(Camera camera)
    {
        if (camera != null)
        {
            transform.rotation=camera.transform.rotation;
            if(loop && transform.parent!=null)
            {
                Vector3 axis=-transform.parent.up;
                float angle=Mathf.Atan2(Vector3.Dot(axis,camera.transform.up),Vector3.Dot(axis,camera.transform.right))*Mathf.Rad2Deg;
                transform.rotation*=Quaternion.Euler(0,0,angle);
            }
        }
    }

    private void OnDestroy() { if (finish != null) Destroy(finish); }
}
