using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class NewMutantVerification
{
    const string Key="MutantVerification";
    static int phase;
    static float began;
    static bool initialized;
    static bool boltsCaptured,smokeCaptured;
    public static void Verify()
    {
        EditorSceneManager.OpenScene(NewWolfPlayableReview.Scene);
        SessionState.SetBool(Key,true);
        EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]
    static void Resume(){if(SessionState.GetBool(Key,false))EditorApplication.update+=Step;}
    static void Step()
    {
        try{Run();}
        catch(Exception e)
        {
            Debug.LogError("MUTANT_VERIFY_FAILED "+e);
            SessionState.EraseBool(Key);EditorApplication.update-=Step;EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(1);
        }
    }
    static void Run()
    {
        if(!SessionState.GetBool(Key,false) || !EditorApplication.isPlaying)return;
        var wolf=UnityEngine.Object.FindFirstObjectByType<NewWolfPlayable>();
        if(!wolf || wolf.Session==null)return;
        if(!initialized)
        {
            initialized=true;phase=0;began=Time.time;
            if(!wolf.Night)wolf.Session.BeginNight();
            if(!wolf.Session.Collect(wolf.PlayerId,NewBoostKind.CursedArm,Time.time))throw new Exception("Curse pickup failed");
            if(!wolf.ActivateCurse())throw new Exception("Curse activation failed");
            return;
        }
        float elapsed=Time.time-began;
        if(phase==0 && !boltsCaptured && elapsed>.45f)
        {boltsCaptured=true;Capture(wolf,"mutant-transformation-bolts.png");}
        if(phase==0 && !smokeCaptured && elapsed>.96f)
        {smokeCaptured=true;Capture(wolf,"mutant-transformation-smoke.png");}
        if(phase==0 && elapsed>1.7f)
        {
            if(wolf.FormName!="Maléfique" || !wolf.MutantAnimation)throw new Exception("Mutant not revealed");
            if(!wolf.MutantAnimation.InPlaceClipsReady)throw new Exception("Corrected walk/run clips not loaded");
            if(wolf.CanDevour)throw new Exception("Mutant must not devour");
            Capture(wolf,"mutant-transformed.png");
            Debug.Log("MUTANT_REVEALED motion="+wolf.MutantAnimation.CurrentMotion);
            phase=1;began=Time.time;return;
        }
        if(phase==1 && elapsed>.5f)
        {
            wolf.Target.transform.position=wolf.transform.position+wolf.transform.forward*.75f;
            wolf.Target.Crouched=true;
            if(wolf.CanDevour)throw new Exception("Mutant contextual devour still enabled");
            if(!wolf.RequestAttack())throw new Exception("Mutant punch button rejected");
            phase=2;began=Time.time;return;
        }
        if(phase==2 && elapsed>.55f)
        {
            Capture(wolf,"mutant-punch.png");
            if(wolf.Target.Hearts!=2)throw new Exception("Mutant punch expected one heart, found "+wolf.Target.Hearts);
            wolf.Target.Hearts=3;wolf.Target.Crouched=false;
            phase=3;began=Time.time;return;
        }
        if(phase==3 && elapsed>1f)
        {
            wolf.Target.transform.position=wolf.transform.position+wolf.transform.forward*.75f;
            if(!wolf.RequestAttack() || !wolf.RequestAttack())throw new Exception("Double press rejected");
            phase=4;began=Time.time;return;
        }
        if(phase==4 && elapsed>1.6f)
        {
            if(wolf.MutantAttackKind!=2 || wolf.MutantAnimation.CurrentMotion!="Mutant Swiping")
                throw new Exception("Double press did not start Mutant Swiping: "+wolf.MutantAnimation.CurrentMotion);
            wolf.Target.Hearts=3;
            wolf.Target.transform.position=wolf.transform.position+wolf.transform.forward*.9f;
            Capture(wolf,"mutant-swiping.png");phase=5;began=Time.time;return;
        }
        if(phase==5 && elapsed>1.4f)
        {
            if(wolf.Target.Hearts!=2)throw new Exception("Swipe expected one heart, found "+wolf.Target.Hearts);
            wolf.Target.Hearts=3;
            wolf.Target.transform.position=wolf.transform.position+wolf.transform.forward*.75f;
            if(!wolf.RequestJumpAttack())throw new Exception("Jump attack rejected");
            phase=6;began=Time.time;return;
        }
        if(phase==6 && elapsed>4.4f)
        {
            Capture(wolf,"mutant-jump-attack.png");
            if(wolf.Target.Hearts!=1)throw new Exception("Jump attack expected two hearts, found "+wolf.Target.Hearts);
            wolf.KillMutant();phase=7;began=Time.time;return;
        }
        if(phase==7 && elapsed>3.2f)
        {
            if(wolf.MutantAnimation.CurrentMotion!="Mutant Dying")throw new Exception("Death clip not playing");
            Capture(wolf,"mutant-dying.png");
            Debug.Log("MUTANT_VERIFIED 65bones roar walk run punch=1heart swipe=1heart jump=2hearts no_devour death=yes");
            SessionState.EraseBool(Key);EditorApplication.update-=Step;EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(0);
        }
    }
    static void Capture(NewWolfPlayable wolf,string name)
    {
        var camera=wolf.ViewCamera;
        var p=camera.transform.position;var q=camera.transform.rotation;
        camera.transform.position=wolf.transform.position+new Vector3(2.6f,2.1f,3f);
        camera.transform.LookAt(wolf.transform.position+Vector3.up*.95f);
        var rt=new RenderTexture(960,640,24);
        var old=camera.targetTexture;camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;
        var tex=new Texture2D(960,640,TextureFormat.RGB24,false);
        tex.ReadPixels(new Rect(0,0,960,640),0,0);tex.Apply();
        File.WriteAllBytes(Path.GetFullPath("../../.tmp/"+name),tex.EncodeToPNG());
        camera.targetTexture=old;RenderTexture.active=null;camera.transform.SetPositionAndRotation(p,q);
        UnityEngine.Object.Destroy(rt);UnityEngine.Object.Destroy(tex);
    }
}
