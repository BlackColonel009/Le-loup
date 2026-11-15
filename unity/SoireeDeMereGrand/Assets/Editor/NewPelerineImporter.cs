using System;
using System.Linq;
using UnityEditor;
using UnityEngine;

public sealed class NewPelerineImporter : AssetPostprocessor
{
    const string Folder="Assets/Refonte/PelerineNouvelle/";
    void OnPreprocessModel()
    {
        if(!assetPath.StartsWith(Folder,StringComparison.Ordinal))return;
        var importer=(ModelImporter)assetImporter;
        if(assetPath.Contains("/ArmesFournies/"))
        {
            importer.animationType=ModelImporterAnimationType.None;
            importer.importAnimation=false;
            importer.meshCompression=ModelImporterMeshCompression.Off;
            importer.optimizeMeshVertices=false;importer.optimizeMeshPolygons=false;
            importer.materialImportMode=ModelImporterMaterialImportMode.None;
            return;
        }
        importer.animationType=ModelImporterAnimationType.Human;
        importer.avatarSetup=ModelImporterAvatarSetup.CreateFromThisModel;
        importer.importAnimation=true;
        importer.meshCompression=ModelImporterMeshCompression.Off;
        importer.animationCompression=ModelImporterAnimationCompression.Off;
        importer.optimizeMeshVertices=false;importer.optimizeMeshPolygons=false;
        importer.weldVertices=false;importer.materialImportMode=ModelImporterMaterialImportMode.None;
    }
    void OnPreprocessTexture()
    {
        if(!assetPath.StartsWith(Folder,StringComparison.Ordinal))return;
        var importer=(TextureImporter)assetImporter;
        importer.textureType=assetPath.EndsWith("_normal.png",StringComparison.Ordinal)
            ? TextureImporterType.NormalMap:TextureImporterType.Default;
        importer.textureCompression=TextureImporterCompression.Uncompressed;
        importer.crunchedCompression=false;importer.npotScale=TextureImporterNPOTScale.None;
        importer.maxTextureSize=4096;importer.mipmapEnabled=false;
    }
}

public static class NewPelerineImportReview
{
    public static void Verify()
    {
        const string path="Assets/Refonte/PelerineNouvelle/Pelerine_Animee.fbx";
        var assets=AssetDatabase.LoadAllAssetsAtPath(path);
        var avatar=assets.OfType<Avatar>().FirstOrDefault();
        if(avatar==null || !avatar.isHuman || !avatar.isValid)throw new Exception("Pèlerine Humanoid invalide");
        Debug.Log("NEW_PELERINE_IMPORT_OK clips="+string.Join(",",assets.OfType<AnimationClip>().Select(x=>x.name)));
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
}
