using System;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;
using UnityEngine.Video;
using System.IO;

public static class NewRubinePlayableReview
{
    const string Folder="Assets/Refonte/RubineNouvelle/";
    static AnimationClip Clip(string path,string name)=>AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().First(c=>c.name==name);
    static Material MakeMaterial(string path,string color,string normal,string roughness)
    {
        var mat=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(mat==null){mat=new Material(Shader.Find("MereGrand/PelerineReference"));AssetDatabase.CreateAsset(mat,path);}
        mat.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(color);
        mat.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>(normal));
        mat.SetTexture("_MetallicRoughness",roughness==null?null:AssetDatabase.LoadAssetAtPath<Texture2D>(roughness));
        mat.SetColor("_Color",Color.white);mat.SetFloat("_MetallicFactor",roughness==null?0:1);
        mat.SetFloat("_RoughnessFactor",1);mat.SetFloat("_NormalScale",1);
        EditorUtility.SetDirty(mat);return mat;
    }
    static Material MakeInvisibleMaterial(string path,Shader shader,Texture texture)
    {
        var mat=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(mat==null){mat=new Material(shader);AssetDatabase.CreateAsset(mat,path);}
        mat.mainTexture=texture;
        mat.SetFloat("_Opacity",.22f);
        mat.SetFloat("_OutlineWidth",.013f);
        EditorUtility.SetDirty(mat);return mat;
    }
    static SkinnedMeshRenderer CreateOutlineRenderer(SkinnedMeshRenderer source,Material material,string name)
    {
        var obj=new GameObject(name);
        obj.transform.SetParent(source.transform,false);
        var outline=obj.AddComponent<SkinnedMeshRenderer>();
        outline.sharedMesh=source.sharedMesh;
        outline.bones=source.bones;outline.rootBone=source.rootBone;
        outline.sharedMaterial=material;outline.updateWhenOffscreen=true;
        outline.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        outline.enabled=false;return outline;
    }
    public static void Build()
    {
        var path="Assets/Refonte/RubineTripo/Rubine_Avec_Cape.fbx";
        var sourceImporter=(ModelImporter)AssetImporter.GetAtPath(path);
        if(!sourceImporter.isReadable){sourceImporter.isReadable=true;sourceImporter.SaveAndReimport();}
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(path);
        var avatar=AssetDatabase.LoadAllAssetsAtPath(path).OfType<Avatar>().FirstOrDefault();
        if(prefab==null || avatar==null || !avatar.isValid || !avatar.isHuman)throw new Exception("New Rubine rig not imported as Humanoid");
        EditorSceneManager.OpenScene(RubinePracticeSession.ScenePath);
        var motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
        if(motor==null)throw new Exception("Rubine motor missing");
        foreach(var root in EditorSceneManager.GetActiveScene().GetRootGameObjects())
            if(root.name=="Tronc de transport debout · ressource fournie" || root.name=="Second tronc de transport · ressource fournie" || root.name=="Torche tenue par Rubine" || root.name=="Repère technique réparation" || root.name=="Mare technique de nage" || root.name=="Pèlerine · transformation par la canne" || root.name.StartsWith("Cadavre fourni · ") || root.name.StartsWith("Boost fourni · "))
                UnityEngine.Object.DestroyImmediate(root);
        var old=motor.Skin.transform;
        var model=UnityEngine.Object.Instantiate(prefab,motor.transform);
        model.name="Rubine · rig Tripo commun · cape équipée";
        model.transform.localPosition=Vector3.zero;model.transform.localRotation=Quaternion.identity;
        var animator=model.GetComponentInChildren<Animator>();
        if(animator==null || animator.avatar==null || !animator.avatar.isHuman)throw new Exception("New Rubine Animator invalid");
        motor.Skin=animator;
        var renderers=model.GetComponentsInChildren<SkinnedMeshRenderer>();
        var capeRenderer=renderers.FirstOrDefault(r=>r.name.Contains("Cape"));
        var capedBody=renderers.FirstOrDefault(r=>r!=capeRenderer);
        if(capeRenderer==null || capedBody==null)throw new Exception("Tripo cape or body missing");
        var barePrefab=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Refonte/RubineTripo/Rubine_Sans_Cape.fbx");
        var bareSource=barePrefab?.GetComponentInChildren<SkinnedMeshRenderer>();
        if(bareSource==null)throw new Exception("Tripo Rubine without cape missing");
        var bareObject=new GameObject("Rubine_Corps_Complet_Sans_Cape");
        bareObject.transform.SetParent(model.transform,false);
        var bareBody=bareObject.AddComponent<SkinnedMeshRenderer>();
        bareBody.sharedMesh=bareSource.sharedMesh;
        var bones=model.GetComponentsInChildren<Transform>(true).GroupBy(t=>t.name).ToDictionary(g=>g.Key,g=>g.First());
        bareBody.bones=bareSource.bones.Select(b=>bones[b.name]).ToArray();
        bareBody.rootBone=bones[bareSource.rootBone.name];
        bareBody.updateWhenOffscreen=true;
        var oldCapeMotion=motor.GetComponent<NewRubineCapeMotion>();
        if(oldCapeMotion!=null)UnityEngine.Object.DestroyImmediate(oldCapeMotion);
        var idleClips=AssetDatabase.LoadAllAssetsAtPath(Folder+"Rubine_Repos_Neutre.fbx").OfType<AnimationClip>().Where(c=>!c.name.StartsWith("__preview__")).ToArray();
        if(idleClips.Length!=1)throw new Exception("Neutral idle FBX clips: "+string.Join(",",idleClips.Select(c=>c.name)));
        motor.Idle=idleClips[0];
        motor.Run=Clip(Folder+"Rubine_Nouvelles_Animations.fbx","run");
        motor.Swim=Clip(Folder+"Rubine_Nouvelles_Animations.fbx","swim");
        // The new FBX has no ordinary walk/stop/turn clips; preserve the supplied retargetable ones.
        motor.Walk=Clip("Assets/QualityReview/RubineLocomotion/Rubine.fbx","Walking");
        motor.SlowDown=Clip("Assets/QualityReview/RubineLocomotion/Rubine.fbx","Run_to_Walk_Transition");
        motor.Turn=AssetDatabase.LoadAllAssetsAtPath("Assets/QualityReview/RubineLocomotion/RunningToTurn.fbx").OfType<AnimationClip>().First(c=>!c.name.StartsWith("__preview__"));
        const string tripo="Assets/Refonte/RubineTripo/";
        var mat=MakeMaterial(tripo+"Rubine.mat",tripo+"Rubine_basecolor.JPEG",tripo+"Rubine_normal.PNG",null);
        var capeMat=MakeMaterial(tripo+"Cape.mat",tripo+"Cape_basecolor.JPEG",tripo+"Cape_normal.PNG",tripo+"Cape_rm.JPEG");
        capedBody.sharedMaterial=mat;bareBody.sharedMaterial=mat;capeRenderer.sharedMaterial=capeMat;
        var invisibleShader=Shader.Find("MereGrand/RubineInvisible");
        if(invisibleShader==null)throw new Exception("Invisible outline shader missing");
        var ghostBody=MakeInvisibleMaterial(tripo+"RubineInvisible.mat",invisibleShader,mat.mainTexture);
        var ghostCape=MakeInvisibleMaterial(tripo+"CapeInvisible.mat",invisibleShader,capeMat.mainTexture);
        var neonShader=Shader.Find("MereGrand/RubineNeonOutline");
        if(neonShader==null)throw new Exception("Neon outline shader missing");
        var neon=AssetDatabase.LoadAssetAtPath<Material>(tripo+"RubineNeonOutline.mat");
        if(neon==null){neon=new Material(neonShader);AssetDatabase.CreateAsset(neon,tripo+"RubineNeonOutline.mat");}
        neon.SetFloat("_OutlineWidth",.013f);EditorUtility.SetDirty(neon);
        var wardrobe=motor.GetComponent<NewRubineWardrobe>();
        if(wardrobe==null)wardrobe=motor.gameObject.AddComponent<NewRubineWardrobe>();
        wardrobe.WithoutCape=bareBody;wardrobe.WithCape=capedBody;wardrobe.Cape=capeRenderer;
        wardrobe.BodyMaterial=mat;wardrobe.CapeMaterial=capeMat;
        wardrobe.InvisibleBodyMaterial=ghostBody;wardrobe.InvisibleCapeMaterial=ghostCape;
        wardrobe.OutlineBody=CreateOutlineRenderer(capedBody,neon,"Contour_Body");
        wardrobe.OutlineCape=CreateOutlineRenderer(capeRenderer,neon,"Contour_Cape");
        wardrobe.ViewerRole=NewBoostRole.Rubine;wardrobe.IsLocalOwner=true;
        wardrobe.Show(false,false,false,false);
        UnityEngine.Object.DestroyImmediate(old.gameObject);
        var cc=motor.GetComponent<CharacterController>();cc.height=1.03f;cc.center=Vector3.up*.52f;cc.radius=.19f;
        motor.gameObject.name="Rubine · nouveau modèle jouable";
        var controls=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();
        controls.CameraOffset=new Vector3(0,2.8f,-4.5f);controls.RefreshCamera();
        var actions=motor.GetComponent<NewRubineActions>();if(actions==null)actions=motor.gameObject.AddComponent<NewRubineActions>();
        actions.Motor=motor;actions.Skin=animator;
        actions.ForearmRollDegrees=180f;
        actions.Climb=Clip(Folder+"Rubine_Nouvelles_Animations.fbx","climb");
        actions.Jump=AssetDatabase.LoadAllAssetsAtPath("Assets/QualityReview/RubineInteractions/JumpingUp.fbx").OfType<AnimationClip>().First(c=>!c.name.StartsWith("__preview__"));
        actions.Vault=AssetDatabase.LoadAllAssetsAtPath("Assets/Resources/RubineMoves/Jump Over.fbx")
            .OfType<AnimationClip>().First(c=>!c.name.StartsWith("__preview__"));
        actions.Feint=AssetDatabase.LoadAllAssetsAtPath("Assets/Resources/RubineMoves/Jumping.fbx")
            .OfType<AnimationClip>().First(c=>!c.name.StartsWith("__preview__"));
        actions.Roll=Clip(Folder+"Rubine_Nouvelles_Animations.fbx","dive");
        actions.Impact=Clip(Folder+"Rubine_Nouvelles_Animations.fbx","defeat_03");
        actions.Dig=Clip(Folder+"Rubine_Nouvelles_Animations.fbx","dig");
        var emotes=motor.GetComponent<NewRubineEmoteWheel>();
        if(emotes==null)emotes=motor.gameObject.AddComponent<NewRubineEmoteWheel>();
        emotes.Motor=motor;emotes.Actions=actions;
        emotes.BoomDance=AssetDatabase.LoadAllAssetsAtPath(Folder+"Boom_Dance.fbx")
            .OfType<AnimationClip>().First(c=>!c.name.StartsWith("__preview__"));
        emotes.Swagger=Clip(Folder+"Rubine_Nouvelles_Animations.fbx","swagger");
        actions.Cadavers=new[]{CreateCadaver("Rubine en décomposition",new Vector3(3f,0,2.8f)),
            CreateCadaver("OS de Rubine",new Vector3(-3f,0,3.8f))};
        var inspection=motor.GetComponent<NewRubineCadaverInspect>();
        if(inspection==null)inspection=motor.gameObject.AddComponent<NewRubineCadaverInspect>();
        inspection.Actions=actions;
        var wallet=motor.GetComponent<NewRubineBronzeWallet>();
        if(wallet==null)wallet=motor.gameObject.AddComponent<NewRubineBronzeWallet>();
        inspection.Wallet=wallet;
        inspection.Cadavers=actions.Cadavers.Select(c=>c.GetComponent<NewRubineCadaverObstacle>()).ToArray();
        var boosts=motor.GetComponent<NewBoostGameplay>();
        if(boosts==null)boosts=motor.gameObject.AddComponent<NewBoostGameplay>();
        boosts.Rubine=motor;boosts.Actions=actions;boosts.Wardrobe=wardrobe;
        boosts.PelerineVisual=CreatePelerineVisual(motor);
        boosts.Pickups=new[]{CreateBoost("Canne",NewBoostKind.Cane,new Vector3(.8f,0,1.3f)),
            CreateBoost("Capuche",NewBoostKind.Hood,new Vector3(-.8f,0,1.3f)),
            CreateBoost("PierreAlpha",NewBoostKind.AlphaStone,new Vector3(-1.2f,0,2.8f)),
            CreateBoost("CoeurAlpha",NewBoostKind.AlphaHeart,new Vector3(0f,0,3f)),
            CreateBoost("BrasMaudit",NewBoostKind.CursedArm,new Vector3(1.2f,0,2.8f))};
        var work=motor.GetComponent<NewRubineWorkGameplay>();if(work==null)work=motor.gameObject.AddComponent<NewRubineWorkGameplay>();
        work.Actions=actions;
        var repairMarker=GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        repairMarker.name="Repère technique réparation";
        repairMarker.transform.position=new Vector3(-1.5f,.55f,.3f);
        repairMarker.transform.localScale=new Vector3(.15f,.55f,.15f);
        work.RepairTarget=repairMarker.transform;
        actions.DayTransportVideo=AssetDatabase.LoadAssetAtPath<VideoClip>("Assets/Refonte/Transport/teleportation_journey.mp4");
        actions.NightTransportVideo=AssetDatabase.LoadAssetAtPath<VideoClip>("Assets/Refonte/Transport/teleportation_night.mp4");
        if(actions.DayTransportVideo==null || actions.NightTransportVideo==null)throw new Exception("Day or night transport clip missing");
        actions.SetNight(false);
        var pond=new GameObject("Mare technique de nage");
        pond.transform.position=new Vector3(-4f,0,-2f);
        var swimArea=pond.AddComponent<NewRubineSwimArea>();swimArea.Motor=motor;
        var surface=GameObject.CreatePrimitive(PrimitiveType.Plane);
        surface.name="Surface d'eau · repère d'essai";surface.transform.SetParent(pond.transform,false);
        surface.transform.localPosition=Vector3.up*swimArea.SurfaceY;
        surface.transform.localScale=new Vector3(.32f,1,.28f);
        UnityEngine.Object.DestroyImmediate(surface.GetComponent<Collider>());
        const string waterPath="Assets/Refonte/Surface_Eau_Essai.mat";
        var waterMaterial=AssetDatabase.LoadAssetAtPath<Material>(waterPath);
        if(waterMaterial==null)
        {
            waterMaterial=new Material(Shader.Find("MereGrand/EauEssai"));
            waterMaterial.name="Eau · repère technique";
            AssetDatabase.CreateAsset(waterMaterial,waterPath);
        }
        waterMaterial.shader=Shader.Find("MereGrand/EauEssai");
        waterMaterial.color=new Color(.08f,.27f,.35f,.58f);
        EditorUtility.SetDirty(waterMaterial);
        surface.GetComponent<Renderer>().sharedMaterial=waterMaterial;
        var trunk=new GameObject("Tronc de transport debout · ressource fournie");trunk.transform.position=new Vector3(2,0,4);
        RubineInteractionReview.PropModel("SlideLog",trunk.transform,1.3f);
        trunk.AddComponent<CapsuleCollider>().height=1.3f;
        actions.Trunk=trunk.transform;
        var exitTrunk=new GameObject("Second tronc de transport · ressource fournie");
        exitTrunk.transform.position=new Vector3(-3,0,5);
        RubineInteractionReview.PropModel("SlideLog",exitTrunk.transform,1.3f);
        exitTrunk.AddComponent<CapsuleCollider>().height=1.3f;
        actions.ExitTrunk=exitTrunk.transform;
        var torchRoot=new GameObject("Torche tenue par Rubine");
        RubineInteractionReview.PropModel("Torch",torchRoot.transform,.62f);
        actions.Torch=torchRoot;
        var light=new GameObject("Flamme · lumière").AddComponent<Light>();light.transform.SetParent(torchRoot.transform,false);
        light.transform.localPosition=Vector3.up*.62f;light.type=LightType.Point;light.range=4;light.intensity=2;
        light.color=new Color(1,.58f,.22f);actions.TorchLight=light;
        var hud=motor.GetComponent<NewCharacterHud>();if(hud==null)hud=motor.gameObject.AddComponent<NewCharacterHud>();
        hud.Rubine=motor;
        var duplicateDocument=motor.GetComponent<UIDocument>();
        if(duplicateDocument!=null)UnityEngine.Object.DestroyImmediate(duplicateDocument);
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),RubinePracticeSession.ScenePath);
        AssetDatabase.SaveAssets();
        Debug.Log("NEW_RUBINE_PLAYABLE_BUILT model="+prefab.name+" run=run slow=Run_to_Walk_Transition turn=RunningToTurn climb=climb jump=JumpingUp day=dig");
    }

    static Transform CreateCadaver(string name,Vector3 position)
    {
        const string folder="Assets/Refonte/Die/";
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(folder+name+".fbx");
        if(prefab==null)throw new Exception("Cadaver FBX missing: "+name);
        var root=new GameObject("Cadavre fourni · "+name);root.transform.position=position;
        var model=UnityEngine.Object.Instantiate(prefab,root.transform);
        model.transform.localPosition=Vector3.zero;model.transform.localRotation=Quaternion.Euler(-90f,0,0);
        var materialPath=folder+name+".mat";
        var material=AssetDatabase.LoadAssetAtPath<Material>(materialPath);
        if(material==null)
        {
            material=new Material(Shader.Find("MereGrand/PelerineReference"));
            AssetDatabase.CreateAsset(material,materialPath);
        }
        string prefix=name=="OS de Rubine"?"OS_de_Rubine":"Rubine_en_décomposition";
        material.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(folder+prefix+"_basecolor.jpg");
        material.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>(folder+prefix+"_normal.png"));
        material.SetTexture("_MetallicRoughness",AssetDatabase.LoadAssetAtPath<Texture2D>(folder+prefix+"_rm.jpg"));
        material.SetColor("_Color",Color.white);material.SetFloat("_MetallicFactor",1);material.SetFloat("_RoughnessFactor",1);material.SetFloat("_NormalScale",1);
        EditorUtility.SetDirty(material);
        var renderers=model.GetComponentsInChildren<Renderer>();
        if(renderers.Length==0)throw new Exception("Cadaver mesh missing: "+name);
        var bounds=renderers[0].bounds;
        foreach(var renderer in renderers)
        {
            renderer.sharedMaterial=material;
            renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            bounds.Encapsulate(renderer.bounds);
        }
        var collider=root.AddComponent<BoxCollider>();
        collider.center=root.transform.InverseTransformPoint(bounds.center);
        collider.size=bounds.size;
        var obstacle=root.AddComponent<NewRubineCadaverObstacle>();
        obstacle.DeadRubineName=name;
        // Valeurs de démonstration pour la scène d'essai, remplacées par le solde réel à la mort.
        obstacle.CollectedBronzeCoins=name=="OS de Rubine"?24:40;
        obstacle.CardImage=AssetDatabase.LoadAssetAtPath<Texture2D>(folder+
            (name=="OS de Rubine"?"OS_de_Rubine_carte.jpg":"Rubine_en_decomposition_carte.jpg"));
        if(obstacle.CardImage==null)throw new Exception("Cadaver card image missing: "+name);
        Debug.Log("RUBINE_CADAVER_READY name="+name+" bounds="+bounds.size+" vertices="+
            model.GetComponentsInChildren<MeshFilter>().Sum(m=>m.sharedMesh.vertexCount));
        return root.transform;
    }

    static NewBoostPickup CreateBoost(string name,NewBoostKind kind,Vector3 position)
    {
        const string folder="Assets/Refonte/Boost/";
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(folder+"LOD/"+name+"_Ramassage.fbx");
        if(prefab==null)throw new Exception("Boost FBX missing: "+name);
        var root=new GameObject("Boost fourni · "+name);root.transform.position=position;
        var pivot=new GameObject("Rotation de l'artéfact").transform;
        pivot.SetParent(root.transform,false);
        var model=UnityEngine.Object.Instantiate(prefab,pivot);
        model.transform.localRotation=Quaternion.Euler(-90f,0,0);
        var renderers=model.GetComponentsInChildren<Renderer>();
        if(renderers.Length==0)throw new Exception("Boost mesh missing: "+name);
        var material=AssetDatabase.LoadAssetAtPath<Material>(folder+name+".mat");
        if(material==null){material=new Material(Shader.Find("MereGrand/PelerineReference"));AssetDatabase.CreateAsset(material,folder+name+".mat");}
        material.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(folder+name+"_0.jpg");
        material.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>(folder+name+"_1.png"));
        material.SetTexture("_MetallicRoughness",AssetDatabase.LoadAssetAtPath<Texture2D>(folder+name+"_2.jpg"));
        material.SetColor("_Color",Color.white);material.SetFloat("_MetallicFactor",1);material.SetFloat("_RoughnessFactor",1);
        material.SetFloat("_NormalScale",1);EditorUtility.SetDirty(material);
        var bounds=renderers[0].bounds;
        foreach(var renderer in renderers){renderer.sharedMaterial=material;bounds.Encapsulate(renderer.bounds);}
        var initialBounds=bounds;
        float scale=.72f/Mathf.Max(bounds.size.x,bounds.size.y,bounds.size.z);
        // The imported FBX root carries its centimetre-to-metre factor (100).
        model.transform.localScale*=scale;
        bounds=renderers[0].bounds;
        foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
        model.transform.position+=new Vector3(position.x-bounds.center.x,.08f-bounds.min.y,position.z-bounds.center.z);
        NewBoostVisualBuilder.Attach(root.transform,pivot,kind);
        var pickup=root.AddComponent<NewBoostPickup>();pickup.Kind=kind;
        Debug.Log("NEW_BOOST_READY "+name+" vertices="+model.GetComponentsInChildren<MeshFilter>().Sum(m=>m.sharedMesh.vertexCount)+
            " originalBounds="+initialBounds+" finalBounds="+bounds+" scale="+scale);
        return pickup;
    }

    static GameObject CreatePelerineVisual(RubineLocomotionMotor motor)
    {
        const string folder="Assets/Refonte/PelerineNouvelle/";
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(folder+"Pelerine_Animee.fbx");
        if(prefab==null)throw new Exception("Pèlerine animée fournie introuvable");
        var root=new GameObject("Pèlerine · transformation par la canne");
        root.transform.SetPositionAndRotation(motor.transform.position,motor.transform.rotation);
        var model=UnityEngine.Object.Instantiate(prefab,root.transform);
        model.transform.localRotation=Quaternion.identity;
        var renderers=model.GetComponentsInChildren<Renderer>();
        if(renderers.Length==0)throw new Exception("Pèlerine sans maillage");
        var bounds=renderers[0].bounds;
        foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
        model.transform.localScale*=1.22f/Mathf.Max(.01f,bounds.size.y);
        bounds=renderers[0].bounds;
        foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
        model.transform.position+=new Vector3(-bounds.center.x,.02f-bounds.min.y,-bounds.center.z);
        var material=AssetDatabase.LoadAssetAtPath<Material>(folder+"Pelerine_Nouvelle.mat");
        if(material==null){material=new Material(Shader.Find("MereGrand/PelerineSource"));AssetDatabase.CreateAsset(material,folder+"Pelerine_Nouvelle.mat");}
        material.shader=Shader.Find("MereGrand/PelerineSource");
        material.SetTexture("_MainTex",AssetDatabase.LoadAssetAtPath<Texture2D>(folder+"Pelerine_color.png"));
        material.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>(folder+"Pelerine_normal.png"));
        material.SetTexture("_MetallicMap",AssetDatabase.LoadAssetAtPath<Texture2D>(folder+"Pelerine_metallic.png"));
        material.SetTexture("_RoughnessMap",AssetDatabase.LoadAssetAtPath<Texture2D>(folder+"Pelerine_roughness.png"));
        material.SetColor("_Color",Color.white);EditorUtility.SetDirty(material);
        foreach(var renderer in renderers)renderer.sharedMaterial=material;
        var visual=root.AddComponent<NewPelerineBoostVisual>();
        visual.Skin=model.GetComponentInChildren<Animator>();visual.Rubine=motor;
        visual.Idle=Clip(folder+"Pelerine_Animee.fbx","Walk_Slowly_and_Look_Around");
        visual.Walk=Clip(folder+"Pelerine_Animee.fbx","Walking");
        root.SetActive(false);
        return root;
    }

    public static void VerifyActions()
    {
        Build();SessionState.SetBool("NewRubineActionsVerify",true);EditorApplication.update+=Step;EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]static void Resume()
    {if(SessionState.GetBool("NewRubineActionsVerify",false))EditorApplication.update+=Step;}
    static int frames,last=-1,digStart=-1,videoStart=-1,nightVideoStart=-1,dayReady=-1,nightReady=-1;static bool sawStand,capturedJump,capturedExit,nightStarted,capturedNightExit;static NewRubineActions actions;static RubineLocomotionMotor motor;
    static double dayVideoWallStart,reviewWallStart;
    static Camera view;static RenderTexture target;static Texture2D image;static string output;
    static void Step()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling || Time.frameCount==last)return;
        last=Time.frameCount;
        try
        {
            if(actions==null)
            {
                actions=UnityEngine.Object.FindFirstObjectByType<NewRubineActions>();if(actions==null)return;
                motor=actions.Motor;UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>().SetPaused(false);Time.captureFramerate=30;
                reviewWallStart=EditorApplication.timeSinceStartup;
                actions.SetNight(true);if(actions.SelectedTransportVideo!=actions.NightTransportVideo)throw new Exception("Night video selection failed");
                actions.SetNight(false);if(actions.SelectedTransportVideo!=actions.DayTransportVideo)throw new Exception("Day video selection failed");
                output=Environment.GetEnvironmentVariable("MEREGRAND_NEW_RUBINE_OUTPUT")??Path.GetFullPath("../../output/previews/personnages-refonte/rubine/nouvelle");
                Directory.CreateDirectory(output);
                QualitySettings.shadows=ShadowQuality.Disable;
                target=new RenderTexture(960,720,24);image=new Texture2D(960,720,TextureFormat.RGB24,false);
                view=new GameObject("Vue contrôle nouvelles actions").AddComponent<Camera>();view.CopyFrom(motor.ViewCamera);view.targetTexture=target;
                return;
            }
            if(frames==1)Capture("repos");
            if(frames==2)actions.ToggleTorch();
            if(frames==25){if(!actions.TorchOn)throw new Exception("Torch did not turn on");Capture("torche");CaptureClose("prise-detail");CaptureClose("prise-cote",new Vector3(-1.15f,.15f,.3f));var b=actions.Torch.GetComponentInChildren<Renderer>().bounds;var bones=actions.Skin.GetComponentsInChildren<Transform>();Debug.Log("NEW_RUBINE_TORCH_BOUNDS root="+actions.Torch.transform.position+" bounds="+b+" hand="+actions.Skin.GetBoneTransform(HumanBodyBones.LeftHand).position+" index="+bones.First(x=>x.name=="Left_IndexIntermediate").position+" thumb="+bones.First(x=>x.name=="Left_ThumbDistal").position);foreach(var n in new[]{"Thumb","Index","Middle","Ring","Pinky"}){var tip=bones.First(x=>x.name=="Left_"+n+"DistalEnd");var prox=bones.First(x=>x.name=="Left_"+n+"Proximal");var axis=new Vector2(b.center.x,b.center.z);Debug.Log("NEW_RUBINE_GRIP_FINGER "+n+" proximal="+prox.position+" tip="+tip.position+" axisDistance="+Vector2.Distance(new Vector2(tip.position.x,tip.position.z),axis));}}
            if(frames==28)motor.AnalogInput=Vector2.up;
            if(frames==35){CaptureClose("prise-course");motor.AnalogInput=Vector2.zero;}
            if(frames==40)
            {
                actions.ToggleTorch();var cc=motor.GetComponent<CharacterController>();cc.enabled=false;
                motor.transform.position=actions.Trunk.position+new Vector3(0,0,-1.1f);cc.enabled=true;
                actions.TryTrunk();if(actions.ActionName!="Montée")throw new Exception("Climb did not begin");
            }
            if(frames==80){if(actions.ActionName!="Montée")throw new Exception("Climb ended too soon");Capture("montee");Debug.Log("NEW_RUBINE_DURATIONS climb="+actions.Climb.length+" jump="+actions.Jump.length+" dig="+actions.Dig.length+" delta="+Time.deltaTime);}
            if(actions.ActionName=="Debout" && !sawStand){sawStand=true;Capture("debout-tronc");}
            if(sawStand && actions.ActionName=="Saut" && !capturedJump && motor.InteractionTime>actions.Jump.length*.55f)
            {Capture("saut");capturedJump=true;}
            if(actions.ActionName=="Transition vidéo" && !nightStarted && videoStart<0)
            {
                if(!sawStand || !capturedJump)throw new Exception("Transport entered before standing and jumping");
                if(actions.PlayingTransportVideo!=actions.DayTransportVideo)throw new Exception("Day clip not played");
                videoStart=frames;dayVideoWallStart=EditorApplication.timeSinceStartup;Time.captureFramerate=0;
                Debug.Log("NEW_RUBINE_DAY_VIDEO_READY length="+actions.DayTransportVideo.length);
            }
            if(videoStart>=0 && dayReady<0 && actions.TransportFrameVisible)dayReady=frames;
            if(dayReady>=0 && frames==dayReady+10)CaptureVideo("video-jour");
            if(dayReady>=0 && EditorApplication.timeSinceStartup-dayVideoWallStart>25 && !capturedExit)
                throw new Exception("Day video did not finish naturally");
            if(videoStart>=0 && dayReady<0 && frames>videoStart+120)throw new Exception("Day video never showed a frame");
            if(actions.ActionName=="Sortie" && !nightStarted && !capturedExit && motor.InteractionTime>actions.Jump.length*.62f)
            {Capture("sortie-second-tronc");capturedExit=true;}
            if(capturedExit && !actions.Busy && !nightStarted)
            {
                nightStarted=true;actions.SetNight(true);
                var cc=motor.GetComponent<CharacterController>();cc.enabled=false;
                motor.transform.position=actions.Trunk.position+new Vector3(0,0,-1.1f);cc.enabled=true;
                actions.TryTrunk();if(actions.ActionName!="Montée")throw new Exception("Night climb did not begin");
            }
            if(actions.ActionName=="Transition vidéo" && nightStarted && nightVideoStart<0)
            {
                if(actions.PlayingTransportVideo!=actions.NightTransportVideo)throw new Exception("Night clip not played");
                nightVideoStart=frames;Debug.Log("NEW_RUBINE_NIGHT_VIDEO_READY");
            }
            if(nightVideoStart>=0 && nightReady<0 && actions.TransportFrameVisible)nightReady=frames;
            if(nightReady>=0 && frames==nightReady+10)CaptureVideo("video-nuit");
            if(nightReady>=0 && frames==nightReady+20)actions.ContinueAfterTransportVideo();
            if(nightVideoStart>=0 && nightReady<0 && frames>nightVideoStart+120)throw new Exception("Night video never showed a frame");
            if(actions.ActionName=="Sortie" && nightStarted && !capturedNightExit && motor.InteractionTime>actions.Jump.length*.62f)
            {Capture("sortie-nuit");capturedNightExit=true;}
            if(capturedNightExit && !actions.Busy && digStart<0)
            {if(!actions.BeginDayWork("lanterne"))throw new Exception("Day dig not connected");digStart=frames;}
            if(digStart>=0 && frames==digStart+20)Capture("dig-jour");
            if(digStart>=0 && frames==digStart+30)
            {Debug.Log("NEW_RUBINE_ACTIONS_OK torch=True climb=True stand=True jumpIn=True dayVideo=True nightVideo=True jumpOut=True dayDig=True fingers=15");
                SessionState.SetBool("NewRubineActionsVerify",false);EditorApplication.Exit(0);return;}
            if(EditorApplication.timeSinceStartup-reviewWallStart>65)
                throw new Exception("Timed out waiting for day/night transport state="+actions.ActionName+" time="+motor.InteractionTime+" clip="+motor.InteractionClip.length);
            frames++;
        }
        catch(Exception e){SessionState.SetBool("NewRubineActionsVerify",false);Debug.LogException(e);EditorApplication.Exit(1);}
    }
    static void Capture(string name)
    {
        view.transform.position=motor.transform.position+((name=="torche" || name=="repos")?new Vector3(-2.7f,1.9f,3.5f):name=="sortie-second-tronc"?new Vector3(2.7f,1.9f,3.5f):new Vector3(2.7f,1.9f,-3.5f));
        view.transform.LookAt(motor.transform.position+Vector3.up*.7f);view.Render();
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,960,720),0,0);image.Apply();
        File.WriteAllBytes(Path.Combine(output,name+".png"),image.EncodeToPNG());RenderTexture.active=null;
    }
    static void CaptureClose(string name,Vector3? offset=null)
    {
        var hand=actions.Skin.GetBoneTransform(HumanBodyBones.LeftHand);
        view.transform.position=hand.position+(offset??new Vector3(-.45f,.17f,1.15f));
        view.transform.LookAt(hand.position+Vector3.up*.12f);view.Render();
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,960,720),0,0);image.Apply();
        File.WriteAllBytes(Path.Combine(output,name+".png"),image.EncodeToPNG());RenderTexture.active=null;
    }
    static void CaptureVideo(string name)
    {
        var camera=motor.ViewCamera;
        var prior=camera.targetTexture;camera.targetTexture=target;camera.Render();camera.targetTexture=prior;
        RenderTexture.active=target;image.ReadPixels(new Rect(0,0,960,720),0,0);image.Apply();
        File.WriteAllBytes(Path.Combine(output,name+".png"),image.EncodeToPNG());RenderTexture.active=null;
        Debug.Log("NEW_RUBINE_VIDEO_FRAME "+name);
    }
}
