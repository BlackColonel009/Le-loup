using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Threading;

namespace MereGrand.LocalLobby
{
    internal sealed class LocalLobbyServer : IDisposable
    {
        private sealed class Player
        {
            public string Name;
            public bool IsHost;
            public bool Observer;
            public bool Ready;
            public int Start = -1;
            public LobbyRole Role;
            public int Reminders;
        }

        private readonly object gate = new object();
        private readonly TcpListener listener;
        private readonly HashSet<TcpClient> connections = new HashSet<TcpClient>();
        private readonly List<Player> players = new List<Player>();
        private readonly Random random = new Random(Guid.NewGuid().GetHashCode());
        private readonly int startCount;
        private readonly bool hostPlays;
        private bool stopped;
        private LobbyPhase phase;
        private int wolfCount = 1;
        private string roomNotice = "";

        public int Port { get; }
        public string Code { get; }
        public string HostSecret { get; } = Guid.NewGuid().ToString("N");

        public LocalLobbyServer(bool hostPlays, int startCount)
        {
            this.hostPlays = hostPlays;
            this.startCount = startCount;
            Code = random.Next(0, 1000000).ToString("D6");
            listener = new TcpListener(IPAddress.Any, 0);
            listener.Start(LobbyProtocol.MaxPlayers + 4);
            Port = ((IPEndPoint)listener.LocalEndpoint).Port;
            new Thread(Accept) { IsBackground = true, Name = "Mère-grand LAN" }.Start();
        }

        private void Accept()
        {
            try
            {
                while (true)
                {
                    TcpClient socket = listener.AcceptTcpClient();
                    lock (gate)
                    {
                        if (stopped || connections.Count >= LobbyProtocol.MaxPlayers + 8)
                        {
                            socket.Close();
                            continue;
                        }
                        connections.Add(socket);
                    }
                    new Thread(() => Serve(socket)) { IsBackground = true }.Start();
                }
            }
            catch (SocketException) { Dispose(); }
            catch (ObjectDisposedException) { }
        }

        private void Serve(TcpClient socket)
        {
            Player player = null;
            try
            {
                socket.NoDelay = true;
                socket.ReceiveTimeout = 8000;
                socket.SendTimeout = 3000;
                using var stream = socket.GetStream();
                using var reader = new BinaryReader(stream);
                using var writer = new BinaryWriter(stream);
                using var responseBuffer = new MemoryStream(2048);
                using var response = new BinaryWriter(responseBuffer);
                byte version = reader.ReadByte();
                string code = LobbyProtocol.ReadText(reader);
                string name = LobbyProtocol.ReadText(reader).Trim();
                string secret = LobbyProtocol.ReadText(reader);
                var endpoint = (IPEndPoint)socket.Client.RemoteEndPoint;
                string refusal;
                lock (gate)
                    refusal = Join(version, code, name, secret, endpoint, out player);
                writer.Write(player != null);
                if (player == null)
                {
                    LobbyProtocol.WriteText(writer, refusal);
                    writer.Flush();
                    return;
                }
                LobbySnapshot state;
                lock (gate) state = Snapshot(player, "");
                SendSnapshot(writer, response, responseBuffer, state);

                while (true)
                {
                    LobbyCommand command = (LobbyCommand)reader.ReadByte();
                    int argument = reader.ReadInt32();
                    lock (gate)
                    {
                        if (stopped) return;
                        state = Snapshot(player, Apply(player, command, argument));
                    }
                    SendSnapshot(writer, response, responseBuffer, state);
                }
            }
            catch (Exception error) when (error is IOException || error is InvalidDataException || error is SocketException ||
                error is ObjectDisposedException || error is ArgumentException ||
                error is InvalidOperationException) { }
            finally
            {
                bool closeRoom = false;
                lock (gate)
                {
                    connections.Remove(socket);
                    if (player != null && players.Remove(player) && !stopped)
                    {
                        closeRoom = player.IsHost;
                        if (!closeRoom && phase != LobbyPhase.Waiting)
                        {
                            phase = LobbyPhase.Waiting;
                            ResetReadiness();
                            roomNotice = $"{player.Name} a quitté le salon. Confirmez à nouveau.";
                        }
                    }
                }
                socket.Close();
                if (closeRoom) Dispose();
            }
        }

        private static void SendSnapshot(BinaryWriter socket, BinaryWriter response,
            MemoryStream buffer, LobbySnapshot state)
        {
            buffer.SetLength(0);
            LobbyProtocol.WriteSnapshot(response, state);
            socket.Write(buffer.GetBuffer(), 0, (int)buffer.Length);
            socket.Flush();
        }

        private string Join(byte version, string code, string name, string secret, IPEndPoint endpoint,
            out Player player)
        {
            player = null;
            if (stopped || version != LobbyProtocol.Version) return "Version du salon incompatible.";
            if (code != Code) return "Le code du salon est incorrect.";
            if (name.Length < 2 || name.Length > 24 || Array.Exists(name.ToCharArray(), char.IsControl))
                return "Choisis un pseudo de 2 à 24 caractères.";
            bool host = secret == HostSecret && IPAddress.IsLoopback(endpoint.Address);
            if (secret.Length > 0 && !host) return "Accès créateur refusé.";
            bool ownerPresent = players.Exists(p => p.IsHost);
            if (host == ownerPresent) return host ? "Le créateur est déjà connecté." : "Le salon ouvre bientôt.";
            if (phase != LobbyPhase.Waiting) return "Le placement a déjà commencé.";
            if ((!host || hostPlays) && PlayerCount() >= LobbyProtocol.MaxPlayers) return "Le salon est complet.";
            if (players.Exists(p => string.Equals(p.Name, name, StringComparison.OrdinalIgnoreCase)))
                return "Ce pseudo est déjà utilisé dans le salon.";

            player = new Player { Name = name, IsHost = host, Observer = host && !hostPlays };
            players.Add(player);
            return "";
        }

        private string Apply(Player player, LobbyCommand command, int argument)
        {
            switch (command)
            {
                case LobbyCommand.Poll:
                    return "";
                case LobbyCommand.Ready:
                    if (player.Observer || phase != LobbyPhase.Waiting || (argument != 0 && argument != 1))
                        return "La confirmation est indisponible.";
                    player.Ready = argument == 1;
                    return "";
                case LobbyCommand.WolfCount:
                    if (!player.IsHost || phase != LobbyPhase.Waiting ||
                        argument < 1 || argument >= LobbyProtocol.MaxPlayers)
                        return "Ce réglage est indisponible.";
                    if (wolfCount != argument)
                    {
                        wolfCount = argument;
                        ResetReadiness();
                        roomNotice = "Composition modifiée. Confirmez à nouveau.";
                    }
                    return "";
                case LobbyCommand.Launch:
                    if (!player.IsHost || phase != LobbyPhase.Waiting) return "Lancement indisponible.";
                    foreach (Player member in players)
                        if (!member.Observer && !member.Ready && member != player) member.Reminders++;
                    if (PlayerCount() < LobbyProtocol.MinPlayers) return "Il faut au moins deux joueurs.";
                    if (wolfCount >= PlayerCount()) return "Il faut au moins une Rubine.";
                    if (players.Exists(p => !p.Observer && !p.Ready)) return "On attend les joueurs non prêts.";
                    phase = LobbyPhase.Placement;
                    roomNotice = "";
                    return "";
                case LobbyCommand.ChooseStart:
                    if (player.Observer || phase != LobbyPhase.Placement ||
                        argument < 0 || argument >= startCount)
                        return "Cet emplacement est indisponible.";
                    player.Start = argument;
                    return "";
                case LobbyCommand.Confirm:
                    if (!player.IsHost || phase != LobbyPhase.Placement) return "Confirmation indisponible.";
                    if (players.Exists(p => !p.Observer && p.Start < 0)) return "Tous les joueurs doivent se placer.";
                    AssignRoles();
                    phase = LobbyPhase.RolesAssigned;
                    return "";
                default:
                    return "Commande de salon inconnue.";
            }
        }

        private void AssignRoles()
        {
            List<Player> order = players.FindAll(p => !p.Observer);
            for (int i = order.Count - 1; i > 0; i--)
            {
                int j = random.Next(i + 1);
                Player swap = order[i];
                order[i] = order[j];
                order[j] = swap;
            }
            for (int i = 0; i < order.Count; i++)
                order[i].Role = i < wolfCount ? LobbyRole.Wolf : LobbyRole.Rubine;
        }

        private void ResetReadiness()
        {
            foreach (Player member in players)
            {
                member.Ready = false;
                member.Start = -1;
                member.Role = LobbyRole.None;
            }
        }

        private int PlayerCount()
        {
            int count = 0;
            foreach (Player player in players)
                if (!player.Observer) count++;
            return count;
        }

        private LobbySnapshot Snapshot(Player player, string error)
        {
            var seats = new LobbySeat[players.Count];
            for (int i = 0; i < players.Count; i++)
            {
                Player member = players[i];
                seats[i] = new LobbySeat(member.Name, member.IsHost, member.Observer, member.Ready,
                    member.Start >= 0);
            }
            return new LobbySnapshot
            {
                Code = Code, Phase = phase, WolfCount = wolfCount, Seats = seats,
                IsHost = player.IsHost, Observer = player.Observer, Ready = player.Ready,
                OwnStart = player.Start, OwnRole = player.Role, ReminderCount = player.Reminders,
                Error = error, RoomNotice = roomNotice
            };
        }

        public void Dispose()
        {
            TcpClient[] sockets;
            lock (gate)
            {
                if (stopped) return;
                stopped = true;
                sockets = new TcpClient[connections.Count];
                connections.CopyTo(sockets);
                connections.Clear();
            }
            listener.Stop();
            foreach (TcpClient socket in sockets) socket.Close();
        }
    }
}
