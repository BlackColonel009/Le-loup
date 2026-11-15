using System;
using System.Linq;
using UnityEditor;
using UnityEngine;

public static class AnimationContinuityAudit
{
    public static void VerifyDerived()
    {
        var idle=Load("Assets/Refonte/RubineNouvelle/Rubine_Repos_Neutre.fbx");
        var looking=Load("Assets/Resources/RubineMoves/Looking_Aligned.anim");
        var hit=Load("Assets/Resources/RubineMoves/Rubine_Recul_Contact.anim");
        foreach(var property in new[]{"RootT.x","RootT.y","RootT.z","RootQ.x","RootQ.y","RootQ.z","RootQ.w"})
        {
            float rest=Value(idle,"",property,0);
            if(Mathf.Abs(rest-Value(looking,"",property,0))>.002f ||
               Mathf.Abs(rest-Value(hit,"",property,0))>.002f)
                throw new Exception("Rubine root mismatch: "+property);
        }
        var walk=Load("Assets/Resources/MutantInPlace/Mutant_Walking_InPlace.fbx");
        foreach(var path in new[]{"Assets/Resources/MutantInPlace/Mutant_Roar_Aligned.anim",
                                 "Assets/Resources/MutantInPlace/Mutant_Flex_Aligned.anim"})
        {
            var gesture=Load(path);
            foreach(var property in new[]{"m_LocalPosition.x","m_LocalPosition.y","m_LocalPosition.z"})
                if(Mathf.Abs(Value(walk,"mixamorig:Hips",property,0)-
                             Value(gesture,"mixamorig:Hips",property,0))>.002f)
                    throw new Exception("Mutant hips mismatch: "+path+" "+property);
        }
        Debug.Log("CONTINUITY_ALIGNMENT_VERIFIED rubine=Looking,Contact mutant=Roar,Flex");
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
    static AnimationClip Load(string path)
    {
        var clip=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>()
            .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
        if(!clip)throw new Exception("Missing clip: "+path);return clip;
    }
    static float Value(AnimationClip clip,string path,string property,float time)
    {
        var binding=AnimationUtility.GetCurveBindings(clip)
            .FirstOrDefault(b=>b.path==path && b.propertyName==property);
        if(binding.propertyName!=property)throw new Exception("Missing curve: "+clip.name+" "+property);
        return AnimationUtility.GetEditorCurve(clip,binding).Evaluate(time);
    }
    public static void Run()
    {
        Inspect("Looking","Assets/Resources/RubineMoves/Looking.fbx");
        Inspect("RubineHit","Assets/Refonte/LoupsNouveaux/Rubine_Recul_Sans_Translation.anim");
        Inspect("RubineIdle","Assets/Refonte/RubineNouvelle/Rubine_Repos_Neutre.fbx");
        Inspect("MutantRoar","Assets/Refonte/LoupsNouveaux/Mutant/Mutant_Roaring_Animation.fbx");
        Inspect("MutantWalk","Assets/Resources/MutantInPlace/Mutant_Walking_InPlace.fbx");
        Inspect("MutantFlex","Assets/Refonte/LoupsNouveaux/Mutant/Mutant_Flexing_Muscles_Animation.fbx");
        Inspect("MutantPunch","Assets/Refonte/LoupsNouveaux/Mutant/Mutant_Punch_Animation.fbx");
        Inspect("MutantSwipe","Assets/Refonte/LoupsNouveaux/Mutant/Mutant_Swiping_Animation.fbx");
        Inspect("MutantJump","Assets/Refonte/LoupsNouveaux/Mutant/Jump_Attack_Animation.fbx");
        EditorApplication.Exit(0);
    }
    static void Inspect(string name,string path)
    {
        var clip=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>()
            .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
        if(!clip){Debug.LogError("CONTINUITY_MISSING "+name+" "+path);return;}
        var curves=AnimationUtility.GetCurveBindings(clip);
        var roots=curves.Where(b=>b.propertyName.StartsWith("Root",StringComparison.Ordinal)
            || b.propertyName.StartsWith("Motion",StringComparison.Ordinal)
            || b.path=="" && b.propertyName.Contains("Position")).ToArray();
        Debug.Log("CONTINUITY_CLIP "+name+" length="+clip.length.ToString("0.000")+
            " curves="+curves.Length+" roots="+string.Join(";",roots.Select(b=>
            {var c=AnimationUtility.GetEditorCurve(clip,b);return b.propertyName+"="+
                c.Evaluate(0).ToString("0.000")+","+c.Evaluate(clip.length).ToString("0.000");})));
        var representative=curves.Where(b=>b.propertyName.Contains("Spine") || b.propertyName.Contains("Chest")
            || b.propertyName.Contains("Arm") || b.propertyName.Contains("Body")).Take(8).ToArray();
        Debug.Log("CONTINUITY_POSE "+name+" "+string.Join(";",representative.Select(b=>
        {var c=AnimationUtility.GetEditorCurve(clip,b);return b.propertyName+"="+
            c.Evaluate(0).ToString("0.00")+","+c.Evaluate(clip.length*.2f).ToString("0.00")+
            ","+c.Evaluate(clip.length).ToString("0.00");})));
        var motion=curves.Where(b=>b.propertyName.Contains("Position") || b.propertyName.StartsWith("RootQ")
            || b.propertyName.StartsWith("RootT") || b.propertyName.Contains("m_LocalPosition"))
            .Take(16).ToArray();
        Debug.Log("CONTINUITY_MOTION "+name+" "+string.Join(";",motion.Select(b=>
        {var c=AnimationUtility.GetEditorCurve(clip,b);return b.path+":"+b.propertyName+"="+
            c.Evaluate(0).ToString("0.00")+","+c.Evaluate(clip.length*.25f).ToString("0.00")+
            ","+c.Evaluate(clip.length*.5f).ToString("0.00")+","+c.Evaluate(clip.length).ToString("0.00");})));
        if(name=="RubineHit")
        {
            var pose=curves.Where(b=>b.propertyName.Contains("Arm") || b.propertyName.Contains("Chest")
                || b.propertyName.Contains("Spine") || b.propertyName.StartsWith("RootQ")).Take(22).ToArray();
            for(float t=0;t<clip.length;t+=.4f)
            {
                float delta=0;foreach(var b in pose){var c=AnimationUtility.GetEditorCurve(clip,b);delta+=Mathf.Abs(c.Evaluate(t)-c.Evaluate(0));}
                Debug.Log("CONTINUITY_HIT_DELTA t="+t.ToString("0.0")+" sum="+delta.ToString("0.00"));
            }
        }
    }
}
