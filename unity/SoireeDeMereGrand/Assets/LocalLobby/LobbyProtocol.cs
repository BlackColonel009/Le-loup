using System;
using System.IO;
using System.Text;

namespace MereGrand.LocalLobby
{
    internal enum LobbyPhase : byte { Waiting, Placement, RolesAssigned }
    internal enum LobbyRole : byte { None, Rubine, Wolf }
    internal enum LobbyCommand : byte { Poll, Ready, WolfCount, Launch, ChooseStart, Confirm }

    internal sealed class LobbySeat
    {
        public readonly string Name;
        public readonly bool IsHost;
        public readonly bool Observer;
        public readonly bool Ready;
        public readonly bool HasStart;

        public LobbySeat(string name, bool host, bool observer, bool ready, bool hasStart)
        {
            Name = name;
            IsHost = host;
            Observer = observer;
            Ready = ready;
            HasStart = hasStart;
        }
    }

    internal sealed class LobbySnapshot
    {
        public string Code;
        public LobbyPhase Phase;
        public int WolfCount;
        public LobbySeat[] Seats;
        public bool IsHost;
        public bool Observer;
        public bool Ready;
        public int OwnStart;
        public LobbyRole OwnRole;
        public int ReminderCount;
        public string Error;
        public string RoomNotice;
    }

    internal static class LobbyProtocol
    {
        public const byte Version = 1;
        public const int MaxPlayers = 20;
        public const int MinPlayers = 2;
        private static readonly Encoding Utf8 = new UTF8Encoding(false, true);
        private const int MaxTextBytes = 512;

        public static void WriteText(BinaryWriter writer, string text)
        {
            byte[] bytes = Utf8.GetBytes(text ?? "");
            if (bytes.Length > MaxTextBytes) throw new InvalidDataException("Texte trop long.");
            writer.Write((ushort)bytes.Length);
            writer.Write(bytes);
        }

        public static string ReadText(BinaryReader reader)
        {
            int length = reader.ReadUInt16();
            if (length > MaxTextBytes) throw new InvalidDataException("Texte trop long.");
            byte[] bytes = reader.ReadBytes(length);
            if (bytes.Length != length) throw new EndOfStreamException();
            return Utf8.GetString(bytes);
        }

        public static void WriteSnapshot(BinaryWriter writer, LobbySnapshot state)
        {
            WriteText(writer, state.Code);
            writer.Write((byte)state.Phase);
            writer.Write((byte)state.WolfCount);
            writer.Write((byte)state.Seats.Length);
            foreach (LobbySeat seat in state.Seats)
            {
                WriteText(writer, seat.Name);
                writer.Write(seat.IsHost);
                writer.Write(seat.Observer);
                writer.Write(seat.Ready);
                writer.Write(seat.HasStart);
            }
            writer.Write(state.IsHost);
            writer.Write(state.Observer);
            writer.Write(state.Ready);
            writer.Write(state.OwnStart);
            writer.Write((byte)state.OwnRole);
            writer.Write(state.ReminderCount);
            WriteText(writer, state.Error);
            WriteText(writer, state.RoomNotice);
            writer.Flush();
        }

        public static LobbySnapshot ReadSnapshot(BinaryReader reader)
        {
            var state = new LobbySnapshot
            {
                Code = ReadText(reader),
                Phase = (LobbyPhase)reader.ReadByte(),
                WolfCount = reader.ReadByte()
            };
            int seats = reader.ReadByte();
            if (seats > MaxPlayers + 1 || state.Phase > LobbyPhase.RolesAssigned)
                throw new InvalidDataException("État du salon invalide.");
            state.Seats = new LobbySeat[seats];
            for (int i = 0; i < seats; i++)
                state.Seats[i] = new LobbySeat(ReadText(reader), reader.ReadBoolean(),
                    reader.ReadBoolean(), reader.ReadBoolean(), reader.ReadBoolean());
            state.IsHost = reader.ReadBoolean();
            state.Observer = reader.ReadBoolean();
            state.Ready = reader.ReadBoolean();
            state.OwnStart = reader.ReadInt32();
            state.OwnRole = (LobbyRole)reader.ReadByte();
            state.ReminderCount = reader.ReadInt32();
            state.Error = ReadText(reader);
            state.RoomNotice = ReadText(reader);
            return state;
        }
    }
}
