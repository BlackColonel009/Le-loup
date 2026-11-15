using System;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;

public static class RubineDigPoseReview
{
    static int frame,last=-1;
    static NewRubineActions actions;
    static NewRubineWorkGameplay work;
    static RubineLocomotionMotor motor;
    static Camera camera;
    static RenderTexture target;
    static RenderTexture uiTexture,composite;
    static Material blend;
    static Texture2D image;
    static string output;
    public static void Verify()
    {
        NewRubinePlayableReview.Build();
        SessionState.SetBool("RubineDigPoseReview",true);
        EditorApplication.update+=Step;EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]static void Resume()
    {if(SessionState.GetBool("RubineDigPoseReview",false))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling || Time.frameCount==last)return;
        last=Time.frameCount;
        try
        {
            if(actions==null)
            {
                actions=UnityEngine.Object.FindFirstObjectByType<NewRubineActions>();if(actions==null)return;
                work=actions.GetComponent<NewRubineWorkGameplay>();if(work==null)throw new Exception("Work gameplay missing");
                motor=actions.Motor;UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>().SetPaused(false);
                Time.captureFramerate=30;
                output=Path.GetFullPath("../../output/previews/personnages-refonte/rubine/travail");Directory.CreateDirectory(output);
                target=new RenderTexture(960,720,24);image=new Texture2D(960,720,TextureFormat.RGB24,false);
                camera=new GameObject("Vue dig").AddComponent<Camera>();camera.CopyFrom(motor.ViewCamera);camera.targetTexture=target;
                uiTexture=new RenderTexture(960,720,24,RenderTextureFormat.ARGB32);uiTexture.Create();
                composite=new RenderTexture(960,720,24);composite.Create();
                var doc=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>().GetComponent<UIDocument>();
                var panel=UnityEngine.Object.Instantiate(doc.panelSettings);panel.targetTexture=uiTexture;
                panel.clearColor=true;panel.colorClearValue=Color.clear;doc.panelSettings=panel;
                blend=new Material(Shader.Find("Hidden/MereGrand/ReviewComposite"));blend.SetTexture("_OverlayTex",uiTexture);
                return;
            }
            if(frame==1)
            {
                var cc=motor.GetComponent<CharacterController>();cc.enabled=false;
                motor.transform.position=new Vector3(-.94f,0,.3f);cc.enabled=true;
                if(!work.TryRepair())throw new Exception("Repair did not start");
            }
            if(frame==60 && (work.Progress<.5f || work.Progress>.8f))throw new Exception("Repair gauge did not advance");
            if(frame==100 && !work.RepairCompleted)throw new Exception("Repair did not complete");
            if(frame==105)
            {
                var cc=motor.GetComponent<CharacterController>();cc.enabled=false;
                motor.transform.position=new Vector3(0,0,-1);cc.enabled=true;
                motor.transform.rotation=Quaternion.identity;
                if(!work.TryPlaceTrap(0))throw new Exception("Trap placement did not start");
            }
            if(frame==175 && work.TrapCount!=1)throw new Exception("Trap placement did not complete");
            foreach(int sample in new[]{2,10,30,60,90,100,110,135,175})if(frame==sample)Capture(sample);
            if(frame==180){Debug.Log("RUBINE_WORK_OK repairGauge=True repairComplete=True trapPlaced=True");
                SessionState.SetBool("RubineDigPoseReview",false);EditorApplication.Exit(0);return;}
            frame++;
        }
        catch(Exception e){SessionState.SetBool("RubineDigPoseReview",false);Debug.LogException(e);EditorApplication.Exit(1);}
    }
    static void Capture(int sample)
    {
        camera.transform.position=motor.transform.position+new Vector3(2,1.35f,2.4f);
        camera.transform.LookAt(motor.transform.position+Vector3.up*.45f);camera.Render();
        Graphics.Blit(target,composite,blend);
        RenderTexture.active=composite;image.ReadPixels(new Rect(0,0,960,720),0,0);image.Apply();
        File.WriteAllBytes(Path.Combine(output,"dig-"+sample.ToString("000")+".png"),image.EncodeToPNG());RenderTexture.active=null;
        var footL=actions.Skin.GetBoneTransform(HumanBodyBones.LeftFoot);
        var footR=actions.Skin.GetBoneTransform(HumanBodyBones.RightFoot);
        Debug.Log("DIG_POSE frame="+sample+" action="+actions.ActionName+" progress="+work.Progress+" repair="+work.RepairCompleted+" traps="+work.TrapCount+" leftFootY="+footL.position.y+" rightFootY="+footR.position.y);
    }
}
