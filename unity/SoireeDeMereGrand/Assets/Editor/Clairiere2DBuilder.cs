using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class Clairiere2DBuilder
{
    [Serializable] sealed class MazePair { public MazeLayout north; public MazeLayout east; }
    [Serializable] sealed class MazeLayout
    {
        public int width,height,entryX,entryY,exitX,exitY,portalX,portalY;
        public string[] rows;
    }
    const string Base="Assets/Refonte/ClairiereMap/";
    const string Original=Base+"Clairiere_Exterieur.unity";
    const string Converted=Base+"Clairiere_Exterieur_2D.unity";
    const string Sprites=Base+"2D/Sprites/";
    static readonly Dictionary<string,(Sprite sprite,float bottom,float visible)> cache=new();
    static Material flowerMaterial;

    [MenuItem("Mère-grand/Carte/Créer la copie 2D de la Clairière")]
    public static void Build()
    {
        cache.Clear();
        var scene=EditorSceneManager.OpenScene(Original);
        EditorSceneManager.SaveScene(scene,Converted,true);
        scene=EditorSceneManager.OpenScene(Converted);
        var root=GameObject.Find("Clairière de Mère-grand · extérieur");
        if(root==null)throw new Exception("Scène source introuvable");
        root.name="Clairière de Mère-grand · version 2D";
        var camera=GameObject.Find("Camera carte · vue générale").GetComponent<Camera>();
        var lighting=root.GetComponent<ClairiereDayNightLighting>();
        lighting.DayAmbient=new Color(.34f,.38f,.37f);
        lighting.NightAmbient=new Color(.13f,.16f,.19f);
        lighting.DaySunIntensity=.95f;
        lighting.NightSunIntensity=.24f;
        lighting.NightFogDensity=.004f;
        lighting.ApplyNight(false);
        var shader=Shader.Find("Clairiere/SpriteLitCutout");
        if(shader==null)throw new Exception("Shader 2D éclairé absent");
        var lit=new Material(shader){name="Décor 2D éclairé"};
        var materialPath=Base+"2D/Decor2DLit.mat";
        var existing=AssetDatabase.LoadAssetAtPath<Material>(materialPath);
        if(existing==null){AssetDatabase.CreateAsset(lit,materialPath);existing=lit;}
        else UnityEngine.Object.DestroyImmediate(lit);
        string flowerPath=Base+"2D/Fleurs2DLit.mat";
        flowerMaterial=AssetDatabase.LoadAssetAtPath<Material>(flowerPath);
        if(flowerMaterial==null)
        {
            flowerMaterial=new Material(shader){name="Fleurs de sous-bois · lumière douce"};
            AssetDatabase.CreateAsset(flowerMaterial,flowerPath);
        }
        flowerMaterial.SetFloat("_EmissionStrength",.28f);

        var forest=root.transform.Find("Forêt · modèles 3D fournis");
        int treeCount=0;
        foreach(Transform child in Children(forest))
        {
            if(child.name=="Collision du tronc")continue;
            string key=AssetKey(child.gameObject);
            if(string.IsNullOrEmpty(key))continue;
            ReplaceModel(child.gameObject,key,existing,camera.transform.position);
            treeCount++;
        }
        // Les anciens colliders étaient des frères des arbres. Les rattacher aux
        // sprites permet de déplacer l'arbre et sa collision d'un seul geste.
        foreach(Transform child in Children(forest))
        {
            if(child.name!="Collision du tronc")continue;
            Transform nearest=null;float best=float.MaxValue;
            foreach(Transform other in forest)
            {
                if(other==child||other.name=="Collision du tronc")continue;
                float d=(new Vector2(other.position.x,other.position.z)-new Vector2(child.position.x,child.position.z)).sqrMagnitude;
                if(d<best){best=d;nearest=other;}
            }
            if(nearest!=null&&best<.1f)child.SetParent(nearest,true);
        }
        int props=0;
        foreach(Transform child in Children(root.transform))
        {
            if(child.name=="Lanterne forestière")
            {
                var key=AssetKey(child.gameObject);
                if(!string.IsNullOrEmpty(key)){ReplaceModel(child.gameObject,key,existing,camera.transform.position);props++;}
            }
        }
        var paths=root.transform.Find("Chemins · tuiles de terre fournies");
        var dirt=AssetDatabase.LoadAssetAtPath<Texture2D>(Base+"Sources/TuileTerre_Color.jpg");
        var pathMaterial=new Material(Shader.Find("Standard")){name="Chemin 2D · texture fournie",mainTexture=dirt};
        var dirtPath=Base+"2D/Chemin2D.mat";
        var existingPath=AssetDatabase.LoadAssetAtPath<Material>(dirtPath);
        if(existingPath==null){AssetDatabase.CreateAsset(pathMaterial,dirtPath);existingPath=pathMaterial;}
        else {existingPath.shader=Shader.Find("Standard");existingPath.mainTexture=dirt;UnityEngine.Object.DestroyImmediate(pathMaterial);}
        int tiles=0;
        foreach(Transform old in Children(paths))
        {
            var b=BoundsOf(old.gameObject);
            var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name=old.name+" · image 2D";quad.transform.SetParent(paths,true);
            quad.transform.position=new Vector3(b.center.x,.09f,b.center.z);
            quad.transform.rotation=Quaternion.Euler(90,old.rotation.eulerAngles.y,0);
            quad.transform.localScale=new Vector3(3.7f,3.7f,1);
            quad.GetComponent<Renderer>().sharedMaterial=existingPath;
            UnityEngine.Object.DestroyImmediate(quad.GetComponent<Collider>());
            UnityEngine.Object.DestroyImmediate(old.gameObject);
            tiles++;
        }
        foreach(Transform child in Children(root.transform))
            if(child.name.StartsWith("Pont "))
                foreach(Transform part in Children(child))
                    if(part.name=="Garde-corps")UnityEngine.Object.DestroyImmediate(part.gameObject);
        SpreadExterior(root.transform,forest,paths,camera,existingPath);
        var mazePair=JsonUtility.FromJson<MazePair>(AssetDatabase.LoadAssetAtPath<TextAsset>(Base+"2D/mazes.json").text);
        int mazeWalls=BuildMazes(root.transform,forest,mazePair,existing,camera.transform.position,lighting);
        int newTrees=DensifyForest(root.transform,forest,paths,existing,camera.transform.position);
        BuildGardenAndRoadLanterns(root.transform,paths,existing,camera.transform.position,lighting);
        EditorSceneManager.SaveScene(scene);
        var buildScenes=new List<EditorBuildSettingsScene>(EditorBuildSettings.scenes);
        if(!buildScenes.Exists(item=>item.path==Converted))
        {
            buildScenes.Add(new EditorBuildSettingsScene(Converted,true));
            EditorBuildSettings.scenes=buildScenes.ToArray();
        }
        AssetDatabase.SaveAssets();
        string preview=Environment.GetEnvironmentVariable("CLAIRIERE_2D_PREVIEW");
        if(!string.IsNullOrEmpty(preview))Capture(camera,preview);
        if(!string.IsNullOrEmpty(Environment.GetEnvironmentVariable("CLAIRIERE_MAZE_PREVIEW_PREFIX")))CaptureMazes();
        if(!string.IsNullOrEmpty(Environment.GetEnvironmentVariable("CLAIRIERE_DETAIL_PREVIEW_PREFIX")))CaptureDetails();
        Debug.Log($"CLAIRIERE_2D_OK treesConverted={treeCount} addedTrees={newTrees} propsConverted={props} dirtQuads={tiles} mazeWalls={mazeWalls} house3D=true scene={Converted}");
    }

    [MenuItem("Mère-grand/Carte/Capturer la copie 2D de nuit")]
    public static void CaptureNight()
    {
        EditorSceneManager.OpenScene(Converted);
        var lighting=UnityEngine.Object.FindFirstObjectByType<ClairiereDayNightLighting>();
        if(lighting==null)throw new Exception("Contrôleur jour/nuit absent");
        lighting.ApplyNight(true);
        var camera=GameObject.Find("Camera carte · vue générale").GetComponent<Camera>();
        camera.orthographicSize=18;
        camera.transform.position=new Vector3(47,42,-44);
        camera.transform.LookAt(new Vector3(20,1,0));
        camera.backgroundColor=new Color(.035f,.055f,.085f);
        var torch=new GameObject("Torche d'essai · capture 2D seulement");
        torch.transform.position=new Vector3(18,1.7f,0);
        var flame=torch.AddComponent<Light>();flame.type=LightType.Point;
        flame.color=new Color(1,.58f,.22f);flame.range=4;flame.intensity=2;
        string preview=Environment.GetEnvironmentVariable("CLAIRIERE_2D_NIGHT_PREVIEW");
        if(string.IsNullOrEmpty(preview))throw new Exception("CLAIRIERE_2D_NIGHT_PREVIEW absent");
        Capture(camera,preview);
        Debug.Log("CLAIRIERE_2D_NIGHT_OK image="+preview);
    }

    [MenuItem("Mère-grand/Carte/Capturer les deux labyrinthes 2D")]
    public static void CaptureMazes()
    {
        EditorSceneManager.OpenScene(Converted);
        var lighting=UnityEngine.Object.FindFirstObjectByType<ClairiereDayNightLighting>();
        var camera=GameObject.Find("Camera carte · vue générale").GetComponent<Camera>();
        string prefix=Environment.GetEnvironmentVariable("CLAIRIERE_MAZE_PREVIEW_PREFIX");
        if(string.IsNullOrEmpty(prefix))throw new Exception("CLAIRIERE_MAZE_PREVIEW_PREFIX absent");
        foreach(var maze in new[]{("nord",-59f,32f),("est",10f,-35f)})
        foreach(bool night in new[]{false,true})
        {
            lighting.ApplyNight(night);
            camera.orthographicSize=17;
            camera.transform.position=new Vector3(maze.Item2+27,43,maze.Item3-31);
            camera.transform.LookAt(new Vector3(maze.Item2,0,maze.Item3));
            camera.backgroundColor=night?new Color(.035f,.055f,.085f):new Color(.14f,.20f,.25f);
            string output=prefix+"-"+maze.Item1+"-"+(night?"nuit":"jour")+".png";
            Capture(camera,output);
            Debug.Log("CLAIRIERE_MAZE_CAPTURE_OK "+output);
        }
    }

    public static void CaptureDetails()
    {
        EditorSceneManager.OpenScene(Converted);
        var lighting=UnityEngine.Object.FindFirstObjectByType<ClairiereDayNightLighting>();
        var camera=GameObject.Find("Camera carte · vue générale").GetComponent<Camera>();
        string prefix=Environment.GetEnvironmentVariable("CLAIRIERE_DETAIL_PREVIEW_PREFIX");
        foreach(var place in new[]{("jardin",new Vector3(58,0,5),new Vector3(76,32,-30),20f),
            ("labyrinthe",new Vector3(-59,0,32),new Vector3(-47,14,15),9f)})
        foreach(bool night in new[]{false,true})
        {
            lighting.ApplyNight(night);
            camera.orthographicSize=place.Item4;
            camera.transform.position=place.Item3;
            camera.transform.LookAt(place.Item2);
            camera.backgroundColor=night?new Color(.035f,.055f,.085f):new Color(.14f,.20f,.25f);
            Capture(camera,prefix+"-"+place.Item1+"-"+(night?"nuit":"jour")+".png");
        }
    }

    static void SpreadExterior(Transform root,Transform forest,Transform paths,Camera camera,Material pathMaterial)
    {
        // Agrandir le terrain et les distances, sans agrandir les arbres eux-mêmes.
        var ground=root.Find("Sol 120 × 90 · texture d'herbe fournie");
        ground.name="Sol 180 × 130 · texture d'herbe fournie";
        ground.localScale=new Vector3(18,1,13);
        foreach(string name in new[]{"Rivière","Rives de la rivière"})
        {
            var water=root.Find(name);
            water.position+=new Vector3(-6,0,0);
            water.localScale=new Vector3(1,1,1.45f);
        }
        var pond=root.Find("Mare indépendante de la rivière");
        pond.position=new Vector3(-60,pond.position.y,-30);
        foreach(Transform child in Children(root))
        {
            if(child.name=="Bord de mare")child.position+=new Vector3(-17,0,-6);
            else if(child.name.StartsWith("Pont "))
                foreach(Transform plank in child)plank.position+=new Vector3(-6,0,0);
            else if(child.name=="Maison de Mère-grand"||child.name=="Collision maison extérieure")
                child.position+=new Vector3(19,0,2);
            else if(child.name.StartsWith("Balançoire du jardin"))
                UnityEngine.Object.DestroyImmediate(child.gameObject);
            else if(child.name=="Lanterne forestière · 2D")
            {
                var p=new Vector2(child.position.x*1.2f,child.position.z*1.2f);
                if(DistanceToRiver(p)<9f)
                {
                    var left=new Vector2(p.x-13,p.y);
                    var right=new Vector2(p.x+13,p.y);
                    p=DistanceToRiver(left)>DistanceToRiver(right)?left:right;
                }
                child.position=new Vector3(p.x,child.position.y,p.y);
            }
            else if(child.name.StartsWith("Départ · "))
                child.position=new Vector3(child.position.x*1.2f,child.position.y,child.position.z*1.2f);
        }
        foreach(Transform tree in Children(forest))
        {
            var p=tree.position;
            var next=new Vector2(p.x*1.25f,p.z*1.25f);
            if(DistanceToRiver(next)<8.5f||Vector2.Distance(next,new Vector2(52,12))<31f
                ||Vector2.Distance(next,new Vector2(-60,-30))<14f)
                UnityEngine.Object.DestroyImmediate(tree.gameObject);
            else tree.position=new Vector3(next.x,p.y,next.y);
        }
        foreach(Transform tile in Children(paths))
        {
            var p=tile.position;tile.position=new Vector3(p.x*1.2f,p.y,p.z*1.2f);
        }
        AddPath(paths,pathMaterial,new Vector2(37,14),new Vector2(52,12),"Maison · liaison");
        AddPath(paths,pathMaterial,new Vector2(-53,-14),new Vector2(-60,-24),"Mare · liaison");
        camera.orthographicSize=89f;
        camera.transform.position=new Vector3(140,190,-155);
        camera.transform.LookAt(Vector3.zero);
        Debug.Log("CLAIRIERE_MAP_SPREAD_OK terrain=180x130 riverClearance=8.5");
    }

    static float DistanceToRiver(Vector2 p)
    {
        var points=new[]{new Vector2(-29,65.25f),new Vector2(-27,46.4f),
            new Vector2(-33,29),new Vector2(-29,13.05f),new Vector2(-24,-2.9f),
            new Vector2(-27,-21.75f),new Vector2(-22,-42.05f),new Vector2(-21,-65.25f)};
        float best=float.MaxValue;
        for(int i=0;i<points.Length-1;i++)
        {
            var a=points[i];var b=points[i+1];var ab=b-a;
            float t=Mathf.Clamp01(Vector2.Dot(p-a,ab)/ab.sqrMagnitude);
            best=Mathf.Min(best,Vector2.Distance(p,a+ab*t));
        }
        return best;
    }

    static void AddPath(Transform parent,Material material,Vector2 a,Vector2 b,string name)
    {
        int count=Mathf.CeilToInt(Vector2.Distance(a,b)/3.2f);
        for(int i=0;i<=count;i++)
        {
            var p=Vector2.Lerp(a,b,(float)i/count);
            var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name=name+" "+i;quad.transform.SetParent(parent);
            quad.transform.position=new Vector3(p.x,.1f,p.y);
            quad.transform.rotation=Quaternion.Euler(90,0,0);
            quad.transform.localScale=new Vector3(3.7f,3.7f,1);
            quad.GetComponent<Renderer>().sharedMaterial=material;
            UnityEngine.Object.DestroyImmediate(quad.GetComponent<Collider>());
        }
    }

    static int DensifyForest(Transform root,Transform forest,Transform paths,Material lit,Vector3 cameraPosition)
    {
        var random=new System.Random(15112026);
        var existingTrees=new List<Vector2>();
        foreach(Transform child in forest)
            if(child.name.Contains("Forêt"))existingTrees.Add(new Vector2(child.position.x,child.position.z));
        var road=new List<Vector2>();
        foreach(Transform child in paths)road.Add(new Vector2(child.position.x,child.position.z));
        bool mazeNorth(Vector2 p)=>Mathf.Abs(p.x+59)<21&&Mathf.Abs(p.y-32)<18.5f;
        bool mazeEast(Vector2 p)=>Mathf.Abs(p.x-10)<21&&Mathf.Abs(p.y+35)<18.5f;
        bool safe(Vector2 p,float river,float house,float pond)
            =>Mathf.Abs(p.x)<82&&Mathf.Abs(p.y)<57&&DistanceToRiver(p)>river
               &&Vector2.Distance(p,new Vector2(52,12))>house
               &&Vector2.Distance(p,new Vector2(-60,-30))>pond
               &&!mazeNorth(p)&&!mazeEast(p);
        float roadDistance(Vector2 p)
        {
            float best=float.MaxValue;
            foreach(var q in road)best=Mathf.Min(best,Vector2.Distance(p,q));
            return best;
        }
        var treeKeys=new[]{"CheneNoueux","ArbreElance","SapinDense","SapinElance"};
        int trees=0;
        for(int attempt=0;attempt<15000&&trees<350;attempt++)
        {
            var p=new Vector2((float)(random.NextDouble()*164-82),(float)(random.NextDouble()*114-57));
            if(!safe(p,10,34,17)||roadDistance(p)<4.6f)continue;
            bool near=false;
            foreach(var q in existingTrees)if(Vector2.Distance(p,q)<4.5f){near=true;break;}
            if(near)continue;
            string key=treeKeys[(trees+random.Next(0,4))%4];
            if(p.y>24&&random.NextDouble()<.56)key=treeKeys[2+random.Next(0,2)];
            float height=7f+(float)random.NextDouble()*4.2f;
            var tree=PlaceSprite(key,"Forêt · arbre "+(++trees),forest,p.x,p.y,height,lit,cameraPosition);
            tree.transform.Find("Image 2D").GetComponent<SpriteRenderer>().flipX=random.NextDouble()>.5;
            var collider=tree.AddComponent<CapsuleCollider>();collider.center=new Vector3(0,1.3f,0);
            collider.height=2.6f;collider.radius=.72f;
            existingTrees.Add(p);
        }
        var details=new GameObject("Sous-bois · pierres, buissons et fleurs 2D").transform;
        details.SetParent(root);
        int rocks=0,bushes=0,flowers=0;
        for(int attempt=0;attempt<12000&&rocks<55;attempt++)
        {
            var p=new Vector2((float)(random.NextDouble()*164-82),(float)(random.NextDouble()*114-57));
            if(!safe(p,7,31,14)||roadDistance(p)<3.5f)continue;
            string key=new[]{"RocherPlat","PierreVerticale","RocherArrondi"}[rocks%3];
            var rock=PlaceSprite(key,"Pierre de forêt "+(++rocks),details,p.x,p.y,1.4f+(float)random.NextDouble()*1.5f,lit,cameraPosition);
            var collider=rock.AddComponent<CapsuleCollider>();collider.center=new Vector3(0,.7f,0);
            collider.height=1.4f;collider.radius=.7f;
        }
        for(int attempt=0;attempt<8000&&bushes<90;attempt++)
        {
            var p=new Vector2((float)(random.NextDouble()*164-82),(float)(random.NextDouble()*114-57));
            if(!safe(p,7,31,14)||roadDistance(p)<3f)continue;
            string key=bushes%2==0?"BuissonDense":"BuissonSauvage";
            PlaceSprite(key,"Buisson de sous-bois "+(++bushes),details,p.x,p.y,1.3f+(float)random.NextDouble()*1.2f,lit,cameraPosition);
        }
        for(int attempt=0;attempt<12000&&flowers<185;attempt++)
        {
            var p=new Vector2((float)(random.NextDouble()*164-82),(float)(random.NextDouble()*114-57));
            if(!safe(p,7,31,13)||roadDistance(p)<1.5f)continue;
            var cluster=PlaceSprite("FleursSousBois","Fleurs de sous-bois "+(++flowers),details,
                p.x,p.y,1.6f+(float)random.NextDouble()*.8f,flowerMaterial,cameraPosition);
            cluster.transform.Find("Image 2D").GetComponent<SpriteRenderer>().flipX=random.NextDouble()>.5;
        }
        Debug.Log($"CLAIRIERE_FOREST_OK addedTrees={trees} rocks={rocks} bushes={bushes} flowerClusters={flowers} existingTrees={existingTrees.Count-trees}");
        return trees;
    }

    static int BuildMazes(Transform root,Transform forest,MazePair pair,Material lit,Vector3 cameraPosition,ClairiereDayNightLighting lighting)
    {
        const float cell=2.5f;
        foreach(Transform child in Children(forest))
        {
            var p=child.position;
            bool oldMaze=child.name.StartsWith("Labyrinthe");
            bool insideNorth=Mathf.Abs(p.x+59)<20&&Mathf.Abs(p.z-32)<17.5f;
            bool insideEast=Mathf.Abs(p.x-10)<20&&Mathf.Abs(p.z+35)<17.5f;
            if(oldMaze||insideNorth||insideEast)UnityEngine.Object.DestroyImmediate(child.gameObject);
        }
        int count=0;
        var allLights=new List<Light>(lighting.LanternLights??Array.Empty<Light>());
        count+=BuildMaze(root,"Labyrinthe nord",pair.north,-59f,32f,cell,true,lit,cameraPosition,allLights);
        count+=BuildMaze(root,"Labyrinthe est",pair.east,10f,-35f,cell,false,lit,cameraPosition,allLights);
        lighting.LanternLights=allLights.ToArray();
        lighting.ApplyNight(false);
        return count;
    }

    static void BuildGardenAndRoadLanterns(Transform root,Transform paths,Material lit,Vector3 cameraPosition,
        ClairiereDayNightLighting lighting)
    {
        var garden=new GameObject("Jardin de Mère-grand · fleurs et jeux 2D").transform;
        garden.SetParent(root);
        PlaceSprite("BalancoireIsolee","Balançoire isolée",garden,65,-5,4.5f,lit,cameraPosition);
        PlaceSprite("TobogganIsole","Toboggan isolé",garden,74,-4,4.0f,lit,cameraPosition);
        var random=new System.Random(15112027);
        int gardenFlowers=0;
        foreach(var center in new[]{new Vector2(38,1),new Vector2(42,-3),new Vector2(46,-4),
            new Vector2(50,-5),new Vector2(55,-6),new Vector2(59,-7),new Vector2(62,-9),
            new Vector2(69,-10),new Vector2(76,-10),new Vector2(80,-5),new Vector2(80,3),
            new Vector2(77,10),new Vector2(76,16),new Vector2(72,22),new Vector2(66,25),
            new Vector2(60,26),new Vector2(53,27),new Vector2(45,26),new Vector2(38,22),
            new Vector2(35,14),new Vector2(34,7)})
        {
            for(int i=0;i<4;i++)
            {
                float x=center.x+(float)(random.NextDouble()*2-1)*1.4f;
                float z=center.y+(float)(random.NextDouble()*2-1)*1.2f;
                string key=(i+gardenFlowers)%3==0?"FleursSousBois":"FleursJardin";
                var flower=PlaceSprite(key,"Massif de fleurs "+(++gardenFlowers),garden,x,z,
                    1.45f+(float)random.NextDouble()*.55f,flowerMaterial,cameraPosition);
                flower.transform.Find("Image 2D").GetComponent<SpriteRenderer>().flipX=random.NextDouble()>.5;
            }
        }
        var lights=new List<Light>(lighting.LanternLights??Array.Empty<Light>());
        int gardenLanterns=0;
        foreach(var point in new[]{new Vector2(39,-3),new Vector2(52,-3),new Vector2(68,-11),
            new Vector2(79,10),new Vector2(61,25)})
        {
            AddLantern(garden,"Jardin · lanterne "+(++gardenLanterns),point,lit,cameraPosition,lights);
        }
        var used=new List<Vector2>();int roadLanterns=0;
        foreach(Transform tile in paths)
        {
            var p=new Vector2(tile.position.x,tile.position.z);
            if(DistanceToRiver(p)<8f||Vector2.Distance(p,new Vector2(52,12))<20f)continue;
            if(Mathf.Abs(p.x+59)<22&&Mathf.Abs(p.y-32)<19.5f)continue;
            if(Mathf.Abs(p.x-10)<22&&Mathf.Abs(p.y+35)<19.5f)continue;
            bool near=false;
            foreach(var q in used)if(Vector2.Distance(p,q)<14f){near=true;break;}
            if(near)continue;
            var edge=p+new Vector2(2.5f,2.5f);
            if(DistanceToRiver(edge)<7f)edge=p-new Vector2(2.5f,2.5f);
            if(DistanceToRiver(edge)<7f)continue;
            AddLantern(root,"Bord de chemin · lanterne "+(++roadLanterns),edge,lit,cameraPosition,lights);
            used.Add(p);
        }
        lighting.LanternLights=lights.ToArray();
        lighting.ApplyNight(false);
        Debug.Log($"CLAIRIERE_GARDEN_OK flowers={gardenFlowers} playground=2 gardenLanterns={gardenLanterns} roadLanterns={roadLanterns}");
    }

    static void AddLantern(Transform parent,string name,Vector2 point,Material lit,Vector3 cameraPosition,List<Light> lights)
    {
        PlaceSprite("Lanterne",name,parent,point.x,point.y,3.8f,lit,cameraPosition);
        var glow=new GameObject(name+" · lumière");glow.transform.SetParent(parent);
        glow.transform.position=new Vector3(point.x,2.9f,point.y);
        var light=glow.AddComponent<Light>();light.type=LightType.Point;
        light.color=new Color(1,.68f,.37f);light.intensity=1.9f;light.range=9f;
        light.shadows=LightShadows.None;lights.Add(light);
    }

    static int BuildMaze(Transform root,string name,MazeLayout maze,float cx,float cz,float cell,bool conifer,
        Material lit,Vector3 cameraPosition,List<Light> lights)
    {
        if(maze==null||maze.rows==null||maze.rows.Length!=maze.height)throw new Exception("Plan du "+name+" incomplet");
        var parent=new GameObject(name+" · allées et décor 2D").transform;
        parent.SetParent(root);
        int count=0,flower=0;
        for(int y=0;y<maze.height;y++)for(int x=0;x<maze.width;x++)
        {
            float wx=cx+(x-(maze.width-1)/2f)*cell;
            float wz=cz+(y-(maze.height-1)/2f)*cell;
            if(maze.rows[y].Length!=maze.width)throw new Exception("Largeur incorrecte dans "+name);
            if(maze.rows[y][x]=='1')
            {
                // Arbres hauts alternés avec des chaînes : le trajet reste lisible
                // depuis la caméra inclinée, tandis que toutes les cases sont bloquées.
                bool tree=(x+y)%2==0;
                string key=tree?(conifer?((x*3+y)%4==0?"SapinDense":"SapinElance"):
                    ((x*3+y)%4==0?"CheneNoueux":"ArbreElance")):"ChaineLabyrinthe";
                float height=tree?6.6f+((x*3+y*5)%4)*.38f:1.2f;
                var obstacle=PlaceSprite(key,$"{name} · mur {x}-{y}",parent,wx,wz,height,lit,cameraPosition);
                var box=obstacle.AddComponent<BoxCollider>();box.center=new Vector3(0,1.25f,0);
                box.size=new Vector3(cell*.94f,2.5f,cell*.94f);
                if(!tree)obstacle.transform.Find("Image 2D").position+=Vector3.up*1.2f;
                count++;
            }
            else if((x*17+y*13)%7==0 && !(x==maze.portalX&&y==maze.portalY))
            {
                PlaceSprite("FleursSousBois",$"{name} · fleurs {++flower}",parent,wx+.55f,wz+.55f,2.0f,flowerMaterial,cameraPosition);
            }
            else if((x*11+y*19)%23==0 && !(x==maze.portalX&&y==maze.portalY))
                PlaceSprite((x+y)%2==0?"RocherArrondi":"PierreVerticale",$"{name} · pierre {x}-{y}",parent,wx+.6f,wz+.5f,1.25f,lit,cameraPosition);
        }
        float px=cx+(maze.portalX-(maze.width-1)/2f)*cell;
        float pz=cz+(maze.portalY-(maze.height-1)/2f)*cell;
        PlaceSprite("TroncTeleportation",name+" · tronc de transport",parent,px,pz,3.2f,lit,cameraPosition);
        foreach(var point in new[]{new Vector2Int(2,2),new Vector2Int(12,2),new Vector2Int(2,10),new Vector2Int(12,10),new Vector2Int(7,7)})
        {
            var safe=NearestOpen(maze,point.x,point.y);
            float lx=cx+(safe.x-(maze.width-1)/2f)*cell;
            float lz=cz+(safe.y-(maze.height-1)/2f)*cell;
            PlaceSprite("Lanterne",name+" · lanterne",parent,lx+.5f,lz+.5f,3.8f,lit,cameraPosition);
            var glow=new GameObject("Lueur chaude");glow.transform.SetParent(parent);
            glow.transform.position=new Vector3(lx+.5f,2.9f,lz+.5f);
            var light=glow.AddComponent<Light>();light.type=LightType.Point;
            light.color=new Color(1,.68f,.37f);light.intensity=2.2f;light.range=9.5f;
            light.shadows=LightShadows.None;lights.Add(light);
        }
        Debug.Log($"CLAIRIERE_MAZE_OK {name} walls={count} flowers={flower} lanterns=5 entry={maze.entryX},{maze.entryY} exit={maze.exitX},{maze.exitY}");
        return count;
    }

    static Vector2Int NearestOpen(MazeLayout maze,int x,int y)
    {
        Vector2Int best=new Vector2Int(maze.entryX,maze.entryY);int distance=int.MaxValue;
        for(int yy=1;yy<maze.height-1;yy++)for(int xx=1;xx<maze.width-1;xx++)
        {
            if(maze.rows[yy][xx]!='0')continue;
            int d=(xx-x)*(xx-x)+(yy-y)*(yy-y);
            if(d<distance){distance=d;best=new Vector2Int(xx,yy);}
        }
        return best;
    }

    static GameObject PlaceSprite(string key,string name,Transform parent,float x,float z,float height,Material lit,Vector3 cameraPosition)
    {
        var spec=GetSprite(key);
        var root=new GameObject(name);root.transform.SetParent(parent);
        root.transform.position=new Vector3(x,0,z);
        var visual=new GameObject("Image 2D");visual.transform.SetParent(root.transform);
        float square=height/Mathf.Max(.05f,spec.visible);
        visual.transform.position=new Vector3(x,(.5f-spec.bottom)*square,z);
        visual.transform.localScale=Vector3.one*square;
        var direction=new Vector3(cameraPosition.x-x,0,cameraPosition.z-z).normalized;
        visual.transform.rotation=Quaternion.LookRotation(direction,Vector3.up);
        var renderer=visual.AddComponent<SpriteRenderer>();renderer.sprite=spec.sprite;renderer.sharedMaterial=lit;
        return root;
    }

    static void CreateFlowerImage()
    {
        string path=Sprites+"FleursClairiere.png";
        if(File.Exists(path))return;
        var tex=new Texture2D(128,128,TextureFormat.RGBA32,false);
        var clear=new Color32[128*128];tex.SetPixels32(clear);
        void Disc(int cx,int cy,int radius,Color color)
        {
            for(int y=Math.Max(0,cy-radius);y<Math.Min(128,cy+radius);y++)
            for(int x=Math.Max(0,cx-radius);x<Math.Min(128,cx+radius);x++)
                if((x-cx)*(x-cx)+(y-cy)*(y-cy)<=radius*radius)tex.SetPixel(x,y,color);
        }
        foreach(var item in new[]{(36,64,new Color(.94f,.49f,.65f)),(84,82,new Color(.97f,.87f,.51f)),(61,45,new Color(.83f,.75f,.96f))})
        {
            for(int y=15;y<item.Item2;y++)for(int x=item.Item1-1;x<=item.Item1+1;x++)tex.SetPixel(x,y,new Color(.26f,.50f,.25f));
            for(int i=0;i<5;i++)
            {
                float a=i*Mathf.PI*2/5;
                Disc(item.Item1+Mathf.RoundToInt(Mathf.Cos(a)*11),item.Item2+Mathf.RoundToInt(Mathf.Sin(a)*11),8,item.Item3);
            }
            Disc(item.Item1,item.Item2,8,new Color(.98f,.70f,.28f));
        }
        tex.Apply();File.WriteAllBytes(path,tex.EncodeToPNG());UnityEngine.Object.DestroyImmediate(tex);
        AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
    }

    static void ReplaceModel(GameObject old,string key,Material lit,Vector3 cameraPosition)
    {
        var b=BoundsOf(old);
        var spec=GetSprite(key);
        var go=new GameObject(old.name+" · 2D");
        go.transform.SetParent(old.transform.parent,true);
        float height=b.size.y;
        float square=height/Mathf.Max(.05f,spec.visible);
        go.transform.position=new Vector3(b.center.x,(.5f-spec.bottom)*square+b.min.y,b.center.z);
        go.transform.localScale=Vector3.one*square;
        var direction=new Vector3(cameraPosition.x-b.center.x,0,cameraPosition.z-b.center.z).normalized;
        go.transform.rotation=Quaternion.LookRotation(direction,Vector3.up);
        var renderer=go.AddComponent<SpriteRenderer>();renderer.sprite=spec.sprite;renderer.sharedMaterial=lit;
        if(key=="MaisonMereGrand")
        {
            var box=go.AddComponent<BoxCollider>();box.size=new Vector3(b.size.x/square,b.size.y/square,b.size.z/square);
            box.center=new Vector3(0,b.center.y/square,0);
        }
        if(key=="Lanterne")
        {
            foreach(Transform child in Children(old.transform))if(child.name=="Lueur chaude")child.SetParent(go.transform,true);
        }
        UnityEngine.Object.DestroyImmediate(old);
    }

    static (Sprite sprite,float bottom,float visible) GetSprite(string key)
    {
        if(cache.TryGetValue(key,out var value))return value;
        string path=Sprites+key+".png";
        var importer=AssetImporter.GetAtPath(path) as TextureImporter;
        if(importer==null)throw new Exception("Image 2D absente : "+path);
        importer.textureType=TextureImporterType.Sprite;
        importer.spriteImportMode=SpriteImportMode.Single;
        importer.spritePixelsPerUnit=1024f;
        importer.alphaIsTransparency=true;
        importer.isReadable=true;
        importer.textureCompression=TextureImporterCompression.Uncompressed;
        importer.mipmapEnabled=false;
        importer.SaveAndReimport();
        var texture=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        var sprite=AssetDatabase.LoadAssetAtPath<Sprite>(path);
        int low=texture.height,high=0;
        var pixels=texture.GetPixels32();
        for(int y=0;y<texture.height;y++)for(int x=0;x<texture.width;x++)
            if(pixels[y*texture.width+x].a>16){low=Math.Min(low,y);high=Math.Max(high,y);}
        if(high<low)throw new Exception("Image 2D vide : "+path);
        value=(sprite,(float)low/texture.height,(float)(high-low+1)/texture.height);
        cache[key]=value;
        return value;
    }

    static string AssetKey(GameObject go)
    {
        string path=PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(go);
        return string.IsNullOrEmpty(path)?null:Path.GetFileNameWithoutExtension(path);
    }
    static Bounds BoundsOf(GameObject go)
    {
        var renderers=go.GetComponentsInChildren<Renderer>(true);
        if(renderers.Length==0)throw new Exception("Aucun renderer : "+go.name);
        var b=renderers[0].bounds;
        for(int i=1;i<renderers.Length;i++)b.Encapsulate(renderers[i].bounds);
        return b;
    }
    static List<Transform> Children(Transform t)
    {
        var result=new List<Transform>();foreach(Transform child in t)result.Add(child);return result;
    }
    static void Capture(Camera camera,string path)
    {
        var rt=new RenderTexture(1400,920,24);camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;
        var pixels=new Texture2D(1400,920,TextureFormat.RGB24,false);
        pixels.ReadPixels(new Rect(0,0,1400,920),0,0);pixels.Apply();
        Directory.CreateDirectory(Path.GetDirectoryName(path));File.WriteAllBytes(path,pixels.EncodeToPNG());
        camera.targetTexture=null;RenderTexture.active=null;
        UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(pixels);
    }
}
