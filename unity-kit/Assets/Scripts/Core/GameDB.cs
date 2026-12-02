using System;
using System.Collections.Generic;
using UnityEngine;

namespace Game.Core
{
    // Resources/Data/*.json をそのまま読む型（JsonUtility 用。フィールド名は JSON と一致させる）

    [Serializable] public class ItemDef
    {
        public string id, category, sprite, en_name, ja_name, en_desc, ja_desc;
        public int tier, max_stack, damage, mine_power, chop_power, heal, food, stamina, mana_cost, price;
        public bool placeable;
    }
    [Serializable] public class Ingredient { public string id; public int count; }
    [Serializable] public class RecipeDef { public string output, station; public int count; public Ingredient[] ingredients; }
    [Serializable] public class PowerupDef
    {
        public string id, rarity, sprite, en_name, ja_name, en_desc, ja_desc, en_effect, ja_effect, stat, mode;
        public float value;
    }
    [Serializable] public class ChestDef { public string id, rarity, sprite, en_name, ja_name, en_desc, ja_desc; public int base_price; }
    [Serializable] public class DropDef { public string id; public int min, max; public float chance; }
    [Serializable] public class EnemyDef
    {
        public string id, sprite, en_name, ja_name, en_desc, ja_desc, ai;
        public int hp, damage, first_day;
        public float speed;
        public bool is_boss;
        public DropDef[] drops;
    }
    [Serializable] public class TextEntry { public string id, en, ja; }

    [Serializable] class ItemFile { public ItemDef[] items; }
    [Serializable] class RecipeFile { public RecipeDef[] recipes; }
    [Serializable] class PowerupFile { public PowerupDef[] powerups; public ChestDef[] chests; }
    [Serializable] class EnemyFile { public EnemyDef[] enemies; }
    [Serializable] class TextFile { public TextEntry[] entries; }

    /// <summary>ゲームデータ（英語・日本語の両方を持つ）。初回アクセス時に Resources/Data から読み込む。</summary>
    public static class GameDB
    {
        static bool loaded;
        static readonly Dictionary<string, ItemDef> items = new();
        static readonly Dictionary<string, PowerupDef> powerups = new();
        static readonly Dictionary<string, ChestDef> chests = new();
        static readonly Dictionary<string, EnemyDef> enemies = new();
        static readonly Dictionary<string, TextEntry> texts = new();
        static RecipeDef[] recipes = Array.Empty<RecipeDef>();

        public static IReadOnlyDictionary<string, ItemDef> Items { get { Load(); return items; } }
        public static IReadOnlyDictionary<string, PowerupDef> Powerups { get { Load(); return powerups; } }
        public static IReadOnlyDictionary<string, ChestDef> Chests { get { Load(); return chests; } }
        public static IReadOnlyDictionary<string, EnemyDef> Enemies { get { Load(); return enemies; } }
        public static IReadOnlyList<RecipeDef> Recipes { get { Load(); return recipes; } }

        public static ItemDef Item(string id) { Load(); items.TryGetValue(id, out var v); return v; }
        public static PowerupDef Powerup(string id) { Load(); powerups.TryGetValue(id, out var v); return v; }
        public static EnemyDef Enemy(string id) { Load(); enemies.TryGetValue(id, out var v); return v; }

        /// <summary>UI・会話テキスト。見つからなければ id をそのまま返す。</summary>
        public static TextEntry Text(string id)
        {
            Load();
            if (texts.TryGetValue(id, out var t)) return t;
            Debug.LogWarning($"[GameDB] text id が見つかりません: {id}");
            return new TextEntry { id = id, en = id, ja = id };
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() { loaded = false; }   // Domain Reload 無効時の対策

        public static void Load()
        {
            if (loaded) return;
            loaded = true;
            items.Clear(); powerups.Clear(); chests.Clear(); enemies.Clear(); texts.Clear();

            foreach (var x in Read<ItemFile>("items")?.items ?? Array.Empty<ItemDef>()) items[x.id] = x;
            recipes = Read<RecipeFile>("recipes")?.recipes ?? Array.Empty<RecipeDef>();
            var pf = Read<PowerupFile>("powerups");
            foreach (var x in pf?.powerups ?? Array.Empty<PowerupDef>()) powerups[x.id] = x;
            foreach (var x in pf?.chests ?? Array.Empty<ChestDef>()) chests[x.id] = x;
            foreach (var x in Read<EnemyFile>("enemies")?.enemies ?? Array.Empty<EnemyDef>()) enemies[x.id] = x;
            foreach (var name in new[] { "text_ui", "text_dialogue" })
                foreach (var x in Read<TextFile>(name)?.entries ?? Array.Empty<TextEntry>()) texts[x.id] = x;
        }

        static T Read<T>(string name) where T : class
        {
            var asset = Resources.Load<TextAsset>("Data/" + name);
            if (asset == null) { Debug.LogError($"[GameDB] Resources/Data/{name}.json がありません"); return null; }
            try { return JsonUtility.FromJson<T>(asset.text); }
            catch (Exception e) { Debug.LogError($"[GameDB] {name}.json の読み込みに失敗: {e.Message}"); return null; }
        }
    }
}
