using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;

namespace GameKit.EditorTools
{
    /// <summary>
    /// art_index.json の kind=anim を AnimationClip（SpriteRenderer.m_Sprite のキーフレーム）に変換する。
    /// 出力: Assets/Art/Animations/&lt;category&gt;/&lt;name&gt;.anim
    /// 既存クリップは中身だけ上書きするので、Animator からの参照は切れない。
    /// </summary>
    public static class AnimationClipBuilder
    {
        const string OutRoot = "Assets/Art/Animations";

        [MenuItem("GameKit/Reimport Art", priority = 1)]
        public static void ReimportArt()
        {
            AssetDatabase.Refresh();
            if (AssetDatabase.IsValidFolder("Assets/Art"))
                AssetDatabase.ImportAsset("Assets/Art", ImportAssetOptions.ImportRecursive | ImportAssetOptions.ForceUpdate);
            Debug.Log("[GameKit] Assets/Art を再インポートしました");
        }

        [MenuItem("GameKit/Build Animation Clips", priority = 2)]
        public static void BuildAll()
        {
            AssetDatabase.Refresh();
            var index = ArtIndex.Load();
            if (index == null)
            {
                Debug.LogError("[GameKit] Assets/Art/art_index.json がありません。tools/apply_labels.py を実行してください");
                return;
            }

            int built = 0;
            var problems = new List<string>();
            foreach (var e in index.entries)
            {
                if (e.kind != "anim") continue;
                var sprites = new List<Sprite>();
                foreach (var f in e.frames)
                {
                    var sp = AssetDatabase.LoadAssetAtPath<Sprite>(f);
                    if (sp == null) problems.Add($"{e.name}: Sprite を読めません {f}");
                    else sprites.Add(sp);
                }
                if (sprites.Count == 0) continue;

                float fps = e.fps > 0 ? e.fps : 10f;
                var clip = new AnimationClip { frameRate = fps };
                var binding = EditorCurveBinding.PPtrCurve("", typeof(SpriteRenderer), "m_Sprite");
                var keys = new ObjectReferenceKeyframe[sprites.Count + 1];
                for (int i = 0; i < sprites.Count; i++)
                    keys[i] = new ObjectReferenceKeyframe { time = i / fps, value = sprites[i] };
                // 最後のフレームも1コマ分表示されるよう終端キーを置く
                keys[sprites.Count] = new ObjectReferenceKeyframe { time = sprites.Count / fps, value = sprites[sprites.Count - 1] };
                AnimationUtility.SetObjectReferenceCurve(clip, binding, keys);

                var settings = AnimationUtility.GetAnimationClipSettings(clip);
                settings.loopTime = e.loop;
                AnimationUtility.SetAnimationClipSettings(clip, settings);

                string folder = EnsureFolder($"{OutRoot}/{e.category}");
                string path = $"{folder}/{e.name}.anim";
                var existing = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
                if (existing != null)
                {
                    EditorUtility.CopySerialized(clip, existing);
                    EditorUtility.SetDirty(existing);
                }
                else
                {
                    AssetDatabase.CreateAsset(clip, path);
                }
                built++;
            }
            AssetDatabase.SaveAssets();

            var sb = new StringBuilder($"[GameKit] AnimationClip を {built} 個作成/更新しました");
            foreach (var p in problems) sb.Append("\n  - ").Append(p);
            if (problems.Count > 0) Debug.LogWarning(sb.ToString());
            else Debug.Log(sb.ToString());
        }

        /// <summary>コマンドラインから: Unity -batchmode -projectPath Game -executeMethod GameKit.EditorTools.AnimationClipBuilder.BatchBuild -quit</summary>
        public static void BatchBuild()
        {
            ReimportArt();
            BuildAll();
        }

        static string EnsureFolder(string path)
        {
            path = path.Replace('\\', '/').TrimEnd('/');
            if (AssetDatabase.IsValidFolder(path)) return path;
            var parent = Path.GetDirectoryName(path).Replace('\\', '/');
            EnsureFolder(parent);
            AssetDatabase.CreateFolder(parent, Path.GetFileName(path));
            return path;
        }
    }
}
