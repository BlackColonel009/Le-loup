using System.Collections.Generic;
using UnityEngine;

public sealed partial class DomainePrototype : MonoBehaviour
{
    private readonly string[] destinations = { "La maison", "Le verger", "La lisière" };
    private readonly Vector3[] spawnPoints =
    {
        new Vector3(-8f, 0f, 3f),
        new Vector3(7f, 0f, -9f),
        new Vector3(0f, 0f, -24f)
    };

    private static readonly Vector3 Bush = new Vector3(2f, 0f, -7f);
    private static readonly Vector3 BushExit = Bush + Vector3.back * 1.1f;
    private static Vector3 FridgeHome => InteriorPoint(new Vector3(-6.1f, 0f, 9f));
    private Vector3 Fridge => fridgeFurnitureRoot.transform.position;
    private Vector3 FridgeExit => Fridge + Vector3.back * 1.05f;
    private static readonly Vector3 ShawlSpot = new Vector3(-7f, 0.55f, 2.2f);
    private static readonly Vector3 HoodBoostSpot = new Vector3(6.6f, 0.55f, -2.1f);
    private static readonly Vector3 AlphaBoostSpot = new Vector3(-3.5f, 0.52f, 1.44f);
    private static readonly Color Grass = new Color(0.40f, 0.50f, 0.14f);
    private static readonly Color Foliage = new Color(0.12f, 0.29f, 0.19f);
    private static readonly Color Wood = new Color(0.33f, 0.21f, 0.14f);
    private static readonly Color Sand = new Color(0.63f, 0.50f, 0.32f);
    private static readonly Color Red = new Color(0.72f, 0.09f, 0.18f);
    private static readonly Vector3[] Patrol =
    {
        new Vector3(-2f, 0f, -3f),
        new Vector3(-8f, 0f, 2f),
        TallGrassSpot,
        ShadowSpot,
        new Vector3(4f, 0f, -5f)
    };
    private const int MaxHearts = 3;
    private const float DetectionRange = 8f;
    private const float BiteRange = 1.2f;
    private const float BiteInterval = 1.25f;
    private const float AlphaDuration = 20f;
    private const int WolfMaxHalfHearts = 6;
    private const int PelerineVictoryBronze = 5;
    private const float PelerineDuration = 10f;
    private const float InvisibilityDuration = 10f;
    private const float FridgeColdInterval = 5f;
    private const float StaffCooldown = 7f;
    private const float StaffRange = 9f;
    private const float StaffHitRadius = 0.12f;
    private static readonly Color Steel = new Color(0.73f, 0.83f, 0.90f);
    private static readonly Color Violet = new Color(0.40f, 0.19f, 0.47f);
    private static readonly Color EnchantedBlue = new Color(0.29f, 0.76f, 0.92f);
    private static readonly Color AlphaGold = new Color(1f, 0.49f, 0.08f);
    private readonly Dictionary<Color, Material> materials = new();
    private readonly RaycastHit[] staffHits = new RaycastHit[16];
    private Camera sceneCamera;
    private Light sun;
    private CharacterController rubine;
    private CharacterController wolf;
    private GameObject rubineVisual;
    private GameObject pelerineVisual;
    private GameObject wolfVisual;
    private GameObject shawl;
    private GameObject hoodBoost;
    private GameObject hoodGlow;
    private GameObject alphaBoost;
    private GameObject alphaMark;
    private GameObject staffProjectile;
    private Transform heldStaff;
    private bool hidden;
    private bool hiddenInFridge;
    private float nextColdDamageAt;
    private bool pursuing;
    private int patrolIndex;
    private int hearts;
    private float nextBiteAt;
    private float biteNoticeUntil;
    private int lastBiteDamage;
    private float alphaUntil;
    private int wolfHalfHearts;
    private bool pelerineWon;
    private bool hasShawl;
    private bool hasHoodBoost;
    private float pelerineUntil;
    private float invisibleUntil;
    private float nextStaffAt;
    private float nextStrikeAt;
    private float projectileUntil;
    private float noticeUntil;
    private string combatNotice;

    private bool IsPelerine => pelerineUntil > 0f && Time.time < pelerineUntil;
    private bool IsInvisible => !IsPelerine && Time.time < invisibleUntil;
    private bool IsAlpha => Time.time < alphaUntil;
    private bool RoundEnded => hearts == 0 || wolfHalfHearts == 0;
    private bool CanTakeShawl => shawl != null &&
        (rubine.transform.position - ShawlSpot).sqrMagnitude <= 2.8f;
    private bool CanTakeHoodBoost => !IsPelerine && hoodBoost != null &&
        (rubine.transform.position - HoodBoostSpot).sqrMagnitude <= 2.8f;

    private void Awake()
    {
        LoadEmoteProfile();
        CreateDomaine();
        ShowMap();
        ConsumeHomeRoute();
    }

    private void CreateDomaine()
    {
        sceneCamera = new GameObject("Caméra du Domaine").AddComponent<Camera>();
        sceneCamera.tag = "MainCamera";
        sceneCamera.clearFlags = CameraClearFlags.SolidColor;
        sceneCamera.backgroundColor = new Color(0.09f, 0.15f, 0.16f);
        sceneCamera.nearClipPlane = 0.1f;
        sceneCamera.farClipPlane = 180f;

        sun = new GameObject("Lumière").AddComponent<Light>();
        sun.type = LightType.Directional;
        sun.transform.rotation = Quaternion.Euler(45f, -35f, 0f);
        sun.intensity = 1.1f;
        sun.shadows = LightShadows.Soft;
        sun.shadowStrength = 0.65f;
        RenderSettings.ambientLight = new Color(0.54f, 0.58f, 0.43f);

        CreateFinalClearing();
    }

    private void CreateHouse()
    {
        var plaster = new Color(0.76f, 0.62f, 0.43f);
        bool finalHouse = CreateFinalHouseExterior();
        bool hasFacade = finalHouse || AddHouseModel("Facade", transform, DoorFireSpot);
        if (!finalHouse)
            Box("Maison · volume extérieur", new Vector3(-8f, 1.5f, 7.9f),
                new Vector3(7f, 3f, 4.15f), plaster).GetComponent<Renderer>().enabled = !hasFacade;
        if (!hasFacade)
            Box("Maison · toit", new Vector3(-8f, 3.18f, 7.55f),
                new Vector3(7.5f, 0.38f, 5.45f), Red, false);
        if (!finalHouse) CreateHouseFacade(plaster, hasFacade);
        CreateMainDoor();
        CreateInteriorLayout(plaster);
        CreateFinalGarden();
        CreateGardenDoor();
        CreateBreakableHouseProps();
        CreateIndoorHideouts();
        CreateMovableFridge();
        PrepareCellarVisibility();
    }

    private void ShowMap()
    {
        sceneCamera.cullingMask = ~((1 << UpperHouseLayer) | (1 << CellarLayer) | (1 << AtticLayer));
        sceneCamera.orthographic = true;
        sceneCamera.orthographicSize = Mathf.Max(32f, 40f / sceneCamera.aspect);
        sceneCamera.transform.position = new Vector3(30f, 62f, -76f);
        sceneCamera.transform.LookAt(new Vector3(0f, 0f, -1f));
    }

    private void Teleport(int destination)
    {
        if (rubine == null)
        {
            rubine = new GameObject("Rubine").AddComponent<CharacterController>();
            if (!playingWolf) rubine.gameObject.AddComponent<AudioListener>();
            rubine.height = 1.55f;
            rubine.radius = 0.32f;
            rubine.center = Vector3.up * 0.8f;
            rubineVisual = new GameObject("Silhouette de Rubine");
            rubineWaterAnchor = CreateWaterAnchor(rubine.transform);
            rubineVisual.transform.SetParent(rubineWaterAnchor, false);
            Shape("Cape", PrimitiveType.Capsule, Vector3.up * 0.48f,
                new Vector3(0.53f, 0.45f, 0.53f), Red, false, rubineVisual.transform);
            Shape("Capuche", PrimitiveType.Sphere, Vector3.up * 1.12f,
                Vector3.one * 0.68f, Red, false, rubineVisual.transform);
            Shape("Visage", PrimitiveType.Sphere, new Vector3(0f, 1.09f, 0.23f),
                new Vector3(0.41f, 0.42f, 0.31f), new Color(0.94f, 0.68f, 0.50f),
                false, rubineVisual.transform);
            hoodGlow = Shape("Signe de la capuche enchantée", PrimitiveType.Sphere,
                Vector3.up * 1.57f, Vector3.one * 0.20f, EnchantedBlue, false,
                rubineVisual.transform);
            hoodGlow.SetActive(false);
            CreateRubineSweat();
            CreatePelerineVisual();
            UpgradeRubineModels();
        }

        hidden = false;
        rubineCrouching = false;
        rubine.height = 1.55f;
        rubine.center = Vector3.up * 0.8f;
        hiddenInFridge = false;
        rubine.enabled = false;
        rubine.transform.position = playingWolf ? ChooseRubineSpawn(destination) : spawnPoints[destination];
        rubineVisual.SetActive(true);
        rubine.enabled = true;
        hearts = MaxHearts;
        ResetRubineStamina();
        ResetPondActors();
        wolfHalfHearts = WolfMaxHalfHearts;
        pelerineWon = false;
        hasShawl = false;
        hasHoodBoost = false;
        pelerineUntil = 0f;
        invisibleUntil = 0f;
        nextStaffAt = 0f;
        nextStrikeAt = 0f;
        ResetHammerCombat();
        noticeUntil = 0f;
        pursuing = false;
        patrolIndex = 1;
        nextBiteAt = 0f;
        biteNoticeUntil = 0f;
        alphaUntil = 0f;
        dayNumber = 1;
        repairWood = 0;
        BeginDay();
        if (playingWolf) StartWolfRound(destination);
        sceneCamera.orthographic = false;
        FollowControlledCharacter();
    }

    private void BeginNight()
    {
        if (nightStarted) return;
        nightStarted = true;
        nightEndsAt = Time.time + NightSeconds;
        repairWoodPile.SetActive(false);
        ResetRepairAndDance();
        sun.color = new Color(0.67f, 0.76f, 1f);
        sun.intensity = 0.8f;
        if (pondWaterMaterial != null) pondWaterMaterial.SetFloat("_Daylight", 0.55f);
        if (wolf == null) CreateNightActors();
        SetNightAppearance(true);
    }

    private void CreateNightActors()
    {
        CreateWolf();
        wolfDayVisual = Instantiate(rubineVisual, wolfWaterAnchor, false);
        wolfDayVisual.name = "Apparence de jour du Loup";
        wolfDayMotion = wolfDayVisual.GetComponentInChildren<ModelMotion>(true);
        alphaBoost = Shape("Boost Loup Alpha", PrimitiveType.Cube, AlphaBoostSpot,
            Vector3.one * 0.38f, AlphaGold, false);
        alphaBoost.transform.rotation = Quaternion.Euler(35f, 45f, 0f);
        shawl = Shape("Châle de Pèlerine", PrimitiveType.Sphere, ShawlSpot,
            new Vector3(0.65f, 0.30f, 0.65f), Violet, false);
        Shape("Socle du châle", PrimitiveType.Cylinder, new Vector3(0f, -0.42f, 0f),
            new Vector3(0.85f, 0.12f, 0.85f), Steel, false, shawl.transform);
        hoodBoost = Shape("Boost de capuche", PrimitiveType.Sphere, HoodBoostSpot,
            new Vector3(0.47f, 0.64f, 0.47f), EnchantedBlue, false);
    }

    private void CreatePelerineVisual()
    {
        pelerineVisual = new GameObject("Silhouette de Pèlerine");
        Transform body = pelerineVisual.transform;
        body.SetParent(rubineWaterAnchor, false);
        Shape("Robe", PrimitiveType.Capsule, Vector3.up * 0.5f,
            new Vector3(0.66f, 0.46f, 0.61f), Violet, false, body);
        Shape("Visage", PrimitiveType.Sphere, Vector3.up * 1.13f,
            Vector3.one * 0.53f, new Color(0.94f, 0.68f, 0.50f), false, body);
        Shape("Chignon", PrimitiveType.Sphere, new Vector3(0f, 1.41f, -0.18f),
            Vector3.one * 0.27f, Steel, false, body);
        heldStaff = new GameObject("Canne").transform;
        heldStaff.SetParent(body, false);
        heldStaff.localPosition = new Vector3(0.41f, 0.65f, 0.21f);
        Shape("Bois", PrimitiveType.Capsule, Vector3.zero, new Vector3(0.08f, 0.55f, 0.08f),
            Wood, false, heldStaff);
        Shape("Poignée", PrimitiveType.Sphere, new Vector3(0f, 0.51f, 0.06f),
            new Vector3(0.14f, 0.12f, 0.21f), Sand, false, heldStaff);
        pelerineVisual.SetActive(false);
    }

    private void CreateWolf()
    {
        wolf = new GameObject("Loup").AddComponent<CharacterController>();
        wolf.transform.position = Patrol[0];
        wolf.height = 1.1f;
        wolf.radius = 0.34f;
        wolf.center = Vector3.up * 0.57f;
        var fur = new Color(0.23f, 0.24f, 0.30f);
        var muzzle = new Color(0.44f, 0.44f, 0.51f);
        wolfVisual = new GameObject("Silhouette du Loup");
        Transform body = wolfVisual.transform;
        wolfWaterAnchor = CreateWaterAnchor(wolf.transform);
        body.SetParent(wolfWaterAnchor, false);
        alphaMark = Shape("Marque Alpha", PrimitiveType.Sphere, Vector3.up * 1.4f,
            Vector3.one * 0.27f, AlphaGold, false, body);
        alphaMark.SetActive(false);
        Shape("Corps", PrimitiveType.Sphere, new Vector3(0f, 0.58f, -0.12f),
            new Vector3(0.65f, 0.49f, 1.05f), fur, false, body);
        Shape("Tête", PrimitiveType.Sphere, new Vector3(0f, 0.72f, 0.39f),
            new Vector3(0.55f, 0.57f, 0.6f), fur, false, body);
        Shape("Museau", PrimitiveType.Sphere, new Vector3(0f, 0.61f, 0.66f),
            new Vector3(0.34f, 0.23f, 0.43f), muzzle, false, body);
        Shape("Queue", PrimitiveType.Sphere, new Vector3(0f, 0.51f, -0.68f),
            new Vector3(0.24f, 0.25f, 0.49f), fur, false, body);
        foreach (float side in new[] { -1f, 1f })
        {
            Shape("Oreille", PrimitiveType.Cube, new Vector3(0.15f * side, 1f, 0.35f),
                new Vector3(0.13f, 0.24f, 0.14f), fur, false, body);
            Shape("Œil", PrimitiveType.Sphere, new Vector3(0.13f * side, 0.77f, 0.63f),
                Vector3.one * 0.09f, new Color(1f, 0.68f, 0.15f), false, body);
            foreach (float z in new[] { -0.45f, 0.16f })
            {
                Shape("Patte", PrimitiveType.Capsule, new Vector3(0.2f * side, 0.24f, z),
                    new Vector3(0.15f, 0.24f, 0.15f), fur, false, body);
            }
        }
        UpgradeWolfModels();
        PrepareWolfAmbush();
    }

    private bool CanUseFridge
    {
        get
        {
            Vector3 position = rubine.transform.position;
            return position.z < Fridge.z &&
                (position - FridgeExit).sqrMagnitude <= 1.45f;
        }
    }

    private bool CanHideInFridge => CanUseFridge && !fridgeTrapArmed && !WolfInFridge;

    private bool CanHide => FindIndoorHideout() != null || CanHideInFridge ||
        (rubine.transform.position - BushExit).sqrMagnitude <= 2.8f;

    private void ToggleHide()
    {
        if (!hidden && !CanHide) return;
        if (!hidden)
        {
            occupiedIndoorHideout = FindIndoorHideout();
            hiddenInFridge = occupiedIndoorHideout == null && CanHideInFridge;
            if (occupiedIndoorHideout != null && !playingWolf && WolfCanSeeRubine(DetectionRange))
                RememberIndoorHideout(occupiedIndoorHideout);
        }
        hidden = !hidden;
        if (hidden)
        {
            emoteMenuOpen = false;
            ResetCelebration();
            pursuing = false;
            if (hiddenInFridge) nextColdDamageAt = Time.time + FridgeColdInterval;
        }
        rubine.enabled = false;
        Vector3 shelter = occupiedIndoorHideout != null ? occupiedIndoorHideout.Center
            : hiddenInFridge ? Fridge : Bush;
        Vector3 exit = occupiedIndoorHideout != null ? IndoorHideoutExit(occupiedIndoorHideout)
            : hiddenInFridge ? FridgeExit : BushExit;
        rubine.transform.position = hidden ? shelter : exit;
        rubineVisual.SetActive(!hidden);
        rubine.enabled = !hidden;
        if (!hidden)
        {
            hiddenInFridge = false;
            occupiedIndoorHideout = null;
        }
    }

    private void UpdateFridgeCold()
    {
        if (!hiddenInFridge || Time.time < nextColdDamageAt) return;
        hearts--;
        nextColdDamageAt = Time.time + FridgeColdInterval;
    }

    private void Interact()
    {
        if (heldFurniture != null) ReleaseFurniture();
        if (hidden)
        {
            ToggleHide();
        }
        else if (CanTakeShawl)
        {
            Destroy(shawl);
            shawl = null;
            hasShawl = true;
            ShowNotice("Châle ramassé · T pour appeler Pèlerine", 2f);
        }
        else if (CanTakeHoodBoost)
        {
            Destroy(hoodBoost);
            hoodBoost = null;
            hasHoodBoost = true;
            ShowNotice("Boost ramassé · C pour activer la capuche", 2f);
        }
        else if (TryUseGardenDoor() || TryUseMainDoor())
        {
            return;
        }
        else if (!IsPelerine)
        {
            ToggleHide();
        }
    }

    private void ActivateHoodBoost()
    {
        if (HoodBoostCount == 0 || IsInvisible || hidden || IsPelerine || RoundEnded) return;
        if (hasHoodBoost)
            hasHoodBoost = false;
        else
            purchasedHoodBoosts--;
        invisibleUntil = Time.time + InvisibilityDuration;
        pursuing = false;
        hoodGlow.SetActive(true);
    }

    private void TransformIntoPelerine()
    {
        if (!hasShawl || hidden || RoundEnded) return;
        ReleaseFurniture();
        emoteMenuOpen = false;
        ResetCelebration();
        hasShawl = false;
        pelerineUntil = Time.time + PelerineDuration;
        rubineVisual.SetActive(false);
        pelerineVisual.SetActive(true);
        ShowNotice("Sauve-moi, Pèlerine !", 1.4f);
    }

    private void UpdatePelerine()
    {
        if (pelerineUntil > 0f && !IsPelerine)
        {
            emoteMenuOpen = false;
            ResetCelebration();
            pelerineUntil = 0f;
            pelerineVisual.SetActive(false);
            rubineVisual.SetActive(true);
            ShowNotice("Rubine est de retour", 1.1f);
        }

        if (!playingWolf)
        {
            if (Input.GetKeyDown(KeyCode.T)) TransformIntoPelerine();
            if (Input.GetKeyDown(KeyCode.F)) Strike();
            if (Input.GetKeyDown(KeyCode.G)) LaunchStaff();
            if (Input.GetKeyDown(KeyCode.Y)) GrabWolfWithCane();
        }

        float swing = Mathf.Clamp01((nextStrikeAt - Time.time) / 0.42f);
        heldStaff.localRotation = Quaternion.Euler(70f * Mathf.Sin(swing * Mathf.PI), 0f, 0f);
    }

    private void Strike()
    {
        StartHammerStrike();
    }

    private void LaunchStaff()
    {
        if (!IsPelerine || RoundEnded || Time.time < nextStaffAt ||
            staffProjectile != null || staffReleaseAt > 0f || grabUntil > Time.time || hammerHitPending)
            return;
        if (!CanSeeWolf(StaffRange))
        {
            ShowNotice("Approche-toi du Loup et garde-le en vue", 1.2f);
            return;
        }

        nextStaffAt = Time.time + StaffCooldown;
        staffThrowStarted=Time.time;
        Vector3 aim=wolf.transform.position-rubine.transform.position;aim.y=0;
        if(aim.sqrMagnitude>.001f)rubine.transform.forward=aim.normalized;
        grandmaMotion?.HoldPose("Walking",0f,StaffThrowDuration);
        float duration=StaffThrowDuration;
        staffReleaseAt = Time.time + duration * (16f / 27f);
        if (duration == 0f) SpawnStaffProjectile();
        ShowNotice("Sale imposteur, mange-toi ça !", 1.3f);
    }

    private void SpawnStaffProjectile()
    {
        staffReleaseAt = 0f;
        staffReturning=false;
        projectileUntil = Time.time + 1.6f;
        staffProjectile = Shape("Lance de canne", PrimitiveType.Capsule,
            rubine.transform.position + Vector3.up * 0.7f,
            new Vector3(0.13f, 0.46f, 0.13f), Sand, false);
        GameObject model = AddImportedModel("Canne", staffProjectile.transform);
        if (model != null)
        {
            staffProjectile.transform.localScale = Vector3.one;
            model.transform.localScale = Vector3.one * StaffModelHeight;
            model.transform.localPosition = Vector3.zero;
            staffProjectile.GetComponent<Renderer>().enabled = false;
        }
        staffLaunchOrigin=heldCaneGrip!=null?heldCaneGrip.position:WeaponHandPoint(false);
        staffProjectile.transform.position=staffLaunchOrigin;
        Vector3 direction=wolf.transform.position+Vector3.up*.62f-staffProjectile.transform.position;
        staffProjectile.transform.rotation=Quaternion.FromToRotation(Vector3.up,direction.normalized);
        if(model!=null)
            AlignWeapon(model,WeaponGrip(model),staffLaunchOrigin,staffProjectile.transform.rotation);
        FireAtlasEffect.Create("VortexCanne", staffProjectile.transform,
            staffProjectile.transform.position, 1.6f, 3, true);
        ComicWord.Show("FIOUUU",staffProjectile.transform.position+Vector3.up*.35f,AlphaGold);
        heldStaff.gameObject.SetActive(false);
    }

    private void UpdateStaffProjectile()
    {
        if (staffReleaseAt > 0f)
        {
            if (!IsPelerine || RoundEnded)
                staffReleaseAt = 0f;
            else if (Time.time >= staffReleaseAt)
                SpawnStaffProjectile();
        }
        if (staffProjectile == null) return;
        if(UpdateReturningStaff())return;
        Vector3 origin = staffProjectile.transform.position;
        Vector3 target = wolf.transform.position + Vector3.up * 0.62f;

        if (Time.time >= projectileUntil)
        {
            ReturnStaff();
            ShowNotice("La canne revient sans toucher le Loup", 1.2f);
            return;
        }

        Vector3 offset = target - origin;
        Vector3 direction = offset.normalized;
        float distance = Mathf.Min(13f * Time.deltaTime, offset.magnitude);
        Vector3 nearestOnWolf = wolf.ClosestPoint(origin);
        // Un balayage ne détecte pas les volumes qu’il chevauche déjà au départ.
        if ((nearestOnWolf - origin).sqrMagnitude <= StaffHitRadius * StaffHitRadius)
        {
            ResolveStaffImpact(target);
            return;
        }
        if (distance <= 0f) return;

        Collider impact = FirstStaffCollision(origin, direction, distance, StaffHitRadius);
        if (impact != null)
        {
            if (impact == wolf)
                ResolveStaffImpact(target);
            else
            {
                ReturnStaff();
                ShowNotice("La canne a heurté un obstacle", 1.2f);
            }
            return;
        }

        staffProjectile.transform.position = origin + direction * distance;
        staffProjectile.transform.rotation=Quaternion.FromToRotation(Vector3.up,direction)*Quaternion.AngleAxis(Time.time*600f,Vector3.up);
    }

    private void ReturnStaff()
    {
        if(staffProjectile==null || staffReturning)return;
        staffReturning=true;
        foreach(FireAtlasEffect flame in staffProjectile.GetComponentsInChildren<FireAtlasEffect>())
            flame.gameObject.SetActive(false);
    }

    private bool CanSeeWolf(float range)
    {
        Vector3 origin = rubine.transform.position + Vector3.up * 0.7f;
        Vector3 target = wolf.transform.position + Vector3.up * 0.62f;
        Vector3 offset = target - origin;
        if (offset.sqrMagnitude > range * range) return false;
        Collider obstacle = FirstStaffCollision(origin, offset.normalized, offset.magnitude, 0f);
        return obstacle == null || obstacle == wolf;
    }

    private Collider FirstStaffCollision(Vector3 origin, Vector3 direction, float distance, float radius)
    {
        int count = radius > 0f
            ? Physics.SphereCastNonAlloc(origin, radius, direction, staffHits, distance,
                Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)
            : Physics.RaycastNonAlloc(origin, direction, staffHits, distance,
                Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
        Collider closest = null;
        float closestDistance = float.PositiveInfinity;
        for (int i = 0; i < count; i++)
        {
            RaycastHit hit = staffHits[i];
            if (hit.collider == rubine || hit.distance >= closestDistance) continue;
            closest = hit.collider;
            closestDistance = hit.distance;
        }
        return closest;
    }

    private void DamageWolf(int halfHearts, string message, bool byPelerine = false)
    {
        if (wolfHalfHearts == 0) return;
        wolfHalfHearts = Mathf.Max(0, wolfHalfHearts - halfHearts);
        ShowNotice(message, 1.2f);
        if (wolfHalfHearts > 0) return;

        SetWolfCamouflage(false);
        CreateWolfCorpse();
        wolf.gameObject.SetActive(false);
        if (!byPelerine) return;

        pelerineWon = true;
        bronze += PelerineVictoryBronze;
        rubineVisual.SetActive(false);
        pelerineVisual.SetActive(true);
        StartAutoEmote(EmoteCharacter.Pelerine, pelerineVisual.transform);
    }

    private void ShowNotice(string text, float duration)
    {
        combatNotice = text;
        noticeUntil = Time.time + duration;
    }

    private void Update()
    {
        RestoreContactAnimations();
        UpdateHammerCombat();
        if (UpdateLocalLobby()) return;
        if (ReadBoostShopShortcut()) return;
        ReadEmoteShortcut();
        if (rubine == null)
        {
            ShowMap();
            if (emoteMenuOpen) return;
            for (int i = 0; i < destinations.Length; i++)
            {
                if (Input.GetKeyDown(KeyCode.Alpha1 + i))
                {
                    Teleport(i);
                    break;
                }
            }
            return;
        }

        UpdateCelebration();
        UpdateCrouching();
        UpdateRubineStamina();
        UpdateRubineMoods();
        if (!RoundEnded) UpdatePondActors();
        if (RoundEnded) return;
        if (!nightStarted)
        {
            UpdateDay();
            return;
        }

        UpdateFallingVase();
        if (RoundEnded) return;
        if (Input.GetKeyDown(KeyCode.N)) RequestDawn();
        if (NightExpired)
        {
            FinishNightWhenReady();
            return;
        }
        UpdateWolfFire();
        if (RoundEnded) return;
        if (WolfInFridge)
        {
            UpdateFridgeEscape();
            return;
        }
        if (playingWolf)
        {
            UpdateWolfRound();
            return;
        }
        if (Input.GetKeyDown(KeyCode.E)) Interact();
        UpdateFridgeCold();
        if (RoundEnded) return;
        UpdatePelerine();
        if (RoundEnded) return;
        if (Input.GetKeyDown(KeyCode.C)) ActivateHoodBoost();
        if (Input.GetKeyDown(KeyCode.H)) ArmFridgeTrap();
        if (Input.GetKeyDown(KeyCode.J)) ArmDoorFire();
        if (hoodGlow.activeSelf != IsInvisible) hoodGlow.SetActive(IsInvisible);
        if (!hidden) MoveRubine();
        ReadTrapControls();
        UpdateStaffProjectile();
        if (!RoundEnded) UpdateWolf();
    }

    private void MoveRubine() =>
        MoveControlledRubine();

    private static Vector3 ReadMoveDirection()
    {
        Vector3 direction = Vector3.zero;
        if (Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.Z) || Input.GetKey(KeyCode.UpArrow))
            direction += Vector3.forward;
        if (Input.GetKey(KeyCode.S) || Input.GetKey(KeyCode.DownArrow))
            direction += Vector3.back;
        if (Input.GetKey(KeyCode.A) || Input.GetKey(KeyCode.Q) || Input.GetKey(KeyCode.LeftArrow))
            direction += Vector3.left;
        if (Input.GetKey(KeyCode.D) || Input.GetKey(KeyCode.RightArrow))
            direction += Vector3.right;
        direction += DirectionFromScreen();
        return direction;
    }

    private void MoveOnDomaine(CharacterController character, Vector3 displacement)
    {
        Vector3 before = character.transform.position;
        displacement.y = 0f;
        if (IsInPond(before)) displacement *= PondSpeedMultiplier;
        if (character == rubine && rubineCrouching) displacement *= 0.38f;
        if (displacement.sqrMagnitude > 0f) character.transform.forward = displacement;
        character.Move(displacement + Vector3.down * (2f * Time.deltaTime));
        if (TryHouseTransfer(character, before)) return;
        Vector3 position = character.transform.position;
        Vector3 bounded = IsInHouse(before)
            ? new Vector3(Mathf.Clamp(position.x, InteriorOffset + HouseLeft+.45f, InteriorOffset + HouseRight-.45f),
                position.y, Mathf.Clamp(position.z, 5.17f, 40.55f))
            : new Vector3(Mathf.Clamp(position.x, -ClearingHalfWidth, ClearingHalfWidth), position.y,
                Mathf.Clamp(position.z, ClearingSouth, ClearingNorth));
        if (bounded != position) character.transform.position = bounded;
    }

    private bool ApplyWolfHazards()
    {
        UpdateAlphaBoost();
        if (UpdateFridgeTrap())
        {
            SetWolfCamouflage(false);
            return false;
        }
        CheckDoorFireContact();
        CheckTrapContacts();
        return !RoundEnded;
    }

    private bool WolfCanSeeRubine(float range) =>
        !hidden && !IsInvisible &&
        (!RubineInGrass || (rubine.transform.position - wolf.transform.position).sqrMagnitude <= BiteRange * BiteRange) &&
        (rubine.transform.position - wolf.transform.position).sqrMagnitude <= range * range &&
        Physics.Linecast(wolf.transform.position + Vector3.up * 0.65f,
            rubine.transform.position + Vector3.up * 0.75f, out RaycastHit hit,
            Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) && hit.collider == rubine;

    private void UpdateWolf()
    {
        if (!ApplyWolfHazards()) return;
        Vector3 offset = rubine.transform.position - wolf.transform.position;
        offset.y = 0f;
        pursuing = WolfCanSeeRubine(DetectionRange);
        if (pursuing && NearMainDoor(rubine, 2.6f))
            wolfDoorInterestUntil = Time.time + 10f;

        UpdateWolfCamouflage(!pursuing);
        if (MoveSlippingWolf()) return;
        if (WolfTrapSpeed == 0f) return;
        if (IsInPond(wolf.transform.position) && wolfBreath <= PondEscapeThreshold)
        {
            MoveWolf(PondExitDirection(wolf.transform.position) * (3.9f * WolfTrapSpeed * Time.deltaTime));
            return;
        }
        if (WolfBurning)
        {
            MoveBurningWolf();
            return;
        }
        if (ContinueThroughBrokenDoor()) return;
        if (!pursuing && TryBreachMainDoor()) return;
        if (!pursuing && FollowRubineIntoHouse()) return;
        if (!pursuing && InvestigateIndoorHideout()) return;
        if (!IsAlpha && !pursuing && AttackNearbyTrap()) return;

        if (pursuing && offset.sqrMagnitude <= BiteRange * BiteRange)
        {
            if (offset.sqrMagnitude > 0.001f) wolf.transform.forward = offset;
            BiteRubine();
            return;
        }

        Vector3 target = pursuing ? rubine.transform.position : Patrol[patrolIndex];
        Vector3 position = wolf.transform.position;
        // La porte est l’unique sortie de la maison du prototype.
        if (!pursuing && IsInHouse(position))
        {
            target = HouseExitTarget(position);
        }
        else if (!pursuing && (target - position).sqrMagnitude < 0.16f)
        {
            if (WaitInAmbush(target)) return;
            patrolIndex = (patrolIndex + 1) % Patrol.Length;
            target = Patrol[patrolIndex];
        }

        Vector3 direction = target - position;
        float distance = (pursuing ? 3.9f : 2.25f) * WolfTrapSpeed * Time.deltaTime;
        direction.y = 0f;
        MoveWolf(Vector3.ClampMagnitude(direction, distance));
    }

    private void BiteRubine()
    {
        if (Time.time < nextBiteAt) return;
        nextBiteAt = Time.time + BiteInterval;
        PlayWolfAction("Morsure");
        if (IsPelerine)
        {
            ShowNotice("Cœurs d’acier · la morsure ne fait aucun dégât", 0.8f);
            return;
        }

        lastBiteDamage = IsAlpha ? 2 : 1;
        hearts = Mathf.Max(0, hearts - lastBiteDamage);
        biteNoticeUntil = Time.time + 0.65f;
        if (hearts > 0) return;

        rubineVisual.SetActive(false);
        StartAutoEmote(EmoteCharacter.Wolf, wolfVisual.transform);
    }

    private void MoveWolf(Vector3 displacement)
    {
        Vector3 position = wolf.transform.position;
        MoveOnDomaine(wolf, displacement);
        if (IsInHouse(position) != IsInHouse(wolf.transform.position))
        {
            CheckDoorFireContact();
            return;
        }
        PlayWolfMovement(position);
        Vector3 movement = wolf.transform.position - position;
        movement.y = 0f;
        if (movement.sqrMagnitude > 0.00000001f) lastWolfTravelDirection = movement.normalized;
        if (WolfBurning && movement.sqrMagnitude > 0.00000001f) TrackFireRun(movement);
        CheckDoorFireContact();
        if (movement.sqrMagnitude <= 0.0001f) return;
        DamageHouseAtWolf();
    }

    private void UpdateAlphaBoost()
    {
        if (alphaBoost != null && !IsAlpha && Time.time >= wolfFrozenUntil &&
            (wolf.transform.position - AlphaBoostSpot).sqrMagnitude <= 1.2f)
        {
            Destroy(alphaBoost);
            alphaBoost = null;
            BeginAlphaBoost();
        }
    }

    private void BeginAlphaBoost()
    {
        alphaUntil = Time.time + AlphaDuration;
        trapEffectUntil = 0f;
        StopWolfSlide();
        PlayWolfAction("Hurlement");
        ShowNotice("Le Loup est devenu Alpha", 1.4f);
    }

    private void Restart()
    {
        ResetForestResources();
        staffReleaseAt = 0f;
        nextRecordedHowlAt = 0f;
        nightStarted = false;
        if (wolfCorpse != null) Destroy(wolfCorpse);
        if (wolfFadedMaterials != null)
            foreach (Material[] finishes in wolfFadedMaterials)
                foreach (Material finish in finishes) Destroy(finish);
        wolfFadedMaterials = null;
        ResetCelebration();
        emoteMenuOpen = false;
        ResetTraps();
        ResetFridgeTrap();
        ResetDoorFire();
        ResetHouseDamage();
        ResetIndoorHideouts();
        ResetFurniturePositions();
        ResetMainDoor();
        Destroy(shawl);
        Destroy(hoodBoost);
        Destroy(alphaBoost);
        Destroy(staffProjectile);
        shawl = null;
        hoodBoost = null;
        alphaBoost = null;
        staffProjectile = null;
        rubine.gameObject.SetActive(false);
        wolf.gameObject.SetActive(false);
        Destroy(rubine.gameObject);
        Destroy(wolf.gameObject);
        rubine = null;
        wolf = null;
        sun.color = Color.white;
        sun.intensity = 1.1f;
        ShowMap();
    }

    private void LateUpdate()
    {
        UpdateImportedModels();
        UpdateContactAnimations();
        if(RoundEnded && staffProjectile!=null){ReturnStaff();UpdateReturningStaff();}
        UpdateForestResources();
        if (rubine != null) FollowControlledCharacter();
    }

    private void FollowControlledCharacter()
    {
        Vector3 target = ControlledCharacter.transform.position;
        sceneCamera.cullingMask = !IsInHouse(target)
            ? ~((1 << UpperHouseLayer) | (1 << CellarLayer) | (1 << AtticLayer))
            : target.y < -0.45f ? ~((1 << UpperHouseLayer) | (1 << AtticLayer))
            : target.y < 1.6f ? ~(1 << AtticLayer) : ~0;
        sceneCamera.transform.position = target + new Vector3(0f, 7f, -8f);
        sceneCamera.transform.LookAt(target + Vector3.up * 0.7f);
    }

    private static Rect DirectionButton(int column, int row) =>
        new Rect(16f + column * 55f, Screen.height - 124f + row * 55f, 50f, 50f);

    private static Vector3 DirectionFromScreen()
    {
        if (!Input.GetMouseButton(0)) return Vector3.zero;
        Vector2 point = new Vector2(Input.mousePosition.x, Screen.height - Input.mousePosition.y);
        if (DirectionButton(1, 0).Contains(point)) return Vector3.forward;
        if (DirectionButton(1, 1).Contains(point)) return Vector3.back;
        if (DirectionButton(0, 1).Contains(point)) return Vector3.left;
        if (DirectionButton(2, 1).Contains(point)) return Vector3.right;
        return Vector3.zero;
    }

    private void OnGUI()
    {
        if (sceneCamera == null) return;
        if (DrawLocalLobby()) return;
        float headingWidth = Mathf.Min(Screen.width - (CanOpenBoostShop ? 164f : 24f), 480f);
        GUI.Box(new Rect(12f, 12f, headingWidth, 60f),
            rubine == null
                ? $"La Clairière de Grand-mère · {RoleLabel()}\nChoisis ton point de départ"
                : nightStarted
                    ? $"Nuit {dayNumber} · {NightTimeLabel()} · {CurrentAreaName()}{RepairWoodLabel()}\n{PlayerStatus()}  |  {WolfStatus()}\n{PursuitStatus()}"
                    : $"Jour {dayNumber} · {CurrentAreaName()} · Bronze : {bronze}{RepairWoodLabel()}\n{DayStatus()}");

        if (DrawBoostShop()) return;
        if (rubine == null)
        {
            if (DrawEmoteMenu()) return;
            DrawRoleSelection();
            DrawPondMapLabel();
            for (int i = 0; i < destinations.Length; i++)
            {
                Vector3 point = sceneCamera.WorldToScreenPoint(spawnPoints[i]);
                var marker = new Rect(point.x - 67f, Screen.height - point.y - 18f, 134f, 36f);
                if (GUI.Button(marker, $"{i + 1} · {destinations[i]}")) Teleport(i);
            }
            return;
        }

        if (RoundEnded)
        {
            if (GUI.Button(new Rect(Screen.width * 0.5f - 85f, Screen.height * 0.5f,
                170f, 48f), "Rejouer"))
            {
                Restart();
            }
            return;
        }

        if (WolfInFridge)
        {
            DrawFridgeEscape();
            return;
        }
        if (NightExpired) return;

        if (DrawEmoteMenu()) return;
        DrawFurnitureControls();
        DrawCrouchControl();

        if (!GardenRideActive && (!hidden || playingWolf))
        {
            GUI.Box(DirectionButton(1, 0), "↑");
            GUI.Box(DirectionButton(0, 1), "←");
            GUI.Box(DirectionButton(1, 1), "↓");
            GUI.Box(DirectionButton(2, 1), "→");
        }
        if (!nightStarted)
        {
            DrawDayControls();
            return;
        }
        DrawDawnControl();
        if (playingWolf)
        {
            DrawWolfControls();
            return;
        }

        if (hidden || CanTakeShawl || CanTakeHoodBoost || CanUseGardenDoor ||
            CanUseMainDoor || (!IsPelerine && CanHide))
        {
            string action = hidden ? "Sortir [E]"
                : CanTakeShawl ? "Ramasser le châle [E]"
                : CanTakeHoodBoost ? "Ramasser le boost [E]"
                : CanUseGardenDoor ? GardenDoorLabel()
                : CanUseMainDoor ? MainDoorLabel()
                : HideActionLabel();
            if (ActionButton(0, action)) Interact();
        }
        if (!hidden && hasShawl && ActionButton(1, "Pèlerine [T]")) TransformIntoPelerine();
        if (!hidden && !IsPelerine && !IsInvisible && HoodBoostCount > 0 &&
            ActionButton(2, $"Capuche · {HoodBoostCount} [C]"))
            ActivateHoodBoost();
        if (!IsPelerine)
        {
            if (!hidden)
            {
                DrawTrapControls();
                if (CanArmFridgeTrap && ActionButton(3, "Piéger le frigo [H]")) ArmFridgeTrap();
                if (CanArmDoorFire && ActionButton(3, "Piéger la porte [J]")) ArmDoorFire();
            }
            return;
        }

        if (ActionButton(1, "Marteau · combo [F]")) Strike();
        if (ActionButton(3, "Attraper le Loup [Y]")) GrabWolfWithCane();
        int cooldown = Mathf.CeilToInt(Mathf.Max(0f, nextStaffAt - Time.time));
        if (ActionButton(2, cooldown > 0 ? $"Lance · {cooldown} s" : "Lance de canne [G]"))
            LaunchStaff();
    }

    private static bool ActionButton(int row, string label) =>
        GUI.Button(new Rect(Screen.width - 182f, Screen.height - 65f - row * 54f, 170f, 48f), label);

    private string PlayerStatus() => IsPelerine
        ? $"Pèlerine · Cœurs d’acier · {Mathf.CeilToInt(pelerineUntil - Time.time)} s"
        : $"Rubine · {hearts}/{MaxHearts} cœurs";

    private string WolfHeartsText() =>
        wolfHalfHearts % 2 == 0 ? (wolfHalfHearts / 2).ToString()
        : wolfHalfHearts == 1 ? "½" : $"{wolfHalfHearts / 2}½";

    private string WolfStatus() => IsAlpha
        ? $"Alpha · {WolfHeartsText()}/3 · {Mathf.CeilToInt(alphaUntil - Time.time)} s"
        : $"Loup : {WolfHeartsText()}/3";

    private string PursuitStatus()
    {
        if (rubineDrowned || wolfDrowned) return DrowningResult();
        if (pelerineWon) return $"Pèlerine a vaincu le Loup · +{PelerineVictoryBronze} bronze";
        if (wolfHalfHearts == 0) return "Le Loup est vaincu !";
        if (hearts == 0) return hiddenInFridge ? "Rubine a succombé au froid" : "Le Loup a dévoré Rubine";
        if (WolfInFridge) return "Le Loup est enfermé dans le frigo";
        if (IsInPond(ControlledCharacter.transform.position)) return PondBreathStatus();
        if (WolfBurning)
            return $"Loup en feu · {fireDirectionChanges}/{FireTurnsToEscape} changements de direction";
        if (WolfSlipping) return "Le Loup glisse sur les billes";
        if (Time.time < wolfFrozenUntil)
            return $"Loup gelé · {Mathf.CeilToInt(wolfFrozenUntil - Time.time)} s";
        if (playingWolf)
        {
            if (Time.time < noticeUntil) return combatNotice;
            return Time.time < biteNoticeUntil ? BiteStatus() : WolfPlayerStatus();
        }
        if (hiddenInFridge)
            return $"Frigo · Prochain cœur perdu dans {Mathf.CeilToInt(nextColdDamageAt - Time.time)} s";
        if (occupiedIndoorHideout != null)
            return $"Rubine est cachée · {occupiedIndoorHideout.Name}";
        if (hidden) return "Rubine se cache · Le Loup a perdu sa trace";
        if (IsInvisible)
            return $"Invisible au Loup · {Mathf.CeilToInt(invisibleUntil - Time.time)} s";
        if (Time.time < noticeUntil) return combatNotice;
        if (Time.time < biteNoticeUntil) return BiteStatus();
        return pursuing ? "Le Loup te poursuit !" : "Le Loup patrouille";
    }

    private string BiteStatus() => lastBiteDamage == 2
        ? "Morsure Alpha · 2 cœurs perdus" : "Morsure · 1 cœur perdu";

    private GameObject Box(string label, Vector3 position, Vector3 scale, Color color, bool solid = true) =>
        Shape(label, PrimitiveType.Cube, position, scale, color, solid);

    private GameObject Shape(string label, PrimitiveType type, Vector3 position, Vector3 scale,
        Color color, bool solid, Transform parent = null)
    {
        GameObject shape = GameObject.CreatePrimitive(type);
        shape.name = label;
        shape.transform.SetParent(parent != null ? parent : transform, false);
        shape.transform.localPosition = position;
        shape.transform.localScale = scale;
        if (!solid) shape.GetComponent<Collider>().enabled = false;
        if (!materials.TryGetValue(color, out Material material))
        {
            material = new Material(Shader.Find("Standard")) { color = color };
            materials.Add(color, material);
        }
        shape.GetComponent<Renderer>().sharedMaterial = material;
        return shape;
    }

    private void OnDestroy()
    {
        Destroy(smokeSprite);
        Destroy(smokeTexture);
        foreach (Mesh mesh in landscapeMeshes) Destroy(mesh);
        Destroy(pondWaterMaterial);
        if (wolfFadedMaterials != null)
            foreach (Material[] finishes in wolfFadedMaterials)
                foreach (Material finish in finishes) Destroy(finish);
        CloseLocalLobby();
        Destroy(wolfStepClip);
        Destroy(wolfGrassClip);
        Destroy(houseImpactClip);
        Destroy(wolfHowlClip);
        Destroy(rubineBreathClip);
        foreach (Material material in materials.Values) Destroy(material);
    }
}


