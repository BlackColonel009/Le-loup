using System;
using System.Linq;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

[RequireComponent(typeof(CharacterController))]
public sealed class NewWolfPlayable : MonoBehaviour
{
    public GameObject Grey,Alpha,Malefic;
    public NewMutantAnimation MutantAnimation;
    public AnimationClip GreyWalk,AlphaWalk,MaleficWalk;
    public AnimationClip GreyRun,AlphaRun,MaleficRun;
    public AnimationClip GreyPounce,AlphaPounce,MaleficPounce;
    public AnimationClip GreyDevour,AlphaDevour,MaleficDevour;
    public NewWolfTarget Target;
    public Camera ViewCamera;
    private Vector3 followOffset=new Vector3(0,3.2f,-5.2f);
    public void RecenterCamera()
    {
        if(!ViewCamera)return;
        followOffset=Vector3.up*3.2f-transform.forward*5.2f;
        ViewCamera.transform.position=transform.position+followOffset;
        ViewCamera.transform.LookAt(transform.position+Vector3.up*.6f);
    }
    public NewBoostPickup[] Pickups;
    public NewWolfMatchSession Match;
    public string PlayerId="Loup local";
    public float WalkSpeed=2.2f,RunSpeed=5f,Acceleration=8f,Braking=10f;
    [NonSerialized] public Vector2 SimulatedInput;
    public bool PracticeAI;
    public float Speed { get; private set; }
    public float JawOpeningDegrees { get; private set; }
    public float AttackElapsed => attackTime>0?attackDuration-attackTime:0f;
    public string ActionMessage => actionMessage;
    public float RunWeight { get; private set; }
    public bool RunClipsReady { get; private set; }
    public bool AttackClipsReady { get; private set; }
    public string FormName { get; private set; }="Gris";
    NewTransformationFx transformation;
    NewWolfShockwaveFx shockwave;
    int visibleForm=-1;
    public event Action<NewWolfPlayable> BeforeImpact;
    public NewBoostSession Session { get; private set; }
    public bool Night => Session!=null && Session.NightActive;
    public bool CanDevour => visibleForm!=2 && !transformation.Playing && Target && Target.CanDevour && WithinPounceRange() && CanSeeTarget(3f);
    public bool CanBite => !transformation.Playing && Target && !Target.Invulnerable && WithinPounceRange() && CanSeeTarget(3f);
    public string AttackLabel => visibleForm==2?"Frapper / double : balayer":CanDevour?"Dévorer":"Morsure";
    public Vector3 ActiveHeadPosition => heads!=null && heads[Mathf.Max(0,visibleForm)]?heads[Mathf.Max(0,visibleForm)].position:transform.position;
    public Vector3 ActiveMouthPosition => mouths!=null && mouths[Mathf.Max(0,visibleForm)]?mouths[Mathf.Max(0,visibleForm)].position:ActiveHeadPosition;
    GameObject[] forms;
    AnimationClip[] walks;
    AnimationClip[] runs;
    AnimationClip[] pounces,devours;
    PlayableGraph[] graphs;
    AnimationClipPlayable[] walkPlayables;
    AnimationClipPlayable[] runPlayables;
    AnimationClipPlayable[] pouncePlayables,devourPlayables;
    AnimationMixerPlayable[] gaitMixers;
    Transform[] heads,chests,jaws,mouths;
    Quaternion[] jawRest;
    readonly float[] jawMaximum={36f,32f,29f};
    CharacterController body;
    float normalBodyRadius;
    Vector3 velocity;
    Vector2 analog;
    bool draggingAnalog;
    float gaitPhase,attackTime,attackDuration,attackCooldown,queuedAttackUntil;
    float attackTravelRemaining;
    float idleLookTime,idleLookYaw;
    bool pendingImpact;
    int pendingDamage;
    string actionMessage;
    float actionMessageUntil;
    int lastAttackPressFrame=-1;
    float lastMutantPress=-10f;
    int mutantAttackKind;
    int queuedMutantKind;
    public int MutantAttackKind => mutantAttackKind;
    public bool MutantAttacking => visibleForm==2 && attackTime>0;
    public bool MutantDead { get; private set; }
    public GameObject FlattenedModel;
    public Material FlattenedMaterial;
    public AudioClip PelerineYelp;
    public float PelerineStunRemaining=>Mathf.Max(0,pelerineStunUntil-Time.time);
    public int PelerineImpactCount { get; private set; }
    float pelerineStunUntil,pelerineKnockRemaining,flattenedUntil;
    float pelerineFlinchStarted,pelerineFlinchUntil;
    Vector3 pelerineKnockDirection;
    GameObject flattenedInstance;

    public void ReceivePelerineImpact(Vector3 direction,float push,bool flatten)
    {
        if(MutantDead)return;
        PelerineImpactCount++;
        direction.y=0;pelerineKnockDirection=direction.sqrMagnitude>.01f?direction.normalized:transform.forward;
        pelerineKnockRemaining=Mathf.Max(pelerineKnockRemaining,push);
        pelerineStunUntil=Time.time+(flatten?3f:.8f);
        pelerineFlinchStarted=Time.time;
        pelerineFlinchUntil=Time.time+(flatten?.32f:.62f);
        if(PelerineYelp)AudioSource.PlayClipAtPoint(PelerineYelp,transform.position,.75f);
        if(visibleForm==2 && MutantAnimation)MutantAnimation.PlayHurt();
        attackTime=0;queuedAttackUntil=0;pendingImpact=false;
        if(flatten && FlattenedModel)
        {
            flattenedUntil=Time.time+3f;
            if(!flattenedInstance)
            {
                flattenedInstance=Instantiate(FlattenedModel,transform.position,transform.rotation,transform);
                flattenedInstance.transform.localPosition=Vector3.zero;
                var renderers=flattenedInstance.GetComponentsInChildren<Renderer>();
                if(renderers.Length>0)
                {
                    // The supplied model is already flat along its local Z axis.
                    // FBX axis conversion may leave that axis horizontal in Unity;
                    // rotate the whole supplied mesh so its thin axis points up.
                    var candidates=new[]{Quaternion.Euler(-90,0,0),Quaternion.identity,
                        Quaternion.Euler(90,0,0),Quaternion.Euler(0,0,90),Quaternion.Euler(0,0,-90)};
                    float lowest=float.PositiveInfinity;Quaternion chosen=Quaternion.identity;
                    foreach(var candidate in candidates)
                    {
                        flattenedInstance.transform.localRotation=candidate;
                        var candidateBounds=renderers[0].bounds;
                        foreach(var renderer in renderers)candidateBounds.Encapsulate(renderer.bounds);
                        if(candidateBounds.size.y<lowest-.001f)
                        {lowest=candidateBounds.size.y;chosen=candidate;}
                    }
                    flattenedInstance.transform.localRotation=chosen;
                    var bounds=renderers[0].bounds;
                    foreach(var renderer in renderers)
                    {if(FlattenedMaterial)renderer.sharedMaterial=FlattenedMaterial;bounds.Encapsulate(renderer.bounds);}
                    float largest=Mathf.Max(bounds.size.x,Mathf.Max(bounds.size.y,bounds.size.z));
                    flattenedInstance.transform.localScale*=1.35f/Mathf.Max(.01f,largest);
                    bounds=renderers[0].bounds;
                    foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
                    flattenedInstance.transform.position+=Vector3.up*(transform.position.y+.02f-bounds.min.y);
                }
            }
            if(forms!=null && visibleForm>=0)forms[visibleForm].SetActive(false);
        }
    }
    Rect AttackButtonRect => new Rect(Screen.width-180,35,160,56);
    bool devouring;
    Vector3 targetStart,throwVelocity;
    Quaternion targetStartRotation;
    float throwTime;
    enum VictimMotion { None,Grab,Throw }
    VictimMotion victimMotion;
    const float GrabLength=1.5f;
    static AnimationClip LoadRun(string name)
        => Resources.LoadAll<AnimationClip>("WolfRun/"+name+"_Run")
            .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
    static AnimationClip LoadAttack(string name,string kind)
        => Resources.LoadAll<AnimationClip>("WolfAttack/"+name+"_"+kind)
            .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));

    void Awake()
    {
        body=GetComponent<CharacterController>();
        normalBodyRadius=body.radius;
        forms=new[]{Grey,Alpha,Malefic};walks=new[]{GreyWalk,AlphaWalk,MaleficWalk};
        runs=new[]{GreyRun?GreyRun:LoadRun("Gris"),AlphaRun?AlphaRun:LoadRun("AlphaNoir"),
            MaleficRun?MaleficRun:LoadRun("Malefique")};
        pounces=new[]{GreyPounce?GreyPounce:LoadAttack("Gris","Pounce"),
            AlphaPounce?AlphaPounce:LoadAttack("AlphaNoir","Pounce"),
            MaleficPounce?MaleficPounce:LoadAttack("Malefique","Pounce")};
        devours=new[]{GreyDevour?GreyDevour:LoadAttack("Gris","Devour"),
            AlphaDevour?AlphaDevour:LoadAttack("AlphaNoir","Devour"),
            MaleficDevour?MaleficDevour:LoadAttack("Malefique","Devour")};
        RunClipsReady=runs[0] && runs[1] && (runs[2] || MutantAnimation);
        AttackClipsReady=pounces[0] && pounces[1] && devours[0] && devours[1] && MutantAnimation;
        if(!RunClipsReady)Debug.LogError("WOLF_RUN_MISSING: import the three WolfRun FBX clips");
        if(!AttackClipsReady)Debug.LogError("WOLF_ATTACK_CLIP_MISSING: import the six WolfAttack FBX clips");
        graphs=new PlayableGraph[3];walkPlayables=new AnimationClipPlayable[3];
        runPlayables=new AnimationClipPlayable[3];gaitMixers=new AnimationMixerPlayable[3];
        pouncePlayables=new AnimationClipPlayable[3];devourPlayables=new AnimationClipPlayable[3];
        heads=new Transform[3];chests=new Transform[3];jaws=new Transform[3];mouths=new Transform[3];jawRest=new Quaternion[3];
        for(int i=0;i<3;i++)
        {
            if(!forms[i] || !walks[i])throw new Exception("Wolf model or walking clip missing: "+i);
            var animator=forms[i].GetComponentInChildren<Animator>(true);
            if(!animator)animator=forms[i].AddComponent<Animator>();
            if(i!=2 || !MutantAnimation)
            {
                graphs[i]=PlayableGraph.Create("Wolf "+i);graphs[i].SetTimeUpdateMode(DirectorUpdateMode.GameTime);
                walkPlayables[i]=AnimationClipPlayable.Create(graphs[i],walks[i]);walkPlayables[i].SetSpeed(0);
                runPlayables[i]=AnimationClipPlayable.Create(graphs[i],runs[i]?runs[i]:walks[i]);runPlayables[i].SetSpeed(0);
                pouncePlayables[i]=AnimationClipPlayable.Create(graphs[i],pounces[i]?pounces[i]:walks[i]);pouncePlayables[i].SetSpeed(0);
                devourPlayables[i]=AnimationClipPlayable.Create(graphs[i],devours[i]?devours[i]:walks[i]);devourPlayables[i].SetSpeed(0);
                gaitMixers[i]=AnimationMixerPlayable.Create(graphs[i],4);
                graphs[i].Connect(walkPlayables[i],0,gaitMixers[i],0);
                graphs[i].Connect(runPlayables[i],0,gaitMixers[i],1);
                graphs[i].Connect(pouncePlayables[i],0,gaitMixers[i],2);
                graphs[i].Connect(devourPlayables[i],0,gaitMixers[i],3);
                gaitMixers[i].SetInputWeight(0,1f);gaitMixers[i].SetInputWeight(1,0f);
                gaitMixers[i].SetInputWeight(2,0f);gaitMixers[i].SetInputWeight(3,0f);
                var output=AnimationPlayableOutput.Create(graphs[i],"Wolf gait",animator);
                output.SetSourcePlayable(gaitMixers[i]);graphs[i].Play();
            }
            heads[i]=forms[i].GetComponentsInChildren<Transform>(true).FirstOrDefault(t=>t.name=="head");
            chests[i]=forms[i].GetComponentsInChildren<Transform>(true).FirstOrDefault(t=>t.name=="chest");
            jaws[i]=forms[i].GetComponentsInChildren<Transform>(true).FirstOrDefault(t=>t.name=="jaw");
            mouths[i]=forms[i].GetComponentsInChildren<Transform>(true).FirstOrDefault(t=>t.name=="mouth_grip");
            if(i==2 && MutantAnimation)
            {
                heads[i]=FindHumanBone(animator,HumanBodyBones.Head);
                chests[i]=FindHumanBone(animator,HumanBodyBones.Chest);
                mouths[i]=FindHumanBone(animator,HumanBodyBones.RightHand);
            }
            if(!heads[i] || !chests[i] || !mouths[i] || (i!=2 && !jaws[i]))
                throw new Exception("Wolf contact rig missing: "+i);
            if(jaws[i])jawRest[i]=jaws[i].localRotation;
        }
        Session=Match?Match.Session:new NewBoostSession();
        Session.Register(PlayerId,NewBoostRole.Wolf);
        if(!Match)Session.BeginNight();
        transformation=GetComponent<NewTransformationFx>();
        if(!transformation)transformation=gameObject.AddComponent<NewTransformationFx>();
        shockwave=GetComponent<NewWolfShockwaveFx>();
        if(!shockwave)shockwave=gameObject.AddComponent<NewWolfShockwaveFx>();
        UpdateForm();
    }
    void TickFlattened()
    {
        if(flattenedInstance && Time.time>=flattenedUntil)
        {
            Destroy(flattenedInstance);flattenedInstance=null;
            if(forms!=null && visibleForm>=0)forms[visibleForm].SetActive(true);
        }
        else if(flattenedInstance && forms!=null && visibleForm>=0)forms[visibleForm].SetActive(false);
    }
    static Transform FindHumanBone(Animator animator,HumanBodyBones bone)
    {
        if(animator.isHuman)return animator.GetBoneTransform(bone);
        var name=bone.ToString();
        if(bone==HumanBodyBones.Chest)name="Spine2";
        return animator.GetComponentsInChildren<Transform>(true)
            .FirstOrDefault(t=>t.name.EndsWith(name,StringComparison.OrdinalIgnoreCase));
    }
    public void KillMutant(){if(visibleForm==2){MutantDead=true;queuedAttackUntil=0;attackTime=0;velocity=Vector3.zero;MutantAnimation.Die();}}
    void OnDestroy() { if(graphs!=null)foreach(var graph in graphs)if(graph.IsValid())graph.Destroy(); }
    void Update()
    {
        if(!PracticeAI)
        {
            if(Input.GetKeyDown(KeyCode.N)){if(Night)Session.EndNight();else Session.BeginNight();}
            if(Input.GetKeyDown(KeyCode.Alpha1))ActivateStone();
            if(Input.GetKeyDown(KeyCode.Alpha2))ActivateHeart();
            if(Input.GetKeyDown(KeyCode.Alpha3))ActivateCurse();
            if(Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.F))RequestAttack();
            if(Input.GetKeyDown(KeyCode.J))RequestJumpAttack();
            bool mousePressed=Input.GetMouseButtonDown(0);
            if(mousePressed && !GetComponent<NewCharacterHud>())
                PressAttackAt(new Vector2(Input.mousePosition.x,Screen.height-Input.mousePosition.y));
            if(!GetComponent<NewCharacterHud>() && !mousePressed && Input.touchCount>0 && Input.GetTouch(0).phase==TouchPhase.Began)
            {
                var touch=Input.GetTouch(0).position;
                PressAttackAt(new Vector2(touch.x,Screen.height-touch.y));
            }
            if(Target && Input.GetKeyDown(KeyCode.C))Target.Crouched=!Target.Crouched;
        }
        if(Pickups!=null)foreach(var pickup in Pickups)
        {
            if(!pickup || pickup.Collected || Vector3.Distance(transform.position,pickup.transform.position)>pickup.Radius)continue;
            if(Session.Collect(PlayerId,pickup.Kind,Time.time))
            {
                pickup.Take();
                ShowAction("Artefact ramassé : choisis son bouton pour l'activer");
            }
        }
        UpdateForm();
        TickFlattened();
        body.radius=attackTime>0?Mathf.Min(normalBodyRadius,.27f):normalBodyRadius;
        float horizontal=PracticeAI?0:
            ((Input.GetKey(KeyCode.D)||Input.GetKey(KeyCode.RightArrow)?1:0)
            -(Input.GetKey(KeyCode.Q)||Input.GetKey(KeyCode.A)||Input.GetKey(KeyCode.LeftArrow)?1:0));
        float vertical=PracticeAI?0:
            ((Input.GetKey(KeyCode.Z)||Input.GetKey(KeyCode.W)||Input.GetKey(KeyCode.UpArrow)?1:0)
            -(Input.GetKey(KeyCode.S)||Input.GetKey(KeyCode.DownArrow)?1:0));
        var input=new Vector2(horizontal,vertical)+analog+SimulatedInput;
        input=Vector2.ClampMagnitude(input,1f);
        var forward=ViewCamera?ViewCamera.transform.forward:Vector3.forward;forward.y=0;forward.Normalize();
        var right=ViewCamera?ViewCamera.transform.right:Vector3.right;right.y=0;right.Normalize();
        var desired=(right*input.x+forward*input.y);
        float multiplier=Session.SpeedMultiplier(PlayerId,Time.time);
        float wantedSpeed=input.magnitude<.6f?WalkSpeed*input.magnitude/.6f:Mathf.Lerp(WalkSpeed,RunSpeed,(input.magnitude-.6f)/.4f);
        if(attackTime>0 || MutantDead || Time.time<pelerineStunUntil)wantedSpeed=0f;
        Vector3 wanted=desired.sqrMagnitude>.001f?desired.normalized*wantedSpeed*multiplier:Vector3.zero;
        velocity=Vector3.MoveTowards(velocity,wanted,(wanted.sqrMagnitude>velocity.sqrMagnitude?Acceleration:Braking)*Time.deltaTime);
        Speed=velocity.magnitude;
        if(velocity.sqrMagnitude>.04f)transform.rotation=Quaternion.Slerp(transform.rotation,Quaternion.LookRotation(velocity),Mathf.Clamp01(Time.deltaTime*11));
        body.Move((velocity+Vector3.down*2f)*Time.deltaTime);
        if(pelerineKnockRemaining>0)
        {
            float step=Mathf.Min(pelerineKnockRemaining,8f*Time.deltaTime);
            body.Move(pelerineKnockDirection*step);
            pelerineKnockRemaining-=step;
        }
        if(pendingImpact)
        {
            float elapsedAttack=attackDuration-attackTime;
            float travelTime=visibleForm==2?1.35f:.35f;
            if(attackTravelRemaining>0 && elapsedAttack<travelTime)
            {
                float step=Mathf.Min(attackTravelRemaining,
                    (visibleForm==2?3f/1.35f:2.3f/.35f)*Time.deltaTime);
                body.Move(transform.forward*step);
                attackTravelRemaining-=step;
            }
            // The punch hand reaches Rubine at ~0.27 s; at 48% of the clip it has
            // already withdrawn, leaving a visible gap before the hit reaction.
            float impactAt=visibleForm==2?(mutantAttackKind==3?1.4f:
                mutantAttackKind==2?attackDuration*.42f:.25f):.28f;
            if(elapsedAttack>=impactAt)ApplyImpact();
        }
        if(queuedAttackUntil>Time.time && Attack())queuedAttackUntil=0;
        else if(queuedAttackUntil>0 && queuedAttackUntil<=Time.time)
        {queuedAttackUntil=0;ShowAction("Enchaînement expiré");}
        int active=ActiveForm();
        float desiredRun=Mathf.InverseLerp(2.7f,4.2f,Speed);
        RunWeight=Mathf.MoveTowards(RunWeight,desiredRun,Time.deltaTime*4f);
        gaitPhase=(gaitPhase+Time.deltaTime*Mathf.Lerp(0f,1.8f,Mathf.Clamp01(Speed/RunSpeed)))%1f;
        for(int i=0;i<3;i++)
        {
            if(i==2 && MutantAnimation)continue;
            walkPlayables[i].SetTime(gaitPhase*Math.Max(.1,walks[i].length));
            runPlayables[i].SetTime(gaitPhase*Math.Max(.1,(runs[i]?runs[i]:walks[i]).length));
            float elapsed=attackDuration-attackTime;
            float attackWeight=attackTime>0?Mathf.Min(1f,elapsed/.10f,attackTime/.12f):0f;
            float devourWeight=devouring?attackWeight*Mathf.SmoothStep(0f,1f,Mathf.Clamp01((elapsed-.42f)/.18f)):0f;
            float pounceWeight=attackWeight-devourWeight;
            pouncePlayables[i].SetTime(Mathf.Clamp01(elapsed/.65f)*Math.Max(.1,(pounces[i]?pounces[i]:walks[i]).length));
            devourPlayables[i].SetTime(Mathf.Clamp01((elapsed-.42f)/1.38f)*Math.Max(.1,(devours[i]?devours[i]:walks[i]).length));
            gaitMixers[i].SetInputWeight(0,(1f-RunWeight)*(1f-attackWeight));
            gaitMixers[i].SetInputWeight(1,RunWeight*(1f-attackWeight));
            gaitMixers[i].SetInputWeight(2,pounceWeight);
            gaitMixers[i].SetInputWeight(3,devourWeight);
        }
        if(attackTime>0)attackTime=Mathf.Max(0,attackTime-Time.deltaTime);
        if(ViewCamera)
        {
            var destination=transform.position+followOffset;
            ViewCamera.transform.position=Vector3.Lerp(ViewCamera.transform.position,destination,Mathf.Clamp01(Time.deltaTime*8));
            ViewCamera.transform.LookAt(transform.position+Vector3.up*.6f);
        }
    }
    void LateUpdate()
    {
        int i=Mathf.Max(0,visibleForm);
        if(Time.time<pelerineFlinchUntil && !flattenedInstance && i<2)
        {
            float t=Mathf.Clamp01((Time.time-pelerineFlinchStarted)/
                Mathf.Max(.01f,pelerineFlinchUntil-pelerineFlinchStarted));
            float weight=Mathf.Sin(Mathf.PI*t);
            if(chests[i])chests[i].rotation=Quaternion.AngleAxis(28f*weight,transform.right)*chests[i].rotation;
            if(heads[i])heads[i].rotation=Quaternion.AngleAxis(35f*weight,transform.right)*heads[i].rotation;
        }
        if(i<2 && heads[i])
        {
            bool resting=Speed<.12f && attackTime<=0 && !pendingImpact &&
                !transformation.Playing && !MutantDead;
            idleLookTime=resting?idleLookTime+Time.deltaTime:0f;
            float scan=idleLookTime>=10f?(idleLookTime-10f)%15f:15f;
            float yaw=0f;
            if(scan<4.8f)
            {
                float envelope=Mathf.Sin(Mathf.PI*scan/4.8f);
                yaw=20f*Mathf.Sin(2f*Mathf.PI*scan/4.8f)*envelope*envelope;
            }
            idleLookYaw=Mathf.MoveTowards(idleLookYaw,yaw,Time.deltaTime*80f);
            // The gait playable refreshes the neck pose each frame; this only
            // turns the head and leaves the body/root fixed.
            if(Mathf.Abs(idleLookYaw)>.01f)
                heads[i].rotation=Quaternion.AngleAxis(idleLookYaw,transform.up)*heads[i].rotation;
        }
        float phase=attackTime>0?1f-attackTime/Mathf.Max(.01f,attackDuration):1f;
        float angle=0f;
        if(attackTime>0)
        {
            if(devouring)
            {
                float held=i==0?2f:-10f;
                angle=phase<.18f?Mathf.Lerp(0,jawMaximum[i],phase/.18f)
                    :phase<.40f?Mathf.Lerp(jawMaximum[i],held,(phase-.18f)/.22f)
                    :phase<.86f?held:Mathf.Lerp(held,jawMaximum[i],(phase-.86f)/.14f);
            }
            else angle=jawMaximum[i]*Mathf.Sin(Mathf.PI*Mathf.Clamp01(phase));
        }
        if(jaws[i])
        {
            var worldAxis=Vector3.Cross(transform.forward,Vector3.down).normalized;
            var axisInParent=jaws[i].parent.InverseTransformDirection(worldAxis);
            jaws[i].localRotation=Quaternion.AngleAxis(angle,axisInParent)*jawRest[i];
        }
        JawOpeningDegrees=angle;
        if(pendingImpact && Target && heads[i] && mouths[i])
        {
            Vector3 muzzle=mouths[i].position-heads[i].position;
            Vector3 contact=BiteContactPosition()-heads[i].position;
            if(muzzle.sqrMagnitude>.002f && contact.sqrMagnitude>.002f)
            {
                var aim=Quaternion.FromToRotation(muzzle,contact);
                heads[i].rotation=Quaternion.RotateTowards(Quaternion.identity,aim,48f)*heads[i].rotation;
            }
        }
        UpdateVictimMotion();
    }
    int ActiveForm()=>Session.ExclusiveAlphaOwner==PlayerId && Night?2:Session.IsAlpha(PlayerId,Time.time)?1:0;
    void UpdateForm()
    {
        int selected=ActiveForm();
        if(visibleForm<0)
        {
            visibleForm=selected;SetVisibleForm(selected);return;
        }
        if(selected==visibleForm || transformation.Playing)return;
        transformation.PlayWolf(selected!=0,()=>{visibleForm=selected;SetVisibleForm(selected);
            if(selected==2 && MutantAnimation)MutantAnimation.RoarAfterTransformation();});
    }
    void SetVisibleForm(int selected)
    {
        for(int i=0;i<forms.Length;i++)if(forms[i].activeSelf!=(i==selected))forms[i].SetActive(i==selected);
        FormName=selected==2?"Maléfique":selected==1?"Alpha":"Gris";
    }
    bool CanSeeTarget(float range)
    {
        if(!Target || Target.Hidden || Target.Invisible || Target.Invulnerable)return false;
        Vector3 from=ActiveMouthPosition;
        Vector3 to=BiteContactPosition();
        if(Vector3.Distance(from,to)>range)return false;
        return ClearSight(from,to);
    }
    bool WithinPounceRange()
    {
        if(!Target)return false;
        var delta=Target.transform.position-transform.position;delta.y=0;
        return delta.sqrMagnitude<=9f;
    }
    Vector3 BiteContactPosition()
    {
        if(visibleForm==2 && Target.TryGetComponent<Collider>(out var body) && body.enabled)
            return body.ClosestPoint(ActiveMouthPosition);
        if(devouring)
        {
            var grip=Target.NearestGrabPoint(ActiveMouthPosition);
            if(grip)return grip.position;
        }
        var chest=Target.Chest?Target.Chest.position:Target.transform.position+Vector3.up*.55f;
        return chest-Target.transform.forward*.12f;
    }
    bool ClearSight(Vector3 from,Vector3 to)
    {
        var hits=Physics.RaycastAll(from,(to-from).normalized,Vector3.Distance(from,to));
        foreach(var hit in hits)
            if(!hit.transform.IsChildOf(transform) && !hit.transform.IsChildOf(Target.transform) && !hit.collider.isTrigger)return false;
        return true;
    }
    public bool ActivateStone()
    {
        bool activated=Session.ActivateAlphaStone(PlayerId,Time.time);
        if(activated)UpdateForm();
        ShowAction(activated?"Pierre activée : Alpha 20 s":ActivationFailure(Session.Actor(PlayerId).AlphaStones));
        return activated;
    }
    public bool ActivateHeart()
    {
        bool activated=Session.ActivateAlphaHeart(PlayerId,Time.time);
        if(activated)UpdateForm();
        ShowAction(activated?"Cœur activé : Alpha rapide 15 s":ActivationFailure(Session.Actor(PlayerId).AlphaHearts));
        return activated;
    }
    public bool ActivateCurse()
    {
        bool activated=Session.ActivateCursedArm(PlayerId,Time.time);
        if(activated)UpdateForm();
        ShowAction(activated?"Malédiction activée jusqu'à l'aube":ActivationFailure(Session.Actor(PlayerId).CursedArms));
        return activated;
    }
    string ActivationFailure(int inventory)
    {
        if(inventory<1)return "Ramasse d'abord cet artefact";
        if(!Night)return "Pouvoir utilisable la nuit";
        return "Un autre loup détient déjà l'Alpha exclusif";
    }
    void ShowAction(string message){actionMessage=message;actionMessageUntil=Time.time+3f;}
    public bool PressAttackAt(Vector2 guiPosition)
    {
        if(!AttackButtonRect.Contains(guiPosition))return false;
        if(lastAttackPressFrame==Time.frameCount)return true;
        lastAttackPressFrame=Time.frameCount;
        return RequestAttack();
    }
    public bool RequestAttack()
    {
        if(MutantDead)return false;
        if(visibleForm==2)
        {
            bool doublePress=Time.time-lastMutantPress<.35f;
            lastMutantPress=Time.time;
            if(doublePress){queuedMutantKind=2;queuedAttackUntil=Mathf.Max(Time.time+.35f,attackCooldown+.2f);
                ShowAction("Balayage enchaîné");return true;}
            queuedMutantKind=1;
        }
        if(Attack()){queuedAttackUntil=0;return true;}
        ShowAction("Attaque indisponible : attends la fin du mouvement");return false;
    }
    public bool RequestJumpAttack()
    {
        if(visibleForm!=2 || MutantDead || transformation.Playing)return false;
        queuedMutantKind=3;
        if(Attack())return true;
        queuedMutantKind=0;ShowAction("Attaque sautée indisponible");return false;
    }
    public bool Attack()
    {
        if(transformation.Playing || MutantDead)return false;
        if(Time.time<attackCooldown || victimMotion!=VictimMotion.None)return false;
        bool take=CanDevour;
        if(visibleForm==2){mutantAttackKind=queuedMutantKind==0?1:queuedMutantKind;queuedMutantKind=0;}
        devouring=take;attackDuration=take?GrabLength+.3f:visibleForm==2?
            MutantAnimation.AttackLength(mutantAttackKind):.75f;
        attackTime=attackDuration;attackCooldown=Time.time+attackDuration+.25f;
        velocity=Vector3.zero;queuedAttackUntil=0;
        attackTravelRemaining=visibleForm==2?(mutantAttackKind==3?3f:0f):2.3f;
        pendingImpact=true;pendingDamage=visibleForm==2?(mutantAttackKind==3?2:1):Session.IsAlpha(PlayerId,Time.time)?2:1;
        string action=visibleForm==2?mutantAttackKind==3?"Attaque sautée":mutantAttackKind==2?"Balayage":"Frappe":take?"Dévorer":"Morsure";
        ShowAction(action+" engagée");
        Debug.Log("WOLF_ATTACK_START "+action+" form="+FormName);
        return true;
    }
    void ApplyImpact()
    {
        pendingImpact=false;
        bool heavyLanding=visibleForm==2 && mutantAttackKind==3;
        Vector3 landing=transform.position;
        if(heavyLanding)
        {
            if(shockwave)shockwave.Play(landing);
            bool hit=false;
            foreach(var other in FindObjectsByType<NewWolfTarget>(FindObjectsSortMode.None))
            {
                if(other.Invulnerable || other.Hidden || other.Invisible ||
                   Vector3.Distance(other.transform.position,landing)>NewWolfShockwaveFx.Radius)continue;
                if(other==Target)BeforeImpact?.Invoke(this);
                var direction=other.transform.position-landing;direction.y=0;
                other.Hurt(pendingDamage,direction.normalized,1.7f,true);hit=true;
            }
            ShowAction(hit?"Onde de choc : "+pendingDamage+" cœurs":"Saut lourd : aucune cible dans l'onde");
            return;
        }
        if(!Target || Target.Invulnerable || Target.Hidden || Target.Invisible)
        {ShowAction("Attaque sans cible");return;}
        var delta=Target.transform.position-transform.position;delta.y=0;
        Vector3 from=transform.position+Vector3.up*.6f;
        Vector3 to=Target.Chest?Target.Chest.position:Target.transform.position+Vector3.up*.55f;
        if(delta.magnitude>1.35f || Vector3.Dot(transform.forward,delta.normalized)<.1f || !ClearSight(from,to))
        {ShowAction("Attaque manquée : aucune cible devant le loup");return;}
        BeforeImpact?.Invoke(this);
        Target.Hurt(pendingDamage,transform.forward,visibleForm==2?1.15f:.12f,false);
        ShowAction(devouring?"Rubine saisie par la gueule":
            (visibleForm==2?"Coup du loup maléfique":"Morsure")+" : "+pendingDamage+" cœur(s)");
        if(devouring && Target.BeginGrab(ActiveMouthPosition))
        {
            victimMotion=VictimMotion.Grab;targetStart=Target.transform.position;
            targetStartRotation=Target.transform.rotation;throwTime=0;
        }
        Debug.Log("WOLF_ATTACK_IMPACT "+(devouring?"Dévorer":visibleForm==2?"Frappe":"Morsure")+
            " form="+FormName+" damage="+pendingDamage+" hearts="+Target.Hearts);
    }
    void UpdateVictimMotion()
    {
        if(!Target || victimMotion==VictimMotion.None)return;
        if(victimMotion==VictimMotion.Grab)
        {
            float phase=1f-attackTime/GrabLength;
            Vector3 mouth=ActiveMouthPosition;
            float grasp=Mathf.SmoothStep(0,1,Mathf.Clamp01(phase*7f));
            float shake=Mathf.Sin(phase*18f)*15f*Mathf.Sin(Mathf.PI*phase);
            var holdingRotation=transform.rotation*Quaternion.Euler(-55f,shake,22f);
            Target.transform.rotation=Quaternion.Slerp(targetStartRotation,holdingRotation,grasp);
            Vector3 torsoOffset=Target.GripPoint
                ? Target.GripPoint.position-Target.transform.position
                : Target.transform.rotation*(Vector3.up*.62f);
            Vector3 grip=mouth;
            Vector3 holdingRoot=grip-torsoOffset+transform.right*(Mathf.Sin(phase*18f)*.05f*Mathf.Sin(Mathf.PI*phase));
            Target.transform.position=Vector3.Lerp(targetStart,holdingRoot,grasp);
            if(attackTime<=0)
            {
                victimMotion=VictimMotion.Throw;throwVelocity=transform.forward*3.5f+Vector3.up*2.3f;throwTime=0;
            }
        }
        else
        {
            float dt=Time.deltaTime;throwTime+=dt;throwVelocity+=Physics.gravity*dt;
            Target.transform.position+=throwVelocity*dt;
            Target.transform.rotation=Quaternion.Slerp(Target.transform.rotation,Quaternion.identity,Mathf.Clamp01(dt*2.5f));
            if(Target.transform.position.y<=0 || throwTime>1.8f)
            {
                var p=Target.transform.position;p.y=0;Target.transform.position=p;
                Target.transform.rotation=Quaternion.identity;Target.Release();victimMotion=VictimMotion.None;
            }
        }
    }
    void OnGUI()
    {
        if(PracticeAI)return;
        if(GetComponent<NewCharacterHud>())return;
        var stick=new Rect(25,Screen.height-165,140,140);
        var ev=Event.current;
        if(ev.type==EventType.MouseDown && ev.button==0 && stick.Contains(ev.mousePosition))
        {draggingAnalog=true;ev.Use();}
        if(ev.type==EventType.MouseDown && ev.button==0 && AttackButtonRect.Contains(ev.mousePosition))
        {PressAttackAt(ev.mousePosition);ev.Use();}
        if(ev.type==EventType.MouseUp && draggingAnalog)
        {draggingAnalog=false;analog=Vector2.zero;ev.Use();}
        if(draggingAnalog)
        {
            var delta=ev.mousePosition-stick.center;
            analog=Vector2.ClampMagnitude(new Vector2(delta.x,-delta.y)/55f,1);
            if(ev.type==EventType.MouseDrag)ev.Use();
        }
        GUI.Box(stick,"Analogue");
        var dot=stick.center+new Vector2(analog.x*50,-analog.y*50);
        GUI.Box(new Rect(dot.x-18,dot.y-18,36,36),"");
        var style=new GUIStyle(GUI.skin.label){fontSize=19,normal={textColor=Color.white}};
        GUI.Label(new Rect(20,15,700,30),"LOUP · "+FormName+" · "+(Night?"Nuit":"Jour")+" · "+Speed.ToString("0.0")+" m/s",style);
        GUI.Label(new Rect(20,45,900,30),"ZQSD/WASD : courir · 1 pierre · 2 cœur · 3 malédiction · N jour/nuit · C cible accroupie",style);
        if(Target)GUI.Label(new Rect(20,75,680,30),"Rubine : "+Target.Hearts+" cœurs · "+(Target.Crouched?"accroupie":"debout"),style);
        var a=Session.Actor(PlayerId);
        GUI.Label(new Rect(20,105,900,30),"Pierre Alpha : "+a.AlphaStones+" · Cœur Alpha : "+a.AlphaHearts+" · Bras maudit : "+a.CursedArms+" · vitesse ×"+Session.SpeedMultiplier(PlayerId,Time.time),style);
        float targetDistance=Target?Vector2.Distance(new Vector2(transform.position.x,transform.position.z),
            new Vector2(Target.transform.position.x,Target.transform.position.z)):float.PositiveInfinity;
        string attackHint=CanDevour?"Dévorer disponible":CanBite?"Morsure au contact":
            targetDistance<=2f?"Morsure : appuie pour bondir":"Morsure : rapproche-toi ("+targetDistance.ToString("0.0")+" m)";
        GUI.Label(new Rect(20,135,750,30),attackHint,style);
        if(Time.time<actionMessageUntil)GUI.Label(new Rect(20,165,750,30),actionMessage,style);
        GUI.Box(AttackButtonRect,AttackLabel+" [Espace]",GUI.skin.button);
        if(visibleForm==2 && GUI.Button(new Rect(Screen.width-180,260,160,42),"Attaque sautée [J]"))RequestJumpAttack();
        if(GUI.Button(new Rect(Screen.width-180,100,160,42),"Pierre Alpha [1]"))ActivateStone();
        if(GUI.Button(new Rect(Screen.width-180,150,160,42),"Cœur Alpha [2]"))ActivateHeart();
        if(GUI.Button(new Rect(Screen.width-180,200,160,42),"Malédiction [3]"))ActivateCurse();
    }
}
