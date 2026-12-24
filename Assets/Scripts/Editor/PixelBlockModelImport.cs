// ---- System notes ----
// Editor/PixelBlockModelImport.cs
//   Import settings for the Blender block models' pictures (Assets/Resources/BlockModels, see PixelBlockModels.cs): the repository has no .meta files, so the
//   right settings are given here whenever Unity imports one. _Normal = a normal map, _Mask = plain numbers (not a colour), _Color / _Glow = colours.
//   If a block looks flat, right-click the folder > Reimport.
// ---------------------------------------------------
using UnityEditor;
using UnityEngine;

public class PixelBlockModelImport : AssetPostprocessor
{
    public override uint GetVersion() => 1;   // (raise it when the settings below change: Unity then imports the pictures again)

    private void OnPreprocessTexture()
    {
        string path = assetPath.Replace('\\', '/');
        if (!path.Contains("/Resources/BlockModels/")) return;
        TextureImporter t = (TextureImporter)assetImporter;
        bool normal = path.Contains("_Normal."), mask = path.Contains("_Mask.");
        t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
        t.sRGBTexture = !normal && !mask;
        t.alphaSource = mask ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None;
        t.alphaIsTransparency = false;
        t.mipmapEnabled = true;
        t.anisoLevel = 4;
        t.filterMode = FilterMode.Trilinear;
        t.wrapMode = TextureWrapMode.Clamp;
        t.maxTextureSize = 2048;
        t.textureCompression = TextureImporterCompression.CompressedHQ;
    }
}
