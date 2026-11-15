using System;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class AnimationWolfIdlePreview
{
    const string Key="WolfIdleLookPreview";
    static readonly FieldInfo LookTime=typeof(NewWolfPlayable).GetField("idleLookTime",BindingFlags.Instance|BindingFlags.NonPublic);
    static NewWolfPlayable wolf;
    static int frame,lastFrame=-1,form;
    static Vector3 origin;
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
                Time.captureFramerate=30;origin=wolf.transform.position;
                LookTime.SetValue(wolf,10f);return;
            }
            frame++;
            if(form==0 || form==1)
            {
                if(frame==5 || frame==40 || frame==110)
                    Capture((form==0?"gris":"alpha")+"-repos-"+frame.ToString("000"));
                if(frame<140)return;
                if(Vector3.Distance(origin,wolf.transform.position)>.05f)
                    throw new Exception("Wolf root drifted while idle");
                if(form==1){Debug.Log("WOLF_IDLE_LOOK_VERIFIED grey=True alpha=True rootDrift="+
                    Vector3.Distance(origin,wolf.transform.position).ToString("0.000"));Finish(0);return;}
                if(!wolf.Night)wolf.Session.BeginNight();
                if(!wolf.Session.Collect(wolf.PlayerId,NewBoostKind.AlphaStone,Time.time) || !wolf.ActivateStone())
                    throw new Exception("Alpha transformation failed");
                form=2;frame=0;return;
            }
            if(form==2 && wolf.FormName=="Alpha" && frame>50)
            {form=1;frame=0;origin=wolf.transform.position;LookTime.SetValue(wolf,10f);}
        }
        catch(Exception error){Debug.LogError("WOLF_IDLE_LOOK_FAILED "+error);Finish(1);}
    }
    static void Capture(string name)
    {
        var camera=wolf.ViewCamera;
        var position=camera.transform.position;var rotation=camera.transform.rotation;
        var prior=camera.targetTexture;
        camera.transform.position=wolf.transform.position+new Vector3(1.6f,1.2f,2.1f);
        camera.transform.LookAt(wolf.transform.position+Vector3.up*.65f);
        var target=new RenderTexture(720,720,24);target.Create();
        camera.targetTexture=target;camera.Render();
        var image=new Texture2D(720,720,TextureFormat.RGB24,false);
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,720,720),0,0);image.Apply();RenderTexture.active=null;
        var folder=Path.GetFullPath("../../output/previews/personnages-refonte/loups/continuite");
        Directory.CreateDirectory(folder);
        File.WriteAllBytes(Path.Combine(folder,name+".png"),image.EncodeToPNG());
        camera.targetTexture=prior;camera.transform.SetPositionAndRotation(position,rotation);
        target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(image);
    }
    static void Finish(int code)
    {
        SessionState.EraseBool(Key);EditorApplication.update-=Step;EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(code);
    }
}
