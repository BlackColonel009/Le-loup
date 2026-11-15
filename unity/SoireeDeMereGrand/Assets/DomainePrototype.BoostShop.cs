using UnityEngine;

public sealed partial class DomainePrototype
{
    private const int HoodPrice = 3;
    private const int AlphaPrice = 6;
    private int purchasedHoodBoosts;
    private int purchasedAlphaBoosts;
    private bool boostShopOpen;

    private int HoodBoostCount => purchasedHoodBoosts + (hasHoodBoost ? 1 : 0);
    private bool CanOpenBoostShop => rubine == null ||
        (!nightStarted && !RoundEnded && !GardenRideActive && repairUntil <= 0f &&
         !IsInPond(ControlledCharacter.transform.position));

    private bool ReadBoostShopShortcut()
    {
        if (!CanOpenBoostShop)
        {
            boostShopOpen = false;
            return false;
        }
        if (boostShopOpen && (Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.P)))
        {
            boostShopOpen = false;
            return true;
        }
        if (Input.GetKeyDown(KeyCode.P)) OpenBoostShop();
        return boostShopOpen;
    }

    private void OpenBoostShop()
    {
        if (!CanOpenBoostShop) return;
        ReleaseFurniture();
        emoteMenuOpen = false;
        boostShopOpen = true;
    }

    private void ActivatePurchasedAlpha()
    {
        if (!playingWolf || !nightStarted || purchasedAlphaBoosts <= 0 || IsAlpha || RoundEnded ||
            WolfInFridge || Time.time < wolfFrozenUntil)
            return;

        purchasedAlphaBoosts--;
        BeginAlphaBoost();
    }

    private bool DrawBoostShop()
    {
        if (!CanOpenBoostShop) return false;
        if (!boostShopOpen)
        {
            var button = new Rect(Screen.width - 146f, 12f, 134f, 35f);
            if (!GUI.Button(button, $"Boutique · {bronze} [P]")) return false;
            OpenBoostShop();
            return true;
        }

        float width = Mathf.Min(420f, Screen.width - 24f);
        var panel = new Rect((Screen.width - width) * 0.5f, (Screen.height - 242f) * 0.5f, width, 242f);
        GUI.Box(panel, $"Boutique de boosts · {bronze} bronze");
        DrawBoostPurchase(panel, 37f, $"Capuche · {InvisibilityDuration:0} s d’invisibilité",
            HoodPrice, ref purchasedHoodBoosts);
        DrawBoostPurchase(panel, 114f, $"Loup Alpha · {AlphaDuration:0} s",
            AlphaPrice, ref purchasedAlphaBoosts);
        if (GUI.Button(new Rect(panel.center.x - 60f, panel.yMax - 39f, 120f, 30f), "Fermer [P]"))
            boostShopOpen = false;
        return true;
    }

    private void DrawBoostPurchase(Rect panel, float row, string name, int price, ref int stock)
    {
        float x = panel.x + 12f;
        float y = panel.y + row;
        GUI.Label(new Rect(x, y, panel.width - 24f, 23f), name);
        GUI.Label(new Rect(x, y + 24f, panel.width - 150f, 26f), $"En réserve : {stock}");
        bool enabled = GUI.enabled;
        GUI.enabled = enabled && bronze >= price;
        bool bought = GUI.Button(new Rect(panel.xMax - 137f, y + 21f, 125f, 34f),
            $"Acheter · {price} bronze");
        GUI.enabled = enabled;
        if (!bought) return;

        bronze -= price;
        stock++;
    }
}
