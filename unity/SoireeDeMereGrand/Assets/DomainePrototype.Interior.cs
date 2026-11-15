using UnityEngine;

public sealed partial class DomainePrototype
{
    private const float InteriorOffset = 58f;
    private const float HouseThresholdZ = 5.25f;

    private static Vector3 InteriorPoint(Vector3 point) => point + Vector3.right * InteriorOffset;
    private static bool IsInHouse(Vector3 position) => position.x > InteriorOffset - 20f;
    private static Vector3 HouseLocal(Vector3 position) =>
        IsInHouse(position) ? position - Vector3.right * InteriorOffset : position;

    private bool TryHouseTransfer(CharacterController character, Vector3 previous)
    {
        if (DoorClosed) return false;
        bool inside = IsInHouse(previous);
        Vector3 start = HouseLocal(previous);
        Vector3 current = HouseLocal(character.transform.position);
        if (Mathf.Abs(current.x - DoorFireSpot.x) > 1f) return false;
        bool crossesThreshold = inside
            ? start.z > HouseThresholdZ && current.z <= HouseThresholdZ
            : start.z < HouseThresholdZ && current.z >= HouseThresholdZ;
        if (!crossesThreshold) return false;

        Vector3 arrival = new Vector3(current.x, 0f, inside ? 4.05f : 5.73f);
        if (!inside) arrival = InteriorPoint(arrival);
        if (character == rubine && !playingWolf && nightStarted && pursuing)
            wolfDoorInterestUntil = Time.time + 10f;

        CharacterController other = character == rubine ? wolf : rubine;
        if (other != null && other.enabled && (other.transform.position - arrival).sqrMagnitude < 0.49f)
            arrival.z += inside ? -0.65f : 0.65f;
        Vector3 threshold = new Vector3(current.x, 0f, HouseThresholdZ);
        if (!inside) threshold = InteriorPoint(threshold);
        if (!PortalPassageIsClear(character, threshold, arrival))
        {
            character.transform.position = previous;
            return true;
        }
        character.enabled = false;
        character.transform.position = arrival;
        character.enabled = true;
        if (playingWolf && character == rubine && !inside)
            rubineHouseRefugeUntil = Time.time + 4f;
        return true;
    }

    private static bool PortalPassageIsClear(CharacterController character, Vector3 threshold, Vector3 arrival)
    {
        Vector3 center = threshold + character.center;
        Vector3 axis = Vector3.up * (character.height * 0.5f - character.radius);
        float radius = character.radius - 0.04f;
        Vector3 travel = arrival - threshold;
        return !Physics.CheckCapsule(center - axis, center + axis, radius,
                Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) &&
            !Physics.CapsuleCast(center - axis, center + axis, radius, travel.normalized,
                travel.magnitude, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
    }

    private bool FollowRubineIntoHouse()
    {
        Vector3 position = wolf.transform.position;
        if (DoorClosed || IsInHouse(position) || !IsInHouse(rubine.transform.position) ||
            Time.time >= wolfDoorInterestUntil)
            return false;
        Vector3 direction = DoorFireSpot + Vector3.forward * 0.8f - position;
        direction.y = 0f;
        MoveWolf(Vector3.ClampMagnitude(direction, 3.3f * WolfTrapSpeed * Time.deltaTime));
        return true;
    }

    private static Vector3 HouseExitTarget(Vector3 position)
    {
        Vector3 local = HouseLocal(position);
        if (local.y < -0.28f || IsOnCellarRamp(local)) return CellarExitTarget(local);
        if (local.y > .35f || IsOnAtticRamp(local))
        {
            float stairX=(EastStairLeft+EastStairRight)/2;
            if(IsOnAtticRamp(local)) return InteriorPoint(new Vector3(stairX,0,EastStairStart-.6f));
            return InteriorPoint(new Vector3(stairX,AtticFloorY,EastStairEnd));
        }
        // Les grandes ouvertures rejoignent l’allée centrale.
        if (local.z > 10.6f && Mathf.Abs(local.x + 8f) > 0.6f)
            return InteriorPoint(new Vector3(-8f, local.y, local.z));
        return InteriorPoint(new Vector3(-8f, 0f, 4.6f));
    }

    private string CurrentAreaName()
    {
        Vector3 position = ControlledCharacter.transform.position;
        if (IsInPond(position)) return "Mare";
        if (!IsInHouse(position))
        {
            if (position.x < -11.8f && position.z > -11f && position.z < 7f) return "Jardin";
            if (position.x > 19f && position.z < 2f) return "Zone de collecte";
            if (position.x > 2f && position.x < 14f && position.z > -9f && position.z < 3f) return "Verger";
            return "Clairière";
        }
        Vector3 local = HouseLocal(position);
        if (local.y < -0.45f) return "Sous-sol";
        if (local.y > 1.6f) return "Grenier";
        if (local.z > 28f) return "Salle du conseil";
        if (IsOnCellarRamp(local) || IsOnAtticRamp(local)) return "Escalier";
        if (local.z < 10.2f && local.x>=-11 && local.x<=-5) return "Hall";
        if (local.z >= 14f && local.x < -11f) return "Grange";
        if (local.x < -11f) return "Cuisine";
        if (local.x > -5f && local.z<14f) return "Salon";
        return "Couloir";
    }

    private static bool AddHouseModel(string name, Transform parent, Vector3 position)
    {
        GameObject model = Resources.Load<GameObject>("Maison/" + name);
        if (model == null) return false;
        GameObject instance = Instantiate(model, parent, false);
        instance.name = "Blender · " + name;
        instance.transform.localPosition = position;
        return true;
    }

    private void CreateHouseFacade(Color wall, bool hasFacade)
    {
        foreach (float x in new[] { -10.3f, -5.7f })
            Box("Maison · façade", new Vector3(x, 1.5f, 5f),
                new Vector3(2.4f, 3f, 0.3f), wall).GetComponent<Renderer>().enabled = !hasFacade;
        if (!hasFacade)
            Box("Maison · linteau", new Vector3(-8f, 2.65f, 5f),
                new Vector3(2.2f, 0.7f, 0.3f), wall, false);
    }

    private void CreateInteriorLayout(Color wall) => CreateRebuiltInterior();

    private GameObject HouseBox(string name, Vector3 position, Vector3 scale, Color color, bool solid = true)
    {
        GameObject result = Box(name, InteriorPoint(position), scale, color, solid);
        if ((name.StartsWith("Mur ") || name == "Passage du hall") &&
            Resources.Load<GameObject>("GameArt/MurInterieur") != null)
            DressHouseWall(result, scale);
        return result;
    }

}


