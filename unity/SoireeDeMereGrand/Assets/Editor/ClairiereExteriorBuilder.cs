using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class ClairiereExteriorBuilder
{
    const string Root = "Assets/Refonte/ClairiereMap";
    const string Sources = Root + "/Sources/";
    const string Scene = Root + "/Clairiere_Exterieur.unity";
    static readonly string[] TreeKeys = { "CheneNoueux", "ArbreElance", "SapinDense", "SapinElance" };
    static readonly Vector2[] RiverPoints = {
        new Vector2(-23,45),new Vector2(-21,32),new Vector2(-27,20),new Vector2(-23,9),
        new Vector2(-18,-2),new Vector2(-21,-15),new Vector2(-16,-29),new Vector2(-15,-45)
    };

    [MenuItem("Mère-grand/Carte/Créer la Clairière extérieure")]
    public static void Build()
    {
        if (!AssetDatabase.IsValidFolder(Root)) throw new Exception("Sources de la Clairière absentes");
        ConfigureTextures();
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var root = new GameObject("Clairière de Mère-grand · extérieur").transform;
        var mats = new Dictionary<string,Material>();
        foreach (string key in TreeKeys) mats[key] = SourceMaterial(key);
        mats["MaisonMereGrand"] = SourceMaterial("MaisonMereGrand");
        mats["Balancoire"] = SourceMaterial("Balancoire");
        mats["Lanterne"] = SourceMaterial("Lanterne");
        mats["TuileTerre"] = SourceMaterial("TuileTerre");
        var grass = GrassMaterial();
        var water = PlainMaterial("Eau.mat", new Color(.08f,.32f,.38f));
        var bank = PlainMaterial("Rive.mat", new Color(.29f,.23f,.16f));
        var bridge = PlainMaterial("Pont.mat", new Color(.32f,.19f,.12f));

        var terrain = GameObject.CreatePrimitive(PrimitiveType.Plane);
        terrain.name = "Sol 120 × 90 · texture d'herbe fournie";
        terrain.transform.SetParent(root);
        terrain.transform.position = Vector3.down * .08f;
        terrain.transform.localScale = new Vector3(12,1,9);
        terrain.GetComponent<Renderer>().sharedMaterial = grass;

        Ribbon(root,"Rives de la rivière",RiverPoints,8,.02f,bank);
        Ribbon(root,"Rivière",RiverPoints,5.5f,.06f,water);
        var pond = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        pond.name="Mare indépendante de la rivière";
        pond.transform.SetParent(root);
        pond.transform.position = new Vector3(-43,.07f,-24);
        pond.transform.localScale = new Vector3(22,.07f,22);
        pond.GetComponent<Renderer>().sharedMaterial = water;
        UnityEngine.Object.DestroyImmediate(pond.GetComponent<Collider>());
        for (int i=0;i<16;i++)
        {
            float a=2*Mathf.PI*i/16;
            var rock=GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            rock.name="Bord de mare";rock.transform.SetParent(root);
            rock.transform.position=new Vector3(-43+Mathf.Cos(a)*11.2f,.06f,-24+Mathf.Sin(a)*11.2f);
            rock.transform.localScale=new Vector3(2.5f,.10f,1.2f);
            rock.transform.rotation=Quaternion.Euler(0,-a*Mathf.Rad2Deg,0);
            rock.GetComponent<Renderer>().sharedMaterial=bank;
            UnityEngine.Object.DestroyImmediate(rock.GetComponent<Collider>());
        }
        Bridge(root,"Pont de la mare",-20,-12,bridge);
        Bridge(root,"Pont nord",-25,20,bridge);

        var pathParent = new GameObject("Chemins · tuiles de terre fournies").transform;
        pathParent.SetParent(root);
        var routes = new [] {
            new []{new Vector2(-53,24),new Vector2(-40,27),new Vector2(-30,22)},
            new []{new Vector2(-15,20),new Vector2(-2,22),new Vector2(13,17),new Vector2(31,12)},
            new []{new Vector2(-10,-12),new Vector2(3,-8),new Vector2(19,0),new Vector2(31,12)},
            new []{new Vector2(-44,-13),new Vector2(-34,-12)},
            new []{new Vector2(-13,-12),new Vector2(-3,-21),new Vector2(13,-26),new Vector2(35,-20)},
            new []{new Vector2(31,12),new Vector2(35,-4),new Vector2(35,-20)}
        };
        int tileIndex = 0;
        foreach (var route in routes)
            for (int j=0;j<route.Length-1;j++)
            {
                Vector2 a=route[j], b=route[j+1];
                int count=Mathf.Max(1,Mathf.CeilToInt(Vector2.Distance(a,b)/3.7f));
                for (int k=0;k<count;k++)
                {
                    Vector2 p=Vector2.Lerp(a,b,(float)k/count);
                    var go=MakeModel("TuileTerre",mats["TuileTerre"],"Terre "+(++tileIndex),pathParent);
                    OrientTile(go);
                    FitHorizontal(go,3.7f);
                    var bounds=VisualBounds(go);
                    go.transform.position += new Vector3(p.x,.08f-bounds.min.y,p.y);
                    go.transform.rotation=Quaternion.Euler(0,Mathf.Atan2(b.y-a.y,b.x-a.x)*Mathf.Rad2Deg,0)*go.transform.rotation;
                    DisableMeshColliders(go);
                }
            }

        var forest = new GameObject("Forêt · modèles 3D fournis").transform;
        forest.SetParent(root);
        var random = new System.Random(158);
        var sites = new List<Vector2>();
        for (int attempt=0;attempt<700 && sites.Count<42;attempt++)
        {
            float x=Range(random,-56,55),z=Range(random,-41,41);
            if (Ellipse(x,z,33,10,20,18)<1 || Ellipse(x,z,38,-20,14,11)<1) continue;
            if (Ellipse(x,z,-43,-24,16,15)<1) continue;
            if (Ellipse(x,z,-43,23,20,17)<1 || Ellipse(x,z,7,-23,20,17)<1) continue;
            if (Mathf.Abs(x-(-21-.06f*z))<5.8f) continue;
            if (Mathf.Abs(z-21)<4.5f && x>-39 && x<30) continue;
            if (Mathf.Abs(z+12)<4.5f && x>-42 && x<-8) continue;
            bool close=false;foreach(var p in sites)if(Vector2.Distance(p,new Vector2(x,z))<8){close=true;break;}
            if (close) continue;
            sites.Add(new Vector2(x,z));
        }
        int treeCount=0;
        foreach(var p in sites)
        {
            string key=TreeKeys[treeCount%TreeKeys.Length];
            AddTree(key,mats[key],p.x,p.y,Range(random,11,16),"Forêt "+(++treeCount),forest,Range(random,0,360));
        }
        int north=0,east=0;
        foreach(var p in Maze(-43,23))
        {
            string key=north%4==0?"SapinElance":"SapinDense";
            AddTree(key,mats[key],p.x,p.y,Range(random,9.5f,12),"Labyrinthe nord "+(++north),forest,Range(random,0,360));
        }
        foreach(var p in Maze(7,-23))
        {
            string key=east%3==0?"ArbreElance":"CheneNoueux";
            AddTree(key,mats[key],p.x,p.y,Range(random,9.5f,12),"Labyrinthe est "+(++east),forest,Range(random,0,360));
        }
        var house=MakeModel("MaisonMereGrand",mats["MaisonMereGrand"],"Maison de Mère-grand",root);
        FitHeight(house,16);house.transform.rotation=Quaternion.Euler(0,-8,0)*house.transform.rotation;
        house.transform.position+=new Vector3(33,-VisualBounds(house).min.y,10);
        var homeBounds=VisualBounds(house);
        var homeCollider=new GameObject("Collision maison extérieure");homeCollider.transform.SetParent(root);
        homeCollider.transform.position=homeBounds.center;
        var box=homeCollider.AddComponent<BoxCollider>();box.size=new Vector3(homeBounds.size.x*.85f,homeBounds.size.y*.8f,homeBounds.size.z*.75f);
        var swing=MakeModel("Balancoire",mats["Balancoire"],"Balançoire du jardin",root);
        FitHeight(swing,5.5f);swing.transform.rotation=Quaternion.Euler(0,15,0)*swing.transform.rotation;
        swing.transform.position+=new Vector3(40,-VisualBounds(swing).min.y,-18);
        var lanternLights=new List<Light>();
        foreach(var site in new[]{
            new Vector2(-31,-12),new Vector2(-10,-12),new Vector2(-28,20),
            new Vector2(-14,20),new Vector2(15,17),new Vector2(27,9),new Vector2(30,-10)})
        {
            var lamp=MakeModel("Lanterne",mats["Lanterne"],"Lanterne forestière",root);
            FitHeight(lamp,3.8f);
            lamp.transform.position+=new Vector3(site.x,-VisualBounds(lamp).min.y,site.y);
            var glow=new GameObject("Lueur chaude");glow.transform.SetParent(lamp.transform,false);
            glow.transform.localPosition=Vector3.up*3.1f/Mathf.Max(.001f,lamp.transform.localScale.y);
            var light=glow.AddComponent<Light>();light.type=LightType.Point;
            light.color=new Color(1,.62f,.28f);light.range=7;light.intensity=1.4f;
            light.shadows=LightShadows.None;lanternLights.Add(light);
        }
        foreach(var pair in new []{
            ("Forêt nord",-50f,32f),("Chemin central",2f,12f),("Maison",34f,-1f),("Rive de la mare",-36f,-29f)})
        {
            var marker=new GameObject("Départ · "+pair.Item1);marker.transform.SetParent(root);
            marker.transform.position=new Vector3(pair.Item2,.5f,pair.Item3);
        }
        var cameraGo=new GameObject("Camera carte · vue générale");cameraGo.transform.SetParent(root);
        var camera=cameraGo.AddComponent<Camera>();camera.orthographic=true;camera.orthographicSize=68f;
        camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.14f,.20f,.25f);
        cameraGo.transform.position=new Vector3(100,145,-125);
        cameraGo.transform.LookAt(new Vector3(0,2,0));camera.tag="MainCamera";
        var sunGo=new GameObject("Lumière de jour");sunGo.transform.SetParent(root);
        var sun=sunGo.AddComponent<Light>();sun.type=LightType.Directional;sun.color=new Color(1,.88f,.73f);sun.intensity=.70f;
        sun.transform.rotation=Quaternion.Euler(45,-35,0);
        RenderSettings.skybox=null;
        var lighting=root.gameObject.AddComponent<ClairiereDayNightLighting>();
        lighting.Sun=sun;lighting.LanternLights=lanternLights.ToArray();lighting.NightAtStart=false;
        lighting.ApplyNight(false);
        EditorSceneManager.SaveScene(scene,Scene);
        AssetDatabase.SaveAssets();
        string preview=Environment.GetEnvironmentVariable("CLAIRIERE_UNITY_PREVIEW");
        if (!string.IsNullOrEmpty(preview))
        {
            var rt=new RenderTexture(1400,920,24);camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;
            var pixels=new Texture2D(1400,920,TextureFormat.RGB24,false);
            pixels.ReadPixels(new Rect(0,0,1400,920),0,0);pixels.Apply();
            Directory.CreateDirectory(Path.GetDirectoryName(preview));File.WriteAllBytes(preview,pixels.EncodeToPNG());
            camera.targetTexture=null;RenderTexture.active=null;
            UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(pixels);
        }
        Debug.Log($"CLAIRIERE_EXTERIEUR_OK trees={treeCount} mazeNorth={north} mazeEast={east} dirtTiles={tileIndex} scene={Scene}");
    }

    [MenuItem("Mère-grand/Carte/Capturer la Clairière extérieure")]
    public static void CaptureExterior()
    {
        EditorSceneManager.OpenScene(Scene);
        var go=GameObject.Find("Camera carte · vue générale");
        var camera=go==null?null:go.GetComponent<Camera>();
        if(camera==null)throw new Exception("Caméra de la carte absente");
        string preview=Environment.GetEnvironmentVariable("CLAIRIERE_UNITY_PREVIEW");
        if(string.IsNullOrEmpty(preview))throw new Exception("CLAIRIERE_UNITY_PREVIEW non défini");
        var rt=new RenderTexture(1400,920,24);camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;
        var pixels=new Texture2D(1400,920,TextureFormat.RGB24,false);
        pixels.ReadPixels(new Rect(0,0,1400,920),0,0);pixels.Apply();
        Directory.CreateDirectory(Path.GetDirectoryName(preview));File.WriteAllBytes(preview,pixels.EncodeToPNG());
        camera.targetTexture=null;RenderTexture.active=null;
        UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(pixels);
        int trees=GameObject.Find("Forêt · modèles 3D fournis")?.transform.childCount ?? 0;
        Debug.Log($"CLAIRIERE_CAPTURE_OK trees={trees} image={preview}");
    }

    [MenuItem("Mère-grand/Carte/Capturer la Clairière de nuit")]
    public static void CaptureNight()
    {
        EditorSceneManager.OpenScene(Scene);
        var lighting=UnityEngine.Object.FindFirstObjectByType<ClairiereDayNightLighting>();
        if(lighting==null)throw new Exception("Éclairage de carte absent");
        lighting.ApplyNight(true);
        var camera=GameObject.Find("Camera carte · vue générale").GetComponent<Camera>();
        camera.orthographicSize=13;
        camera.transform.position=new Vector3(31,28,-25);
        camera.transform.LookAt(new Vector3(10,1,3));
        camera.backgroundColor=new Color(.035f,.055f,.085f);
        var torch=new GameObject("Essai lumière de torche · capture seulement");
        torch.transform.position=new Vector3(10,1.7f,3);
        var flame=torch.AddComponent<Light>();flame.type=LightType.Point;
        flame.color=new Color(1,.58f,.22f);flame.range=4;flame.intensity=2;
        string preview=Environment.GetEnvironmentVariable("CLAIRIERE_NIGHT_PREVIEW");
        if(string.IsNullOrEmpty(preview))throw new Exception("CLAIRIERE_NIGHT_PREVIEW non défini");
        var rt=new RenderTexture(1400,920,24);camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;
        var pixels=new Texture2D(1400,920,TextureFormat.RGB24,false);
        pixels.ReadPixels(new Rect(0,0,1400,920),0,0);pixels.Apply();
        Directory.CreateDirectory(Path.GetDirectoryName(preview));File.WriteAllBytes(preview,pixels.EncodeToPNG());
        camera.targetTexture=null;RenderTexture.active=null;
        UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(pixels);
        Debug.Log("CLAIRIERE_NIGHT_CAPTURE_OK image="+preview);
    }

    public static void AuditAssets()
    {
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        foreach(string key in new[]{"CheneNoueux","ArbreElance","SapinDense","SapinElance","MaisonMereGrand","Balancoire","TuileTerre"})
        {
            var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(Sources+key+".fbx");
            var go=(GameObject)PrefabUtility.InstantiatePrefab(prefab);
            var b=VisualBounds(go);
            Debug.Log($"CLAIRIERE_ASSET_BOUNDS {key} size={b.size} center={b.center} rootRotation={go.transform.eulerAngles}");
            UnityEngine.Object.DestroyImmediate(go);
        }
    }

    static void ConfigureTextures()
    {
        foreach(string guid in AssetDatabase.FindAssets("t:Texture2D",new[]{Sources}))
        {
            string path=AssetDatabase.GUIDToAssetPath(guid);
            if (!(AssetImporter.GetAtPath(path) is TextureImporter ti)) continue;
            var kind=path.IndexOf("_Normal",StringComparison.OrdinalIgnoreCase)>=0?TextureImporterType.NormalMap:TextureImporterType.Default;
            if(ti.maxTextureSize==8192 && ti.textureCompression==TextureImporterCompression.Uncompressed && ti.textureType==kind)continue;
            ti.maxTextureSize=8192;
            ti.textureCompression=TextureImporterCompression.Uncompressed;
            ti.textureType=kind;
            ti.SaveAndReimport();
        }
    }
    static Texture2D Texture(string key,string role)
    {
        foreach(string ext in new[]{".png",".jpg",".jpeg"})
        {
            var tex=AssetDatabase.LoadAssetAtPath<Texture2D>(Sources+key+"_"+role+ext);
            if(tex!=null)return tex;
        }
        return null;
    }
    static Material SourceMaterial(string key)
    {
        string path=Root+"/"+key+".mat";
        var m=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(m==null)
        {
            var shader=Shader.Find("MereGrand/PelerineReference") ?? Shader.Find("Standard");
            m=new Material(shader);AssetDatabase.CreateAsset(m,path);
        }
        var color=Texture(key,"Color");if(color==null)throw new Exception("Couleur source absente : "+key);
        m.mainTexture=color;
        var normal=Texture(key,"Normal");
        if(normal!=null && m.HasProperty("_BumpMap")){m.SetTexture("_BumpMap",normal);m.EnableKeyword("_NORMALMAP");}
        var rm=Texture(key,"RM");if(rm!=null && m.HasProperty("_MetallicRoughness"))m.SetTexture("_MetallicRoughness",rm);
        if(m.HasProperty("_Color"))m.SetColor("_Color",Color.white);
        EditorUtility.SetDirty(m);m.enableInstancing=true;return m;
    }
    static Material GrassMaterial()
    {
        string path=Root+"/Herbe.mat";
        var m=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(m==null){m=new Material(Shader.Find("Standard"));AssetDatabase.CreateAsset(m,path);}
        m.mainTexture=Texture("Herbe","Color");
        m.mainTextureScale=new Vector2(15,11);
        var normal=Texture("Herbe","Normal");
        if(normal!=null){m.SetTexture("_BumpMap",normal);m.EnableKeyword("_NORMALMAP");m.SetTextureScale("_BumpMap",new Vector2(15,11));}
        m.color=Color.white;m.enableInstancing=true;EditorUtility.SetDirty(m);return m;
    }
    static Material PlainMaterial(string file,Color color)
    {
        string path=Root+"/"+file;
        var m=AssetDatabase.LoadAssetAtPath<Material>(path);
        if(m==null){m=new Material(Shader.Find("Standard"));AssetDatabase.CreateAsset(m,path);}
        m.color=color;EditorUtility.SetDirty(m);return m;
    }
    static GameObject MakeModel(string key,Material material,string name,Transform parent)
    {
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(Sources+key+".fbx");
        if(prefab==null)throw new Exception("FBX absent : "+key);
        var go=(GameObject)PrefabUtility.InstantiatePrefab(prefab);
        go.name=name;go.transform.SetParent(parent,true);
        foreach(var r in go.GetComponentsInChildren<Renderer>(true))
        {
            var slots=r.sharedMaterials;
            for(int i=0;i<slots.Length;i++)slots[i]=material;
            r.sharedMaterials=slots;
        }
        return go;
    }
    static Bounds VisualBounds(GameObject go)
    {
        var renderers=go.GetComponentsInChildren<Renderer>(true);
        if(renderers.Length==0)throw new Exception("Aucun rendu : "+go.name);
        Bounds b=renderers[0].bounds;
        for(int i=1;i<renderers.Length;i++)b.Encapsulate(renderers[i].bounds);
        return b;
    }
    static void FitHeight(GameObject go,float target)
    {
        var b=VisualBounds(go);
        go.transform.localScale*=target/Mathf.Max(.001f,b.size.y);
    }
    static void FitHorizontal(GameObject go,float target)
    {
        var b=VisualBounds(go);
        go.transform.localScale*=target/Mathf.Max(.001f,Mathf.Max(b.size.x,b.size.z));
    }
    static void OrientTile(GameObject go)
    {
        var s=VisualBounds(go).size;
        if(s.z<s.x && s.z<s.y)go.transform.rotation=Quaternion.Euler(90,0,0)*go.transform.rotation;
        else if(s.x<s.y && s.x<s.z)go.transform.rotation=Quaternion.Euler(0,0,90)*go.transform.rotation;
    }
    static void DisableMeshColliders(GameObject go)
    {
        foreach(var c in go.GetComponentsInChildren<MeshCollider>(true))UnityEngine.Object.DestroyImmediate(c);
    }
    static void AddTree(string key,Material mat,float x,float z,float height,string name,Transform parent,float angle)
    {
        var go=MakeModel(key,mat,name,parent);
        FitHeight(go,height);
        go.transform.rotation=Quaternion.Euler(0,angle,0)*go.transform.rotation;
        go.transform.position+=new Vector3(x,-VisualBounds(go).min.y,z);
        var trunk=new GameObject("Collision du tronc");trunk.transform.SetParent(parent);
        trunk.transform.position=new Vector3(x,height*.35f,z);
        var col=trunk.AddComponent<CapsuleCollider>();col.radius=.8f;col.height=height*.7f;
    }
    static float Ellipse(float x,float y,float cx,float cy,float rx,float ry)
        => Mathf.Pow((x-cx)/rx,2)+Mathf.Pow((y-cy)/ry,2);
    static float Range(System.Random rng,float min,float max) => min+(float)rng.NextDouble()*(max-min);
    static List<Vector2> Maze(float cx,float cy)
    {
        var lines=new []{
            new Vector4(-13,-9,-3,-9),new Vector4(3,-9,13,-9),new Vector4(-13,9,13,9),
            new Vector4(-13,-9,-13,9),new Vector4(13,-9,13,4),new Vector4(-9,-4,6,-4),
            new Vector4(-5,2,9,2),new Vector4(-8,-4,-8,3),new Vector4(5,-9,5,-4)
        };
        var result=new List<Vector2>();
        foreach(var line in lines)
        {
            var a=new Vector2(line.x,line.y);var b=new Vector2(line.z,line.w);
            int count=Mathf.Max(2,Mathf.CeilToInt(Vector2.Distance(a,b)/5.2f));
            for(int i=0;i<count;i++)
            {
                var p=Vector2.Lerp(a,b,(float)i/(count-1))+new Vector2(cx,cy);
                bool close=false;foreach(var q in result)if(Vector2.Distance(p,q)<2.2f){close=true;break;}
                if(!close)result.Add(p);
            }
        }
        return result;
    }
    static void Ribbon(Transform parent,string name,Vector2[] points,float width,float y,Material mat)
    {
        var verts=new Vector3[points.Length*2];var uv=new Vector2[verts.Length];
        var triangles=new int[(points.Length-1)*6];
        for(int i=0;i<points.Length;i++)
        {
            Vector2 a=points[Mathf.Max(0,i-1)],b=points[Mathf.Min(points.Length-1,i+1)];
            Vector2 direction=(b-a).normalized;Vector2 n=new Vector2(-direction.y,direction.x)*width*.5f;
            verts[2*i]=new Vector3(points[i].x+n.x,y,points[i].y+n.y);
            verts[2*i+1]=new Vector3(points[i].x-n.x,y,points[i].y-n.y);
            uv[2*i]=new Vector2(0,i);uv[2*i+1]=new Vector2(1,i);
            if(i<points.Length-1)
            {
                int t=i*6,a0=i*2,b0=i*2+1,c0=i*2+2,d0=i*2+3;
                triangles[t]=a0;triangles[t+1]=c0;triangles[t+2]=b0;
                triangles[t+3]=b0;triangles[t+4]=c0;triangles[t+5]=d0;
            }
        }
        var mesh=new Mesh { name=name,vertices=verts,uv=uv,triangles=triangles };
        mesh.RecalculateNormals();
        string asset=Root+"/"+name.Replace(' ','_')+".asset";
        var old=AssetDatabase.LoadAssetAtPath<Mesh>(asset);
        if(old!=null)AssetDatabase.DeleteAsset(asset);
        AssetDatabase.CreateAsset(mesh,asset);
        var go=new GameObject(name);go.transform.SetParent(parent);
        go.AddComponent<MeshFilter>().sharedMesh=mesh;
        go.AddComponent<MeshRenderer>().sharedMaterial=mat;
    }
    static void Bridge(Transform parent,string name,float x,float z,Material wood)
    {
        var bridge=new GameObject(name).transform;bridge.SetParent(parent);
        for(int i=-5;i<=5;i++)
        {
            var p=GameObject.CreatePrimitive(PrimitiveType.Cube);p.name="Planche";p.transform.SetParent(bridge);
            p.transform.position=new Vector3(x+i*.75f,.34f,z);
            p.transform.localScale=new Vector3(.67f,.34f,4.0f);
            p.GetComponent<Renderer>().sharedMaterial=wood;
        }
        foreach(float side in new[]{-2.2f,2.2f})
        {
            var rail=GameObject.CreatePrimitive(PrimitiveType.Cube);rail.name="Garde-corps";rail.transform.SetParent(bridge);
            rail.transform.position=new Vector3(x,1.0f,z+side);
            rail.transform.localScale=new Vector3(9.2f,.2f,.2f);
            rail.GetComponent<Renderer>().sharedMaterial=wood;
        }
    }
}
