using UnityEngine;

public sealed partial class DomainePrototype
{
    private static readonly Vector3 RepairWoodSpot = new Vector3(-5.1f, 0.21f, 2.3f);
    private const int DoorHitsToBreak = 5;
    private const float DoorClawRange = 1.4f;
    private const float DoorClawInterval = 0.6f;
    private GameObject doorPivot;
    private Collider doorCollider;
    private GameObject doorDebris;
    private GameObject insideDoorPivot;
    private Collider insideDoorCollider;
    private GameObject insideDoorDebris;
    private GameObject repairWoodPile;
    private bool doorOpen;
    private int doorHits;
    private int repairWood;
    private float nextDoorClawAt;
    private float wolfDoorInterestUntil;
    private bool wolfEnteringBrokenDoor;

    private bool DoorBroken => doorHits >= DoorHitsToBreak;
    private bool DoorClosed => !DoorBroken && !doorOpen;
    private bool CanUseMainDoor => !playingWolf && !hidden &&
        (!IsPelerine || !DoorBroken) && NearMainDoor(rubine, 1.55f);
    private bool CanGatherRepairWood => !playingWolf && repairWoodPile.activeSelf &&
        (rubine.transform.position - RepairWoodSpot).sqrMagnitude <= 1.05f * 1.05f;

    private void CreateMainDoor()
    {
        doorPivot = new GameObject("Porte principale");
        doorPivot.transform.SetParent(transform, false);
        doorPivot.transform.localPosition = DoorFireSpot + Vector3.left * 1.1f;
        doorCollider = Shape("Battant", PrimitiveType.Cube, new Vector3(1.1f, 1.1f, 0f),
            new Vector3(2.2f, 2.2f, 0.22f), Wood, true, doorPivot.transform).GetComponent<Collider>();
        bool importedDoor = ReplaceProp("PorteMaison", doorCollider.gameObject, 180f);
        if (!importedDoor && AddHouseModel("Porte", doorPivot.transform, Vector3.zero))
            doorCollider.GetComponent<Renderer>().enabled = false;
        else if (!importedDoor)
            Shape("Poignée", PrimitiveType.Sphere, new Vector3(1.91f, 1.03f, -0.14f),
                Vector3.one * 0.13f, Sand, false, doorPivot.transform);

        doorDebris = new GameObject("Débris de la porte");
        doorDebris.transform.SetParent(transform, false);
        doorDebris.transform.localPosition = DoorFireSpot;
        for (int i = 0; i < 3; i++)
        {
            GameObject plank = Shape("Planche", PrimitiveType.Cube,
                new Vector3((i - 1) * 0.5f, 0.08f, (i - 1) * 0.27f),
                new Vector3(0.27f, 0.15f, 0.71f), Wood, false, doorDebris.transform);
            plank.transform.localRotation = Quaternion.Euler(0f, 24f + i * 39f, 0f);
        }

        repairWoodPile = new GameObject("Bois à ramasser");
        repairWoodPile.transform.SetParent(transform, false);
        repairWoodPile.transform.localPosition = RepairWoodSpot;
        for (int i = 0; i < 3; i++)
        {
            GameObject plank = Shape("Bois de réparation", PrimitiveType.Cube,
                Vector3.up * (i * 0.11f - 0.13f), new Vector3(0.82f, 0.12f, 0.22f),
                Sand, false, repairWoodPile.transform);
            plank.transform.localRotation = Quaternion.Euler(0f, 18f + i * 25f, 0f);
        }
        repairWoodPile.SetActive(false);
        insideDoorPivot = Instantiate(doorPivot, transform, false);
        insideDoorPivot.name = "Porte principale · côté hall";
        insideDoorPivot.transform.localPosition = InteriorPoint(doorPivot.transform.localPosition);
        insideDoorCollider = insideDoorPivot.GetComponentInChildren<Collider>();
        insideDoorDebris = Instantiate(doorDebris, transform, false);
        insideDoorDebris.transform.localPosition = InteriorPoint(doorDebris.transform.localPosition);
        ResetMainDoor();
    }

    private static bool NearMainDoor(CharacterController character, float range)
    {
        Vector3 offset = HouseLocal(character.transform.position) - DoorFireSpot;
        offset.y = 0f;
        return offset.sqrMagnitude <= range * range;
    }

    private static bool OccupiesDoorway(CharacterController character)
    {
        if (character == null || !character.enabled) return false;
        Vector3 offset = HouseLocal(character.transform.position) - DoorFireSpot;
        return Mathf.Abs(offset.x) < 1.43f && Mathf.Abs(offset.z) < 0.46f;
    }

    private string MainDoorLabel() => DoorBroken ? "Réparer la porte [E]"
        : doorOpen ? "Fermer la porte [E]" : "Ouvrir la porte [E]";

    private bool TryUseMainDoor()
    {
        if (!CanUseMainDoor) return false;
        if (DoorBroken || doorOpen)
        {
            if (OccupiesDoorway(rubine) || OccupiesDoorway(wolf))
            {
                ShowNotice("Dégage le passage avant de fermer la porte", 1.4f);
                return true;
            }
        }

        if (DoorBroken)
        {
            if (nightStarted && repairWood == 0)
            {
                ShowNotice("Il faut du bois récolté de jour pour réparer", 1.6f);
                return true;
            }
            if (nightStarted) repairWood--;
            doorHits = 0;
            doorOpen = false;
            ShowNotice("Rubine a réparé la porte", 1.4f);
        }
        else
        {
            doorOpen = !doorOpen;
            PlayRecordedSound("PorteGrincement", IsInHouse(rubine.transform.position)
                ? InteriorPoint(DoorFireSpot) : DoorFireSpot);
        }

        if (DoorClosed && nightStarted && NearMainDoor(wolf, DetectionRange))
            wolfDoorInterestUntil = Time.time + 10f;
        UpdateDoorAppearance();
        return true;
    }

    private bool ClawMainDoor()
    {
        if (!DoorClosed || !NearMainDoor(wolf, DoorClawRange)) return false;
        if (Time.time < nextDoorClawAt) return true;
        doorHits++;
        PlayWolfAction("Coup de griffe");
        nextDoorClawAt = Time.time + DoorClawInterval;
        Vector3 impact = IsInHouse(wolf.transform.position) ? InteriorPoint(DoorFireSpot) : DoorFireSpot;
        AudioSource.PlayClipAtPoint(RecordedSound(DoorBroken ? "BoisBrise" : "BoisImpact", houseImpactClip),
            impact + Vector3.up, 0.65f);
        ShowNotice(DoorBroken ? "Le Loup a cassé la porte"
            : $"Porte · {doorHits}/{DoorHitsToBreak} coups de griffes", 1.3f);
        UpdateDoorAppearance();
        return true;
    }

    private bool TryBreachMainDoor()
    {
        if (!DoorClosed) return false;
        Vector3 position = wolf.transform.position;
        bool wolfInside = IsInHouse(position);
        if (Time.time >= wolfDoorInterestUntil && (!wolfInside || !NearMainDoor(wolf, DoorClawRange)))
            return false;
        if (ClawMainDoor())
        {
            wolfEnteringBrokenDoor = DoorBroken && !wolfInside;
            return true;
        }

        Vector3 target = DoorFireSpot + (wolfInside ? Vector3.forward : Vector3.back) * 0.8f;
        if (wolfInside) target = InteriorPoint(target);
        Vector3 direction = target - position;
        direction.y = 0f;
        MoveWolf(Vector3.ClampMagnitude(direction, 3.3f * WolfTrapSpeed * Time.deltaTime));
        return true;
    }

    private bool ContinueThroughBrokenDoor()
    {
        if (!wolfEnteringBrokenDoor) return false;
        Vector3 position = wolf.transform.position;
        if (!DoorBroken || IsInHouse(position))
        {
            wolfEnteringBrokenDoor = false;
            return false;
        }
        Vector3 direction = DoorFireSpot + Vector3.forward * 0.8f - position;
        direction.y = 0f;
        MoveWolf(Vector3.ClampMagnitude(direction, 3.3f * WolfTrapSpeed * Time.deltaTime));
        return true;
    }

    private void UpdateDoorAppearance()
    {
        doorPivot.SetActive(!DoorBroken);
        doorCollider.enabled = DoorClosed;
        Quaternion rotation = Quaternion.Euler(0f, doorOpen ? -90f : 0f, 0f);
        doorPivot.transform.localRotation = rotation;
        doorDebris.SetActive(DoorBroken);
        insideDoorPivot.SetActive(!DoorBroken);
        insideDoorCollider.enabled = DoorClosed;
        insideDoorPivot.transform.localRotation = rotation;
        insideDoorDebris.SetActive(DoorBroken);
    }

    private void ResetMainDoor()
    {
        doorOpen = false;
        doorHits = 0;
        nextDoorClawAt = 0f;
        wolfDoorInterestUntil = 0f;
        wolfEnteringBrokenDoor = false;
        UpdateDoorAppearance();
    }

    private string RepairWoodLabel() => playingWolf ? "" : $" · Bois : {repairWood}";
}
