using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

public static class PelerineCombatSceneSetup
{
    public const string ScenePath="Assets/Refonte/Essai_Pelerine_Combat.unity";
    public static void Build()
    {
        EditorSceneManager.OpenScene("Assets/Refonte/Essai_Loups_Jouable.unity");
        var source=UnityEngine.Object.FindFirstObjectByType<NewWolfPlayable>();
        if(!source)throw new Exception("Loup source introuvable");
        var prefabPath="Assets/Refonte/LoupsNouveaux/Loup_Cible_Pelerine.prefab";
        var prefab=PrefabUtility.SaveAsPrefabAsset(source.gameObject,prefabPath);
        if(!prefab)throw new Exception("Préfabriqué de loup impossible à créer");
        EditorSceneManager.OpenScene("Assets/Refonte/Essai_Rubine_Jouable.unity");
        var old=GameObject.Find("Loup cible · essai Pèlerine");
        if(old)UnityEngine.Object.DestroyImmediate(old);
        var wolf=(GameObject)PrefabUtility.InstantiatePrefab(prefab);
        wolf.name="Loup cible · essai Pèlerine";
        wolf.transform.position=new Vector3(0,0,3.1f);
        wolf.transform.rotation=Quaternion.Euler(0,180,0);
        var logic=wolf.GetComponent<NewWolfPlayable>();
        logic.enabled=false;logic.Target=null;logic.ViewCamera=null;logic.Pickups=null;
        var hud=wolf.GetComponent<NewCharacterHud>();if(hud)UnityEngine.Object.DestroyImmediate(hud);
        var document=wolf.GetComponent<UIDocument>();if(document)UnityEngine.Object.DestroyImmediate(document);
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),ScenePath);
        Debug.Log("PELERINE_COMBAT_SCENE_READY "+ScenePath);
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }

    public static void EnablePracticeWolf()
    {
        var backup=Path.GetFullPath("../../archives/soiree-de-mere-grand/2026-11-15-avant-loup-mobile/"+
            Path.GetFileName(ScenePath));
        Directory.CreateDirectory(Path.GetDirectoryName(backup));
        if(!File.Exists(backup))File.Copy(ScenePath,backup);
        EditorSceneManager.OpenScene(ScenePath);
        var wolf=GameObject.Find("Loup cible · essai Pèlerine");
        if(!wolf)throw new Exception("Loup cible absent");
        var logic=wolf.GetComponent<NewWolfPlayable>();
        logic.PracticeAI=true;logic.Target=null;logic.ViewCamera=null;logic.Pickups=null;
        logic.enabled=true;
        if(!wolf.GetComponent<NewPracticeWolfPatrol>())wolf.AddComponent<NewPracticeWolfPatrol>();
        EditorUtility.SetDirty(logic);
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());
        Debug.Log("PELERINE_PRACTICE_WOLF_READY patrol=1.7m actor="+wolf.name);
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
}
