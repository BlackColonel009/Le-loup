using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

public sealed class RubineFruitBag : MonoBehaviour
{
    sealed class Stack
    {
        public string Name;
        public int HalfHearts,Count;
        public Sprite Icon;
    }
    readonly List<Stack> fruits=new List<Stack>();
    RubineLocomotionMotor motor;
    RubineHealth health;
    RubinePickupCollector collector;
    VisualElement panel,items;
    Label hearts,message;
    public bool Open { get; private set; }
    public int FruitCount { get {int n=0;foreach(var fruit in fruits)n+=fruit.Count;return n;} }
    void Start()
    {
        motor=GetComponent<RubineLocomotionMotor>();
        health=GetComponent<RubineHealth>();
        collector=GetComponent<RubinePickupCollector>();
        if(collector)collector.FruitCollected+=Add;
        var controls=FindFirstObjectByType<RubineLocomotionInput>();
        var document=controls?controls.GetComponent<UIDocument>():null;
        if(!document)return;
        panel=new VisualElement();document.rootVisualElement.Add(panel);
        panel.style.position=Position.Absolute;panel.style.left=16;panel.style.top=70;
        panel.style.width=Length.Percent(47);panel.style.bottom=28;
        panel.style.paddingLeft=20;panel.style.paddingRight=20;
        panel.style.paddingTop=16;panel.style.paddingBottom=16;
        panel.style.backgroundColor=new Color(.13f,.07f,.17f,.96f);
        panel.style.borderTopLeftRadius=18;panel.style.borderTopRightRadius=18;
        panel.style.borderBottomLeftRadius=18;panel.style.borderBottomRightRadius=18;
        var title=new Label("SACOCHE · RUBINE");title.style.fontSize=23;
        title.style.color=new Color(.91f,.75f,.47f);panel.Add(title);
        hearts=new Label();hearts.style.fontSize=20;hearts.style.color=Color.white;
        hearts.style.marginTop=10;panel.Add(hearts);
        var hint=new Label("Rubine reste debout pendant le choix.");
        hint.style.fontSize=14;hint.style.color=new Color(.78f,.73f,.79f);
        hint.style.marginTop=8;panel.Add(hint);
        items=new ScrollView();items.style.flexGrow=1;items.style.marginTop=12;panel.Add(items);
        message=new Label();message.style.color=new Color(.91f,.75f,.47f);panel.Add(message);
        var close=new Button(Toggle){text="Fermer la sacoche"};
        close.style.height=44;close.style.marginTop=8;panel.Add(close);
        panel.style.display=DisplayStyle.None;
    }
    void Update()
    {
        if(Input.GetKeyDown(KeyCode.B))Toggle();
        if(Open && motor && motor.IsDead)Close();
        if(Open)RefreshHearts();
    }
    public void Toggle()
    {
        if(panel==null || !motor)return;
        if(Open){Close();return;}
        if(motor.IsDead)return;
        Open=true;motor.MenuOpen=true;panel.style.display=DisplayStyle.Flex;
        message.text="";Refresh();
    }
    void Close(){Open=false;motor.MenuOpen=false;panel.style.display=DisplayStyle.None;}
    void Add(RubinePickupFruit fruit)
    {
        Stack found=null;
        foreach(var item in fruits)if(item.Name==fruit.FruitName && item.HalfHearts==fruit.HealHalfHearts)
        {found=item;break;}
        if(found==null){found=new Stack{Name=fruit.FruitName,HalfHearts=fruit.HealHalfHearts,Icon=fruit.Icon};fruits.Add(found);}
        found.Count++;if(Open)Refresh();
    }
    public bool TryEat(string fruitName)
    {
        foreach(var fruit in fruits)if(fruit.Name==fruitName && fruit.Count>0)return Eat(fruit);
        return false;
    }
    bool Eat(Stack fruit)
    {
        if(fruit.Count<1)return false;
        if(!health.Eat(fruit.HalfHearts))
        {if(message!=null)message.text="Vie complète · six cœurs maximum";return false;}
        fruit.Count--;if(message!=null)message.text="Rubine mange "+fruit.Name;
        Refresh();
        return true;
    }
    void RefreshHearts()
    {
        if(hearts!=null && health)hearts.text="Vie : "+health.Hearts.ToString("0.#")+
            " / 6 cœurs  ·  Bonus : "+Mathf.Max(0,health.CurrentHalfHearts-6)*.5f;
    }
    void Refresh()
    {
        if(items==null)return;
        RefreshHearts();items.Clear();
        if(FruitCount==0){items.Add(new Label("Aucun fruit ramassé"));return;}
        foreach(var fruit in fruits)
        {
            if(fruit.Count==0)continue;
            var row=new Button(()=>{Eat(fruit);})
            {text=fruit.Name+"  × "+fruit.Count+"   ·   +"+(fruit.HalfHearts*.5f).ToString("0.#")+" cœur"};
            row.style.height=48;row.style.marginBottom=7;
            row.style.color=new Color(.91f,.75f,.47f);
            row.style.backgroundColor=new Color(.24f,.12f,.26f,.98f);
            if(fruit.Icon){var icon=new VisualElement(){pickingMode=PickingMode.Ignore};
                icon.style.position=Position.Absolute;icon.style.right=8;icon.style.top=5;
                icon.style.width=35;icon.style.height=35;
                icon.style.backgroundImage=new StyleBackground(fruit.Icon);row.Add(icon);}
            items.Add(row);
        }
    }
    void OnDestroy(){if(collector)collector.FruitCollected-=Add;}
}
