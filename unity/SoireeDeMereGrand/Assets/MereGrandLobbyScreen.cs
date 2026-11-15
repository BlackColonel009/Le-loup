using System;
using System.Collections.Generic;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using MereGrand.LocalLobby;
using UnityEngine;
using UnityEngine.UIElements;

[assembly: System.Runtime.CompilerServices.InternalsVisibleTo("Assembly-CSharp-Editor")]

// Presentation adapter only: transport and authority remain in the existing LAN service.
internal sealed class MereGrandLobbyScreen : IDisposable
{
    private readonly VisualElement panel;
    private readonly MereGrandHome home;
    private readonly Action closed;
    private readonly IVisualElementScheduledItem poll;
    private LocalLobbyServer server;
    private LocalLobbyClient client;
    private TextField nickname, address, code;
    private Toggle hostPlays;
    private Label message;
    private string signature, endpoint = "";
    private bool disposed, closing;
    internal LocalLobbyClient Client => client;
    internal LocalLobbyServer Server => server;

    internal MereGrandLobbyScreen(VisualElement root, MereGrandHome home, string route, Action closed)
    {
        this.home = home;
        this.closed = closed;
        panel = Box(root, "lobby-screen");
        ShowForm(route == "join");
        poll = panel.schedule.Execute(Poll).Every(150);
    }

    private void ShowForm(bool joining)
    {
        panel.Clear();
        var top = Box(panel, "lobby-top");
        Heading(top, "Retrouvons-nous au village", "room-title");
        Button(top, "Retour à l’accueil", Leave, "header-button");
        Button(top, "Essayer Rubine · solo", () => home.Open("practice"), "header-button");
        var form = Box(panel, "lobby-form");
        Heading(form, "MÊME RÉSEAU WI-FI · JUSQU’À 20 JOUEURS", "eyebrow");
        Heading(form, joining ? "Rejoindre un salon" : "Créer votre salon", "room-title");
        nickname = new TextField("Votre pseudo de partie") { maxLength = 24, value = PlayerPrefs.GetString("MereGrand.LobbyAlias", "") };
        nickname.AddToClassList("room-input"); form.Add(nickname);
        if (joining)
        {
            address = new TextField("Adresse et port du créateur") { maxLength = 64 };
            address.AddToClassList("room-input"); form.Add(address);
            code = new TextField("Code du salon") { maxLength = 6 };
            code.AddToClassList("room-input"); form.Add(code);
        }
        else
        {
            hostPlays = new Toggle("Je participe aussi à la partie") { value = true };
            hostPlays.AddToClassList("room-toggle"); form.Add(hostPlays);
        }
        message = Heading(form, "", "room-message");
        Button(form, joining ? "REJOINDRE" : "OUVRIR LE SALON", () => Connect(joining), "play-button");
        Button(form, joining ? "Créer plutôt un salon" : "J’ai déjà une invitation", () => ShowForm(!joining), "room-button");
        nickname.Focus();
    }

    private void Connect(bool joining)
    {
        if (client != null) return;
        string alias = nickname.value.Trim();
        if (alias.Length < 2 || Array.Exists(alias.ToCharArray(), char.IsControl))
        { message.text = "Choisis un pseudo de 2 à 24 caractères."; return; }
        IPAddress ip = IPAddress.Loopback;
        int port = 0;
        if (joining)
        {
            string[] parts = address.value.Trim().Split(':');
            if (parts.Length != 2 || !IPAddress.TryParse(parts[0],out ip) || ip.AddressFamily != AddressFamily.InterNetwork ||
                !int.TryParse(parts[1],out port) || port < 1 || port > 65535)
            { message.text = "Saisis l’adresse IPv4 et le port, par exemple 192.168.1.12:45000."; return; }
            string digits = code.value.Trim();
            if (digits.Length != 6 || Array.Exists(digits.ToCharArray(), c => c < '0' || c > '9'))
            { message.text = "Le code contient six chiffres."; return; }
        }
        try
        {
            if (!joining)
            {
                server = new LocalLobbyServer(hostPlays.value,3);
                endpoint = FindEndpoint(server.Port);
                port = server.Port;
            }
            else endpoint = address.value.Trim();
            client = new LocalLobbyClient(ip,port,joining ? code.value.Trim() : server.Code,alias,server?.HostSecret ?? "");
            PlayerPrefs.SetString("MereGrand.LobbyAlias",alias);
            message.text = "Connexion au village…";
            nickname.SetEnabled(false);
        }
        catch (Exception e) when (e is SocketException || e is NetworkInformationException)
        {
            server?.Dispose();server=null;
            message.text = "Impossible d’ouvrir le salon sur ce réseau. Vérifie l’accès au réseau local.";
        }
    }

    private void Poll()
    {
        if (Screen.width>0 && Screen.height>0)
        {
            var area=Screen.safeArea;
            panel.style.left=Length.Percent(area.xMin/Screen.width*100);
            panel.style.right=Length.Percent((Screen.width-area.xMax)/Screen.width*100);
            panel.style.top=Length.Percent((Screen.height-area.yMax)/Screen.height*100);
            panel.style.bottom=Length.Percent(area.yMin/Screen.height*100);
        }
        if (disposed || client == null) return;
        if (client.Finished)
        {
            string failure = string.IsNullOrEmpty(client.ConnectionError) ? "Le créateur a fermé le salon." : client.ConnectionError;
            client.Dispose();client=null;server?.Dispose();server=null;
            ShowForm(true); message.text=failure; signature=null;
            return;
        }
        var state = client.State;
        if (state == null) return;
        string next = state.Code+state.Phase+state.WolfCount+state.OwnStart+state.OwnRole+state.RoomNotice+client.CommandError;
        foreach (var seat in state.Seats) next += "|"+seat.Name+seat.Ready+seat.Observer+seat.HasStart;
        if (next == signature) return;
        signature=next;
        DrawRoom(state);
    }

    private void DrawRoom(LobbySnapshot state)
    {
        panel.Clear();
        var top=Box(panel,"lobby-top");
        var heading=Box(top,"room-heading");
        Heading(heading,"La Soirée de Mère-grand", "room-title");
        Heading(heading,$"SALON LOCAL   ·   CODE {state.Code}   ·   {endpoint}","eyebrow");
        int players=Array.FindAll(state.Seats,s=>!s.Observer).Length;
        Heading(top,$"{players} / {LobbyProtocol.MaxPlayers} joueurs", "room-count");
        Button(top,state.IsHost ? "Fermer le salon" : "Quitter",Leave,"header-button");
        Button(top,"Essayer Rubine · solo",()=>home.Open("practice"),"header-button");

        var body=Box(panel,"lobby-body");
        var stage=Box(body,"lobby-stage");
        Heading(stage,state.Phase == LobbyPhase.Waiting ? "Le village se rassemble…" : state.Phase == LobbyPhase.Placement ? "Choisissez votre départ" : "Votre identité secrète", "stage-title");
        if (state.Phase == LobbyPhase.Waiting)
        {
            var scroll = new ScrollView(ScrollViewMode.Vertical); scroll.AddToClassList("stage-scroll");stage.Add(scroll);
            var cards=Box(scroll.contentContainer,"player-cards");
            foreach(var seat in state.Seats)
            {
                var card=Box(cards,"player-card");
                card.EnableInClassList("ready-card",seat.Ready);
                var art=Box(card,"player-art"); art.style.backgroundImage=home.RubinePortrait;
                Heading(card,seat.Name,"player-name");
                Heading(card,seat.Observer ? "MDJ · Observateur" : seat.IsHost ? "Créateur · "+(seat.Ready ? "Prêt" : "En attente") : seat.Ready ? "Prêt" : "En attente",seat.Ready ? "status-ready" : "status-waiting");
            }
            Heading(stage,"Les camps restent secrets. Chacun apparaît en Rubine avant la partie.","room-hint");
        }
        else if (state.Phase == LobbyPhase.Placement)
        {
            Heading(stage,"Choisissez un emplacement parmi les points du prototype. Plusieurs joueurs peuvent partager le même départ.","room-copy");
            if (!state.Observer)
            {
                string[] spots={"La maison","Le verger","La lisière"};
                for(int i=0;i<spots.Length;i++)
                {
                    int choice=i;
                    Button(stage,(state.OwnStart==i ? "✓ " : "")+spots[i],()=>client?.Send(LobbyCommand.ChooseStart,choice),"room-button");
                }
            }
            else Heading(stage,"Les villageois choisissent leurs départs.","room-copy");
        }
        else
        {
            Heading(stage,state.Observer ? "Vous observez la partie." : state.OwnRole == LobbyRole.Wolf ? "Vous incarnez le Loup" : "Vous incarnez Rubine", "room-title");
            Heading(stage,"Les rôles et les emplacements sont attribués par le service existant. La partie 3D synchronisée sera reliée après la préparation des personnages.","room-copy");
            if(!state.Observer && state.OwnRole != LobbyRole.Wolf)
                Button(stage,"ENTRER DANS L’ESSAI DE RUBINE",()=>home.Open("practice"),"play-button");
        }
        var roster=Box(body,"lobby-roster");
        Heading(roster,"Participants", "stage-title");
        var list=new ScrollView(ScrollViewMode.Vertical);list.AddToClassList("roster-scroll");roster.Add(list);
        foreach(var seat in state.Seats)
        {
            var row=Box(list.contentContainer,"roster-row");
            var avatar=Box(row,"roster-avatar");avatar.style.backgroundImage=home.RubinePortrait;
            var info=Box(row,"roster-info");Heading(info,seat.Name,"roster-name");
            Heading(info,seat.Observer ? "MDJ" : seat.Ready ? "Prêt" : "En attente",seat.Ready ? "status-ready" : "status-waiting");
        }
        Heading(roster,$"{state.WolfCount} loup(s) · {Math.Max(0,players-state.WolfCount)} Rubine(s)","room-hint");
        if(state.IsHost && state.Phase==LobbyPhase.Waiting)
        {
            var settings=Box(roster,"wolf-controls");
            Button(settings,"− Loup",()=>client?.Send(LobbyCommand.WolfCount,state.WolfCount-1),"room-small");
            Button(settings,"+ Loup",()=>client?.Send(LobbyCommand.WolfCount,state.WolfCount+1),"room-small");
        }
        var bottom=Box(panel,"lobby-bottom");
        if(!state.Observer && state.Phase==LobbyPhase.Waiting)
            Button(bottom,state.Ready ? "ANNULER PRÊT" : "JE SUIS PRÊT",()=>client?.Send(LobbyCommand.Ready,state.Ready ? 0 : 1),"play-button");
        if(state.IsHost)
        {
            if(state.Phase==LobbyPhase.Waiting)
                Button(bottom,"Lancer le placement",()=>client?.Send(LobbyCommand.Launch),"room-button");
            else if(state.Phase==LobbyPhase.Placement)
                Button(bottom,"Confirmer les départs",()=>client?.Send(LobbyCommand.Confirm),"play-button");
        }
        Button(bottom,"Copier l’invitation",()=>
        {
            GUIUtility.systemCopyBuffer=$"La Soirée de Mère-grand · même réseau Wi-Fi\nAdresse : {endpoint}\nCode : {state.Code}";
            message.text="Invitation copiée : adresse et code du salon.";
        },"room-button");
        message=Heading(panel,!string.IsNullOrEmpty(client.CommandError) ? client.CommandError : state.RoomNotice ?? "", "lobby-notice");
    }

    private void Leave()
    {
        if(client != null && !closing)
        {
            closing=true;
            message.text=server != null ? "Fermer le salon déconnectera tous les invités. Appuie à nouveau sur Fermer pour confirmer." : "Appuie à nouveau sur Quitter pour confirmer.";
            return;
        }
        Dispose();closed();
    }

    internal void SetReviewConnection(LocalLobbyServer host, LocalLobbyClient owner, string hostEndpoint)
    {
        server=host;client=owner;endpoint=hostEndpoint;
    }

    private static string FindEndpoint(int port)
    {
        foreach(var adapter in NetworkInterface.GetAllNetworkInterfaces())
            if(adapter.OperationalStatus==OperationalStatus.Up)
                foreach(var entry in adapter.GetIPProperties().UnicastAddresses)
                    if(entry.Address.AddressFamily==AddressFamily.InterNetwork && !IPAddress.IsLoopback(entry.Address))
                        return entry.Address+":"+port;
        return "127.0.0.1:"+port;
    }

    private Button Button(VisualElement parent,string text,Action clicked,string style)
    {
        var button=new Button(clicked){text=text};button.AddToClassList(style);
        if(home.DisplayFont != null)button.style.unityFontDefinition=FontDefinition.FromFont(home.DisplayFont);
        parent.Add(button);return button;
    }
    private Label Heading(VisualElement parent,string text,string style)
    {
        var label=new Label(text);label.AddToClassList(style);
        if(home.DisplayFont != null && (style=="room-title" || style=="stage-title"))label.style.unityFontDefinition=FontDefinition.FromFont(home.DisplayFont);
        parent.Add(label);return label;
    }
    private static VisualElement Box(VisualElement parent,string style)
    {var box=new VisualElement();box.AddToClassList(style);parent.Add(box);return box;}

    public void Dispose()
    {
        if(disposed)return;disposed=true;
        poll?.Pause();client?.Dispose();server?.Dispose();
        client=null;server=null;panel.RemoveFromHierarchy();
    }
}
