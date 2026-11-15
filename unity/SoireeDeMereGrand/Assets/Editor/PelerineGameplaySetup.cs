using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class PelerineGameplaySetup
{
    const float PelerineHeight=1.22f;
    const string Folder="Assets/Refonte/PelerineNouvelle/AnimationsFournies/";
    const string Arms="Assets/Refonte/PelerineNouvelle/ArmesFournies/";
    const string CaneSource=Arms+"Canne/Meshy_AI_wooden_cane_3d_20261110_image-to-3d-texture_fbx/Meshy_AI_wooden_cane_3d_20261110_image-to-3d-texture";
    const string HammerSource=Arms+"Marteau/Meshy_AI_wooden_mallet_3d_20261110_image-to-3d-texture_fbx/Meshy_AI_wooden_mallet_3d_20261110_image-to-3d-texture";
    const string HammerEnlarged=Arms+"Marteau/Marteau_Tete_Agrandie.fbx";
    const string WolfFolder="Assets/Refonte/LoupsNouveaux/Flattened/Meshy_AI_Flattened_Wolf_20261111_image-to-3d-texture_fbx/";
    static AnimationClip Clip(string name)
    {
        var path=Folder+name+".fbx";
        var clip=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>()
            .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
        if(!clip || !clip.humanMotion)throw new Exception("Animation Pèlerine indisponible: "+path);
        return clip;
    }

    public static void Build()
    {
        var flattened=AssetDatabase.LoadAssetAtPath<GameObject>(WolfFolder+
            "Meshy_AI_Flattened_Wolf_20261111_image-to-3d-texture.fbx");
        if(!flattened)throw new Exception("Loup aplati fourni introuvable");
        var flattenedMat=MakeFlattenedMaterial();
        foreach(var scenePath in new[]{"Assets/Refonte/Essai_Rubine_Jouable.unity",
                     "Assets/Refonte/Essai_Loups_Jouable.unity"})
        {
            var backup=Path.GetFullPath("../../archives/soiree-de-mere-grand/2026-11-15-avant-pelerine/"+
                Path.GetFileName(scenePath));
            Directory.CreateDirectory(Path.GetDirectoryName(backup));
            if(!File.Exists(backup))File.Copy(scenePath,backup);
            EditorSceneManager.OpenScene(scenePath);
            var wolves=UnityEngine.Object.FindObjectsByType<NewWolfPlayable>(
                FindObjectsInactive.Include,FindObjectsSortMode.None);
            foreach(var wolf in wolves){wolf.FlattenedModel=flattened;wolf.FlattenedMaterial=flattenedMat;
                EditorUtility.SetDirty(wolf);}
            if(scenePath.Contains("Rubine"))
            {
                var boost=UnityEngine.Object.FindFirstObjectByType<NewBoostGameplay>();
                if(!boost || !boost.PelerineVisual)throw new Exception("Pèlerine manque dans la scène Rubine");
                var visual=boost.PelerineVisual.GetComponent<NewPelerineBoostVisual>();
                if(!visual)throw new Exception("Contrôleur Pèlerine manquant");
                visual.Idle=Clip("Standing Idle");
                visual.Looking=Clip("Standing Idle Looking Ver. 2");
                visual.Run=Clip("courir_avec_une_arme");
                visual.Forward=Clip("verrouillage_avancer_avant");
                visual.Back=Clip("verrouillage_marcher en arriere");
                visual.Left=Clip("verrouillage_marcher_à_gauche");
                visual.Right=Clip("verrouillage_marcher_à_droite");
                visual.EquipCane=Clip("Equiper canne");
                visual.DisarmCane=Clip("désarmer canne");
                visual.EquipHammer=Clip("equiper_marteau");
                visual.TripleMelee=Clip("Standing Melee Combo Attack x3");
                visual.GroundSmash=Clip("Standing Melee Run Jump Attack");
                visual.Kick=Clip("Standing Melee Attack Kick Ver. 1");
                visual.TurnLeft=Clip("tourner à gauche");
                visual.TurnRight=Clip("tourner à droite");
                visual.Backflip=Clip("Backflip_si_proche_de_l_enemi_à_moins_d_un_metre");
                visual.CaneSpecial=Clip("Attack_special_lancer_de_canne");
                var motor=boost.Rubine;
                visual.Swim=motor.Swim;
                visual.CaneProjectile=AssetDatabase.LoadAssetAtPath<GameObject>(CaneSource+".fbx");
                visual.CaneMaterial=MakeWeaponMaterial(CaneSource,Arms+"Canne.mat");
                visual.HammerModel=AssetDatabase.LoadAssetAtPath<GameObject>(HammerEnlarged);
                visual.HammerMaterial=MakeWeaponMaterial(HammerSource,Arms+"Marteau.mat");
                if(!visual.CaneProjectile)throw new Exception("Canne fournie introuvable");
                EditorUtility.SetDirty(visual);
            }
            EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
            EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());
            Debug.Log("PELERINE_SCENE_READY "+scenePath+" wolves="+wolves.Length);
        }
        Debug.Log("PELERINE_GAMEPLAY_READY 18 clips, nage, frappes, canne, loup aplati");
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }

    public static void EnlargeExistingScenes()
    {
        foreach(var scenePath in new[]{"Assets/Refonte/Essai_Rubine_Jouable.unity",
                     "Assets/Refonte/Essai_Pelerine_Combat.unity"})
        {
            var backup=Path.GetFullPath("../../archives/soiree-de-mere-grand/2026-11-15-avant-taille-pelerine/"+
                Path.GetFileName(scenePath));
            Directory.CreateDirectory(Path.GetDirectoryName(backup));
            if(!File.Exists(backup))File.Copy(scenePath,backup);
            EditorSceneManager.OpenScene(scenePath);
            var boosts=UnityEngine.Object.FindFirstObjectByType<NewBoostGameplay>();
            var visual=boosts && boosts.PelerineVisual?
                boosts.PelerineVisual.GetComponent<NewPelerineBoostVisual>():null;
            if(!visual || !visual.Skin)throw new Exception("Pèlerine absente: "+scenePath);
            var model=visual.Skin.transform;
            var renderers=model.GetComponentsInChildren<Renderer>(true);
            if(renderers.Length==0)throw new Exception("Pèlerine sans maillage: "+scenePath);
            var bounds=renderers[0].bounds;
            foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
            float before=bounds.size.y;
            if(before<.1f)throw new Exception("Taille Pèlerine invalide: "+before);
            model.localScale*=PelerineHeight/before;
            bounds=renderers[0].bounds;
            foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
            model.position+=new Vector3(visual.transform.position.x-bounds.center.x,
                visual.transform.position.y+.02f-bounds.min.y,
                visual.transform.position.z-bounds.center.z);
            EditorUtility.SetDirty(model);
            EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
            EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());
            Debug.Log("PELERINE_SIZE_READY "+scenePath+" before="+before.ToString("0.000")+
                " after="+bounds.size.y.ToString("0.000"));
        }
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }

    public static void EquipSuppliedWeapons()
    {
        var cane=AssetDatabase.LoadAssetAtPath<GameObject>(CaneSource+".fbx");
        var hammer=AssetDatabase.LoadAssetAtPath<GameObject>(HammerEnlarged);
        if(!cane || !hammer)throw new Exception("Canne ou marteau fourni introuvable");
        var caneMaterial=MakeWeaponMaterial(CaneSource,Arms+"Canne.mat");
        var hammerMaterial=MakeWeaponMaterial(HammerSource,Arms+"Marteau.mat");
        foreach(var scenePath in new[]{"Assets/Refonte/Essai_Rubine_Jouable.unity",
                     "Assets/Refonte/Essai_Pelerine_Combat.unity"})
        {
            var backup=Path.GetFullPath("../../archives/soiree-de-mere-grand/2026-11-15-avant-armes-pelerine/"+
                Path.GetFileName(scenePath));
            Directory.CreateDirectory(Path.GetDirectoryName(backup));
            if(!File.Exists(backup))File.Copy(scenePath,backup);
            EditorSceneManager.OpenScene(scenePath);
            var boosts=UnityEngine.Object.FindFirstObjectByType<NewBoostGameplay>();
            var visual=boosts && boosts.PelerineVisual?
                boosts.PelerineVisual.GetComponent<NewPelerineBoostVisual>():null;
            if(!visual)throw new Exception("Pèlerine absente: "+scenePath);
            visual.CaneProjectile=cane;visual.CaneMaterial=caneMaterial;
            visual.HammerModel=hammer;visual.HammerMaterial=hammerMaterial;
            EditorUtility.SetDirty(visual);
            EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
            EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());
            Debug.Log("PELERINE_ARMS_READY "+scenePath+" cane="+cane.name+" hammer="+hammer.name);
        }
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }

    public static void InstallHammerCombo()
    {
        var hammer=AssetDatabase.LoadAssetAtPath<GameObject>(HammerEnlarged);
        var smash=Clip("Standing Melee Run Jump Attack");
        var pow=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Refonte/PelerineNouvelle/Baston/pow.png");
        var paw=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Refonte/PelerineNouvelle/Baston/paw.png");
        var dust=AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Refonte/PelerineNouvelle/Baston/dust_soft.png");
        var yelp=AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Refonte/PelerineNouvelle/Baston/loup_reaction_provisoire.wav");
        var voice=AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Refonte/PelerineNouvelle/Baston/pelerine_prends_ca_provisoire.wav");
        if(!hammer || !pow || !paw || !dust || !yelp || !voice)throw new Exception("Ressources combo Pèlerine manquantes");
        var material=MakeWeaponMaterial(HammerSource,Arms+"Marteau.mat");
        foreach(var scenePath in new[]{"Assets/Refonte/Essai_Rubine_Jouable.unity",
                     "Assets/Refonte/Essai_Pelerine_Combat.unity"})
        {
            var backup=Path.GetFullPath("../../archives/soiree-de-mere-grand/2026-11-15-avant-combo-pelerine/"+
                Path.GetFileName(scenePath));
            Directory.CreateDirectory(Path.GetDirectoryName(backup));
            if(!File.Exists(backup))File.Copy(scenePath,backup);
            EditorSceneManager.OpenScene(scenePath);
            var boost=UnityEngine.Object.FindFirstObjectByType<NewBoostGameplay>();
            var visual=boost && boost.PelerineVisual?
                boost.PelerineVisual.GetComponent<NewPelerineBoostVisual>():null;
            if(!visual)throw new Exception("Pèlerine manquante: "+scenePath);
            visual.TripleMelee=Clip("Standing Melee Combo Attack x3");
            visual.GroundSmash=smash;
            visual.HammerModel=hammer;visual.HammerMaterial=material;
            var fx=visual.GetComponent<NewPelerineCombatFx>();
            if(!fx)fx=visual.gameObject.AddComponent<NewPelerineCombatFx>();
            fx.Pow=pow;fx.Paw=paw;fx.DustSprite=dust;
            fx.ThirdHitVoice=voice;fx.ViewCamera=boost.Rubine.ViewCamera;
            visual.CombatFx=fx;
            foreach(var wolf in UnityEngine.Object.FindObjectsByType<NewWolfPlayable>(
                FindObjectsInactive.Include,FindObjectsSortMode.None))
            {wolf.PelerineYelp=yelp;EditorUtility.SetDirty(wolf);}
            EditorUtility.SetDirty(fx);EditorUtility.SetDirty(visual);
            EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
            EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());
            Debug.Log("PELERINE_COMBO_SCENE_READY "+scenePath);
        }
        const string wolfScene="Assets/Refonte/Essai_Loups_Jouable.unity";
        var wolfBackup=Path.GetFullPath("../../archives/soiree-de-mere-grand/2026-11-15-avant-combo-pelerine/"+
            Path.GetFileName(wolfScene));
        Directory.CreateDirectory(Path.GetDirectoryName(wolfBackup));
        if(!File.Exists(wolfBackup))File.Copy(wolfScene,wolfBackup);
        EditorSceneManager.OpenScene(wolfScene);
        foreach(var wolf in UnityEngine.Object.FindObjectsByType<NewWolfPlayable>(
            FindObjectsInactive.Include,FindObjectsSortMode.None))
        {wolf.PelerineYelp=yelp;EditorUtility.SetDirty(wolf);}
        EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());
        Debug.Log("PELERINE_WOLF_REACTION_READY "+wolfScene);
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }

    static Material MakeWeaponMaterial(string source,string materialPath)
    {
        var mat=AssetDatabase.LoadAssetAtPath<Material>(materialPath);
        var shader=Shader.Find("MereGrand/PelerineSource");
        if(!shader)throw new Exception("Shader Pèlerine introuvable");
        if(!mat){mat=new Material(shader);AssetDatabase.CreateAsset(mat,materialPath);}
        mat.shader=shader;
        var color=AssetDatabase.LoadAssetAtPath<Texture2D>(source+".png");
        var normal=AssetDatabase.LoadAssetAtPath<Texture2D>(source+"_normal.png");
        var metallic=AssetDatabase.LoadAssetAtPath<Texture2D>(source+"_metallic.png");
        var roughness=AssetDatabase.LoadAssetAtPath<Texture2D>(source+"_roughness.png");
        if(!color || !normal || !metallic || !roughness)
            throw new Exception("Textures fournies manquantes: "+source);
        mat.SetTexture("_MainTex",color);mat.SetTexture("_BumpMap",normal);
        mat.SetTexture("_MetallicMap",metallic);mat.SetTexture("_RoughnessMap",roughness);
        mat.SetColor("_Color",Color.white);EditorUtility.SetDirty(mat);
        return mat;
    }

    static Material MakeFlattenedMaterial()
    {
        var path="Assets/Refonte/LoupsNouveaux/Flattened/Loup_Aplatit_Original.mat";
        var mat=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(!mat){mat=new Material(Shader.Find("Standard"));AssetDatabase.CreateAsset(mat,path);}
        var prefix=WolfFolder+"Meshy_AI_Flattened_Wolf_20261111_image-to-3d-texture";
        foreach(var file in new[]{prefix+".png",prefix+"_normal.png"})
        {
            var importer=AssetImporter.GetAtPath(file) as TextureImporter;
            if(!importer)throw new Exception("Texture loup manquante: "+file);
            importer.maxTextureSize=4096;
            importer.textureCompression=TextureImporterCompression.Uncompressed;
            importer.crunchedCompression=false;
            if(file.EndsWith("_normal.png"))importer.textureType=TextureImporterType.NormalMap;
            importer.SaveAndReimport();
        }
        mat.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(prefix+".png");
        mat.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>(prefix+"_normal.png"));
        mat.EnableKeyword("_NORMALMAP");EditorUtility.SetDirty(mat);
        return mat;
    }
}
