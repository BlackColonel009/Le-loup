using UnityEngine;

public sealed partial class DomainePrototype
{
    private Transform[] ducks;
    private Transform[] frogs;
    private float[] frogDiveTimes;
    private AudioSource pondAudio;
    private bool pondWasNight;
    private float nextPondCallAt;
    private float duckTravel;

    private void CreatePondWildlife()
    {
        ducks = new Transform[4];
        for (int i = 0; i < ducks.Length; i++)
        {
            GameObject model = AddImportedModel(i == 0 ? "Cane" : "Caneton", transform);
            if (model == null) continue;
            model.name = i == 0 ? "Cane de la mare" : "Caneton " + i;
            model.transform.localScale = Vector3.one * (i == 0 ? 0.48f : 0.24f);
            ducks[i] = model.transform;
        }
        frogs = new Transform[2];
        frogDiveTimes = new float[frogs.Length];
        for (int i = 0; i < frogs.Length; i++)
        {
            GameObject model = AddImportedModel("Grenouille", transform);
            if (model == null) continue;
            model.name = "Grenouille de la mare " + (i + 1);
            model.transform.localScale = Vector3.one * 0.17f;
            frogs[i] = model.transform;
            model.SetActive(false);
            frogDiveTimes[i] = -100f;
        }
        pondAudio = new GameObject("Voix de la mare").AddComponent<AudioSource>();
        pondAudio.transform.SetParent(transform, false);
        pondAudio.transform.position = PondCenter;
        pondAudio.playOnAwake = false;
        pondAudio.spatialBlend = 1f;
        pondAudio.dopplerLevel = 0f;
        pondAudio.rolloffMode = AudioRolloffMode.Linear;
        pondAudio.minDistance = 2f;
        pondAudio.maxDistance = 12f;
    }

    private bool AnimalIsApproached(Vector3 position)
    {
        return rubine != null && (rubine.transform.position - position).sqrMagnitude < 2.3f ||
            wolf != null && wolf.gameObject.activeInHierarchy &&
            (wolf.transform.position - position).sqrMagnitude < 2.3f;
    }

    private void UpdatePondWildlife()
    {
        if (ducks == null) return;
        if (pondWasNight != nightStarted)
        {
            pondWasNight = nightStarted;
            pondAudio.Stop();
            nextPondCallAt = Time.time + 1.5f;
            for (int i = 0; i < frogDiveTimes.Length; i++) frogDiveTimes[i] = -100f;
        }
        bool fleeing = ducks[0] != null && AnimalIsApproached(ducks[0].position);
        duckTravel += Time.deltaTime * (fleeing ? 0.55f : 0.17f);
        for (int i = 0; i < ducks.Length; i++)
        {
            if (ducks[i] == null) continue;
            ducks[i].gameObject.SetActive(!nightStarted);
            float angle = duckTravel - i * 0.27f;
            Vector3 position = PondCenter + new Vector3(Mathf.Cos(angle) * PondRadiusX * 0.62f,
                0.03f + Mathf.Sin(Time.time * 2.4f + i) * 0.012f, Mathf.Sin(angle) * PondRadiusZ * 0.62f);
            // Submerge the feet while the ducks swim.
            ducks[i].position = position - Vector3.up * (i == 0 ? 0.05f : 0.025f);
            ducks[i].forward = new Vector3(-Mathf.Sin(angle) * 1.7f, 0f, Mathf.Cos(angle) * 1.2f);
        }
        for (int i = 0; i < frogs.Length; i++)
        {
            if (frogs[i] == null) continue;
            Vector3 rest = PondEdge(i == 0 ? 2.5f : -0.75f, 1.03f) + Vector3.up * 0.09f;
            float sinceDive = Time.time - frogDiveTimes[i];
            if (nightStarted && sinceDive > 8f && AnimalIsApproached(rest))
            {
                frogDiveTimes[i] = Time.time;
                sinceDive = 0f;
            }
            bool visible = sinceDive < 0.5f || sinceDive > 8f;
            frogs[i].gameObject.SetActive(nightStarted && visible);
            float leap = Mathf.Clamp01(sinceDive / 0.5f);
            frogs[i].position = sinceDive < 0.5f
                ? Vector3.Lerp(rest, PondCenter + (rest - PondCenter) * 0.7f, leap) +
                    Vector3.up * (Mathf.Sin(leap * Mathf.PI) * 0.27f - leap * 0.13f)
                : rest;
            frogs[i].forward = Vector3.ProjectOnPlane(PondCenter - rest, Vector3.up);
        }
        if (rubine == null || RoundEnded || Time.time < nextPondCallAt || pondAudio.isPlaying) return;
        AudioClip sound = RecordedSound(nightStarted ? "Grenouille" : "Canards");
        if (sound == null) return;
        pondAudio.PlayOneShot(sound, nightStarted ? 0.5f : 0.65f);
        nextPondCallAt = Time.time + sound.length + Random.Range(4f, 9f);
    }
}
