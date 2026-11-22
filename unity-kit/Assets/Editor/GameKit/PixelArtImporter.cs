using UnityEditor;
using UnityEngine;

namespace GameKit.EditorTools
{
    /// <summary>
    /// Assets/Art/ 以下の画像を、ドット絵用の設定で自動インポートする。
    /// Point Filter / 圧縮なし / ミップマップなし / PPU 16 / ピボットは art_index.json に従う。
    /// </summary>
    public class PixelArtImporter : AssetPostprocessor
    {
        public const int DefaultPPU = 16;
        const string ArtRoot = "Assets/Art/";

        void OnPreprocessTexture()
        {
            var path = assetPath.Replace('\\', '/');
            if (!path.StartsWith(ArtRoot)) return;

            var ti = (TextureImporter)assetImporter;
            var index = ArtIndex.Load();
            var entry = index?.FindByFrame(path);
            bool isBackground = path.StartsWith(ArtRoot + "Backgrounds/") || entry?.kind == "background";

            ti.textureType = TextureImporterType.Sprite;
            ti.spriteImportMode = SpriteImportMode.Single;
            ti.spritePixelsPerUnit = index != null && index.pixels_per_unit > 0 ? index.pixels_per_unit : DefaultPPU;
            ti.filterMode = FilterMode.Point;
            ti.textureCompression = TextureImporterCompression.Uncompressed;
            ti.compressionQuality = 100;
            ti.crunchedCompression = false;
            ti.mipmapEnabled = false;
            ti.alphaIsTransparency = true;
            ti.alphaSource = TextureImporterAlphaSource.FromInput;
            ti.isReadable = false;
            ti.wrapMode = isBackground ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
            ti.maxTextureSize = 8192;

            var s = new TextureImporterSettings();
            ti.ReadTextureSettings(s);
            s.spriteMeshType = SpriteMeshType.FullRect;
            s.spriteExtrude = 0;
            s.spriteGenerateFallbackPhysicsShape = !isBackground;
            bool bottom = entry != null ? entry.pivot == "bottom" : IsCharacterPath(path);
            s.spriteAlignment = (int)(bottom ? SpriteAlignment.BottomCenter : SpriteAlignment.Center);
            ti.SetTextureSettings(s);
        }

        static bool IsCharacterPath(string path)
        {
            return path.Contains("/player/") || path.Contains("/enemies/") || path.Contains("/npc/") || path.Contains("/bosses/");
        }
    }
}
