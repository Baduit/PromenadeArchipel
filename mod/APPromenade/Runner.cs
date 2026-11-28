using UnityEngine;

namespace APPromenade
{
    /// <summary>
    /// Drives the plugin's per-frame work and UI from our own hidden, persistent GameObject instead of BepInEx's
    /// manager object, which some games disable or destroy. HideAndDontSave also hides it from
    /// FindObjectsOfType, which games often use to clean up objects.
    /// </summary>
    public class Runner : MonoBehaviour
    {
        private bool _loggedUpdate, _loggedGui;

        public static void Create()
        {
            var go = new GameObject("APPromenade.Runner") { hideFlags = HideFlags.HideAndDontSave };
            DontDestroyOnLoad(go);
            go.AddComponent<Runner>();
        }

        private void Update()
        {
            if (!_loggedUpdate) { _loggedUpdate = true; Plugin.Log.LogInfo("Runner: first Update"); }
            Plugin.Instance.Tick();
        }

        private void OnGUI()
        {
            if (!_loggedGui) { _loggedGui = true; Plugin.Log.LogInfo("Runner: first OnGUI"); }
            Plugin.Instance.DrawGui();
        }

        private void OnDisable() => Plugin.Log.LogWarning("Runner disabled");
        private void OnDestroy() => Plugin.Log.LogWarning("Runner destroyed");
    }
}
