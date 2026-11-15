using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

// A live Rubine can supply Crouched/Downed from her own controller.
public sealed class NewWolfTarget : MonoBehaviour
{
    public int Hearts=3;
    public bool Crouched, Downed, Hidden, Invisible;
    public Animator Skin;
    RubineHealth health;
    public Transform Chest { get; private set; }
    public Transform GripPoint { get; private set; }
    public AnimationClip Idle,Impact,Crouch,Hit,KipUp,RollKicking,BrutalAssassination;
    public string DeathClipName { get; private set; }
    PlayableGraph graph;
    AnimationMixerPlayable mixer;
    AnimationClipPlayable idlePlayable,impactPlayable,crouchPlayable,hitPlayable,kipPlayable,brutalPlayable,rollPlayable;
    float rollElapsed,rollMoved;
    Vector3 rollDirection;
    float rollDistance;
    bool brutalDeath;
    float hitTime;
    float hitElapsed;
    const float HitDuration=.78f;
    float hitDistance=.12f;
    float grabTime;
    float recoveryTime;
    Vector3 hitDirection;
    Quaternion hitStartRotation;
    public bool Invulnerable => Hearts<=0 ||
        (GetComponent<NewBoostGameplay>()?.PelerineShown ?? false);
    public bool Grabbed { get; private set; }
    public bool Recovering { get; private set; }
    public bool CanDevour => !Invulnerable && (Crouched || Downed) && !Grabbed && !Recovering;
    void Awake()
    {
        health=GetComponent<RubineHealth>();
        if(!TryGetComponent<Collider>(out _))
        {
            var body=gameObject.AddComponent<CapsuleCollider>();
            body.center=new Vector3(0,.62f,0);body.height=1.24f;body.radius=.27f;
        }
        if(Skin && Skin.isHuman)Chest=Skin.GetBoneTransform(HumanBodyBones.Chest);
        if(!Skin || !Idle || !Impact)return;
        Skin.applyRootMotion=false;
        var damage=System.Array.Find(Resources.LoadAll<AnimationClip>("RubineMoves/degats"),
            clip=>!clip.name.StartsWith("__preview__"));
        if(damage)Hit=damage;
        RollKicking=RollKicking?RollKicking:System.Array.Find(Resources.LoadAll<AnimationClip>("RubineMoves/Roll Kicking"),
            clip=>!clip.name.StartsWith("__preview__"));
        BrutalAssassination=BrutalAssassination?BrutalAssassination:System.Array.Find(Resources.LoadAll<AnimationClip>("RubineMoves/Brutal Assassination"),
            clip=>!clip.name.StartsWith("__preview__"));
        if(!KipUp)KipUp=System.Array.Find(Resources.LoadAll<AnimationClip>("RubineMoves/Kip Up"),
            clip=>!clip.name.StartsWith("__preview__"));
        var contact=Resources.Load<AnimationClip>("RubineMoves/Rubine_Recul_Contact");
        if(contact && !damage)Hit=contact;
        graph=PlayableGraph.Create("Rubine wolf contact");
        mixer=AnimationMixerPlayable.Create(graph,7);
        idlePlayable=AnimationClipPlayable.Create(graph,Idle);
        impactPlayable=AnimationClipPlayable.Create(graph,Impact);impactPlayable.SetSpeed(0);
        if(Crouch){crouchPlayable=AnimationClipPlayable.Create(graph,Crouch);crouchPlayable.SetSpeed(0);crouchPlayable.SetTime(Crouch.length*.6f);}
        hitPlayable=AnimationClipPlayable.Create(graph,Hit?Hit:Impact);hitPlayable.SetSpeed(0);
        if(KipUp){kipPlayable=AnimationClipPlayable.Create(graph,KipUp);kipPlayable.SetSpeed(0);graph.Connect(kipPlayable,0,mixer,4);}
        if(BrutalAssassination){brutalPlayable=AnimationClipPlayable.Create(graph,BrutalAssassination);brutalPlayable.SetSpeed(0);graph.Connect(brutalPlayable,0,mixer,5);}
        if(RollKicking){rollPlayable=AnimationClipPlayable.Create(graph,RollKicking);rollPlayable.SetSpeed(0);graph.Connect(rollPlayable,0,mixer,6);}
        graph.Connect(idlePlayable,0,mixer,0);graph.Connect(impactPlayable,0,mixer,1);
        if(crouchPlayable.IsValid())graph.Connect(crouchPlayable,0,mixer,2);
        graph.Connect(hitPlayable,0,mixer,3);
        for(int i=0;i<7;i++)mixer.SetInputWeight(i,i==0?1:0);
        AnimationPlayableOutput.Create(graph,"Rubine contact pose",Skin).SetSourcePlayable(mixer);
        graph.Play();
    }
    void OnDestroy(){if(graph.IsValid())graph.Destroy();}
    void Update()
    {
        if(health)Hearts=Mathf.CeilToInt(health.Hearts);
        if(!graph.IsValid())return;
        if(Grabbed)
        {
            grabTime+=Time.deltaTime;
            float limp=Crouched?Mathf.SmoothStep(0f,1f,Mathf.Clamp01(grabTime/.35f)):1f;
            mixer.SetInputWeight(0,0);
            mixer.SetInputWeight(1,limp);
            mixer.SetInputWeight(2,Crouched?1f-limp:0f);
            mixer.SetInputWeight(3,0);
            mixer.SetInputWeight(4,0);
            mixer.SetInputWeight(5,0);mixer.SetInputWeight(6,0);
            return;
        }
        if(rollElapsed>0 && RollKicking && !Invulnerable)
        {
            rollElapsed=Mathf.Min(RollKicking.length,rollElapsed+Time.deltaTime);
            rollPlayable.SetTime(rollElapsed);
            float travel=Mathf.Min(1f,rollElapsed/.55f)*rollDistance;
            transform.position+=rollDirection*(travel-rollMoved);rollMoved=travel;
            for(int i=0;i<7;i++)mixer.SetInputWeight(i,i==6?1:0);
            if(rollElapsed>=RollKicking.length){rollElapsed=0;Downed=false;}
            return;
        }
        if(Recovering && KipUp && !Invulnerable)
        {
            recoveryTime=Mathf.Min(KipUp.length,recoveryTime+Time.deltaTime*1.55f);
            kipPlayable.SetTime(recoveryTime);
            for(int i=0;i<4;i++)mixer.SetInputWeight(i,0);
            mixer.SetInputWeight(4,1);
            mixer.SetInputWeight(5,0);mixer.SetInputWeight(6,0);
            if(recoveryTime>=KipUp.length)Recovering=false;
            return;
        }
        mixer.SetInputWeight(4,0);
        mixer.SetInputWeight(6,0);
        if(hitTime>0)
        {
            float step=Mathf.Min(Time.deltaTime,hitTime);
            if(!Grabbed)
            {
                Vector3 move=hitDirection*(step/HitDuration)*hitDistance;
                Vector3 from=transform.position+Vector3.up*.5f;
                if(!Physics.Raycast(from,move.normalized,out var obstacle,move.magnitude+.1f) ||
                   obstacle.transform.IsChildOf(transform))transform.position+=move;
            }
            hitTime-=step;
            hitElapsed+=step;
            if(hitTime<=0 && !Grabbed)transform.rotation=hitStartRotation;
        }
        bool fallen=Grabbed || Downed || Invulnerable;
        bool crouch=Crouched && !fallen && crouchPlayable.IsValid();
        float hitWeight=!fallen && hitTime>0?Mathf.Min(1f,hitTime/.24f):0f;
        mixer.SetInputWeight(0,fallen || crouch?0:1f-hitWeight);
        mixer.SetInputWeight(1,fallen && !(Invulnerable && brutalDeath)?1:0);
        mixer.SetInputWeight(2,crouch?1f-hitWeight:0);
        mixer.SetInputWeight(3,hitWeight);
        mixer.SetInputWeight(5,Invulnerable && brutalDeath?1:0);
    }
    void LateUpdate()
    {
        if(Grabbed || !Skin)return;
        if(hitTime>0)
        {
            float phase=1f-hitTime/HitDuration;
            float recoil=Mathf.Sin(Mathf.PI*Mathf.Clamp01(.15f+phase*.85f));
            transform.rotation=hitStartRotation*Quaternion.Euler(-25f*recoil,0,6f*recoil);
        }
        var meshes=Skin.GetComponentsInChildren<SkinnedMeshRenderer>();
        if(meshes.Length==0)return;
        float lowest=float.PositiveInfinity;
        foreach(var mesh in meshes)if(mesh.enabled)lowest=Mathf.Min(lowest,mesh.bounds.min.y);
        if(float.IsInfinity(lowest))return;
        var position=transform.position;
        position.y+=Mathf.Clamp(.01f-lowest,-.15f,.15f);
        transform.position=position;
    }
    public void Hurt(int hearts,Vector3 attackerForward,float displacement=.12f,bool heavyLanding=false)
    {
        if(Invulnerable)return;
        if(health){health.Damage(hearts*2);Hearts=Mathf.CeilToInt(health.Hearts);}
        else Hearts=Mathf.Max(0,Hearts-hearts);
        if(Hearts==0)
        {
            rollElapsed=0;Downed=true;
            brutalDeath=BrutalAssassination && Random.Range(0,2)==1;
            DeathClipName=brutalDeath?BrutalAssassination.name:Impact.name;
            if(brutalDeath){brutalPlayable.SetTime(0);brutalPlayable.SetSpeed(1);}
            else {impactPlayable.SetTime(0);impactPlayable.SetSpeed(1);}
        }
        else if(heavyLanding && RollKicking)
        {
            hitTime=0;Downed=true;rollElapsed=.001f;rollMoved=0;
            rollDirection=attackerForward.normalized;rollDistance=displacement;
            rollPlayable.SetTime(0);
            for(int i=0;i<7;i++)mixer.SetInputWeight(i,i==6?1:0);
            if(graph.IsValid())graph.Evaluate(0);
        }
        else
        {
            hitTime=HitDuration;hitElapsed=0;
            float immediate=Mathf.Min(.08f,displacement*.08f);
            if(immediate>0f)
            {
                var step=attackerForward.normalized*immediate;
                var from=transform.position+Vector3.up*.5f;
                if(!Physics.Raycast(from,step.normalized,out var obstacle,step.magnitude+.1f) ||
                   obstacle.transform.IsChildOf(transform))transform.position+=step;
                else immediate=0f;
            }
            hitDistance=displacement-immediate;
            hitDirection=attackerForward.normalized;
            hitStartRotation=transform.rotation;
            hitPlayable.SetTime(.07f);hitPlayable.SetSpeed(.9f);
            mixer.SetInputWeight(0,0);mixer.SetInputWeight(2,0);mixer.SetInputWeight(3,1);
            transform.rotation=hitStartRotation*Quaternion.Euler(-11f,0,3f);
            if(graph.IsValid())graph.Evaluate(0);
        }
    }
    public bool BeginGrab(Vector3 mouth)
    {
        if(Grabbed || !(Crouched || Downed))return false;
        Grabbed=true;
        grabTime=0;
        GripPoint=NearestGrabPoint(mouth);
        var body=GetComponent<Collider>();if(body)body.enabled=false;
        if(graph.IsValid())
        {
            impactPlayable.SetTime(.1f);impactPlayable.SetSpeed(1);
            mixer.SetInputWeight(0,0);
            mixer.SetInputWeight(1,Crouched?0:1);
            mixer.SetInputWeight(2,Crouched?1:0);
            mixer.SetInputWeight(3,0);
        }
        return true;
    }
    public Transform NearestGrabPoint(Vector3 mouth)
    {
        Transform nearest=Chest;
        float distance=nearest?Vector3.SqrMagnitude(nearest.position-mouth):float.PositiveInfinity;
        if(!Skin || !Skin.isHuman)return nearest;
        foreach(var bone in new[]{HumanBodyBones.Head,HumanBodyBones.Chest,HumanBodyBones.Spine,
                     HumanBodyBones.LeftUpperArm,HumanBodyBones.RightUpperArm,
                     HumanBodyBones.LeftUpperLeg,HumanBodyBones.RightUpperLeg})
        {
            var point=Skin.GetBoneTransform(bone);
            if(!point)continue;
            float candidate=Vector3.SqrMagnitude(point.position-mouth);
            if(candidate<distance){nearest=point;distance=candidate;}
        }
        return nearest;
    }
    public void Release() { Grabbed=false;Downed=Hearts<=0;Crouched=false;GripPoint=null;
        Recovering=Hearts>0 && KipUp;recoveryTime=0;
        var body=GetComponent<Collider>();if(body)body.enabled=true; }
}
