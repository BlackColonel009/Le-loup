using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

public static class RubineImpactClipReview
{
    static RubineLocomotionMotor motor;
    static Camera camera;
    static RenderTexture target;
    static Texture2D image;
    static int frame,last=-1;
    static readonly string[] Names={"Knock_Down_1","Strangled_and_Fall_Forward","dive","defeat_03"};
    public static void Verify()
    {
        NewRubinePlayableReview.Build();
        SessionState.SetBool("RubineImpactClipReview",true);
        EditorApplication.update+=Step;EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]static void Resume()
    {if(SessionState.GetBool("RubineImpactClipReview",false))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling || Time.frameCount==last)return;
        last=Time.frameCount;
        try
        {
            if(motor==null)
            {
                motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();if(motor==null)return;
                UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>().SetPaused(false);
                motor.DrivenExternally=true;
                Time.captureFramerate=30;
                target=new RenderTexture(720,720,24);image=new Texture2D(720,720,TextureFormat.RGB24,false);
                camera=new GameObject("Impact clip review").AddComponent<Camera>();
                camera.CopyFrom(motor.ViewCamera);camera.targetTexture=target;
                return;
            }
            if(frame==2)
            {
                foreach(var name in Names)
                {
                    var path=name=="dive" || name=="defeat_03"
                        ? "Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx"
                        : "Assets/Refonte/RubineNouvelle/"+name+".fbx";
                    var clips=AssetDatabase.LoadAllAssetsAtPath(path)
                        .OfType<AnimationClip>().Where(c=>!c.name.StartsWith("__preview__") && (path.EndsWith("Rubine_Nouvelles_Animations.fbx")?c.name==name:true)).ToArray();
                    Debug.Log("RUBINE_IMPACT_CLIP "+name+" clips="+string.Join(",",clips.Select(c=>c.name+":"+c.length)));
                    if(clips.Length!=1)throw new Exception("Invalid impact clips for "+name);
                    var clip=clips[0];
                    motor.SetInteractionAnimation(clip);motor.InteractionLocked=true;
                    var times=name=="Knock_Down_1"?new[]{0f,.4f,.8f,1.2f,1.8f,2.6f,3.2f}
                        : name=="Strangled_and_Fall_Forward"?new[]{0f,1f,2f,3f,4f,6f,8f}
                        : name=="dive"?new[]{0f,.5f,.9f,1.1f,1.3f,1.5f,1.8f,2.1f}
                        : new[]{0f,.5f,1f,1.5f,2f,2.5f,3f,4f};
                    foreach(float time in times)
                    {
                        if(time>clip.length)continue;
                        motor.InteractionTime=time;motor.Tick(Vector2.zero,1f/30f);
                        Capture(name+"-"+time.ToString("0.0").Replace('.','_'));
                    }
                    motor.ReleaseInteractionAnimation();motor.InteractionTime=0;
                }
                Debug.Log("RUBINE_IMPACT_CLIPS_REVIEW_OK");
                SessionState.SetBool("RubineImpactClipReview",false);EditorApplication.Exit(0);return;
            }
            frame++;
        }
        catch(Exception e){SessionState.SetBool("RubineImpactClipReview",false);Debug.LogException(e);EditorApplication.Exit(1);}
    }
    static void Capture(string name)
    {
        camera.transform.position=motor.transform.position+new Vector3(1.6f,1.25f,2.3f);
        camera.transform.LookAt(motor.transform.position+Vector3.up*.4f);camera.Render();
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,720,720),0,0);image.Apply();RenderTexture.active=null;
        var folder=Path.GetFullPath("../../output/previews/personnages-refonte/rubine/choc-clips");
        Directory.CreateDirectory(folder);File.WriteAllBytes(Path.Combine(folder,name+".png"),image.EncodeToPNG());
    }
}
