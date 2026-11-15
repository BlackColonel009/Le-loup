using UnityEngine;
using UnityEngine.UIElements;

public sealed class NewRubineEmoteWheel : MonoBehaviour
{
    public RubineLocomotionMotor Motor;
    public NewRubineActions Actions;
    public AnimationClip BoomDance, Swagger;
    public bool Open { get; private set; }
    public string Playing { get; private set; }
    private VisualElement wheel;
    private AnimationClip playingClip;
    private float time;

    private void Start()
    {
        var root=FindFirstObjectByType<RubineLocomotionInput>().GetComponent<UIDocument>().rootVisualElement;
        var menu=new Button(Toggle){text="Émotes [M]"};
        menu.style.position=Position.Absolute;menu.style.right=24;menu.style.top=86;
        menu.style.width=150;menu.style.height=48;menu.style.fontSize=18;
        menu.style.color=new Color(1,.9f,.7f);menu.style.backgroundColor=new Color(.2f,.1f,.2f);
        if(!GetComponent<NewCharacterHud>())root.Add(menu);
        wheel=new VisualElement();wheel.style.position=Position.Absolute;
        wheel.style.left=Length.Percent(50);wheel.style.top=Length.Percent(50);
        wheel.style.marginLeft=-150;wheel.style.marginTop=-150;
        wheel.style.width=300;wheel.style.height=300;
        wheel.style.borderTopLeftRadius=150;wheel.style.borderTopRightRadius=150;
        wheel.style.borderBottomLeftRadius=150;wheel.style.borderBottomRightRadius=150;
        wheel.style.backgroundColor=new Color(.13f,.07f,.17f,.96f);
        wheel.style.borderTopWidth=2;wheel.style.borderBottomWidth=2;
        wheel.style.borderLeftWidth=2;wheel.style.borderRightWidth=2;
        wheel.style.borderTopColor=new Color(.85f,.68f,.44f);
        wheel.style.borderBottomColor=new Color(.85f,.68f,.44f);
        wheel.style.borderLeftColor=new Color(.85f,.68f,.44f);
        wheel.style.borderRightColor=new Color(.85f,.68f,.44f);
        AddChoice("Boom Dance",BoomDance,45,88);
        AddChoice("Démarche fière",Swagger,158,88);
        var close=new Button(Toggle){text="Fermer"};
        close.style.position=Position.Absolute;close.style.left=96;close.style.top=150;
        close.style.width=108;close.style.height=45;close.style.fontSize=17;
        close.style.color=Color.white;close.style.backgroundColor=new Color(.3f,.17f,.29f);
        wheel.Add(close);wheel.style.display=DisplayStyle.None;root.Add(wheel);
    }
    private void AddChoice(string title,AnimationClip clip,int top,int left)
    {
        var button=new Button(()=>Play(title,clip)){text=title};
        button.style.position=Position.Absolute;button.style.top=top;button.style.left=left;
        button.style.width=124;button.style.height=48;button.style.fontSize=16;
        button.style.color=new Color(1,.9f,.7f);button.style.backgroundColor=new Color(.3f,.15f,.3f);
        button.SetEnabled(clip!=null);wheel.Add(button);
    }
    public void Toggle()
    {
        if(Actions.Busy || Motor.Swimming || playingClip!=null)return;
        Open=!Open;wheel.style.display=Open?DisplayStyle.Flex:DisplayStyle.None;
    }
    public bool Play(string title,AnimationClip clip)
    {
        if(clip==null || Actions.Busy || Motor.Swimming || playingClip!=null)return false;
        Open=false;wheel.style.display=DisplayStyle.None;
        playingClip=clip;Playing=title;time=0;
        Motor.AnalogInput=Vector2.zero;
        Motor.SetInteractionAnimation(clip);Motor.InteractionTime=0;Motor.InteractionLocked=true;
        return true;
    }
    private void Update()
    {
        if(Input.GetKeyDown(KeyCode.M))Toggle();
        if(playingClip==null)return;
        time+=Time.deltaTime;Motor.InteractionTime=Mathf.Min(time,playingClip.length);
        if(time>=playingClip.length || Input.GetKeyDown(KeyCode.Escape))Stop();
    }
    public void Stop()
    {
        if(playingClip==null)return;
        playingClip=null;Playing=null;Motor.ReleaseInteractionAnimation();
    }
}
