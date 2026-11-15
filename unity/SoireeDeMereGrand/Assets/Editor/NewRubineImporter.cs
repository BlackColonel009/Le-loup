using System;
using System.Linq;
using UnityEditor;
using UnityEngine;

public sealed class NewRubineImporter : AssetPostprocessor
{
    const string Folder="Assets/Refonte/RubineNouvelle/";
    void OnPreprocessModel()
    {
        if(!assetPath.StartsWith(Folder,StringComparison.Ordinal) &&
           !assetPath.StartsWith("Assets/Resources/RubineMoves/",StringComparison.Ordinal))return;
        var importer=(ModelImporter)assetImporter;
        importer.animationType=ModelImporterAnimationType.Human;
        importer.avatarSetup=ModelImporterAvatarSetup.CreateFromThisModel;
        importer.meshCompression=ModelImporterMeshCompression.Off;
        importer.animationCompression=ModelImporterAnimationCompression.Off;
        importer.optimizeMeshVertices=false;importer.optimizeMeshPolygons=false;
        importer.optimizeBones=false;importer.optimizeGameObjects=false;
        importer.weldVertices=false;importer.materialImportMode=ModelImporterMaterialImportMode.None;
        importer.importBlendShapes=true;
        importer.isReadable=true;
        importer.importCameras=false;importer.importLights=false;
        bool impact=assetPath.EndsWith("Knock_Down_1.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("Strangled_and_Fall_Forward.fbx",StringComparison.Ordinal);
        importer.importAnimation=assetPath.EndsWith("Rubine_Nouvelles_Animations.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("Rubine_Attente.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("Rubine_Repos_Neutre.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("Boom_Dance.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("/RubineMoves/Jumping.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("/RubineMoves/Jump Over.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("/RubineMoves/Looking.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("/RubineMoves/Kip Up.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("/RubineMoves/degats.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("/RubineMoves/Brutal Assassination.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("/RubineMoves/Roll Kicking.fbx",StringComparison.Ordinal)
            || assetPath.EndsWith("/RubineMoves/anim_ceuillette.fbx",StringComparison.Ordinal)
            || impact;
        if(!importer.importAnimation)return;
        var clips=importer.defaultClipAnimations;
        foreach(var clip in clips)
        {
            clip.loopTime=clip.name=="run" || clip.name=="swim" || clip.name=="swagger" || clip.name.Contains("wait") || clip.name.Contains("Boom_Dance") || assetPath.EndsWith("Rubine_Repos_Neutre.fbx",StringComparison.Ordinal) || assetPath.EndsWith("/RubineMoves/Looking.fbx",StringComparison.Ordinal);
            clip.loopPose=clip.loopTime;
            clip.lockRootHeightY=!impact;
        }
        importer.clipAnimations=clips;
    }
    void OnPreprocessTexture()
    {
        if(!assetPath.StartsWith(Folder,StringComparison.Ordinal))return;
        var importer=(TextureImporter)assetImporter;
        importer.textureType=assetPath.EndsWith("_normal.jpg",StringComparison.Ordinal)?TextureImporterType.NormalMap:TextureImporterType.Default;
        importer.textureCompression=TextureImporterCompression.Uncompressed;
        importer.crunchedCompression=false;importer.npotScale=TextureImporterNPOTScale.None;
        importer.maxTextureSize=8192;
        importer.mipmapEnabled=false;
    }
}

public static class NewRubineImportCheck
{
    public static void Verify()
    {
        const string folder="Assets/Refonte/RubineNouvelle/";
        foreach(var name in new[]{"Rubine_Nouvelle_Rig","Rubine_Nouvelles_Animations","Rubine_Cape_Dos_Animee","Rubine_Cape_Cou_Animee","Rubine_Cape_Fermee","Rubine_Cape_Repos_Poids","Rubine_Cape_Repos_Poids_Dos"})
        {
            var path=folder+name+".fbx";
            var objects=AssetDatabase.LoadAllAssetsAtPath(path);
            var avatar=objects.OfType<Avatar>().FirstOrDefault();
            if(avatar==null || !avatar.isValid || !avatar.isHuman)throw new Exception("NEW_RUBINE_AVATAR_INVALID "+name);
            Debug.Log("NEW_RUBINE_AVATAR_OK "+name+" clips="+string.Join(",",objects.OfType<AnimationClip>().Select(c=>c.name)));
        }
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
}
