using System;
using System.Linq;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

public static class NewCharacterHudVerification
{
    const string Key="CharacterHudVerificationRole";
    static int frames;
    static RenderTexture uiTexture;
    static UIDocument captureDocument;
    public static void VerifyRubine()
    {
        EditorSceneManager.OpenScene(RubinePracticeSession.ScenePath);
        SessionState.SetString(Key,"Rubine");EditorApplication.isPlaying=true;
    }
    public static void VerifyWolf()
    {
        EditorSceneManager.OpenScene(NewWolfPlayableReview.Scene);
        SessionState.SetString(Key,"Wolf");EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]
    static void Resume()
    {if(!string.IsNullOrEmpty(SessionState.GetString(Key,"")))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!EditorApplication.isPlaying)return;
        frames++;
        if(frames==2)
        {
            var initialHud=UnityEngine.Object.FindFirstObjectByType<NewCharacterHud>();
            if(initialHud)
            {
                captureDocument=initialHud.GetComponent<UIDocument>();
                if(!captureDocument)captureDocument=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>()?.GetComponent<UIDocument>();
                uiTexture=new RenderTexture(1280,720,24,RenderTextureFormat.ARGB32);uiTexture.Create();
                captureDocument.panelSettings.targetTexture=uiTexture;
            }
        }
        if(frames==40)
            UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>()?.SetPaused(false);
        if(frames==59)
        {
            var controls=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();
            if(controls)controls.GetComponent<UIDocument>().rootVisualElement.Q("practice-menu").style.display=DisplayStyle.None;
        }
        if(frames<65)return;
        try
        {
            var hud=UnityEngine.Object.FindFirstObjectByType<NewCharacterHud>();
            if(!hud)throw new Exception("HUD absent de la scène");
            var document=hud.GetComponent<UIDocument>();
            if(!document)document=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>()?.GetComponent<UIDocument>();
            if(!document || !document.panelSettings)throw new Exception("PanelSettings absent");
            var labels=document.rootVisualElement.Query<Button>().ToList().Select(b=>b.text).ToArray();
            var role=SessionState.GetString(Key,"");
            foreach(var expected in role=="Wolf"
                ?new[]{"Cible","Caméra","Morsure","Pierre Alpha","Cœur Alpha","Malédiction"}
                :new[]{"Cible","Caméra","Feinte","Torche","Émotes","Invisibilité","Pèlerine","Réparer","Examiner"})
                if(!labels.Contains(expected))throw new Exception("Bouton manquant: "+expected);
            if(role=="Wolf")
            {
                var wolf=hud.GetComponent<NewWolfPlayable>();
                if(!wolf || !wolf.Target)throw new Exception("Loup ou cible absent");
                wolf.RecenterCamera();
                if(Vector3.Distance(wolf.ViewCamera.transform.position,wolf.transform.position)<4f)
                    throw new Exception("Recentrage caméra incorrect");
            }
            else if(!hud.GetComponent<NewRubineActions>() || !hud.GetComponent<NewRubineWorkGameplay>())
                throw new Exception("Actions Rubine absentes");
            Capture(hud,role);
            Debug.Log("CHARACTER_HUD_VERIFIED role="+role+" buttons="+labels.Length);
            Finish(0);
        }
        catch(Exception error){Debug.LogError("CHARACTER_HUD_FAILED "+error);Finish(1);}
    }
    static void Capture(NewCharacterHud hud,string role)
    {
        var camera=role=="Wolf"?hud.GetComponent<NewWolfPlayable>().ViewCamera:hud.GetComponent<RubineLocomotionMotor>().ViewCamera;
        var scene=new RenderTexture(1280,720,24);scene.Create();
        var composed=new RenderTexture(1280,720,24);composed.Create();
        var prior=camera.targetTexture;camera.targetTexture=scene;camera.Render();camera.targetTexture=prior;
        var blend=new Material(Shader.Find("Hidden/MereGrand/ReviewComposite"));
        blend.SetTexture("_OverlayTex",uiTexture);Graphics.Blit(scene,composed,blend);
        var image=new Texture2D(1280,720,TextureFormat.RGB24,false);
        RenderTexture.active=composed;image.ReadPixels(new Rect(0,0,1280,720),0,0);image.Apply();RenderTexture.active=null;
        var output=Path.GetFullPath("../../output/previews/interface/hud-personnages-unity");
        Directory.CreateDirectory(output);
        File.WriteAllBytes(Path.Combine(output,role=="Wolf"?"loup.png":"rubine.png"),image.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(image);UnityEngine.Object.DestroyImmediate(blend);
        scene.Release();composed.Release();UnityEngine.Object.DestroyImmediate(scene);UnityEngine.Object.DestroyImmediate(composed);
    }
    static void Finish(int code)
    {
        if(captureDocument && captureDocument.panelSettings)captureDocument.panelSettings.targetTexture=null;
        if(uiTexture){uiTexture.Release();UnityEngine.Object.DestroyImmediate(uiTexture);uiTexture=null;}
        SessionState.EraseString(Key);EditorApplication.update-=Step;
        EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(code);
    }
}
