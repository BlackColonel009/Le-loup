using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class RubineFruitSceneSetup
{
    const string ScenePath="Assets/Refonte/Essai_Rubine_Jouable.unity";

    public static void Build()
    {
        EditorSceneManager.OpenScene(ScenePath);
        var parent=GameObject.Find("Fruits fournis · essai de cueillette");
        if(parent)UnityEngine.Object.DestroyImmediate(parent);
        parent=new GameObject("Fruits fournis · essai de cueillette");
        Place(parent.transform,"Assets/Simple Foods/Prefabs/AppleRed.prefab","Pomme rouge",2,
            new Vector3(-1.2f,.04f,1.65f));
        Place(parent.transform,"Assets/Simple Foods/Prefabs/AppleGreen.prefab","Pomme verte",1,
            new Vector3(.9f,.04f,2.05f));
        Place(parent.transform,"Assets/ithappy/Food_Free/Prefabs/Avocado_001.prefab","Avocat",1,
            new Vector3(1.7f,.04f,2.7f));
        Place(parent.transform,"Assets/ithappy/Food_Free/Prefabs/Watermelon_001.prefab","Pastèque",2,
            new Vector3(-2.0f,.04f,2.8f));
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());
        Debug.Log("RUBINE_FRUITS_READY 4 modèles d'origine · 2 gains à 1 cœur et 2 gains à ½ cœur");
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }

    public static void Verify()
    {
        EditorSceneManager.OpenScene(ScenePath);
        var fruits=UnityEngine.Object.FindObjectsByType<RubinePickupFruit>(FindObjectsSortMode.None);
        if(fruits.Length<4)throw new Exception("Les quatre fruits ne sont pas dans la scène");
        foreach(var fruit in fruits)
            if(fruit.GetComponentsInChildren<Renderer>().Length==0 || fruit.HealHalfHearts<1 || fruit.HealHalfHearts>2)
                throw new Exception("Fruit invalide: "+fruit.name);
        var healthObject=new GameObject("Essai des cœurs");
        var health=healthObject.AddComponent<RubineHealth>();
        if(health.Hearts!=3 || !health.Eat(2) || health.Hearts!=4 ||
           !health.Eat(2) || !health.Eat(2) || health.Hearts!=6 || health.Eat(1))
            throw new Exception("Limite des six cœurs incorrecte");
        UnityEngine.Object.DestroyImmediate(healthObject);
        var camera=UnityEngine.Object.FindFirstObjectByType<Camera>();
        if(!camera)throw new Exception("Caméra de la scène manquante");
        var target=new RenderTexture(720,1280,24);
        var image=new Texture2D(720,1280,TextureFormat.RGB24,false);
        var previous=RenderTexture.active;
        camera.targetTexture=target;camera.Render();RenderTexture.active=target;
        image.ReadPixels(new Rect(0,0,720,1280),0,0);image.Apply();
        var output=Path.GetFullPath("../../docs/design/soiree-de-mere-grand/fruits-unity-apercu-portrait.png");
        Directory.CreateDirectory(Path.GetDirectoryName(output));
        File.WriteAllBytes(output,image.EncodeToPNG());
        camera.targetTexture=null;RenderTexture.active=previous;
        UnityEngine.Object.DestroyImmediate(image);UnityEngine.Object.DestroyImmediate(target);
        Debug.Log("RUBINE_FRUITS_VERIFIED "+fruits.Length+" scene="+ScenePath+" image="+output);
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }

    public static void VerifyPlay()
    {
        EditorSceneManager.OpenScene(ScenePath);
        SessionState.SetBool("RubineFruitPlayReview",true);
        EditorApplication.update+=CheckPlay;
        EditorApplication.isPlaying=true;
    }

    [InitializeOnLoadMethod] static void ResumePlayReview()
    {
        if(SessionState.GetBool("RubineFruitPlayReview",false))EditorApplication.update+=CheckPlay;
    }

    static void CheckPlay()
    {
        if(!SessionState.GetBool("RubineFruitPlayReview",false) || !EditorApplication.isPlaying ||
           EditorApplication.isCompiling || Time.frameCount<5)return;
        SessionState.SetBool("RubineFruitPlayReview",false);
        EditorApplication.update-=CheckPlay;
        var motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
        var bag=motor?motor.GetComponent<RubineFruitBag>():null;
        var collector=motor?motor.GetComponent<RubinePickupCollector>():null;
        if(!motor || !bag || !collector || !motor.GetComponent<RubineHealth>())
            throw new Exception("Sacoche, vie ou collecteur manquant en Play Mode");
        bag.Toggle();
        if(!bag.Open || !motor.MenuOpen)throw new Exception("Ouverture de la sacoche échouée");
        bag.Toggle();
        if(bag.Open || motor.MenuOpen)throw new Exception("Fermeture de la sacoche échouée");
        Debug.Log("RUBINE_FRUIT_PLAY_VERIFIED sacoche et déplacement bloqué pendant le menu");
        EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }

    static void Place(Transform parent,string path,string label,int halfHearts,Vector3 point)
    {
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(path);
        if(!prefab)throw new Exception("Fruit introuvable: "+path);
        var instance=(GameObject)PrefabUtility.InstantiatePrefab(prefab);
        instance.name=label+" · modèle fourni";
        instance.transform.SetParent(parent);
        instance.transform.position=point;
        var renderers=instance.GetComponentsInChildren<Renderer>();
        if(renderers.Length==0)throw new Exception("Fruit sans maillage: "+path);
        var bounds=renderers[0].bounds;
        foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
        instance.transform.localScale*=.19f/Mathf.Max(.01f,bounds.size.y);
        bounds=renderers[0].bounds;
        foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
        instance.transform.position+=Vector3.up*(point.y-bounds.min.y);
        var fruit=instance.GetComponent<RubinePickupFruit>();
        if(!fruit)fruit=instance.AddComponent<RubinePickupFruit>();
        fruit.FruitName=label;fruit.HealHalfHearts=halfHearts;
        if(label=="Pastèque")fruit.Icon=AssetDatabase.LoadAssetAtPath<Sprite>(
            "Assets/ithappy/Food_Free/Icons/watermelon_001.png");
        EditorUtility.SetDirty(instance);
    }
}
