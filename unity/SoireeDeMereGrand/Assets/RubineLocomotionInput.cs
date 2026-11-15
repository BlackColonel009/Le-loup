using UnityEngine;
using UnityEngine.UIElements;

[RequireComponent(typeof(UIDocument))]
public sealed class RubineLocomotionInput : MonoBehaviour
{
    public RubineLocomotionMotor Motor;
    public Camera ViewCamera;
    public Font BodyFont;
    public RubinePickupCollector Pickups;
    public bool Playable;
    public Texture2D Portrait;
    private VisualElement pausePanel;
    private bool paused;
    private VisualElement stick,knob;
    private Label status;
    private Label fruitCount;
    private VisualElement inventory;
    private int shownCount=-1;
    private float countPulse;
    private int pointer=-1;
    public Vector3 CameraOffset=new Vector3(0,3.8f,-5.7f);
    private void OnEnable()
    {
        var root=GetComponent<UIDocument>().rootVisualElement;
        root.Clear();root.style.flexGrow=1;
        if(BodyFont)root.style.unityFontDefinition=FontDefinition.FromFont(BodyFont);
        var title=new Label("RUBINE · CONTRÔLE DES MOUVEMENTS");
        if(Playable)title.text="RUBINE · EXPLORATION LIBRE";
        title.style.position=Position.Absolute;title.style.left=24;title.style.top=24;
        title.style.color=new Color(1,.9f,.7f);title.style.fontSize=22;
        if(!Motor || !Motor.GetComponent<NewCharacterHud>())root.Add(title);
        status=new Label();status.style.position=Position.Absolute;status.style.left=24;status.style.top=58;
        status.style.color=Color.white;status.style.fontSize=18;
        if(!Motor || !Motor.GetComponent<NewCharacterHud>())root.Add(status);
        if(Playable)
        {
            title.style.left=100;status.style.left=100;
            var portrait=new VisualElement(){pickingMode=PickingMode.Ignore};root.Add(portrait);
            portrait.style.position=Position.Absolute;portrait.style.left=24;portrait.style.top=20;
            portrait.style.width=64;portrait.style.height=64;portrait.style.backgroundImage=Portrait;
            Round(portrait,32);Border(portrait,new Color(.82f,.67f,.4f));
            var menu=new Button(()=>SetPaused(true)){text="Pause",name="practice-pause"};root.Add(menu);
            menu.style.position=Position.Absolute;menu.style.right=24;menu.style.top=24;menu.style.width=110;menu.style.height=48;
            StyleButton(menu);
        }
        if(Pickups!=null)
        {
            inventory=new VisualElement();root.Add(inventory);
            inventory.style.position=Position.Absolute;inventory.style.left=24;inventory.style.top=100;
            inventory.style.width=215;inventory.style.height=80;
            inventory.style.paddingLeft=14;inventory.style.paddingTop=9;
            inventory.style.backgroundColor=new Color(.16f,.09f,.17f,.94f);Round(inventory,18);Border(inventory,new Color(.82f,.67f,.4f));
            var heading=new Label("BOOSTS · RAMASSAGE");heading.style.fontSize=14;heading.style.color=new Color(.95f,.83f,.6f);inventory.Add(heading);
            var row=new VisualElement();row.style.flexDirection=FlexDirection.Row;row.style.alignItems=Align.Center;inventory.Add(row);
            var icon=new VisualElement(){pickingMode=PickingMode.Ignore};icon.style.width=46;icon.style.height=40;row.Add(icon);
            icon.generateVisualContent+=context=>
            {
                var p=context.painter2D;p.fillColor=new Color(.85f,.14f,.15f);
                p.BeginPath();p.MoveTo(new Vector2(23,11));
                p.BezierCurveTo(new Vector2(3,-1),new Vector2(1,35),new Vector2(21,37));
                p.BezierCurveTo(new Vector2(41,39),new Vector2(45,1),new Vector2(23,11));p.ClosePath();p.Fill();
                p.fillColor=new Color(.48f,.73f,.3f);p.BeginPath();p.MoveTo(new Vector2(23,9));
                p.BezierCurveTo(new Vector2(24,0),new Vector2(37,1),new Vector2(36,4));
                p.BezierCurveTo(new Vector2(34,9),new Vector2(29,10),new Vector2(23,9));p.ClosePath();p.Fill();
            };
            fruitCount=new Label("× 0");fruitCount.style.fontSize=26;fruitCount.style.color=new Color(1,.92f,.76f);row.Add(fruitCount);
        }
        stick=new VisualElement(){name="movement-stick"};root.Add(stick);
        stick.style.position=Position.Absolute;stick.style.left=30;stick.style.bottom=30;
        stick.style.width=140;stick.style.height=140;
        stick.style.backgroundColor=new Color(.17f,.1f,.17f,.85f);
        Round(stick,70);Border(stick,new Color(.8f,.65f,.4f));
        knob=new VisualElement(){pickingMode=PickingMode.Ignore};stick.Add(knob);
        knob.style.position=Position.Absolute;knob.style.left=45;knob.style.top=45;
        knob.style.width=50;knob.style.height=50;Round(knob,25);
        knob.style.backgroundColor=new Color(.88f,.73f,.48f,.95f);
        stick.RegisterCallback<PointerDownEvent>(e=>
        {if(paused || pointer>=0 || e.button!=0)return;pointer=e.pointerId;stick.CapturePointer(pointer);Read(e.position);e.StopPropagation();});
        stick.RegisterCallback<PointerMoveEvent>(e=>{if(e.pointerId==pointer)Read(e.position);});
        stick.RegisterCallback<PointerUpEvent>(e=>{if(e.pointerId==pointer)Release();});
        stick.RegisterCallback<PointerCancelEvent>(e=>{if(e.pointerId==pointer)Release();});
        stick.RegisterCallback<PointerCaptureOutEvent>(_=>Release(false));
        var hint=new Label("Analogue partiel : marche · Analogue à fond : course\nRelâcher : ralentir · Inverser : demi-tour\nClavier : ZQSD / WASD / flèches");
        hint.style.position=Position.Absolute;hint.style.right=24;hint.style.bottom=35;
        hint.style.color=new Color(.96f,.9f,.8f);hint.style.fontSize=18;
        if(!Motor || !Motor.GetComponent<NewCharacterHud>())root.Add(hint);
        if(Playable)
        {
            hint.text="Glisser l’analogue pour avancer\nÀ mi-course : marcher · À fond : courir\nZQSD / WASD / flèches · Échap : pause";
            pausePanel=new VisualElement(){name="practice-menu"};root.Add(pausePanel);
            pausePanel.style.position=Position.Absolute;pausePanel.style.left=0;pausePanel.style.right=0;
            pausePanel.style.top=0;pausePanel.style.bottom=0;pausePanel.style.backgroundColor=new Color(.07f,.04f,.09f,.94f);
            pausePanel.style.alignItems=Align.Center;pausePanel.style.justifyContent=Justify.Center;
            var label=new Label("Exploration en pause");label.style.color=new Color(1,.9f,.7f);label.style.fontSize=30;pausePanel.Add(label);
            var resume=new Button(()=>SetPaused(false)){text="Reprendre",name="practice-resume"};pausePanel.Add(resume);StyleButton(resume);
            var back=new Button(()=>RubinePracticeSession.Return()){text="Retour à l’accueil / au salon",name="practice-return"};pausePanel.Add(back);StyleButton(back);
            pausePanel.style.display=DisplayStyle.None;
        }
    }
    private void Read(Vector3 screen)
    {
        Vector2 local=stick.WorldToLocal((Vector2)screen)-new Vector2(70,70);
        local=Vector2.ClampMagnitude(local,48);
        Motor.AnalogInput=new Vector2(local.x,-local.y)/48;
        knob.style.left=45+local.x;knob.style.top=45+local.y;
    }
    private void Release(bool releasePointer=true)
    {
        int prior=pointer;pointer=-1;
        if(releasePointer && prior>=0 && stick.HasPointerCapture(prior))stick.ReleasePointer(prior);
        if(Motor)Motor.AnalogInput=Vector2.zero;
        if(knob!=null){knob.style.left=45;knob.style.top=45;}
    }
    private void Update()
    {
        if(Playable && Input.GetKeyDown(KeyCode.Escape))SetPaused(!paused);
        if(status!=null && Motor)status.text=Motor.MotionState+(Motor.IsPicking ? " · Ramassage" : "")+" · "+Motor.Speed.ToString("0.0")+" m/s";
        if(fruitCount==null || Pickups==null)return;
        if(shownCount!=Pickups.Count)
        {shownCount=Pickups.Count;fruitCount.text="× "+shownCount;countPulse=shownCount>0 ? .35f : 0;}
        countPulse=Mathf.Max(0,countPulse-Time.unscaledDeltaTime);
        fruitCount.style.fontSize=26+5*Mathf.Sin(countPulse/.35f*Mathf.PI);
        inventory.style.backgroundColor=Color.Lerp(new Color(.16f,.09f,.17f,.94f),new Color(.26f,.34f,.18f,.97f),countPulse/.35f);
    }
    private void LateUpdate()=>RefreshCamera();
    public void RefreshCamera()
    {
        if(!Motor || !ViewCamera)return;
        ViewCamera.transform.position=Motor.transform.position+CameraOffset;
        ViewCamera.transform.LookAt(Motor.transform.position+Vector3.up*.8f);
    }
    public void SetPaused(bool value)
    {
        if(!Playable)return;
        paused=value;Release();if(Motor)Motor.DrivenExternally=value;
        if(pausePanel!=null)pausePanel.style.display=value?DisplayStyle.Flex:DisplayStyle.None;
    }
    private void OnApplicationFocus(bool focus){if(!focus){Release();if(Playable)SetPaused(true);}}
    private void OnApplicationPause(bool value){if(value){Release();if(Playable)SetPaused(true);}}
    private void OnDisable(){Release();if(Playable && Motor)Motor.DrivenExternally=false;}
    private static void StyleButton(Button button)
    {
        button.style.minHeight=48;button.style.minWidth=110;button.style.marginTop=12;
        button.style.paddingLeft=20;button.style.paddingRight=20;button.style.fontSize=20;
        button.style.color=new Color(1,.9f,.7f);button.style.backgroundColor=new Color(.2f,.1f,.2f);
        Round(button,14);Border(button,new Color(.82f,.67f,.4f));
    }
    private static void Round(VisualElement v,float radius)
    {v.style.borderTopLeftRadius=radius;v.style.borderTopRightRadius=radius;v.style.borderBottomLeftRadius=radius;v.style.borderBottomRightRadius=radius;}
    private static void Border(VisualElement v,Color color)
    {v.style.borderTopColor=color;v.style.borderBottomColor=color;v.style.borderLeftColor=color;v.style.borderRightColor=color;v.style.borderTopWidth=1;v.style.borderBottomWidth=1;v.style.borderLeftWidth=1;v.style.borderRightWidth=1;}
}
