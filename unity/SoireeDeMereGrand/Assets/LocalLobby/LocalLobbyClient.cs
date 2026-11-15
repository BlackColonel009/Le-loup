using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Threading;
using System.Threading.Tasks;

namespace MereGrand.LocalLobby
{
    internal sealed class LocalLobbyClient : IDisposable
    {
        private readonly object gate = new object();
        private readonly TcpClient socket = new TcpClient(AddressFamily.InterNetwork);
        private readonly Queue<(LobbyCommand Command, int Value)> outgoing =
            new Queue<(LobbyCommand, int)>();
        private volatile bool disposed;
        private volatile bool finished;
        private volatile LobbySnapshot state;
        private volatile string connectionError = "";
        private volatile string commandError = "";

        public LobbySnapshot State => state;
        public bool Finished => finished;
        public string ConnectionError => connectionError;
        public string CommandError => commandError;

        public LocalLobbyClient(IPAddress address, int port, string code, string name, string secret = "")
        {
            new Thread(() => Run(address, port, code, name, secret))
            {
                IsBackground = true, Name = "Client Mère-grand LAN"
            }.Start();
        }

        public void Send(LobbyCommand command, int value = 0)
        {
            lock (gate)
            {
                if (disposed || finished || state == null) return;
                if (outgoing.Count >= 32)
                {
                    commandError = "Attends la réponse du salon.";
                    return;
                }
                outgoing.Enqueue((command, value));
                Monitor.Pulse(gate);
            }
        }

        private void Run(IPAddress address, int port, string code, string name, string secret)
        {
            try
            {
                Task connection = socket.ConnectAsync(address, port);
                if (Task.WhenAny(connection, Task.Delay(4000)).GetAwaiter().GetResult() != connection)
                {
                    connectionError = "Le salon ne répond pas. Vérifie son adresse.";
                    return;
                }
                connection.GetAwaiter().GetResult();
                socket.NoDelay = true;
                socket.SendTimeout = 3000;
                socket.ReceiveTimeout = 5000;
                using var stream = socket.GetStream();
                using var reader = new BinaryReader(stream);
                using var writer = new BinaryWriter(stream);
                writer.Write(LobbyProtocol.Version);
                LobbyProtocol.WriteText(writer, code);
                LobbyProtocol.WriteText(writer, name);
                LobbyProtocol.WriteText(writer, secret);
                writer.Flush();

                if (!reader.ReadBoolean())
                {
                    connectionError = LobbyProtocol.ReadText(reader);
                    return;
                }
                state = LobbyProtocol.ReadSnapshot(reader);

                while (!disposed)
                {
                    (LobbyCommand command, int value) = (LobbyCommand.Poll, 0);
                    lock (gate)
                    {
                        if (outgoing.Count == 0 && !disposed) Monitor.Wait(gate, 220);
                        if (disposed) return;
                        if (outgoing.Count > 0) (command, value) = outgoing.Dequeue();
                    }
                    writer.Write((byte)command);
                    writer.Write(value);
                    writer.Flush();
                    LobbySnapshot next = LobbyProtocol.ReadSnapshot(reader);
                    if (command != LobbyCommand.Poll) commandError = next.Error;
                    state = next;
                }
            }
            catch (Exception error) when (error is IOException || error is InvalidDataException || error is SocketException ||
                error is ObjectDisposedException || error is ArgumentException ||
                error is InvalidOperationException)
            {
                if (!disposed)
                    connectionError = state == null ? "Connexion impossible. Vérifie l’adresse et le réseau."
                        : "La connexion au salon est interrompue.";
            }
            finally
            {
                socket.Close();
                finished = true;
            }
        }

        public void Dispose()
        {
            lock (gate)
            {
                disposed = true;
                outgoing.Clear();
                Monitor.Pulse(gate);
            }
            socket.Close();
        }
    }
}
