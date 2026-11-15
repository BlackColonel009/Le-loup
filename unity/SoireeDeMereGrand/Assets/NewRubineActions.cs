using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using UnityEngine.Video;

// Actions of the new rig. Day-work is invoked by a task, never by free movement.
public sealed class NewRubineActions : MonoBehaviour
{
    public RubineLocomotionMotor Motor;
    public Animator Skin;
    public AnimationClip Climb,Jump,Dig,Vault,Roll,Impact,Feint;
    public Transform[] Cadavers;
    public Transform Trunk;
    public Transform ExitTrunk;
    public VideoClip DayTransportVideo;
    public VideoClip NightTransportVideo;
    public bool IsNight;
    public VideoClip SelectedTransportVideo => IsNight ? NightTransportVideo : DayTransportVideo;
    public float StandingDuration=1.0f;
    public GameObject Torch;
    public Light TorchLight;
    public float GripCurlScale=1.35f;
    public float ForearmRollDegrees=180f;
    public bool TorchOn { get; private set; }
    public string ActionName { get; private set; }="";
    public bool Busy => !string.IsNullOrEmpty(ActionName);
    public float WorkProgress => workDuration>0 && (ActionName=="réparation" || ActionName=="piège" || ActionName=="lanterne")
        ? Mathf.Clamp01(elapsed/workDuration) : 0;
    private float elapsed;
    private float workDuration;
    private Transform upper,lower,hand;
    private Transform[] fingers;
    private Quaternion[] initial;
    private Vector3 gripInHand;
    private float torchAmount;
    private bool loggedTorchPose;
    private Vector3 actionStart;
    private Vector3 vaultEnd;
    private float vaultHeight;
    private CharacterController vaultController;
    private float queuedVaultUntil,impactCooldownUntil;
    private Vector3 rollStart;
    private Vector3 rollForward;
    private float rollStartTime;
    private float speedBeforeVault;
    public float LandingRollDistance=1.3f;
    private float rollGroundOffset;
    private Button vaultButton;
    private Button feintButton;
    private Vector3 feintStart,feintDirection;
    private float feintDuration,feintCooldownUntil,speedBeforeFeint;
    public bool FeintActive => ActionName=="Feinte";
    private SkinnedMeshRenderer bodyRenderer;
    private static readonly HumanBodyBones[] ContactBones={HumanBodyBones.LeftFoot,
        HumanBodyBones.RightFoot,HumanBodyBones.LeftHand,HumanBodyBones.RightHand,HumanBodyBones.Head};
    public bool VaultQueued => queuedVaultUntil>Time.time;
    public event Action<string> DayWorkCompleted;
    public event Action<bool> NightChanged;
    private UIDocument document;
    private VideoPlayer transportPlayer;
    private VideoClip activeTransportVideo;
    private Button timeButton;
    private Renderer[] characterRenderers;
    private bool[] rendererVisibility;
    private DisplayStyle controlsBeforeVideo;
    public bool WaitingForVideo => ActionName=="Transition vidéo" && activeTransportVideo==null;
    public VideoClip PlayingTransportVideo => transportPlayer ? transportPlayer.clip : null;
    public bool TransportFrameVisible => transportPlayer && transportPlayer.isPlaying && transportPlayer.frame>0;
    private void Start()
    {
        var newVault=Array.Find(Resources.LoadAll<AnimationClip>("RubineMoves/Jump Over"),
            clip=>!clip.name.StartsWith("__preview__"));
        if(newVault)Vault=newVault;
        var newFeint=Array.Find(Resources.LoadAll<AnimationClip>("RubineMoves/Jumping"),
            clip=>!clip.name.StartsWith("__preview__"));
        if(newFeint)Feint=newFeint;
        upper=Skin.GetBoneTransform(HumanBodyBones.LeftUpperArm);
        lower=Skin.GetBoneTransform(HumanBodyBones.LeftLowerArm);
        hand=Skin.GetBoneTransform(HumanBodyBones.LeftHand);
        if(upper==null || lower==null || hand==null)throw new Exception("New Rubine left arm missing");
        var fingerNames=new[]{"Left_ThumbProximal","Left_ThumbIntermediate","Left_ThumbDistal",
            "Left_IndexProximal","Left_IndexIntermediate","Left_IndexDistal",
            "Left_MiddleProximal","Left_MiddleIntermediate","Left_MiddleDistal",
            "Left_RingProximal","Left_RingIntermediate","Left_RingDistal",
            "Left_PinkyProximal","Left_PinkyIntermediate","Left_PinkyDistal"};
        var found=new Transform[fingerNames.Length];
        var all=Skin.GetComponentsInChildren<Transform>();
        for(int i=0;i<found.Length;i++)
        {
            var name=fingerNames[i];
            found[i]=Array.Find(all,t=>t.name==name);
            if(found[i]==null)throw new Exception("Missing finger joint "+name);
        }
        fingers=found;
        var skin=Array.Find(Skin.GetComponentsInChildren<SkinnedMeshRenderer>(),
            r=>r.name.Contains("Rubine_Corps_Complet_Sans_Cape"))
            ?? Skin.GetComponentInChildren<SkinnedMeshRenderer>();
        var handIndex=Array.IndexOf(skin.bones,hand);
        if(handIndex>=0 && skin.sharedMesh.isReadable)
        {
            var indices=new HashSet<int>{handIndex};
            foreach(var finger in fingers){int index=Array.IndexOf(skin.bones,finger);if(index>=0)indices.Add(index);}
            var vertices=skin.sharedMesh.vertices;
            var counts=skin.sharedMesh.GetBonesPerVertex();var weights=skin.sharedMesh.GetAllBoneWeights();
            int cursor=0,count=0;Vector3 sum=Vector3.zero;
            for(int v=0;v<Mathf.Min(vertices.Length,counts.Length);v++)
            {
                bool isHand=false;
                for(int j=0;j<counts[v];j++)
                    if(indices.Contains(weights[cursor+j].boneIndex) && weights[cursor+j].weight>.2f)isHand=true;
                cursor+=counts[v];
                if(isHand){sum+=skin.sharedMesh.bindposes[handIndex].MultiplyPoint3x4(vertices[v]);count++;}
            }
            counts.Dispose();weights.Dispose();
            if(count>0)gripInHand=sum/count;
            Debug.Log("NEW_RUBINE_HAND_CONTACT vertices="+count+" local="+gripInHand);
        }
        initial=new Quaternion[fingers.Length];
        for(int i=0;i<fingers.Length;i++)initial[i]=fingers[i].localRotation;
        bodyRenderer=skin;
        if(Torch){Torch.transform.SetParent(hand,true);Torch.SetActive(false);}
        if(TorchLight)TorchLight.enabled=false;
        transportPlayer=GetComponent<VideoPlayer>();
        if(transportPlayer==null)transportPlayer=gameObject.AddComponent<VideoPlayer>();
        transportPlayer.playOnAwake=false;transportPlayer.isLooping=false;
        transportPlayer.renderMode=VideoRenderMode.CameraNearPlane;
        transportPlayer.aspectRatio=VideoAspectRatio.FitOutside;
        transportPlayer.targetCameraAlpha=1f;
        transportPlayer.targetCamera=Motor.ViewCamera;
        transportPlayer.loopPointReached+=OnTransportVideoEnded;
        transportPlayer.errorReceived+=OnTransportVideoError;
        transportPlayer.prepareCompleted+=OnTransportVideoPrepared;
        document=FindFirstObjectByType<RubineLocomotionInput>().GetComponent<UIDocument>();
        var root=document.rootVisualElement;
        var torchButton=new Button(ToggleTorch){text="Torche [T]"};
        torchButton.style.position=Position.Absolute;torchButton.style.right=24;torchButton.style.bottom=95;
        torchButton.style.width=130;torchButton.style.height=54;torchButton.style.fontSize=19;
        torchButton.style.color=new Color(1,.9f,.7f);torchButton.style.backgroundColor=new Color(.2f,.1f,.2f);
        if(!GetComponent<NewCharacterHud>())root.Add(torchButton);
        var trunkButton=new Button(TryTrunk){text="Monter / sauter [E]"};
        trunkButton.style.position=Position.Absolute;trunkButton.style.right=24;trunkButton.style.bottom=155;
        trunkButton.style.width=190;trunkButton.style.height=54;trunkButton.style.fontSize=18;
        trunkButton.style.color=new Color(1,.9f,.7f);trunkButton.style.backgroundColor=new Color(.2f,.1f,.2f);
        if(!GetComponent<NewCharacterHud>())root.Add(trunkButton);
        vaultButton=new Button(()=>RequestVault()){text="Franchir [Espace]"};
        vaultButton.style.position=Position.Absolute;vaultButton.style.right=24;vaultButton.style.bottom=384;
        vaultButton.style.width=190;vaultButton.style.height=48;vaultButton.style.fontSize=18;
        vaultButton.style.color=new Color(1,.9f,.7f);vaultButton.style.backgroundColor=new Color(.2f,.1f,.2f);
        vaultButton.style.display=DisplayStyle.None;
        if(!GetComponent<NewCharacterHud>())root.Add(vaultButton);
        feintButton=new Button(()=>RequestFeint()){text="Feinte [Maj]"};
        feintButton.style.position=Position.Absolute;feintButton.style.right=24;feintButton.style.bottom=440;
        feintButton.style.width=190;feintButton.style.height=48;feintButton.style.fontSize=18;
        feintButton.style.color=new Color(1,.9f,.7f);feintButton.style.backgroundColor=new Color(.2f,.1f,.2f);
        if(!GetComponent<NewCharacterHud>())root.Add(feintButton);
        timeButton=new Button(()=>SetNight(!IsNight));
        timeButton.style.position=Position.Absolute;timeButton.style.right=24;timeButton.style.bottom=215;
        timeButton.style.width=190;timeButton.style.height=48;timeButton.style.fontSize=18;
        timeButton.style.color=new Color(1,.9f,.7f);timeButton.style.backgroundColor=new Color(.2f,.1f,.2f);
        if(GetComponent<NewCharacterHud>()){timeButton.style.bottom=StyleKeyword.Auto;timeButton.style.top=155;}
        root.Add(timeButton);SetNight(IsNight);
    }
    private void Update()
    {
        if(Motor.DrivenExternally)return;
        if(vaultButton!=null)
        {
            Bounds nearby=default;
            float distance=float.MaxValue;
            bool near=!Busy && !Motor.Swimming && FindNearestCadaver(out nearby,out distance);
            Vector3 delta=near?nearby.center-transform.position:Vector3.zero;delta.y=0;
            float extent=near && delta.sqrMagnitude>.01f
                ? Mathf.Abs(delta.normalized.x)*nearby.extents.x+Mathf.Abs(delta.normalized.z)*nearby.extents.z:0;
            vaultButton.style.display=near && distance<=extent+1.05f ? DisplayStyle.Flex:DisplayStyle.None;
        }
        if(Input.GetKeyDown(KeyCode.T))ToggleTorch();
        if(Input.GetKeyDown(KeyCode.E))TryTrunk();
        if(Input.GetKeyDown(KeyCode.Space))RequestVault();
        if(Input.GetKeyDown(KeyCode.LeftShift) || Input.GetKeyDown(KeyCode.RightShift))RequestFeint();
        if(Input.GetKeyDown(KeyCode.N) && !Busy)SetNight(!IsNight);
        if(!Busy && VaultQueued && TryVault())queuedVaultUntil=0;
        if(!Busy && !(GetComponent<NewBoostGameplay>()?.PelerineShown ?? false) &&
            Time.time>=impactCooldownUntil && Motor.Speed>Motor.WalkSpeed+.65f
            && Time.frameCount-Motor.LastCadaverHitFrame<=1)
            BeginImpact();
        if(!Busy)return;
        if(ActionName=="Transition vidéo")
        {
            elapsed+=Time.deltaTime;
            if(activeTransportVideo==null && elapsed>=2f)ContinueAfterTransportVideo();
            return;
        }
        elapsed+=Time.deltaTime;
        if(ActionName=="Feinte")
        {
            float t=Mathf.Clamp01(elapsed/feintDuration);
            Motor.InteractionTime=Mathf.Min(Feint.length,t*Feint.length);
            float distance=2f*Mathf.SmoothStep(0,1,t);
            float height=.28f*Mathf.Sin(Mathf.PI*t);
            var destination=feintStart+feintDirection*distance+Vector3.up*height;
            GetComponent<CharacterController>().Move(destination-transform.position);
            if(t>=1f)End();
            return;
        }
        Motor.InteractionTime=ActionName=="Debout" ? Mathf.Repeat(elapsed,Mathf.Max(.01f,Motor.InteractionClip.length)) : Mathf.Min(elapsed,Motor.InteractionClip.length);
        if(ActionName=="Franchissement")
        {
            float t=Mathf.Clamp01(elapsed/Mathf.Max(.01f,Motor.InteractionClip.length));
            float travel=Mathf.Clamp01((t-.10f)/.80f);
            transform.position=Vector3.Lerp(actionStart,vaultEnd,Mathf.SmoothStep(0,1,travel))
                +Vector3.up*(vaultHeight*Mathf.Sin(Mathf.PI*travel));
            if(t>=1)
            {
                End();
            }
            return;
        }
        if(ActionName=="Roulade" || ActionName=="Relevée")
        {
            float start=ActionName=="Relevée"?1.75f:rollStartTime;
            float t=Mathf.InverseLerp(start,Motor.InteractionClip.length,elapsed);
            float distance=ActionName=="Roulade"?LandingRollDistance:.32f;
            transform.position=rollStart+rollForward*(distance*Mathf.SmoothStep(0,1,t))
                +Vector3.up*rollGroundOffset;
            KeepBodyOnGround();
            if(elapsed>=Motor.InteractionClip.length)End();
            return;
        }
        if(ActionName=="Choc")
        {
            float t=Mathf.Clamp01(elapsed/Mathf.Max(.01f,Motor.InteractionClip.length));
            transform.position=Vector3.Lerp(actionStart,actionStart-transform.forward*.22f,Mathf.SmoothStep(0,1,t))
                +Vector3.up*rollGroundOffset;
            if(elapsed>=Motor.InteractionClip.length)
            {
                if(Roll!=null)
                {
                    Begin("Relevée",Roll);elapsed=1.75f;Motor.InteractionTime=elapsed;
                    rollStart=transform.position;rollForward=transform.forward;rollGroundOffset=0;
                }
                else End();
            }
            return;
        }
        if((ActionName=="Montée" || ActionName=="Saut" || ActionName=="Sortie") && Trunk)
        {
            float t=Mathf.Clamp01(elapsed/Motor.InteractionClip.length);
            float eased=t*t*(3-2*t);
            var rim=Trunk.position-transform.forward*.36f+Vector3.up*1.3f;
            if(ActionName=="Montée")transform.position=Vector3.Lerp(actionStart,rim,eased);
            else if(ActionName=="Saut")transform.position=Vector3.Lerp(actionStart,Trunk.position+Vector3.up*.12f,eased)+Vector3.up*(.24f*Mathf.Sin(Mathf.PI*t));
            else if(ExitTrunk)
            {
                var mouth=ExitTrunk.position+Vector3.up*1.52f;
                transform.position=t<.45f
                    ? Vector3.Lerp(actionStart,mouth,Mathf.SmoothStep(0,1,t/.45f))
                    : Vector3.Lerp(mouth,ExitTrunk.position+transform.forward*1.35f,Mathf.SmoothStep(0,1,(t-.45f)/.55f))
                        +Vector3.up*(.22f*Mathf.Sin(Mathf.PI*(t-.45f)/.55f));
            }
        }
        if(ActionName=="Debout" && elapsed>=StandingDuration){Begin("Saut",Jump);return;}
        if(workDuration>0 && elapsed>=workDuration){End();return;}
        if(elapsed<Motor.InteractionClip.length)return;
        if(ActionName=="Montée")Begin("Debout",Motor.Idle);
        else if(ActionName=="Saut")BeginTransportVideo();
        else End();
    }
    private void LateUpdate()
    {
        if(Motor.DrivenExternally)return;
        if(ActionName=="Roulade" || ActionName=="Relevée" || ActionName=="Choc")KeepBodyOnGround();
        if(Motor.Swimming && TorchOn)
        {
            TorchOn=false;
            if(Torch)Torch.SetActive(false);
            if(TorchLight)TorchLight.enabled=false;
        }
        torchAmount=Mathf.MoveTowards(torchAmount,TorchOn && !Busy && !Motor.Swimming?1:0,Time.deltaTime*2);
        if(torchAmount<=0)return;
        // Raise with the whole arm; the hand remains aligned with the forearm.
        var upperDirection=(lower.position-upper.position).normalized;
        var beforeHand=hand.position;
        var upperGoal=(-transform.right*.95f+Vector3.up*.25f+transform.forward*.3f).normalized;
        upper.rotation=Quaternion.Slerp(Quaternion.identity,Quaternion.FromToRotation(upperDirection,upperGoal),torchAmount)*upper.rotation;
        var forearmDirection=(hand.position-lower.position).normalized;
        var forearmGoal=(-transform.right*.72f+Vector3.up*.65f+transform.forward*.25f).normalized;
        lower.rotation=Quaternion.Slerp(Quaternion.identity,Quaternion.FromToRotation(forearmDirection,forearmGoal),torchAmount)*lower.rotation;
        if(Mathf.Abs(ForearmRollDegrees)>.01f)
        {
            float eased=torchAmount*torchAmount*(3-2*torchAmount);
            lower.rotation=Quaternion.AngleAxis(ForearmRollDegrees*eased,(hand.position-lower.position).normalized)*lower.rotation;
        }
        if(torchAmount>.95f && !loggedTorchPose)
        {Debug.Log("NEW_RUBINE_TORCH_POSE shoulder="+upper.position+" elbow="+lower.position+" handBefore="+beforeHand+" handAfter="+hand.position+" palm="+hand.TransformPoint(gripInHand));loggedTorchPose=true;}
        for(int i=0;i<fingers.Length;i++)
        {
            float curl=i<3?(i==0?24:38):(i%3==0?35:i%3==1?52:44);
            float angle=curl*GripCurlScale*torchAmount;
            fingers[i].localRotation=initial[i]*Quaternion.Euler(0,0,angle);
        }
        if(Torch)
        {
            Torch.transform.rotation=Quaternion.identity;
            // Center the handle between the opposing thumb and index joints.
            // The wrist pivot and the visible grip differ on this supplied rig.
            var gripTarget=(fingers[2].position+fingers[4].position)*.5f
                -transform.right*.02f+transform.forward*.025f;
            Torch.transform.position=gripTarget;
            var renderers=Torch.GetComponentsInChildren<Renderer>();
            if(renderers.Length>0)
            {
                var bounds=renderers[0].bounds;
                foreach(var renderer in renderers)bounds.Encapsulate(renderer.bounds);
                var grip=new Vector3(bounds.center.x,bounds.min.y+.14f,bounds.center.z);
                var correction=gripTarget-grip;
                Torch.transform.position+=correction;
                if(TorchLight)TorchLight.transform.position=new Vector3(bounds.center.x,bounds.max.y-.08f,bounds.center.z)+correction;
            }
        }
    }
    public void ToggleTorch()
    {
        if(Busy || Motor.Swimming)return;
        TorchOn=!TorchOn;
        if(Torch)Torch.SetActive(TorchOn);
        if(TorchLight)TorchLight.enabled=TorchOn;
    }
    public void SetNight(bool value)
    {
        IsNight=value;
        NightChanged?.Invoke(value);
        if(timeButton!=null)timeButton.text=IsNight ? "Mode : Nuit [N]" : "Mode : Jour [N]";
    }
    public void TryTrunk()
    {
        if(Busy || Climb==null || Jump==null || Trunk==null || ExitTrunk==null)return;
        var p=transform.position;var t=Trunk.position;p.y=0;t.y=0;
        if(Vector3.Distance(p,t)>2.2f)return;
        transform.rotation=Quaternion.LookRotation((t-p).normalized);
        Begin("Montée",Climb);
    }
    private bool FindNearestCadaver(out Bounds bounds,out float distance)
    {
        bounds=default;distance=float.MaxValue;
        if(Cadavers==null)return false;
        foreach(var cadaver in Cadavers)
        {
            if(cadaver==null)continue;
            var renderers=cadaver.GetComponentsInChildren<Renderer>();
            if(renderers.Length==0)continue;
            var candidate=renderers[0].bounds;
            foreach(var renderer in renderers)candidate.Encapsulate(renderer.bounds);
            Vector3 delta=candidate.center-transform.position;delta.y=0;
            if(delta.magnitude<distance){distance=delta.magnitude;bounds=candidate;}
        }
        return distance<float.MaxValue;
    }
    public bool RequestVault()
    {
        if(TryVault())return true;
        if(Busy || Motor.Swimming || Vault==null)return false;
        Bounds bounds;float distance;
        if(!FindNearestCadaver(out bounds,out distance) || distance>3f)return false;
        Vector3 toward=bounds.center-transform.position;toward.y=0;
        if(toward.sqrMagnitude<.01f || Vector3.Dot(transform.forward,toward.normalized)<.2f)return false;
        queuedVaultUntil=Time.time+.9f;
        Debug.Log("RUBINE_VAULT_QUEUED distance="+distance);
        return true;
    }
    public bool RequestFeint()
    {
        if(Busy || Motor.Swimming || Motor.IsDead || Feint==null || Time.time<feintCooldownUntil)return false;
        Vector2 input=Motor.AnalogInput;
        if(Input.GetKey(KeyCode.W)||Input.GetKey(KeyCode.Z)||Input.GetKey(KeyCode.UpArrow))input.y+=1;
        if(Input.GetKey(KeyCode.S)||Input.GetKey(KeyCode.DownArrow))input.y-=1;
        if(Input.GetKey(KeyCode.A)||Input.GetKey(KeyCode.Q)||Input.GetKey(KeyCode.LeftArrow))input.x-=1;
        if(Input.GetKey(KeyCode.D)||Input.GetKey(KeyCode.RightArrow))input.x+=1;
        var forward=Motor.ViewCamera?Motor.ViewCamera.transform.forward:transform.forward;
        forward.y=0;forward.Normalize();
        var right=Vector3.Cross(Vector3.up,forward);
        var direction=forward*input.y+right*input.x;
        if(direction.sqrMagnitude<.04f)direction=transform.forward;
        direction.y=0;feintDirection=direction.normalized;
        transform.rotation=Quaternion.LookRotation(feintDirection);
        feintStart=transform.position;
        feintDuration=Mathf.Clamp(Feint.length*.62f,.65f,1.25f);
        feintCooldownUntil=Time.time+feintDuration+.45f;
        speedBeforeFeint=Motor.Speed;
        Begin("Feinte",Feint);
        return true;
    }
    public bool TryVault()
    {
        if(Busy || Motor.Swimming || Vault==null || Cadavers==null)return false;
        Bounds bounds;float best;
        if(!FindNearestCadaver(out bounds,out best))return false;
        Vector3 toward=bounds.center-transform.position;toward.y=0;
        float distance=toward.magnitude;
        if(distance<.2f || distance>1.8f)return false;
        Vector3 direction=toward/distance;
        float extent=Mathf.Abs(direction.x)*bounds.extents.x+Mathf.Abs(direction.z)*bounds.extents.z;
        if(distance>extent+1.05f)return false;
        vaultEnd=bounds.center+direction*(extent+.65f);
        vaultEnd.y=transform.position.y;
        vaultHeight=Mathf.Max(.72f,bounds.max.y-transform.position.y+.24f);
        queuedVaultUntil=0;
        transform.rotation=Quaternion.LookRotation(direction);
        speedBeforeVault=Motor.Speed;
        vaultController=GetComponent<CharacterController>();
        if(vaultController!=null)vaultController.enabled=false;
        rollGroundOffset=0;
        Begin("Franchissement",Vault);
        Debug.Log("RUBINE_VAULT_START height="+vaultHeight+" distance="+Vector3.Distance(actionStart,vaultEnd));
        return true;
    }
    private void BeginImpact()
    {
        if(Impact==null || Motor.LastCadaverHit==null)return;
        queuedVaultUntil=0;
        impactCooldownUntil=Time.time+Impact.length+2f;
        vaultController=GetComponent<CharacterController>();
        if(vaultController!=null)vaultController.enabled=false;
        rollGroundOffset=0;
        Begin("Choc",Impact);
        // The supplied clip spends its first seconds upright before its actual fall.
        elapsed=Mathf.Min(3.5f,Impact.length*.6f);
        Motor.InteractionTime=elapsed;
        Debug.Log("RUBINE_CADAVER_IMPACT name="+Motor.LastCadaverHit.DeadRubineName+" speed="+Motor.Speed);
    }
    private void KeepBodyOnGround()
    {
        var wardrobe=GetComponent<NewRubineWardrobe>();
        var activeBody=wardrobe!=null?wardrobe.ActiveBody:bodyRenderer;
        if(activeBody==null)return;
        float required=.012f-activeBody.bounds.min.y;
        foreach(var bone in ContactBones)
        {
            var joint=Skin.GetBoneTransform(bone);
            if(joint==null)continue;
            float clearance=bone==HumanBodyBones.Head ? .12f :
                (bone==HumanBodyBones.LeftFoot || bone==HumanBodyBones.RightFoot ? .05f : .07f);
            required=Mathf.Max(required,clearance-joint.position.y);
        }
        float correction=Mathf.Clamp(required,-.15f,.55f);
        rollGroundOffset+=correction;
        transform.position+=Vector3.up*correction;
    }
    // Connect repair, lantern and trap systems here when their daytime tasks are rebuilt.
    public bool BeginDayWork(string kind,float duration=3f)
    {
        if(Busy || Dig==null || (kind!="lanterne" && kind!="piège" && kind!="réparation" && kind!="examiner"))return false;
        Begin(kind,Dig);workDuration=Mathf.Max(.25f,duration);return true;
    }
    private void Begin(string name,AnimationClip clip)
    {
        ActionName=name;elapsed=0;workDuration=0;actionStart=transform.position;
        Motor.SetInteractionAnimation(clip);Motor.InteractionTime=0;Motor.InteractionLocked=true;
    }
    private void End()
    {
        string completed=ActionName;
        if(vaultController!=null)
        {
            var p=transform.position;p.y=0;transform.position=p;
            vaultController.enabled=true;vaultController=null;rollGroundOffset=0;
        }
        ActionName="";workDuration=0;Motor.ReleaseInteractionAnimation();Motor.InteractionTime=0;
        if(completed=="Franchissement" && speedBeforeVault>Motor.WalkSpeed+.3f)
            Motor.RestoreMomentum(transform.forward,speedBeforeVault);
        if(completed=="Feinte" && speedBeforeFeint>Motor.WalkSpeed+.3f)
            Motor.RestoreMomentum(feintDirection,speedBeforeFeint);
        if(completed=="Roulade" && speedBeforeVault>Motor.WalkSpeed+.3f)
            Motor.RestoreMomentum(rollForward,speedBeforeVault);
        if(completed=="examiner")DayWorkCompleted?.Invoke(completed);
    }
    private void BeginTransportVideo()
    {
        ActionName="Transition vidéo";elapsed=0;
        activeTransportVideo=SelectedTransportVideo;
        characterRenderers=Skin.GetComponentsInChildren<Renderer>(true);
        rendererVisibility=Array.ConvertAll(characterRenderers,r=>r.enabled);
        foreach(var renderer in characterRenderers)renderer.enabled=false;
        if(TorchLight)TorchLight.enabled=false;
        controlsBeforeVideo=document.rootVisualElement.style.display.value;
        document.rootVisualElement.style.display=DisplayStyle.None;
        if(activeTransportVideo==null){Debug.LogWarning("RUBINE_TRANSPORT_VIDEO_MISSING mode="+(IsNight?"nuit":"jour"));return;}
        transportPlayer.clip=activeTransportVideo;
        Debug.Log("RUBINE_TRANSPORT_VIDEO_START mode="+(IsNight?"nuit":"jour")+" clip="+activeTransportVideo.name);
        transportPlayer.Prepare();
    }
    private void OnTransportVideoPrepared(VideoPlayer player)
    {
        if(ActionName=="Transition vidéo" && player.clip==activeTransportVideo)player.Play();
    }
    private void OnTransportVideoEnded(VideoPlayer player)
    {
        Debug.Log("RUBINE_TRANSPORT_VIDEO_ENDED clip="+player.clip.name);
        ContinueAfterTransportVideo();
    }
    private void OnTransportVideoError(VideoPlayer player,string message)
    {
        Debug.LogError("RUBINE_TRANSPORT_VIDEO_ERROR "+message);
        ContinueAfterTransportVideo();
    }
    public void ContinueAfterTransportVideo()
    {
        if(ActionName!="Transition vidéo" || ExitTrunk==null)return;
        transportPlayer.Stop();
        activeTransportVideo=null;
        for(int i=0;i<characterRenderers.Length;i++)characterRenderers[i].enabled=rendererVisibility[i];
        if(TorchLight)TorchLight.enabled=TorchOn;
        document.rootVisualElement.style.display=controlsBeforeVideo;
        transform.position=ExitTrunk.position+Vector3.up*.12f;
        transform.rotation=ExitTrunk.rotation;
        Begin("Sortie",Jump);
    }
    private void OnDestroy()
    {
        if(!transportPlayer)return;
        transportPlayer.loopPointReached-=OnTransportVideoEnded;
        transportPlayer.errorReceived-=OnTransportVideoError;
        transportPlayer.prepareCompleted-=OnTransportVideoPrepared;
    }
}
