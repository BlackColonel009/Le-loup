using System;
using System.Linq;
using UnityEditor;
using UnityEngine;

public static class RubineSuppliedMotionReview
{
    const string Folder="Assets/Resources/RubineMoves/";
    public static void Import()
    {
        foreach(var name in new[]{"degats.fbx","Brutal Assassination.fbx",
                     "Roll Kicking.fbx","anim_ceuillette.fbx"})
        {
            var path=Folder+name;
            AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceUpdate|ImportAssetOptions.ForceSynchronousImport);
            var clip=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>()
                .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
            if(!clip || !clip.humanMotion)throw new Exception("Clip humanoïde non importé: "+path);
            Debug.Log("RUBINE_SUPPLIED_CLIP_READY "+name+" motion="+clip.name+
                " length="+clip.length.ToString("0.000"));
        }
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
}
