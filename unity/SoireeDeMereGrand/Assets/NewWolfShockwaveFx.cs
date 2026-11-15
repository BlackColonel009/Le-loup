using UnityEngine;

// One-shot particles are animated by Unity's Particle System at landing.
public sealed class NewWolfShockwaveFx : MonoBehaviour
{
    public const float Radius=5f;
    ParticleSystem wave,dust;
    Material material;
    void Awake()
    {
        var shader=Shader.Find("MereGrand/BoostParticle");
        if(!shader){Debug.LogError("SHOCKWAVE_PARTICLE_SHADER_MISSING");return;}
        material=new Material(shader);
        wave=Create("Onde de choc · 5 m",new Color(.84f,.75f,.59f,.65f),.12f,8f,.63f,100);
        dust=Create("Poussière de l'atterrissage",new Color(.58f,.5f,.42f,.55f),.36f,5.8f,.86f,85);
    }
    ParticleSystem Create(string title,Color color,float size,float speed,float lifetime,short count)
    {
        var root=new GameObject(title);root.transform.SetParent(transform,false);
        root.transform.localRotation=Quaternion.Euler(-90f,0,0);
        var ps=root.AddComponent<ParticleSystem>();
        var main=ps.main;main.playOnAwake=false;main.loop=false;
        main.duration=1f;main.startLifetime=lifetime;main.startSpeed=speed;
        main.startSize=size;main.startColor=color;
        main.simulationSpace=ParticleSystemSimulationSpace.World;
        main.maxParticles=count;
        var emission=ps.emission;emission.enabled=true;emission.rateOverTime=0;
        emission.SetBursts(new[]{new ParticleSystem.Burst(0,count)});
        var shape=ps.shape;shape.shapeType=ParticleSystemShapeType.Cone;
        shape.angle=87f;shape.radius=.08f;shape.length=0;
        var fade=ps.colorOverLifetime;fade.enabled=true;
        var gradient=new Gradient();
        gradient.SetKeys(new[]{new GradientColorKey(Color.white,0),new GradientColorKey(Color.white,1)},
            new[]{new GradientAlphaKey(0,0),new GradientAlphaKey(1,.12f),
                new GradientAlphaKey(.65f,.55f),new GradientAlphaKey(0,1)});
        fade.color=gradient;
        var render=ps.GetComponent<ParticleSystemRenderer>();
        render.sharedMaterial=material;render.renderMode=ParticleSystemRenderMode.Billboard;
        ps.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        return ps;
    }
    public void Play(Vector3 impact)
    {
        foreach(var system in new[]{wave,dust})
        {
            if(!system)continue;
            system.transform.position=impact+Vector3.up*.08f;
            system.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
            system.Play(true);
        }
    }
    void OnDestroy(){if(material)Destroy(material);}
}
