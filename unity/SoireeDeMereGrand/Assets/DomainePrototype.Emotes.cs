using UnityEngine;

public sealed partial class DomainePrototype
{
    private enum EmoteCharacter { Rubine, Pelerine, Wolf }
    private const float EmoteSeconds = 1.5f;
    private const string EmotePreferencePrefix = "SoireeMereGrand.AutoEmote.";
    private static readonly string[] CharacterNames = { "Rubine", "Pèlerine", "Le Loup" };
    private static readonly string[,] EmoteNames =
    {
        { "Pirouette", "Sauts de joie" },
        { "Danse de la canne", "Révérence" },
        { "Tour du Loup", "Bond de victoire" }
    };
    private readonly int[] autoEmotes = new int[3];
    private bool emoteMenuOpen;
    private Transform dancingVisual;
    private EmoteCharacter dancingCharacter;
    private int dancingChoice;
    private float danceUntil;

    private bool CanOpenEmoteMenu => rubine == null ||
        ((playingWolf || !hidden) && !RoundEnded && !WolfInFridge && !GardenRideActive &&
         (!playingWolf || Time.time >= wolfFrozenUntil));

    private void LoadEmoteProfile()
    {
        for (int i = 0; i < autoEmotes.Length; i++)
            autoEmotes[i] = Mathf.Clamp(PlayerPrefs.GetInt(EmotePreferencePrefix + i, 0), 0, 1);
    }

    private void ReadEmoteShortcut()
    {
        if (!CanOpenEmoteMenu || (emoteMenuOpen && Input.GetKeyDown(KeyCode.Escape)))
        {
            emoteMenuOpen = false;
            return;
        }
        if (Input.GetKeyDown(KeyCode.M)) emoteMenuOpen = !emoteMenuOpen;
    }

    private void StartAutoEmote(EmoteCharacter character, Transform visual) =>
        StartEmote(character, autoEmotes[(int)character], visual);

    private void StartEmote(EmoteCharacter character, int choice, Transform visual)
    {
        ResetCelebration();
        dancingCharacter = character;
        dancingChoice = choice;
        dancingVisual = visual;
        danceUntil = Time.time + EmoteSeconds;
        ModelMotion motion = visual.GetComponentInChildren<ModelMotion>();
        if (motion != null)
            motion.PlayAction(character == EmoteCharacter.Rubine ? (choice == 0 ? "Boom_Dance" : "You_Groove")
                : character == EmoteCharacter.Pelerine ? (choice == 0 ? "Cheer_with_Both_Hands_1" : "Agree_Gesture")
                : "Hurlement");
    }

    private void UpdateCelebration()
    {
        if (dancingVisual == null) return;
        float progress = 1f - (danceUntil - Time.time) / EmoteSeconds;
        if (progress >= 1f)
        {
            ResetCelebration();
            return;
        }
        float sway = Mathf.Sin(progress * Mathf.PI * 4f);
        float jump = Mathf.Abs(sway);
        Vector3 position = Vector3.zero;
        Quaternion rotation = Quaternion.identity;
        switch (dancingCharacter)
        {
            case EmoteCharacter.Rubine:
                position = Vector3.up * (jump * (dancingChoice == 0 ? 0.13f : 0.35f));
                rotation = Quaternion.Euler(0f, dancingChoice == 0 ? progress * 720f : 0f, sway * 14f);
                break;
            case EmoteCharacter.Pelerine:
                rotation = dancingChoice == 0
                    ? Quaternion.Euler(0f, sway * 38f, sway * 20f)
                    : Quaternion.Euler(Mathf.Sin(progress * Mathf.PI) * 34f, 0f, 0f);
                break;
            case EmoteCharacter.Wolf:
                position = Vector3.up * (dancingChoice == 0 ? jump * 0.08f
                    : Mathf.Sin(progress * Mathf.PI) * 0.55f);
                rotation = Quaternion.Euler(dancingChoice == 0 ? 0f : sway * 14f,
                    dancingChoice == 0 ? progress * 360f : 0f, 0f);
                break;
        }
        dancingVisual.localPosition = position;
        dancingVisual.localRotation = rotation;
    }

    private void ResetCelebration()
    {
        if (dancingVisual != null)
        {
            ModelMotion motion = dancingVisual.GetComponentInChildren<ModelMotion>();
            if (motion != null) motion.ResetPlayback();
            dancingVisual.localPosition = Vector3.zero;
            dancingVisual.localRotation = Quaternion.identity;
        }
        dancingVisual = null;
        danceUntil = 0f;
    }

    private bool DrawEmoteMenu()
    {
        if (!CanOpenEmoteMenu) return false;
        bool profile = rubine == null;
        if (!emoteMenuOpen)
        {
            var button = new Rect(16f, Screen.height - (profile ? 54f : 167f), 128f, 36f);
            if (GUI.Button(button, profile ? "Profil · Émotes [M]" : "Émotes [M]"))
                emoteMenuOpen = true;
            return false;
        }

        if (profile) DrawEmoteProfile();
        else DrawEmoteWheel();
        return true;
    }

    private void DrawEmoteProfile()
    {
        float width = Mathf.Min(480f, Screen.width - 24f);
        var panel = new Rect((Screen.width - width) * 0.5f, (Screen.height - 230f) * 0.5f, width, 230f);
        GUI.Box(panel, "Profil · Célébrations automatiques");
        float optionWidth = (panel.width - 110f) * 0.5f;
        for (int character = 0; character < CharacterNames.Length; character++)
        {
            float y = panel.y + 42f + character * 47f;
            GUI.Label(new Rect(panel.x + 12f, y + 5f, 78f, 30f), CharacterNames[character]);
            for (int choice = 0; choice < 2; choice++)
            {
                var button = new Rect(panel.x + 88f + choice * (optionWidth + 6f), y, optionWidth, 36f);
                bool selected = autoEmotes[character] == choice;
                if (!GUI.Button(button, (selected ? "✓ " : "") + EmoteNames[character, choice]) || selected)
                    continue;
                autoEmotes[character] = choice;
                PlayerPrefs.SetInt(EmotePreferencePrefix + character, choice);
                PlayerPrefs.Save();
            }
        }
        if (GUI.Button(new Rect(panel.center.x - 55f, panel.yMax - 44f, 110f, 34f), "Fermer [M]"))
            emoteMenuOpen = false;
    }

    private void DrawEmoteWheel()
    {
        EmoteCharacter character = playingWolf && nightStarted ? EmoteCharacter.Wolf
            : IsPelerine ? EmoteCharacter.Pelerine : EmoteCharacter.Rubine;
        int index = (int)character;
        float width = Mathf.Min(350f, Screen.width - 24f);
        var panel = new Rect((Screen.width - width) * 0.5f, (Screen.height - 156f) * 0.5f, width, 156f);
        GUI.Box(panel, $"Roue d’émotes · {CharacterNames[index]}");
        float optionWidth = (panel.width - 34f) * 0.5f;
        for (int choice = 0; choice < 2; choice++)
        {
            var button = new Rect(panel.x + 12f + choice * (optionWidth + 10f), panel.y + 45f,
                optionWidth, 47f);
            if (!GUI.Button(button, EmoteNames[index, choice])) continue;
            GameObject visual = !nightStarted ? DayPlayerVisual
                : playingWolf ? wolfVisual : IsPelerine ? pelerineVisual : rubineVisual;
            StartEmote(character, choice, visual.transform);
            emoteMenuOpen = false;
        }
        if (GUI.Button(new Rect(panel.center.x - 55f, panel.yMax - 43f, 110f, 33f), "Fermer [M]"))
            emoteMenuOpen = false;
    }
}
