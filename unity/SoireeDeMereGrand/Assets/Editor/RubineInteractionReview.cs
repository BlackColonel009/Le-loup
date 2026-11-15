using System;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

public static class RubineInteractionReview
{
    const string Folder="Assets/QualityReview/RubineInteractions";
    [Serializable] class Catalog { public Prop[] items; }
    [Serializable] class Prop { public string name; public Map[] maps; public Mat[] materials; }
    [Serializable] class Map { public string file,sha256; }
    [Serializable] class Mat { public string albedo,normal,mr;public float[] color;public float metallic,roughness,normalScale; }
    internal static GameObject PropModel(string name,Transform parent,float length)
    {
        var item=JsonUtility.FromJson<Catalog>(File.ReadAllText(Folder+"/props.json")).items.First(p=>p.name==name);
        foreach(var map in item.maps)
        {
            string p=Folder+"/"+map.file;
            using(var sha=SHA256.Create())if(BitConverter.ToString(sha.ComputeHash(File.ReadAllBytes(p))).Replace("-","").ToLowerInvariant()!=map.sha256)throw new Exception("Changed native texture "+p);
            var importer=(TextureImporter)AssetImporter.GetAtPath(p);
            importer.textureCompression=TextureImporterCompression.Uncompressed;importer.crunchedCompression=false;importer.maxTextureSize=8192;
            importer.npotScale=TextureImporterNPOTScale.None;importer.mipmapEnabled=false;
            importer.textureType=item.materials.Any(m=>m.normal==map.file)?TextureImporterType.NormalMap:TextureImporterType.Default;
            importer.sRGBTexture=item.materials.Any(m=>m.albedo==map.file);importer.SaveAndReimport();
        }
        var imp=(ModelImporter)AssetImporter.GetAtPath(Folder+"/"+name+".fbx");imp.materialImportMode=ModelImporterMaterialImportMode.None;
        imp.meshCompression=ModelImporterMeshCompression.Off;imp.optimizeMeshPolygons=false;imp.optimizeMeshVertices=false;imp.importNormals=ModelImporterNormals.Import;imp.SaveAndReimport();
        var go=UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(Folder+"/"+name+".fbx"),parent,false);
        var mats=item.materials.Select((m,i)=>{
            string p=Folder+"/"+name+i+".mat";var mat=AssetDatabase.LoadAssetAtPath<Material>(p);
            if(mat==null){mat=new Material(Shader.Find("MereGrand/PelerineReference"));AssetDatabase.CreateAsset(mat,p);}
            mat.SetTexture("_MainTex",AssetDatabase.LoadAssetAtPath<Texture2D>(Folder+"/"+m.albedo));
            mat.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>(Folder+"/"+m.normal));
            mat.SetTexture("_MetallicRoughness",AssetDatabase.LoadAssetAtPath<Texture2D>(Folder+"/"+m.mr));
            mat.SetColor("_Color",new Color(m.color[0],m.color[1],m.color[2],m.color[3]));
            mat.SetFloat("_MetallicFactor",m.metallic);mat.SetFloat("_RoughnessFactor",m.roughness);mat.SetFloat("_NormalScale",m.normalScale);EditorUtility.SetDirty(mat);return mat;
        }).ToArray();
        var renderers=go.GetComponentsInChildren<Renderer>();foreach(var r in renderers)r.sharedMaterials=mats;
        Bounds Bounds(){var b=renderers[0].bounds;foreach(var r in renderers)b.Encapsulate(r.bounds);return b;}
        var bounds=Bounds();
        bounds=Bounds();float scale=length/bounds.size.y;go.transform.localScale*=scale;
        bounds=Bounds();go.transform.position+=parent.position-new Vector3(bounds.center.x,bounds.min.y,bounds.center.z);
        return go;
    }
    static Transform Point(string name,Vector3 p){var g=new GameObject(name);g.transform.position=p;return g.transform;}
    static GameObject Block(string name,Transform parent,Vector3 position,Vector3 size)
    {
        var g=GameObject.CreatePrimitive(PrimitiveType.Cube);g.name=name;g.transform.SetParent(parent,false);g.transform.localPosition=position;g.transform.localScale=size;return g;
    }
    // Rejected V1: no menu; use RubineContactReview for the authored animations.
    public static void Build()
    {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        EditorSceneManager.OpenScene("Assets/QualityReview/RubineMoods/Validation_Rubine_Humeurs.unity");
        var motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
        UnityEngine.Object.DestroyImmediate(motor.GetComponent<RubineMoodReviewControls>());
        var interaction=motor.gameObject.AddComponent<RubineInteractions>();interaction.Motor=motor;
        interaction.Controls=UnityEngine.Object.FindFirstObjectByType<UIDocument>();
        AnimationClip Clip(string name)=>AssetDatabase.LoadAllAssetsAtPath("Assets/QualityReview/RubineLocomotion/Rubine.fbx").OfType<AnimationClip>().First(c=>c.name==name || c.name.Contains("|"+name+"|"));
        motor.InteractionClip=Clip("Female_Crouch_Pick_Throw_Forward");motor.DoorGesture=Clip("open_door");interaction.DoorClip=motor.DoorGesture;
        var grip=new GameObject("Torche · nouvelle source fournie");
        grip.transform.SetParent(motor.transform,false);
        PropModel("Torch",grip.transform,.62f);grip.transform.localPosition=new Vector3(0,.015f,.02f);
        grip.transform.localRotation=Quaternion.identity;interaction.Torch=grip;
        var lamp=new GameObject("Lumière locale torche").AddComponent<Light>();lamp.transform.SetParent(grip.transform,false);lamp.transform.localPosition=Vector3.up*.55f;
        lamp.type=LightType.Point;lamp.color=new Color(1,.58f,.18f);lamp.intensity=2.8f;lamp.range=5;lamp.shadows=LightShadows.Soft;interaction.TorchLight=lamp;
        interaction.DoorPivot=Point("Porte technique · pivot",new Vector3(2,0,2));interaction.DoorCenter=Point("Centre du passage",new Vector3(3,0,2));
        interaction.DoorCollider=Block("Battant neutre de test",interaction.DoorPivot,new Vector3(1,1.1f,0),new Vector3(2,2.2f,.12f)).GetComponent<Collider>();
        interaction.HideEntry=Point("Entrée cachette",new Vector3(-3,0,2));interaction.HideInside=Point("Intérieur cachette",new Vector3(-3,0,4));interaction.HideExit=Point("Sortie cachette",new Vector3(-3,0,1.7f));
        PropModel("HideLog",Point("Nouveau tronc cachette",new Vector3(-3,0,4)),4);
        interaction.SlideEntry=Point("Entrée glissade",new Vector3(3,0,5.4f));interaction.SlideExit=Point("Sortie glissade",new Vector3(3,0,10.6f));
        PropModel("SlideLog",Point("Nouveau tronc glissade",new Vector3(3,0,8)),4);
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),Folder+"/Validation_Rubine_Interactions.unity");AssetDatabase.SaveAssets();
        Debug.Log("RUBINE_INTERACTIONS_SCENE_OK");
    }
    static int waiting,frame,last=-1;static RubineInteractions actor;static RubineLocomotionMotor motor;static Camera camera;static RenderTexture target;static Texture2D pixels;
    static Vector3 beforeSlide;
    static void Position(Vector3 p){var cc=motor.GetComponent<CharacterController>();cc.enabled=false;motor.transform.position=p;cc.enabled=true;Physics.SyncTransforms();}
    public static void Verify(){Build();SessionState.SetBool("RubineInteractionsVerify",true);EditorApplication.update+=Tick;EditorApplication.isPlaying=true;}
    [InitializeOnLoadMethod] static void Resume(){if(SessionState.GetBool("RubineInteractionsVerify",false))EditorApplication.update+=Tick;}
    static void Check(bool ok,string message){if(!ok)throw new Exception(message);}
    static void Tick()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling || ++waiting<25 || last==Time.frameCount)return;last=Time.frameCount;
        try
        {
            if(actor==null)
            {
                actor=UnityEngine.Object.FindFirstObjectByType<RubineInteractions>();motor=actor.Motor;actor.DrivenExternally=true;motor.DrivenExternally=true;
                camera=new GameObject("Caméra de vérification").AddComponent<Camera>();camera.CopyFrom(motor.ViewCamera);target=new RenderTexture(960,640,24);pixels=new Texture2D(960,640,TextureFormat.RGB24,false);camera.targetTexture=target;
            }
            if(frame==5){actor.ToggleTorch();Check(actor.TorchOn,"Torch failed");}
            if(frame==20)Check(actor.TorchOn && actor.Torch.activeInHierarchy,"Torch switched off during movement");
            if(frame==50){Position(new Vector3(3,0,.5f));Check(actor.UseDoor(),"Open door refused");}
            if(frame==115){Check(actor.DoorOpen,"Door not open");Position(actor.DoorCenter.position);Check(!actor.UseDoor(),"Door closed through actor");Position(new Vector3(3,0,.5f));Check(actor.UseDoor(),"Close door refused");}
            if(frame==180){Check(!actor.DoorOpen,"Door not closed");Position(actor.HideEntry.position);Check(actor.EnterHideout(),"Hide refused");Check(!actor.TorchOn,"Hidden torch leak");}
            if(frame==200){Check(actor.Hidden,"Not hidden");Check(!motor.Skin.GetComponentsInChildren<Renderer>().Any(r=>r.enabled),"Hidden render leak");Check(actor.LeaveHideout(),"Exit hide refused");}
            if(frame==220){Position(actor.SlideEntry.position);Check(actor.BeginSlide(),"Slide refused");beforeSlide=motor.transform.position;}
            motor.Tick(frame<45?Vector2.up:Vector2.zero,1f/30);actor.Tick(1f/30);Physics.SyncTransforms();
            if(frame==240)Check(Vector3.Distance(beforeSlide,motor.transform.position)>1,"Slide did not progress");
            if(frame==260){Check(actor.SlidesCompleted==1 && !motor.InteractionLocked,"Slide did not finish");Check(Vector3.Distance(motor.transform.position,actor.SlideExit.position)<.1f,"Slide endpoint mismatch");}
            if(frame==270){Check(actor.BeginSlide(true),"Reverse slide refused");}
            if(frame%30==10)
            {
                camera.transform.position=motor.transform.position+new Vector3(5,5,7);camera.transform.LookAt(motor.transform.position+Vector3.up*.9f);
                camera.Render();RenderTexture.active=target;pixels.ReadPixels(new Rect(0,0,960,640),0,0);pixels.Apply();RenderTexture.active=null;
                string output=Environment.GetEnvironmentVariable("RUBINE_INTERACTION_OUTPUT");Directory.CreateDirectory(output);File.WriteAllBytes(Path.Combine(output,"interaction-"+frame+".png"),pixels.EncodeToPNG());
            }
            if(++frame<320)return;
            Check(actor.SlidesCompleted==2,"Reverse slide incomplete");
            Debug.Log("RUBINE_INTERACTIONS_VERIFY_OK torch=True door=True hidden=True slides=2 frames="+frame);
            SessionState.SetBool("RubineInteractionsVerify",false);EditorApplication.Exit(0);
        }
        catch(Exception e){SessionState.SetBool("RubineInteractionsVerify",false);Debug.LogException(e);EditorApplication.Exit(1);}
    }
}
