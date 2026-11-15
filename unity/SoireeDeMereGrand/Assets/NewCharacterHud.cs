using System;
using UnityEngine;
using UnityEngine.UIElements;

// The same touch HUD is used by both playable review scenes. Gameplay stays in
// the existing character components; this component only presents and routes it.
public sealed class NewCharacterHud : MonoBehaviour
{
    public RubineLocomotionMotor Rubine;
    public NewWolfPlayable Wolf;
    private UIDocument document;
    private NewRubineActions actions;
    private NewRubineWorkGameplay work;
    private NewRubineCadaverInspect inspection;
    private NewRubineEmoteWheel emotes;
    private NewBoostGameplay boosts;
    private NewPelerineBoostVisual pelerineMotion;
    private RubineLocomotionInput controls;
    private VisualElement root, actionPanel, pelerinePanel, wolfStick, wolfKnob;
    private Button trap, repair, examine, collect, hood, cane, bite, jump, howl;
    private Label title, status, toast, targetArrow;
    private Transform selectedTarget;
    private float toastUntil;
    private int pointer=-1;
    private static readonly Color Plum=new Color(.14f,.075f,.17f,.94f);
    private static readonly Color Gold=new Color(.91f,.75f,.47f);
    private static readonly Color Muted=new Color(.59f,.55f,.61f);

    private void Start()
    {
        if(!Rubine)Rubine=GetComponent<RubineLocomotionMotor>();
        if(!Wolf)Wolf=GetComponent<NewWolfPlayable>();
        controls=Wolf?null:FindFirstObjectByType<RubineLocomotionInput>();
        actions=GetComponent<NewRubineActions>();
        work=GetComponent<NewRubineWorkGameplay>();
        inspection=GetComponent<NewRubineCadaverInspect>();
        emotes=GetComponent<NewRubineEmoteWheel>();
        boosts=GetComponent<NewBoostGameplay>();
        if(boosts && boosts.PelerineVisual)pelerineMotion=boosts.PelerineVisual.GetComponent<NewPelerineBoostVisual>();
        document=Wolf?GetComponent<UIDocument>():controls.GetComponent<UIDocument>();
        root=document.rootVisualElement;
        if(Wolf && root.childCount==0)root.style.flexGrow=1;

        var header=new VisualElement();root.Add(header);
        header.style.position=Position.Absolute;header.style.left=Wolf?24:100;header.style.top=20;
        header.style.width=Wolf?400:360;header.style.paddingLeft=15;header.style.paddingTop=8;
        header.style.paddingBottom=8;header.style.backgroundColor=Plum;Frame(header,14);
        title=new Label();header.Add(title);title.style.fontSize=22;title.style.color=Gold;
        status=new Label();header.Add(status);status.style.fontSize=15;status.style.color=Color.white;

        var common=new VisualElement();root.Add(common);
        common.style.position=Position.Absolute;common.style.right=24;common.style.top=Wolf?25:176;
        common.style.flexDirection=FlexDirection.Row;
        ButtonAt(common,"Cible",CycleTarget,86);
        ButtonAt(common,"Caméra",Recenter,100);
        targetArrow=new Label("▼");root.Add(targetArrow);
        targetArrow.style.position=Position.Absolute;targetArrow.style.color=Gold;
        targetArrow.style.fontSize=32;targetArrow.style.display=DisplayStyle.None;
        targetArrow.pickingMode=PickingMode.Ignore;

        actionPanel=new VisualElement();root.Add(actionPanel);
        actionPanel.style.position=Position.Absolute;actionPanel.style.right=24;actionPanel.style.bottom=30;
        actionPanel.style.width=218;actionPanel.style.paddingLeft=10;actionPanel.style.paddingRight=10;
        actionPanel.style.paddingTop=9;actionPanel.style.paddingBottom=9;
        actionPanel.style.backgroundColor=Plum;Frame(actionPanel,18);
        if(Wolf)BuildWolf();else BuildRubine();

        toast=new Label();root.Add(toast);
        toast.style.position=Position.Absolute;toast.style.top=18;toast.style.left=Length.Percent(36);
        toast.style.color=Gold;toast.style.backgroundColor=Plum;
        toast.style.paddingLeft=15;toast.style.paddingRight=15;toast.style.paddingTop=8;toast.style.paddingBottom=8;
        toast.style.fontSize=17;toast.style.display=DisplayStyle.None;
    }

    private void BuildRubine()
    {
        pelerinePanel=new VisualElement();root.Add(pelerinePanel);
        pelerinePanel.style.position=Position.Absolute;pelerinePanel.style.right=24;pelerinePanel.style.bottom=30;
        pelerinePanel.style.width=218;pelerinePanel.style.paddingLeft=10;pelerinePanel.style.paddingRight=10;
        pelerinePanel.style.paddingTop=9;pelerinePanel.style.paddingBottom=9;
        pelerinePanel.style.backgroundColor=Plum;Frame(pelerinePanel,18);
        ButtonAt(pelerinePanel,"Mêlée · marteau",()=>{if(pelerineMotion)pelerineMotion.PressHammer();});
        ButtonAt(pelerinePanel,"Coup de pied",()=>{if(pelerineMotion)pelerineMotion.PressKick();});
        ButtonAt(pelerinePanel,"Canne / missile",()=>{if(pelerineMotion)pelerineMotion.PressCane();});
        Visible(pelerinePanel,false);
        trap=ButtonAt(actionPanel,"Piège · 4",()=>
        {
            if(!work || work.TrapsRemaining==0){Notice("Plus de pièges disponibles");return;}
            for(int i=0;i<4;i++)if(work.TryPlaceTrap(i))return;
            Notice(work.Status);
        });
        ButtonAt(actionPanel,"Feinte",()=>{if(actions!=null)actions.RequestFeint();});
        ButtonAt(actionPanel,"Torche",()=>{if(actions!=null)actions.ToggleTorch();});
        ButtonAt(actionPanel,"Émotes",()=>{if(emotes!=null)emotes.Toggle();});
        ButtonAt(actionPanel,"Sacoche",()=>{var bag=Rubine?Rubine.GetComponent<RubineFruitBag>():null;if(bag)bag.Toggle();});
        collect=ButtonAt(actionPanel,"Ramasser",()=>
        {var picker=Rubine?Rubine.GetComponent<RubinePickupCollector>():null;
            if(picker && !picker.TryCollectNearest())Notice("Approche-toi du fruit");});
        hood=ButtonAt(actionPanel,"Invisibilité",()=>{if(boosts!=null)boosts.ActivateHood();});
        cane=ButtonAt(actionPanel,"Pèlerine",()=>{if(boosts!=null)boosts.ActivateCane();});
        repair=ButtonAt(actionPanel,"Réparer",()=>{if(work!=null && !work.TryRepair())Notice(work.Status);});
        examine=ButtonAt(actionPanel,"Examiner",()=>{if(inspection!=null)inspection.RequestInspect();});
        ButtonAt(actionPanel,"Monter / sauter",()=>{if(actions!=null)actions.TryTrunk();});
        ButtonAt(actionPanel,"Franchir",()=>{if(actions!=null)actions.RequestVault();});
    }

    private void BuildWolf()
    {
        bite=ButtonAt(actionPanel,"Morsure",()=>{if(Wolf!=null)Wolf.RequestAttack();});
        jump=ButtonAt(actionPanel,"Saut lourd",()=>{if(Wolf!=null)Wolf.RequestJumpAttack();});
        howl=ButtonAt(actionPanel,"Hurlement",()=>Notice("Hurlement collectif à intégrer avec la mini-carte"));
        ButtonAt(actionPanel,"Pierre Alpha",()=>{if(Wolf!=null)Wolf.ActivateStone();});
        ButtonAt(actionPanel,"Cœur Alpha",()=>{if(Wolf!=null)Wolf.ActivateHeart();});
        ButtonAt(actionPanel,"Malédiction",()=>{if(Wolf!=null)Wolf.ActivateCurse();});
        wolfStick=new VisualElement();root.Add(wolfStick);
        wolfStick.style.position=Position.Absolute;wolfStick.style.left=30;wolfStick.style.bottom=30;
        wolfStick.style.width=140;wolfStick.style.height=140;wolfStick.style.backgroundColor=Plum;Frame(wolfStick,70);
        wolfKnob=new VisualElement(){pickingMode=PickingMode.Ignore};wolfStick.Add(wolfKnob);
        wolfKnob.style.position=Position.Absolute;wolfKnob.style.left=45;wolfKnob.style.top=45;
        wolfKnob.style.width=50;wolfKnob.style.height=50;wolfKnob.style.backgroundColor=Gold;Frame(wolfKnob,25);
        wolfStick.RegisterCallback<PointerDownEvent>(e=>
        {if(pointer>=0 || e.button!=0)return;pointer=e.pointerId;wolfStick.CapturePointer(pointer);ReadStick(e.position);e.StopPropagation();});
        wolfStick.RegisterCallback<PointerMoveEvent>(e=>{if(e.pointerId==pointer)ReadStick(e.position);});
        wolfStick.RegisterCallback<PointerUpEvent>(e=>{if(e.pointerId==pointer)ReleaseStick();});
        wolfStick.RegisterCallback<PointerCancelEvent>(e=>{if(e.pointerId==pointer)ReleaseStick();});
        wolfStick.RegisterCallback<PointerCaptureOutEvent>(_=>ReleaseStick(false));
    }

    private static Button ButtonAt(VisualElement parent,string label,Action click,int width=0)
    {
        var button=new Button(click){text=label};parent.Add(button);
        button.style.height=43;button.style.marginTop=4;button.style.marginLeft=3;button.style.marginRight=3;
        if(width>0)button.style.width=width;
        button.style.fontSize=17;button.style.color=Gold;button.style.backgroundColor=new Color(.24f,.12f,.26f,.98f);
        Frame(button,12);return button;
    }
    private static void Frame(VisualElement item,float radius)
    {
        item.style.borderTopLeftRadius=radius;item.style.borderTopRightRadius=radius;
        item.style.borderBottomLeftRadius=radius;item.style.borderBottomRightRadius=radius;
        item.style.borderLeftWidth=1;item.style.borderRightWidth=1;item.style.borderTopWidth=1;item.style.borderBottomWidth=1;
        item.style.borderLeftColor=Gold;item.style.borderRightColor=Gold;
        item.style.borderTopColor=Gold;item.style.borderBottomColor=Gold;
    }
    private static void Visible(VisualElement item,bool show)
    {if(item!=null)item.style.display=show?DisplayStyle.Flex:DisplayStyle.None;}
    private void Notice(string message)
    {if(toast==null)return;toast.text=message;toastUntil=Time.unscaledTime+2.5f;Visible(toast,true);}
    private void Update()
    {
        if(root==null)return;
        if(Wolf)UpdateWolf();else UpdateRubine();
        if(toastUntil>0 && Time.unscaledTime>toastUntil){toastUntil=0;Visible(toast,false);}
        UpdateTarget();
    }
    private void UpdateRubine()
    {
        bool pelerine=boosts!=null && boosts.PelerineShown;
        if(pelerineMotion)pelerineMotion.SetTarget(pelerine?selectedTarget:null);
        Visible(actionPanel,!pelerine);Visible(pelerinePanel,pelerine);
        title.text=pelerine?"PÈLERINE":"RUBINE";
        status.text=actions!=null && actions.IsNight?"Nuit · "+Rubine.Speed.ToString("0.0")+" m/s":"Jour · "+Rubine.Speed.ToString("0.0")+" m/s";
        if(work!=null)
        {
            trap.text="Piège · "+work.TrapsRemaining;
            trap.style.color=work.TrapsRemaining>0?Gold:Muted;
            Visible(repair,work.CanRepair);
        }
        Visible(examine,inspection!=null && inspection.CanInspect);
        var collector=Rubine?Rubine.GetComponent<RubinePickupCollector>():null;
        Visible(collect,collector && collector.CanCollect && !pelerine);
        if(boosts!=null && boosts.Session!=null)
        {
            var actor=boosts.Session.Actor(boosts.LocalPlayerId);
            Visible(hood,actor.Hoods>0 && !pelerine);
            Visible(cane,actor.Canes>0 && !pelerine);
        }
        else{Visible(hood,false);Visible(cane,false);}
    }
    private void UpdateWolf()
    {
        title.text=Wolf.FormName=="Maléfique"?"LOUP MALÉFIQUE":"LOUP "+Wolf.FormName.ToUpperInvariant();
        status.text=(Wolf.Night?"Nuit":"Jour")+" · "+Wolf.Speed.ToString("0.0")+" m/s";
        bool mutant=Wolf.FormName=="Maléfique";
        bite.text=mutant?"Griffe":Wolf.CanDevour?"Dévorer":"Morsure";
        bite.style.backgroundColor=Wolf.CanDevour?new Color(.55f,.13f,.18f):new Color(.24f,.12f,.26f,.98f);
        Visible(jump,mutant);Visible(howl,mutant);
    }
    private void CycleTarget()
    {
        Transform next=null;
        float best=float.MaxValue;
        var origin=transform.position;
        if(Wolf)
        {
            var candidate=Wolf.Target;
            if(candidate && !candidate.Hidden && !candidate.Invisible &&
                Vector3.Distance(origin,candidate.transform.position)<=15f && selectedTarget!=candidate.transform)
                next=candidate.transform;
        }
        else
        {
            foreach(var candidate in FindObjectsByType<NewWolfPlayable>(FindObjectsSortMode.None))
            {
                if(!candidate || candidate.transform==selectedTarget)continue;
                var delta=candidate.transform.position-origin;
                if(delta.magnitude>15f || Vector3.Dot(transform.forward,delta.normalized)<0)continue;
                if(delta.sqrMagnitude<best){best=delta.sqrMagnitude;next=candidate.transform;}
            }
        }
        selectedTarget=next;
        if(!next)Notice("Aucune cible visible");
    }
    private void UpdateTarget()
    {
        if(!selectedTarget){Visible(targetArrow,false);return;}
        if(Vector3.Distance(transform.position,selectedTarget.position)>15f)
        {selectedTarget=null;Visible(targetArrow,false);return;}
        if(Wolf && Wolf.Target && (Wolf.Target.Hidden || Wolf.Target.Invisible))
        {selectedTarget=null;Visible(targetArrow,false);return;}
        var camera=Wolf?Wolf.ViewCamera:Rubine?Rubine.ViewCamera:null;
        if(!camera)return;
        var point=camera.WorldToScreenPoint(selectedTarget.position+Vector3.up*1.5f);
        if(point.z<=0){Visible(targetArrow,false);return;}
        targetArrow.style.left=point.x-12;targetArrow.style.top=Screen.height-point.y-35;
        Visible(targetArrow,true);
    }
    private void Recenter()
    {
        if(controls)
        {
            controls.CameraOffset=Vector3.up*2.8f-transform.forward*4.5f;
            controls.RefreshCamera();
        }
        else if(Wolf)Wolf.RecenterCamera();
    }
    private void ReadStick(Vector3 point)
    {
        var local=wolfStick.WorldToLocal((Vector2)point)-new Vector2(70,70);
        local=Vector2.ClampMagnitude(local,48);
        Wolf.SimulatedInput=new Vector2(local.x,-local.y)/48f;
        wolfKnob.style.left=45+local.x;wolfKnob.style.top=45+local.y;
    }
    private void ReleaseStick(bool release=true)
    {
        int old=pointer;pointer=-1;
        if(release && old>=0 && wolfStick!=null && wolfStick.HasPointerCapture(old))wolfStick.ReleasePointer(old);
        if(Wolf)Wolf.SimulatedInput=Vector2.zero;
        if(wolfKnob!=null){wolfKnob.style.left=45;wolfKnob.style.top=45;}
    }
    private void OnDisable(){ReleaseStick();}
}
