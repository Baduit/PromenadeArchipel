using System.Collections.Generic;
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using HarmonyLib;
using UnityEngine;

namespace APPromenade
{
    [BepInPlugin(Guid, "Archipelago for Promenade", Version)]
    public class Plugin : BaseUnityPlugin
    {
        public const string Guid = "ap.promenade";
        public const string Version = "0.1.0";

        public static ManualLogSource Log;
        public static ArchipelagoClient Client;
        public static Plugin Instance;

        private ConfigEntry<string> _host, _slot, _password;
        private bool _showWindow = true;
        private string _status = "Not connected";
        private readonly List<string> _messages = new List<string>();
        private readonly object _messagesLock = new object();
        private Rect _window = new Rect(20, 20, 360, 220);

        private void Awake()
        {
            Log = Logger;
            Instance = this;
            _host = Config.Bind("Connection", "Host", "archipelago.gg:38281", "Server address and port");
            _slot = Config.Bind("Connection", "Slot", "", "Your slot (player) name");
            _password = Config.Bind("Connection", "Password", "", "Room password, if any");

            Client = new ArchipelagoClient();
            Client.OnMessage += AddMessage;
            new Harmony(Guid).PatchAll();
            Runner.Create();
            Log.LogInfo($"Archipelago for Promenade {Version} loaded. F8 toggles the connection window.");
        }

        private void OnDisable() => Log.LogWarning("BepInEx manager object disabled (the Runner keeps the mod going)");
        private void OnDestroy() => Log.LogWarning("BepInEx manager object destroyed (the Runner keeps the mod going)");

        /// <summary>Called every frame by <see cref="Runner"/>.</summary>
        public void Tick()
        {
            while (Client.MainThreadQueue.TryDequeue(out var action))
            {
                try { action(); }
                catch (System.Exception e) { Log.LogError(e); }
            }
            if (ToggleKeyPressed()) _showWindow = !_showWindow;
            GameBridge.ApplyAbilities();
        }

        private void AddMessage(string message)
        {
            lock (_messagesLock)
            {
                _messages.Add(message);
                if (_messages.Count > 6) _messages.RemoveAt(0);
            }
        }

        private bool _legacyInputFailed;

        /// <summary>The game uses the new Input System; the legacy Input class may be disabled.</summary>
        private bool ToggleKeyPressed()
        {
            var keyboard = UnityEngine.InputSystem.Keyboard.current;
            if (keyboard != null) return keyboard.f8Key.wasPressedThisFrame;
            if (_legacyInputFailed) return false;
            try { return Input.GetKeyDown(KeyCode.F8); }
            catch (System.InvalidOperationException) { _legacyInputFailed = true; return false; }
        }

        /// <summary>Called from OnGUI by <see cref="Runner"/>.</summary>
        public void DrawGui()
        {
            if (!_showWindow) return;
            _window = GUI.Window(0x415050, _window, DrawWindow, "Archipelago");
        }

        private void DrawWindow(int id)
        {
            GUILayout.Label(_status);
            if (!Client.Connected)
            {
                _host.Value = LabeledField("Host", _host.Value);
                _slot.Value = LabeledField("Slot", _slot.Value);
                _password.Value = LabeledField("Password", _password.Value);
                if (GUILayout.Button("Connect"))
                {
                    var error = Client.Connect(_host.Value, _slot.Value, _password.Value);
                    _status = error == null
                        ? $"Connected to {_host.Value} as {_slot.Value}"
                        : $"Connection to {_host.Value} as {_slot.Value} failed: {error}";
                    if (error != null) Log.LogWarning(_status);
                }
            }
            else
            {
                GUILayout.Label($"Cog pieces received: {ItemState.CogPieces}  Hook: {ItemState.Hook}  Bag: {ItemState.Bag}");
                lock (_messagesLock)
                    foreach (var m in _messages) GUILayout.Label(m);
                if (GUILayout.Button("Disconnect"))
                {
                    Client.Disconnect();
                    _status = "Not connected";
                }
            }
            GUI.DragWindow();
        }

        private static string LabeledField(string label, string value)
        {
            GUILayout.BeginHorizontal();
            GUILayout.Label(label, GUILayout.Width(70));
            value = GUILayout.TextField(value ?? "");
            GUILayout.EndHorizontal();
            return value;
        }
    }
}
