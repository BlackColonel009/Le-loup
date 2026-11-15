using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

public static class RubinePlayableReview
{
    [MenuItem("Mère-grand/Jouer/Créer l’application Windows de Rubine")]
    public static void BuildWindows()
    {
        string destination=Environment.GetEnvironmentVariable("MEREGRAND_WINDOWS_BUILD");
        if(string.IsNullOrEmpty(destination))destination=Path.GetFullPath("../../output/builds/Rubine-Essai/Rubine-Essai.exe");
        Directory.CreateDirectory(Path.GetDirectoryName(destination));
        var options=new BuildPlayerOptions
        {
            scenes=new[]{MereGrandHomeReview.Scene,RubinePracticeSession.ScenePath,"Assets/QualityReview/Interface/Salon_MereGrand.unity"},
            locationPathName=destination,
            target=BuildTarget.StandaloneWindows64,
            options=BuildOptions.None
        };
        var report=BuildPipeline.BuildPlayer(options);
        if(report.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)
            throw new Exception("RUBINE_WINDOWS_BUILD_FAILED "+report.summary.result+" errors="+report.summary.totalErrors);
        Debug.Log("RUBINE_WINDOWS_BUILD_OK "+destination+" bytes="+report.summary.totalSize);
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
    [MenuItem("Mère-grand/Jouer/Essai Rubine")]
    public static void Build()
    {
        if(!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        NewRubinePlayableReview.Build();return;
        EditorSceneManager.OpenScene("Assets/QualityReview/RubineLocomotion/Validation_Rubine_Locomotion.unity");
        var controls=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();
        controls.Playable=true;controls.Portrait=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/HomeUI/Art/rubine.png");
        controls.Motor.DrivenExternally=false;controls.Motor.AnalogInput=Vector2.zero;
        var material=AssetDatabase.LoadAssetAtPath<Material>("Assets/QualityReview/RubineLocomotion/Ground.mat");
        for(int i=0;i<4;i++)
        {
            var wall=GameObject.CreatePrimitive(PrimitiveType.Cube);wall.name="Limite du terrain d’essai "+i;
            wall.transform.position=i<2?new Vector3(i==0?-19:19,.5f,0):new Vector3(0,.5f,i==2?-19:19);
            wall.transform.localScale=i<2?new Vector3(.3f,1,38):new Vector3(38,1,.3f);
            wall.GetComponent<Renderer>().sharedMaterial=material;
        }
        EditorSceneManager.SaveScene(SceneManager.GetActiveScene(),RubinePracticeSession.ScenePath);
        var scenes=EditorBuildSettings.scenes.ToList();
        foreach(string path in new[]{RubinePracticeSession.ScenePath,MereGrandHomeReview.Scene,"Assets/QualityReview/Interface/Salon_MereGrand.unity"})
        {
            var existing=scenes.Find(s=>s.path==path);
            if(existing!=null)existing.enabled=true;else scenes.Add(new EditorBuildSettingsScene(path,true));
        }
        EditorBuildSettings.scenes=scenes.ToArray();AssetDatabase.SaveAssets();
        Debug.Log("RUBINE_PLAYABLE_BUILD_OK");
    }

    public static void Verify()
    {
        Build();EditorSceneManager.OpenScene(MereGrandHomeReview.Scene);
        SessionState.SetBool("RubinePlayableVerify",true);EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod] private static void Resume()
    {if(SessionState.GetBool("RubinePlayableVerify",false))EditorApplication.update+=Step;}
    private static int frame,lastFrame=-1,stage;
    private static double started;
    private static RubineLocomotionInput controls;
    private static MereGrandHome home;
    private static Vector3 origin,pausedAt;
    private static float walkSpeed,runSpeed;
    private static RenderTexture sceneImage,uiImage,composite;
    private static Material blend;
    private static string output;
    private static void Pointer(VisualElement target,EventType type,Vector2 location)
    {
        var source=new Event(){type=type,mousePosition=location,button=0};
        if(type==EventType.MouseDown){using(var e=PointerDownEvent.GetPooled(source))target.SendEvent(e);}
        else if(type==EventType.MouseDrag){using(var e=PointerMoveEvent.GetPooled(source))target.SendEvent(e);}
        else {using(var e=PointerUpEvent.GetPooled(source))target.SendEvent(e);}
    }
    private static void Step()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling)return;
        if(started==0)started=EditorApplication.timeSinceStartup;
        if(Time.frameCount==lastFrame)return;lastFrame=Time.frameCount;
        try
        {
            if(EditorApplication.timeSinceStartup-started>150)throw new Exception("Playable trial timeout");
            if(stage==0)
            {
                home=UnityEngine.Object.FindFirstObjectByType<MereGrandHome>();if(home==null)return;
                home.Open("practice");stage=1;return;
            }
            if(stage==1)
            {
                controls=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();if(controls==null)return;
                Time.captureFramerate=30;
                output=Environment.GetEnvironmentVariable("MEREGRAND_PLAYABLE_OUTPUT")??Path.GetFullPath("../../output/previews/interface/rubine-jouable");Directory.CreateDirectory(output);
                sceneImage=new RenderTexture(1280,720,24);sceneImage.Create();
                uiImage=new RenderTexture(1280,720,24,RenderTextureFormat.ARGB32);uiImage.Create();
                composite=new RenderTexture(1280,720,24);composite.Create();
                var doc=controls.GetComponent<UIDocument>();var panel=UnityEngine.Object.Instantiate(doc.panelSettings);
                panel.targetTexture=uiImage;panel.clearColor=true;panel.colorClearValue=Color.clear;doc.panelSettings=panel;
                controls.enabled=false;controls.enabled=true;controls.SetPaused(false);
                blend=new Material(Shader.Find("Hidden/MereGrand/ReviewComposite"));blend.SetTexture("_OverlayTex",uiImage);
                origin=controls.Motor.transform.position;stage=2;frame=0;return;
            }
            if(stage==3)
            {
                if(SceneManager.GetSceneByPath(RubinePracticeSession.ScenePath).isLoaded)return;
                if(home.GetComponent<UIDocument>().rootVisualElement.resolvedStyle.display==DisplayStyle.None)throw new Exception("Home not restored");
                Debug.Log("RUBINE_PLAYABLE_VERIFY_OK pointerWalk="+walkSpeed+" pointerRun="+runSpeed+" release=True pause=True return=True");
                SessionState.SetBool("RubinePlayableVerify",false);EditorApplication.Exit(0);return;
            }
            var stick=controls.GetComponent<UIDocument>().rootVisualElement.Q("movement-stick");
            Vector2 center=stick.worldBound.center;
            if(frame==15)Pointer(stick,EventType.MouseDown,center+new Vector2(0,-20));
            if(frame==45){walkSpeed=controls.Motor.Speed;if(walkSpeed<.8f || walkSpeed>1.7f)throw new Exception("Partial stick did not walk");}
            if(frame==50)Pointer(stick,EventType.MouseDrag,center+new Vector2(48,0));
            if(frame==80)
            {
                runSpeed=controls.Motor.Speed;if(runSpeed<2.8f)throw new Exception("Full stick did not run");
                var cape=controls.Motor.GetComponent<NewRubineCapeMotion>();
                if(cape==null || cape.Weight<25)throw new Exception("Back cape did not lift during sprint");
            }
            if(frame==90)Pointer(stick,EventType.MouseUp,center);
            if(frame==115)
            {
                if(controls.Motor.Speed>.1f || controls.Motor.AnalogInput!=Vector2.zero)throw new Exception("Release failed");
                if(Vector3.Distance(origin,controls.Motor.transform.position)<2)throw new Exception("No travel");
                var cape=controls.Motor.GetComponent<NewRubineCapeMotion>();
                if(cape==null || cape.Weight>25)throw new Exception("Back cape did not settle after stopping");
                Debug.Log("RUBINE_CAPE_MOTION_OK sprintLift=True idleSettle=True");
                controls.SetPaused(true);pausedAt=controls.Motor.transform.position;
            }
            if(frame==125)
            {if(Vector3.Distance(pausedAt,controls.Motor.transform.position)>.001f)throw new Exception("Pause moved actor");controls.SetPaused(false);}
            if(frame==130)Pointer(stick,EventType.MouseDown,center+new Vector2(0,20));
            if(frame==145)
            {
                if(controls.Motor.Speed<.8f)throw new Exception("Resume failed");
                Pointer(stick,EventType.MouseUp,center);RubinePracticeSession.Return();stage=3;return;
            }
            if(frame>=20 && frame<=140 && frame%2==0)Capture(frame);
            frame++;
        }
        catch(Exception error){SessionState.SetBool("RubinePlayableVerify",false);Debug.LogException(error);EditorApplication.Exit(1);}
    }
    private static void Capture(int index)
    {
        controls.RefreshCamera();var camera=controls.ViewCamera;camera.targetTexture=sceneImage;camera.Render();camera.targetTexture=null;
        Graphics.Blit(sceneImage,composite,blend);RenderTexture.active=composite;
        var image=new Texture2D(1280,720,TextureFormat.RGB24,false);image.ReadPixels(new Rect(0,0,1280,720),0,0);image.Apply();
        File.WriteAllBytes(Path.Combine(output,"frame-"+index.ToString("000")+".png"),image.EncodeToPNG());
        RenderTexture.active=null;UnityEngine.Object.DestroyImmediate(image);
    }
}
