using System.Collections.Generic;
using UnityEngine;

public sealed partial class DomainePrototype
{
    private sealed class MovableFurniture
    {
        public readonly Transform Root;
        public readonly Collider Body;
        public readonly Vector3 Home;
        public readonly float Effort;

        public MovableFurniture(Transform root, Collider body, float effort)
        {
            Root = root;
            Body = body;
            Home = root.position;
            Effort = effort;
        }
    }

    private const float SweatThreshold = 0.10f;
    private const float FurnitureSpeed = 1.7f;
    private readonly List<MovableFurniture> furniture = new();
    private readonly RaycastHit[] furnitureHits = new RaycastHit[24];
    private GameObject fridgeFurnitureRoot;
    private GameObject rubineSweat;
    private AudioClip rubineBreathClip;
    private MovableFurniture heldFurniture;
    private float stamina = 1f;
    private float breathUntil;

    private GameObject HouseFurniture(string label, Vector3 position, Vector3 scale, Color color, float effort)
    {
        GameObject body = Shape(label, PrimitiveType.Cube, InteriorPoint(position), scale, color, true);
        if (label.StartsWith("Table")) ReplaceProp("Table", body);
        if (label.StartsWith("Chaise")) ReplaceProp("Chaise", body);
        if (label == "Plan de travail") ReplaceProp("Buffet", body, 180f);
        if (label == "Fauteuil") ReplaceProp("Fauteuil", body, 180f);
        if (label == "Bibliothèque") ReplaceProp("Bibliotheque", body, 180f);
        if (label == "Coffre") ReplaceProp("Coffre", body);
        furniture.Add(new MovableFurniture(body.transform, body.GetComponent<Collider>(), effort));
        return body;
    }

    private void GroupMovableHideout(string label, Vector3 center, GameObject intact,
        GameObject broken, float effort)
    {
        Transform root = new GameObject(label).transform;
        root.SetParent(transform, false);
        root.position = center;
        intact.transform.SetParent(root, true);
        broken.transform.SetParent(root, true);
        furniture.Add(new MovableFurniture(root, intact.GetComponent<Collider>(), effort));
    }

    private void CreateMovableFridge()
    {
        fridgeFurnitureRoot = new GameObject("Frigo");
        Transform root = fridgeFurnitureRoot.transform;
        root.SetParent(transform, false);
        root.position = FridgeHome;
        GameObject body = Shape("Corps", PrimitiveType.Cube, Vector3.up * 0.9f,
            new Vector3(0.95f, 1.8f, 0.86f), Steel, true, root);
        bool importedFridge = ReplaceProp("Frigo", body, 180f);
        if (!importedFridge && AddHouseModel("Frigo", root, Vector3.zero))
            body.GetComponent<Renderer>().enabled = false;
        else if (!importedFridge)
        {
            Shape("Porte", PrimitiveType.Cube, new Vector3(0f, 0.9f, -0.45f),
                new Vector3(0.91f, 1.73f, 0.07f), new Color(0.62f, 0.86f, 0.88f), false, root);
            Shape("Poignée", PrimitiveType.Cube, new Vector3(0.28f, 0.99f, -0.52f),
                new Vector3(0.07f, 0.3f, 0.08f), Wood, false, root);
        }
        furniture.Add(new MovableFurniture(root, body.GetComponent<Collider>(), 0.26f));
    }

    private bool IsFurnitureAvailable(MovableFurniture item) =>
        item.Body.enabled && item.Body.gameObject.activeInHierarchy &&
        (item.Root != fridgeFurnitureRoot.transform || !WolfInFridge);

    private MovableFurniture NearbyFurniture()
    {
        if (playingWolf || hidden || IsPelerine || GardenRideActive || RoundEnded ||
            !IsInHouse(rubine.transform.position))
            return null;
        Vector3 hand = rubine.transform.position + Vector3.up * 0.68f;
        float bestDistance = 0.92f * 0.92f;
        MovableFurniture closest = null;
        foreach (MovableFurniture item in furniture)
        {
            if (!IsFurnitureAvailable(item)) continue;
            float distance = (item.Body.ClosestPoint(hand) - hand).sqrMagnitude;
            if (distance >= bestDistance) continue;
            bestDistance = distance;
            closest = item;
        }
        return closest;
    }

    private void ToggleFurnitureGrip()
    {
        if (heldFurniture != null)
        {
            ReleaseFurniture();
            return;
        }
        MovableFurniture nearby = NearbyFurniture();
        if (nearby == null || stamina <= SweatThreshold) return;
        heldFurniture = nearby;
        ResetCelebration();
    }

    private void MoveControlledRubine()
    {
        if(IsPelerine && (StaffThrowActive || Time.time<nextStrikeAt)){MoveOnDomaine(rubine,Vector3.zero);return;}
        if (Input.GetKeyDown(KeyCode.R)) ToggleFurnitureGrip();
        Vector3 direction = Vector3.ClampMagnitude(ReadMoveDirection(), 1f);
        if (heldFurniture == null)
        {
            MoveOnDomaine(rubine, direction * (4.5f * Time.deltaTime));
            return;
        }
        if (direction.sqrMagnitude < 0.001f) return;

        MovableFurniture item = heldFurniture;
        Vector3 movement = direction * (FurnitureSpeed * Time.deltaTime);
        if (!CanMoveFurniture(item, movement)) return;

        Vector3 start = rubine.transform.position;
        Vector3 furnitureStart = item.Root.position;
        item.Root.position = furnitureStart + movement;
        Physics.SyncTransforms();
        MoveOnDomaine(rubine, movement);
        Vector3 actual = rubine.transform.position - start;
        actual.y = 0f;
        item.Root.position = furnitureStart + actual;
        Physics.SyncTransforms();
        stamina = Mathf.Max(0f, stamina - item.Effort * actual.magnitude / FurnitureSpeed);
        if (stamina <= 0f) ReleaseFurniture(exhausted: true);
    }

    private bool CanMoveFurniture(MovableFurniture item, Vector3 movement)
    {
        Bounds bounds = item.Body.bounds;
        Vector3 destination = HouseLocal(bounds.center + movement);
        Vector3 rubineDestination = HouseLocal(rubine.transform.position + movement);
        if (rubineDestination.z <= HouseThresholdZ + 0.12f ||
            destination.z - bounds.extents.z < HouseThresholdZ ||
            destination.z + bounds.extents.z > 40.8f ||
            destination.x - bounds.extents.x < HouseLeft+.15f ||
            destination.x + bounds.extents.x > HouseRight-.15f)
            return false;

        // Le coffre reste sur le plancher du grenier.
        if (bounds.min.y > 1.7f &&
            (destination.z - bounds.extents.z < HouseFront+.15f ||
             destination.z + bounds.extents.z > HouseBack-.15f ||
             destination.x - bounds.extents.x < HouseLeft+.15f || destination.x + bounds.extents.x > HouseRight-.15f))
            return false;
        if (bounds.min.y > -0.3f && bounds.min.y < 0.35f &&
            WouldCoverCellarOpening(destination, bounds.extents))
            return false;

        Vector3 halfSize = bounds.extents - Vector3.one * 0.025f;
        int hitCount = Physics.BoxCastNonAlloc(bounds.center, halfSize, movement.normalized,
            furnitureHits, Quaternion.identity, movement.magnitude + 0.026f,
            Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
        for (int i = 0; i < hitCount; i++)
        {
            Collider collider = furnitureHits[i].collider;
            if (collider != rubine && !collider.transform.IsChildOf(item.Root) &&
                collider.transform != item.Root)
                return false;
        }
        return true;
    }

    private void CreateRubineSweat()
    {
        rubineSweat = new GameObject("Gouttes de sueur");
        rubineSweat.transform.SetParent(rubineVisual.transform, false);
        foreach (float side in new[] { -1f, 1f })
        {
            Shape("Goutte", PrimitiveType.Sphere, new Vector3(side * 0.39f, 1.2f, 0.12f),
                new Vector3(0.09f, 0.15f, 0.09f), EnchantedBlue, false, rubineSweat.transform);
        }
        rubineSweat.SetActive(false);
    }

    private void UpdateRubineStamina()
    {
        if (heldFurniture != null && (RoundEnded || !IsFurnitureAvailable(heldFurniture)))
            ReleaseFurniture();
        if (heldFurniture == null) stamina = Mathf.MoveTowards(stamina, 1f, Time.deltaTime * 0.24f);
        bool sweating = heldFurniture != null && stamina <= SweatThreshold;
        if (rubineSweat.activeSelf != sweating) rubineSweat.SetActive(sweating);
        if (sweating) rubineSweat.transform.localPosition = Vector3.down * Mathf.Repeat(Time.time * 0.4f, 0.16f);

        if (breathUntil <= 0f) return;
        if (Time.time >= breathUntil)
        {
            breathUntil = 0f;
            rubineVisual.transform.localScale = Vector3.one;
            return;
        }
        float breath = Mathf.Sin((breathUntil - Time.time) * Mathf.PI * 2f);
        rubineVisual.transform.localScale = new Vector3(1f + breath * 0.04f, 1f, 1f + breath * 0.04f);
    }

    private void ReleaseFurniture(bool exhausted = false)
    {
        heldFurniture = null;
        if (!exhausted) return;
        breathUntil = Time.time + 1.25f;
        ShowNotice("Rubine lâche le meuble et reprend son souffle", 1.6f);
        if (rubineBreathClip == null) rubineBreathClip = CreateBreathCue();
        AudioSource.PlayClipAtPoint(rubineBreathClip, rubine.transform.position, 0.75f);
    }

    private static AudioClip CreateBreathCue()
    {
        const int sampleRate = 22050;
        var samples = new float[23000];
        var random = new System.Random(43);
        float air = 0f;
        for (int i = 0; i < samples.Length; i++)
        {
            float noise = (float)random.NextDouble() * 2f - 1f;
            air = Mathf.Lerp(air, noise, 0.16f);
            float envelope = Mathf.Pow(Mathf.Sin(i * Mathf.PI * 2f / samples.Length), 2f);
            samples[i] = air * envelope * 0.46f;
        }
        AudioClip clip = AudioClip.Create("Rubine reprend son souffle", samples.Length, 1, sampleRate, false);
        clip.SetData(samples, 0);
        return clip;
    }

    private void DrawFurnitureControls()
    {
        if (playingWolf || hidden || IsPelerine || !IsInHouse(rubine.transform.position)) return;
        const float width = 168f;
        float x = Screen.width - width - 12f;
        GUI.Box(new Rect(x, 136f, width, 27f), $"Endurance · {Mathf.CeilToInt(stamina * 100f)} %");
        Color previous = GUI.color;
        GUI.color = stamina <= SweatThreshold ? Red : EnchantedBlue;
        GUI.DrawTexture(new Rect(x + 3f, 159f, (width - 6f) * stamina, 4f), Texture2D.whiteTexture);
        GUI.color = previous;

        MovableFurniture item = heldFurniture ?? NearbyFurniture();
        if (item == null) return;
        string label = heldFurniture != null ? "Lâcher [R]" : $"Déplacer · {item.Root.name} [R]";
        if (GUI.Button(new Rect(x, 168f, width, 34f), label)) ToggleFurnitureGrip();
    }

    private void ResetRubineStamina()
    {
        heldFurniture = null;
        stamina = 1f;
        breathUntil = 0f;
    }

    private void ResetFurniturePositions()
    {
        heldFurniture = null;
        foreach (MovableFurniture item in furniture) item.Root.position = item.Home;
    }
}
