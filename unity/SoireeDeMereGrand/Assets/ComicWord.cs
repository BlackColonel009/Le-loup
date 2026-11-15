using UnityEngine;

[DefaultExecutionOrder(3000)]
public sealed class ComicWord : MonoBehaviour
{
    private TextMesh text;
    private float age;
    private Vector3 origin;

    public static void Show(string word, Vector3 at, Color color)
    {
        var root = new GameObject("BD · " + word);
        root.transform.position = at;
        var animation = root.AddComponent<ComicWord>();
        animation.origin = at;
        animation.text = root.AddComponent<TextMesh>();
        animation.text.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        animation.text.GetComponent<Renderer>().sharedMaterial = animation.text.font.material;
        animation.text.text = word;
        animation.text.fontSize = 64;
        animation.text.characterSize = .055f;
        animation.text.fontStyle = FontStyle.Bold;
        animation.text.anchor = TextAnchor.MiddleCenter;
        animation.text.color = color;
    }

    private void Update()
    {
        age += Time.deltaTime;
        if (age >= .85f) { Destroy(gameObject); return; }
        transform.position = origin + Vector3.up * age * .6f;
        transform.localScale = Vector3.one * Mathf.Lerp(.65f, 1.15f, Mathf.Clamp01(age * 10f));
        Color color = text.color;
        color.a = Mathf.Clamp01((.85f - age) * 4f);
        text.color = color;
    }
    private void LateUpdate(){if(Camera.main!=null)transform.rotation=Camera.main.transform.rotation;}
}
