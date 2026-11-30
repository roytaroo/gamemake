using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Game.Core
{
    /// <summary>T キー（またはUIボタンの OnClick → Toggle）で日本語訳の表示を切り替える。シーンに1つ置く。</summary>
    public class LanguageToggle : MonoBehaviour
    {
        void Update()
        {
#if ENABLE_INPUT_SYSTEM
            var kb = Keyboard.current;
            if (kb != null && kb.tKey.wasPressedThisFrame) Lang.Toggle();
#else
            if (Input.GetKeyDown(KeyCode.T)) Lang.Toggle();
#endif
        }

        /// <summary>UI ボタンから呼ぶ用</summary>
        public void Toggle() => Lang.Toggle();
    }
}
