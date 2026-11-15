using System.Collections.Generic;
using UnityEngine;

public sealed partial class DomainePrototype
{
    private sealed class ForestResource
    {
        public GameObject Standing;
        public Collider Trunk;
        public Quaternion HomeRotation;
        public int Hits;
        public float FallStarted = -1f;
        public Vector3 FallAxis;
        public GameObject Fallen;
        public GameObject Wood;
        public GameObject Smoke;
        public bool Converted;
        public bool Collected;
    }

    private const int TreeHitsToFell = 3;
    private const float ChopCooldown = 0.8f;
    private readonly List<ForestResource> forestResources = new();
    private ForestResource pendingChop;
    private float chopImpactAt;
    private float nextChopAt;
    private float axeVisibleUntil;
    private GameObject heldAxe;
    private Transform rubineHand;
    private Sprite smokeSprite;
    private Texture2D smokeTexture;

    private void RegisterForestResource(GameObject standing, Collider trunk)
    {
        if (standing == null) return;
        forestResources.Add(new ForestResource
        {
            Standing = standing, Trunk = trunk, HomeRotation = standing.transform.rotation
        });
    }

    private ForestResource NearbyStandingTree()
    {
        if (rubine == null || playingWolf || nightStarted || hidden || IsPelerine ||
            GardenRideActive || heldFurniture != null) return null;
        ForestResource closest = null;
        float distance = 2.25f * 2.25f;
        foreach (ForestResource tree in forestResources)
        {
            if (tree.FallStarted >= 0f) continue;
            float candidate = Vector3.ProjectOnPlane(tree.Standing.transform.position - rubine.transform.position,
                Vector3.up).sqrMagnitude;
            if (candidate >= distance) continue;
            closest = tree;
            distance = candidate;
        }
        return closest;
    }

    private ForestResource NearbyWoodPile()
    {
        if (rubine == null || playingWolf || nightStarted) return null;
        foreach (ForestResource tree in forestResources)
            if (tree.Wood != null && tree.Converted && !tree.Collected &&
                (tree.Wood.transform.position - rubine.transform.position).sqrMagnitude < 2.5f)
                return tree;
        return null;
    }

    private void ChopNearbyTree()
    {
        if (Time.time < nextChopAt || pendingChop != null || RoundEnded) return;
        ForestResource tree = NearbyStandingTree();
        if (tree == null) return;
        SetRubineCrouching(false);
        ResetCelebration();
        Vector3 direction = Vector3.ProjectOnPlane(tree.Standing.transform.position - rubine.transform.position,
            Vector3.up);
        if (direction.sqrMagnitude > 0.001f) rubine.transform.forward = direction;
        if (rubineMotion != null) rubineMotion.PlayAction("Attack");
        pendingChop = tree;
        chopImpactAt = Time.time + 0.32f;
        nextChopAt = Time.time + ChopCooldown;
        axeVisibleUntil = nextChopAt + 0.15f;
        if (heldAxe == null)
        {
            heldAxe = AddImportedModel("Hache", rubineWaterAnchor);
            if (heldAxe != null) heldAxe.transform.localScale = Vector3.one * 0.75f;
        }
    }

    private bool CollectForestWood()
    {
        ForestResource tree = NearbyWoodPile();
        if (tree == null) return false;
        tree.Collected = true;
        tree.Wood.SetActive(false);
        Destroy(tree.Wood);
        tree.Wood = null;
        repairWood += 3;
        bronze += 3;
        ShowNotice("Défi du bûcheron · +3 bois · +3 bronze", 2.3f);
        StartAutoEmote(EmoteCharacter.Rubine, rubineVisual.transform);
        return true;
    }

    private void UpdateForestResources()
    {
        if (pendingChop != null && Time.time >= chopImpactAt)
        {
            ForestResource tree = pendingChop;
            pendingChop = null;
            if (!nightStarted && !RoundEnded && rubine != null &&
                (tree.Standing.transform.position - rubine.transform.position).sqrMagnitude < 7f)
            {
                tree.Hits++;
                PlayRecordedSound("BoisImpact", tree.Standing.transform.position + Vector3.up);
                ShowNotice($"Arbre · {tree.Hits}/{TreeHitsToFell} coups de hache", 0.85f);
                if (tree.Hits >= TreeHitsToFell)
                {
                    tree.FallStarted = Time.time;
                    Vector3 direction = Vector3.ProjectOnPlane(
                        tree.Standing.transform.position - rubine.transform.position, Vector3.up).normalized;
                    if (direction.sqrMagnitude < 0.01f) direction = Vector3.forward;
                    tree.FallAxis = Vector3.Cross(Vector3.up, direction);
                    tree.Trunk.enabled = false;
                }
            }
        }
        if (heldAxe != null)
        {
            bool visible = rubine != null && !nightStarted && Time.time < axeVisibleUntil && !RoundEnded;
            heldAxe.SetActive(visible);
            if (visible && rubineHand != null)
            {
                heldAxe.transform.position = rubineHand.position - Vector3.up * 0.20f;
                float swing = Mathf.Sin(Mathf.Clamp01((nextChopAt - Time.time) / ChopCooldown) * Mathf.PI);
                heldAxe.transform.rotation = rubine.transform.rotation * Quaternion.Euler(swing * 85f, 0f, -20f);
            }
        }
        foreach (ForestResource tree in forestResources)
        {
            if (tree.FallStarted < 0f) continue;
            float elapsed = Time.time - tree.FallStarted;
            if (elapsed < 1.1f)
            {
                float fall = Mathf.SmoothStep(0f, 1f, elapsed / 1.1f);
                tree.Standing.transform.rotation = Quaternion.AngleAxis(fall * 87f, tree.FallAxis) * tree.HomeRotation;
                continue;
            }
            if (tree.Standing.activeSelf)
            {
                tree.Standing.SetActive(false);
                tree.Fallen = PlaceScenery("ArbreAbattu", tree.Standing.transform.position, 1.25f,
                    tree.Standing.transform.eulerAngles.y);
                if (tree.Fallen == null)
                    tree.Fallen = PlaceScenery("TroncCouche", tree.Standing.transform.position, 1.25f);
                PlayRecordedSound("BoisBrise", tree.Standing.transform.position);
            }
            if (elapsed >= 1.65f && tree.Smoke == null && !tree.Converted)
                tree.Smoke = CreateWoodSmoke(tree.Standing.transform.position);
            if (elapsed >= 1.95f && !tree.Converted)
            {
                tree.Converted = true;
                if (tree.Fallen != null) Destroy(tree.Fallen);
                tree.Wood = PlaceScenery("TasBois", tree.Standing.transform.position, 0.75f);
                if (tree.Wood == null)
                    tree.Wood = PlaceScenery("TroncCouche", tree.Standing.transform.position, 0.65f);
            }
            if (tree.Smoke != null)
            {
                float progress = Mathf.Clamp01((elapsed - 1.65f) / 0.85f);
                if (progress >= 1f)
                {
                    Destroy(tree.Smoke);
                    tree.Smoke = null;
                }
                else
                    foreach (SpriteRenderer puff in tree.Smoke.GetComponentsInChildren<SpriteRenderer>())
                    {
                        puff.transform.rotation = sceneCamera.transform.rotation;
                        puff.transform.localScale = Vector3.one * Mathf.Lerp(0.25f, 1.5f, progress);
                        puff.transform.position += Vector3.up * (0.6f * Time.deltaTime);
                        puff.color = new Color(0.93f, 0.90f, 0.81f, (1f - progress) * 0.75f);
                    }
            }
        }
    }

    private GameObject CreateWoodSmoke(Vector3 position)
    {
        if (smokeSprite == null)
        {
            smokeTexture = new Texture2D(64, 64, TextureFormat.RGBA32, false);
            smokeTexture.wrapMode = TextureWrapMode.Clamp;
            for (int y = 0; y < 64; y++)
                for (int x = 0; x < 64; x++)
                {
                    float radius = new Vector2((x - 31.5f) / 31.5f, (y - 31.5f) / 31.5f).sqrMagnitude;
                    float alpha = Mathf.Pow(Mathf.Clamp01(1f - radius), 1.7f);
                    smokeTexture.SetPixel(x, y, new Color(1f, 1f, 1f, alpha));
                }
            smokeTexture.Apply();
            smokeSprite = Sprite.Create(smokeTexture, new Rect(0f, 0f, 64f, 64f),
                Vector2.one * 0.5f, 32f);
        }
        var cloud = new GameObject("Fumée 2D de récolte");
        cloud.transform.SetParent(transform, false);
        cloud.transform.position = position;
        for (int i = 0; i < 6; i++)
        {
            var puff = new GameObject("Volute", typeof(SpriteRenderer));
            puff.transform.SetParent(cloud.transform, false);
            puff.transform.localPosition = new Vector3(Mathf.Sin(i * 2.4f) * 0.6f,
                0.45f + (i % 3) * 0.2f, Mathf.Cos(i * 2.4f) * 0.6f);
            puff.GetComponent<SpriteRenderer>().sprite = smokeSprite;
        }
        return cloud;
    }

    private void ResetForestResources()
    {
        pendingChop = null;
        axeVisibleUntil = 0f;
        nextChopAt = 0f;
        foreach (ForestResource tree in forestResources)
        {
            if (tree.Fallen != null) Destroy(tree.Fallen);
            if (tree.Wood != null) Destroy(tree.Wood);
            if (tree.Smoke != null) Destroy(tree.Smoke);
            tree.Standing.transform.rotation = tree.HomeRotation;
            tree.Standing.SetActive(true);
            tree.Trunk.enabled = true;
            tree.Hits = 0;
            tree.FallStarted = -1f;
            tree.Converted = false;
            tree.Collected = false;
            tree.Fallen = null;
            tree.Wood = null;
            tree.Smoke = null;
        }
    }
}
