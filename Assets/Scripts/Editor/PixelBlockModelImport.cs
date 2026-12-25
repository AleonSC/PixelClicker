// ---- System notes ----
// Editor/PixelBlockModelImport.cs
//   Import settings for the pictures of the Blender models: blocks (Assets/Resources/BlockModels, PixelBlockModels.cs) and devices (Assets/Resources/DeviceModels, PixelDeviceModels.cs): the repository has no .meta files, so the
//   right settings are given here whenever Unity imports one. _Normal = a normal map, _Mask = plain numbers (not a colour), _Color / _Glow = colours (a .png _Color has see-through parts in its alpha).
//   If a block or device looks flat, right-click the folder > Reimport.
// ---------------------------------------------------
using UnityEditor;
using UnityEngine;

public class PixelBlockModelImport : AssetPostprocessor
{
    public override uint GetVersion() => 3;   // (raise it when the settings below change: Unity then imports the pictures again)

    private void OnPreprocessTexture()
    {
        string path = assetPath.Replace('\\', '/');
        if (!path.Contains("/Resources/BlockModels/") && !path.Contains("/Resources/DeviceModels/")) return;
        TextureImporter t = (TextureImporter)assetImporter;
        bool normal = path.Contains("_Normal."), mask = path.Contains("_Mask."), clear = path.EndsWith("_Color.png");   // (clear = see-through: the alpha says how much)
        t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
        t.sRGBTexture = !normal && !mask;
        t.alphaSource = mask || clear ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None;
        t.alphaIsTransparency = false;
        t.mipmapEnabled = true;
        t.anisoLevel = 4;
        t.filterMode = FilterMode.Trilinear;
        t.wrapMode = TextureWrapMode.Clamp;
        t.maxTextureSize = 2048;
        t.textureCompression = TextureImporterCompression.CompressedHQ;
    }
}
