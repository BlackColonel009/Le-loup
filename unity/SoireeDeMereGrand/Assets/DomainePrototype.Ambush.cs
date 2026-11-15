using UnityEngine;

public sealed partial class DomainePrototype
{
    private static Vector3 TallGrassSpot => new Vector3(24f, 0f, -3f);
    private static Vector3 ShadowSpot => new Vector3(5f, 0f, -3f);
    private static readonly Vector3[] GrassPatches =
    {
        TallGrassSpot, new Vector3(21.5f,0f,-1.5f), new Vector3(27f,0f,-6f),
        new Vector3(9f,0f,23f), new Vector3(15f,0f,23.5f)
    };
    private const float AmbushRadius = 1.6f;
    private const float AmbushDuration = 2.2f;
    private float ambushUntil;
    private float nextStepAt;
    private bool wolfCamouflaged;
    private bool wolfInTallGrass;
    private float wolfRevealedUntil;
    private Renderer[] wolfRenderers;
    private Material[][] wolfVisibleMaterials;
    private Material[][] wolfFadedMaterials;
    private AudioSource wolfAudio;
    private AudioClip wolfStepClip;
    private AudioClip wolfGrassClip;

    private void PrepareWolfAmbush()
    {
        // La marque Alpha est désactivée et n’entre pas dans les pièces du corps.
        wolfRenderers = wolfVisual.GetComponentsInChildren<Renderer>(true);
        wolfVisibleMaterials = new Material[wolfRenderers.Length][];
        wolfFadedMaterials = new Material[wolfRenderers.Length][];
        for (int i = 0; i < wolfRenderers.Length; i++)
        {
            Material[] originals = wolfRenderers[i].sharedMaterials;
            wolfVisibleMaterials[i] = originals;
            wolfFadedMaterials[i] = new Material[originals.Length];
            for (int j = 0; j < originals.Length; j++)
            {
                Material original = originals[j];
                Color faded = original.color;
                faded.a = playingWolf ? 0.30f : 0f;
                Material camouflage = new Material(original) { color = faded };
                if(original.shader.name=="MereGrand/PelerineReference")
                    camouflage.shader=Shader.Find("MereGrand/CharacterCamouflage");
                MakeTranslucent(camouflage);
                wolfFadedMaterials[i][j] = camouflage;
            }
        }

        wolfCamouflaged = false;
        wolfRevealedUntil = 0f;
        wolfInTallGrass = false;
        ambushUntil = 0f;
        nextStepAt = 0f;
        wolfAudio = wolf.gameObject.AddComponent<AudioSource>();
        wolfAudio.playOnAwake = false;
        wolfAudio.spatialBlend = 1f;
        wolfAudio.dopplerLevel = 0f;
        wolfAudio.rolloffMode = AudioRolloffMode.Linear;
        wolfAudio.minDistance = 1.5f;
        wolfAudio.maxDistance = 10f;
        if (wolfStepClip == null) wolfStepClip = CreateWolfCue("Pas du Loup", false);
        if (wolfGrassClip == null) wolfGrassClip = CreateWolfCue("Herbes piétinées", true);
    }

    private static AudioClip CreateWolfCue(string name, bool rustle)
    {
        const int sampleRate = 22050;
        int count = rustle ? 4600 : 2000;
        var samples = new float[count];
        var random = new System.Random(rustle ? 17 : 11);
        float previous = 0f;
        for (int i = 0; i < count; i++)
        {
            float progress = (float)i / count;
            float noise = (float)random.NextDouble() * 2f - 1f;
            float signal = rustle ? (noise - previous) * 0.20f
                : Mathf.Sin(i * 100f * 2f * Mathf.PI / sampleRate) * 0.27f + noise * 0.11f;
            float envelope = Mathf.Min(1f, progress * 40f) * Mathf.Pow(1f - progress, 2f);
            samples[i] = signal * envelope;
            previous = noise;
        }
        AudioClip clip = AudioClip.Create(name, count, 1, sampleRate, false);
        clip.SetData(samples, 0);
        return clip;
    }

    private bool WolfCanCamouflage() =>
        IsInTallGrass(wolf.transform.position) ||
        (wolf.transform.position - ShadowSpot).sqrMagnitude <= AmbushRadius * AmbushRadius;

    private static bool IsInTallGrass(Vector3 position)
    {
        foreach (Vector3 patch in GrassPatches)
            if ((position - patch).sqrMagnitude <= AmbushRadius * AmbushRadius) return true;
        return false;
    }

    private void UpdateWolfCamouflage(bool wantsCamouflage)
    {
        Vector3 position = wolf.transform.position;
        bool inGrass = IsInTallGrass(position);
        if (inGrass != wolfInTallGrass) wolfAudio.PlayOneShot(RecordedSound("PasForet", wolfGrassClip));
        wolfInTallGrass = inGrass;
        if (pursuing) ambushUntil = 0f;
        SetWolfCamouflage((wantsCamouflage || inGrass) && WolfCanCamouflage() &&
            Time.time >= wolfRevealedUntil);
    }

    private void SetWolfCamouflage(bool camouflage)
    {
        if (camouflage != wolfCamouflaged)
        {
            wolfCamouflaged = camouflage;
            Material[][] activeMaterials = camouflage ? wolfFadedMaterials : wolfVisibleMaterials;
            for (int i = 0; i < wolfRenderers.Length; i++)
                wolfRenderers[i].sharedMaterials = activeMaterials[i];
        }
        bool showAlpha = IsAlpha && !wolfCamouflaged;
        if (alphaMark.activeSelf != showAlpha) alphaMark.SetActive(showAlpha);
    }

    private bool WaitInAmbush(Vector3 target)
    {
        if (target != TallGrassSpot && target != ShadowSpot) return false;
        if (ambushUntil <= 0f) ambushUntil = Time.time + AmbushDuration;
        if (Time.time < ambushUntil) return true;
        ambushUntil = 0f;
        return false;
    }

    private void PlayWolfMovement(Vector3 previousPosition)
    {
        Vector3 movement = wolf.transform.position - previousPosition;
        movement.y = 0f;
        if (movement.sqrMagnitude <= 0.0001f || Time.time < nextStepAt) return;
        nextStepAt = Time.time + (pursuing ? 0.30f : 0.48f);
        wolfAudio.PlayOneShot(RecordedSound("PasForet", wolfStepClip), 0.72f);
    }
}

