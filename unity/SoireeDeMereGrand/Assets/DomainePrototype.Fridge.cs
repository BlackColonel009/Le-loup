using UnityEngine;
using UnityEngine.Rendering;

public sealed partial class DomainePrototype
{
    private const int RequiredEscapePresses = 20;
    private const float FridgeEscapeSeconds = 5f;
    private const float FridgeFreezeSeconds = 5f;
    // Le Loup s’arrête pour mordre à BiteRange quand Rubine l’attend sur la marque.
    private const float FridgeTriggerRadius = BiteRange + 0.25f;
    private Vector3 FridgeTrigger => FridgeExit + Vector3.left * 0.85f;

    private bool fridgeTrapArmed;
    private bool fridgeTrapSpent;
    private float fridgeEscapeUntil;
    private int escapePresses;
    private float wolfFrozenUntil;
    private GameObject fridgeTrapMarker;
    private GameObject iceBlock;

    private bool WolfInFridge => fridgeEscapeUntil > 0f;
    private bool CanArmFridgeTrap => !hidden && !IsPelerine && !fridgeTrapArmed &&
        !fridgeTrapSpent && CanUseFridge;

    private void ArmFridgeTrap()
    {
        if (!CanArmFridgeTrap || RoundEnded) return;
        SetFridgeTrap();
        ShowNotice("Frigo piégé · attire le Loup sur la marque bleue", 2f);
    }

    private void SetFridgeTrap()
    {
        fridgeTrapArmed = true;
        float diameter = FridgeTriggerRadius * 2f;
        fridgeTrapMarker = Shape("Déclencheur du frigo", PrimitiveType.Cylinder,
            FridgeTrigger - Fridge + Vector3.up * 0.04f, new Vector3(diameter, 0.04f, diameter),
            EnchantedBlue, false, fridgeFurnitureRoot.transform);
    }

    private bool UpdateFridgeTrap()
    {
        if (Time.time < wolfFrozenUntil) return true;
        if (iceBlock != null)
        {
            Destroy(iceBlock);
            iceBlock = null;
        }

        if (!fridgeTrapArmed || IsAlpha) return false;
        Vector3 offset = wolf.transform.position - FridgeTrigger;
        offset.y = 0f;
        if (offset.sqrMagnitude > FridgeTriggerRadius * FridgeTriggerRadius) return false;

        fridgeTrapArmed = false;
        fridgeTrapSpent = true;
        Destroy(fridgeTrapMarker);
        fridgeTrapMarker = null;
        pursuing = false;
        wolf.enabled = false;
        wolf.transform.position = Fridge;
        escapePresses = 0;
        fridgeEscapeUntil = Time.time + FridgeEscapeSeconds;
        return true;
    }

    private void UpdateFridgeEscape()
    {
        if (Time.time >= fridgeEscapeUntil)
        {
            ReleaseWolfFromFridge(false);
            return;
        }
        if (Input.GetKeyDown(KeyCode.F)) RegisterEscapePress();
    }

    private void RegisterEscapePress()
    {
        if (!WolfInFridge || Time.time >= fridgeEscapeUntil) return;
        escapePresses++;
        if (escapePresses == RequiredEscapePresses) ReleaseWolfFromFridge(true);
    }

    private void ReleaseWolfFromFridge(bool escaped)
    {
        fridgeEscapeUntil = 0f;
        Vector3 exit = FridgeExit + Vector3.back * 0.3f;
        if (!hidden && (rubine.transform.position - exit).sqrMagnitude < 0.8f)
            exit += Vector3.left * 0.9f;
        wolf.transform.position = exit;
        wolf.enabled = true;
        if (escaped)
        {
            ShowNotice("20/20 · Le Loup a forcé la porte", 1.6f);
            return;
        }

        wolfFrozenUntil = Time.time + FridgeFreezeSeconds;
        DamageWolf(2, "Frigo · le Loup perd 1 cœur");
        if (RoundEnded) return;

        var ice = new Color(0.42f, 0.84f, 0.98f, 0.58f);
        iceBlock = Shape("Glaçon", PrimitiveType.Cube, exit + Vector3.up * 0.58f,
            new Vector3(1.15f, 1.2f, 1.45f), ice, false);
        Material material = materials[ice];
        MakeTranslucent(material);
    }

    private static void MakeTranslucent(Material material)
    {
        material.SetFloat("_SrcBlend", (float)BlendMode.One);
        material.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
        material.SetFloat("_ZWrite", 0f);
        material.EnableKeyword("_ALPHAPREMULTIPLY_ON");
        material.renderQueue = (int)RenderQueue.Transparent;
    }

    private void DrawFridgeEscape()
    {
        float remaining = Mathf.Max(0f, fridgeEscapeUntil - Time.time);
        var panel = new Rect(Screen.width * 0.5f - 137f, Screen.height * 0.5f - 114f, 274f, 220f);
        GUI.Box(panel, "Épreuve du Loup · Frigo");

        Vector2 center = new Vector2(panel.center.x, panel.y + 87f);
        const int segments = 36;
        int lit = Mathf.CeilToInt(segments * remaining / FridgeEscapeSeconds);
        Color previous = GUI.color;
        for (int i = 0; i < segments; i++)
        {
            float angle = i * Mathf.PI * 2f / segments;
            Vector2 dot = center + new Vector2(Mathf.Sin(angle), -Mathf.Cos(angle)) * 38f;
            GUI.color = i < lit ? EnchantedBlue : new Color(0.24f, 0.31f, 0.37f);
            GUI.DrawTexture(new Rect(dot.x - 2f, dot.y - 2f, 4f, 4f), Texture2D.whiteTexture);
        }
        GUI.color = previous;
        var centered = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter };
        GUI.Label(new Rect(center.x - 34f, center.y - 21f, 68f, 42f),
            $"{escapePresses}/{RequiredEscapePresses}\n{remaining:0.0} s", centered);
        GUI.Label(new Rect(panel.x, panel.y + 134f, panel.width, 25f),
            "Appuie vite pour forcer la porte", centered);
        if (GUI.Button(new Rect(panel.x + 54f, panel.y + 166f, 166f, 39f), "Attaque [F]"))
            RegisterEscapePress();
    }

    private void ResetFridgeTrap()
    {
        Destroy(fridgeTrapMarker);
        Destroy(iceBlock);
        fridgeTrapMarker = null;
        iceBlock = null;
        fridgeTrapArmed = false;
        fridgeTrapSpent = false;
        fridgeEscapeUntil = 0f;
        wolfFrozenUntil = 0f;
    }
}
