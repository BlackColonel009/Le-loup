using UnityEngine;

public sealed partial class DomainePrototype
{
    private sealed class IndoorHideout
    {
        public readonly string Name;
        public readonly string Action;
        private readonly Vector3 startCenter;
        private readonly Vector3 startExit;
        private readonly Vector3 intactStart;
        public readonly GameObject Intact;
        public readonly GameObject Broken;
        public int Hits;
        private Vector3 Offset => Intact.transform.position - intactStart;
        public Vector3 Center => startCenter + Offset;
        public Vector3 Exit => startExit + Offset;

        public IndoorHideout(string name, string action, Vector3 center, Vector3 exit,
            GameObject intact, GameObject broken)
        {
            Name = name;
            Action = action;
            startCenter = center;
            startExit = exit;
            intactStart = intact.transform.position;
            Intact = intact;
            Broken = broken;
        }
    }

    private const int HideoutHitsToBreak = 5;
    private const float HideoutClawRange = 1.44f;
    private IndoorHideout[] indoorHideouts;
    private IndoorHideout occupiedIndoorHideout;
    private IndoorHideout investigatedHideout;
    private float hideoutInvestigationUntil;
    private float nextHideoutClawAt;

    private void CreateIndoorHideouts()
    {
        var curtain = InteriorPoint(new Vector3(-7.8f, 0f, 9.62f));
        var closet = InteriorPoint(new Vector3(-5.13f, 0f, 7.04f));
        var wardrobe = InteriorPoint(new Vector3(-10.82f, 0f, 9.25f));
        Vector3 table = new Vector3(TableHome.x, 0f, TableHome.z);
        indoorHideouts = new[]
        {
            BuildHideout("rideau", "Derrière le rideau", curtain, InteriorPoint(new Vector3(-7.8f, 0f, 8.65f)),
                new Vector3(1.15f, 1.65f, 0.15f), Red, false),
            BuildHideout("placard", "Dans le placard", closet, InteriorPoint(new Vector3(-6.12f, 0f, 7.04f)),
                new Vector3(0.8f, 1.35f, 0.8f), Sand, true),
            BuildHideout("armoire", "Dans l’armoire", wardrobe, InteriorPoint(new Vector3(-10.92f, 0f, 8.56f)),
                new Vector3(0.83f, 1.88f, 0.72f), Wood, true),
            CreateTableHideout(table),
            BuildHideout("armoire du sous-sol", "Dans l’armoire du sous-sol",
                InteriorPoint(new Vector3(-13.7f, CellarFloorY, 15.5f)),
                InteriorPoint(new Vector3(-12.58f, CellarFloorY, 15.5f)),
                new Vector3(0.82f, 1.62f, 0.78f), Wood, true)
        };
    }

    private IndoorHideout CreateTableHideout(Vector3 table)
    {
        GroupMovableHideout("Table", table, intactTable, brokenTable, 0.17f);
        return new IndoorHideout("table", "Sous la table", table,
            InteriorPoint(new Vector3(-8.48f, 0f, 8.1f)), intactTable, brokenTable);
    }

    private IndoorHideout BuildHideout(string name, string action, Vector3 center, Vector3 exit,
        Vector3 size, Color color, bool solid)
    {
        GameObject intact = Shape(name, PrimitiveType.Cube, center + Vector3.up * (size.y * 0.5f),
            size, color, solid);
        if (name.Contains("armoire")) ReplaceProp("Armoire", intact, 180f);
        var broken = new GameObject("Cachette détruite · " + name);
        broken.transform.SetParent(transform, false);
        broken.transform.localPosition = center;
        for (int i = -1; i <= 1; i++)
        {
            GameObject piece = Shape("Débris", PrimitiveType.Cube,
                new Vector3(i * 0.24f, 0.07f, i * 0.15f), new Vector3(0.22f, 0.12f, 0.65f),
                color, false, broken.transform);
            piece.transform.localRotation = Quaternion.Euler(0f, i * 34f, 0f);
        }
        broken.SetActive(false);
        if (solid) GroupMovableHideout(name, center, intact, broken, 0.24f);
        return new IndoorHideout(name, action, center, exit, intact, broken);
    }

    private IndoorHideout FindIndoorHideout()
    {
        Vector3 position = rubine.transform.position;
        IndoorHideout nearest = FindHideoutNear(position, 1.02f, useExit: true);
        if (nearest != null && CanHideInFridge &&
            (position - FridgeExit).sqrMagnitude < (position - nearest.Exit).sqrMagnitude)
            return null;
        return nearest;
    }

    private IndoorHideout FindWolfClawTarget() =>
        FindHideoutNear(wolf.transform.position, HideoutClawRange, useExit: false);

    private IndoorHideout FindHideoutNear(Vector3 position, float range, bool useExit)
    {
        if (!IsInHouse(position)) return null;
        IndoorHideout nearest = null;
        float distance = range * range;
        foreach (IndoorHideout hideout in indoorHideouts)
        {
            if (hideout.Hits >= HideoutHitsToBreak) continue;
            Vector3 point = useExit ? hideout.Exit : hideout.Center;
            Vector3 offset = position - point;
            if (Mathf.Abs(offset.y) > 0.65f) continue;
            offset.y = 0f;
            float candidate = offset.sqrMagnitude;
            if (candidate > distance) continue;
            nearest = hideout;
            distance = candidate;
        }
        return nearest;
    }

    private string HideActionLabel()
    {
        IndoorHideout hideout = FindIndoorHideout();
        if (hideout != null) return hideout.Action + " [E]";
        return CanHideInFridge ? "Entrer dans le frigo [E]" : "Se cacher [E]";
    }

    private Vector3 IndoorHideoutExit(IndoorHideout hideout)
    {
        if ((wolf.transform.position - hideout.Exit).sqrMagnitude > 0.49f) return hideout.Exit;
        Vector3 alternate = hideout.Exit + Vector3.back * 0.73f;
        return Physics.CheckSphere(alternate + Vector3.up * 0.62f, 0.34f,
            Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)
            ? hideout.Exit : alternate;
    }

    private bool ClawNearbyHideout()
    {
        IndoorHideout target = FindWolfClawTarget();
        if (target == null) return false;
        ClawIndoorHideout(target);
        return true;
    }

    private void ClawIndoorHideout(IndoorHideout target)
    {
        if (Time.time < nextHideoutClawAt) return;
        nextHideoutClawAt = Time.time + DoorClawInterval;
        PlayWolfAction("Coup de griffe");
        target.Hits++;
        AudioSource.PlayClipAtPoint(RecordedSound(target.Hits >= HideoutHitsToBreak ? "BoisBrise" : "BoisImpact", houseImpactClip),
            target.Center + Vector3.up * 0.55f, 0.7f);
        if (target.Hits < HideoutHitsToBreak)
        {
            ShowNotice($"{target.Name} · {target.Hits}/{HideoutHitsToBreak} coups", 1.3f);
            return;
        }

        target.Intact.SetActive(false);
        target.Broken.SetActive(true);
        if (occupiedIndoorHideout == target)
        {
            ToggleHide();
            ShowNotice("Cachette détruite · Rubine doit sortir", 1.5f);
        }
        else
        {
            ShowNotice($"{target.Name} détruit", 1.3f);
        }
        if (investigatedHideout == target) investigatedHideout = null;
    }

    private bool InvestigateIndoorHideout()
    {
        if (investigatedHideout == null) return false;
        if (Time.time >= hideoutInvestigationUntil)
        {
            investigatedHideout = null;
            return false;
        }
        if (IsInHouse(wolf.transform.position) &&
            Mathf.Abs(wolf.transform.position.y - investigatedHideout.Center.y) <= 0.65f &&
            NearHouseProp(wolf.transform.position, investigatedHideout.Center, HideoutClawRange))
        {
            ClawIndoorHideout(investigatedHideout);
            return true;
        }

        Vector3 position = wolf.transform.position;
        Vector3 target = IsInHouse(position) ? investigatedHideout.Exit
            : DoorFireSpot + Vector3.forward * 0.8f;
        Vector3 direction = target - position;
        direction.y = 0f;
        MoveWolf(Vector3.ClampMagnitude(direction, 3.3f * WolfTrapSpeed * Time.deltaTime));
        return true;
    }

    private void RememberIndoorHideout(IndoorHideout hideout)
    {
        investigatedHideout = hideout;
        hideoutInvestigationUntil = Time.time + 10f;
    }

    private void ResetIndoorHideouts()
    {
        occupiedIndoorHideout = null;
        investigatedHideout = null;
        nextHideoutClawAt = 0f;
        foreach (IndoorHideout hideout in indoorHideouts)
        {
            hideout.Hits = 0;
            hideout.Intact.SetActive(true);
            hideout.Broken.SetActive(false);
        }
    }
}
