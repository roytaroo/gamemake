using TMPro;
using UnityEngine;

namespace Game.Core
{
    /// <summary>
    /// 英語を常に表示し、日本語モードのときだけ下に日本語訳を出すテキスト。
    /// - english: 英語を表示する TMP_Text（必須）
    /// - japanese: 日本語訳を表示する TMP_Text（任意。無ければ english の下の行に追記する）
    /// - textId を設定すると text_ui / text_dialogue から自動で読み込む。
    ///   コードから Set(en, ja) / SetItemName(itemId) なども使える。
    /// </summary>
    public class BilingualText : MonoBehaviour
    {
        [SerializeField] TMP_Text english;
        [SerializeField] TMP_Text japanese;
        [SerializeField] string textId;
        [SerializeField, Tooltip("日本語を追記するときの色（japanese が未設定の場合）")]
        Color inlineJapaneseColor = new Color(1f, 0.85f, 0.5f);

        string en = "", ja = "";
        object[] args;

        void Awake()
        {
            if (english == null) english = GetComponent<TMP_Text>();
            if (!string.IsNullOrEmpty(textId)) SetId(textId);
        }

        void OnEnable() { Lang.Changed += Refresh; Refresh(); }
        void OnDisable() { Lang.Changed -= Refresh; }

        public void SetId(string id, params object[] formatArgs)
        {
            var t = GameDB.Text(id);
            textId = id;
            Set(t.en, t.ja, formatArgs);
        }

        public void SetItemName(string itemId)
        {
            var d = GameDB.Item(itemId);
            if (d != null) Set(d.en_name, d.ja_name);
            else
            {
                var p = GameDB.Powerup(itemId);
                if (p != null) Set(p.en_name, p.ja_name);
                else Set(itemId, itemId);
            }
        }

        public void SetItemDescription(string itemId)
        {
            var d = GameDB.Item(itemId);
            if (d != null) { Set(d.en_desc, d.ja_desc); return; }
            var p = GameDB.Powerup(itemId);
            if (p != null) Set($"{p.en_desc}\n<b>{p.en_effect}</b>", $"{p.ja_desc}\n<b>{p.ja_effect}</b>");
        }

        public void Set(string englishText, string japaneseText, params object[] formatArgs)
        {
            en = englishText ?? "";
            ja = japaneseText ?? "";
            args = formatArgs;
            Refresh();
        }

        public void Refresh()
        {
            if (english == null) return;
            string e = Lang.Format(en, args), j = Lang.Format(ja, args);
            if (japanese != null)
            {
                english.text = e;
                japanese.text = j;
                japanese.gameObject.SetActive(Lang.ShowJapanese && !string.IsNullOrEmpty(j));
            }
            else
            {
                english.text = Lang.ShowJapanese && !string.IsNullOrEmpty(j)
                    ? $"{e}\n<size=80%><color=#{ColorUtility.ToHtmlStringRGB(inlineJapaneseColor)}>{j}</color></size>"
                    : e;
            }
        }
    }
}
