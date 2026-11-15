using System;
using System.Collections.Generic;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using MereGrand.LocalLobby;
using UnityEngine;

public sealed partial class DomainePrototype
{
    public static string RequestedHomeRoute;
    private string homeLobbyRoute;
    private void ConsumeHomeRoute()
    {
        homeLobbyRoute = RequestedHomeRoute;
        RequestedHomeRoute = null;
        if (!string.IsNullOrEmpty(homeLobbyRoute)) localLobbyOpen = true;
    }

    private LocalLobbyServer localServer;
    private LocalLobbyClient localClient;
    private LobbySnapshot displayedLobbyState;
    private bool displayedLobbyFinished;
    private bool localLobbyOpen;
    private bool hostPlays = true;
    private string localName = "";
    private string localAddress = "";
    private string localCode = "";
    private string lobbyInputError = "";
    private string[] localEndpoints = Array.Empty<string>();
    private int endpointIndex;
    private int seenReminders;
    private float reminderUntil;
    private Vector2 lobbySeatScroll;

    private bool UpdateLocalLobby()
    {
        if (rubine != null) return false;
        if (!localLobbyOpen && !boostShopOpen && !emoteMenuOpen && Input.GetKeyDown(KeyCode.L))
            localLobbyOpen = true;
        if (!localLobbyOpen) return false;
        ShowMap();
        displayedLobbyFinished = localClient?.Finished == true;
        LobbySnapshot state = displayedLobbyState = localClient?.State;
        if (state != null && state.ReminderCount > seenReminders)
        {
            seenReminders = state.ReminderCount;
            reminderUntil = Time.unscaledTime + 4f;
        }
        return true;
    }

    private bool DrawLocalLobby()
    {
        if (rubine != null) return false;
        if (!localLobbyOpen)
        {
            if (boostShopOpen || emoteMenuOpen) return false;
            var entry = new Rect(Screen.width - 146f, 52f, 134f, 36f);
            if (!GUI.Button(entry, "Salon local [L]")) return false;
            localLobbyOpen = true;
            return true;
        }

        LobbySnapshot state = displayedLobbyState;
        if (state != null && !displayedLobbyFinished && state.Phase == LobbyPhase.Placement)
        {
            DrawLobbyPlacement(state);
            return true;
        }

        float width = Mathf.Min(Screen.width - 24f, 520f);
        float height = Mathf.Min(Screen.height - 20f, 480f);
        var panel = new Rect((Screen.width - width) * 0.5f, (Screen.height - height) * 0.5f, width, height);
        GUILayout.BeginArea(panel, GUI.skin.box);
        GUILayout.Label("La Soirée de Mère-grand · Salon local");
        if (state == null || displayedLobbyFinished)
            DrawLobbyConnectionForm();
        else if (state.Phase == LobbyPhase.RolesAssigned)
            DrawLobbyRole(state);
        else
            DrawLobbyWaiting(state);
        if (GUILayout.Button(localServer != null ? "Fermer le salon" : "Retour à la carte", GUILayout.Height(32f)))
            CloseLocalLobby();
        GUILayout.EndArea();
        return true;
    }

    private void DrawLobbyConnectionForm()
    {
        if (localClient != null && !displayedLobbyFinished)
        {
            GUILayout.Label("Connexion au salon…");
            return;
        }
        string error = localClient?.ConnectionError;
        if (!string.IsNullOrEmpty(lobbyInputError)) error = lobbyInputError;
        if (!string.IsNullOrEmpty(error)) GUILayout.Label(error);
        GUILayout.Label("Ton pseudo");
        localName = GUILayout.TextField(localName, 24);
        if (homeLobbyRoute != "join")
        {
            hostPlays = GUILayout.Toggle(hostPlays, "Le créateur joue aussi");
            if (GUILayout.Button("Créer un salon", GUILayout.Height(30f))) CreateLocalLobby();
        }
        if (homeLobbyRoute == "create")
        {
            if (GUILayout.Button("Rejoindre plutôt un salon")) homeLobbyRoute = "join";
            return;
        }
        GUILayout.Space(10f);
        GUILayout.Label("Adresse IPv4 et port du créateur");
        localAddress = GUILayout.TextField(localAddress, 24);
        GUILayout.Label("Code à six chiffres");
        localCode = GUILayout.TextField(localCode, 6);
        if (GUILayout.Button("Rejoindre le salon", GUILayout.Height(30f))) JoinLocalLobby();
        if (homeLobbyRoute == "join" && GUILayout.Button("Créer plutôt un salon")) homeLobbyRoute = "create";
    }

    private void DrawLobbyWaiting(LobbySnapshot state)
    {
        if (state.IsHost && localEndpoints.Length > 0)
        {
            if (GUILayout.Button($"Adresse : {localEndpoints[endpointIndex]}  ·  Code : {state.Code}"))
                endpointIndex = (endpointIndex + 1) % localEndpoints.Length;
            if (GUILayout.Button("Copier l’adresse et le code"))
                GUIUtility.systemCopyBuffer = $"{localEndpoints[endpointIndex]} · Code {state.Code}";
        }
        else
        {
            GUILayout.Label($"Code du salon · {state.Code}");
        }
        int players = Array.FindAll(state.Seats, seat => !seat.Observer).Length;
        GUILayout.Label($"{players}/{LobbyProtocol.MaxPlayers} joueurs · {state.WolfCount} loup(s)");
        lobbySeatScroll = GUILayout.BeginScrollView(lobbySeatScroll, GUILayout.ExpandHeight(true),
            GUILayout.MinHeight(36f));
        foreach (LobbySeat seat in state.Seats)
        {
            string status = seat.Observer ? "MJ observateur" : seat.Ready ? "Prêt" : "En attente";
            GUILayout.Label($"{seat.Name}{(seat.IsHost && !seat.Observer ? " · Créateur" : "")} · {status}");
        }
        GUILayout.EndScrollView();
        DrawLobbyNotice(state);
        if (!state.Observer && GUILayout.Button(state.Ready ? "Annuler Prêt" : "Je suis prêt"))
            localClient.Send(LobbyCommand.Ready, state.Ready ? 0 : 1);
        if (!state.IsHost) return;
        GUILayout.BeginHorizontal();
        if (GUILayout.Button("− Loup")) localClient.Send(LobbyCommand.WolfCount, state.WolfCount - 1);
        if (GUILayout.Button("+ Loup")) localClient.Send(LobbyCommand.WolfCount, state.WolfCount + 1);
        GUILayout.EndHorizontal();
        if (GUILayout.Button("Lancer le placement", GUILayout.Height(32f)))
            localClient.Send(LobbyCommand.Launch);
    }

    private void DrawLobbyPlacement(LobbySnapshot state)
    {
        float width = Mathf.Min(Screen.width - 24f, 420f);
        var panel = new Rect(12f, 12f, width, 115f);
        GUILayout.BeginArea(panel, GUI.skin.box);
        int placed = Array.FindAll(state.Seats, seat => seat.HasStart).Length;
        int players = Array.FindAll(state.Seats, seat => !seat.Observer).Length;
        GUILayout.Label($"Placement · {placed}/{players} joueurs");
        GUILayout.Label(state.Observer ? "Le MJ observe les placements."
            : ValidLobbyStart(state.OwnStart) ? $"Ton départ · {destinations[state.OwnStart]}"
            : "Choisis ton point de départ sur la carte.");
        DrawLobbyNotice(state);
        GUILayout.EndArea();

        if (!state.Observer)
        {
            for (int i = 0; i < destinations.Length; i++)
            {
                Vector3 point = sceneCamera.WorldToScreenPoint(spawnPoints[i]);
                var marker = new Rect(point.x - 65f, Mathf.Max(130f, Screen.height - point.y - 18f), 130f, 36f);
                string label = (state.OwnStart == i ? "✓ " : "") + destinations[i];
                if (GUI.Button(marker, label)) localClient.Send(LobbyCommand.ChooseStart, i);
            }
        }

        if (GUI.Button(new Rect(12f, Screen.height - 45f, 123f, 33f), "Quitter le salon"))
            CloseLocalLobby();
        else if (state.IsHost && GUI.Button(new Rect(Screen.width - 187f, Screen.height - 45f, 175f, 33f),
            "Confirmer les départs"))
            localClient.Send(LobbyCommand.Confirm);
    }

    private void DrawLobbyRole(LobbySnapshot state)
    {
        GUILayout.Label("Placement confirmé · Rôles attribués");
        if (state.Observer)
        {
            GUILayout.Label("Tu observes le salon.");
        }
        else
        {
            GUILayout.Label(state.OwnRole == LobbyRole.Wolf ? "Ton rôle secret · Le Loup"
                : "Ton rôle secret · Rubine");
            if (ValidLobbyStart(state.OwnStart)) GUILayout.Label($"Ton départ · {destinations[state.OwnStart]}");
        }
        GUILayout.Label("Le salon est prêt pour la prochaine étape du jeu en réseau.");
    }

    private void DrawLobbyNotice(LobbySnapshot state)
    {
        string error = localClient.CommandError;
        if (!string.IsNullOrEmpty(error)) GUILayout.Label(error);
        else if (Time.unscaledTime < reminderUntil) GUILayout.Label("On vous attend pour débuter le jeu.");
        else if (!string.IsNullOrEmpty(state.RoomNotice)) GUILayout.Label(state.RoomNotice);
    }

    private bool ValidLobbyStart(int index) => index >= 0 && index < destinations.Length;

    private bool ValidateLocalName()
    {
        localName = localName.Trim();
        lobbyInputError = localName.Length >= 2 && !Array.Exists(localName.ToCharArray(), char.IsControl)
            ? "" : "Choisis un pseudo de 2 à 24 caractères.";
        return lobbyInputError.Length == 0;
    }

    private void CreateLocalLobby()
    {
        if (!ValidateLocalName()) return;
        DisconnectLocalLobby();
        try
        {
            localServer = new LocalLobbyServer(hostPlays, destinations.Length);
            localEndpoints = FindLocalEndpoints(localServer.Port);
            endpointIndex = 0;
            localClient = new LocalLobbyClient(IPAddress.Loopback, localServer.Port,
                localServer.Code, localName, localServer.HostSecret);
        }
        catch (SocketException)
        {
            DisconnectLocalLobby();
            lobbyInputError = "Impossible d’ouvrir un port sur le réseau local.";
        }
    }

    private void JoinLocalLobby()
    {
        if (!ValidateLocalName()) return;
        string[] parts = localAddress.Trim().Split(':');
        if (parts.Length != 2 || !IPAddress.TryParse(parts[0], out IPAddress address) ||
            address.AddressFamily != AddressFamily.InterNetwork ||
            !int.TryParse(parts[1], out int port) || port < 1 || port > 65535)
        {
            lobbyInputError = "Saisis l’adresse et le port affichés par le créateur.";
            return;
        }
        string code = localCode.Trim();
        if (code.Length != 6 || Array.Exists(code.ToCharArray(), c => c < '0' || c > '9'))
        {
            lobbyInputError = "Le code du salon contient six chiffres.";
            return;
        }
        DisconnectLocalLobby();
        localClient = new LocalLobbyClient(address, port, code, localName);
    }

    private static string[] FindLocalEndpoints(int port)
    {
        var addresses = new List<string>();
        try
        {
            foreach (NetworkInterface adapter in NetworkInterface.GetAllNetworkInterfaces())
            {
                if (adapter.OperationalStatus != OperationalStatus.Up) continue;
                foreach (UnicastIPAddressInformation info in adapter.GetIPProperties().UnicastAddresses)
                {
                    IPAddress ip = info.Address;
                    if (ip.AddressFamily != AddressFamily.InterNetwork || IPAddress.IsLoopback(ip)) continue;
                    string endpoint = $"{ip}:{port}";
                    if (!addresses.Contains(endpoint)) addresses.Add(endpoint);
                }
            }
        }
        catch (NetworkInformationException) { }
        catch (PlatformNotSupportedException) { }
        if (addresses.Count == 0) addresses.Add($"127.0.0.1:{port}");
        return addresses.ToArray();
    }

    private void CloseLocalLobby()
    {
        DisconnectLocalLobby();
        localLobbyOpen = false;
        lobbyInputError = "";
    }

    private void DisconnectLocalLobby()
    {
        localClient?.Dispose();
        localServer?.Dispose();
        localClient = null;
        localServer = null;
        displayedLobbyState = null;
        displayedLobbyFinished = false;
        seenReminders = 0;
        reminderUntil = 0f;
    }
}
