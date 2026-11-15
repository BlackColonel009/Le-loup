using UnityEngine;

public sealed partial class DomainePrototype
{
    private enum GardenRide { None, Swing, Slide }

    private Vector3 gardenDoorOutside = new Vector3(-15.5f, 0f, 10f);
    private Vector3 GardenDoorOutside => gardenDoorOutside;
    private Vector3 GardenDoorInside => InteriorPoint(rubine != null && HouseLocal(rubine.transform.position).z>28f
        ? new Vector3(-15.2f,0f,35f) : new Vector3(-19.2f,0f,12f));
    private static readonly Vector3 SwingTop = new Vector3(-21f, 2.14f, 2.2f);
    private static readonly Vector3 SwingExit = new Vector3(-21f, 0f, 0.8f);
    private static readonly Vector3 SlideTop = new Vector3(-14f, 1.42f, 1f);
    private static readonly Vector3 SlideBottom = new Vector3(-14f, 0.1f, -1.8f);
    private static readonly Vector3 SlideExit = new Vector3(-14f, 0f, -2.1f);
    private static readonly Vector3 SlideLadder = new Vector3(-14f, 0f, 1.4f);
    private const float SwingDuration = 4.5f;
    private const float SlideDuration = 2.2f;
    private Transform swingPivot;
    private GardenRide gardenRide;
    private float gardenRideStartedAt;
    private Vector3 gardenRideStart;

    private bool GardenRideActive => gardenRide != GardenRide.None;
    private bool CanUseGardenDoor => !playingWolf && !hidden && !GardenRideActive &&
        NearHouseProp(rubine.transform.position,
            IsInHouse(rubine.transform.position) ? GardenDoorInside : GardenDoorOutside, 1.08f);

    private GardenRide NearbyGardenRide
    {
        get
        {
            if (nightStarted || playingWolf || hidden || GardenRideActive) return GardenRide.None;
            Vector3 position = rubine.transform.position;
            if (NearHouseProp(position, SwingExit, 1.15f)) return GardenRide.Swing;
            if (NearHouseProp(position, SlideLadder, 0.83f) ||
                NearHouseProp(position, SlideExit, 1.35f))
                return GardenRide.Slide;
            return GardenRide.None;
        }
    }

    private void CreateGardenDoor()
    {
        PlaceScenery("PorteMaison", GardenDoorOutside + Vector3.right * 0.70f, 2.2f, 270f);
        PlaceScenery("PorteMaison", InteriorPoint(new Vector3(-20f, 0f, 12f)), 2.2f, 90f);
    }

    private string GardenDoorLabel() => IsInHouse(rubine.transform.position)
        ? "Sortir au jardin [E]" : "Entrer dans la maison [E]";

    private bool TryUseGardenDoor()
    {
        if (!CanUseGardenDoor) return false;
        bool inside = IsInHouse(rubine.transform.position);
        PlayRecordedSound("PorteGrincement", inside ? GardenDoorInside : GardenDoorOutside);
        Vector3 arrival = inside ? GardenDoorOutside : GardenDoorInside;
        if (wolf != null && wolf.enabled &&
            (wolf.transform.position - arrival).sqrMagnitude < 0.49f)
        {
            ShowNotice("Le passage vers le jardin est occupé", 1.3f);
            return true;
        }
        repairUntil = 0f;
        rubine.enabled = false;
        rubine.transform.position = arrival;
        rubine.transform.forward = inside ? Vector3.left : Vector3.right;
        rubine.enabled = true;
        ShowNotice(inside ? "Rubine rejoint le jardin" : "Rubine rentre par le jardin", 1.2f);
        return true;
    }

    private void CreateGardenRides()
    {
        swingPivot = new GameObject("Balançoire · assise mobile").transform;
        swingPivot.SetParent(transform, false);
        swingPivot.localPosition = SwingTop;
        GameObject seat = AddImportedModel("BalancoireAssise", swingPivot);
        if (seat != null)
        {
            Vector3 size = seat.GetComponent<ImportedModel>().Size;
            seat.transform.localScale = new Vector3(0.85f / size.x, 1.57f / size.y, 0.55f / size.z);
            seat.transform.localPosition = Vector3.down * 1.57f;
        }
        else
        {
            foreach (float x in new[] { -0.265f, 0.265f })
                Shape("Corde", PrimitiveType.Cube, new Vector3(x, -0.79f, 0f),
                    new Vector3(0.04f, 1.52f, 0.04f), Sand, false, swingPivot);
            Shape("Siège", PrimitiveType.Cube, new Vector3(0f, -1.53f, 0f),
                new Vector3(0.68f, 0.11f, 0.39f), Wood, false, swingPivot);
        }

    }

    private string GardenRideLabel() => NearbyGardenRide == GardenRide.Swing
        ? "Faire de la balançoire [E]" : "Faire du toboggan [E]";

    private bool StartGardenRide()
    {
        GardenRide choice = NearbyGardenRide;
        if (choice == GardenRide.None) return false;
        ResetCelebration();
        repairUntil = 0f;
        gardenRide = choice;
        gardenRideStartedAt = Time.time;
        gardenRideStart = rubine.transform.position;
        rubine.transform.forward = choice == GardenRide.Slide
            ? Vector3.ProjectOnPlane(SlideBottom - SlideTop, Vector3.up).normalized : Vector3.forward;
        rubine.enabled = false;
        UpdateGardenRide();
        return true;
    }

    private bool UpdateGardenRide()
    {
        if (!GardenRideActive) return false;
        float duration = gardenRide == GardenRide.Swing ? SwingDuration : SlideDuration;
        float progress = Mathf.Clamp01((Time.time - gardenRideStartedAt) / duration);
        if (progress >= 1f)
        {
            rubine.transform.position = gardenRide == GardenRide.Swing ? SwingExit : SlideExit;
            rubineVisual.transform.localRotation = Quaternion.identity;
            swingPivot.localRotation = Quaternion.identity;
            rubine.enabled = true;
            gardenRide = GardenRide.None;
            return true;
        }
        if (gardenRide == GardenRide.Swing)
        {
            float angle = Mathf.Sin(progress * Mathf.PI * 8f) * Mathf.Sin(progress * Mathf.PI) * 31f;
            swingPivot.localRotation = Quaternion.Euler(angle, 0f, 0f);
            rubine.transform.position = swingPivot.TransformPoint(new Vector3(0f, -1.53f, 0f));
            rubineVisual.transform.localRotation = Quaternion.Euler(angle * 0.65f - 15f, 0f, 0f);
        }
        else if (progress < 0.45f)
        {
            float climb = progress / 0.45f;
            Vector3 path = climb < 0.45f
                ? Vector3.Lerp(gardenRideStart, SlideLadder, climb / 0.45f)
                : Vector3.Lerp(SlideLadder, SlideTop, (climb - 0.45f) / 0.55f);
            rubine.transform.position = path;
        }
        else
        {
            float descent = (progress - 0.45f) / 0.55f;
            rubine.transform.position = Vector3.Lerp(SlideTop, SlideBottom, descent * descent);
            rubineVisual.transform.localRotation = Quaternion.Euler(-23f, 0f, 0f);
        }
        return true;
    }
}
