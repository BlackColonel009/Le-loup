using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

public static class NewWolfPlayableReview
{
    const string Root="Assets/Refonte/LoupsNouveaux/";
    public const string Scene="Assets/Refonte/Essai_Loups_Jouable.unity";
    static string ModelPath(string folder)
        => folder=="Malefique"?Root+"Mutant/Mutant_Walking_Source.fbx":Root+folder+"/"+folder+"_JawRig.fbx";
    static void PreserveNativeTextures(string folder)
    {
        foreach(var file in Directory.GetFiles(Root+folder,"*.png",SearchOption.TopDirectoryOnly))
        {
            var path=file.Replace('\\','/');
            var importer=AssetImporter.GetAtPath(path) as TextureImporter;
            if(importer==null)throw new Exception("Wolf texture importer missing: "+path);
            bool normal=path.EndsWith("_normal.png",StringComparison.OrdinalIgnoreCase);
            bool data=normal || path.EndsWith("_roughness.png",StringComparison.OrdinalIgnoreCase)
                || path.EndsWith("_metallic.png",StringComparison.OrdinalIgnoreCase);
            bool changed=importer.maxTextureSize!=4096 ||
                importer.textureCompression!=TextureImporterCompression.Uncompressed ||
                importer.crunchedCompression ||
                importer.textureType!=(normal?TextureImporterType.NormalMap:TextureImporterType.Default) ||
                importer.sRGBTexture==data;
            if(!changed)continue;
            importer.maxTextureSize=4096;
            importer.textureCompression=TextureImporterCompression.Uncompressed;
            importer.crunchedCompression=false;
            importer.textureType=normal?TextureImporterType.NormalMap:TextureImporterType.Default;
            importer.sRGBTexture=!data;
            importer.SaveAndReimport();
        }
    }
    static Material Material(string folder,string color,string normal,string roughness)
    {
        string path=Root+folder+"/Loup.mat";
        var mat=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(!mat){mat=new Material(Shader.Find("MereGrand/PelerineReference"));AssetDatabase.CreateAsset(mat,path);}
        mat.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(Root+folder+"/"+color);
        mat.SetTexture("_BumpMap",normal==null?null:AssetDatabase.LoadAssetAtPath<Texture2D>(Root+folder+"/"+normal));
        mat.SetTexture("_MetallicRoughness",roughness==null?null:AssetDatabase.LoadAssetAtPath<Texture2D>(Root+folder+"/"+roughness));
        mat.SetColor("_Color",Color.white);mat.SetFloat("_MetallicFactor",0);
        mat.SetFloat("_RoughnessFactor",1);mat.SetFloat("_NormalScale",1);
        EditorUtility.SetDirty(mat);return mat;
    }
    static void ConfigureImporter(string path)
    {
        var importer=(ModelImporter)AssetImporter.GetAtPath(path);
        if(importer==null)throw new Exception("Wolf FBX importer missing: "+path);
        importer.animationType=ModelImporterAnimationType.Generic;
        importer.importAnimation=true;
        importer.materialImportMode=ModelImporterMaterialImportMode.None;
        importer.isReadable=false;
        importer.SaveAndReimport();
    }
    static GameObject AddModel(Transform parent,string folder,Material material,float targetHeight)
    {
        string path=ModelPath(folder);
        ConfigureImporter(path);
        var asset=AssetDatabase.LoadAssetAtPath<GameObject>(path);
        if(!asset)throw new Exception("Wolf FBX missing: "+path);
        var obj=UnityEngine.Object.Instantiate(asset,parent);
        obj.name="Loup "+folder+" · modèle fourni";
        obj.transform.localPosition=Vector3.zero;obj.transform.localRotation=Quaternion.identity;
        var renders=obj.GetComponentsInChildren<SkinnedMeshRenderer>(true);
        if(renders.Length==0)throw new Exception("Wolf skinned mesh missing: "+folder);
        foreach(var render in renders)render.sharedMaterial=material;
        Bounds b=renders[0].bounds;foreach(var r in renders.Skip(1))b.Encapsulate(r.bounds);
        if(b.size.y<.0001f)throw new Exception("Wolf import height invalid: "+folder);
        float factor=targetHeight/b.size.y;
        obj.transform.localScale*=factor;
        b=renders[0].bounds;foreach(var r in renders.Skip(1))b.Encapsulate(r.bounds);
        obj.transform.position+=Vector3.up*(-b.min.y+.012f);
        Debug.Log("WOLF_MODEL "+folder+" height="+b.size.y+" scale="+obj.transform.localScale+" bones="+renders[0].bones.Length);
        return obj;
    }
    static AnimationClip Walking(string folder)
    {
        var clips=AssetDatabase.LoadAllAssetsAtPath(ModelPath(folder)).OfType<AnimationClip>()
            .Where(c=>!c.name.StartsWith("__preview__")).ToArray();
        if(clips.Length==0)throw new Exception("Walking clip missing: "+folder);
        Debug.Log("WOLF_CLIP "+folder+" "+string.Join(",",clips.Select(c=>c.name+":"+c.length.ToString("0.00"))));
        return folder=="Malefique"?clips.First(c=>c.name.Contains("mixamo")):clips[0];
    }
    static AnimationClip MutantClip(string file)
    {
        var path=file.EndsWith("_InPlace.fbx",StringComparison.Ordinal)?
            "Assets/Resources/MutantInPlace/"+file:Root+"Mutant/"+file;
        ConfigureImporter(path);
        var clips=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>()
            .Where(c=>!c.name.StartsWith("__preview__")).ToArray();
        Debug.Log("MUTANT_CLIPS "+file+" "+string.Join(",",clips.Select(c=>c.name+":"+c.length.ToString("0.00"))));
        if(clips.Length==0)throw new Exception("Mutant animation missing: "+file);
        return clips[0];
    }
    static AnimationClip BiteReaction()
    {
        const string path="Assets/Refonte/LoupsNouveaux/Rubine_Recul_Sans_Translation.anim";
        var ready=AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
        if(ready)return ready;
        var source=AssetDatabase.LoadAllAssetsAtPath("Assets/Refonte/RubineNouvelle/Knock_Down_1.fbx")
            .OfType<AnimationClip>().First(c=>!c.name.StartsWith("__preview__"));
        var clip=new AnimationClip{name="Rubine_Recul_Sans_Translation",frameRate=source.frameRate};
        int copied=0;
        foreach(var binding in AnimationUtility.GetCurveBindings(source))
        {
            if(binding.propertyName.StartsWith("RootT.",StringComparison.Ordinal))continue;
            AnimationUtility.SetEditorCurve(clip,binding,AnimationUtility.GetEditorCurve(source,binding));
            copied++;
        }
        AssetDatabase.CreateAsset(clip,path);
        Debug.Log("WOLF_BITE_REACTION_CURVES copied="+copied+" root_translation=removed");
        return clip;
    }
    static AnimationClip CrouchWithoutTravel()
    {
        const string path="Assets/Refonte/LoupsNouveaux/Rubine_Accroupie_Sans_Translation.anim";
        var ready=AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
        if(ready)return ready;
        var source=AssetDatabase.LoadAllAssetsAtPath("Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx")
            .OfType<AnimationClip>().First(c=>c.name=="dig");
        var clip=new AnimationClip{name="Rubine_Accroupie_Sans_Translation",frameRate=source.frameRate};
        int copied=0;
        foreach(var binding in AnimationUtility.GetCurveBindings(source))
        {
            if(binding.propertyName.StartsWith("RootT.",StringComparison.Ordinal))continue;
            AnimationUtility.SetEditorCurve(clip,binding,AnimationUtility.GetEditorCurve(source,binding));
            copied++;
        }
        AssetDatabase.CreateAsset(clip,path);
        Debug.Log("WOLF_CROUCH_CURVES copied="+copied+" root_translation=removed");
        return clip;
    }
    static NewBoostPickup Pickup(string title,NewBoostKind kind,string prefabPath,string materialPath,Vector3 position)
    {
        var root=new GameObject("Boost fourni · "+title);root.transform.position=position;
        var pickup=root.AddComponent<NewBoostPickup>();pickup.Kind=kind;pickup.Radius=1.0f;
        var source=AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath);
        if(source)
        {
            var pivot=new GameObject("Rotation de l'artéfact").transform;
            pivot.SetParent(root.transform,false);
            var model=UnityEngine.Object.Instantiate(source,pivot);
            model.name=title;model.transform.localPosition=Vector3.zero;
            model.transform.localRotation=Quaternion.Euler(-90f,0,0);
            var renders=model.GetComponentsInChildren<Renderer>();
            var material=AssetDatabase.LoadAssetAtPath<Material>(materialPath);
            foreach(var render in renders)if(material)render.sharedMaterial=material;
            if(renders.Length>0)
            {
                var b=renders[0].bounds;foreach(var r in renders.Skip(1))b.Encapsulate(r.bounds);
                float extent=Mathf.Max(b.size.x,b.size.y,b.size.z);
                if(extent>.001f)model.transform.localScale*=.7f/extent;
                b=renders[0].bounds;foreach(var r in renders.Skip(1))b.Encapsulate(r.bounds);
                model.transform.position+=new Vector3(position.x-b.center.x,.08f-b.min.y,position.z-b.center.z);
            }
            NewBoostVisualBuilder.Attach(root.transform,pivot,kind);
        }
        return pickup;
    }
    [MenuItem("Mère-grand/Jouer/Essai Loups")]
    public static void Build()
    {
        if(!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        AssetDatabase.Refresh();
        foreach(var folder in new[]{"Gris","AlphaNoir","Malefique","Mutant"})PreserveNativeTextures(folder);
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var ground=GameObject.CreatePrimitive(PrimitiveType.Plane);ground.name="Sol technique · essai loups";
        ground.transform.localScale=Vector3.one*2.5f;
        var groundMat=AssetDatabase.LoadAssetAtPath<Material>("Assets/Refonte/Ground.mat")
            ??AssetDatabase.LoadAssetAtPath<Material>("Assets/QualityReview/RubineLocomotion/Ground.mat");
        if(groundMat)ground.GetComponent<Renderer>().sharedMaterial=groundMat;
        var sun=new GameObject("Éclairage d'essai").AddComponent<Light>();sun.type=LightType.Directional;
        sun.transform.rotation=Quaternion.Euler(46,-32,0);sun.intensity=1.25f;
        var camera=new GameObject("Caméra loup",typeof(Camera),typeof(AudioListener)).GetComponent<Camera>();
        camera.transform.position=new Vector3(0,3.2f,-5.2f);
        camera.transform.LookAt(Vector3.up*.6f);camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=new Color(.09f,.08f,.12f);
        var match=new GameObject("Partie · état partagé des boosts",typeof(NewWolfMatchSession));
        var wolf=new GameObject("Loup jouable",typeof(CharacterController),typeof(NewWolfPlayable));
        var controller=wolf.GetComponent<CharacterController>();controller.height=1.25f;controller.center=Vector3.up*.62f;controller.radius=.37f;
        var logic=wolf.GetComponent<NewWolfPlayable>();logic.ViewCamera=camera;
        var hudDocument=wolf.AddComponent<UIDocument>();
        hudDocument.panelSettings=AssetDatabase.LoadAssetAtPath<PanelSettings>("Assets/HomeUI/HomePanel.asset");
        if(!hudDocument.panelSettings)throw new Exception("HUD panel settings missing");
        var hud=wolf.AddComponent<NewCharacterHud>();hud.Wolf=logic;
        logic.Match=match.GetComponent<NewWolfMatchSession>();
        var grey=ModelPath("Gris");var black=ModelPath("AlphaNoir");var mal=ModelPath("Malefique");
        string gr=Path.GetFileNameWithoutExtension(Directory.GetFiles(Root+"Gris","*All_animation.png").Single());
        string bl=Path.GetFileNameWithoutExtension(Directory.GetFiles(Root+"AlphaNoir","*All_animation.png").Single());
        logic.Grey=AddModel(wolf.transform,"Gris",Material("Gris",gr+".png",gr+"_normal.png",gr+"_roughness.png"),1.1f);
        logic.Alpha=AddModel(wolf.transform,"AlphaNoir",Material("AlphaNoir",bl+".png",bl+"_normal.png",bl+"_roughness.png"),1.4f);
        logic.Malefic=AddModel(wolf.transform,"Malefique",Material("Mutant","Mutant_Basecolor.png","Mutant_Normal.png",null),1.8f);
        logic.GreyWalk=Walking("Gris");logic.AlphaWalk=Walking("AlphaNoir");
        logic.MaleficWalk=MutantClip("Mutant_Walking_InPlace.fbx");
        logic.MaleficRun=MutantClip("Mutant_Run_InPlace.fbx");
        var mutant=logic.Malefic.AddComponent<NewMutantAnimation>();mutant.Owner=logic;
        mutant.Walk=logic.MaleficWalk;mutant.Run=logic.MaleficRun;
        mutant.Swim=AssetDatabase.LoadAllAssetsAtPath(ModelPath("Malefique")).OfType<AnimationClip>()
            .First(c=>c.name.Contains("swim"));
        mutant.Roar=MutantClip("Mutant_Roaring_Animation.fbx");
        mutant.Flex=MutantClip("Mutant_Flexing_Muscles_Animation.fbx");
        mutant.DieClip=MutantClip("Mutant_Dying_Animation.fbx");
        mutant.Punch=MutantClip("Mutant_Punch_Animation.fbx");
        mutant.Swipe=MutantClip("Mutant_Swiping_Animation.fbx");
        mutant.JumpAttack=MutantClip("Jump_Attack_Animation.fbx");
        logic.MutantAnimation=mutant;
        var rubineSource=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Refonte/RubineTripo/Rubine_Sans_Cape.fbx");
        if(!rubineSource)throw new Exception("Rubine without cape missing");
        var victim=new GameObject("Rubine · cible d'essai");victim.transform.position=new Vector3(0,0,3);
        var victimCollider=victim.AddComponent<CapsuleCollider>();
        victimCollider.center=new Vector3(0,.62f,0);victimCollider.height=1.24f;victimCollider.radius=.27f;
        var rubine=UnityEngine.Object.Instantiate(rubineSource,victim.transform);
        rubine.transform.localPosition=Vector3.zero;rubine.transform.localRotation=Quaternion.identity;
        var rubineMat=AssetDatabase.LoadAssetAtPath<Material>("Assets/Refonte/RubineTripo/Rubine.mat");
        var rr=rubine.GetComponentsInChildren<SkinnedMeshRenderer>();
        if(rr.Length==0)throw new Exception("Rubine mesh missing");
        foreach(var render in rr)render.sharedMaterial=rubineMat;
        var rb=rr[0].bounds;foreach(var render in rr.Skip(1))rb.Encapsulate(render.bounds);
        rubine.transform.localScale*=1.25f/rb.size.y;
        rb=rr[0].bounds;foreach(var render in rr.Skip(1))rb.Encapsulate(render.bounds);
        rubine.transform.position+=Vector3.up*(-rb.min.y+.015f);
        logic.Target=victim.AddComponent<NewWolfTarget>();
        logic.Target.Skin=rubine.GetComponentInChildren<Animator>();
        logic.Target.Idle=AssetDatabase.LoadAllAssetsAtPath("Assets/Refonte/RubineNouvelle/Rubine_Repos_Neutre.fbx")
            .OfType<AnimationClip>().First(c=>!c.name.StartsWith("__preview__"));
        logic.Target.Impact=AssetDatabase.LoadAllAssetsAtPath("Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx")
            .OfType<AnimationClip>().First(c=>c.name=="defeat_03");
        logic.Target.Crouch=CrouchWithoutTravel();
        logic.Target.Hit=AssetDatabase.LoadAssetAtPath<AnimationClip>("Assets/Resources/RubineMoves/Rubine_Recul_Contact.anim");
        if(!logic.Target.Hit)throw new Exception("Rubine contact clip missing; generate continuity clips first");
        logic.Pickups=new[]{
            Pickup("Pierre Alpha",NewBoostKind.AlphaStone,"Assets/Refonte/Boost/LOD/PierreAlpha_Ramassage.fbx","Assets/Refonte/Boost/PierreAlpha.mat",new Vector3(-3.5f,0,1.2f)),
            Pickup("Cœur Alpha",NewBoostKind.AlphaHeart,"Assets/Refonte/Boost/LOD/CoeurAlpha_Ramassage.fbx","Assets/Refonte/Boost/CoeurAlpha.mat",new Vector3(3.5f,0,1.2f)),
            Pickup("Malédiction de l’Alpha",NewBoostKind.CursedArm,"Assets/Refonte/Boost/LOD/BrasMaudit_Ramassage.fbx","Assets/Refonte/Boost/BrasMaudit.mat",new Vector3(0,0,-4f))};
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),Scene);
        AssetDatabase.SaveAssets();
        Debug.Log("WOLF_PLAYABLE_SCENE_OK "+Scene);
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
}
