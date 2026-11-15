using System;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class RubineMoodReview
{
    const string Folder="Assets/QualityReview/RubineMoods";
    [Serializable] class Manifest { public Entry[] items; public int totalTriangles; }
    [Serializable] class Entry { public string key; public int triangles; public Mat[] materials; }
    [Serializable] class Mat { public string name; public Maps maps; public float[] color; public float metallic,roughness,normalScale; }
    [Serializable] class Maps { public Map albedo,normal,metallicRoughness; }
    [Serializable] class Map { public string path,sha256; public int width,height; }
    static Manifest Read()=>JsonUtility.FromJson<Manifest>(File.ReadAllText(Folder+"/manifest.json"));
    static Texture2D Texture(Map map,bool normal,bool color)
    {
        if(map==null)return null;
        string path=Folder+"/"+map.path;
        using(var sha=SHA256.Create())if(BitConverter.ToString(sha.ComputeHash(File.ReadAllBytes(path))).Replace("-","").ToLowerInvariant()!=map.sha256)throw new Exception("Texture bytes changed "+path);
        var imp=(TextureImporter)AssetImporter.GetAtPath(path);
        imp.textureType=normal?TextureImporterType.NormalMap:TextureImporterType.Default;
        imp.textureCompression=TextureImporterCompression.Uncompressed;imp.crunchedCompression=false;
        imp.maxTextureSize=8192;imp.npotScale=TextureImporterNPOTScale.None;imp.mipmapEnabled=false;imp.sRGBTexture=color;
        imp.SaveAndReimport();
        var tex=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        if(tex.width!=map.width || tex.height!=map.height)throw new Exception("Texture resized "+path);
        return tex;
    }
    [MenuItem("Mère-grand/Validation graphique/10 — Rubine · humeurs")]
    public static void Build()
    {
        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        var imp=(ModelImporter)AssetImporter.GetAtPath(Folder+"/RubineMoods.fbx");
        imp.animationType=ModelImporterAnimationType.Human;imp.avatarSetup=ModelImporterAvatarSetup.CreateFromThisModel;
        imp.importAnimation=false;imp.materialImportMode=ModelImporterMaterialImportMode.None;
        imp.meshCompression=ModelImporterMeshCompression.Off;imp.optimizeMeshVertices=false;imp.optimizeMeshPolygons=false;
        imp.weldVertices=false;imp.optimizeBones=false;imp.optimizeGameObjects=false;
        imp.importNormals=ModelImporterNormals.Import;imp.SaveAndReimport();
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(Folder+"/RubineMoods.fbx");
        var avatar=AssetDatabase.LoadAllAssetsAtPath(Folder+"/RubineMoods.fbx").OfType<Avatar>().First();
        if(!avatar.isValid || !avatar.isHuman)throw new Exception("Mood humanoid invalid");
        EditorSceneManager.OpenScene("Assets/QualityReview/RubineLocomotion/Validation_Rubine_Ramassage.unity");
        var motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
        var old=motor.Skin.gameObject;
        var model=UnityEngine.Object.Instantiate(prefab,old.transform.parent,false);model.name="Rubine · humeurs fournies";
        motor.Skin=model.GetComponent<Animator>();UnityEngine.Object.DestroyImmediate(old);
        motor.Skin.cullingMode=AnimatorCullingMode.AlwaysAnimate;
        motor.Death=AssetDatabase.LoadAllAssetsAtPath("Assets/QualityReview/RubineLocomotion/Rubine.fbx").OfType<AnimationClip>().First(c=>c.name.Contains("Strangled_and_Fall_Forward"));
        var mood=model.AddComponent<RubineMoodController>();
        var list=new System.Collections.Generic.List<RubineMoodController.Variant>();
        foreach(var entry in Read().items)
        {
            var renderer=model.GetComponentsInChildren<Renderer>(true).First(r=>r.name=="Mood_"+entry.key);
            renderer.sharedMaterials=entry.materials.Select(m=>{
                var mat=new Material(Shader.Find("MereGrand/PelerineReference"));
                mat.SetTexture("_MainTex",Texture(m.maps.albedo,false,true));
                mat.SetTexture("_BumpMap",Texture(m.maps.normal,true,false));
                mat.SetTexture("_MetallicRoughness",Texture(m.maps.metallicRoughness,false,false));
                mat.SetColor("_Color",new Color(m.color[0],m.color[1],m.color[2],m.color[3]));
                mat.SetFloat("_MetallicFactor",m.metallic);mat.SetFloat("_RoughnessFactor",m.roughness);mat.SetFloat("_NormalScale",m.normalScale);
                string path=Folder+"/"+m.name+".mat";
                var existing=AssetDatabase.LoadAssetAtPath<Material>(path);
                if(existing==null)AssetDatabase.CreateAsset(mat,path);else {EditorUtility.CopySerialized(mat,existing);UnityEngine.Object.DestroyImmediate(mat);mat=existing;}
                return mat;
            }).ToArray();
            if(entry.key!="body")list.Add(new RubineMoodController.Variant {Mood=(RubineMoodController.Mood)Enum.Parse(typeof(RubineMoodController.Mood),entry.key,true),Renderer=renderer});
        }
        mood.Variants=list.ToArray();mood.Apply(RubineMoodController.Mood.Neutral);
        motor.gameObject.AddComponent<RubineMoodReviewControls>().Moods=mood;
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(),Folder+"/Validation_Rubine_Humeurs.unity");
        AssetDatabase.SaveAssets();Debug.Log("RUBINE_MOOD_SCENE_OK trianglesStored="+Read().totalTriangles);
    }
    static int waiting,frame,lastFrame=-1;
    static RubineLocomotionMotor motor;
    static RubineMoodController moods;
    static RubinePickupCollector pickup;
    static Quaternion initialLeg;
    static float legMotion;
    static Camera camera;
    static RenderTexture target;
    static Texture2D pixels;
    public static void Verify()
    {
        Build();SessionState.SetBool("RubineMoodVerify",true);
        EditorApplication.update+=Tick;EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod] static void Resume(){if(SessionState.GetBool("RubineMoodVerify",false))EditorApplication.update+=Tick;}
    static void Tick()
    {
        if(!EditorApplication.isPlaying || EditorApplication.isCompiling || ++waiting<25)return;
        if(Time.frameCount==lastFrame)return;lastFrame=Time.frameCount;
        try
        {
            if(motor==null)
            {
                motor=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();motor.DrivenExternally=true;
                moods=motor.GetComponentInChildren<RubineMoodController>();moods.AutomaticBlink=false;
                pickup=motor.GetComponent<RubinePickupCollector>();pickup.DrivenExternally=true;
                initialLeg=motor.Skin.GetBoneTransform(HumanBodyBones.LeftUpperLeg).localRotation;
                camera=new GameObject("Caméra visages Unity").AddComponent<Camera>();camera.CopyFrom(motor.ViewCamera);
                target=new RenderTexture(900,900,24);pixels=new Texture2D(900,900,TextureFormat.RGB24,false);camera.targetTexture=target;
            }
            motor.Tick(frame<140?Vector2.up:Vector2.zero,1f/30);Physics.SyncTransforms();pickup.Tick();
            legMotion=Mathf.Max(legMotion,Quaternion.Angle(initialLeg,motor.Skin.GetBoneTransform(HumanBodyBones.LeftUpperLeg).localRotation));
            if(frame==20)moods.SetVisibleThreat(true);
            if(frame==40){moods.SetVisibleThreat(false);moods.SetStamina(.1f);}
            if(frame==60)moods.NotifyDamage();
            if(frame==61 && moods.Current!=RubineMoodController.Mood.Pain)throw new Exception("Damage priority failed");
            if(frame==80){moods.ResetState();moods.NotifyHappy(20);}
            if(frame==160){moods.SetAlive(false);moods.NotifyDamage();if(moods.Current!=RubineMoodController.Mood.Dead)throw new Exception("Death priority failed");}
            int reviveFrame=162+Mathf.CeilToInt(motor.Death.length*30);
            if(frame==reviveFrame)
            {
                if(motor.DeathProgress<.99f)throw new Exception("Death clip did not complete");
                moods.ResetState();
            }
            if(frame%20==1)
            {
                if(moods.Variants.Count(v=>v.Renderer.enabled)!=1)throw new Exception("More than one active head");
                camera.transform.position=motor.transform.position+new Vector3(0,1.3f,3);
                camera.transform.LookAt(motor.transform.position+Vector3.up*1.1f);
                camera.Render();RenderTexture.active=target;pixels.ReadPixels(new Rect(0,0,900,900),0,0);pixels.Apply();RenderTexture.active=null;
                string output=Environment.GetEnvironmentVariable("RUBINE_MOOD_OUTPUT");
                Directory.CreateDirectory(output);File.WriteAllBytes(Path.Combine(output,"unity-"+frame+"-"+moods.Current+".png"),pixels.EncodeToPNG());
            }
            if(++frame<reviveFrame+20)return;
            if(legMotion<15 || pickup.Count!=3)throw new Exception("Movement or pickup failed "+legMotion+" count="+pickup.Count);
            Debug.Log("RUBINE_MOOD_VERIFY_OK states="+moods.Changes+" legMotion="+legMotion+" pickups="+pickup.Count+" frames="+frame);
            SessionState.SetBool("RubineMoodVerify",false);EditorApplication.Exit(0);
        }
        catch(Exception e){SessionState.SetBool("RubineMoodVerify",false);Debug.LogException(e);EditorApplication.Exit(1);}
    }
}
