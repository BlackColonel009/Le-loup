using System;
using System.IO;
using UnityEditor;
using UnityEngine;

public static class TransformationFxVerification
{
    const string Key="TransformationFxVerify";
    static NewBoostGameplay boost;
    static NewTransformationFx fx;
    static Camera view;
    static int phase;
    static float phaseStart;
    static bool capturedStart,capturedSmoke,capturedReturn;

    public static void Verify()
    {
        NewRubinePlayableReview.Build();
        SessionState.SetBool(Key,true);
        EditorApplication.update+=Step;
        EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]
    static void Resume(){if(SessionState.GetBool(Key,false))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!SessionState.GetBool(Key,false) || !EditorApplication.isPlaying)return;
        try{StepCore();}
        catch(Exception error)
        {
            Debug.LogError("TRANSFORMATION_FX_FAILED "+error);
            SessionState.EraseBool(Key);EditorApplication.update-=Step;
            EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(1);
        }
    }
    static void StepCore()
    {
        if(!boost)
        {
            boost=UnityEngine.Object.FindFirstObjectByType<NewBoostGameplay>();
            if(!boost || boost.Session==null)return;
            fx=boost.Rubine.GetComponent<NewTransformationFx>();
            view=boost.Rubine.ViewCamera;
            if(!fx || !view || !boost.PelerineVisual)throw new Exception("Transformation scene incomplete");
            var controls=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();
            if(controls)controls.SetPaused(false);
            boost.Session.Collect(boost.LocalPlayerId,NewBoostKind.Cane,Time.time);
            if(!boost.ActivateCane())throw new Exception("Cane activation failed");
            phase=0;phaseStart=Time.time;
            return;
        }
        float elapsed=Time.time-phaseStart;
        if(phase==0)
        {
            if(!capturedStart && elapsed>.4f)
            {
                if(!fx.Playing || !fx.GoldOutlineBody || !fx.GoldOutlineBody.enabled)
                    throw new Exception("Gold outline and particles did not start");
                Capture("rubine-gold-outline.png");capturedStart=true;
            }
            if(!capturedSmoke && elapsed>.88f){Capture("rubine-gold-smoke.png");capturedSmoke=true;}
            if(elapsed>1.8f)
            {
                if(!boost.PelerineVisual.activeSelf)throw new Exception("Pelerine not revealed after gold smoke");
                Capture("pelerine-revealed.png");
                boost.Session.Actor(boost.LocalPlayerId).PelerineUntil=Time.time-.01f;
                phase=1;phaseStart=Time.time;
            }
            return;
        }
        if(!capturedReturn && elapsed>.2f){Capture("pelerine-return-puff.png");capturedReturn=true;}
        if(elapsed>.8f)
        {
            if(boost.PelerineVisual.activeSelf || !boost.Wardrobe.ActiveBody.enabled)
                throw new Exception("Rubine did not return after smoke puff");
            Capture("rubine-returned.png");
            Debug.Log("TRANSFORMATION_FX_VERIFIED gold=outline+sphere+smoke return=puff");
            SessionState.EraseBool(Key);EditorApplication.update-=Step;
            EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(0);
        }
    }
    static void Capture(string name)
    {
        var rt=new RenderTexture(960,720,24);
        var previous=view.targetTexture;view.targetTexture=rt;view.Render();
        RenderTexture.active=rt;
        var image=new Texture2D(960,720,TextureFormat.RGB24,false);
        image.ReadPixels(new Rect(0,0,960,720),0,0);image.Apply();
        string path=Path.GetFullPath("../../.tmp/"+name);
        File.WriteAllBytes(path,image.EncodeToPNG());
        view.targetTexture=previous;RenderTexture.active=null;
        UnityEngine.Object.DestroyImmediate(image);UnityEngine.Object.DestroyImmediate(rt);
        Debug.Log("TRANSFORMATION_CAPTURE "+path);
    }
}
