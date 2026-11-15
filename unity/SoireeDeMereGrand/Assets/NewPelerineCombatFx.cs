using UnityEngine;

// Local presentation of the shared hammer-impact event. The impact is emitted
// by gameplay only when the weapon reaches a wolf, never on button press.
public sealed class NewPelerineCombatFx : MonoBehaviour
{
    public Texture2D Pow,Paw;
    public Texture2D DustSprite;
    public AudioClip ThirdHitVoice;
    public Camera ViewCamera;
    struct Badge { public Vector3 World; public float At; public int Slot; public bool Pow; }
    readonly Badge[] badges=new Badge[3];
    int hits;
    public int ComboCount=>hits;
    float lastHit;
    float subtitleUntil;
    AudioSource voice;
    GUIStyle counterStyle;

    void Awake()
    {
        voice=gameObject.AddComponent<AudioSource>();voice.playOnAwake=false;
        voice.spatialBlend=0f;voice.pitch=.84f;
    }

    public void PlayHit(Vector3 point,int comboStep,bool heavy)
    {
        if(Time.time-lastHit>2f)hits=0;
        hits=comboStep;lastHit=Time.time;
        badges[(hits-1)%badges.Length]=new Badge
        {World=point,At=Time.unscaledTime,Slot=(hits-1)%3,Pow=hits%2==1};
        if(!heavy)return;
        MakeBurst(point,48,8f,.48f,new Color(.89f,.72f,.47f,.35f),.12f,1.15f,DustSprite);
        MakeBurst(point,24,1.2f,.7f,new Color(.49f,.37f,.28f,.18f),.24f,.7f,DustSprite);
        foreach(var camera in Camera.allCameras)
        {
            if(!camera || !camera.enabled)continue;
            var shake=camera.GetComponent<NewPelerineCameraShake>();
            if(!shake)shake=camera.gameObject.AddComponent<NewPelerineCameraShake>();
            shake.Pulse(.45f,.016f);
        }
        if(ThirdHitVoice)voice.PlayOneShot(ThirdHitVoice);
        subtitleUntil=Time.unscaledTime+1.2f;
    }

    static void MakeBurst(Vector3 point,int count,float speed,float life,Color color,float size,float radius,Texture2D sprite)
    {
        var go=new GameObject("Pèlerine · impact · Particle System");
        go.transform.position=new Vector3(point.x,.04f,point.z);
        var particles=go.AddComponent<ParticleSystem>();
        var main=particles.main;main.loop=false;main.duration=.1f;
        main.startLifetime=life;main.startSpeed=speed;main.startSize=size;
        main.startColor=color;main.simulationSpace=ParticleSystemSimulationSpace.World;
        var emission=particles.emission;emission.rateOverTime=0;
        emission.SetBursts(new[]{new ParticleSystem.Burst(0,(short)count)});
        var shape=particles.shape;shape.shapeType=ParticleSystemShapeType.Circle;
        shape.radius=radius;shape.rotation=new Vector3(90,0,0);
        var shader=Shader.Find("Legacy Shaders/Particles/Alpha Blended");
        if(!shader)shader=Shader.Find("Sprites/Default");
        if(shader)
        {
            var material=new Material(shader);
            material.mainTexture=sprite?sprite:Texture2D.whiteTexture;
            go.GetComponent<ParticleSystemRenderer>().sharedMaterial=material;
            Destroy(material,2f);
        }
        particles.Clear();particles.Play();Destroy(go,2f);
    }

    void OnGUI()
    {
        var camera=ViewCamera?ViewCamera:Camera.main;if(!camera)return;
        for(int i=0;i<badges.Length;i++)
        {
            var badge=badges[i];float age=Time.unscaledTime-badge.At;
            if(badge.At<=0 || age<0 || age>.85f)continue;
            var texture=badge.Pow?Pow:Paw;if(!texture)continue;
            var screen=camera.WorldToScreenPoint(badge.World);
            if(screen.z<=0)continue;
            float x=screen.x-60+(badge.Slot-1)*82;
            float y=Screen.height-screen.y-80-age*80-badge.Slot*17;
            GUI.color=new Color(1,1,1,Mathf.Clamp01((.85f-age)*3));
            GUI.DrawTexture(new Rect(x,y,125,90),texture,ScaleMode.ScaleToFit,true);
        }
        GUI.color=Color.white;
        if(hits==0 || Time.time-lastHit>1.7f)return;
        var pos=camera.WorldToScreenPoint(transform.position+Vector3.up*1.45f);
        if(pos.z<=0)return;
        if(counterStyle==null)
        {counterStyle=new GUIStyle(GUI.skin.label){fontSize=23,fontStyle=FontStyle.Bold,alignment=TextAnchor.MiddleCenter};
         counterStyle.normal.textColor=new Color(1f,.84f,.36f);}
        GUI.Label(new Rect(pos.x-85,Screen.height-pos.y-25,170,42),"COMBO  ×"+hits,counterStyle);
        if(Time.unscaledTime<subtitleUntil)
            GUI.Label(new Rect(pos.x-110,Screen.height-pos.y-65,220,36),"Prends ça !",counterStyle);
    }
}

[DefaultExecutionOrder(1000)]
public sealed class NewPelerineCameraShake : MonoBehaviour
{
    Camera cameraComponent;
    float until,amount;
    void Awake(){cameraComponent=GetComponent<Camera>();}
    public void Pulse(float duration,float strength)
    {until=Mathf.Max(until,Time.unscaledTime+duration);amount=Mathf.Max(amount,strength);}
    void LateUpdate()
    {
        if(!cameraComponent)return;
        cameraComponent.ResetProjectionMatrix();
        if(Time.unscaledTime>=until){amount=0;return;}
        float fade=Mathf.Clamp01((until-Time.unscaledTime)/.45f);
        var projection=cameraComponent.projectionMatrix;
        projection.m02+=Random.Range(-amount,amount)*fade;
        projection.m12+=Random.Range(-amount,amount)*fade;
        cameraComponent.projectionMatrix=projection;
    }
    void OnDisable(){if(cameraComponent)cameraComponent.ResetProjectionMatrix();}
}
