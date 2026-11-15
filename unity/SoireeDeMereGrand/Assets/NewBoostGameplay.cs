using UnityEngine;
using UnityEngine.UIElements;

public sealed class NewBoostGameplay : MonoBehaviour
{
    public RubineLocomotionMotor Rubine;
    public NewRubineActions Actions;
    public NewBoostPickup[] Pickups;
    public GameObject PelerineVisual;
    public NewRubineWardrobe Wardrobe;
    public NewBoostSession Session { get; private set; }
    public string LocalPlayerId="Rubine locale";
    private Label inventory;
    private Button caneButton,hoodButton;
    private bool pelerineShown;
    public bool PelerineShown => pelerineShown;
    private NewTransformationFx transformation;
    private Renderer[] rubineRenderers;
    private bool[] rubineInitialVisibility;
    private float rubineColliderHeight,rubineColliderRadius;
    private Vector3 rubineColliderCenter;

    private void Start()
    {
        Session=new NewBoostSession();Session.Register(LocalPlayerId,NewBoostRole.Rubine);
        if(Actions.IsNight)Session.BeginNight();
        Actions.NightChanged+=SetNight;
        if(Wardrobe==null)Wardrobe=Rubine.GetComponent<NewRubineWardrobe>();
        if(Wardrobe==null)throw new System.Exception("Rubine wardrobe missing");
        var controller=Rubine.GetComponent<CharacterController>();
        if(controller)
        {
            rubineColliderHeight=controller.height;
            rubineColliderRadius=controller.radius;
            rubineColliderCenter=controller.center;
        }
        transformation=Rubine.GetComponent<NewTransformationFx>();
        if(!transformation)transformation=Rubine.gameObject.AddComponent<NewTransformationFx>();
        Wardrobe.Show(false,false,false,Actions.IsNight);
        rubineRenderers=Rubine.Skin.GetComponentsInChildren<Renderer>(true);
        rubineInitialVisibility=new bool[rubineRenderers.Length];
        for(int i=0;i<rubineRenderers.Length;i++)rubineInitialVisibility[i]=rubineRenderers[i].enabled;
        if(PelerineVisual!=null)PelerineVisual.SetActive(false);
        var root=FindFirstObjectByType<RubineLocomotionInput>().GetComponent<UIDocument>().rootVisualElement;
        inventory=new Label();inventory.style.position=Position.Absolute;
        inventory.style.left=24;inventory.style.top=225;inventory.style.fontSize=17;
        inventory.style.color=new Color(1,.9f,.68f);root.Add(inventory);
        if(!GetComponent<NewCharacterHud>())
        {
            caneButton=Button(root,"Pèlerine [P]",145,()=>{ActivateCane();});
            hoodButton=Button(root,"Invisibilité [C]",205,()=>{ActivateHood();});
        }
    }
    private static Button Button(VisualElement root,string title,int top,System.Action action)
    {
        var button=new Button(action){text=title};
        button.style.position=Position.Absolute;button.style.right=24;button.style.top=top;
        button.style.width=170;button.style.height=48;button.style.fontSize=17;
        button.style.color=new Color(1,.9f,.7f);button.style.backgroundColor=new Color(.2f,.1f,.2f);
        root.Add(button);return button;
    }
    private void Update()
    {
        if(Session==null)return;
        if(Input.GetKeyDown(KeyCode.P))ActivateCane();
        if(Input.GetKeyDown(KeyCode.C))ActivateHood();
        if(Pickups!=null)
            foreach(var pickup in Pickups)
            {
                if(pickup==null || pickup.Collected ||
                   (pickup.transform.position-Rubine.transform.position).sqrMagnitude>pickup.Radius*pickup.Radius)continue;
                if(Session.Collect(LocalPlayerId,pickup.Kind,Time.time))pickup.Take();
            }
        bool isPelerine=Session.IsPelerine(LocalPlayerId,Time.time);
        bool invisible=Session.IsInvisible(LocalPlayerId,Time.time);
        var actor=Session.Actor(LocalPlayerId);
        if(isPelerine!=pelerineShown && !transformation.Playing)
        {
            bool reveal=isPelerine;
            transformation.AttachGoldOutline(Wardrobe.WearingCape?Wardrobe.WithCape:Wardrobe.WithoutCape);
            transformation.PlayGold(reveal,()=>
            {
                pelerineShown=reveal;
                if(!reveal){var health=Rubine.GetComponent<RubineHealth>();if(health)health.RestoreBase();}
                if(!reveal)RestoreRubineRenderers();
                SetCharacterCollider(reveal);
                SetCadaverPassage(reveal);
                if(PelerineVisual)PelerineVisual.SetActive(reveal);
            });
        }
        // Pickup equips the cape. Activation spends it, but the worn model
        // remains until invisibility expires. Afterwards Rubine is capeless.
        Wardrobe.Show(actor.Hoods>0,invisible,pelerineShown,Actions.IsNight);
        if(pelerineShown && rubineRenderers!=null)
            foreach(var renderer in rubineRenderers)if(renderer)renderer.enabled=false;
        if(PelerineVisual!=null && pelerineShown)
            PelerineVisual.transform.SetPositionAndRotation(Rubine.transform.position,Rubine.transform.rotation);
        inventory.text="Canne : "+actor.Canes+"   Capuche : "+actor.Hoods+
            (actor.Hoods>0?" · Cape portée":"")+
            (isPelerine?" · Pèlerine":"")+
            (invisible?" · Invisible":"");
        if(caneButton!=null)caneButton.SetEnabled(actor.Canes>0 && !Actions.Busy && !isPelerine && !transformation.Playing);
        if(hoodButton!=null)hoodButton.SetEnabled(actor.Hoods>0 && !Actions.Busy && !isPelerine && !transformation.Playing);
    }
    public bool ActivateCane()
    {
        if(Actions.Busy || Session==null)return false;
        return Session.ActivateCane(LocalPlayerId,Time.time);
    }
    void SetCadaverPassage(bool pelerine)
    {
        var body=Rubine.GetComponent<CharacterController>();
        if(!body || Actions==null || Actions.Cadavers==null)return;
        foreach(var cadaver in Actions.Cadavers)
        {
            if(!cadaver)continue;
            foreach(var collider in cadaver.GetComponentsInChildren<Collider>())
                Physics.IgnoreCollision(body,collider,pelerine);
        }
    }
    void SetCharacterCollider(bool pelerine)
    {
        var body=Rubine.GetComponent<CharacterController>();if(!body)return;
        body.height=pelerine?1.22f:rubineColliderHeight;
        body.center=pelerine?Vector3.up*.61f:rubineColliderCenter;
        body.radius=pelerine ? .22f : rubineColliderRadius;
    }
    void RestoreRubineRenderers()
    {
        if(rubineRenderers==null)return;
        for(int i=0;i<rubineRenderers.Length;i++)
        {
            var renderer=rubineRenderers[i];if(!renderer)continue;
            if(renderer==Wardrobe.WithoutCape || renderer==Wardrobe.WithCape ||
               renderer==Wardrobe.Cape || renderer==Wardrobe.OutlineBody ||
               renderer==Wardrobe.OutlineCape)continue;
            renderer.enabled=rubineInitialVisibility[i];
        }
    }
    public bool ActivateHood()
    {
        if(Actions.Busy || Session==null)return false;
        return Session.ActivateHood(LocalPlayerId,Time.time);
    }
    public bool CollectWolf(string playerId,NewBoostKind kind)
    {
        if(Session==null)return false;
        Session.Register(playerId,NewBoostRole.Wolf);
        return Session.Collect(playerId,kind,Time.time);
    }
    public bool CanWolfSeeRubine()
        => Session==null || !Session.IsInvisible(LocalPlayerId,Time.time);
    public void SetNight(bool night)
    {
        if(Session==null)return;
        if(night)Session.BeginNight();else Session.EndNight();
    }
    private void OnDestroy()
    {
        if(Actions!=null)Actions.NightChanged-=SetNight;
    }
}
