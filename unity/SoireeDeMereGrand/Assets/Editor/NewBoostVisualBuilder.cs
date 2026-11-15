using UnityEditor;
using UnityEngine;

// Editor-only assembly: Unity components own every visual animation at runtime.
public static class NewBoostVisualBuilder
{
    const string Folder="Assets/Refonte/Boost/";
    public static void Attach(Transform root,Transform pivot,NewBoostKind kind)
    {
        var clip=AssetDatabase.LoadAssetAtPath<AnimationClip>(Folder+"Boost_Rotation.anim");
        if(clip==null)
        {
            clip=new AnimationClip{name="Rotation et flottement des boosts",legacy=true,wrapMode=WrapMode.Loop};
            AnimationUtility.SetEditorCurve(clip,EditorCurveBinding.FloatCurve("",typeof(Transform),"localEulerAnglesRaw.y"),
                AnimationCurve.Linear(0,0,8,360));
            var bob=new AnimationCurve();
            for(int i=0;i<=8;i++)bob.AddKey(i,i%4==1?.07f:i%4==3?-.07f:0);
            AnimationUtility.SetEditorCurve(clip,EditorCurveBinding.FloatCurve("",typeof(Transform),"localPosition.y"),bob);
            AssetDatabase.CreateAsset(clip,Folder+"Boost_Rotation.anim");
        }
        var animation=pivot.gameObject.AddComponent<Animation>();
        animation.AddClip(clip,"BoostRotation");animation.clip=clip;
        animation.playAutomatically=true;animation.wrapMode=WrapMode.Loop;

        var material=AssetDatabase.LoadAssetAtPath<Material>(Folder+"Boost_Particules.mat");
        if(material==null)
        {
            material=new Material(Shader.Find("MereGrand/BoostParticle"));
            AssetDatabase.CreateAsset(material,Folder+"Boost_Particules.mat");
        }
        var color=ColorFor(kind);
        MakeParticles(root,"Couronne basse · Particle System",material,color,.16f,.42f,55,.75f,.07f,false,1.5f,kind);
        MakeParticles(root,"Couronne haute · Particle System",material,color,.64f,.48f,55,.75f,.07f,false,-1.3f,kind);
        MakeParticles(root,"Poussière magique · Particle System",material,color,.35f,.3f,9,1.2f,.09f,true,.6f,kind);
        if(kind==NewBoostKind.CursedArm)
            MakeParticles(root,"Éclairs noirs · Particle System",material,Color.black,.4f,.32f,16,.38f,.045f,true,3f,kind,true);
        var glow=new GameObject("Lumière de l'artéfact").AddComponent<Light>();
        glow.transform.SetParent(root,false);glow.transform.localPosition=Vector3.up*.45f;
        glow.type=LightType.Point;glow.color=color;glow.range=1.7f;glow.intensity=1.2f;
        glow.shadows=LightShadows.None;
    }
    static Color ColorFor(NewBoostKind kind)
    {
        if(kind==NewBoostKind.Cane)return new Color(1,.67f,.13f);
        if(kind==NewBoostKind.Hood)return new Color(.18f,.52f,1f);
        if(kind==NewBoostKind.AlphaHeart)return new Color(.85f,.18f,.34f);
        return new Color(1,.1f,.15f);
    }
    static void MakeParticles(Transform parent,string name,Material material,Color color,
        float height,float radius,float rate,float lifetime,float size,bool rising,float orbital,
        NewBoostKind kind,bool trails=false)
    {
        var go=new GameObject(name);go.transform.SetParent(parent,false);
        go.transform.localPosition=Vector3.up*height;
        var ps=go.AddComponent<ParticleSystem>();
        var main=ps.main;
        main.loop=true;main.duration=1;main.playOnAwake=true;
        main.simulationSpace=ParticleSystemSimulationSpace.Local;
        main.startLifetime=lifetime;main.startSpeed=rising?.1f:0f;
        main.startSize=size;main.startColor=kind==NewBoostKind.AlphaHeart?Color.white:color;
        main.maxParticles=rising?32:64;
        var emission=ps.emission;emission.rateOverTime=rate;
        var shape=ps.shape;shape.shapeType=rising?ParticleSystemShapeType.Sphere:ParticleSystemShapeType.Circle;
        shape.radius=radius;shape.radiusThickness=rising?1f:0f;
        if(!rising)shape.rotation=new Vector3(90,0,0);
        var velocity=ps.velocityOverLifetime;velocity.enabled=true;
        velocity.space=ParticleSystemSimulationSpace.Local;
        velocity.orbitalY=orbital;
        if(rising)velocity.y=.22f;
        var gradient=new Gradient();
        if(kind==NewBoostKind.AlphaHeart)
            gradient.SetKeys(new[]{new GradientColorKey(new Color(1,.12f,.15f),0),
                new GradientColorKey(new Color(.53f,.13f,.9f),1)},
                new[]{new GradientAlphaKey(0,0),new GradientAlphaKey(.85f,.2f),
                    new GradientAlphaKey(.8f,.7f),new GradientAlphaKey(0,1)});
        else gradient.SetKeys(new[]{new GradientColorKey(Color.white,0),
                new GradientColorKey(Color.white,1)},
                new[]{new GradientAlphaKey(0,0),new GradientAlphaKey(.9f,.2f),
                    new GradientAlphaKey(.75f,.7f),new GradientAlphaKey(0,1)});
        var overLife=ps.colorOverLifetime;overLife.enabled=true;overLife.color=gradient;
        if(trails)
        {
            var trail=ps.trails;trail.enabled=true;trail.ratio=1;
            trail.lifetime=.5f;
        }
        var renderer=ps.GetComponent<ParticleSystemRenderer>();
        renderer.renderMode=ParticleSystemRenderMode.Billboard;
        renderer.sharedMaterial=material;
        if(trails)renderer.trailMaterial=material;
        renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        renderer.receiveShadows=false;
    }
}
