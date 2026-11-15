using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

public sealed class NewPelerineBoostVisual : MonoBehaviour
{
    public Animator Skin;
    public RubineLocomotionMotor Rubine;
    public AnimationClip Idle,Walk,Run,Swim,Forward,Back,Left,Right,Looking;
    public AnimationClip EquipCane,DisarmCane,EquipHammer,TripleMelee,GroundSmash;
    public AnimationClip Kick,TurnLeft,TurnRight,Backflip,CaneSpecial;
    public GameObject CaneProjectile;
    public Material CaneMaterial;
    public GameObject HammerModel;
    public Material HammerMaterial;
    public NewPelerineCombatFx CombatFx;
    [Range(0f,15f)] public float ArmSeparationDegrees=8f;
    public Transform Target { get; private set; }
    public string CurrentMotion { get; private set; }
    public bool Busy=>action>=0;
    public string WeaponName=>weapon.ToString();
    public bool HammerVisible=>heldHammer;
    public bool CaneVisible=>heldCane;
    enum Weapon { None,Hammer,Cane }
    Weapon weapon;
    AnimationClip[] clips;
    AnimationClipPlayable[] playables;
    float[] phases;
    PlayableGraph graph;
    AnimationMixerPlayable mixer;
    int active,previous=-1,action=-1,queued=-1,queuedAfterEquip=-1;
    float blend,actionTime,idleTime,lookPause;
    int hammerPresses;
    bool impactDone;
    GameObject projectile;
    GameObject heldCane;
    GameObject heldHammer;
    NewWolfPlayable projectileTarget;
    Transform leftUpperArm,rightUpperArm,leftHand,rightHand;
    float armSeparationWeight;

    void OnEnable()
    {
        if(!Skin || !Idle || !Walk)return;
        clips=new[]{Idle,Walk,Run,Swim,Forward,Back,Left,Right,Looking,
            EquipCane,DisarmCane,EquipHammer,TripleMelee,TripleMelee,GroundSmash,Kick,
            TurnLeft,TurnRight,Backflip,CaneSpecial};
        phases=new float[clips.Length];playables=new AnimationClipPlayable[clips.Length];
        Skin.applyRootMotion=false;
        if(Skin.isHuman)
        {
            leftUpperArm=Skin.GetBoneTransform(HumanBodyBones.LeftUpperArm);
            rightUpperArm=Skin.GetBoneTransform(HumanBodyBones.RightUpperArm);
            leftHand=Skin.GetBoneTransform(HumanBodyBones.LeftHand);
            rightHand=Skin.GetBoneTransform(HumanBodyBones.RightHand);
        }
        graph=PlayableGraph.Create("Pèlerine · animations fournies");
        graph.SetTimeUpdateMode(DirectorUpdateMode.GameTime);
        mixer=AnimationMixerPlayable.Create(graph,clips.Length);
        for(int i=0;i<clips.Length;i++)
        {
            if(!clips[i])continue;
            playables[i]=AnimationClipPlayable.Create(graph,clips[i]);
            playables[i].SetSpeed(0);graph.Connect(playables[i],0,mixer,i);
            mixer.SetInputWeight(i,i==0?1:0);
        }
        AnimationPlayableOutput.Create(graph,"Pèlerine",Skin).SetSourcePlayable(mixer);
        graph.Play();active=0;previous=-1;CurrentMotion=Idle.name;
    }

    public void SetTarget(Transform candidate)
    {Target=candidate && Vector3.Distance(transform.position,candidate.position)<=15f?candidate:null;}

    public void PressHammer()
    {
        if(!graph.IsValid())return;
        if(action==14)return;
        if(action==10 || action==11 || action==12 || action==13)
        {hammerPresses=Mathf.Min(3,hammerPresses+1);return;}
        hammerPresses=1;
        if(weapon==Weapon.Cane)
        {queued=11;queuedAfterEquip=12;weapon=Weapon.Hammer;StartAction(10);return;}
        if(weapon!=Weapon.Hammer){queued=12;weapon=Weapon.Hammer;StartAction(11);return;}
        StartAction(12);
    }

    public void PressKick(){if(graph.IsValid()){weapon=Weapon.Hammer;AttachHammer();StartAction(15);}}

    public void PressCane()
    {
        if(!graph.IsValid())return;
        if(weapon!=Weapon.Cane){queued=-1;weapon=Weapon.Cane;StartAction(9);return;}
        var wolf=FindTarget();if(!wolf)return;
        bool close=Vector3.Distance(transform.position,wolf.transform.position)<1f;
        queued=close?19:-1;StartAction(close?18:19);
    }

    void StartAction(int index)
    {
        if(index<0 || index>=clips.Length || !clips[index])return;
        action=index;actionTime=0;impactDone=false;
        if(index==13)phases[index]=39f/30f;
        if(index==11 && queuedAfterEquip>=0){queued=queuedAfterEquip;queuedAfterEquip=-1;}
        Rubine.PelerineActionLocked=true;Select(index,true);
    }

    void Select(int index,bool restart=false)
    {
        if(index<0 || !clips[index] || index==active && !restart)return;
        if(restart)phases[index]=index==13?39f/30f:0;
        for(int i=0;i<clips.Length;i++)if(i!=active && mixer.IsValid())mixer.SetInputWeight(i,0);
        previous=active;active=index;blend=0;CurrentMotion=clips[index].name;
    }

    void Update()
    {
        if(!graph.IsValid() || !Rubine)return;
        float dt=Mathf.Min(Time.deltaTime,.05f);
        if(Target && Vector3.Distance(transform.position,Target.position)>15f)Target=null;
        if(action<0 && weapon==Weapon.None && FindTarget())
        {weapon=Weapon.Hammer;StartAction(11);}
        if(projectile)TickProjectile(dt);
        if(action>=0)
        {
            actionTime+=dt;
            float end=action==12?39f/30f:action==13?56f/30f:
                action==14?Mathf.Min(clips[action].length,66f/30f):clips[action].length;
            phases[action]=Mathf.Min((action==13?39f/30f:0f)+actionTime,end);
            if(action==18)MoveBackflip(dt);
            if(action==14)MoveHammerJump(dt);
            float contact=action==12?25f/30f:action==13?12f/30f:
                action==14?34f/30f:clips[action].length*.43f;
            if(!impactDone && actionTime>=contact)
            {impactDone=true;ApplyImpact();}
            float duration=action==12?39f/30f:action==13?17f/30f:
                action==14?Mathf.Min(clips[action].length,66f/30f):clips[action].length;
            if(actionTime>=duration)
            {
                int finished=action;
                if(action==9)AttachCane();
                if(action==10 && heldCane){Destroy(heldCane);heldCane=null;}
                if(action==11)AttachHammer();
                action=-1;Rubine.PelerineActionLocked=false;
                if(queued>=0){int next=queued;queued=-1;StartAction(next);}
                else if(finished==12 && hammerPresses>=2)StartAction(13);
                else if(finished==13 && hammerPresses>=3)StartAction(14);
                else if(finished>=12 && finished<=14)hammerPresses=0;
            }
        }
        if(action<0)
        {
            int index=SelectLocomotion(dt);Select(index);
            phases[index]=(phases[index]+dt)%Mathf.Max(.01f,clips[index].length);
        }
        if(previous>=0 && previous!=active)
        {
            blend=Mathf.Min(1f,blend+dt/.19f);
            float t=Mathf.SmoothStep(0,1,blend);
            mixer.SetInputWeight(previous,1-t);mixer.SetInputWeight(active,t);
            if(blend>=1f)previous=-1;
        }
        else mixer.SetInputWeight(active,1);
        if(playables[active].IsValid())playables[active].SetTime(phases[active]);
        if(previous>=0 && playables[previous].IsValid())playables[previous].SetTime(phases[previous]);
    }

    int SelectLocomotion(float dt)
    {
        if(Rubine.Swimming && Swim)return 3;
        if(Rubine.MotionState=="Demi-tour")return Rubine.AnalogInput.x<0 && TurnLeft?16:TurnRight?17:0;
        if(Rubine.Speed<.12f)
        {
            idleTime+=dt;
            if(Looking && idleTime>=8f+lookPause)
            {
                if(idleTime<8f+lookPause+Looking.length)return 8;
                idleTime=0;lookPause=10f;
            }
            return 0;
        }
        idleTime=0;lookPause=0;
        if(Target)
        {
            Vector3 direction=Rubine.Velocity.normalized;
            float forward=Vector3.Dot(transform.forward,direction);
            float side=Vector3.Dot(transform.right,direction);
            if(forward>.55f && Rubine.Speed>1.8f && Run)return 2;
            if(Mathf.Abs(side)>.45f)return side>0 && Right?7:Left?6:1;
            return forward<-.2f && Back?5:Forward?4:1;
        }
        return Rubine.Speed>1.8f && Run?2:1;
    }

    void LateUpdate()
    {
        // Keep the supplied attack poses intact; add a small shoulder abduction to
        // locomotion after the animation graph has evaluated for this frame.
        armSeparationWeight=Mathf.MoveTowards(armSeparationWeight,
            Rubine && action<0 && !Rubine.Swimming?1f:0f,Time.deltaTime*5f);
        float spread=ArmSeparationDegrees*armSeparationWeight;
        if(spread>.01f && Skin)
        {
            SpreadArm(leftUpperArm,leftHand,spread);
            SpreadArm(rightUpperArm,rightHand,spread);
        }
        if(Rubine && Skin && action!=18)
        {
            float lowest=float.PositiveInfinity;
            foreach(var mesh in Skin.GetComponentsInChildren<SkinnedMeshRenderer>())
                if(mesh.enabled)lowest=Mathf.Min(lowest,mesh.bounds.min.y);
            if(!float.IsInfinity(lowest))
                Skin.transform.position+=Vector3.up*Mathf.Clamp(
                    Rubine.transform.position.y+.015f-lowest,-.35f,.35f);
        }
        if(!Target)return;
        Vector3 direction=Target.position-transform.position;direction.y=0;
        if(direction.sqrMagnitude>.02f)
            transform.rotation=Quaternion.RotateTowards(transform.rotation,
                Quaternion.LookRotation(direction),Time.deltaTime*720f);
    }

    void SpreadArm(Transform upperArm,Transform hand,float degrees)
    {
        if(!upperArm || !hand)return;
        var original=upperArm.rotation;
        float before=Mathf.Abs(Vector3.Dot(hand.position-Skin.transform.position,Skin.transform.right));
        var turn=Quaternion.AngleAxis(degrees,Skin.transform.forward);
        upperArm.rotation=turn*original;
        float after=Mathf.Abs(Vector3.Dot(hand.position-Skin.transform.position,Skin.transform.right));
        if(after<before)upperArm.rotation=Quaternion.AngleAxis(-degrees,Skin.transform.forward)*original;
    }

    void MoveBackflip(float dt)
    {
        if(!Target || !Rubine)return;
        Vector3 away=transform.position-Target.position;away.y=0;
        if(away.sqrMagnitude<.001f)away=-transform.forward;
        var body=Rubine.GetComponent<CharacterController>();
        if(body)body.Move(away.normalized*(5f/Mathf.Max(.3f,Backflip.length))*dt);
    }

    void MoveHammerJump(float dt)
    {
        if(actionTime>.8f || !Rubine)return;
        var wolf=FindTarget();if(!wolf)return;
        Vector3 toward=wolf.transform.position-transform.position;toward.y=0;
        float travel=Mathf.Max(0,toward.magnitude-.9f);
        var body=Rubine.GetComponent<CharacterController>();
        if(body && travel>.01f)body.Move(toward.normalized*Mathf.Min(travel,1.4f*dt));
    }

    NewWolfPlayable FindTarget()
    {
        if(Target){var selected=Target.GetComponent<NewWolfPlayable>();if(selected)return selected;}
        NewWolfPlayable nearest=null;float distance=15f;
        foreach(var wolf in FindObjectsByType<NewWolfPlayable>(FindObjectsSortMode.None))
        {float d=Vector3.Distance(transform.position,wolf.transform.position);
            if(d<distance){nearest=wolf;distance=d;}}
        return nearest;
    }

    void ApplyImpact()
    {
        if(action<12 || action>19 || action==16 || action==17 || action==18)return;
        var wolf=FindTarget();if(!wolf)return;
        float distance=Vector3.Distance(transform.position,wolf.transform.position);
        if(action==19){LaunchCane(wolf);return;}
        if(distance>(action==14?2.1f:action==15?1.8f:1.5f))return;
        var direction=wolf.transform.position-transform.position;direction.y=0;
        wolf.ReceivePelerineImpact(direction.normalized,action==15?5f:action==14?.6f:.08f,action==14);
        if(CombatFx && action>=12 && action<=14)
            CombatFx.PlayHit(wolf.transform.position+Vector3.up*.65f,action-11,action==14);
    }

    void LaunchCane(NewWolfPlayable wolf)
    {
        if(!CaneProjectile)return;
        if(heldCane){Destroy(heldCane);heldCane=null;}
        projectileTarget=wolf;
        var hand=Skin.GetBoneTransform(HumanBodyBones.RightHand);
        var start=hand?hand.position:transform.position+Vector3.up*.8f;
        projectile=Instantiate(CaneProjectile,start,Quaternion.identity);
        PrepareWeapon(projectile,.75f,CaneMaterial);
        var fire=new GameObject("Flamme · Particle System");fire.transform.SetParent(projectile.transform,false);
        fire.transform.localPosition=Vector3.zero;
        var particles=fire.AddComponent<ParticleSystem>();
        var main=particles.main;main.startLifetime=.18f;main.startSpeed=.4f;
        main.startSize=.09f;main.startColor=new Color(1f,.47f,.08f,1f);
        main.simulationSpace=ParticleSystemSimulationSpace.World;
        var emission=particles.emission;emission.rateOverTime=45;
        var shape=particles.shape;shape.shapeType=ParticleSystemShapeType.Cone;shape.angle=15;
    }

    void AttachCane()
    {
        if(!CaneProjectile || heldCane)return;
        var hand=Skin.GetBoneTransform(HumanBodyBones.RightHand);if(!hand)return;
        if(heldHammer){Destroy(heldHammer);heldHammer=null;}
        heldCane=Instantiate(CaneProjectile,hand);
        PlaceInHand(heldCane,hand,.68f,.20f,CaneMaterial,true);
    }

    void AttachHammer()
    {
        if(!HammerModel || heldHammer)return;
        var hand=Skin.GetBoneTransform(HumanBodyBones.RightHand);if(!hand)return;
        if(heldCane){Destroy(heldCane);heldCane=null;}
        heldHammer=Instantiate(HammerModel,hand);
        PlaceInHand(heldHammer,hand,.48f,.15f,HammerMaterial,false,true);
    }

    static void PlaceInHand(GameObject weapon,Transform hand,float length,float gripFraction,Material material,bool reverse=false,bool turnOut=false)
    {
        var orientations=new[]{Quaternion.identity,Quaternion.Euler(-90,0,0),
            Quaternion.Euler(90,0,0),Quaternion.Euler(0,0,90),Quaternion.Euler(0,0,-90)};
        float best=-1;Quaternion chosen=Quaternion.identity;
        foreach(var orientation in orientations)
        {
            weapon.transform.localRotation=orientation;
            var candidate=WeaponBounds(weapon);
            float vertical=candidate.size.y/Mathf.Max(.001f,Mathf.Max(candidate.size.x,candidate.size.z));
            if(vertical>best){best=vertical;chosen=orientation;}
        }
        weapon.transform.localRotation=chosen;
        if(reverse)weapon.transform.rotation=Quaternion.AngleAxis(180,Vector3.forward)*weapon.transform.rotation;
        if(turnOut)weapon.transform.rotation=Quaternion.AngleAxis(180,Vector3.up)*weapon.transform.rotation;
        PrepareWeapon(weapon,length,material);
        var bounds=WeaponBounds(weapon);
        var grip=bounds.center;grip.y=bounds.min.y+bounds.size.y*gripFraction;
        weapon.transform.position+=hand.position-grip;
    }

    static Bounds WeaponBounds(GameObject weapon)
    {
        var renderers=weapon.GetComponentsInChildren<Renderer>();
        if(renderers.Length==0)return new Bounds(weapon.transform.position,Vector3.one);
        var bounds=renderers[0].bounds;
        foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
        return bounds;
    }

    static void PrepareWeapon(GameObject weapon,float length,Material material)
    {
        var renderers=weapon.GetComponentsInChildren<Renderer>();if(renderers.Length==0)return;
        foreach(var renderer in renderers)if(material)renderer.sharedMaterial=material;
        var bounds=WeaponBounds(weapon);
        float largest=Mathf.Max(bounds.size.x,Mathf.Max(bounds.size.y,bounds.size.z));
        weapon.transform.localScale*=length/Mathf.Max(.01f,largest);
    }

    void TickProjectile(float dt)
    {
        if(!projectileTarget){Destroy(projectile);return;}
        Vector3 destination=projectileTarget.transform.position+Vector3.up*.5f;
        var direction=destination-projectile.transform.position;
        if(direction.sqrMagnitude>.001f)projectile.transform.rotation=Quaternion.LookRotation(direction);
        projectile.transform.position=Vector3.MoveTowards(projectile.transform.position,destination,12f*dt);
        if(Vector3.Distance(projectile.transform.position,destination)>.2f)return;
        var away=projectileTarget.transform.position-transform.position;away.y=0;
        projectileTarget.ReceivePelerineImpact(away.normalized,5f,false);
        Destroy(projectile);projectile=null;projectileTarget=null;
    }

    void OnDisable()
    {
        if(Rubine)Rubine.PelerineActionLocked=false;
        if(projectile)Destroy(projectile);
        if(heldCane)Destroy(heldCane);
        if(heldHammer)Destroy(heldHammer);
        if(graph.IsValid())graph.Destroy();
    }
}
