using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

public static class PelerineSuppliedMotionReview
{
    const string Folder="Assets/Refonte/PelerineNouvelle/AnimationsFournies/";
    public static void Import()
    {
        foreach(var path in Directory.GetFiles(Folder,"*.fbx"))
        {
            var unityPath=path.Replace('\\','/');
            var assets=AssetDatabase.LoadAllAssetsAtPath(unityPath);
            var clip=assets.OfType<AnimationClip>().FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
            var avatar=assets.OfType<Avatar>().FirstOrDefault();
            if(!clip || !clip.humanMotion || !avatar || !avatar.isHuman || !avatar.isValid)
                throw new Exception("Pèlerine animation invalide: "+unityPath);
            Debug.Log("PELERINE_CLIP_READY "+Path.GetFileName(path)+" clip="+clip.name+
                " length="+clip.length.ToString("0.000"));
        }
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
}
