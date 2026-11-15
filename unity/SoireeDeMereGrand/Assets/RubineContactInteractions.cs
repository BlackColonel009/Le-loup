using System;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;
using UnityEngine.Playables;
using UnityEngine.Animations;
using System.Linq;

[DefaultExecutionOrder(100)]
public sealed class RubineContactInteractions : MonoBehaviour
{
    [Serializable] public class Frame { public int frame;public string chapter,phase;public float[] root; }
    [Serializable] public class Timeline { public Frame[] frames; }
    public RubineLocomotionMotor Motor;
    public AnimationClip LanternClip,DoorClip,TeleportClip,HideLogClip,GrassClip;
    public TextAsset MotionData;
    public GameObject Torch;
    public Light TorchLight;
    public SkinnedMeshRenderer ContactBody;
    public Animator ContactRig;
    public Renderer[] NativeRenderers,ContactRenderers;
    private PlayableGraph contactGraph;
    private AnimationClipPlayable contactPlayable;
    private AnimationClip activeClip;
    private Transform contactLeftHand,contactLeftFoot,contactRightFoot;
    private Vector3 contactOrigin;
    private Vector3 gripInBone;
    private Vector3 torchGripLocal;
    private Quaternion torchInHand;
    private Transform torchAnchor,torchUp,torchForward;
    public Transform DoorPivot,DoorHandle,HideOrigin,GrassOrigin,TeleportOrigin,TeleportDestination;
    public bool DrivenExternally;
    public string State { get; private set; }="Libre";
    public bool Hidden { get; private set; }
    public bool TorchOn { get; private set; }
    public bool DoorOpen { get; private set; }
    public bool VisibleToOpponent => !Hidden && !InTransitScene;
    public int CompletedTrips { get; private set; }
    public bool InTransitScene => gameObject.scene.name=="Rubine_Transit";
    public bool Busy => State!="Libre";
    private Timeline timeline;
    private float elapsed,torchElapsed;
    private Vector3 origin,previousPosition;
    private Quaternion rotation;
    private bool leaving;
    private Scene mapScene,transitScene;
    private Vector3 skinOrigin;
    private GameObject transitRoot;
    private const float Fps=24;
    private bool[] hiddenNative,hiddenContact;
    private void OnEnable(){Camera.onPreCull+=BeforeCamera;Camera.onPostRender+=AfterCamera;}
    private void BeforeCamera(Camera camera)
    {
        if(!Hidden || camera==Motor.ViewCamera || NativeRenderers==null)return;
        hiddenNative=NativeRenderers.Select(r=>r.enabled).ToArray();hiddenContact=ContactRenderers.Select(r=>r.enabled).ToArray();
        foreach(var r in NativeRenderers)r.enabled=false;foreach(var r in ContactRenderers)r.enabled=false;
    }
    private void AfterCamera(Camera camera)
    {
        if(hiddenNative==null)return;
        for(int i=0;i<NativeRenderers.Length;i++)NativeRenderers[i].enabled=hiddenNative[i];
        for(int i=0;i<ContactRenderers.Length;i++)ContactRenderers[i].enabled=hiddenContact[i];hiddenNative=hiddenContact=null;
    }
    private void Start()
    {
        timeline=JsonUtility.FromJson<Timeline>(MotionData.text);mapScene=gameObject.scene;skinOrigin=Motor.Skin.transform.localPosition;
        contactOrigin=ContactRig.transform.localPosition;
        var bones=ContactRig.GetComponentsInChildren<Transform>();contactLeftHand=bones.First(b=>b.name.EndsWith("LeftHand"));contactLeftFoot=bones.First(b=>b.name.EndsWith("LeftFoot"));contactRightFoot=bones.First(b=>b.name.EndsWith("RightFoot"));
        torchAnchor=bones.FirstOrDefault(b=>b.name=="TorchGripAnchor");torchUp=bones.FirstOrDefault(b=>b.name=="TorchGripUp");torchForward=bones.FirstOrDefault(b=>b.name=="TorchGripForward");
        int handBone=Array.IndexOf(ContactBody.bones,contactLeftHand);
        var weights=ContactBody.sharedMesh.boneWeights;
        var gripIndices=Enumerable.Range(0,weights.Length).Where(i=>
            (weights[i].boneIndex0==handBone && weights[i].weight0>.3f)||(weights[i].boneIndex1==handBone && weights[i].weight1>.3f)||
            (weights[i].boneIndex2==handBone && weights[i].weight2>.3f)||(weights[i].boneIndex3==handBone && weights[i].weight3>.3f)).ToArray();
        var vertices=ContactBody.sharedMesh.vertices;var delta=new Vector3[vertices.Length];
        int gripShape=Enumerable.Range(0,ContactBody.sharedMesh.blendShapeCount).FirstOrDefault(i=>ContactBody.sharedMesh.GetBlendShapeName(i).EndsWith("Prise_Left"));
        if(ContactBody.sharedMesh.blendShapeCount>0)ContactBody.sharedMesh.GetBlendShapeFrameVertices(gripShape,0,delta,new Vector3[vertices.Length],new Vector3[vertices.Length]);
        int thumbShape=ContactBody.sharedMesh.GetBlendShapeIndex("Opposition_Pouce_Left");
        if(thumbShape>=0){var thumbDelta=new Vector3[vertices.Length];ContactBody.sharedMesh.GetBlendShapeFrameVertices(thumbShape,0,thumbDelta,new Vector3[vertices.Length],new Vector3[vertices.Length]);for(int i=0;i<delta.Length;i++)delta[i]+=thumbDelta[i];}
        if(handBone>=0 && gripIndices.Length>0){var bind=ContactBody.sharedMesh.bindposes[handBone];foreach(int i in gripIndices)gripInBone+=bind.MultiplyPoint3x4(vertices[i]+delta[i]);gripInBone/=gripIndices.Length;}
        var localBounds=new Bounds();bool firstCorner=true;
        foreach(var renderer in Torch.GetComponentsInChildren<Renderer>())
        {
            var b=renderer.bounds;
            for(int corner=0;corner<8;corner++)
            {
                var p=Torch.transform.InverseTransformPoint(b.center+Vector3.Scale(b.extents,new Vector3((corner&1)==0?-1:1,(corner&2)==0?-1:1,(corner&4)==0?-1:1)));
                if(firstCorner){localBounds=new Bounds(p,Vector3.zero);firstCorner=false;}else localBounds.Encapsulate(p);
            }
        }
        torchGripLocal=new Vector3(localBounds.center.x,localBounds.min.y+.17f,localBounds.center.z);
        PlayVisual(LanternClip,.95f);
        var forearm=bones.First(b=>b.name.EndsWith("LeftForeArm"));var forearmDirection=(contactLeftHand.position-forearm.position).normalized;
        var gripUp=new[]{contactLeftHand.right,contactLeftHand.up,contactLeftHand.forward}.OrderByDescending(a=>Mathf.Abs(Vector3.Dot(a,Vector3.up))).First();
        if(Vector3.Dot(gripUp,Vector3.up)<0)gripUp=-gripUp;
        var referenceRotation=gripUp.sqrMagnitude>.5f?Quaternion.LookRotation(forearmDirection,gripUp):transform.rotation;
        torchInHand=Quaternion.Inverse(contactLeftHand.rotation)*referenceRotation;PlayVisual(LanternClip,0);
        foreach(var r in ContactRenderers)r.enabled=false;
        Torch.SetActive(false);TorchLight.enabled=false;
        var doc=FindFirstObjectByType<UIDocument>();
        if(doc!=null){var box=new VisualElement();box.style.position=UnityEngine.UIElements.Position.Absolute;box.style.right=24;box.style.top=90;
            var t=new Button(ToggleTorch){text="Lever / éteindre la lumière [T]"};t.style.height=48;box.Add(t);
            var e=new Button(Interact){text="Interagir / sortir [E]"};e.style.height=48;box.Add(e);doc.rootVisualElement.Add(box);}
    }
    public void ToggleTorch()
    {
        if(Busy || Hidden || Motor.IsDead)return;
        TorchOn=!TorchOn;Torch.SetActive(TorchOn);TorchLight.enabled=TorchOn;torchElapsed=0;
    }
    public void Interact()
    {
        if(Motor.IsDead)return;
        if(Hidden){leaving=true;Hidden=false;elapsed=0;return;}
        if(Busy)return;
        if(Vector3.Distance(transform.position,HideOrigin.position)<1.5f)Begin("HideLog",HideLogClip,HideOrigin.position);
        else if(Vector3.Distance(transform.position,GrassOrigin.position)<1.5f)Begin("Grass",GrassClip,GrassOrigin.position);
        else if(Vector3.Distance(transform.position,TeleportOrigin.position)<1.5f)BeginTeleport();
        else if(Vector3.Distance(transform.position,DoorHandle.position)<1.7f)Begin("Door",DoorClip,transform.position);
    }
    private void Begin(string state,AnimationClip clip,Vector3 position)
    {
        State=state;elapsed=0;origin=position;previousPosition=transform.position;rotation=transform.rotation;leaving=false;
        TorchOn=false;Torch.SetActive(false);TorchLight.enabled=false;Motor.LanternWeight=0;
        Motor.SetInteractionAnimation(clip);Motor.InteractionLocked=true;Motor.InteractionTime=0;
    }
    private void PlayVisual(AnimationClip clip,float time)
    {
        if(activeClip!=clip)
        {
            if(contactGraph.IsValid())contactGraph.Destroy();
            contactGraph=PlayableGraph.Create("Rubine · poses Blender exactes");contactGraph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
            contactPlayable=AnimationClipPlayable.Create(contactGraph,clip);contactPlayable.SetSpeed(0);
            var output=AnimationPlayableOutput.Create(contactGraph,"Contact",ContactRig);output.SetSourcePlayable(contactPlayable);contactGraph.Play();activeClip=clip;
        }
        contactPlayable.SetTime(Mathf.Clamp(time,0,clip.length));contactGraph.Evaluate(0);
    }
    public bool BeginTeleport()
    {
        if(Busy || Motor.IsDead || Vector3.Distance(transform.position,TeleportOrigin.position)>1.5f)return false;
        Vector3 landing=TeleportDestination.position+Vector3.forward*1.6f;
        if(Physics.CheckCapsule(landing+Vector3.up*.26f,landing+Vector3.up*1.25f,.22f,~0,QueryTriggerInteraction.Ignore))return false;
        Begin("Teleport",TeleportClip,TeleportOrigin.position);return true;
    }
    private Vector3 Path(float frame)
    {
        int index=Mathf.Clamp(Mathf.FloorToInt(frame)-1,0,timeline.frames.Length-1);
        var a=timeline.frames[index].root;var b=timeline.frames[Mathf.Min(index+1,timeline.frames.Length-1)].root;
        return Vector3.Lerp(new Vector3(a[0],a[2],-a[1]),new Vector3(b[0],b[2],-b[1]),frame-Mathf.Floor(frame));
    }
    private void Position(Vector3 p){var cc=GetComponent<CharacterController>();cc.enabled=false;transform.position=p;cc.enabled=true;}
    private void CreateTransit()
    {
        if(transitScene.IsValid())return;
        transitScene=SceneManager.CreateScene("Rubine_Transit");transitRoot=new GameObject("Glissade séparée · support neuf");
        SceneManager.MoveGameObjectToScene(transitRoot,transitScene);
        var ramp=GameObject.CreatePrimitive(PrimitiveType.Cube);ramp.transform.SetParent(transitRoot.transform,false);
        ramp.transform.position=new Vector3(0,-999.2f,0);ramp.transform.localScale=new Vector3(2.3f,.1f,5);ramp.transform.rotation=Quaternion.Euler(-15,0,0);
    }
    private void Update(){if(DrivenExternally)return;if(Input.GetKeyDown(KeyCode.T))ToggleTorch();if(Input.GetKeyDown(KeyCode.E))Interact();Tick(Time.deltaTime);}
    public void Tick(float dt)
    {
        if(timeline==null)return;
        torchElapsed+=dt;
        Motor.LanternWeight=TorchOn?1:0;Motor.LanternTime=Mathf.Min(torchElapsed,45/Fps);
        if(TorchOn)TorchLight.intensity=2.7f+.22f*Mathf.Sin(torchElapsed*21.6f)+.1f*Mathf.Sin(torchElapsed*40.8f);
        if(!Busy)return;
        if(Hidden)return;
        elapsed+=dt;
        if(State=="Door")
        {
            float t=Mathf.Clamp01(elapsed/DoorClip.length);Motor.InteractionTime=Mathf.Min(elapsed,DoorClip.length);
            DoorPivot.localRotation=Quaternion.Euler(0,90+(DoorOpen?90:0)+(DoorOpen?-90:90)*Mathf.SmoothStep(0,1,Mathf.InverseLerp(.2f,.85f,t)),0);
            if(t>=1){DoorOpen=!DoorOpen;Finish();}
            return;
        }
        if(State=="Teleport")
        {
            float localTime=Mathf.Clamp(elapsed*Fps,0,191);int local=Mathf.FloorToInt(localTime);float frame=145+localTime;
            Motor.InteractionTime=Mathf.Min(elapsed,TeleportClip.length);
            Vector3 target;
            if(local>=114 && local<156)
            {
                CreateTransit();if(gameObject.scene!=transitScene)SceneManager.MoveGameObjectToScene(gameObject,transitScene);
                target=Path(frame)-Vector3.right*10+Vector3.down*1000;
            }
            else
            {
                if(gameObject.scene!=mapScene)SceneManager.MoveGameObjectToScene(gameObject,mapScene);
                target=local>=156 ? TeleportDestination.position+Path(frame)-Vector3.right*7 : origin+Path(frame);
            }
            Position(Vector3.Lerp(previousPosition,target,Mathf.Clamp01(elapsed/.2f)));
            transform.rotation=Quaternion.identity;
            if(elapsed>=8){CompletedTrips++;Finish();}
            return;
        }
        int first=State=="HideLog"?337:409;
        float duration=3;float progress=Mathf.Clamp01(elapsed/duration);float phase=leaving?1-progress:progress;
        Motor.InteractionTime=phase*(State=="HideLog"?HideLogClip.length:GrassClip.length);
        Position(origin+Path(first+phase*71));
        if(progress>=1){if(leaving)Finish();else Hidden=true;}
    }
    private void Finish(){State="Libre";Hidden=false;Motor.InteractionLocked=false;elapsed=0;}
    private void LateUpdate()
    {
        bool visual=Busy || TorchOn;
        foreach(var r in NativeRenderers)if(visual)r.enabled=false;
        var mood=Motor.Skin.GetComponent<RubineMoodController>();
        if(!visual){foreach(var r in ContactRenderers)r.enabled=false;NativeRenderers.First(r=>r.name=="Mood_body").enabled=true;if(mood!=null)mood.Apply(mood.Current);return;}
        float visualTime=Motor.InteractionTime;
        AnimationClip clip=State=="Door"?DoorClip:State=="Teleport"?TeleportClip:State=="HideLog"?HideLogClip:State=="Grass"?GrassClip:LanternClip;
        if(TorchOn)visualTime=torchElapsed<1?torchElapsed:Motor.Speed>.1f?1+(torchElapsed-1)%(LanternClip.length-1):.95f;
        PlayVisual(clip,visualTime);
        foreach(var r in ContactRenderers)r.enabled=r.name=="ContactBody" || r.name=="Mood_neutral";
        ContactRig.transform.localPosition=contactOrigin;
        if(State!="Teleport")
        {
            float groundOffset=transform.position.y+.132f-Mathf.Min(contactLeftFoot.position.y,contactRightFoot.position.y);
            ContactRig.transform.position+=Vector3.up*groundOffset;
        }
        if(ContactBody!=null){int l=ContactBody.sharedMesh.GetBlendShapeIndex("Prise_Left");int r=ContactBody.sharedMesh.GetBlendShapeIndex("Prise_Right");
            if(l>=0)ContactBody.SetBlendShapeWeight(l,TorchOn?100*Mathf.SmoothStep(0,1,Mathf.InverseLerp(3f/24,19f/24,torchElapsed)):0);
            int thumb=ContactBody.sharedMesh.GetBlendShapeIndex("Opposition_Pouce_Left");
            if(thumb>=0)ContactBody.SetBlendShapeWeight(thumb,TorchOn?100*Mathf.SmoothStep(0,1,Mathf.InverseLerp(7f/24,21f/24,torchElapsed)):0);
            if(r>=0)ContactBody.SetBlendShapeWeight(r,State=="Door"?100:0);}
        if(!TorchOn)return;
        Torch.transform.rotation=torchAnchor!=null?Quaternion.LookRotation(torchForward.position-torchAnchor.position,torchUp.position-torchAnchor.position):contactLeftHand.rotation*torchInHand;
        Vector3 grip=torchAnchor!=null?torchAnchor.position:contactLeftHand.TransformPoint(gripInBone);
        Torch.transform.position+=grip-Torch.transform.TransformPoint(torchGripLocal);
    }
    public float VisualFootHeight=>Mathf.Min(contactLeftFoot.position.y,contactRightFoot.position.y);
    private void OnDisable(){Camera.onPreCull-=BeforeCamera;Camera.onPostRender-=AfterCamera;if(Motor!=null)Motor.InteractionLocked=false;if(contactGraph.IsValid())contactGraph.Destroy();}
}
