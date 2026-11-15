using System;
using System.IO;
using UnityEditor;
using UnityEngine;

public static class RubineVaultReview
{
    static int frame,last=-1,caseIndex;
    static int launchFrame,landingFrame;
    static float peak;
    static NewRubineActions actions;
    static RubineLocomotionMotor motor;
    static Camera camera;
    static RenderTexture target;
    static Texture2D image;
    static Bounds obstacle;
    static Vector3 start;
    public static void Verify()
    {
        NewRubinePlayableReview.Build();
        SessionState.SetBool("RubineVaultReview",true);
        EditorApplication.update+=Step;EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]static void Resume()
    {if(SessionState.GetBool("RubineVaultReview",false))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling || Time.frameCount==last)return;
        last=Time.frameCount;
        try
        {
            if(actions==null)
            {
                actions=UnityEngine.Object.FindFirstObjectByType<NewRubineActions>();if(actions==null)return;
                motor=actions.Motor;
                UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>().SetPaused(false);
                Time.captureFramerate=30;
                target=new RenderTexture(960,720,24);image=new Texture2D(960,720,TextureFormat.RGB24,false);
                camera=new GameObject("Vault review camera").AddComponent<Camera>();
                camera.CopyFrom(motor.ViewCamera);camera.targetTexture=target;
                return;
            }
            if(caseIndex<actions.Cadavers.Length && (frame==1 || (landingFrame>=0 && frame==landingFrame+10)))Launch();
            if(actions.ActionName=="Franchissement")
            {
                peak=Mathf.Max(peak,motor.transform.position.y);
                int age=frame-launchFrame;
                int duration=Mathf.Max(1,Mathf.RoundToInt(actions.Vault.length*30));
                if(caseIndex==0 && age>=0 && age<duration)CaptureVideo(age);
                if(age==duration/4 || age==duration/2 || age==duration*3/4)Capture("saut-"+caseIndex+"-"+age.ToString("000"));
            }
            if(landingFrame<0 && launchFrame>0 && actions.ActionName!="Franchissement")
            {
                landingFrame=frame;
                if(peak<obstacle.max.y+.14f)throw new Exception("Vault did not clear cadaver height: "+peak+" / "+obstacle.max.y);
                if(motor.transform.position.x<=obstacle.max.x+.35f)throw new Exception("Vault did not land beyond cadaver");
                if(!motor.GetComponent<CharacterController>().enabled)throw new Exception("CharacterController stayed disabled");
                Capture("saut-"+caseIndex+"-atterrissage");
                Debug.Log("RUBINE_VAULT_CASE_OK index="+caseIndex+" peak="+peak+" corpseTop="+obstacle.max.y+" distance="+Vector3.Distance(start,motor.transform.position));
                caseIndex++;
            }
            if(caseIndex==actions.Cadavers.Length && frame>landingFrame+5)
            {
                Debug.Log("RUBINE_VAULT_OK corpses="+caseIndex);
                SessionState.SetBool("RubineVaultReview",false);EditorApplication.Exit(0);return;
            }
            frame++;
        }
        catch(Exception e){SessionState.SetBool("RubineVaultReview",false);Debug.LogException(e);EditorApplication.Exit(1);}
    }
    static void Launch()
    {
        var corpse=actions.Cadavers[caseIndex];
        var renderer=corpse.GetComponentInChildren<Renderer>();
        obstacle=renderer.bounds;
        var cc=motor.GetComponent<CharacterController>();cc.enabled=false;
        motor.transform.position=new Vector3(obstacle.min.x-.6f,0,obstacle.center.z);
        cc.enabled=true;start=motor.transform.position;
        peak=0;landingFrame=-1;
        if(!actions.TryVault())throw new Exception("Vault refused for "+corpse.name);
        launchFrame=frame;
        Debug.Log("RUBINE_VAULT_LAUNCH index="+caseIndex+" duration="+actions.Vault.length+" corpse="+corpse.name+" bounds="+obstacle);
    }
    static void Capture(string name)
    {
        var focus=obstacle.center+Vector3.up*.22f;
        camera.transform.position=obstacle.center+new Vector3(1.7f,1.25f,-2.2f);
        camera.transform.LookAt(focus);camera.Render();
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,960,720),0,0);image.Apply();RenderTexture.active=null;
        var folder=Path.GetFullPath("../../output/previews/personnages-refonte/rubine/franchissement");
        Directory.CreateDirectory(folder);File.WriteAllBytes(Path.Combine(folder,name+".png"),image.EncodeToPNG());
    }
    static void CaptureVideo(int age)
    {
        camera.transform.position=obstacle.center+new Vector3(0,1.9f,-4.8f);
        camera.fieldOfView=52f;
        camera.transform.LookAt(obstacle.center+Vector3.up*.45f);camera.Render();
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,960,720),0,0);image.Apply();RenderTexture.active=null;
        var folder=Path.GetFullPath("../../.tmp/rubine-vault-video-frames");
        Directory.CreateDirectory(folder);
        File.WriteAllBytes(Path.Combine(folder,"frame-"+(age+1).ToString("000")+".jpg"),image.EncodeToJPG(93));
    }
}
