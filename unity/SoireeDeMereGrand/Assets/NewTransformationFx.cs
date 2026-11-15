using System;
using System.Collections;
using UnityEngine;

// Particle System owns the motion. This component only starts/stops effects and reveals the model.
public sealed class NewTransformationFx : MonoBehaviour
{
    public bool Playing { get; private set; }
    public SkinnedMeshRenderer GoldOutlineBody;
    ParticleSystem ringLow,ringHigh,sphere,sparks,smoke,lightning;
    Light flash;
    Material particleMaterial,goldOutlineMaterial;
    Mesh boltMesh;
    Coroutine sequence;

    void Awake()
    {
        var shader=Shader.Find("MereGrand/BoostParticle");
        if(!shader){Debug.LogError("TRANSFORMATION_PARTICLE_SHADER_MISSING");return;}
        particleMaterial=new Material(shader);
        var outlineShader=Shader.Find("MereGrand/RubineNeonOutline");
        if(outlineShader)
        {
            goldOutlineMaterial=new Material(outlineShader);
            goldOutlineMaterial.SetColor("_OutlineColor",new Color(1f,.63f,.08f,.9f));
            goldOutlineMaterial.SetFloat("_OutlineWidth",.016f);
        }
        flash=new GameObject("Lumière de transformation").AddComponent<Light>();
        flash.transform.SetParent(transform,false);flash.transform.localPosition=Vector3.up*.65f;
        flash.type=LightType.Point;flash.range=3f;flash.intensity=0;
        flash.shadows=LightShadows.None;
    }
    public void PlayGold(bool revealPelerine,Action reveal)
    {
        if(Playing)return;
        if(!particleMaterial){reveal?.Invoke();return;}
        if(!ringLow)
        {
            ringLow=Make("Anneau or inférieur",new Color(1f,.49f,.04f),.26f,.48f,.035f,85,.75f,3.2f,false);
            ringHigh=Make("Anneau or supérieur",new Color(1f,.78f,.2f),.95f,.52f,.026f,75,.7f,-2.7f,false);
            sphere=Make("Bulle brillante",new Color(1f,.68f,.14f),.62f,.66f,.033f,125,.8f,1.4f,true);
            sparks=Make("Ornements et étincelles",new Color(1f,.9f,.48f),.62f,.5f,.055f,35,.55f,1.1f,true);
            GoldTrails(ringLow,.22f,.85f);
            GoldTrails(ringHigh,.22f,.85f);
            GoldTrails(sphere,.32f,.2f);
        }
        if(!smoke)smoke=MakeSmoke();
        var goldSmoke=smoke.main;goldSmoke.startColor=new Color(.72f,.64f,.51f,.32f);
        if(sequence!=null)StopCoroutine(sequence);
        sequence=StartCoroutine(GoldSequence(revealPelerine,reveal));
    }
    public void PlayWolf(bool revealWolf,Action reveal)
    {
        if(Playing)return;
        if(!particleMaterial){reveal?.Invoke();return;}
        if(!ringLow)
        {
            ringLow=Make("Tourbillon rouge inférieur",new Color(1f,.03f,.08f),.32f,.75f,.06f,110,.6f,5.5f,false);
            ringHigh=Make("Tourbillon violet supérieur",new Color(.65f,.03f,.95f),1.02f,.78f,.05f,105,.55f,-6f,false);
            lightning=Make("Éclairs néon · Particle System",new Color(1f,.16f,.28f),.72f,.72f,.65f,46,.18f,8f,true);
            boltMesh=MakeBoltMesh();
            var renderer=lightning.GetComponent<ParticleSystemRenderer>();
            renderer.renderMode=ParticleSystemRenderMode.Mesh;renderer.mesh=boltMesh;
            var noise=lightning.noise;noise.enabled=true;noise.strength=.25f;noise.frequency=18f;
            var electricVelocity=lightning.velocityOverLifetime;
            electricVelocity.y=new ParticleSystem.MinMaxCurve(-.85f,.85f);
            var electricColors=lightning.colorOverLifetime;
            var electricGradient=new Gradient();
            electricGradient.SetKeys(new[]{new GradientColorKey(new Color(1f,.05f,.12f),0),
                new GradientColorKey(new Color(1f,.2f,.55f),.6f),new GradientColorKey(Color.white,1)},
                new[]{new GradientAlphaKey(0,0),new GradientAlphaKey(1,.15f),
                    new GradientAlphaKey(.9f,.75f),new GradientAlphaKey(0,1)});
            electricColors.color=electricGradient;
        }
        if(!smoke)smoke=MakeSmoke();
        var wolfSmoke=smoke.main;wolfSmoke.startColor=new Color(.25f,.21f,.29f,.78f);
        if(sequence!=null)StopCoroutine(sequence);
        sequence=StartCoroutine(WolfSequence(revealWolf,reveal));
    }
    ParticleSystem Make(string name,Color color,float y,float radius,float size,float rate,float lifetime,float orbit,bool sphereShape)
    {
        var go=new GameObject(name);go.transform.SetParent(transform,false);go.transform.localPosition=Vector3.up*y;
        var ps=go.AddComponent<ParticleSystem>();
        var main=ps.main;main.playOnAwake=false;main.loop=true;main.duration=1f;
        main.simulationSpace=ParticleSystemSimulationSpace.Local;
        main.startColor=color;main.startSize=size;main.startSpeed=0;
        main.startLifetime=lifetime;main.maxParticles=180;
        var emission=ps.emission;emission.rateOverTime=rate;
        var shape=ps.shape;shape.shapeType=sphereShape?ParticleSystemShapeType.Sphere:ParticleSystemShapeType.Circle;
        shape.radius=radius;shape.radiusThickness=sphereShape?0f:0f;
        if(!sphereShape)shape.rotation=new Vector3(90,0,0);
        var velocity=ps.velocityOverLifetime;velocity.enabled=true;
        velocity.space=ParticleSystemSimulationSpace.Local;velocity.orbitalY=orbit;
        var colorOver=ps.colorOverLifetime;colorOver.enabled=true;
        var gradient=new Gradient();gradient.SetKeys(
            new[]{new GradientColorKey(Color.white,0),new GradientColorKey(Color.white,1)},
            new[]{new GradientAlphaKey(0,0),new GradientAlphaKey(1,.18f),
                new GradientAlphaKey(.85f,.65f),new GradientAlphaKey(0,1)});
        colorOver.color=gradient;
        var renderer=ps.GetComponent<ParticleSystemRenderer>();renderer.sharedMaterial=particleMaterial;
        renderer.renderMode=ParticleSystemRenderMode.Billboard;
        renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        renderer.receiveShadows=false;
        ps.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        return ps;
    }
    ParticleSystem MakeSmoke()
    {
        var ps=Make("Fumée de dissipation · Particle System",new Color(.17f,.1f,.2f,.85f),
            .62f,.38f,.38f,0,.65f,4f,true);
        var main=ps.main;main.loop=false;main.duration=.55f;
        main.startSize=new ParticleSystem.MinMaxCurve(.24f,.5f);
        main.startSpeed=new ParticleSystem.MinMaxCurve(.45f,1.2f);
        main.maxParticles=85;
        var emission=ps.emission;emission.rateOverTime=0;
        emission.SetBursts(new[]{new ParticleSystem.Burst(0,62)});
        return ps;
    }
    static Mesh MakeBoltMesh()
    {
        float[] x={.02f,-.11f,.08f,-.06f,.12f,-.08f,.03f};
        var vertices=new Vector3[x.Length*2];var uv=new Vector2[vertices.Length];
        var triangles=new int[(x.Length-1)*6];
        for(int i=0;i<x.Length;i++)
        {
            float y=(i/(float)(x.Length-1)-.5f)*1.3f;
            vertices[i*2]=new Vector3(x[i]-.025f,y,0);
            vertices[i*2+1]=new Vector3(x[i]+.025f,y,0);
            uv[i*2]=new Vector2(.48f,i/(float)(x.Length-1));
            uv[i*2+1]=new Vector2(.52f,i/(float)(x.Length-1));
            if(i==x.Length-1)continue;
            int t=i*6,v=i*2;
            triangles[t]=v;triangles[t+1]=v+2;triangles[t+2]=v+1;
            triangles[t+3]=v+1;triangles[t+4]=v+2;triangles[t+5]=v+3;
        }
        var mesh=new Mesh{name="Éclair néon anguleux"};
        mesh.vertices=vertices;mesh.uv=uv;mesh.triangles=triangles;mesh.RecalculateBounds();
        return mesh;
    }
    void GoldTrails(ParticleSystem ps,float lifetime,float ratio)
    {
        var trail=ps.trails;trail.enabled=true;trail.ratio=ratio;trail.lifetime=lifetime;
        ps.GetComponent<ParticleSystemRenderer>().trailMaterial=particleMaterial;
    }
    void GoldOutline(bool enabled)
    {
        if(GoldOutlineBody)GoldOutlineBody.enabled=enabled;
    }
    public void AttachGoldOutline(SkinnedMeshRenderer source)
    {
        if(!source || !goldOutlineMaterial)return;
        if(GoldOutlineBody && GoldOutlineBody.transform.parent==source.transform)return;
        if(GoldOutlineBody)Destroy(GoldOutlineBody.gameObject);
        var go=new GameObject("Contour or néon");go.transform.SetParent(source.transform,false);
        var outline=go.AddComponent<SkinnedMeshRenderer>();
        outline.sharedMesh=source.sharedMesh;outline.bones=source.bones;outline.rootBone=source.rootBone;
        outline.sharedMaterial=goldOutlineMaterial;outline.updateWhenOffscreen=true;
        outline.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        outline.enabled=false;GoldOutlineBody=outline;
    }
    IEnumerator GoldSequence(bool revealPelerine,Action reveal)
    {
        Playing=true;flash.color=new Color(1f,.65f,.15f);
        if(!revealPelerine)
        {
            smoke.Play(true);yield return new WaitForSeconds(.12f);
            reveal?.Invoke();yield return new WaitForSeconds(.5f);
        }
        else
        {
            GoldOutline(true);ringLow.Play(true);ringHigh.Play(true);sphere.Play(true);sparks.Play(true);
            float time=0;
            while(time<.8f)
            {
                time+=Time.deltaTime;flash.intensity=2.6f*Mathf.SmoothStep(0,1,time/.55f);
                yield return null;
            }
            smoke.Play(true);yield return new WaitForSeconds(.17f);
            reveal?.Invoke();GoldOutline(false);
            ringLow.Stop(true,ParticleSystemStopBehavior.StopEmitting);
            ringHigh.Stop(true,ParticleSystemStopBehavior.StopEmitting);
            sphere.Stop(true,ParticleSystemStopBehavior.StopEmitting);
            sparks.Stop(true,ParticleSystemStopBehavior.StopEmitting);
            float fade=0;
            while(fade<.7f){fade+=Time.deltaTime;flash.intensity=2.6f*(1f-Mathf.Clamp01(fade/.7f));yield return null;}
        }
        flash.intensity=0;GoldOutline(false);Playing=false;sequence=null;
    }
    IEnumerator WolfSequence(bool revealWolf,Action reveal)
    {
        Playing=true;flash.color=new Color(1f,.02f,.16f);
        if(!revealWolf)
        {
            smoke.Play(true);yield return new WaitForSeconds(.12f);
            reveal?.Invoke();yield return new WaitForSeconds(.5f);
        }
        else
        {
            ringLow.Play(true);ringHigh.Play(true);lightning.Play(true);
            float time=0;
            while(time<.75f){time+=Time.deltaTime;flash.intensity=2.4f*Mathf.SmoothStep(0,1,time/.5f);yield return null;}
            smoke.Play(true);yield return new WaitForSeconds(.17f);
            reveal?.Invoke();
            ringLow.Stop(true,ParticleSystemStopBehavior.StopEmitting);
            ringHigh.Stop(true,ParticleSystemStopBehavior.StopEmitting);
            lightning.Stop(true,ParticleSystemStopBehavior.StopEmitting);
            float fade=0;
            while(fade<.55f){fade+=Time.deltaTime;flash.intensity=2.4f*(1f-Mathf.Clamp01(fade/.55f));yield return null;}
        }
        flash.intensity=0;Playing=false;sequence=null;
    }
    void OnDestroy()
    {
        if(particleMaterial)Destroy(particleMaterial);
        if(goldOutlineMaterial)Destroy(goldOutlineMaterial);
        if(boltMesh)Destroy(boltMesh);
    }
}
