using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

public sealed class RubineLocomotionImporter : AssetPostprocessor
{
    internal const string Folder="Assets/QualityReview/RubineLocomotion";
    private void OnPreprocessModel()
    {
        if(!assetPath.StartsWith(Folder+"/",StringComparison.Ordinal))return;
        var importer=(ModelImporter)assetImporter;
        importer.meshCompression=ModelImporterMeshCompression.Off;
        importer.optimizeMeshVertices=false;importer.optimizeMeshPolygons=false;
        importer.weldVertices=false;importer.optimizeBones=false;
        importer.skinWeights=ModelImporterSkinWeights.Custom;
        importer.maxBonesPerVertex=255;importer.minBoneWeight=0;
        importer.optimizeGameObjects=false;
        importer.importNormals=ModelImporterNormals.Import;
        importer.importTangents=ModelImporterTangents.CalculateMikk;
        importer.materialImportMode=ModelImporterMaterialImportMode.None;
        importer.animationCompression=ModelImporterAnimationCompression.Off;
        importer.animationType=ModelImporterAnimationType.Human;
        importer.avatarSetup=ModelImporterAvatarSetup.CreateFromThisModel;
        importer.importCameras=false;importer.importLights=false;
        importer.importAnimation=true;
        var clips=importer.defaultClipAnimations;
        foreach(var clip in clips)
        {
            bool loop=clip.name=="Walking" || clip.name=="Running" || clip.name.Contains("|Walking|") || clip.name.Contains("|Running|");
            clip.loopTime=loop;clip.loopPose=loop;
            // Extract horizontal root motion; the motor, not the clip, owns movement.
            clip.lockRootPositionXZ=false;
            clip.lockRootRotation=false;
            clip.lockRootHeightY=true;
            clip.keepOriginalOrientation=true;
        }
        importer.clipAnimations=clips;
    }
    private void OnPreprocessTexture()
    {
        if(!assetPath.StartsWith(Folder+"/",StringComparison.Ordinal))return;
        var importer=(TextureImporter)assetImporter;
        importer.textureType=assetPath.EndsWith("/Normal.png",StringComparison.Ordinal) ? TextureImporterType.NormalMap : TextureImporterType.Default;
        importer.textureShape=TextureImporterShape.Texture2D;
        importer.textureCompression=TextureImporterCompression.Uncompressed;
        importer.crunchedCompression=false;importer.maxTextureSize=8192;
        importer.npotScale=TextureImporterNPOTScale.None;importer.mipmapEnabled=false;
        importer.sRGBTexture=assetPath.EndsWith("/Albedo.png",StringComparison.Ordinal);
    }
}

public static class RubineLocomotionReview
{
    internal const string Folder=RubineLocomotionImporter.Folder;
    [MenuItem("Mère-grand/Validation graphique/8 — Rubine · locomotion")]
    public static void Build()
    {
        if(!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        CheckImport();
        var importer=(ModelImporter)AssetImporter.GetAtPath(Folder+"/Rubine.fbx");
        if(!Clips("Rubine").Where(c=>c.name=="Walking" || c.name=="Running").All(c=>c.isLooping))
        {importer.clipAnimations=importer.defaultClipAnimations;importer.SaveAndReimport();}
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var ground=GameObject.CreatePrimitive(PrimitiveType.Plane);ground.name="Sol neutre · aucune carte reconstruite";
        ground.transform.localScale=Vector3.one*4;
        var floorMaterial=new Material(Shader.Find("Standard"));floorMaterial.color=new Color(.19f,.23f,.19f);
        var grid=new Texture2D(64,64,TextureFormat.RGB24,false);
        for(int y=0;y<64;y++)for(int x=0;x<64;x++)grid.SetPixel(x,y,x<2 || y<2 ? new Color(.5f,.5f,.5f) : Color.white);
        grid.Apply();
        File.WriteAllBytes(Folder+"/ReviewGrid.png",grid.EncodeToPNG());UnityEngine.Object.DestroyImmediate(grid);
        AssetDatabase.ImportAsset(Folder+"/ReviewGrid.png",ImportAssetOptions.ForceSynchronousImport);
        floorMaterial.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(Folder+"/ReviewGrid.png");
        floorMaterial.mainTextureScale=new Vector2(40,40);
        AssetDatabase.CreateAsset(floorMaterial,UniqueOrDelete(Folder+"/Ground.mat"));
        ground.GetComponent<Renderer>().sharedMaterial=floorMaterial;
        var material=AssetDatabase.LoadAssetAtPath<Material>(Folder+"/Rubine_Original.mat");
        if(material==null){material=new Material(Shader.Find("MereGrand/PelerineReference"));AssetDatabase.CreateAsset(material,Folder+"/Rubine_Original.mat");}
        material.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(Folder+"/Albedo.png");
        material.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>(Folder+"/Normal.png"));
        material.SetTexture("_MetallicRoughness",AssetDatabase.LoadAssetAtPath<Texture2D>(Folder+"/MetallicRoughness.png"));
        material.SetColor("_Color",Color.white);material.SetFloat("_MetallicFactor",1);material.SetFloat("_RoughnessFactor",1);material.SetFloat("_NormalScale",1);
        var actor=new GameObject("Rubine · contrôle isolé");
        var body=actor.AddComponent<CharacterController>();body.height=1.5f;body.center=Vector3.up*.78f;body.radius=.22f;body.skinWidth=.025f;
        var model=UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(Folder+"/Rubine.fbx"),actor.transform);
        model.name="Rubine · FBX fourni";
        foreach(var renderer in model.GetComponentsInChildren<Renderer>())renderer.sharedMaterial=material;
        var camera=new GameObject("Caméra de suivi").AddComponent<Camera>();camera.tag="MainCamera";
        camera.fieldOfView=35;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.12f,.1f,.15f);
        camera.gameObject.AddComponent<AudioListener>();
        var key=new GameObject("Lumière neutre").AddComponent<Light>();key.type=LightType.Directional;key.intensity=.9f;
        key.transform.rotation=Quaternion.Euler(40,-30,0);key.shadows=LightShadows.Soft;
        RenderSettings.ambientLight=new Color(.55f,.55f,.55f);RenderSettings.skybox=null;
        var motor=actor.AddComponent<RubineLocomotionMotor>();motor.Skin=model.GetComponentInChildren<Animator>();
        motor.Walk=Find("Rubine","Walking");motor.Run=Find("Rubine","Running");
        motor.SlowDown=Find("Rubine","Run_to_Walk_Transition");motor.Turn=Clips("RunningToTurn").First();motor.ViewCamera=camera;
        var ui=new GameObject("Analogue de contrôle");var document=ui.AddComponent<UIDocument>();
        document.panelSettings=AssetDatabase.LoadAssetAtPath<PanelSettings>("Assets/HomeUI/HomePanel.asset");
        var controls=ui.AddComponent<RubineLocomotionInput>();controls.Motor=motor;controls.ViewCamera=camera;
        controls.BodyFont=AssetDatabase.LoadAssetAtPath<Font>("Assets/HomeUI/Fonts/body.ttf");controls.RefreshCamera();
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),Folder+"/Validation_Rubine_Locomotion.unity");
        AssetDatabase.SaveAssets();
        Debug.Log("RUBINE_LOCOMOTION_SCENE_OK");
    }
    private static string UniqueOrDelete(string path)
    {
        // Generated review material only; never touches supplied material or character assets.
        if(AssetDatabase.LoadAssetAtPath<Material>(path)!=null)AssetDatabase.DeleteAsset(path);
        return path;
    }
    private static AnimationClip[] Clips(string model)=>AssetDatabase.LoadAllAssetsAtPath(Folder+"/"+model+".fbx").OfType<AnimationClip>().Where(c=>!c.name.StartsWith("__preview__",StringComparison.Ordinal)).ToArray();
    private static AnimationClip Find(string model,string name)=>Clips(model).First(c=>c.name==name);

    [MenuItem("Mère-grand/Validation graphique/9 — Rubine · ramassage en course")]
    public static void BuildPickup()
    {
        Build();
        var motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
        motor.Pickup=Find("Rubine","Female_Crouch_Pick_Throw_Forward");
        var collector=motor.gameObject.AddComponent<RubinePickupCollector>();collector.Motor=motor;
        var controls=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();controls.Pickups=collector;
        var red=ReviewMaterial("FruitRouge",new Color(.78f,.045f,.07f),.4f);
        var green=ReviewMaterial("FeuilleFruit",new Color(.19f,.43f,.07f),.1f);
        var brown=ReviewMaterial("TigeFruit",new Color(.18f,.09f,.035f),.05f);
        string meshPath=Folder+"/ReviewApple.asset";
        var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(meshPath);
        if(mesh==null)
        {
            mesh=new Mesh(){name="Pomme · accessoire de contrôle"};
            var vertices=new Vector3[19*33];var triangles=new int[18*32*6];int cursor=0;
            for(int y=0;y<=18;y++)for(int x=0;x<=32;x++)
            {
                float phi=Mathf.PI*y/18,theta=2*Mathf.PI*x/32;
                float radius=.16f*Mathf.Sin(phi)*(1+.045f*Mathf.Cos(theta*5));
                vertices[y*33+x]=new Vector3(radius*Mathf.Cos(theta),.15f*Mathf.Cos(phi)-.024f*Mathf.Exp(-Mathf.Pow(phi/.4f,2)),radius*Mathf.Sin(theta));
                if(y<18 && x<32)
                {
                    int a=y*33+x,b=a+33;
                    triangles[cursor++]=a;triangles[cursor++]=a+1;triangles[cursor++]=b;
                    triangles[cursor++]=a+1;triangles[cursor++]=b+1;triangles[cursor++]=b;
                }
            }
            mesh.vertices=vertices;mesh.triangles=triangles;mesh.RecalculateNormals();mesh.RecalculateBounds();AssetDatabase.CreateAsset(mesh,meshPath);
        }
        collector.Fruits=new RubinePickupFruit[3];
        for(int i=0;i<3;i++)
        {
            var root=new GameObject("Fruit de contrôle "+(i+1));root.transform.position=new Vector3(0,.55f,3.2f+i*4.4f);
            root.AddComponent<MeshFilter>().sharedMesh=mesh;root.AddComponent<MeshRenderer>().sharedMaterial=red;
            FruitPart(root.transform,"Tige",PrimitiveType.Capsule,new Vector3(0,.17f,0),new Vector3(.023f,.05f,.023f),brown);
            var leaf=FruitPart(root.transform,"Feuille",PrimitiveType.Sphere,new Vector3(.06f,.18f,0),new Vector3(.13f,.022f,.07f),green);
            leaf.transform.localRotation=Quaternion.Euler(0,0,25);
            collector.Fruits[i]=root.AddComponent<RubinePickupFruit>();
        }
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),Folder+"/Validation_Rubine_Ramassage.unity");AssetDatabase.SaveAssets();
        Debug.Log("RUBINE_PICKUP_SCENE_OK");
    }
    private static Material ReviewMaterial(string name,Color color,float gloss)
    {
        string path=Folder+"/"+name+".mat";var material=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(material==null){material=new Material(Shader.Find("Standard"));AssetDatabase.CreateAsset(material,path);}
        material.color=color;material.SetFloat("_Glossiness",gloss);EditorUtility.SetDirty(material);return material;
    }
    private static GameObject FruitPart(Transform parent,string name,PrimitiveType type,Vector3 position,Vector3 scale,Material material)
    {
        var part=GameObject.CreatePrimitive(type);part.name=name;UnityEngine.Object.DestroyImmediate(part.GetComponent<Collider>());
        part.transform.SetParent(parent,false);part.transform.localPosition=position;part.transform.localScale=scale;
        part.GetComponent<Renderer>().sharedMaterial=material;return part;
    }

    public static void Capture()
    {
        SessionState.SetBool("RubinePickupCapture",false);
        Build();SessionState.SetBool("RubineLocomotionCapture",true);EditorApplication.isPlaying=true;
    }
    public static void CapturePickup()
    {
        BuildPickup();SessionState.SetBool("RubinePickupCapture",true);
        SessionState.SetBool("RubineLocomotionCapture",true);EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]
    private static void ResumeCapture()
    {if(SessionState.GetBool("RubineLocomotionCapture",false))EditorApplication.update+=CaptureUpdate;}
    private static int waiting;
    private static RubineLocomotionMotor capturedMotor;
    private static RubineLocomotionInput capturedControls;
    private static RenderTexture capturedTarget;
    private static Texture2D capturedImage;
    private static Camera capturedCamera;
    private static Mesh bakedMesh;
    private static Vector3[] initialVertices;
    private static Transform capturedThigh,capturedArm;
    private static Quaternion initialThigh,initialArm;
    private static float maxThighAngle,maxArmAngle,maxMeshChange;
    private static bool slowed,resumed,turned;
    private static int capturedFrames,lastEngineFrame=-1,firstEngineFrame;
    private static string capturedOutput;
    private static RubinePickupCollector capturedPickup;
    private static RenderTexture capturedUI,capturedComposite;
    private static PanelSettings capturedPanel;
    private static Material compositeMaterial;
    private static float minimumPickupSpeed=float.MaxValue,pickupLegMotion;
    private static void CaptureUpdate()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling || ++waiting<20)return;
        try
        {
            bool pickupMode=SessionState.GetBool("RubinePickupCapture",false);
            if(capturedMotor==null)
            {
                capturedMotor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
                capturedControls=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();
                if(capturedMotor==null || capturedControls==null)return;
                capturedMotor.DrivenExternally=true;Time.captureFramerate=30;
                capturedOutput=Environment.GetEnvironmentVariable("MEREGRAND_LOCOMOTION_OUTPUT") ?? Path.GetFullPath("../../output/previews/personnages-refonte/rubine/unity-locomotion");
                Directory.CreateDirectory(capturedOutput);
                capturedTarget=new RenderTexture(960,640,24);
                capturedImage=new Texture2D(960,640,TextureFormat.RGB24,false);
                capturedCamera=new GameObject("Caméra de contrôle des membres").AddComponent<Camera>();
                capturedCamera.CopyFrom(capturedMotor.ViewCamera);capturedCamera.targetTexture=capturedTarget;
                capturedThigh=capturedMotor.Skin.GetBoneTransform(HumanBodyBones.LeftUpperLeg);
                capturedArm=capturedMotor.Skin.GetBoneTransform(HumanBodyBones.RightUpperArm);
                initialThigh=capturedThigh.localRotation;initialArm=capturedArm.localRotation;
                bakedMesh=new Mesh();
                firstEngineFrame=Time.frameCount;
                if(pickupMode)
                {
                    capturedPickup=UnityEngine.Object.FindFirstObjectByType<RubinePickupCollector>();capturedPickup.DrivenExternally=true;
                    var document=capturedControls.GetComponent<UIDocument>();
                    capturedUI=new RenderTexture(960,640,24,RenderTextureFormat.ARGB32);capturedUI.Create();
                    capturedComposite=new RenderTexture(960,640,24);
                    capturedPanel=UnityEngine.Object.Instantiate(document.panelSettings);
                    capturedPanel.targetTexture=capturedUI;capturedPanel.clearColor=true;capturedPanel.colorClearValue=Color.clear;
                    document.panelSettings=capturedPanel;
                    capturedControls.enabled=false;capturedControls.enabled=true;
                    compositeMaterial=new Material(Shader.Find("Hidden/MereGrand/ReviewComposite"));compositeMaterial.SetTexture("_OverlayTex",capturedUI);
                }
            }
            // Skinned rendering is cached per engine frame. Never render a whole video in one tick.
            if(Time.frameCount==lastEngineFrame)return;
            lastEngineFrame=Time.frameCount;
            int frame=capturedFrames;
            Vector2 input=frame<30 ? Vector2.up*.42f : frame<90 ? Vector2.up : frame<120 ? Vector2.down : frame<155 ? Vector2.zero : Vector2.right;
            if(pickupMode)
                input=frame<140 ? Vector2.up : frame<160 ? Vector2.zero : Vector2.right;
            if(pickupMode && frame>=30 && frame<36)input=Vector2.zero;
            Vector3 before=capturedMotor.transform.position;
            capturedMotor.Tick(input,1f/30);capturedControls.RefreshCamera();Physics.SyncTransforms();
            if(pickupMode)
            {
                if(!capturedPickup.IsCollecting)capturedPickup.TryCollectNearest();
                capturedPickup.Tick();
                if(capturedMotor.PickupWeight>.1f && input.magnitude>.9f)
                {
                    minimumPickupSpeed=Mathf.Min(minimumPickupSpeed,capturedMotor.Speed);
                    pickupLegMotion=Mathf.Max(pickupLegMotion,Quaternion.Angle(initialThigh,capturedThigh.localRotation));
                }
            }
            // Independent front three-quarter view: do not change the camera used to interpret input.
            capturedCamera.transform.position=capturedMotor.transform.position+new Vector3(2.8f,2.4f,4.5f);
            capturedCamera.transform.LookAt(capturedMotor.transform.position+Vector3.up*.8f);
            maxThighAngle=Mathf.Max(maxThighAngle,Quaternion.Angle(initialThigh,capturedThigh.localRotation));
            maxArmAngle=Mathf.Max(maxArmAngle,Quaternion.Angle(initialArm,capturedArm.localRotation));
            turned|=capturedMotor.TurnWeight>.1f || capturedMotor.MotionState=="Demi-tour";
            if(frame==(pickupMode ? 159 : 154))slowed=capturedMotor.Speed<.1f;
            if(frame==(pickupMode ? 175 : 170))resumed=capturedMotor.Speed>.3f;
            if((capturedMotor.transform.position-before).magnitude>.25f)throw new Exception("Unexpected position jump");
            if(frame%15==0)
            {
                capturedMotor.Skin.GetComponentInChildren<SkinnedMeshRenderer>().BakeMesh(bakedMesh);
                var vertices=bakedMesh.vertices;
                if(initialVertices==null)initialVertices=vertices;
                else for(int i=0;i<vertices.Length;i++)maxMeshChange=Mathf.Max(maxMeshChange,Vector3.Distance(vertices[i],initialVertices[i]));
            }
            capturedCamera.Render();
            if(pickupMode)Graphics.Blit(capturedTarget,capturedComposite,compositeMaterial);
            RenderTexture.active=pickupMode ? capturedComposite : capturedTarget;
            capturedImage.ReadPixels(new Rect(0,0,960,640),0,0);capturedImage.Apply();
            File.WriteAllBytes(Path.Combine(capturedOutput,frame.ToString("000")+".png"),capturedImage.EncodeToPNG());
            RenderTexture.active=null;
            if(++capturedFrames<210)return;
            capturedCamera.targetTexture=null;
            UnityEngine.Object.DestroyImmediate(capturedTarget);UnityEngine.Object.DestroyImmediate(capturedImage);UnityEngine.Object.DestroyImmediate(bakedMesh);
            Time.captureFramerate=0;
            if(!slowed || !resumed || (!turned && !pickupMode))throw new Exception("Braking, turning or resuming failed");
            if(maxThighAngle<15 || maxArmAngle<15 || maxMeshChange<.08f || Time.frameCount-firstEngineFrame<200)
                throw new Exception("Skeleton, skinned mesh or engine-frame sequence is frozen");
            Debug.Log("RUBINE_SKELETON_AND_SKIN_OK thigh="+maxThighAngle+" arm="+maxArmAngle+" mesh="+maxMeshChange+" engineFrames="+(Time.frameCount-firstEngineFrame));
            Debug.Log("RUBINE_LOCOMOTION_CONTROL_OK braking="+slowed+" resume="+resumed+" turn="+turned);
            if(pickupMode)
            {
                if(capturedPickup.Count!=3 || capturedPickup.Started!=3 || minimumPickupSpeed<1.4f || pickupLegMotion<15)
                    throw new Exception("Pickup froze movement, duplicated collection or failed to collect three fruits");
                Debug.Log("RUBINE_PICKUP_CONTROL_OK count="+capturedPickup.Count+" started="+capturedPickup.Started+" minimumSpeed="+minimumPickupSpeed+" legMotion="+pickupLegMotion);
                UnityEngine.Object.DestroyImmediate(capturedUI);UnityEngine.Object.DestroyImmediate(capturedComposite);
                UnityEngine.Object.DestroyImmediate(capturedPanel);UnityEngine.Object.DestroyImmediate(compositeMaterial);
            }
            SessionState.SetBool("RubineLocomotionCapture",false);EditorApplication.update-=CaptureUpdate;EditorApplication.Exit(0);
        }
        catch(Exception error)
        {SessionState.SetBool("RubineLocomotionCapture",false);Debug.LogException(error);EditorApplication.Exit(1);}
    }
    public static void CheckImport()
    {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        foreach(string name in new[]{"Rubine","RunningToTurn"})
        {
            string path=Folder+"/"+name+".fbx";
            var objects=AssetDatabase.LoadAllAssetsAtPath(path);
            var avatar=objects.OfType<Avatar>().FirstOrDefault();
            if(avatar==null || !avatar.isValid || !avatar.isHuman)throw new Exception("Humanoid avatar invalid: "+name);
            Debug.Log("RUBINE_HUMANOID_IMPORT_OK "+name+" "+string.Join(", ",objects.OfType<AnimationClip>().Select(c=>c.name)));
        }
        foreach(string name in new[]{"Albedo","Normal","MetallicRoughness"})
        {
            var texture=AssetDatabase.LoadAssetAtPath<Texture2D>(Folder+"/"+name+".png");
            if(texture==null || texture.width!=4096 || texture.height!=4096)throw new Exception("Native texture not preserved: "+name);
        }
        Debug.Log("RUBINE_LOCOMOTION_IMPORT_OK");
    }
}
