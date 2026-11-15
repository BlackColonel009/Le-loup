using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class AnimationMutantIdlePreview
{
    const string Key="MutantIdleContinuityPreview";
    static NewWolfPlayable wolf;
    static int lastFrame=-1;
    static float roarBegan=-1,flexBegan=-1;
    static bool roarSaved,flexSaved;
    public static void Verify()
    {
        EditorSceneManager.OpenScene(NewWolfPlayableReview.Scene);
        SessionState.SetBool(Key,true);EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]
    static void Resume(){if(SessionState.GetBool(Key,false))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!SessionState.GetBool(Key,false) || !EditorApplication.isPlaying || lastFrame==Time.frameCount)return;
        lastFrame=Time.frameCount;
        try
        {
            if(!wolf)
            {
                wolf=UnityEngine.Object.FindFirstObjectByType<NewWolfPlayable>();
                if(!wolf || wolf.Session==null)return;
                Time.captureFramerate=30;
                if(!wolf.Night)wolf.Session.BeginNight();
                if(!wolf.Session.Collect(wolf.PlayerId,NewBoostKind.CursedArm,Time.time) || !wolf.ActivateCurse())
                    throw new Exception("Mutant transformation failed");
                return;
            }
            string motion=wolf.MutantAnimation.CurrentMotion;
            if(motion=="Mutant Roaring")
            {
                if(roarBegan<0)roarBegan=Time.time;
                if(!roarSaved && Time.time-roarBegan>1.3f)
                {Capture("roar");roarSaved=true;}
            }
            if(motion=="Mutant Flexing Muscles")
            {
                if(flexBegan<0)flexBegan=Time.time;
                if(!flexSaved && Time.time-flexBegan>.8f)
                {Capture("flex");flexSaved=true;}
            }
            if(roarSaved && flexSaved)
            {
                Debug.Log("MUTANT_IDLE_CONTINUITY_VERIFIED roar=True flex=True");Finish(0);
            }
        }
        catch(Exception error){Debug.LogError("MUTANT_IDLE_CONTINUITY_FAILED "+error);Finish(1);}
    }
    static void Capture(string name)
    {
        var camera=wolf.ViewCamera;
        var priorPosition=camera.transform.position;var priorRotation=camera.transform.rotation;
        var priorTarget=camera.targetTexture;
        camera.transform.position=wolf.transform.position+new Vector3(2.5f,2.0f,2.3f);
        camera.transform.LookAt(wolf.transform.position+Vector3.up*.8f);
        var target=new RenderTexture(720,720,24);target.Create();
        camera.targetTexture=target;camera.Render();
        var image=new Texture2D(720,720,TextureFormat.RGB24,false);
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,720,720),0,0);image.Apply();RenderTexture.active=null;
        var folder=Path.GetFullPath("../../output/previews/personnages-refonte/loups/continuite");
        Directory.CreateDirectory(folder);
        File.WriteAllBytes(Path.Combine(folder,"mutant-"+name+".png"),image.EncodeToPNG());
        camera.targetTexture=priorTarget;camera.transform.SetPositionAndRotation(priorPosition,priorRotation);
        target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(image);
    }
    static void Finish(int code)
    {
        SessionState.EraseBool(Key);EditorApplication.update-=Step;
        EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(code);
    }
}
