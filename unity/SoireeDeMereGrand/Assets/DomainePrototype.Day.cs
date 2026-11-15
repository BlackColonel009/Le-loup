using UnityEngine;

public sealed partial class DomainePrototype
{
    private static readonly Vector3 LanternSpot = new Vector3(3.6f, 0f, -4.3f);
    private const float NightSeconds = 150f;
    private const float DawnWarningSeconds = 5f;
    private const float RepairSeconds = 3f;
    private const int BronzeReward = 3;
    private GameObject brokenLantern;
    private GameObject litLantern;
    private GameObject wolfDayVisual;
    private bool nightStarted;
    private bool lanternRepaired;
    private int bronze;
    private int dayNumber;
    private float repairUntil;
    private float nightEndsAt;

    private CharacterController ControlledCharacter => playingWolf && wolf != null ? wolf : rubine;
    private GameObject DayPlayerVisual => playingWolf ? wolfDayVisual : rubineVisual;
    private bool IsNearLantern =>
        (ControlledCharacter.transform.position - LanternSpot).sqrMagnitude <= 1.8f * 1.8f;
    private bool NightExpired => nightStarted && Time.time >= nightEndsAt;

    private void CreateLanternTask()
    {
        GameObject fixture = PlaceScenery("Lanterne", LanternSpot, 2.5f);
        if (fixture == null)
        {
            Box("Pied de la lanterne", LanternSpot + Vector3.up * 0.5f,
                new Vector3(0.14f, 1f, 0.14f), Wood, false);
            Box("Cadre de la lanterne", LanternSpot + Vector3.up * 1.09f,
                new Vector3(0.42f, 0.45f, 0.42f), Wood, false);
        }
        Vector3 glass = LanternSpot + Vector3.up * (fixture != null ? 2f : 1.09f);
        brokenLantern = Shape("Vitre éteinte", PrimitiveType.Cube, glass,
            new Vector3(0.45f, 0.31f, 0.45f), new Color(0.44f, 0.41f, 0.34f), false);
        litLantern = Shape("Vitre réparée", PrimitiveType.Cube, glass,
            new Vector3(0.45f, 0.31f, 0.45f), AlphaGold, false);
        if (fixture != null)
        {
            brokenLantern.GetComponent<Renderer>().enabled = false;
            litLantern.GetComponent<Renderer>().enabled = false;
        }
        Light glow = litLantern.AddComponent<Light>();
        glow.type = LightType.Point;
        glow.color = AlphaGold;
        glow.range = 3f;
        glow.intensity = 1.4f;
        litLantern.SetActive(false);
    }

    private void BeginDay()
    {
        nightStarted = false;
        if (playingWolf) SetRubineCrouching(false);
        lanternRepaired = false;
        ResetRepairAndDance();
        sun.color = Color.white;
        sun.intensity = 1.1f;
        if (pondWaterMaterial != null) pondWaterMaterial.SetFloat("_Daylight", 1f);
        brokenLantern.SetActive(true);
        litLantern.SetActive(false);
        SetNightAppearance(false);
        repairWoodPile.SetActive(false);
    }

    private void UpdateDay()
    {
        if (UpdateGardenRide()) return;
        if (Input.GetKeyDown(KeyCode.N))
        {
            BeginNight();
            return;
        }

        if (playingWolf)
            MoveOnDomaine(ControlledCharacter,
                Vector3.ClampMagnitude(ReadMoveDirection(), 1f) * 4.5f * Time.deltaTime);
        else
            MoveControlledRubine();
        if (Input.GetKeyDown(KeyCode.F)) ChopNearbyTree();
        if (Input.GetKeyDown(KeyCode.E)) InteractDuringDay();
        if (repairUntil > 0f)
        {
            if (!IsNearLantern)
                repairUntil = 0f;
            else if (Time.time >= repairUntil)
                CompleteLanternRepair();
        }
    }

    private void InteractDuringDay()
    {
        if (heldFurniture != null) ReleaseFurniture();
        if (CollectForestWood()) return;
        if (CanGatherRepairWood)
        {
            repairWood++;
            repairWoodPile.SetActive(false);
            ShowNotice("Bois ramassé pour réparer la porte de nuit", 1.6f);
        }
        else if (!TryUseGardenDoor() && !TryUseMainDoor() && !StartGardenRide())
        {
            StartLanternRepair();
        }
    }

    private void StartLanternRepair()
    {
        if (nightStarted || lanternRepaired || repairUntil > 0f || !IsNearLantern) return;
        repairUntil = Time.time + RepairSeconds;
    }

    private void CompleteLanternRepair()
    {
        repairUntil = 0f;
        lanternRepaired = true;
        brokenLantern.SetActive(false);
        litLantern.SetActive(true);
        bronze += BronzeReward;
        StartAutoEmote(EmoteCharacter.Rubine, DayPlayerVisual.transform);
    }

    private void RequestDawn()
    {
        nightEndsAt = Mathf.Min(nightEndsAt, Time.time + DawnWarningSeconds);
    }

    private void FinishNightWhenReady()
    {
        if (WolfInFridge)
        {
            UpdateFridgeEscape();
            return;
        }
        if (staffProjectile != null || staffReleaseAt > 0f)
        {
            UpdateStaffProjectile();
            return;
        }

        if (hidden) ToggleHide();
        ExtinguishWolfFire(false);
        emoteMenuOpen = false;
        pelerineUntil = 0f;
        invisibleUntil = 0f;
        alphaUntil = 0f;
        wolfFrozenUntil = 0f;
        Destroy(iceBlock);
        iceBlock = null;
        trapEffectUntil = 0f;
        StopWolfSlide();
        wolfWantsCamouflage = false;
        wolfEnteringBrokenDoor = false;
        investigatedHideout = null;
        pursuing = false;
        noticeUntil = 0f;
        biteNoticeUntil = 0f;
        rubineVisual.SetActive(true);
        pelerineVisual.SetActive(false);
        hoodGlow.SetActive(false);
        SetWolfCamouflage(false);
        dayNumber++;
        BeginDay();
    }

    private void SetNightAppearance(bool isNight)
    {
        if (wolf == null) return;
        wolfVisual.SetActive(isNight);
        wolfDayVisual.SetActive(!isNight);
        if (alphaBoost != null) alphaBoost.SetActive(isNight);
        if (shawl != null) shawl.SetActive(isNight);
        if (hoodBoost != null) hoodBoost.SetActive(isNight);
        if (doorFireMarker != null) doorFireMarker.SetActive(isNight);
        if (insideDoorFireMarker != null) insideDoorFireMarker.SetActive(isNight);
    }

    private string NightTimeLabel()
    {
        int seconds = Mathf.CeilToInt(Mathf.Max(0f, nightEndsAt - Time.time));
        if (seconds == 0) return "L’aube se lève";
        if (seconds <= DawnWarningSeconds) return $"Aube dans {seconds} s";
        return $"{seconds / 60}:{seconds % 60:00}";
    }

    private void DrawDawnControl()
    {
        if (GUI.Button(new Rect(16f, Screen.height - 209f, 148f, 34f), "Passer au jour [N]"))
            RequestDawn();
    }

    private void ResetRepairAndDance()
    {
        repairUntil = 0f;
        ResetCelebration();
    }

    private string DayStatus()
    {
        if (rubineDrowned || wolfDrowned) return DrowningResult();
        if (IsInPond(ControlledCharacter.transform.position)) return PondBreathStatus();
        if (GardenRideActive)
            return gardenRide == GardenRide.Swing ? "Rubine se balance" : "Rubine fait du toboggan";
        if (Time.time < noticeUntil) return combatNotice;
        if (lanternRepaired) return $"Lanterne réparée · +{BronzeReward} bronze";
        if (repairUntil > 0f) return "Rubine répare la lanterne…";
        return "Défis du jour · Réparer la lanterne · Récolter du bois avec la hache";
    }

    private void DrawDayControls()
    {
        if (GardenRideActive) return;
        ForestResource nearbyTree = NearbyStandingTree();
        if (nearbyTree != null && ActionButton(2,
            $"Couper l’arbre · {nearbyTree.Hits}/{TreeHitsToFell} [F]")) ChopNearbyTree();
        if (repairUntil > 0f)
        {
            float progress = Mathf.Clamp01(1f - (repairUntil - Time.time) / RepairSeconds);
            float width = Mathf.Min(Screen.width - 24f, 260f);
            GUI.Box(new Rect(12f, 77f, width, 11f), GUIContent.none);
            Color previous = GUI.color;
            GUI.color = AlphaGold;
            GUI.DrawTexture(new Rect(14f, 79f, (width - 4f) * progress, 7f), Texture2D.whiteTexture);
            GUI.color = previous;
        }
        else if (!lanternRepaired && IsNearLantern && ActionButton(1, "Réparer [E]"))
        {
            InteractDuringDay();
        }
        else if (NearbyWoodPile() != null || CanGatherRepairWood || CanUseGardenDoor ||
            CanUseMainDoor || NearbyGardenRide != GardenRide.None)
        {
            string action = NearbyWoodPile() != null || CanGatherRepairWood ? "Ramasser le bois [E]"
                : CanUseGardenDoor ? GardenDoorLabel()
                : CanUseMainDoor ? MainDoorLabel() : GardenRideLabel();
            if (ActionButton(1, action)) InteractDuringDay();
        }
        if (ActionButton(0, "Commencer la nuit [N]")) BeginNight();
    }
}
