using System;
using System.IO;
using System.Collections.Generic;
using System.Net;
using MereGrand.LocalLobby;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

public sealed class MereGrandHomeImageImporter : AssetPostprocessor
{
    private void OnPreprocessTexture()
    {
        if (!assetPath.StartsWith("Assets/HomeUI/Art/", StringComparison.Ordinal)) return;
        var importer = (TextureImporter)assetImporter;
        importer.textureType = TextureImporterType.Default;
        importer.textureShape = TextureImporterShape.Texture2D;
        importer.textureCompression = TextureImporterCompression.Uncompressed;
        importer.crunchedCompression = false;
        importer.maxTextureSize = 8192;
        importer.npotScale = TextureImporterNPOTScale.None;
        importer.mipmapEnabled = false;
        importer.alphaIsTransparency = true;
    }
}

public static class MereGrandHomeReview
{
    public const string Scene = "Assets/QualityReview/Interface/Accueil_MereGrand.unity";
    [MenuItem("Mère-grand/Validation graphique/6 — Accueil mobile")]
    public static void Build()
    {
        if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        MakeButton("gold", new Color(.95f,.77f,.40f), new Color(.61f,.35f,.10f));
        MakeButton("plum", new Color(.28f,.16f,.25f), new Color(.10f,.05f,.12f));
        MakeButton("sage", new Color(.33f,.39f,.25f), new Color(.14f,.19f,.13f));
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        AssetDatabase.ImportAsset("Assets/HomeUI/Home.uss", ImportAssetOptions.ForceUpdate | ImportAssetOptions.ForceSynchronousImport);
        Directory.CreateDirectory("Assets/QualityReview/Interface");
        var panel = AssetDatabase.LoadAssetAtPath<PanelSettings>("Assets/HomeUI/HomePanel.asset");
        if (panel == null)
        {
            panel = ScriptableObject.CreateInstance<PanelSettings>();
            AssetDatabase.CreateAsset(panel, "Assets/HomeUI/HomePanel.asset");
        }
        panel.scaleMode = PanelScaleMode.ScaleWithScreenSize;
        panel.referenceResolution = new Vector2Int(1280, 720);
        panel.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight;
        panel.match = 1f;
        panel.themeStyleSheet = AssetDatabase.LoadAssetAtPath<ThemeStyleSheet>("Assets/HomeUI/HomeTheme.tss");
        panel.targetTexture = null;
        EditorUtility.SetDirty(panel);
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var camera = new GameObject("Caméra accueil").AddComponent<Camera>();
        camera.tag = "MainCamera";
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = new Color(.08f,.05f,.10f);
        var ui = new GameObject("Accueil · validation mobile");
        var document = ui.AddComponent<UIDocument>();
        document.panelSettings = panel;
        var home = ui.AddComponent<MereGrandHome>();
        home.Theme = AssetDatabase.LoadAssetAtPath<StyleSheet>("Assets/HomeUI/Home.uss");
        home.Background = Texture("background");
        home.RubinePortrait = Texture("rubine");
        home.PelerinePortrait = Texture("pelerine");
        home.WolfPortrait = Texture("loup");
        home.DisplayFont = AssetDatabase.LoadAssetAtPath<Font>("Assets/HomeUI/Fonts/display.ttf");
        home.BodyFont = AssetDatabase.LoadAssetAtPath<Font>("Assets/HomeUI/Fonts/body.ttf");
        if (home.Background == null || home.Theme == null || home.DisplayFont == null || home.BodyFont == null)
            throw new Exception("Missing home screen resources");
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), Scene);
        AssetDatabase.SaveAssets();
        Debug.Log("MEREGRAND_HOME_BUILD_OK");
    }

    private static void MakeButton(string name, Color top, Color bottom)
    {
        var texture = new Texture2D(256,96,TextureFormat.RGBA32,false);
        for (int y=0;y<96;y++)
            for (int x=0;x<256;x++)
            {
                float t=y/95f;
                Color c=Color.Lerp(bottom,top,t);
                c=Color.Lerp(c,Color.white,Mathf.Exp(-Mathf.Pow((t-.86f)*12f,2))*.14f);
                // Fine inset gold rule and restrained metallic grain, all generated UI artwork.
                bool line=(y==6 || y==89) && x>17 && x<239;
                if(line)c=Color.Lerp(c,new Color(1f,.86f,.59f),.42f);
                float grain=Mathf.Sin(x*13.7f+y*9.3f)*.008f;
                c.r+=grain;c.g+=grain;c.b+=grain;
                texture.SetPixel(x,y,c);
            }
        texture.Apply();
        File.WriteAllBytes("Assets/HomeUI/Art/button-"+name+".png",texture.EncodeToPNG());
        UnityEngine.Object.DestroyImmediate(texture);
    }

    private static Texture2D Texture(string name) => AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/HomeUI/Art/" + name + ".png");

    public static void Capture()
    {
        Build();
        SessionState.SetBool("MereGrandLobbyCapture", false);
        SessionState.SetBool("MereGrandHomeCapture", true);
        EditorApplication.isPlaying = true;
    }

    public static void CaptureLobby()
    {
        BuildLobby();
        SessionState.SetBool("MereGrandLobbyCapture", true);
        SessionState.SetBool("MereGrandHomeCapture", true);
        EditorApplication.isPlaying = true;
    }

    [MenuItem("Mère-grand/Validation graphique/7 — Salon mobile")]
    public static void BuildLobby()
    {
        Build();
        var home=UnityEngine.Object.FindFirstObjectByType<MereGrandHome>();
        home.InitialRoute="create";
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),"Assets/QualityReview/Interface/Salon_MereGrand.unity");
        AssetDatabase.SaveAssets();
    }

    private static int frames;
    private static double captureStarted;
    private static RenderTexture target;
    private static List<LocalLobbyClient> reviewGuests;
    private static bool reviewReady;
    [InitializeOnLoadMethod]
    private static void ResumeCapture()
    {
        if (SessionState.GetBool("MereGrandHomeCapture", false)) EditorApplication.update += CaptureUpdate;
    }

    private static void CaptureUpdate()
    {
        if (!EditorApplication.isPlaying || EditorApplication.isCompiling) return;
        try
        {
            var home = UnityEngine.Object.FindFirstObjectByType<MereGrandHome>();
            if (home == null) return;
            home.PreviewOnly = true;
            if (target == null)
            {
                captureStarted = EditorApplication.timeSinceStartup;
                target = new RenderTexture(1536,864,24);
                target.Create();
                home.GetComponent<UIDocument>().panelSettings.targetTexture = target;
            }
            if (++frames < 100 || EditorApplication.timeSinceStartup - captureStarted < 1.1) return;
            bool isLobby=SessionState.GetBool("MereGrandLobbyCapture",false);
            if(isLobby)
            {
                if(home.Lobby==null || home.Lobby.Client==null)
                {
                    home.ShowLocalLobby("create");
                    var host=new LocalLobbyServer(true,3);
                    var owner=new LocalLobbyClient(IPAddress.Loopback,host.Port,host.Code,"Logan",host.HostSecret);
                    home.Lobby.SetReviewConnection(host,owner,"127.0.0.1:"+host.Port);
                    return;
                }
                var room=home.Lobby;
                if(room.Client.State==null)return;
                if(reviewGuests==null)
                {
                    reviewGuests=new List<LocalLobbyClient>();
                    foreach(string alias in new[]{"Rubis","Luna","Milo"})
                        reviewGuests.Add(new LocalLobbyClient(IPAddress.Loopback,room.Server.Port,room.Server.Code,alias));
                    return;
                }
                if(reviewGuests.Exists(g=>g.State==null))return;
                if(!reviewReady)
                {
                    room.Client.Send(LobbyCommand.Ready,1);
                    reviewGuests[1].Send(LobbyCommand.Ready,1);
                    reviewGuests[2].Send(LobbyCommand.Ready,1);
                    reviewReady=true;captureStarted=EditorApplication.timeSinceStartup;
                    return;
                }
                if(room.Client.State.Seats.Length!=4 || Array.FindAll(room.Client.State.Seats,s=>s.Ready).Length!=3 ||
                    EditorApplication.timeSinceStartup-captureStarted<1.2)return;
                Debug.Log("MEREGRAND_LOBBY_FOUR_CLIENTS_READY_OK");
            }
            var root = home.GetComponent<UIDocument>().rootVisualElement;
            foreach (string route in isLobby ? Array.Empty<string>() : new[]{"play","create","join","characters","challenges","collection","help","settings"})
            {
                if (root.Q<Button>(route) == null) throw new Exception("Missing button " + route);
                home.Open(route);
                home.CloseDialog();
            }
            if (root.resolvedStyle.width <= 0) throw new Exception("UI has no layout");
            string output = Path.Combine(Environment.GetEnvironmentVariable("MEREGRAND_PREVIEW_OUTPUT") ?? Path.GetFullPath("../../output/previews/interface"), isLobby ? "salon-unity.png" : "accueil-unity.png");
            Directory.CreateDirectory(Path.GetDirectoryName(output));
            RenderTexture.active = target;
            var texture = new Texture2D(target.width,target.height,TextureFormat.RGBA32,false);
            texture.ReadPixels(new Rect(0,0,target.width,target.height),0,0);
            texture.Apply();
            File.WriteAllBytes(output,texture.EncodeToPNG());
            RenderTexture.active = null;
            UnityEngine.Object.DestroyImmediate(texture);
            if(reviewGuests!=null) foreach(var guest in reviewGuests)guest.Dispose();
            home.Lobby?.Dispose();
            SessionState.SetBool("MereGrandHomeCapture", false);
            EditorApplication.update -= CaptureUpdate;
            Debug.Log("MEREGRAND_HOME_CAPTURE_OK " + output);
            EditorApplication.Exit(0);
        }
        catch (Exception e)
        {
            SessionState.SetBool("MereGrandHomeCapture", false);
            Debug.LogException(e);
            EditorApplication.Exit(1);
        }
    }
}
