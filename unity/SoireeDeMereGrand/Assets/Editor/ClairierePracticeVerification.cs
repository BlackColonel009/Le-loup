using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

public static class ClairierePracticeVerification
{
    const string Key="ClairierePracticeVerification";
    static int frames;
    static UIDocument hudDocument;
    static RenderTexture uiTexture;
    public static void Verify()
    {
        EditorSceneManager.OpenScene("Assets/QualityReview/Interface/Accueil_MereGrand.unity");
        SessionState.SetBool(Key,true);
        EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]
    static void Resume()
    {if(SessionState.GetBool(Key,false))EditorApplication.update+=Step;}
    static void Step()
    {
        if(!EditorApplication.isPlaying)return;
        frames++;
        if(frames==25)
        {
            var home=UnityEngine.Object.FindFirstObjectByType<MereGrandHome>();
            if(home)home.Open("practice");
        }
        if(frames==110)
        {
            var input=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();
            if(input)
            {
                hudDocument=input.GetComponent<UIDocument>();
                uiTexture=new RenderTexture(1280,720,24,RenderTextureFormat.ARGB32);uiTexture.Create();
                hudDocument.panelSettings.targetTexture=uiTexture;
            }
        }
        if(frames<145)return;
        try
        {
            var motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
            var input=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();
            var map=UnityEngine.SceneManagement.SceneManager.GetSceneByPath(RubinePracticeSession.MapScenePath);
            if(!motor||!input||!map.isLoaded)throw new Exception("Rubine, interface ou carte non chargée");
            if(Vector3.Distance(motor.transform.position,new Vector3(52,.2f,-6))>4)
                throw new Exception("Point d'apparition incorrect: "+motor.transform.position);
            var mini=input.GetComponent<ClairiereMiniMap>();
            if(!mini)throw new Exception("Mini-carte absente");
            var buttons=hudDocument.rootVisualElement.Query<Button>().ToList();
            if(!buttons.Exists(b=>b.text=="CARTE · AGRANDIR") || !buttons.Exists(b=>b.text=="Refermer la carte") ||
               !buttons.Exists(b=>b.text=="Feinte"))throw new Exception("Boutons carte ou gameplay absents");
            mini.Open();
            if(!motor.MenuOpen)throw new Exception("Parchemin ne bloque pas le mouvement");
            mini.Close();
            if(motor.MenuOpen)throw new Exception("Parchemin ne se referme pas");
            Capture(motor.ViewCamera);
            Debug.Log("CLAIRIERE_PRACTICE_VERIFIED spawn="+motor.transform.position+" buttons="+buttons.Count);
            Finish(0);
        }
        catch(Exception ex){Debug.LogError("CLAIRIERE_PRACTICE_FAILED "+ex);Finish(1);}
    }
    static void Capture(Camera camera)
    {
        var scene=new RenderTexture(1280,720,24);scene.Create();
        var composed=new RenderTexture(1280,720,24);composed.Create();
        var old=camera.targetTexture;camera.targetTexture=scene;camera.Render();camera.targetTexture=old;
        var blend=new Material(Shader.Find("Hidden/MereGrand/ReviewComposite"));
        blend.SetTexture("_OverlayTex",uiTexture);Graphics.Blit(scene,composed,blend);
        var image=new Texture2D(1280,720,TextureFormat.RGB24,false);
        RenderTexture.active=composed;image.ReadPixels(new Rect(0,0,1280,720),0,0);image.Apply();RenderTexture.active=null;
        string output=Path.GetFullPath("../../output/previews/clairiere-mere-grand/essai-rubine-carte-hud.png");
        Directory.CreateDirectory(Path.GetDirectoryName(output));File.WriteAllBytes(output,image.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(image);UnityEngine.Object.DestroyImmediate(blend);
        scene.Release();composed.Release();UnityEngine.Object.DestroyImmediate(scene);UnityEngine.Object.DestroyImmediate(composed);
    }
    static void Finish(int code)
    {
        if(hudDocument&&hudDocument.panelSettings)hudDocument.panelSettings.targetTexture=null;
        if(uiTexture){uiTexture.Release();UnityEngine.Object.DestroyImmediate(uiTexture);uiTexture=null;}
        SessionState.SetBool(Key,false);EditorApplication.update-=Step;
        EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(code);
    }
}
