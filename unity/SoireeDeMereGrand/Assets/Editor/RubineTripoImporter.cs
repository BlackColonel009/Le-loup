using System;
using System.Linq;
using UnityEditor;
using UnityEngine;

public sealed class RubineTripoImporter : AssetPostprocessor
{
    const string Folder="Assets/Refonte/RubineTripo/";
    void OnPreprocessModel()
    {
        if(!assetPath.StartsWith(Folder,StringComparison.Ordinal))return;
        var model=(ModelImporter)assetImporter;
        model.animationType=ModelImporterAnimationType.Human;
        model.avatarSetup=ModelImporterAvatarSetup.CreateFromThisModel;
        model.importAnimation=false;
        model.materialImportMode=ModelImporterMaterialImportMode.None;
        model.meshCompression=ModelImporterMeshCompression.Off;
        model.animationCompression=ModelImporterAnimationCompression.Off;
        model.optimizeGameObjects=false;model.optimizeBones=false;
        model.optimizeMeshVertices=false;model.optimizeMeshPolygons=false;
        model.importBlendShapes=true;model.isReadable=true;
        model.importCameras=false;model.importLights=false;
    }
    void OnPreprocessTexture()
    {
        if(!assetPath.StartsWith(Folder,StringComparison.Ordinal))return;
        var texture=(TextureImporter)assetImporter;
        texture.textureType=assetPath.Contains("_normal.")?TextureImporterType.NormalMap:TextureImporterType.Default;
        texture.textureCompression=TextureImporterCompression.Uncompressed;
        texture.crunchedCompression=false;
        texture.npotScale=TextureImporterNPOTScale.None;
        texture.maxTextureSize=8192;
    }
}

public static class RubineTripoImportCheck
{
    public static void Verify()
    {
        const string folder="Assets/Refonte/RubineTripo/";
        foreach(var name in new[]{"Rubine_Sans_Cape","Rubine_Avec_Cape"})
        {
            var path=folder+name+".fbx";
            var assets=AssetDatabase.LoadAllAssetsAtPath(path);
            var avatar=assets.OfType<Avatar>().FirstOrDefault();
            if(avatar==null || !avatar.isValid || !avatar.isHuman)throw new Exception("RUBINE_TRIPO_AVATAR_INVALID "+name);
            var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(path);
            var meshes=prefab.GetComponentsInChildren<SkinnedMeshRenderer>(true);
            if(meshes.Length!=(name=="Rubine_Avec_Cape"?2:1))
                throw new Exception("RUBINE_TRIPO_MESH_COUNT "+name+" "+meshes.Length);
            Debug.Log("RUBINE_TRIPO_IMPORT_OK "+name+" meshes="+meshes.Length+
                " bones="+meshes.Sum(m=>m.bones.Length)+" vertices="+meshes.Sum(m=>m.sharedMesh.vertexCount));
        }
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
}
