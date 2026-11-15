using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class RubineContactReview
{
    const string Folder="Assets/QualityReview/RubineInteractions";
    const string ClipPath=Folder+"/ContactAnimations/RubineContactActions.fbx";
    static Transform Point(string name,Vector3 p){var g=new GameObject(name);g.transform.position=p;return g.transform;}
    [MenuItem("Mère-grand/Validation graphique/11 — Rubine · contacts corrigés")]
    public static void Build()
    {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        var importer=(ModelImporter)AssetImporter.GetAtPath(ClipPath);
        importer.animationType=ModelImporterAnimationType.Generic;importer.avatarSetup=ModelImporterAvatarSetup.CreateFromThisModel;
        importer.animationCompression=ModelImporterAnimationCompression.Off;importer.meshCompression=ModelImporterMeshCompression.Off;
        importer.importBlendShapes=true;importer.importNormals=ModelImporterNormals.Import;importer.materialImportMode=ModelImporterMaterialImportMode.None;
        importer.importBlendShapeNormals=ModelImporterNormals.Calculate;
        importer.optimizeBones=false;importer.optimizeGameObjects=false;importer.weldVertices=false;importer.isReadable=true;
        importer.clipAnimations=new[]{Take("Lantern",1,72),Take("Door",73,144),Take("Teleport",145,336),Take("HideLog",337,408),Take("Grass",409,480)};importer.SaveAndReimport();
        var clips=AssetDatabase.LoadAllAssetsAtPath(ClipPath).OfType<AnimationClip>().ToArray();
        EditorSceneManager.OpenScene("Assets/QualityReview/RubineMoods/Validation_Rubine_Humeurs.unity");
        var motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
        UnityEngine.Object.DestroyImmediate(motor.GetComponent<RubineMoodReviewControls>());
        var actor=motor.gameObject.AddComponent<RubineContactInteractions>();actor.Motor=motor;
        AnimationClip Bound(string name)
        {
            var source=clips.First(c=>c.name==name);var result=new AnimationClip{name=name,frameRate=24};
            var targets=motor.Skin.GetComponentsInChildren<Transform>(true).GroupBy(t=>t.name).ToDictionary(g=>g.Key,g=>g.First());
            foreach(var binding in AnimationUtility.GetCurveBindings(source))
            {
                var mapped=binding;string leaf=binding.path.Split('/').Last();
                if(targets.TryGetValue(leaf,out var bone))mapped.path=AnimationUtility.CalculateTransformPath(bone,motor.Skin.transform);
                else if(binding.propertyName.StartsWith("blendShape."))mapped.path=AnimationUtility.CalculateTransformPath(motor.Skin.GetComponentsInChildren<SkinnedMeshRenderer>().First(r=>r.name=="Mood_body").transform,motor.Skin.transform);
                else continue;
                AnimationUtility.SetEditorCurve(result,mapped,AnimationUtility.GetEditorCurve(source,binding));
            }
            string path=Folder+"/ContactAnimations/"+name+".anim";var existing=AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            if(existing==null)AssetDatabase.CreateAsset(result,path);else {EditorUtility.CopySerialized(result,existing);result=existing;}
            if(AnimationUtility.GetCurveBindings(result).Length<20)throw new Exception("Missing contact curves "+name);
            return result;
        }
        actor.LanternClip=clips.First(c=>c.name=="Lantern");actor.DoorClip=clips.First(c=>c.name=="Door");actor.TeleportClip=clips.First(c=>c.name=="Teleport");actor.HideLogClip=clips.First(c=>c.name=="HideLog");actor.GrassClip=clips.First(c=>c.name=="Grass");
        actor.MotionData=AssetDatabase.LoadAssetAtPath<TextAsset>(Folder+"/ContactAnimations/timeline.json");motor.LanternPose=actor.LanternClip;
        var contactModel=UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(ClipPath),motor.transform,false);contactModel.name="Rubine · poses Blender exactes";
        var newBody=contactModel.GetComponentInChildren<SkinnedMeshRenderer>();
        var oldBody=motor.Skin.GetComponentsInChildren<SkinnedMeshRenderer>().First(r=>r.name=="Mood_body");
        var bones=contactModel.GetComponentsInChildren<Transform>(true).GroupBy(t=>t.name).ToDictionary(g=>g.Key,g=>g.First());
        newBody.name="ContactBody";newBody.sharedMaterials=oldBody.sharedMaterials;newBody.updateWhenOffscreen=true;actor.ContactBody=newBody;
        actor.NativeRenderers=motor.Skin.GetComponentsInChildren<Renderer>(true);
        foreach(var head in actor.NativeRenderers.OfType<SkinnedMeshRenderer>().Where(r=>r.name=="Mood_neutral"))
        {
            var copy=UnityEngine.Object.Instantiate(head.gameObject,contactModel.transform,false).GetComponent<SkinnedMeshRenderer>();copy.name=head.name;copy.bones=head.bones.Select(b=>bones[b.name]).ToArray();copy.rootBone=bones[head.rootBone.name];copy.updateWhenOffscreen=true;
        }
        actor.ContactRig=contactModel.GetComponent<Animator>();actor.ContactRig.applyRootMotion=false;actor.ContactRig.cullingMode=AnimatorCullingMode.AlwaysAnimate;
        actor.ContactRenderers=contactModel.GetComponentsInChildren<Renderer>();foreach(var r in actor.ContactRenderers)r.enabled=false;
        var torch=new GameObject("Torche portée · bras levé");torch.transform.SetParent(motor.transform,false);RubineInteractionReview.PropModel("Torch",torch.transform,.63f);actor.Torch=torch;
        foreach(var renderer in torch.GetComponentsInChildren<Renderer>())
        {
            var mat=new Material(renderer.sharedMaterial);mat.shader=Shader.Find("MereGrand/TorchSourceFlame");
            var bounds=renderer.GetComponent<MeshFilter>().sharedMesh.bounds;mat.SetFloat("_FlameBase",bounds.min.y+bounds.size.y*.69f);mat.SetFloat("_FlameHeight",bounds.size.y*.31f);
            string path=Folder+"/ContactAnimations/Flame.mat";var prior=AssetDatabase.LoadAssetAtPath<Material>(path);if(prior==null)AssetDatabase.CreateAsset(mat,path);else {EditorUtility.CopySerialized(mat,prior);mat=prior;}
            renderer.sharedMaterial=mat;
        }
        var flame=new GameObject("Lueur animée").AddComponent<Light>();flame.transform.SetParent(torch.transform,false);flame.transform.localPosition=Vector3.up*.56f;flame.type=LightType.Point;flame.range=5;flame.intensity=2.7f;flame.color=new Color(1,.5f,.13f);actor.TorchLight=flame;
        actor.DoorPivot=Point("Porte · support neuf",new Vector3(-.6f,0,1));actor.DoorPivot.rotation=Quaternion.Euler(0,90,0);
        var door=GameObject.CreatePrimitive(PrimitiveType.Cube);door.name="Battant technique neuf";door.transform.SetParent(actor.DoorPivot,false);door.transform.localPosition=new Vector3(.55f,.925f,0);door.transform.localScale=new Vector3(1.1f,1.85f,.07f);
        actor.DoorHandle=Point("Poignée",Vector3.zero);actor.DoorHandle.SetParent(actor.DoorPivot,false);actor.DoorHandle.localPosition=new Vector3(.92f,.96f,.07f);
        actor.HideOrigin=Point("Approche tronc cachette",new Vector3(-3,0,3));var hideRoot=Point("Tronc cachette · debout",new Vector3(-3,0,4.25f));RubineInteractionReview.PropModel("HideLog",hideRoot,1.95f);hideRoot.rotation=Quaternion.Euler(0,-90,0);
        void Wall(Vector3 position,Vector3 size){var g=new GameObject("Volume solide · ouverture préservée");g.transform.SetParent(hideRoot,false);g.transform.localPosition=position;g.AddComponent<BoxCollider>().size=size;}
        Wall(new Vector3(.55f,.825f,0),new Vector3(.2f,1.65f,1.3f));Wall(new Vector3(0,.825f,.6f),new Vector3(1.3f,1.65f,.2f));Wall(new Vector3(0,.825f,-.6f),new Vector3(1.3f,1.65f,.2f));
        actor.TeleportOrigin=Point("Approche tronc transport",new Vector3(3,0,5));var firstTree=Point("Tronc transport · debout",new Vector3(3,0,6.05f));RubineInteractionReview.PropModel("SlideLog",firstTree,1.75f);var firstCollider=firstTree.gameObject.AddComponent<CapsuleCollider>();firstCollider.center=Vector3.up*.875f;firstCollider.height=1.75f;firstCollider.radius=.65f;
        actor.TeleportDestination=Point("Arrivée distante",new Vector3(15,0,-7));var secondTree=Point("Second tronc transport · debout",new Vector3(15,0,-7));RubineInteractionReview.PropModel("SlideLog",secondTree,1.75f);var secondCollider=secondTree.gameObject.AddComponent<CapsuleCollider>();secondCollider.center=Vector3.up*.875f;secondCollider.height=1.75f;secondCollider.radius=.65f;
        actor.GrassOrigin=Point("Approche herbes",new Vector3(-3,0,-3));BuildGrass(actor.GrassOrigin.position+Vector3.forward*1.1f);
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),Folder+"/Validation_Rubine_Contacts_Corriges.unity");AssetDatabase.SaveAssets();Debug.Log("RUBINE_CONTACT_SCENE_OK sourceClips=5 gripBlendshapes="+newBody.sharedMesh.blendShapeCount);
    }
    static ModelImporterClipAnimation Take(string name,int a,int b)=>new ModelImporterClipAnimation{name=name,firstFrame=a,lastFrame=b,loopTime=false,lockRootPositionXZ=true,lockRootHeightY=true,lockRootRotation=true,keepOriginalPositionY=true,keepOriginalPositionXZ=true,keepOriginalOrientation=true,heightFromFeet=true};
    static void BuildGrass(Vector3 center)
    {
        var vertices=new Vector3[180*4];var indices=new int[180*6];
        for(int i=0;i<180;i++){float a=i*2.399963f,r=Mathf.Sqrt(i/180f)*.85f,x=r*Mathf.Cos(a),z=r*Mathf.Sin(a),h=1.15f+.35f*(.5f+.5f*Mathf.Sin(i*4.1f));int k=i*4,j=i*6;
            vertices[k]=new Vector3(x-.035f,0,z);vertices[k+1]=new Vector3(x+.035f,0,z);vertices[k+2]=new Vector3(x+.09f,h*.65f,z);vertices[k+3]=new Vector3(x+.16f,h,z);
            indices[j]=k;indices[j+1]=k+1;indices[j+2]=k+2;indices[j+3]=k;indices[j+4]=k+2;indices[j+5]=k+3;}
        var mesh=new Mesh{name="Herbes neuves de contrôle"};mesh.vertices=vertices;mesh.triangles=indices;mesh.RecalculateNormals();
        string p=Folder+"/ContactAnimations/Grass.asset";var prior=AssetDatabase.LoadAssetAtPath<Mesh>(p);if(prior==null)AssetDatabase.CreateAsset(mesh,p);else{EditorUtility.CopySerialized(mesh,prior);mesh=prior;}
        var go=new GameObject("Herbes hautes · support neuf");go.transform.position=center;go.AddComponent<MeshFilter>().sharedMesh=mesh;
        string mp=Folder+"/ContactAnimations/Grass.mat";var mat=AssetDatabase.LoadAssetAtPath<Material>(mp);if(mat==null){mat=new Material(Shader.Find("MereGrand/PelerineReference"));AssetDatabase.CreateAsset(mat,mp);}mat.color=new Color(.16f,.3f,.09f);mat.SetFloat("_MetallicFactor",0);mat.SetFloat("_RoughnessFactor",1);EditorUtility.SetDirty(mat);go.AddComponent<MeshRenderer>().sharedMaterial=mat;
    }
    static int wait,frame,last=-1;static RubineContactInteractions actor;static RubineLocomotionMotor motor;static bool visitedTransit,returnedMap;static Camera camera;static RenderTexture target;static Texture2D pixels;
    public static void Verify(){Build();SessionState.SetBool("RubineContactVerify",true);EditorApplication.update+=Tick;EditorApplication.isPlaying=true;}
    public static void VerifyGrip(){SessionState.SetBool("RubineGripOnly",true);Verify();}
    [InitializeOnLoadMethod]static void Resume(){if(SessionState.GetBool("RubineContactVerify",false))EditorApplication.update+=Tick;}
    static void Place(Vector3 position){var cc=motor.GetComponent<CharacterController>();cc.enabled=false;motor.transform.position=position;cc.enabled=true;Physics.SyncTransforms();}
    static void Check(bool value,string message){if(!value)throw new Exception(message);}
    static void Tick()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling || ++wait<25 || Time.frameCount==last)return;last=Time.frameCount;
        try
        {
            if(actor==null){actor=UnityEngine.Object.FindFirstObjectByType<RubineContactInteractions>();motor=actor.Motor;actor.DrivenExternally=true;motor.DrivenExternally=true;camera=new GameObject("Contacts QA").AddComponent<Camera>();camera.CopyFrom(motor.ViewCamera);target=new RenderTexture(960,640,24);camera.targetTexture=target;pixels=new Texture2D(960,640,TextureFormat.RGB24,false);}
            if(frame==5){Place(new Vector3(-5,0,-3));actor.ToggleTorch();}
            if(frame==70){Check(actor.TorchOn,"Lamp failed");Place(new Vector3(0,0,0));actor.Interact();}
            if(frame==55 && SessionState.GetBool("RubineGripOnly",false))
            {
                var mesh=actor.ContactBody.sharedMesh;int fingers=mesh.GetBlendShapeIndex("Prise_Left"),thumb=mesh.GetBlendShapeIndex("Opposition_Pouce_Left");
                Check(fingers>=0 && thumb>=0,"Missing grip shapes");
                Check(actor.ContactBody.GetBlendShapeWeight(fingers)>99 && actor.ContactBody.GetBlendShapeWeight(thumb)>99,"Grip animation did not close");
                var hand=actor.ContactRig.GetComponentsInChildren<Transform>().First(t=>t.name.EndsWith("LeftHand"));
                var forearm=actor.ContactRig.GetComponentsInChildren<Transform>().First(t=>t.name.EndsWith("LeftForeArm"));
                int handIndex=Array.IndexOf(actor.ContactBody.bones,hand),forearmIndex=Array.IndexOf(actor.ContactBody.bones,forearm);
                var bindHand=mesh.bindposes[handIndex];
                var restWrist=bindHand.inverse.MultiplyPoint3x4(Vector3.zero);var restElbow=mesh.bindposes[forearmIndex].inverse.MultiplyPoint3x4(Vector3.zero);
                var palmAxisInHand=bindHand.MultiplyVector(restWrist-restElbow).normalized;
                float wristAngle=Vector3.Angle(hand.position-forearm.position,hand.TransformDirection(palmAxisInHand));
                Check(wristAngle<2,"Wrist deviation: "+wristAngle);
                var allBones=actor.ContactRig.GetComponentsInChildren<Transform>();var anchor=allBones.First(t=>t.name=="TorchGripAnchor");var up=(allBones.First(t=>t.name=="TorchGripUp").position-anchor.position).normalized;var forward=(allBones.First(t=>t.name=="TorchGripForward").position-anchor.position).normalized;var right=Vector3.Cross(up,forward).normalized;
                var baked=new Mesh();actor.ContactBody.BakeMesh(baked);
                for(int mapping=0;mapping<3;mapping++)
                {
                    int mode=mapping;var tr=actor.ContactBody.transform;
                    var points=baked.vertices.Select(v=>(mode==0?tr.TransformPoint(v):mode==1?tr.position+tr.rotation*v:tr.TransformPoint(Vector3.Scale(v,tr.lossyScale)))-anchor.position).Where(d=>d.magnitude<.16f).Select(d=>new[]{Vector3.Dot(d,right),Vector3.Dot(d,up),Vector3.Dot(d,forward)}).ToArray();
                    File.WriteAllText(Path.Combine(Environment.GetEnvironmentVariable("RUBINE_CONTACT_OUTPUT"),"unity-cloud-"+mapping+".csv"),string.Join("\n",points.Select(p=>string.Join(",",p.Select(v=>v.ToString(System.Globalization.CultureInfo.InvariantCulture))))));
                    Debug.Log("CLOUD_MAPPING "+mapping+" count="+points.Length+" scale="+tr.lossyScale+" bounds="+baked.bounds);
                }
                Debug.Log("GRIP_FRAME_WEIGHTS "+mesh.GetBlendShapeFrameWeight(fingers,0)+" "+mesh.GetBlendShapeFrameWeight(thumb,0));
                camera.orthographic=true;camera.orthographicSize=.25f;camera.transform.position=hand.position+new Vector3(.55f,.4f,.8f);camera.transform.LookAt(hand.position+Vector3.right*.08f);
                camera.Render();RenderTexture.active=target;pixels.ReadPixels(new Rect(0,0,960,640),0,0);pixels.Apply();RenderTexture.active=null;
                File.WriteAllBytes(Path.Combine(Environment.GetEnvironmentVariable("RUBINE_CONTACT_OUTPUT"),"unity-prise-detail.png"),pixels.EncodeToPNG());
                Debug.Log("RUBINE_GRIP_VERIFY_OK fingers=100 thumb=100 readable="+mesh.isReadable+" shapes="+mesh.blendShapeCount+" wristDegrees="+wristAngle);
                SessionState.SetBool("RubineGripOnly",false);SessionState.SetBool("RubineContactVerify",false);EditorApplication.Exit(0);return;
            }
            if(frame==175){Check(actor.DoorOpen,"Door failed");Place(actor.HideOrigin.position);actor.Interact();}
            if(frame==280){Check(actor.Hidden && !actor.VisibleToOpponent,"Log hide failed");actor.Interact();}
            if(frame==385){Check(!actor.Hidden && !actor.Busy,"Hide exit failed");Place(actor.GrassOrigin.position);actor.Interact();}
            if(frame==490){Check(actor.Hidden && !actor.VisibleToOpponent,"Grass hide failed");actor.Interact();}
            if(frame==595){Place(actor.TeleportOrigin.position);Check(actor.BeginTeleport(),"Transport refused");}
            actor.Tick(1f/30);motor.Tick(Vector2.zero,1f/30);Physics.SyncTransforms();
            if(frame==125)
            {
                float foot=actor.VisualFootHeight;
                Check(foot>-.03f && foot<.3f,"Foot grounding failed: "+foot);
            }
            if(actor.InTransitScene)visitedTransit=true;else if(visitedTransit)returnedMap=true;
            if(frame%35==20){camera.transform.position=motor.transform.position+new Vector3(2.5f,2,4);camera.transform.LookAt(motor.transform.position+Vector3.up*.9f);camera.Render();RenderTexture.active=target;pixels.ReadPixels(new Rect(0,0,960,640),0,0);pixels.Apply();RenderTexture.active=null;var output=Environment.GetEnvironmentVariable("RUBINE_CONTACT_OUTPUT");Directory.CreateDirectory(output);File.WriteAllBytes(Path.Combine(output,"unity-contact-"+frame+".png"),pixels.EncodeToPNG());}
            if(++frame<855)return;Check(actor.CompletedTrips==1 && visitedTransit && returnedMap,"Transport sequence failed");Check(Vector3.Distance(actor.transform.position,actor.TeleportDestination.position)<2.5f,"Wrong distant exit");
            Debug.Log("RUBINE_CONTACT_VERIFY_OK door=True lamp=True logHide=True grassHide=True transitScene=True distantExit=True frames="+frame);SessionState.SetBool("RubineContactVerify",false);EditorApplication.Exit(0);
        }catch(Exception e){Debug.LogException(e);SessionState.SetBool("RubineContactVerify",false);EditorApplication.Exit(1);}
    }
}
