using System;
using System.Linq;
using UnityEditor;
using UnityEngine;

// Derived curves only. The supplied FBX files and their native materials stay intact.
public static class AnimationContinuityFix
{
    const string RubineOutput="Assets/Resources/RubineMoves/Looking_Aligned.anim";
    const string MutantFolder="Assets/Resources/MutantInPlace/";
    public static void Generate()
    {
        var looking=Clip("Assets/Resources/RubineMoves/Looking.fbx");
        var idle=Clip("Assets/Refonte/RubineNouvelle/Rubine_Repos_Neutre.fbx");
        var aligned=Copy(looking,"Looking_Aligned");
        foreach(string axis in new[]{"x","y","z"})
        {
            var key="RootT."+axis;
            var b=Find(looking,key);var reference=Find(idle,key);
            var curve=AnimationUtility.GetEditorCurve(looking,b);
            var rest=AnimationUtility.GetEditorCurve(idle,reference).Evaluate(0);
            Offset(aligned,b,curve,rest-curve.Evaluate(0));
        }
        var qNames=new[]{"RootQ.x","RootQ.y","RootQ.z","RootQ.w"};
        var qBindings=qNames.Select(n=>Find(looking,n)).ToArray();
        var qCurves=qBindings.Select(b=>AnimationUtility.GetEditorCurve(looking,b)).ToArray();
        var start=ReadQuaternion(qCurves,0);
        var times=qCurves.SelectMany(c=>c.keys.Select(k=>k.time)).Distinct().OrderBy(t=>t).ToArray();
        var values=new float[4][];
        for(int i=0;i<4;i++)values[i]=new float[times.Length];
        for(int n=0;n<times.Length;n++)
        {
            var q=Quaternion.Inverse(start)*ReadQuaternion(qCurves,times[n]);
            values[0][n]=q.x;values[1][n]=q.y;values[2][n]=q.z;values[3][n]=q.w;
        }
        for(int i=0;i<4;i++)AnimationUtility.SetEditorCurve(aligned,qBindings[i],
            new AnimationCurve(times.Select((t,n)=>new Keyframe(t,values[i][n])).ToArray()));
        Save(aligned,RubineOutput);
        var contact=Copy(idle,"Rubine_Recul_Contact");
        foreach(var pair in new[]{
            ("Spine Front-Back",-.12f),
            ("Chest Front-Back",-.18f),
            ("UpperChest Front-Back",-.15f),
            ("Left Shoulder Down-Up",-.12f),
            ("Right Shoulder Down-Up",-.12f)})
        {
            var binding=Find(idle,pair.Item1);
            var baseline=AnimationUtility.GetEditorCurve(idle,binding).Evaluate(0);
            var amplitude=pair.Item2;
            AnimationUtility.SetEditorCurve(contact,binding,new AnimationCurve(
                new Keyframe(0,baseline),new Keyframe(.07f,baseline+amplitude*.45f),
                new Keyframe(.18f,baseline+amplitude),new Keyframe(.37f,baseline+amplitude*.72f),
                new Keyframe(.60f,baseline+amplitude*.22f),new Keyframe(.78f,baseline)));
        }
        Save(contact,"Assets/Resources/RubineMoves/Rubine_Recul_Contact.anim");

        var walk=Clip(MutantFolder+"Mutant_Walking_InPlace.fbx");
        Mutant("Assets/Refonte/LoupsNouveaux/Mutant/Mutant_Roaring_Animation.fbx",
            MutantFolder+"Mutant_Roar_Aligned.anim",walk);
        Mutant("Assets/Refonte/LoupsNouveaux/Mutant/Mutant_Flexing_Muscles_Animation.fbx",
            MutantFolder+"Mutant_Flex_Aligned.anim",walk);
        AssetDatabase.SaveAssets();AssetDatabase.Refresh();
        Debug.Log("CONTINUITY_DERIVED_CLIPS_READY rubine=Looking,Contact mutant=Roar,Flex");
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
    static void Mutant(string sourcePath,string targetPath,AnimationClip walk)
    {
        var source=Clip(sourcePath);var result=Copy(source,System.IO.Path.GetFileNameWithoutExtension(targetPath));
        foreach(string axis in new[]{"x","y","z"})
        {
            var key="m_LocalPosition."+axis;
            var b=Find(source,key,"mixamorig:Hips");
            var reference=Find(walk,key,"mixamorig:Hips");
            var curve=AnimationUtility.GetEditorCurve(source,b);
            var rest=AnimationUtility.GetEditorCurve(walk,reference).Evaluate(0);
            Offset(result,b,curve,rest-curve.Evaluate(0));
        }
        Save(result,targetPath);
    }
    static AnimationClip Clip(string path)
    {
        var clip=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>()
            .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
        if(!clip)throw new Exception("Animation missing: "+path);
        return clip;
    }
    static EditorCurveBinding Find(AnimationClip clip,string property,string path="")
    {
        var found=AnimationUtility.GetCurveBindings(clip)
            .FirstOrDefault(b=>b.path==path && b.propertyName==property);
        if(found.propertyName!=property)throw new Exception("Curve missing: "+clip.name+" "+path+" "+property);
        return found;
    }
    static AnimationClip Copy(AnimationClip source,string name)
    {
        var result=new AnimationClip{name=name,frameRate=source.frameRate,wrapMode=WrapMode.Once};
        foreach(var binding in AnimationUtility.GetCurveBindings(source))
            AnimationUtility.SetEditorCurve(result,binding,AnimationUtility.GetEditorCurve(source,binding));
        return result;
    }
    static void Offset(AnimationClip target,EditorCurveBinding binding,AnimationCurve source,float delta)
    {
        var keys=source.keys;
        for(int i=0;i<keys.Length;i++){var key=keys[i];key.value+=delta;keys[i]=key;}
        AnimationUtility.SetEditorCurve(target,binding,new AnimationCurve(keys));
    }
    static Quaternion ReadQuaternion(AnimationCurve[] curves,float time)
    {
        var q=new Quaternion(curves[0].Evaluate(time),curves[1].Evaluate(time),
            curves[2].Evaluate(time),curves[3].Evaluate(time));
        return Quaternion.Normalize(q);
    }
    static void Save(AnimationClip clip,string path)
    {
        var old=AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
        if(old)
        {
            EditorUtility.CopySerialized(clip,old);
            EditorUtility.SetDirty(old);
            UnityEngine.Object.DestroyImmediate(clip);
        }
        else AssetDatabase.CreateAsset(clip,path);
    }
}
