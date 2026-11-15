using System;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class AnimationIdlePreview
{
    const string Key="RubineLookingContinuityPreview";
    static int frame=-1,lastFrame=-1;
    static RubineLocomotionMotor motor;
    static Vector3 origin;
    static readonly FieldInfo Still=typeof(RubineLocomotionMotor).GetField("stillTime",BindingFlags.NonPublic|BindingFlags.Instance);
    static readonly FieldInfo Weight=typeof(RubineLocomotionMotor).GetField("lookingWeight",BindingFlags.NonPublic|BindingFlags.Instance);
    public static void Verify()
    {
        EditorSceneManager.OpenScene(RubinePracticeSession.ScenePath);
        SessionState.SetBool(Key,true);EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]
    static void Resume(){if(SessionState.GetBool(Key,false))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!SessionState.GetBool(Key,false) || !EditorApplication.isPlaying || Time.frameCount==lastFrame)return;
        lastFrame=Time.frameCount;
        try
        {
            if(!motor)
            {
                motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
                if(!motor)return;
                var controls=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();
                if(controls)controls.enabled=false;
                motor.DrivenExternally=false;motor.AnalogInput=Vector2.zero;
                Time.captureFramerate=30;origin=motor.transform.position;
                Still.SetValue(motor,9.95f);frame=0;return;
            }
            frame++;
            if(frame==10 || frame==80 || frame==165)Capture(frame);
            if(frame<165)return;
            if(!motor.Looking || motor.Looking.name!="Looking_Aligned")throw new Exception("Aligned Looking not loaded");
            if(Vector3.Distance(origin,motor.transform.position)>.05f)throw new Exception("Rubine drifted during Looking");
            if((float)Weight.GetValue(motor)>.05f)throw new Exception("Looking did not fade back to idle");
            Debug.Log("RUBINE_LOOKING_CONTINUITY_VERIFIED clip=Looking_Aligned rootDrift="+
                Vector3.Distance(origin,motor.transform.position).ToString("0.000"));
            Finish(0);
        }
        catch(Exception error){Debug.LogError("RUBINE_LOOKING_CONTINUITY_FAILED "+error);Finish(1);}
    }
    static void Capture(int number)
    {
        var camera=motor.ViewCamera;
        var priorPosition=camera.transform.position;var priorRotation=camera.transform.rotation;
        var priorTarget=camera.targetTexture;
        camera.transform.position=motor.transform.position+new Vector3(1.7f,1.2f,2.1f);
        camera.transform.LookAt(motor.transform.position+Vector3.up*.6f);
        var target=new RenderTexture(720,720,24);target.Create();
        camera.targetTexture=target;camera.Render();
        var image=new Texture2D(720,720,TextureFormat.RGB24,false);
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,720,720),0,0);image.Apply();RenderTexture.active=null;
        var folder=Path.GetFullPath("../../output/previews/personnages-refonte/rubine/continuite");
        Directory.CreateDirectory(folder);
        File.WriteAllBytes(Path.Combine(folder,"looking-"+number.ToString("000")+".png"),image.EncodeToPNG());
        camera.targetTexture=priorTarget;camera.transform.SetPositionAndRotation(priorPosition,priorRotation);
        target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(image);
        Debug.Log("RUBINE_LOOKING_FRAME "+number+" weight="+((float)Weight.GetValue(motor)).ToString("0.00"));
    }
    static void Finish(int code)
    {
        SessionState.EraseBool(Key);EditorApplication.update-=Step;
        EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(code);
    }
}
