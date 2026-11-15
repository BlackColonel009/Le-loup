using System;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

// Isolated validation motor. Gameplay traps and the old character controller are untouched.
[RequireComponent(typeof(CharacterController))]
public sealed class RubineLocomotionMotor : MonoBehaviour
{
    public Animator Skin;
    public AnimationClip Idle, Walk, Run, SlowDown, Turn, Looking;
    public AnimationClip Pickup;
    public AnimationClip Death;
    public AnimationClip DeathAlternative;
    public bool IsDead { get; private set; }
    private AnimationClipPlayable deathPlayable,deathAlternativePlayable;
    private float deathElapsed;
    private bool alternativeDeath;
    public string DeathClipName => alternativeDeath && DeathAlternative?DeathAlternative.name:Death?Death.name:"";
    public float DeathProgress => Death==null?0:Mathf.Clamp01(deathElapsed/
        (alternativeDeath && DeathAlternative?DeathAlternative.length:Death.length));
    public void SetDead(bool value)
    {
        if(value && !IsDead){deathElapsed=0;alternativeDeath=DeathAlternative && UnityEngine.Random.Range(0,2)==1;}
        IsDead=value;
    }
    public Camera ViewCamera;
    public float WalkSpeed=1.35f, RunSpeed=3.2f, Acceleration=7f, Braking=5.5f;
    public AnimationClip Swim;
    public bool Swimming;
    public float SwimSpeed=1.05f, SwimRootY=.02f;
    public bool DrivenExternally;
    public bool MenuOpen { get; set; }
    public bool PelerineActionLocked { get; set; }
    public bool InteractionLocked;
    public AnimationClip InteractionClip;
    public float InteractionTime;
    public AnimationClip DoorGesture;
    public float DoorActionTime,DoorActionWeight;
    private AnimationLayerMixerPlayable doorLayer;
    private AnimationClipPlayable doorPlayable;
    private AvatarMask doorMask;
    private AnimationClipPlayable interactionPlayable;
    private AnimationClipPlayable swimPlayable;
    private AnimationClipPlayable outgoingInteractionPlayable;
    private AnimationMixerPlayable interactionTransition;
    private float interactionBlendTime;
    private float interactionExitWeight;
    public void ReleaseInteractionAnimation()
    {
        InteractionLocked=false;
        interactionExitWeight=1f;
    }
    public AnimationClip LanternPose;
    public float LanternWeight,LanternTime;
    private AnimationLayerMixerPlayable lanternLayer;
    private AnimationClipPlayable lanternPlayable;
    private AvatarMask lanternMask;
    public void SetInteractionAnimation(AnimationClip clip)
    {
        InteractionClip=clip;
        if(!graph.IsValid() || clip==null)return;
        if(outgoingInteractionPlayable.IsValid())
        {
            graph.Disconnect(interactionTransition,0);outgoingInteractionPlayable.Destroy();
        }
        if(interactionPlayable.IsValid())
        {
            graph.Disconnect(interactionTransition,1);
            outgoingInteractionPlayable=interactionPlayable;
            graph.Connect(outgoingInteractionPlayable,0,interactionTransition,0);
        }
        interactionPlayable=AnimationClipPlayable.Create(graph,clip);interactionPlayable.SetSpeed(0);
        graph.Connect(interactionPlayable,0,interactionTransition,1);
        interactionTransition.SetInputWeight(0,1);interactionTransition.SetInputWeight(1,0);
        interactionBlendTime=0;
    }
    public Vector2 AnalogInput;
    public string MotionState { get; private set; }="Repos";
    public float Speed => velocity.magnitude;
    public Vector3 Velocity => velocity;
    public void RestoreMomentum(Vector3 direction,float speed)
    {
        direction.y=0;
        velocity=direction.sqrMagnitude>.001f?direction.normalized*Mathf.Clamp(speed,0,RunSpeed):Vector3.zero;
    }
    public NewRubineCadaverObstacle LastCadaverHit { get; private set; }
    public int LastCadaverHitFrame { get; private set; }=-1000;
    public float TurnWeight => weights[4];
    public float PickupElapsed => pickupElapsed;
    public bool IsPicking => Pickup!=null && pickupElapsed<PickupDuration;
    public float PickupWeight { get; private set; }
    public float PickupDuration => Pickup?Pickup.length:1.2f;
    private CharacterController body;
    private Vector3 velocity;
    private PlayableGraph graph;
    private AnimationMixerPlayable mixer;
    private AnimationLayerMixerPlayable pickupLayer;
    private AnimationClipPlayable pickupPlayable;
    private AvatarMask pickupMask;
    private float pickupElapsed=float.MaxValue;
    private readonly AnimationClipPlayable[] clips=new AnimationClipPlayable[5];
    private readonly float[] weights=new float[5];
    private readonly float[] target=new float[5];
    private bool braking, turning;
    private float brakeElapsed, brakeDuration, turnElapsed;
    private Vector3 turnDestination;
    private float gravity;
    private float idleTime;
    private float stillTime,lookingTime,lookingWeight;
    private AnimationClipPlayable lookingPlayable;
    private float swimTime,swimBlend;

    private void Start()
    {
        var collector=GetComponent<RubinePickupCollector>();
        if(!collector)collector=gameObject.AddComponent<RubinePickupCollector>();
        collector.Motor=this;
        if(!GetComponent<RubineHealth>())gameObject.AddComponent<RubineHealth>();
        if(!GetComponent<RubineFruitBag>())gameObject.AddComponent<RubineFruitBag>();
        if(graph.IsValid())return;
        InitializeGraph();
    }

    private void OnEnable()
    {
        if(Application.isPlaying && Skin!=null)InitializeGraph();
    }

    private void InitializeGraph()
    {
        if(graph.IsValid())return;
        var alignedLooking=Resources.Load<AnimationClip>("RubineMoves/Looking_Aligned");
        if(alignedLooking)Looking=alignedLooking;
        else if(!Looking)
            Looking=Array.Find(Resources.LoadAll<AnimationClip>("RubineMoves/Looking"),
                clip=>!clip.name.StartsWith("__preview__"));
        var harvest=Array.Find(Resources.LoadAll<AnimationClip>("RubineMoves/anim_ceuillette"),
            clip=>!clip.name.StartsWith("__preview__"));
        if(harvest)Pickup=harvest;
        DeathAlternative=Array.Find(Resources.LoadAll<AnimationClip>("RubineMoves/Brutal Assassination"),
            clip=>!clip.name.StartsWith("__preview__"));
        body=GetComponent<CharacterController>();
        Skin.applyRootMotion=false;Skin.cullingMode=AnimatorCullingMode.AlwaysAnimate;
        graph=PlayableGraph.Create("Rubine · locomotion progressive");
        graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
        mixer=AnimationMixerPlayable.Create(graph,10);
        if(Looking)
        {
            lookingPlayable=AnimationClipPlayable.Create(graph,Looking);
            lookingPlayable.SetSpeed(0);
            graph.Connect(lookingPlayable,0,mixer,8);
            mixer.SetInputWeight(8,0);
        }
        interactionTransition=AnimationMixerPlayable.Create(graph,2);
        interactionPlayable=AnimationClipPlayable.Create(graph,InteractionClip!=null?InteractionClip:Walk);
        interactionPlayable.SetSpeed(0);graph.Connect(interactionPlayable,0,interactionTransition,1);
        interactionTransition.SetInputWeight(1,1);graph.Connect(interactionTransition,0,mixer,6);
        deathPlayable=AnimationClipPlayable.Create(graph,Death!=null?Death:Walk);
        deathPlayable.SetSpeed(0);graph.Connect(deathPlayable,0,mixer,5);
        if(DeathAlternative)
        {
            deathAlternativePlayable=AnimationClipPlayable.Create(graph,DeathAlternative);
            deathAlternativePlayable.SetSpeed(0);graph.Connect(deathAlternativePlayable,0,mixer,9);
            mixer.SetInputWeight(9,0);
        }
        var source=new[]{Idle!=null?Idle:Walk,Walk,Run,SlowDown,Turn};
        for(int i=0;i<5;i++)
        {
            clips[i]=AnimationClipPlayable.Create(graph,source[i]);
            clips[i].SetApplyFootIK(false);
            clips[i].SetSpeed(0);graph.Connect(clips[i],0,mixer,i);
        }
        if(Swim!=null)
        {
            swimPlayable=AnimationClipPlayable.Create(graph,Swim);
            swimPlayable.SetSpeed(0);graph.Connect(swimPlayable,0,mixer,7);
        }
        var output=AnimationPlayableOutput.Create(graph,"Rubine",Skin);
        if(Pickup!=null)
        {
            pickupLayer=AnimationLayerMixerPlayable.Create(graph,2);
            graph.Connect(mixer,0,pickupLayer,0);pickupLayer.SetInputWeight(0,1);
            pickupPlayable=AnimationClipPlayable.Create(graph,Pickup);pickupPlayable.SetSpeed(0);
            graph.Connect(pickupPlayable,0,pickupLayer,1);
            pickupMask=new AvatarMask();
            for(int i=0;i<(int)AvatarMaskBodyPart.LastBodyPart;i++)pickupMask.SetHumanoidBodyPartActive((AvatarMaskBodyPart)i,false);
            for(int i=0;i<(int)AvatarMaskBodyPart.LastBodyPart;i++)
                pickupMask.SetHumanoidBodyPartActive((AvatarMaskBodyPart)i,true);
            pickupLayer.SetLayerMaskFromAvatarMask(1,pickupMask);
            pickupLayer.SetInputWeight(1,0);output.SetSourcePlayable(pickupLayer);
        }
        else output.SetSourcePlayable(mixer);
        if(DoorGesture!=null)
        {
            var prior=output.GetSourcePlayable();doorLayer=AnimationLayerMixerPlayable.Create(graph,2);
            graph.Connect(prior,0,doorLayer,0);doorLayer.SetInputWeight(0,1);
            doorPlayable=AnimationClipPlayable.Create(graph,DoorGesture);doorPlayable.SetSpeed(0);graph.Connect(doorPlayable,0,doorLayer,1);
            doorMask=new AvatarMask();for(int i=0;i<(int)AvatarMaskBodyPart.LastBodyPart;i++)doorMask.SetHumanoidBodyPartActive((AvatarMaskBodyPart)i,false);
            doorMask.SetHumanoidBodyPartActive(AvatarMaskBodyPart.RightArm,true);doorMask.SetHumanoidBodyPartActive(AvatarMaskBodyPart.RightFingers,true);
            doorLayer.SetLayerMaskFromAvatarMask(1,doorMask);output.SetSourcePlayable(doorLayer);
        }
        if(LanternPose!=null)
        {
            lanternLayer=AnimationLayerMixerPlayable.Create(graph,2);graph.Connect(output.GetSourcePlayable(),0,lanternLayer,0);lanternLayer.SetInputWeight(0,1);
            lanternPlayable=AnimationClipPlayable.Create(graph,LanternPose);lanternPlayable.SetSpeed(0);graph.Connect(lanternPlayable,0,lanternLayer,1);
            lanternMask=new AvatarMask();for(int i=0;i<(int)AvatarMaskBodyPart.LastBodyPart;i++)lanternMask.SetHumanoidBodyPartActive((AvatarMaskBodyPart)i,false);
            lanternMask.SetHumanoidBodyPartActive(AvatarMaskBodyPart.LeftArm,true);lanternMask.SetHumanoidBodyPartActive(AvatarMaskBodyPart.LeftFingers,true);
            lanternMask.AddTransformPath(Skin.transform,true);
            for(int i=0;i<lanternMask.transformCount;i++)
            {
                string path=lanternMask.GetTransformPath(i);
                lanternMask.SetTransformActive(i,path.Contains("LeftArm")||path.Contains("LeftForeArm")||path.Contains("LeftHand")||path.Contains("Bone_020")||path.Contains("Bone_019"));
            }
            lanternLayer.SetLayerMaskFromAvatarMask(1,lanternMask);output.SetSourcePlayable(lanternLayer);
        }
        pickupElapsed=PickupDuration;PickupWeight=0;
        for(int i=0;i<5;i++)weights[i]=0;
        braking=false;turning=false;
        weights[0]=1;mixer.SetInputWeight(0,1);graph.Play();graph.Evaluate(0);
    }

    private void Update()
    {
        if(DrivenExternally)return;
        if(MenuOpen){Tick(Vector2.zero,Mathf.Min(Time.deltaTime,.05f));return;}
        Vector2 input=AnalogInput;
        if(Input.GetKey(KeyCode.W)||Input.GetKey(KeyCode.Z)||Input.GetKey(KeyCode.UpArrow))input.y+=1;
        if(Input.GetKey(KeyCode.S)||Input.GetKey(KeyCode.DownArrow))input.y-=1;
        if(Input.GetKey(KeyCode.A)||Input.GetKey(KeyCode.Q)||Input.GetKey(KeyCode.LeftArrow))input.x-=1;
        if(Input.GetKey(KeyCode.D)||Input.GetKey(KeyCode.RightArrow))input.x+=1;
        Tick(Vector2.ClampMagnitude(input,1),Mathf.Min(Time.deltaTime,.05f));
    }

    public void Tick(Vector2 input,float dt)
    {
        if(!graph.IsValid() || dt<=0)return;
        if(lanternLayer.IsValid()){lanternLayer.SetInputWeight(1,IsDead?0:LanternWeight);lanternPlayable.SetTime(LanternTime);}
        if(doorLayer.IsValid()){doorLayer.SetInputWeight(1,IsDead?0:DoorActionWeight);doorPlayable.SetTime(DoorActionTime);}
        mixer.SetInputWeight(6,0);
        if(InteractionLocked && !IsDead)
        {
            stillTime=0;lookingWeight=0;mixer.SetInputWeight(8,0);
            interactionExitWeight=0;
            for(int i=0;i<6;i++)mixer.SetInputWeight(i,0);
            mixer.SetInputWeight(6,1);interactionPlayable.SetTime(InteractionTime);
            if(outgoingInteractionPlayable.IsValid())
            {
                interactionBlendTime=Mathf.Min(.22f,interactionBlendTime+dt);
                float blend=Mathf.SmoothStep(0,1,interactionBlendTime/.22f);
                interactionTransition.SetInputWeight(0,1-blend);
                interactionTransition.SetInputWeight(1,blend);
            }
            if(Pickup!=null)pickupLayer.SetInputWeight(1,0);
            velocity=Vector3.zero;graph.Evaluate(0);return;
        }
        if(IsDead)
        {
            stillTime=0;lookingWeight=0;mixer.SetInputWeight(8,0);
            for(int i=0;i<5;i++)mixer.SetInputWeight(i,0);
            mixer.SetInputWeight(5,alternativeDeath?0:1);
            mixer.SetInputWeight(9,alternativeDeath?1:0);
            var selected=alternativeDeath && DeathAlternative?DeathAlternative:Death!=null?Death:Walk;
            deathElapsed=Mathf.Min(deathElapsed+dt,selected.length);
            if(alternativeDeath)deathAlternativePlayable.SetTime(deathElapsed);
            else deathPlayable.SetTime(deathElapsed);
            if(Pickup!=null)pickupLayer.SetInputWeight(1,0);
            velocity=Vector3.zero;MotionState="Mort";graph.Evaluate(0);return;
        }
        swimBlend=Mathf.MoveTowards(swimBlend,Swimming && Swim!=null?1:0,dt*4f);
        if(Swimming && Swim!=null)
        {
            stillTime=0;lookingWeight=0;mixer.SetInputWeight(8,0);
            input=Vector2.ClampMagnitude(input,1);
            Vector3 forwardWater=ViewCamera ? ViewCamera.transform.forward : Vector3.forward;
            forwardWater.y=0;forwardWater.Normalize();
            Vector3 rightWater=Vector3.Cross(Vector3.up,forwardWater);
            Vector3 direction=(forwardWater*input.y+rightWater*input.x).normalized;
            velocity=Vector3.MoveTowards(velocity,direction*(SwimSpeed*input.magnitude),Acceleration*dt);
            float vertical=Mathf.Clamp((SwimRootY-transform.position.y)*5f,-2f,2f);
            body.Move((velocity+Vector3.up*vertical)*dt);
            if(direction.sqrMagnitude>.01f)
                transform.rotation=Quaternion.RotateTowards(transform.rotation,Quaternion.LookRotation(direction),500f*dt);
            swimTime=(swimTime+dt*(input.magnitude>.1f?1f:.6f))%Mathf.Max(.01f,Swim.length);
            swimPlayable.SetTime(swimTime);
            idleTime=(idleTime+dt)%Mathf.Max(.01f,Idle.length);
            clips[0].SetTime(idleTime);
            for(int i=0;i<7;i++)mixer.SetInputWeight(i,0);
            mixer.SetInputWeight(0,1-swimBlend);mixer.SetInputWeight(7,swimBlend);
            if(Pickup!=null)pickupLayer.SetInputWeight(1,0);
            MotionState="Nage";graph.Evaluate(0);return;
        }
        mixer.SetInputWeight(5,0);
        mixer.SetInputWeight(9,0);
        input=Vector2.ClampMagnitude(input,1);
        if(IsPicking || PelerineActionLocked)input=Vector2.zero;
        bool requested=input.magnitude>.1f;
        Vector3 forward=ViewCamera ? ViewCamera.transform.forward : Vector3.forward;
        forward.y=0;forward.Normalize();
        Vector3 right=Vector3.Cross(Vector3.up,forward);
        Vector3 desiredDirection=(forward*input.y+right*input.x).normalized;
        float desiredSpeed=requested ? Mathf.Lerp(0,RunSpeed,input.magnitude) : 0;
        float before=Speed;
        if(!requested && before>.2f && !braking)
        {
            braking=true;turning=false;brakeElapsed=0;
            brakeDuration=Mathf.Max(.18f,before/Braking);
            clips[3].SetTime(0);
        }
        if(requested)
        {
            braking=false;
            if(!turning && before>WalkSpeed && Vector3.Angle(transform.forward,desiredDirection)>100)
            {
                turning=true;turnElapsed=0;turnDestination=desiredDirection;
                clips[4].SetTime(0);
            }
        }
        // Real movement stays responsive even while a transition animation is playing.
        velocity=Vector3.MoveTowards(velocity,desiredDirection*desiredSpeed,(requested ? Acceleration : Braking)*dt);
        gravity=body.isGrounded ? -2 : Mathf.Max(-15,gravity-20*dt);
        Vector3 prior=transform.position;
        body.Move((velocity+Vector3.up*gravity)*dt);
        if(requested)
        {
            float angularSpeed=turning ? 400 : 600;
            Vector3 facing=turning ? turnDestination : desiredDirection;
            transform.rotation=Quaternion.RotateTowards(transform.rotation,Quaternion.LookRotation(facing),angularSpeed*dt);
        }
        // Walls must not leave the legs running at the requested speed indefinitely.
        float measured=new Vector2(transform.position.x-prior.x,transform.position.z-prior.z).magnitude/dt;
        float motionSpeed=Mathf.Min(Speed,measured+.08f);
        if(input.magnitude>.1f || motionSpeed>.1f || braking)
        {stillTime=0;lookingTime=0;}
        else stillTime+=dt;
        // First look after ten idle seconds; wait fifteen seconds between complete looks.
        float lookDelay=MenuOpen?0f:10f;
        float lookPause=MenuOpen?5f:15f;
        float lookingPhase=Looking?(stillTime-lookDelay)%(Mathf.Max(.01f,Looking.length)+lookPause):0f;
        bool useLooking=Looking && stillTime>=lookDelay && lookingPhase<Looking.length;
        if(!useLooking && lookingWeight<=.02f)lookingTime=0f;
        float lookingTarget=useLooking?Mathf.Clamp01((Looking.length-lookingPhase)/.28f):0f;
        lookingWeight=Mathf.MoveTowards(lookingWeight,lookingTarget,dt*4f);
        if(useLooking)lookingTime=Mathf.Min(lookingTime+dt,Looking.length-.01f);
        if(lookingPlayable.IsValid())lookingPlayable.SetTime(lookingTime);
        for(int i=0;i<5;i++)target[i]=0;
        if(braking)
        {
            brakeElapsed+=dt;
            float progress=Mathf.Clamp01(brakeElapsed/brakeDuration);
            clips[3].SetTime(progress*SlowDown.length);
            target[3]=1-progress;target[0]=progress;
            MotionState="Ralentissement";
            if(progress>=1){braking=false;MotionState="Repos";}
        }
        else if(turning)
        {
            turnElapsed+=dt;
            // Skip the running lead-in; use the measured pivot portion of the supplied clip.
            clips[4].SetTime(Mathf.Min(Turn.length,.45f+turnElapsed*1.8f));
            target[4]=.8f;target[2]=.2f;MotionState="Demi-tour";
            if(turnElapsed>=.55f || Vector3.Angle(turnDestination,desiredDirection)>40)turning=false;
        }
        else if(motionSpeed<.1f){target[0]=1;MotionState="Repos";}
        else
        {
            float run=Mathf.InverseLerp(WalkSpeed,RunSpeed,motionSpeed);
            target[1]=1-run;target[2]=run;
            MotionState=run>.5f ? "Course" : "Marche";
        }
        // Walking and running remain phase-aligned while blending.
        double phase=clips[1].GetTime()/Walk.length;
        phase+=dt*Mathf.Lerp(motionSpeed/WalkSpeed/Walk.length,motionSpeed/RunSpeed/Run.length,Mathf.InverseLerp(WalkSpeed,RunSpeed,motionSpeed));
        phase%=1;
        idleTime=(idleTime+dt)%Mathf.Max(.01f,(Idle!=null?Idle:Walk).length);
        clips[0].SetTime(idleTime);clips[1].SetTime(phase*Walk.length);clips[2].SetTime(phase*Run.length);
        float sum=0;
        for(int i=0;i<5;i++){weights[i]=Mathf.MoveTowards(weights[i],target[i],dt*7);sum+=weights[i];}
        interactionExitWeight=Mathf.MoveTowards(interactionExitWeight,0,dt*5f);
        for(int i=0;i<5;i++)mixer.SetInputWeight(i,(weights[i]/Mathf.Max(sum,.0001f))*(1-interactionExitWeight)*(1-swimBlend)*(1-lookingWeight));
        mixer.SetInputWeight(6,interactionExitWeight);
        mixer.SetInputWeight(7,swimBlend);
        mixer.SetInputWeight(8,lookingWeight*(1-interactionExitWeight)*(1-swimBlend));
        if(lookingWeight>.5f)MotionState="Regarde autour d’elle";
        if(swimPlayable.IsValid())swimPlayable.SetTime(swimTime);
        if(pickupLayer.IsValid())
        {
            pickupElapsed=Mathf.Min(PickupDuration,pickupElapsed+dt);
            float rise=Mathf.SmoothStep(0,1,pickupElapsed/.16f);
            float fall=1-Mathf.SmoothStep(0,1,(pickupElapsed-(PickupDuration-.32f))/.32f);
            PickupWeight=pickupElapsed<PickupDuration ? .9f*rise*fall : 0;
            // The supplied harvest clip runs through crouch, fruit contact and rise.
            pickupPlayable.SetTime(Mathf.Min(Pickup.length,pickupElapsed));
            pickupLayer.SetInputWeight(1,PickupWeight);
        }
        graph.Evaluate(dt);
    }

    public bool BeginPickup()
    {
        if(!graph.IsValid() || !pickupLayer.IsValid() || IsPicking || IsDead || Swimming)return false;
        pickupElapsed=0;pickupPlayable.SetTime(0);return true;
    }

    private void OnDisable()
    {
        AnalogInput=Vector2.zero;velocity=Vector3.zero;
        if(graph.IsValid())graph.Destroy();
        if(pickupMask!=null)Destroy(pickupMask);
        if(doorMask!=null)Destroy(doorMask);
        if(lanternMask!=null)Destroy(lanternMask);
    }

    private void OnControllerColliderHit(ControllerColliderHit hit)
    {
        var obstacle=hit.collider.GetComponent<NewRubineCadaverObstacle>();
        if(obstacle==null)return;
        LastCadaverHit=obstacle;LastCadaverHitFrame=Time.frameCount;
    }
}
