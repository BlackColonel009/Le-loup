using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class RubineHarvestPreview
{
    const string Key="RubineHarvestPreview";
    static RubineLocomotionMotor motor;
    static RubinePickupCollector collector;
    static int frame,lastFrame=-1;
    public static void Verify()
    {
        EditorSceneManager.OpenScene(RubinePracticeSession.ScenePath);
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
            if(!motor)
            {
                motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
                if(!motor || !motor.Skin)return;
                Time.captureFramerate=30;motor.DrivenExternally=true;
                var fruit=GameObject.CreatePrimitive(PrimitiveType.Sphere);
                fruit.name="Fruit de contrôle cueillette";
                fruit.transform.position=motor.transform.position+motor.transform.forward*.62f+Vector3.up*.55f;
                fruit.transform.localScale=Vector3.one*.16f;
                collector=motor.GetComponent<RubinePickupCollector>();
                if(!collector)collector=motor.gameObject.AddComponent<RubinePickupCollector>();
                collector.Motor=motor;collector.Fruits=new[]{fruit.AddComponent<RubinePickupFruit>()};
                collector.DrivenExternally=true;
                if(!motor.Pickup || !motor.Pickup.name.Contains("Female_Crouch_Pick_Fruit"))
                    throw new Exception("Supplied harvest clip not selected");
                if(!motor.DeathAlternative)throw new Exception("Alternative death clip absent");
                return;
            }
            frame++;
            motor.Tick(Vector2.zero,1f/30f);
            if(frame==1 && !collector.TryCollectNearest())throw new Exception("Pickup button request rejected");
            collector.Tick();
            if(frame==15 || frame==70 || frame==115 || frame==170 || frame==230)Capture();
            if(frame<235)return;
            if(collector.Count!=1 || motor.IsPicking)throw new Exception("Harvest did not complete cleanly");
            Debug.Log("RUBINE_HARVEST_VERIFIED clip="+motor.Pickup.name+
                " seconds="+motor.PickupDuration.ToString("0.00")+
                " fruit="+collector.Count+" deathAlternative="+motor.DeathAlternative.name);
            Finish(0);
        }
        catch(Exception e){Debug.LogError("RUBINE_HARVEST_FAILED "+e);Finish(1);}
    }
    static void Capture()
    {
        var camera=motor.ViewCamera;
        var priorPosition=camera.transform.position;var priorRotation=camera.transform.rotation;
        var priorTarget=camera.targetTexture;
        camera.transform.position=motor.transform.position+new Vector3(1.6f,1.2f,2f);
        camera.transform.LookAt(motor.transform.position+Vector3.up*.65f);
        var target=new RenderTexture(720,720,24);target.Create();camera.targetTexture=target;camera.Render();
        var image=new Texture2D(720,720,TextureFormat.RGB24,false);
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,720,720),0,0);image.Apply();RenderTexture.active=null;
        var folder=Path.GetFullPath("../../output/previews/personnages-refonte/rubine/cueillette");
        Directory.CreateDirectory(folder);
        File.WriteAllBytes(Path.Combine(folder,"cueillette-"+frame.ToString("000")+".png"),image.EncodeToPNG());
        camera.targetTexture=priorTarget;camera.transform.SetPositionAndRotation(priorPosition,priorRotation);
        target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(image);
    }
    static void Finish(int code)
    {
        SessionState.EraseBool(Key);EditorApplication.update-=Step;EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(code);
    }
}
