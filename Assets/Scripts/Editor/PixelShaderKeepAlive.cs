// ---- System notes (moved here from CLAUDE.md) ----
// Editor/PixelShaderKeepAlive.cs
//   Editor-only ([InitializeOnLoad], menu Pixel Clicker > Rebuild Shader Keep-Alive Materials): creates tiny materials in
//   Assets/Resources/PixelShaderKeep with _EMISSION / transparent keywords switched on (URP Lit, Simple Lit, Standard). Needed because
//   builds strip shader variants no saved material uses, which killed every glow / lava crack that is switched on from code with
//   EnableKeyword (Luminescent, Solar, Meteor, bomb / pad lights). Any new runtime keyword toggle needs a matching keep-alive
//   material. Because that alone did not fix builds, glow no longer relies on keywords only: PixelLooks.AddGlowShell draws a thin
//   unlit coloured copy of the mesh (Sprites/Default, OverlayMaterial) over every glowing / emissive non-translucent pixel (plus a
//   separate soft billboard halo AddGlowHalo, hidden with hideGlowHalo) (live cube UpdateGlowShell, falling copies,
//   CreateDisplayPixel; disableGlowShell, glowShellExtra on PixelClicker - stored as "off" / "extra" so a scene serialized before the
//   fields existed still gets the shell) and over the meteor rock (lava-crack overlay texture rockLavaOverlay). Face marks (Vacuum
//   circles, colour-blind shapes) use PixelLooks.OverlayMaterial (render queue after the pixel).
//   The Blender block models (PixelBlockModels.cs) get their own copies too (normal + metal map, with and without glow, solid and see-through: MakeModelCopy).
// ---------------------------------------------------
using UnityEditor;
using UnityEngine;

/// <summary>
/// Keeps shader variants alive in built games.
///
/// The game switches emission (glowing pixels, the meteor's lava cracks, bomb / pad lights...) and transparency on from code at
/// run time (Material.EnableKeyword("_EMISSION") and friends). In the Editor that always works, but a BUILD only contains the
/// shader variants that some saved material uses - the others are stripped, so glow and lava streaks silently disappear.
///
/// This script creates a few tiny materials in Assets/Resources/PixelShaderKeep that have those keywords switched on. Anything in
/// a Resources folder goes into the build with its variants, so the shaders then keep them. It runs by itself when the Editor
/// loads (only creating what is missing); Pixel Clicker > Rebuild Shader Keep-Alive Materials recreates them.
/// </summary>
[InitializeOnLoad]
public static class PixelShaderKeepAlive
{
    private const string Folder = "Assets/Resources/PixelShaderKeep";

    private static readonly string[] ShaderNames =
    {
        "Universal Render Pipeline/Lit",
        "Universal Render Pipeline/Simple Lit",
        "Standard",
    };

    private static double readyAt;

    static PixelShaderKeepAlive()
    {
        // Don't touch the asset database while Unity is still compiling or importing (that gives the red
        // "TransientArtifactProvider ... transient artifacts are getting updated" error). Wait until the Editor is idle.
        readyAt = EditorApplication.timeSinceStartup + 3.0;
        EditorApplication.update += WaitUntilIdle;
    }

    private static void WaitUntilIdle()
    {
        if (EditorApplication.timeSinceStartup < readyAt) return;
        if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode)
        {
            readyAt = EditorApplication.timeSinceStartup + 2.0;
            return;
        }

        EditorApplication.update -= WaitUntilIdle;
        if (SessionState.GetBool("PixelShaderKeepAlive.Done", false)) return; // once per Editor session
        SessionState.SetBool("PixelShaderKeepAlive.Done", true);
        try { Ensure(false); }
        catch (System.Exception e) { Debug.LogWarning("PixelShaderKeepAlive: could not create the materials (" + e.Message + "). Use Pixel Clicker > Rebuild Shader Keep-Alive Materials."); }
    }

    [MenuItem("Pixel Clicker/Rebuild Shader Keep-Alive Materials")]
    private static void Rebuild() => Ensure(true);

    private static void Ensure(bool force)
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling) return;

        bool any = false;
        bool urp = UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline != null;
        AssetDatabase.StartAssetEditing(); // one batch instead of many separate imports
        try
        {
        foreach (string shaderName in ShaderNames)
        {
            // The built-in Standard shader is pink in a URP project and is never used there: leave it out (and remove old copies).
            bool standard = shaderName == "Standard";
            if (standard && urp)
            {
                foreach (string suffix in new[] { "_Emission", "_Transparent", "_TransparentEmission" })
                    if (AssetDatabase.LoadAssetAtPath<Material>(Folder + "/Standard" + suffix + ".mat") != null)
                        { AssetDatabase.DeleteAsset(Folder + "/Standard" + suffix + ".mat"); any = true; }
                continue;
            }
            Shader shader = Shader.Find(shaderName);
            if (shader == null) continue;

            string tag = shaderName.Replace("Universal Render Pipeline/", "URP ").Replace(" ", "");
            any |= Make(tag + "_Emission", shader, true, false, force);
            any |= Make(tag + "_Transparent", shader, false, true, force);
            any |= Make(tag + "_TransparentEmission", shader, true, true, force);
        }
        }
        finally
        {
            AssetDatabase.StopAssetEditing();
        }
        any |= MakeSpriteMaterial(force);
        any |= MakeSimpleMaterial("Skybox_PanoramicLL", "Skybox/Panoramic", force, "_MAPPING_LATITUDE_LONGITUDE_LAYOUT");   // (the sky styles need it in builds)
        any |= MakeProjectCopies(force);
        if (any) AssetDatabase.SaveAssets();
    }

    /// <summary>
    /// Copies of the project's own URP / Standard materials (the pixel material, ...) with emission switched on, plus a transparent
    /// copy. A shader variant is only kept when some material uses exactly that combination of keywords, and the game's glow
    /// materials are copies of the pixel material, so the keep-alive copies must start from the real material too.
    /// </summary>
    private static bool MakeProjectCopies(bool force)
    {
        bool any = false;
        int made = 0;
        foreach (string guid in AssetDatabase.FindAssets("t:Material", new[] { "Assets" }))
        {
            string source = AssetDatabase.GUIDToAssetPath(guid);
            if (source.StartsWith(Folder)) continue;
            Material original = AssetDatabase.LoadAssetAtPath<Material>(source);
            if (original == null || original.shader == null) continue;
            string shaderName = original.shader.name;
            if (!shaderName.StartsWith("Universal Render Pipeline/") || shaderName.Contains("Particles") || shaderName.Contains("Unlit")) continue;
            if (made++ >= 10) break; // a project with hundreds of materials doesn't need hundreds of copies

            string safe = original.name.Replace(" ", "").Replace("/", "_");
            any |= MakeCopy("Project_" + safe + "_Emission", original, true, false, force);
            any |= MakeCopy("Project_" + safe + "_TransparentEmission", original, true, true, force);
            any |= MakeModelCopy("Project_" + safe + "_BlockModel", original, "GreatOak", force);      // (normal map + metal map)
            any |= MakeModelCopy("Project_" + safe + "_BlockModelGlow", original, "Meteor", force);    // (... + glow)
            any |= MakeModelCopy("Project_" + safe + "_BlockModelGlass", original, "Glass", force);    // (... see-through)
            any |= MakeModelCopy("Project_" + safe + "_BlockModelGlassGlow", original, "Electric", force);   // (... see-through + glow)
        }
        return any;
    }

    /// <summary>A copy of a project material dressed as one of the Blender block models (PixelBlockModels), so builds keep that mix of maps.</summary>
    private static bool MakeModelCopy(string name, Material original, string model, bool force)
    {
        string path = Folder + "/" + name + ".mat", pictures = "Assets/Resources/BlockModels/" + model;
        bool exists = AssetDatabase.LoadAssetAtPath<Material>(path) != null;
        Texture2D color = AssetDatabase.LoadAssetAtPath<Texture2D>(pictures + "_Color.jpg"), clear = AssetDatabase.LoadAssetAtPath<Texture2D>(pictures + "_Color.png");
        if (color == null) color = clear;   // (see-through models have a .png)
        if ((exists && !force) || color == null) return false;

        if (!AssetDatabase.IsValidFolder(Folder)) AssetDatabase.CreateFolder("Assets/Resources", "PixelShaderKeep");
        if (exists) AssetDatabase.DeleteAsset(path);
        Material m = new Material(original) { name = name };
        PixelBlockModels.Apply(m, color, AssetDatabase.LoadAssetAtPath<Texture2D>(pictures + "_Normal.jpg"),
                               AssetDatabase.LoadAssetAtPath<Texture2D>(pictures + "_Mask.png"), AssetDatabase.LoadAssetAtPath<Texture2D>(pictures + "_Glow.jpg"));
        if (clear != null) PixelBlockModels.MakeSeeThrough(m);
        AssetDatabase.CreateAsset(m, path);
        return true;
    }

    private static bool MakeCopy(string name, Material original, bool emission, bool transparent, bool force)
    {
        string path = Folder + "/" + name + ".mat";
        bool exists = AssetDatabase.LoadAssetAtPath<Material>(path) != null;
        if (exists && !force) return false;

        if (!AssetDatabase.IsValidFolder("Assets/Resources")) AssetDatabase.CreateFolder("Assets", "Resources");
        if (!AssetDatabase.IsValidFolder(Folder)) AssetDatabase.CreateFolder("Assets/Resources", "PixelShaderKeep");
        if (exists) AssetDatabase.DeleteAsset(path);

        Material m = new Material(original) { name = name };
        if (emission)
        {
            m.EnableKeyword("_EMISSION");
            if (m.HasProperty("_EmissionColor")) m.SetColor("_EmissionColor", Color.white);
            m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
        }
        if (transparent && m.HasProperty("_Surface"))
        {
            m.SetFloat("_Surface", 1f);
            m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
        }
        AssetDatabase.CreateAsset(m, path);
        return true;
    }

    /// <summary>A material that uses Sprites/Default, so that shader is included in builds (PixelShaders.SpriteDefault falls back to it).</summary>
    private static bool MakeSpriteMaterial(bool force)
    {
        string path = Folder + "/Sprites_Default.mat";
        bool exists = AssetDatabase.LoadAssetAtPath<Material>(path) != null;
        if (exists && !force) return false;
        Shader shader = Shader.Find("Sprites/Default");
        if (shader == null) return false;

        if (!AssetDatabase.IsValidFolder("Assets/Resources")) AssetDatabase.CreateFolder("Assets", "Resources");
        if (!AssetDatabase.IsValidFolder(Folder)) AssetDatabase.CreateFolder("Assets/Resources", "PixelShaderKeep");
        if (exists) AssetDatabase.DeleteAsset(path);
        AssetDatabase.CreateAsset(new Material(shader) { name = "Sprites_Default" }, path);
        return true;
    }

    /// <summary>A material that simply uses the named shader, so it is included in builds (loaded from Resources at runtime).</summary>
    private static bool MakeSimpleMaterial(string name, string shaderName, bool force, string keyword = null)
    {
        string path = Folder + "/" + name + ".mat";
        bool exists = AssetDatabase.LoadAssetAtPath<Material>(path) != null;
        if (exists && !force) return false;
        Shader shader = Shader.Find(shaderName);
        if (shader == null) return false;
        if (!AssetDatabase.IsValidFolder("Assets/Resources")) AssetDatabase.CreateFolder("Assets", "Resources");
        if (!AssetDatabase.IsValidFolder(Folder)) AssetDatabase.CreateFolder("Assets/Resources", "PixelShaderKeep");
        if (exists) AssetDatabase.DeleteAsset(path);
        Material made = new Material(shader) { name = name };
        if (!string.IsNullOrEmpty(keyword)) made.EnableKeyword(keyword);   // (builds keep only the shader variants some saved material uses)
        AssetDatabase.CreateAsset(made, path);
        return true;
    }

    private static bool Make(string name, Shader shader, bool emission, bool transparent, bool force)
    {
        string path = Folder + "/" + name + ".mat";
        bool exists = AssetDatabase.LoadAssetAtPath<Material>(path) != null;
        if (exists && !force) return false;

        if (!AssetDatabase.IsValidFolder("Assets/Resources")) AssetDatabase.CreateFolder("Assets", "Resources");
        if (!AssetDatabase.IsValidFolder(Folder)) AssetDatabase.CreateFolder("Assets/Resources", "PixelShaderKeep");
        if (exists) AssetDatabase.DeleteAsset(path);

        Material m = new Material(shader) { name = name };
        if (emission)
        {
            m.EnableKeyword("_EMISSION");
            if (m.HasProperty("_EmissionColor")) m.SetColor("_EmissionColor", Color.white);
            m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
        }
        if (transparent)
        {
            if (m.HasProperty("_Surface")) // URP
            {
                m.SetFloat("_Surface", 1f);
                m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            }
            else if (m.HasProperty("_Mode")) // Built-in Standard
            {
                m.SetFloat("_Mode", 3f);
                m.EnableKeyword("_ALPHABLEND_ON");
            }
            m.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
        }
        AssetDatabase.CreateAsset(m, path);
        return true;
    }
}
