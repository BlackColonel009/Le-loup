using UnityEngine;

public sealed partial class DomainePrototype
{
    private bool playingWolf;
    private bool wolfWantsCamouflage;
    private float rubineHideUntil;
    private float rubineNextHideAt;
    private float rubineHouseRefugeUntil;

    private string RoleLabel() => playingWolf ? "Jouer le Loup" : "Jouer Rubine";

    private void DrawRoleSelection()
    {
        var button = new Rect(Screen.width - 192f, Screen.height - 54f, 176f, 36f);
        if (GUI.Button(button, "Rôle : " + RoleLabel())) playingWolf = !playingWolf;
    }

    private Vector3 ChooseRubineSpawn(int wolfDestination)
    {
        Vector3 wolfSpawn = spawnPoints[wolfDestination];
        Vector3 farthest = wolfSpawn;
        foreach (Vector3 spawn in spawnPoints)
        {
            if ((spawn - wolfSpawn).sqrMagnitude > (farthest - wolfSpawn).sqrMagnitude)
                farthest = spawn;
        }
        return farthest;
    }

    private void StartWolfRound(int destination)
    {
        wolfWantsCamouflage = false;
        rubineHideUntil = 0f;
        rubineNextHideAt = 0f;
        rubineHouseRefugeUntil = 0f;
        BeginNight();
        wolf.enabled = false;
        wolf.transform.position = spawnPoints[destination];
        wolf.enabled = true;
        wolf.gameObject.AddComponent<AudioListener>();
        SetFridgeTrap();
        SetDoorFire();
    }

    private void UpdateWolfRound()
    {
        UpdatePelerine();
        UpdateStaffProjectile();
        if (Input.GetKeyDown(KeyCode.V)) ActivatePurchasedAlpha();
        if (RoundEnded || !ApplyWolfHazards()) return;
        if (MoveSlippingWolf())
        {
            UpdateRubineBot();
            return;
        }

        if (Input.GetKeyDown(KeyCode.C)) ToggleWolfCamouflage();
        if (WolfTrapSpeed > 0f)
        {
            Vector3 direction = Vector3.ClampMagnitude(ReadMoveDirection(), 1f);
            MoveWolf(direction * (4.5f * WolfTrapSpeed * Time.deltaTime));
        }
        if (!WolfCanCamouflage()) wolfWantsCamouflage = false;
        UpdateWolfCamouflage(wolfWantsCamouflage);
        if (Input.GetKeyDown(KeyCode.F)) TryWolfAttack();
        if (!RoundEnded) UpdateRubineBot();
    }

    private void ToggleWolfCamouflage()
    {
        if (WolfSlipping) return;
        if (wolfWantsCamouflage)
        {
            wolfWantsCamouflage = false;
            SetWolfCamouflage(false);
        }
        else if (WolfCanCamouflage() && WolfTrapSpeed > 0f)
        {
            wolfWantsCamouflage = true;
            SetWolfCamouflage(true);
        }
        else
        {
            ShowNotice("Camouflage · rejoins les hautes herbes ou l’ombre", 1.4f);
        }
    }

    private void TryWolfAttack()
    {
        if (RoundEnded || WolfInFridge || WolfSlipping ||
            Time.time < wolfFrozenUntil || WolfTrapSpeed == 0f)
            return;
        if (Time.time < nextBiteAt) return;

        wolfWantsCamouflage = false;
        SetWolfCamouflage(false);
        if (ClawMainDoor()) return;
        if (WolfCanSeeRubine(BiteRange))
        {
            Vector3 direction = Vector3.ProjectOnPlane(
                rubine.transform.position - wolf.transform.position, Vector3.up);
            if (direction.sqrMagnitude > 0.001f) wolf.transform.forward = direction;
            BiteRubine();
        }
        else if (!ClawNearbyHideout() && !AttackNearbyTrap())
        {
            ShowNotice("Approche-toi de Rubine pour mordre", 0.9f);
        }
    }

    private void UpdateRubineBot()
    {
        if (hidden)
        {
            if (Time.time >= rubineHideUntil)
            {
                ToggleHide();
                rubineNextHideAt = Time.time + 5f;
            }
            return;
        }
        if (TryBotGrassCover()) return;

        Vector3 position = rubine.transform.position;
        if (IsInPond(position) && rubineBreath <= PondEscapeThreshold)
        {
            MoveBotRubine(PondExitDirection(position), 3.4f);
            return;
        }
        Vector3 fromWolf = position - wolf.transform.position;
        fromWolf.y = 0f;
        bool seesWolf = CanSeeWolf(wolfCamouflaged ? 2.4f : 7f);
        if (CanTakeShawl)
        {
            Destroy(shawl);
            shawl = null;
            hasShawl = true;
        }
        if (!IsPelerine && hasShawl && seesWolf && fromWolf.sqrMagnitude <= 3.5f * 3.5f)
            TransformIntoPelerine();

        if (IsPelerine)
        {
            if (CanSeeWolf(1.8f))
            {
                Strike();
                return;
            }
            if (seesWolf && Time.time >= nextStaffAt) LaunchStaff();
            Vector3 target = IsInHouse(position) && !IsInHouse(wolf.transform.position)
                ? HouseExitTarget(position) : wolf.transform.position;
            MoveBotRubine(target - position, 3.3f);
            return;
        }

        if (seesWolf && Time.time >= rubineNextHideAt &&
            (FindIndoorHideout() != null || (position - BushExit).sqrMagnitude <= 2.8f))
        {
            ToggleHide();
            rubineHideUntil = Time.time + 3.5f;
            return;
        }

        if (IsInHouse(position))
        {
            if (seesWolf || Time.time < rubineHouseRefugeUntil)
            {
                Vector3 target = IndoorRefugeTarget(position);
                MoveBotRubine(target - position, 3.25f);
            }
            else
            {
                if (DoorClosed && NearMainDoor(rubine, 1.55f)) OpenMainDoorForBot();
                MoveBotRubine(HouseExitTarget(position) - position, 2.2f);
            }
            return;
        }
        if (seesWolf && position.z > 0.8f && position.z < DoorFireSpot.z &&
            Mathf.Abs(position.x - DoorFireSpot.x) < 1.65f && fromWolf.z > 0.4f)
        {
            if (DoorClosed && NearMainDoor(rubine, 1.55f)) OpenMainDoorForBot();
            MoveBotRubine(DoorFireSpot + Vector3.forward * 0.8f - position, 3.25f);
            return;
        }

        if (seesWolf)
        {
            Vector3 direction = Time.time < rubineNextHideAt
                ? fromWolf.normalized * 3f : BushExit - position;
            MoveBotRubine(direction, 3.25f);
        }
        else if (shawl != null)
        {
            MoveBotRubine(ShawlSpot - position, 2.65f);
        }
        else
        {
            MoveBotRubine(BushExit + Vector3.back * 2f - position, 2.2f);
        }
    }

    private void MoveBotRubine(Vector3 direction, float speed)
    {
        direction.y = 0f;
        MoveOnDomaine(rubine, Vector3.ClampMagnitude(direction, speed * Time.deltaTime));
    }

    private void OpenMainDoorForBot()
    {
        doorOpen = true;
        UpdateDoorAppearance();
    }

    private Vector3 IndoorRefugeTarget(Vector3 position)
    {
        Vector3 target = InteriorPoint(new Vector3(-8f, 0f, 11.1f));
        float nearest = float.PositiveInfinity;
        foreach (IndoorHideout hideout in indoorHideouts)
        {
            float distance = (hideout.Exit - position).sqrMagnitude;
            if (hideout.Hits >= HideoutHitsToBreak || distance >= nearest) continue;
            nearest = distance;
            target = hideout.Exit;
        }
        return target;
    }

    private void DrawWolfControls()
    {
        int cooldown = Mathf.CeilToInt(Mathf.Max(0f, nextBiteAt - Time.time));
        IndoorHideout hideout = FindWolfClawTarget();
        string attack = DoorClosed && NearMainDoor(wolf, DoorClawRange)
            ? $"Griffer la porte · {doorHits}/{DoorHitsToBreak} [F]"
            : hideout != null && !WolfCanSeeRubine(BiteRange)
                ? $"Griffer {hideout.Name} · {hideout.Hits}/{HideoutHitsToBreak} [F]"
            : cooldown > 0 ? $"Attaque · {cooldown} s" : "Attaque [F]";
        if (ActionButton(0, attack))
            TryWolfAttack();
        if ((WolfCanCamouflage() || wolfWantsCamouflage) &&
            ActionButton(1, wolfCamouflaged ? "Sortir du camouflage [C]" : "Camouflage [C]"))
        {
            ToggleWolfCamouflage();
        }
        if (purchasedAlphaBoosts > 0 && !IsAlpha &&
            ActionButton(2, $"Boost Alpha · {purchasedAlphaBoosts} [V]"))
        {
            ActivatePurchasedAlpha();
        }
    }

    private string WolfPlayerStatus() => wolfCamouflaged
        ? "Loup camouflé · C pour redevenir visible"
        : "Joueur : Loup · F pour mordre";
}
