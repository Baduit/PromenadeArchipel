using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using Archipelago.MultiClient.Net;
using Archipelago.MultiClient.Net.Enums;
using Archipelago.MultiClient.Net.Packets;

namespace APPromenade
{
    /// <summary>
    /// Thin wrapper around Archipelago.MultiClient.Net. Network callbacks arrive on other threads, so anything
    /// that touches Unity goes through <see cref="MainThreadQueue"/> and is run from Plugin.Update.
    /// </summary>
    public class ArchipelagoClient
    {
        public const string GameName = "Promenade";
        public const string ApVersion = "0.6.8";

        public ArchipelagoSession Session { get; private set; }
        public bool Connected => Session != null && Session.Socket.Connected;
        public Dictionary<string, object> SlotData { get; private set; } = new Dictionary<string, object>();

        public readonly ConcurrentQueue<Action> MainThreadQueue = new ConcurrentQueue<Action>();
        public event Action<string> OnMessage;

        private readonly HashSet<long> _sentLocations = new HashSet<long>();
        private bool _goalSent;

        public string Connect(string host, string slot, string password)
        {
            Disconnect();
            LoginResult result;
            try
            {
                Session = ArchipelagoSessionFactory.CreateSession(host);
                Session.Items.ItemReceived += _ => MainThreadQueue.Enqueue(() => ItemState.Refresh(this));
                Session.MessageLog.OnMessageReceived += msg => OnMessage?.Invoke(msg.ToString());
                Session.Socket.SocketClosed += reason => OnMessage?.Invoke($"Disconnected: {reason}");
                result = Session.TryConnectAndLogin(GameName, slot, ItemsHandlingFlags.AllItems, new Version(ApVersion),
                    password: string.IsNullOrEmpty(password) ? null : password);
            }
            catch (Exception e)
            {
                result = new LoginFailure(e.GetBaseException().Message);
            }

            if (result is LoginSuccessful success)
            {
                SlotData = success.SlotData ?? new Dictionary<string, object>();
                DoorState.Load(SlotData);
                _sentLocations.Clear();
                foreach (var id in Session.Locations.AllLocationsChecked) _sentLocations.Add(id);
                _goalSent = false;
                MainThreadQueue.Enqueue(() =>
                {
                    ItemState.Refresh(this);
                    GameBridge.ResendCollectedLocations(this);
                });
                return null;
            }

            var failure = (LoginFailure)result;
            Session = null;
            return string.Join("\n", failure.Errors.Concat(failure.ErrorCodes.Select(c => c.ToString())));
        }

        public void Disconnect()
        {
            try { Session?.Socket.DisconnectAsync(); } catch { /* ignored */ }
            Session = null;
        }

        public void SendLocation(long locationId)
        {
            if (!Connected || !_sentLocations.Add(locationId)) return;
            Plugin.Log.LogInfo($"Check location {locationId}");
            Session.Locations.CompleteLocationChecks(locationId);
        }

        /// <summary>True once the location is checked, by this client or by the server (e.g. a !collect).</summary>
        public bool IsLocationChecked(long locationId)
        {
            if (_sentLocations.Contains(locationId)) return true;
            return Session != null && Session.Locations.AllLocationsChecked.Contains(locationId);
        }

        public void SendGoal()
        {
            if (!Connected || _goalSent) return;
            _goalSent = true;
            Session.Socket.SendPacket(new StatusUpdatePacket { Status = ArchipelagoClientState.ClientGoal });
            OnMessage?.Invoke("Goal complete!");
        }

        /// <summary>Count of each item id received so far (the server always resends everything on connect).</summary>
        public Dictionary<long, int> ReceivedCounts()
        {
            var counts = new Dictionary<long, int>();
            if (Session == null) return counts;
            foreach (var item in Session.Items.AllItemsReceived)
            {
                counts.TryGetValue(item.ItemId, out var n);
                counts[item.ItemId] = n + 1;
            }
            return counts;
        }
    }
}
