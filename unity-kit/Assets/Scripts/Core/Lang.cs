using System;
using UnityEngine;

namespace Game.Core
{
    /// <summary>
    /// 英語学習モード。表示は常に英語で、ShowJapanese が true のときだけ日本語訳を添える。
    /// 設定は PlayerPrefs に保存される。
    /// </summary>
    public static class Lang
    {
        const string PrefKey = "lang.show_japanese";
        static bool? showJapanese;

        /// <summary>日本語訳の表示が切り替わったときに呼ばれる</summary>
        public static event Action Changed;

        public static bool ShowJapanese
        {
            get
            {
                if (showJapanese == null) showJapanese = PlayerPrefs.GetInt(PrefKey, 0) == 1;
                return showJapanese.Value;
            }
            set
            {
                if (ShowJapanese == value) return;
                showJapanese = value;
                PlayerPrefs.SetInt(PrefKey, value ? 1 : 0);
                Changed?.Invoke();
            }
        }

        public static void Toggle() => ShowJapanese = !ShowJapanese;

        /// <summary>"{0}" などの埋め込みに対応した書式化</summary>
        public static string Format(string template, params object[] args)
            => args == null || args.Length == 0 ? template : string.Format(template, args);

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() { showJapanese = null; Changed = null; }
    }
}
