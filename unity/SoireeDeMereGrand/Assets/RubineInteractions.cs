using UnityEngine;
using UnityEngine.UIElements;

[DefaultExecutionOrder(100)]
public sealed class RubineInteractions : MonoBehaviour
{
    public RubineLocomotionMotor Motor;
    public GameObject Torch;
    public Light TorchLight;
    public Transform DoorPivot,DoorCenter,HideEntry,HideInside,HideExit,SlideEntry,SlideExit;
    public Collider DoorCollider;
    public AnimationClip DoorClip;
    public UIDocument Controls;
    public bool DrivenExternally;
    public bool Hidden { get; private set; }
    public bool Sliding { get; private set; }
    public bool DoorOpen { get; private set; }
    public bool TorchOn { get; private set; }
    public bool Busy => Hidden || Sliding || doorBusy;
    public string Status { get; private set; }="Prête";
    public int SlidesCompleted { get; private set; }
    private bool doorBusy,doorTarget;
    private float elapsed,hiddenElapsed,cooldown,doorAngle;
    private Vector3 start,finish;
    private Renderer[] renderers;
    private bool[] visibility;
    private Label hint;
    const float SlideDuration=1.1f;
    void Start()
    {
        renderers=Motor.Skin.GetComponentsInChildren<Renderer>(true);
        if(Controls!=null)
        {
            var root=Controls.rootVisualElement;
            var panel=new VisualElement();panel.style.position=Position.Absolute;panel.style.right=24;panel.style.top=100;panel.style.width=230;
            panel.style.backgroundColor=new Color(.1f,.08f,.12f,.9f);panel.style.paddingTop=10;panel.style.paddingBottom=10;
            hint=new Label();hint.style.whiteSpace=WhiteSpace.Normal;hint.style.color=Color.white;panel.Add(hint);
            Button Add(string text,System.Action action){var b=new Button(action){text=text};b.style.height=44;panel.Add(b);return b;}
            Add("Torche [T]",ToggleTorch);Add("Porte / cachette / tronc [E]",Interact);root.Add(panel);
        }
        SetTorch(false);
    }
    void Update(){if(!DrivenExternally){if(Input.GetKeyDown(KeyCode.T))ToggleTorch();if(Input.GetKeyDown(KeyCode.E))Interact();Tick(Time.deltaTime);}}
    public void ToggleTorch(){if(!Busy && !Motor.IsDead)SetTorch(!TorchOn);}
    private void SetTorch(bool value){TorchOn=value;if(Torch!=null)Torch.SetActive(value);if(TorchLight!=null)TorchLight.enabled=value;}
    float Distance(Transform t)=>Vector3.Distance(transform.position,t.position);
    public void Interact()
    {
        if(Motor.IsDead || Sliding || doorBusy)return;
        if(Hidden){LeaveHideout();return;}
        if(Distance(HideEntry)<1.5f && cooldown<=0){EnterHideout();return;}
        if(Distance(SlideEntry)<1.5f){BeginSlide();return;}
        if(Distance(SlideExit)<1.5f){BeginSlide(true);return;}
        if(Distance(DoorCenter)<2.4f)UseDoor();
    }
    public bool UseDoor()
    {
        if(Busy || Motor.IsDead || Distance(DoorCenter)>2.4f)return false;
        // Keep an occupied doorway open instead of closing through the character.
        if(DoorOpen && Distance(DoorCenter)<1.05f){Status="Éloigne-toi du passage pour fermer";return false;}
        doorBusy=true;doorTarget=!DoorOpen;elapsed=0;Status=doorTarget?"Ouverture de la porte":"Fermeture de la porte";
        return true;
    }
    public bool EnterHideout()
    {
        if(Busy || Motor.IsDead || Distance(HideEntry)>1.5f || cooldown>0)return false;
        SetTorch(false);Motor.InteractionLocked=true;Motor.InteractionTime=.65f;
        visibility=new bool[renderers.Length];for(int i=0;i<renderers.Length;i++){visibility[i]=renderers[i].enabled;renderers[i].enabled=false;}
        Hidden=true;hiddenElapsed=0;SetPosition(HideInside.position);Status="Cachée · E pour sortir";return true;
    }
    public bool LeaveHideout()
    {
        if(!Hidden)return false;
        if(!ClearExit(HideExit.position)){Status="Sortie occupée";return false;}
        Hidden=false;SetPosition(HideExit.position);Motor.InteractionLocked=false;cooldown=3;
        for(int i=0;i<renderers.Length;i++)renderers[i].enabled=visibility[i];Status="Sortie de cachette · torche éteinte";return true;
    }
    public bool BeginSlide(bool reverse=false)
    {
        var entry=reverse?SlideExit:SlideEntry;var exit=reverse?SlideEntry:SlideExit;
        if(Busy || Motor.IsDead || Distance(entry)>1.5f || !ClearExit(exit.position))return false;
        start=entry.position;finish=exit.position;Sliding=true;elapsed=0;SetTorch(false);Motor.InteractionLocked=true;Motor.InteractionTime=.65f;
        transform.rotation=Quaternion.LookRotation((finish-start).normalized);SetPosition(start);Status="Glissade dans le tronc";return true;
    }
    bool ClearExit(Vector3 p)
    {
        foreach(var collider in Physics.OverlapCapsule(p+Vector3.up*.3f,p+Vector3.up*1.25f,.24f,~0,QueryTriggerInteraction.Ignore))
            if(!collider.transform.IsChildOf(transform) && collider.bounds.max.y>p.y+.15f)return false;
        return true;
    }
    void SetPosition(Vector3 p){var cc=GetComponent<CharacterController>();cc.enabled=false;transform.position=p;cc.enabled=true;}
    public void Tick(float dt)
    {
        cooldown=Mathf.Max(0,cooldown-dt);
        if(doorBusy)
        {
            elapsed+=dt;
            float duration=DoorClip!=null?Mathf.Clamp(DoorClip.length,.7f,2):.8f;
            Motor.DoorActionTime=elapsed;Motor.DoorActionWeight=Mathf.Min(Mathf.Clamp01(elapsed/.15f),Mathf.Clamp01((duration-elapsed)/.2f));
            float progress=Mathf.SmoothStep(0,1,elapsed/duration);
            doorAngle=Mathf.Lerp(doorTarget?0:100,doorTarget?100:0,progress);DoorPivot.localRotation=Quaternion.Euler(0,doorAngle,0);
            if(elapsed>=duration){DoorOpen=doorTarget;doorBusy=false;Motor.DoorActionWeight=0;Status=DoorOpen?"Porte ouverte":"Porte fermée";}
        }
        if(Hidden)
        {
            hiddenElapsed+=dt;
            // Mood changes must never make a hidden head visible again.
            foreach(var renderer in renderers)renderer.enabled=false;
            if(hiddenElapsed>=25)LeaveHideout();
        }
        if(Sliding)
        {
            elapsed+=dt;float t=Mathf.Clamp01(elapsed/SlideDuration);
            SetPosition(Vector3.Lerp(start,finish,Mathf.SmoothStep(0,1,t)));
            if(t>=1){Sliding=false;Motor.InteractionLocked=false;SlidesCompleted++;Status="Sortie du tronc";}
        }
        if(Motor.IsDead){SetTorch(false);if(Sliding){Sliding=false;Motor.InteractionLocked=false;}}
        if(hint!=null)hint.text=Status+"\nTorche : "+(TorchOn?"allumée":"éteinte");
    }
    void LateUpdate()
    {
        if(Hidden && renderers!=null)foreach(var renderer in renderers)renderer.enabled=false;
        if(TorchOn && Torch!=null)
        {
            var hand=Motor.Skin.GetBoneTransform(HumanBodyBones.LeftHand);
            // Keep the supplied torch upright and avoid inherited FBX bone scaling.
            Torch.transform.rotation=Quaternion.identity;
            var parts=Torch.GetComponentsInChildren<Renderer>();
            if(parts.Length>0)
            {
                var bounds=parts[0].bounds;foreach(var part in parts)bounds.Encapsulate(part.bounds);
                Torch.transform.position+=hand.position-new Vector3(bounds.center.x,bounds.min.y+.16f,bounds.center.z);
            }
        }
    }
    void OnDisable(){if(Motor!=null)Motor.InteractionLocked=false;}
}
