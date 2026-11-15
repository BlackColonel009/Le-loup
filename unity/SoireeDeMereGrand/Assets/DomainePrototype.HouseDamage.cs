using UnityEngine;

public sealed partial class DomainePrototype
{
    private static Vector3 VaseHome => InteriorPoint(new Vector3(-6.65f, 0.91f, 6.25f));
    private static Vector3 VaseLanding => InteriorPoint(new Vector3(-7.20f, 0.16f, 6.5f));
    private static Vector3 TableHome => InteriorPoint(new Vector3(-9.7f, 0.5f, 8.1f));
    private const float VaseFallSeconds = 0.42f;
    private GameObject vase;
    private GameObject intactTable;
    private GameObject brokenTable;
    private GameObject[] wallScratches;
    private bool vaseFallen;
    private float vaseFallStartedAt;
    private AudioClip houseImpactClip;

    private void CreateBreakableHouseProps()
    {
        Box("Étagère", VaseHome + Vector3.down * 0.24f,
            new Vector3(0.78f, 0.13f, 0.55f), Wood, false);
        vase = Shape("Vase", PrimitiveType.Capsule, VaseHome,
            new Vector3(0.29f, 0.20f, 0.29f), new Color(0.78f, 0.39f, 0.21f), false);
        ReplaceProp("Vase", vase);
        intactTable = Shape("Table intacte", PrimitiveType.Cube, TableHome,
            new Vector3(1.5f, 1f, 1.1f), Wood, true);
        ReplaceProp("Table", intactTable);
        brokenTable = new GameObject("Table cassée");
        brokenTable.transform.SetParent(transform, false);
        brokenTable.transform.localPosition = new Vector3(TableHome.x, 0f, TableHome.z);
        for (int i = 0; i < 4; i++)
        {
            GameObject plank = Shape("Planche brisée", PrimitiveType.Cube,
                new Vector3((i - 1.5f) * 0.33f, 0.12f + (i % 2) * 0.08f, i % 2 * 0.23f),
                new Vector3(0.37f, 0.14f, 0.91f), Wood, false, brokenTable.transform);
            plank.transform.localRotation = Quaternion.Euler(i * 6f, i * 21f, i * 5f);
        }
        brokenTable.SetActive(false);

        wallScratches = new[]
        {
            CreateScratches(InteriorPoint(new Vector3(-11.33f, 0.94f, 7.65f)), 90f),
            CreateScratches(InteriorPoint(new Vector3(-4.67f, 0.94f, 7.65f)), -90f),
            CreateScratches(InteriorPoint(new Vector3(-6.35f, 0.94f, 9.83f)), 0f)
        };
        houseImpactClip = CreateHouseImpact();
    }

    private GameObject CreateScratches(Vector3 position, float yaw)
    {
        var marks = new GameObject("Griffures du Loup");
        marks.transform.SetParent(transform, false);
        marks.transform.localPosition = position;
        marks.transform.localRotation = Quaternion.Euler(0f, yaw, 0f);
        for (int i = -1; i <= 1; i++)
        {
            GameObject scratch = Shape("Griffure", PrimitiveType.Cube,
                new Vector3(i * 0.18f, i * 0.05f, 0f),
                new Vector3(0.055f, 0.63f, 0.025f), new Color(0.19f, 0.09f, 0.06f),
                false, marks.transform);
            scratch.transform.localRotation = Quaternion.Euler(0f, 0f, -24f);
        }
        marks.SetActive(false);
        return marks;
    }

    private void DamageHouseAtWolf()
    {
        Vector3 position = wolf.transform.position;
        if (!IsInHouse(position)) return;

        if (!vaseFallen && NearHouseProp(position, VaseHome, 1.35f))
        {
            vaseFallen = true;
            vaseFallStartedAt = Time.time;
        }
        foreach (GameObject marks in wallScratches)
        {
            if (marks.activeSelf || !NearHouseProp(position, marks.transform.position, 0.92f))
                continue;
            marks.SetActive(true);
            AudioSource.PlayClipAtPoint(wolfGrassClip, marks.transform.position, 0.65f);
        }
    }

    private static bool NearHouseProp(Vector3 position, Vector3 prop, float range)
    {
        Vector3 offset = position - prop;
        offset.y = 0f;
        return offset.sqrMagnitude <= range * range;
    }

    private void UpdateFallingVase()
    {
        if (!vaseFallen || vaseFallStartedAt < 0f) return;
        float progress = Mathf.Clamp01((Time.time - vaseFallStartedAt) / VaseFallSeconds);
        vase.transform.localPosition = Vector3.Lerp(VaseHome, VaseLanding, progress * progress);
        vase.transform.localRotation = Quaternion.Euler(0f, 0f, -90f * progress);
        if (progress < 1f) return;
        vaseFallStartedAt = -1f;
        AudioSource.PlayClipAtPoint(RecordedSound("BoisBrise", houseImpactClip), VaseLanding, 0.9f);
    }

    private static AudioClip CreateHouseImpact()
    {
        const int rate = 22050;
        var samples = new float[5400];
        var random = new System.Random(31);
        for (int i = 0; i < samples.Length; i++)
        {
            float time = (float)i / rate;
            float noise = (float)random.NextDouble() * 2f - 1f;
            float ring = Mathf.Sin(2f * Mathf.PI * 460f * time) * 0.20f;
            float thud = Mathf.Sin(2f * Mathf.PI * 108f * time) * 0.38f;
            samples[i] = (ring + thud + noise * 0.25f) * Mathf.Exp(-time * 23f);
        }
        AudioClip clip = AudioClip.Create("Chute d’objet et bois brisé", samples.Length, 1, rate, false);
        clip.SetData(samples, 0);
        return clip;
    }

    private void ResetHouseDamage()
    {
        vaseFallen = false;
        vaseFallStartedAt = -1f;
        vase.transform.localPosition = VaseHome;
        vase.transform.localRotation = Quaternion.identity;
        foreach (GameObject marks in wallScratches) marks.SetActive(false);
    }
}
