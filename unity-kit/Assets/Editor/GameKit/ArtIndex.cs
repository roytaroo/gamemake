using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace GameKit.EditorTools
{
    /// <summary>tools/apply_labels.py が書き出す Assets/Art/art_index.json の読み込み</summary>
    [Serializable]
    public class ArtIndex
    {
        public int pixels_per_unit = 16;
        public ArtEntry[] entries = new ArtEntry[0];

        public const string IndexPath = "Assets/Art/art_index.json";

        static ArtIndex cached;
        static DateTime cachedTime;

        public static ArtIndex Load()
        {
            if (!File.Exists(IndexPath)) return null;
            var t = File.GetLastWriteTimeUtc(IndexPath);
            if (cached != null && t == cachedTime) return cached;
            try
            {
                cached = JsonUtility.FromJson<ArtIndex>(File.ReadAllText(IndexPath));
                cachedTime = t;
                cached.BuildLookup();
            }
            catch (Exception e)
            {
                Debug.LogError($"[GameKit] art_index.json を読めません: {e.Message}");
                cached = null;
            }
            return cached;
        }

        Dictionary<string, ArtEntry> byFrame;

        void BuildLookup()
        {
            byFrame = new Dictionary<string, ArtEntry>();
            foreach (var e in entries)
                foreach (var f in e.frames)
                    byFrame[f] = e;
        }

        public ArtEntry FindByFrame(string assetPath)
        {
            if (byFrame == null) BuildLookup();
            byFrame.TryGetValue(assetPath.Replace('\\', '/'), out var e);
            return e;
        }
    }

    [Serializable]
    public class ArtEntry
    {
        public string name;
        public string kind;      // anim / single / background
        public string category;
        public string pivot;     // bottom / center
        public float fps;
        public bool loop;
        public string[] frames = new string[0];
        public int[] size = new int[0];
    }
}
