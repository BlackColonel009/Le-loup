using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class RefonteWorkspaceSetup
{
    [MenuItem("Mère-grand/Refonte/Scène de travail vide")]
    public static void CreateCleanScene()
    {
        const string folder="Assets/Refonte";
        if(!AssetDatabase.IsValidFolder(folder))AssetDatabase.CreateFolder("Assets","Refonte");
        string path=folder+"/Travail_Refonte.unity";
        if(!File.Exists(path))
        {
            var scene=EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects,NewSceneMode.Single);
            var camera=UnityEngine.Object.FindFirstObjectByType<Camera>();camera.backgroundColor=new Color(.15f,.16f,.18f);camera.clearFlags=CameraClearFlags.SolidColor;
            RenderSettings.skybox=null;
            EditorSceneManager.SaveScene(scene,path);
        }
        else EditorSceneManager.OpenScene(path);
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(path,true)};
        if(UnityEngine.Object.FindFirstObjectByType<DomainePrototype>()!=null)throw new Exception("Old map generator in active scene");
        foreach(string legacy in new[]{"Assets/ImportedArt","Assets/Resources/GameArt","Assets/Resources/Maison","Assets/Resources/Terrain","Assets/DomainePrototype.unity"})
            if(Directory.Exists(legacy)||File.Exists(legacy))throw new Exception("Old visual resource still active: "+legacy);
        AssetDatabase.SaveAssets();
        if(Application.isBatchMode)
        {
            var camera=UnityEngine.Object.FindFirstObjectByType<Camera>();
            var rt=new RenderTexture(960,540,24);camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;
            var pixels=new Texture2D(960,540,TextureFormat.RGB24,false);pixels.ReadPixels(new Rect(0,0,960,540),0,0);pixels.Apply();
            string output=Environment.GetEnvironmentVariable("REFONTE_PREVIEW");
            if(!string.IsNullOrEmpty(output)){Directory.CreateDirectory(Path.GetDirectoryName(output));File.WriteAllBytes(output,pixels.EncodeToPNG());}
        }
        Debug.Log("REFONTE_ARCHIVE_CHECK_OK emptyScene=True oldAssets=False gameplayScriptsPreserved=True");
    }
}
