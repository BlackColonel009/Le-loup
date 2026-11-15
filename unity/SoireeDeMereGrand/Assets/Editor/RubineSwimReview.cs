using System;
using System.IO;
using UnityEditor;
using UnityEngine;

public static class RubineSwimReview
{
    static int frame,last=-1;
    static RubineLocomotionMotor motor;
    static NewRubineSwimArea pond;
    static Camera camera;
    static RenderTexture target;
    static Texture2D image;
    static Vector3 swimStart;

    public static void Verify()
    {
        NewRubinePlayableReview.Build();
        SessionState.SetBool("RubineSwimReview",true);
        EditorApplication.update+=Step;EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]static void Resume()
    {if(SessionState.GetBool("RubineSwimReview",false))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling || Time.frameCount==last)return;
        last=Time.frameCount;
        try
        {
            if(motor==null)
            {
                motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();if(motor==null)return;
                pond=UnityEngine.Object.FindFirstObjectByType<NewRubineSwimArea>();
                if(pond==null || motor.Swim==null)throw new Exception("Swim setup missing");
                UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>().SetPaused(false);
                Time.captureFramerate=30;
                target=new RenderTexture(960,720,24);image=new Texture2D(960,720,TextureFormat.RGB24,false);
                camera=new GameObject("Swim review camera").AddComponent<Camera>();
                camera.CopyFrom(motor.ViewCamera);camera.targetTexture=target;
                return;
            }
            if(frame==1)
            {
                motor.GetComponent<NewRubineActions>().ToggleTorch();
                var cc=motor.GetComponent<CharacterController>();cc.enabled=false;
                motor.transform.position=pond.transform.position+new Vector3(-1.1f,0,0);cc.enabled=true;
                motor.AnalogInput=new Vector2(1,0);swimStart=motor.transform.position;
            }
            if(frame==22 || frame==45 || frame==65)Capture(frame);
            if(frame==65)
            {
                if(!motor.Swimming || motor.MotionState!="Nage")throw new Exception("Swim animation not active");
                if(motor.GetComponent<NewRubineActions>().TorchOn)throw new Exception("Torch stayed lit in water");
                if(Vector3.Distance(swimStart,motor.transform.position)<.5f)throw new Exception("Analogue did not move Rubine through water");
                motor.AnalogInput=Vector2.zero;
            }
            if(frame==70)
            {
                var cc=motor.GetComponent<CharacterController>();cc.enabled=false;
                motor.transform.position=pond.transform.position+new Vector3(2.1f,0,0);cc.enabled=true;
            }
            if(frame==85)
            {
                if(motor.Swimming || motor.MotionState=="Nage")throw new Exception("Swim exit failed");
                Debug.Log("RUBINE_SWIM_OK clip="+motor.Swim.name+" displacement="+Vector3.Distance(swimStart,motor.transform.position));
                SessionState.SetBool("RubineSwimReview",false);EditorApplication.Exit(0);return;
            }
            frame++;
        }
        catch(Exception e){SessionState.SetBool("RubineSwimReview",false);Debug.LogException(e);EditorApplication.Exit(1);}
    }
    static void Capture(int sample)
    {
        var focus=motor.transform.position+Vector3.up*.4f;
        camera.transform.position=motor.transform.position+new Vector3(2.2f,1.25f,-1.8f);
        camera.transform.LookAt(focus);camera.Render();
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,960,720),0,0);image.Apply();RenderTexture.active=null;
        var folder=Path.GetFullPath("../../output/previews/personnages-refonte/rubine/nage-unity");
        Directory.CreateDirectory(folder);
        File.WriteAllBytes(Path.Combine(folder,"nage-"+sample.ToString("000")+".png"),image.EncodeToPNG());
        Debug.Log("RUBINE_SWIM_FRAME "+sample+" state="+motor.MotionState+" pos="+motor.transform.position);
    }
}
