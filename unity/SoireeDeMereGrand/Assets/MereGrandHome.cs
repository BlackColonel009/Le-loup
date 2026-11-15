using System;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UIElements;

// Standalone first screen of the visual refactor. Does not instantiate the old world.
[RequireComponent(typeof(UIDocument))]
public sealed class MereGrandHome : MonoBehaviour
{
    public StyleSheet Theme;
    public Texture2D Background;
    public Texture2D RubinePortrait;
    public Texture2D PelerinePortrait;
    public Texture2D WolfPortrait;
    public Font DisplayFont;
    public Font BodyFont;
    public bool PreviewOnly;
    public string InitialRoute = "";
    public UnityEvent<string> Navigate = new UnityEvent<string>();
    private VisualElement safe, content, dialog;
    private Button returnFocus;
    private bool previousLandscape;
    private MereGrandLobbyScreen lobby;
    internal MereGrandLobbyScreen Lobby => lobby;

    private void OnDisable()
    {
        lobby?.Dispose();
        lobby = null;
    }

    internal void ShowLocalLobby(string route)
    {
        lobby?.Dispose();
        safe.style.display = DisplayStyle.None;
        lobby = new MereGrandLobbyScreen(GetComponent<UIDocument>().rootVisualElement,this,route,() =>
        {
            lobby=null;
            safe.style.display=DisplayStyle.Flex;
            GetComponent<UIDocument>().rootVisualElement.Q<Button>("play")?.Focus();
        });
    }

    private void OnEnable()
    {
        var root = GetComponent<UIDocument>().rootVisualElement;
        root.Clear();
        if (Theme != null) root.styleSheets.Add(Theme);
        root.AddToClassList("home");
        if (BodyFont != null) root.style.unityFontDefinition = FontDefinition.FromFont(BodyFont);
        var backdrop = new VisualElement { name = "illustration", pickingMode = PickingMode.Ignore };
        backdrop.AddToClassList("illustration");
        backdrop.style.backgroundImage = Background;
        root.Add(backdrop);
        safe = Element(root, "safe");
        var header = Element(safe, "header");
        var brand = Element(header, "brand");
        Text(brand, "MORDEVIEL", "brand-name");
        Text(brand, "LEGENDARY", "eyebrow");
        var headerActions = Element(header, "header-actions");
        Action(headerActions, "Comment jouer", "help", "header-button");
        Action(headerActions, "Paramètres", "settings", "header-button");
        Action(headerActions, "Essayer Rubine", "practice", "header-button");

        content = Element(safe, "content");
        Text(content, "UNE FORÊT. DES SECRETS. UNE TRAQUE.", "eyebrow");
        var title = Text(content, "La Soirée de\nMère-grand", "title");
        if (DisplayFont != null) title.style.unityFontDefinition = FontDefinition.FromFont(DisplayFont);
        var ornament = Element(content, "ornament");
        ornament.generateVisualContent += context =>
        {
            var p = context.painter2D;
            p.strokeColor = new Color(.87f,.71f,.40f);
            p.fillColor = p.strokeColor;
            p.lineWidth = 1.3f;
            float w = ornament.contentRect.width, y = 10f;
            p.BeginPath(); p.MoveTo(new Vector2(0,y)); p.LineTo(new Vector2(w*.43f,y));
            p.MoveTo(new Vector2(w*.57f,y)); p.LineTo(new Vector2(w,y)); p.Stroke();
            p.BeginPath(); p.MoveTo(new Vector2(w*.5f,2)); p.LineTo(new Vector2(w*.5f+7,y));
            p.LineTo(new Vector2(w*.5f,18)); p.LineTo(new Vector2(w*.5f-7,y)); p.ClosePath(); p.Fill();
        };
        Text(content, "Cachez-vous. Transformez-vous.\nInversez la chasse.", "subtitle");
        var menu = Element(content, "menu");
        Action(menu, "Personnages", "characters", "nav-button");
        Action(menu, "Défis", "challenges", "nav-button");
        Action(menu, "Collection", "collection", "nav-button");

        var footer = Element(safe, "footer");
        var playGroup = Element(footer, "play-group");
        Action(playGroup, "JOUER", "play", "play-button");
        var rooms = Element(playGroup, "rooms");
        Action(rooms, "Créer un salon", "create", "room-button");
        Action(rooms, "Rejoindre", "join", "room-button");
        var forms = Element(footer, "forms");
        Text(forms, "VOS APPARENCES", "eyebrow");
        var portraits = Element(forms, "portraits");
        Portrait(portraits, "Rubine", RubinePortrait);
        Portrait(portraits, "Pèlerine", PelerinePortrait);
        Portrait(portraits, "Loup", WolfPortrait);
        Text(safe, "by Logan R.D", "signature");

        dialog = Element(root, "dialog-backdrop");
        dialog.style.display = DisplayStyle.None;
        var card = Element(dialog, "dialog-card");
        Text(card, "LA SOIRÉE DE MÈRE-GRAND", "eyebrow");
        Text(card, "", "dialog-title").name = "dialog-title";
        Text(card, "", "dialog-copy").name = "dialog-copy";
        var close = new Button(CloseDialog) { text = "Retour à l’accueil", name = "close-dialog" };
        close.AddToClassList("play-button");
        card.Add(close);
        dialog.RegisterCallback<KeyDownEvent>(e => { if (e.keyCode == KeyCode.Escape) CloseDialog(); });
        root.RegisterCallback<GeometryChangedEvent>(_ => ApplySafeArea());
        previousLandscape = Screen.width >= Screen.height;
        root.EnableInClassList("portrait", !previousLandscape);
        ApplySafeArea();
        if (!string.IsNullOrEmpty(InitialRoute)) ShowLocalLobby(InitialRoute);
    }

    private void Update()
    {
        ApplySafeArea();
        bool landscape = Screen.width >= Screen.height;
        if (landscape != previousLandscape)
        {
            previousLandscape = landscape;
            GetComponent<UIDocument>().rootVisualElement.EnableInClassList("portrait", !landscape);
        }
        // Gentle entrance, independent of gameplay time. No permanently moving touch targets.
        if (content != null) content.style.opacity = Mathf.Clamp01(Time.timeSinceLevelLoad * 2f);
    }

    private void ApplySafeArea()
    {
        if (safe == null || Screen.width <= 0 || Screen.height <= 0) return;
        Rect area = Screen.safeArea;
        safe.style.left = Length.Percent(area.xMin / Screen.width * 100);
        safe.style.right = Length.Percent((Screen.width - area.xMax) / Screen.width * 100);
        safe.style.top = Length.Percent((Screen.height - area.yMax) / Screen.height * 100);
        safe.style.bottom = Length.Percent(area.yMin / Screen.height * 100);
    }

    private void Portrait(VisualElement parent, string label, Texture2D image)
    {
        var button = new Button { name = "form-" + label };
        button.AddToClassList("form-card");
        var art = Element(button, "form-art");
        art.style.backgroundImage = image;
        Text(button, label, "form-label");
        button.clicked += () => Open("characters", button);
        parent.Add(button);
    }

    private void Action(VisualElement parent, string caption, string route, string className)
    {
        var button = new Button { text = caption, name = route };
        button.AddToClassList(className);
        if (DisplayFont != null && className != "header-button")
            button.style.unityFontDefinition = FontDefinition.FromFont(DisplayFont);
        if (route == "create") button.AddToClassList("first-room");
        button.clicked += () => Open(route, button);
        parent.Add(button);
    }

    public void Open(string route, Button source = null)
    {
        if (route == "practice") { RubinePracticeSession.Open(this); return; }
        if (!PreviewOnly && (route == "play" || route == "create" || route == "join"))
        {
            ShowLocalLobby(route);
            return;
        }
        if (Navigate.GetPersistentEventCount() > 0)
        {
            Navigate.Invoke(route);
            return;
        }
        // Explicitly identify the preview until existing room services are wired after approval.
        string title, copy;
        switch (route)
        {
            case "help":
                title = "La chasse change de camp";
                copy = "Rubine explore et se cache. Le Loup la traque. Une transformation en Pèlerine inverse la poursuite : le Loup doit alors fuir.\n\nCet accueil est une scène de validation visuelle indépendante.";
                break;
            case "settings": title = "Paramètres"; copy = "Les réglages du jeu seront reliés ici après validation de l’accueil."; break;
            case "characters": title = "Vos personnages"; copy = "Rubine, Pèlerine et le Loup partagent votre aventure. Les nouvelles références sont prêtes ; les modèles 3D sont en préparation.\n\nChoisir une apparence ne permet pas de choisir son camp secret."; break;
            case "challenges": title = "Défis"; copy = "Cette entrée accueillera les défis de La Soirée de Mère-grand. Aucun défi fictif ni récompense n’est attribué par cet aperçu."; break;
            case "collection": title = "Collection"; copy = "Cette entrée accueillera vos apparences et accessoires. Le branchement à votre collection viendra après validation visuelle."; break;
            case "create": title = "Créer un salon"; copy = "Le service de salon existant sera relié à ce bouton lors de l’étape Salon. Aucun salon n’est créé par cette scène de présentation."; break;
            case "join": title = "Rejoindre vos amis"; copy = "L’entrée par code et la liste des salons seront reliées lors de l’étape Salon."; break;
            default: title = "Votre prochaine aventure"; copy = "L’accueil est prêt pour sa validation visuelle. Les salons et la partie seront reliés progressivement, en conservant les scripts existants."; break;
        }
        returnFocus = source;
        dialog.Q<Label>("dialog-title").text = title;
        dialog.Q<Label>("dialog-copy").text = copy;
        safe.SetEnabled(false);
        dialog.style.display = DisplayStyle.Flex;
        dialog.Q<Button>("close-dialog").Focus();
    }

    public void CloseDialog()
    {
        dialog.style.display = DisplayStyle.None;
        safe.SetEnabled(true);
        returnFocus?.Focus();
    }

    private static VisualElement Element(VisualElement parent, string className)
    {
        var element = new VisualElement();
        element.AddToClassList(className);
        parent.Add(element);
        return element;
    }

    private static Label Text(VisualElement parent, string text, string className)
    {
        var label = new Label(text);
        label.AddToClassList(className);
        parent.Add(label);
        return label;
    }
}
