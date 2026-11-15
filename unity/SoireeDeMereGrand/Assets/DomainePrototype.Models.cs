using System.Collections.Generic;
using UnityEngine;

public sealed partial class DomainePrototype
{
    private ModelMotion rubineMotion;
    private ModelMotion grandmaMotion;
    private ModelMotion wolfMotion;
    private ModelMotion alphaMotion;
    private ModelMotion wolfDayMotion;
    private GameObject normalWolfModel;
    private GameObject alphaWolfModel;
    private GameObject flattenedWolfModel;
    private Transform grandmaHand;
    private Vector3 previousRubinePosition;
    private Vector3 previousWolfPosition;
    private GameObject wolfCorpse;
    private float staffReleaseAt;
    private float nextRecordedHowlAt;
    private readonly Dictionary<string, AudioClip> recordedSounds = new();

    private static GameObject AddImportedModel(string name, Transform parent)
    {
        GameObject prefab = Resources.Load<GameObject>("GameArt/" + name);
        return prefab == null ? null : Instantiate(prefab, parent, false);
    }

    private static bool ReplaceProp(string name, GameObject primitive, float yaw = 0f)
    {
        GameObject model = AddImportedModel(name, primitive.transform);
        if (model == null) return false;
        Vector3 size = model.GetComponent<ImportedModel>().Size;
        Bounds envelope = primitive.GetComponent<MeshFilter>().sharedMesh.bounds;
        model.transform.localScale = new Vector3(envelope.size.x / size.x,
            envelope.size.y / size.y, envelope.size.z / size.z);
        model.transform.localPosition = new Vector3(envelope.center.x, envelope.min.y, envelope.center.z);
        model.transform.localRotation = Quaternion.Euler(0f, yaw, 0f);
        primitive.GetComponent<Renderer>().enabled = false;
        return true;
    }

    private void UpgradeRubineModels()
    {
        GameObject model = AddImportedModel("Rubine", rubineVisual.transform);
        if (model != null)
        {
            foreach (Transform child in rubineVisual.transform)
                if (child.name == "Cape" || child.name == "Capuche" || child.name == "Visage")
                    child.gameObject.SetActive(false);
            rubineMotion = model.GetComponent<ModelMotion>();
            rubineContacts = new HumanoidContactPose(model.transform);
            foreach (Transform bone in model.GetComponentsInChildren<Transform>(true))
                if (bone.name.EndsWith("RightHand")) rubineHand = bone;
        }
        model = AddImportedModel("MereGrand", pelerineVisual.transform);
        if (model == null) return;
        foreach (Transform child in pelerineVisual.transform)
            if (child.name == "Robe" || child.name == "Visage" || child.name == "Chignon")
                child.gameObject.SetActive(false);
        grandmaMotion = model.GetComponent<ModelMotion>();
        grandmaContacts = new HumanoidContactPose(model.transform);
        foreach (Transform bone in model.GetComponentsInChildren<Transform>(true))
            if (bone.name.EndsWith("RightHand")) grandmaHand = bone;
        grandmaLeftHand = grandmaContacts.Bone("LeftHand");
        CreateGrandmaHammer();
        GameObject cane = AddImportedModel("Canne", heldStaff);
        if (cane != null)
        {
            heldCaneModel=cane;heldCaneGrip=WeaponGrip(cane);
            foreach (Renderer part in heldStaff.GetComponentsInChildren<Renderer>(true))
                if (!part.transform.IsChildOf(cane.transform)) part.enabled = false;
            cane.transform.localScale = Vector3.one * StaffModelHeight;
            cane.transform.localPosition = Vector3.zero;
        }
        previousRubinePosition = rubine.transform.position;
    }

    private void UpgradeWolfModels()
    {
        normalWolfModel = AddImportedModel("Loup", wolfVisual.transform);
        alphaWolfModel = AddImportedModel("LoupAlpha", wolfVisual.transform);
        if (normalWolfModel == null) return;
        foreach (Renderer part in wolfVisual.GetComponentsInChildren<Renderer>(true))
            if (!part.transform.IsChildOf(normalWolfModel.transform) &&
                (alphaWolfModel == null || !part.transform.IsChildOf(alphaWolfModel.transform)) &&
                part.gameObject != alphaMark)
                part.enabled = false;
        wolfMotion = normalWolfModel.GetComponent<ModelMotion>();
        if (alphaWolfModel != null)
        {
            alphaMotion = alphaWolfModel.GetComponent<ModelMotion>();
            alphaWolfModel.SetActive(false);
        }
        flattenedWolfModel = AddImportedModel("LoupAplati", wolfVisual.transform);
        if (flattenedWolfModel != null) flattenedWolfModel.SetActive(false);
        previousWolfPosition = wolf.transform.position;
    }

    private void PlayWolfAction(string name)
    {
        if (name == "Morsure" || name == "Coup de griffe")
        {
            wolfRevealedUntil = Time.time + 0.8f;
            if (wolfRenderers != null) SetWolfCamouflage(false);
        }
        if (alphaWolfModel != null)
        {
            normalWolfModel.SetActive(!IsAlpha);
            alphaWolfModel.SetActive(IsAlpha);
        }
        ModelMotion active = IsAlpha && alphaMotion != null ? alphaMotion : wolfMotion;
        if (active != null) active.PlayAction(name);
    }

    private void CreateWolfCorpse()
    {
        if (wolfMotion == null) return;
        bool flat = wolfImpactActive && wolfImpactStep == 4 && flattenedWolfModel != null;
        GameObject source = flat ? flattenedWolfModel : IsAlpha && alphaWolfModel != null ? alphaWolfModel : normalWolfModel;
        if (wolfCorpse != null) Destroy(wolfCorpse);
        wolfCorpse = Instantiate(source, transform);
        wolfCorpse.transform.SetPositionAndRotation(wolf.transform.position, wolf.transform.rotation);
        wolfCorpse.SetActive(true);
        if (!flat) wolfCorpse.GetComponent<ModelMotion>().PlayAction("Chute");
    }

    private AudioClip RecordedSound(string name, AudioClip fallback = null)
    {
        if (!recordedSounds.TryGetValue(name, out AudioClip sound))
        {
            sound = Resources.Load<AudioClip>("Sounds/" + name);
            recordedSounds.Add(name, sound);
        }
        return sound != null ? sound : fallback;
    }

    private void PlayRecordedSound(string name, Vector3 position, float volume = 0.65f)
    {
        AudioClip sound = RecordedSound(name);
        if (sound != null) AudioSource.PlayClipAtPoint(sound, position, volume);
    }

    private void UpdateImportedModels()
    {
        UpdatePondWildlife();
        if (rubine == null) return;
        float delta = Mathf.Max(Time.deltaTime, 0.001f);
        bool pulling = heldFurniture != null && Vector3.Dot(rubine.transform.position - previousRubinePosition,
            heldFurniture.Body.bounds.center - rubine.transform.position) < -.0001f;
        float speed = Mathf.Min(5f, Vector3.Distance(previousRubinePosition, rubine.transform.position) / delta);
        previousRubinePosition = rubine.transform.position;
        bool paused = RoundEnded || hidden || WolfInFridge;
        if (rubineMotion != null) rubineMotion.Locomotion(speed, false, paused,
            rubineCrouching || Time.time < breathUntil, pulling);
        if (grandmaMotion != null) grandmaMotion.Locomotion(speed, false, paused);
        Transform caneHand = grandmaLeftHand != null ? grandmaLeftHand : grandmaHand;
        if (caneHand != null && heldStaff != null && pelerineVisual.activeInHierarchy)
            heldStaff.position = caneHand.position;
        if (fridgeFurnitureRoot != null)
        {
            HingedModel doors = fridgeFurnitureRoot.GetComponentInChildren<HingedModel>();
            if (doors != null) doors.SetOpen(hiddenInFridge || WolfInFridge);
        }
        if (indoorHideouts != null)
            foreach (IndoorHideout hideout in indoorHideouts)
            {
                HingedModel doors = hideout.Intact.GetComponentInChildren<HingedModel>();
                if (doors != null) doors.SetOpen(occupiedIndoorHideout == hideout && hidden);
            }
        if (wolf == null) return;
        speed = Mathf.Min(5f, Vector3.Distance(previousWolfPosition, wolf.transform.position) / delta);
        previousWolfPosition = wolf.transform.position;
        if (alphaWolfModel != null)
        {
            bool flat = flattenedWolfModel != null && wolfImpactActive && wolfImpactStep == 4 &&
                WolfFlattening.IsFlat(Time.time - wolfImpactStarted);
            normalWolfModel.SetActive(!IsAlpha && !flat);
            alphaWolfModel.SetActive(IsAlpha && !flat);
        }
        bool wolfPaused = RoundEnded || WolfInFridge || Time.time < wolfFrozenUntil;
        if (wolfMotion != null) wolfMotion.Locomotion(speed, true, wolfPaused);
        if (alphaMotion != null) alphaMotion.Locomotion(speed, true, wolfPaused);
        if (wolfDayMotion != null) wolfDayMotion.Locomotion(speed, false, wolfPaused);
    }
}
