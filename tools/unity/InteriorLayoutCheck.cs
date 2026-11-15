using System;
using System.Collections;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

[InitializeOnLoad]
public static class InteriorLayoutCheck
{
    private static DomainePrototype scene;
    private static CharacterController actor;
    private static int stage;
    private static double started;
    private static bool ticking;
    static InteriorLayoutCheck(){EditorApplication.playModeStateChanged+=State;}
    public static void Run(){SessionState.SetBool("InteriorLayoutCheck",true);EditorSceneManager.OpenScene("Assets/DomainePrototype.unity");EditorApplication.isPlaying=true;}
    private static void State(PlayModeStateChange state){if(state!=PlayModeStateChange.EnteredPlayMode || !SessionState.GetBool("InteriorLayoutCheck",false))return;scene=UnityEngine.Object.FindAnyObjectByType<DomainePrototype>();started=EditorApplication.timeSinceStartup;stage=0;EditorApplication.update+=Tick;}
    private static void Tick()
    {
        if(ticking || !EditorApplication.isPlaying)return;ticking=true;
        try{
            if(EditorApplication.timeSinceStartup-started>60)throw new Exception("Interior traversal timeout, stage "+stage+" at "+(actor==null?Vector3.zero:actor.transform.position));
            if(stage==0 && Time.timeSinceLevelLoad>.5f){
                Call("Teleport",0);actor=Get<CharacterController>("rubine");
                Require(Get<IList>("councilSeats").Count==20,"Twenty council seats");
                Capture("rez-de-chaussee",0,8,true);
                Capture("grenier",3.2f,10,false);
                Capture("sous-sol",-3.2f,9,false);
                Relocate(new Vector3(40.7f,0,14.9f));stage=1;
            }else if(stage==1){
                Move(Vector3.forward);
                if(actor.transform.position.z>24f){Require(actor.transform.position.y<-2.9f,"Descend to basement: "+actor.transform.position);stage=2;}
            }else if(stage==2){
                Move(Vector3.back);
                if(actor.transform.position.z<15f){Require(actor.transform.position.y>-.15f,"Climb out of basement");Relocate(new Vector3(59.8f,0,13.4f));stage=3;}
            }else if(stage==3){
                Move(Vector3.forward);
                if(actor.transform.position.z>22.5f){Require(actor.transform.position.y>3f,"Climb into attic");stage=4;}
            }else if(stage==4){
                Move(Vector3.back);
                if(actor.transform.position.z<13.4f){Require(actor.transform.position.y<.15f,"Descend from attic");Relocate(new Vector3(50,0,23));stage=5;}
            }else if(stage==5){
                Move(Vector3.forward);
                if(actor.transform.position.z>30.2f){Require((string)Call("CurrentAreaName")=="Salle du conseil","Walk into council room");Relocate(new Vector3(42.8f,0,35));Require((bool)Call("TryUseGardenDoor"),"Council garden door");Require(actor.transform.position.x<38,"Garden exit arrives outside");Debug.Log("INTERIOR_LAYOUT_CHECK_OK");SessionState.SetBool("InteriorLayoutCheck",false);EditorApplication.Exit(0);}
            }
        }catch(Exception e){Debug.LogException(e);SessionState.SetBool("InteriorLayoutCheck",false);EditorApplication.Exit(1);}finally{ticking=false;}
    }
    private static void Move(Vector3 direction){Call("MoveOnDomaine",actor,direction*(4.5f*Time.deltaTime));}
    private static void Relocate(Vector3 p){actor.enabled=false;actor.transform.position=p;actor.enabled=true;Physics.SyncTransforms();}
    private static void Capture(string name,float level,int layer,bool annex)
    {
        Camera camera=Get<Camera>("sceneCamera");
        int width=1600,height=annex?1900:1400;
        var overlay=new GameObject("Cotes de la maison");
        var lineMaterial=new Material(Shader.Find("Unlit/Color")){color=new Color(.23f,.14f,.08f)};
        var render=new RenderTexture(width,height,24);var image=new Texture2D(width,height,TextureFormat.RGB24,false);
        RenderTexture old=camera.targetTexture,active=RenderTexture.active;Color bg=camera.backgroundColor;
        int mask=camera.cullingMask;bool ortho=camera.orthographic;
        try{
            Vector3 target=new Vector3(50,level,annex?23:15);
            camera.orthographic=true;camera.orthographicSize=annex?25:16;
            camera.transform.position=target+Vector3.up*35;camera.transform.rotation=Quaternion.LookRotation(Vector3.down,Vector3.forward);
            camera.backgroundColor=new Color(.94f,.92f,.86f);camera.cullingMask=1<<layer;
            Dimension(overlay.transform,lineMaterial,layer,camera,new Vector3(38,level+.2f,3),new Vector3(62,level+.2f,3),"24 m",new Vector3(0,0,-.8f));
            Dimension(overlay.transform,lineMaterial,layer,camera,new Vector3(64,level+.2f,5),new Vector3(64,level+.2f,25),"20 m",Vector3.right*1.2f);
            Label(overlay.transform,layer,camera,name=="grenier"?"GRENIER · niveau +3,20 m":name=="sous-sol"?"SOUS-SOL · niveau −3,20 m":"REZ-DE-CHAUSSÉE · niveau 0 m",new Vector3(50,level+.4f,annex?46:29),.12f);
            if(annex){
                Dimension(overlay.transform,lineMaterial,layer,camera,new Vector3(42,level+.2f,43),new Vector3(58,level+.2f,43),"16 m",new Vector3(0,0,.7f));
                Dimension(overlay.transform,lineMaterial,layer,camera,new Vector3(60,level+.2f,29),new Vector3(60,level+.2f,41),"12 m",Vector3.right);
                Label(overlay.transform,layer,camera,"CONSEIL · 20 places",new Vector3(50,level+.2f,40),.09f);
                Label(overlay.transform,layer,camera,"Cuisine",new Vector3(41.8f,level+.2f,12.8f),.085f);
                Label(overlay.transform,layer,camera,"Salon",new Vector3(56,level+.2f,13),.085f);
                Label(overlay.transform,layer,camera,"Réserve",new Vector3(44.8f,level+.2f,17),.085f);
                Label(overlay.transform,layer,camera,"Hall",new Vector3(50,level+.2f,7),.085f);
                Label(overlay.transform,layer,camera,"Vers le\nsous-sol",new Vector3(40.7f,level+3.6f,19.5f),.065f);
                Label(overlay.transform,layer,camera,"Vers le\ngrenier",new Vector3(59.8f,level+3.6f,18),.065f);
            }else if(name=="grenier"){
                Label(overlay.transform,layer,camera,"Alcôve",new Vector3(41,level+.2f,9),.085f);
                Label(overlay.transform,layer,camera,"Alcôve",new Vector3(41,level+.2f,20),.085f);
                Label(overlay.transform,layer,camera,"Grenier central",new Vector3(51,level+.2f,15),.085f);
                Label(overlay.transform,layer,camera,"Vers le\nrez-de-chaussée",new Vector3(59.8f,level+3.6f,18),.06f);
            }else{
                Label(overlay.transform,layer,camera,"Réserve",new Vector3(42,level+.2f,10),.085f);
                Label(overlay.transform,layer,camera,"Cave centrale",new Vector3(50,level+.2f,17),.085f);
                Label(overlay.transform,layer,camera,"Atelier",new Vector3(57,level+.2f,11.5f),.085f);
                Label(overlay.transform,layer,camera,"Vers le\nrez-de-chaussée",new Vector3(40.7f,level+3.6f,19.5f),.06f);
            }
            camera.targetTexture=render;camera.Render();RenderTexture.active=render;
            image.ReadPixels(new Rect(0,0,width,height),0,0);image.Apply();
            System.IO.Directory.CreateDirectory("Logs/interieur-cote");
            System.IO.File.WriteAllBytes("Logs/interieur-cote/"+name+".png",image.EncodeToPNG());
        }finally{camera.targetTexture=old;camera.orthographic=ortho;camera.backgroundColor=bg;camera.cullingMask=mask;RenderTexture.active=active;UnityEngine.Object.DestroyImmediate(overlay);UnityEngine.Object.DestroyImmediate(lineMaterial);UnityEngine.Object.DestroyImmediate(render);UnityEngine.Object.DestroyImmediate(image);}
    }
    private static void Dimension(Transform root,Material material,int layer,Camera camera,Vector3 a,Vector3 b,string text,Vector3 shift)
    {
        Vector3 tick=(Mathf.Abs(a.x-b.x)>.1f?Vector3.forward:Vector3.right)*.3f;
        foreach(var points in new[]{new[]{a,b},new[]{a-tick,a+tick},new[]{b-tick,b+tick}}){var obj=new GameObject("Cote");obj.transform.SetParent(root,false);obj.layer=layer;var line=obj.AddComponent<LineRenderer>();line.positionCount=2;line.SetPositions(points);line.startWidth=line.endWidth=.035f;line.sharedMaterial=material;}
        Label(root,layer,camera,text,(a+b)/2+shift,.12f);
    }
    private static void Label(Transform root,int layer,Camera camera,string value,Vector3 at,float size){var obj=new GameObject(value);obj.transform.SetParent(root,false);obj.layer=layer;obj.transform.position=at;obj.transform.rotation=camera.transform.rotation;var label=obj.AddComponent<TextMesh>();label.font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");label.GetComponent<Renderer>().sharedMaterial=label.font.material;label.text=value;label.fontSize=64;label.characterSize=size;label.anchor=TextAnchor.MiddleCenter;label.color=new Color(.2f,.12f,.06f);}
    private static T Get<T>(string name)=>(T)typeof(DomainePrototype).GetField(name,BindingFlags.NonPublic|BindingFlags.Instance).GetValue(scene);
    private static object Call(string name,params object[] args)=>typeof(DomainePrototype).GetMethod(name,BindingFlags.NonPublic|BindingFlags.Instance).Invoke(scene,args);
    private static void Require(bool ok,string label){if(!ok)throw new Exception(label);}
}
