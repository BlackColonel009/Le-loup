using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Records consecutive Unity Play Mode frames so pose timing can be inspected,
// rather than inferring movement quality from successful damage checks.
public static class AnimationSequenceReview
{
    const string Key="AnimationSequenceReview";
    const int Columns=5,Rows=4,TileWidth=320,TileHeight=240;
    static NewWolfPlayable wolf;
    static int stage=-1,frame,lastUnityFrame=-1,impactFrame=-1;
    static Texture2D sheet;
    static int saved;
    static Vector3 startPosition;
    static float handGapAtImpact;
    public static void Verify()
    {
        EditorSceneManager.OpenScene(NewWolfPlayableReview.Scene);
        SessionState.SetBool(Key,true);EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]
    static void Resume(){if(SessionState.GetBool(Key,false))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!SessionState.GetBool(Key,false) || !EditorApplication.isPlaying || lastUnityFrame==Time.frameCount)return;
        lastUnityFrame=Time.frameCount;
        try
        {
            if(!wolf)
            {
                wolf=UnityEngine.Object.FindFirstObjectByType<NewWolfPlayable>();
                if(!wolf || wolf.Session==null || !wolf.Target)return;
                Time.captureFramerate=30;
                wolf.BeforeImpact+=_=>
                {
                    impactFrame=frame;
                    if(stage!=2 && stage!=3)return;
                    var body=wolf.Target.GetComponent<Collider>();
                    handGapAtImpact=float.PositiveInfinity;
                    foreach(var bone in wolf.Malefic.GetComponentsInChildren<Transform>(true))
                        if(bone.name.EndsWith("LeftHand") || bone.name.EndsWith("RightHand"))
                            handGapAtImpact=Mathf.Min(handGapAtImpact,
                                Vector3.Distance(bone.position,body.ClosestPoint(bone.position)));
                    Debug.Log("MUTANT_HAND_CONTACT stage="+stage+" gap="+handGapAtImpact.ToString("0.000")+
                        " wolf="+wolf.transform.position+" rubine="+wolf.Target.transform.position);
                };
                BeginAttack(0);
                return;
            }
            frame++;
            if(stage==0 || stage==2 || stage==3)
            {
                if(frame%(stage==3?6:3)==0 && saved<Columns*Rows)CaptureTile();
                if(frame>=(stage==3?126:57))
                {
                    if(impactFrame<0 || wolf.Target.Hearts==3)
                        throw new Exception("Impact did not occur in "+(stage==0?"bite":"punch"));
                    SaveSheet(stage==0?"sequence-morsure":stage==2?"sequence-frappe":"sequence-saut-lourd");
                    Debug.Log("SEQUENCE_REVIEW "+(stage==0?"morsure":stage==2?"frappe":"saut-lourd")+
                        " impactFrame="+impactFrame+" reactionClip="+wolf.Target.Hit.name+
                        " displacement="+Vector3.Distance(startPosition,wolf.Target.transform.position).ToString("0.00")+
                        (stage>=2?" handGap="+handGapAtImpact.ToString("0.000"):""));
                    if(stage==3){Finish(0);return;}
                    if(stage==2){BeginAttack(3);return;}
                    stage=1;frame=0;
                    if(!wolf.Night)wolf.Session.BeginNight();
                    if(!wolf.Session.Collect(wolf.PlayerId,NewBoostKind.CursedArm,Time.time) || !wolf.ActivateCurse())
                        throw new Exception("Mutant transformation failed");
                }
            }
            else if(stage==1 && wolf.FormName=="Maléfique" && frame>50)
                BeginAttack(2);
        }
        catch(Exception error){Debug.LogError("SEQUENCE_REVIEW_FAILED "+error);Finish(1);}
    }
    static void BeginAttack(int nextStage)
    {
        stage=nextStage;frame=0;impactFrame=-1;saved=0;
        sheet=new Texture2D(Columns*TileWidth,Rows*TileHeight,TextureFormat.RGB24,false);
        wolf.Target.Hearts=3;wolf.Target.Crouched=false;wolf.Target.Downed=false;
        wolf.Target.transform.SetPositionAndRotation(wolf.transform.position+wolf.transform.forward*.86f,Quaternion.identity);
        startPosition=wolf.Target.transform.position;
        if(nextStage==3)
        {if(!wolf.RequestJumpAttack())throw new Exception("Jump request rejected");}
        else if(!wolf.RequestAttack())throw new Exception("Attack request rejected at stage "+stage);
    }
    static void CaptureTile()
    {
        var camera=wolf.ViewCamera;
        var priorPosition=camera.transform.position;var priorRotation=camera.transform.rotation;
        var priorTarget=camera.targetTexture;
        camera.transform.position=wolf.transform.position+new Vector3(2.3f,1.5f,1.6f);
        camera.transform.LookAt((wolf.transform.position+wolf.Target.transform.position)*.5f+Vector3.up*.65f);
        var target=new RenderTexture(TileWidth,TileHeight,24);target.Create();
        camera.targetTexture=target;camera.Render();
        var tile=new Texture2D(TileWidth,TileHeight,TextureFormat.RGB24,false);
        RenderTexture.active=target;tile.ReadPixels(new Rect(0,0,TileWidth,TileHeight),0,0);tile.Apply();RenderTexture.active=null;
        int x=(saved%Columns)*TileWidth;
        int y=(Rows-1-saved/Columns)*TileHeight;
        sheet.SetPixels(x,y,TileWidth,TileHeight,tile.GetPixels());saved++;
        camera.targetTexture=priorTarget;camera.transform.SetPositionAndRotation(priorPosition,priorRotation);
        target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(tile);
    }
    static void SaveSheet(string name)
    {
        sheet.Apply();
        var folder=Path.GetFullPath("../../output/previews/personnages-refonte/loups/continuite");
        Directory.CreateDirectory(folder);
        File.WriteAllBytes(Path.Combine(folder,name+".png"),sheet.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(sheet);sheet=null;
    }
    static void Finish(int code)
    {
        SessionState.EraseBool(Key);EditorApplication.update-=Step;
        EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(code);
    }
}
