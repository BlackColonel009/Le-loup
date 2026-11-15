using UnityEngine;
using UnityEngine.UIElements;

public sealed class NewRubineCadaverInspect : MonoBehaviour
{
    public NewRubineActions Actions;
    public NewRubineCadaverObstacle[] Cadavers;
    public NewRubineBronzeWallet Wallet;
    public bool CardDisplayed { get; private set; }
    public string DisplayedName { get; private set; }="";
    public int LastCoinReward { get; private set; }
    public bool CanInspect => nearby!=null && !CardDisplayed;
    private RubineLocomotionMotor motor;
    private NewRubineCadaverObstacle nearby,pending;
    private Button examineButton;
    private VisualElement card;
    private Label nameLabel;
    private Label rewardLabel;
    private Label walletLabel;
    private Image portrait;

    private void Start()
    {
        motor=Actions.Motor;
        var root=FindFirstObjectByType<RubineLocomotionInput>().GetComponent<UIDocument>().rootVisualElement;
        walletLabel=new Label();walletLabel.style.position=Position.Absolute;
        walletLabel.style.left=24;walletLabel.style.top=190;
        walletLabel.style.fontSize=18;walletLabel.style.color=new Color(1,.87f,.58f);
        root.Add(walletLabel);UpdateWalletLabel();
        examineButton=new Button(RequestInspect){text="Examiner [F]"};
        examineButton.style.position=Position.Absolute;examineButton.style.right=24;examineButton.style.bottom=440;
        examineButton.style.width=190;examineButton.style.height=48;examineButton.style.fontSize=18;
        examineButton.style.color=new Color(1,.9f,.7f);examineButton.style.backgroundColor=new Color(.2f,.1f,.2f);
        examineButton.style.display=DisplayStyle.None;
        if(!GetComponent<NewCharacterHud>())root.Add(examineButton);

        card=new VisualElement();card.style.position=Position.Absolute;
        card.style.right=220;card.style.top=70;card.style.width=360;card.style.height=550;
        card.style.paddingLeft=18;card.style.paddingRight=18;
        card.style.paddingTop=18;card.style.paddingBottom=18;
        card.style.backgroundColor=new Color(.13f,.08f,.16f,.97f);
        card.style.borderTopWidth=2;card.style.borderBottomWidth=2;
        card.style.borderLeftWidth=2;card.style.borderRightWidth=2;
        card.style.borderTopColor=new Color(.82f,.67f,.4f);
        card.style.borderBottomColor=new Color(.82f,.67f,.4f);
        card.style.borderLeftColor=new Color(.82f,.67f,.4f);
        card.style.borderRightColor=new Color(.82f,.67f,.4f);
        var heading=new Label("Rubine décédée");heading.style.fontSize=25;
        heading.style.color=new Color(1,.88f,.7f);card.Add(heading);
        nameLabel=new Label();nameLabel.style.fontSize=18;nameLabel.style.marginTop=7;
        nameLabel.style.marginBottom=12;nameLabel.style.color=Color.white;card.Add(nameLabel);
        rewardLabel=new Label();rewardLabel.style.fontSize=17;
        rewardLabel.style.marginBottom=8;rewardLabel.style.color=new Color(1,.87f,.58f);card.Add(rewardLabel);
        portrait=new Image();portrait.style.width=320;portrait.style.height=320;
        portrait.scaleMode=ScaleMode.ScaleToFit;portrait.uv=new Rect(0,0,1,.7f);
        card.Add(portrait);
        var close=new Button(CloseCard){text="Fermer"};
        close.style.marginTop=12;close.style.height=42;close.style.fontSize=18;
        close.style.color=new Color(1,.9f,.7f);close.style.backgroundColor=new Color(.27f,.13f,.25f);
        card.Add(close);card.style.display=DisplayStyle.None;root.Add(card);
        Actions.DayWorkCompleted+=OnWorkCompleted;
    }

    private void Update()
    {
        if(CardDisplayed)
        {
            if(Input.GetKeyDown(KeyCode.F))CloseCard();
            return;
        }
        nearby=null;
        if(!Actions.Busy && !motor.Swimming && Cadavers!=null)
        {
            float best=1.35f;
            foreach(var cadaver in Cadavers)
            {
                if(cadaver==null)continue;
                var collider=cadaver.GetComponent<Collider>();if(collider==null)continue;
                Vector3 closest=collider.ClosestPoint(transform.position);
                closest.y=transform.position.y;
                float distance=Vector3.Distance(closest,transform.position);
                if(distance<best){best=distance;nearby=cadaver;}
            }
        }
        if(examineButton!=null)examineButton.style.display=nearby!=null?DisplayStyle.Flex:DisplayStyle.None;
        if(nearby!=null && Input.GetKeyDown(KeyCode.F))RequestInspect();
    }

    public void RequestInspect()
    {
        if(CardDisplayed || nearby==null || Actions.Busy)return;
        if(!Actions.BeginDayWork("examiner",1.25f))return;
        pending=nearby;
        if(examineButton!=null)examineButton.style.display=DisplayStyle.None;
        Debug.Log("RUBINE_CADAVER_INSPECT_START "+pending.DeadRubineName);
    }
    private void OnWorkCompleted(string kind)
    {
        if(kind!="examiner" || pending==null)return;
        DisplayedName=pending.DeadRubineName;
        LastCoinReward=pending.RecoverCoins();
        if(Wallet!=null)Wallet.AddCoins(LastCoinReward);
        UpdateWalletLabel();
        rewardLabel.text="Pièces de bronze récupérées : +"+LastCoinReward+
            " (25 % de "+Mathf.Max(0,pending.CollectedBronzeCoins)+")";
        nameLabel.text=DisplayedName;
        portrait.image=pending.CardImage;
        CardDisplayed=true;card.style.display=DisplayStyle.Flex;
        motor.AnalogInput=Vector2.zero;motor.DrivenExternally=true;
        Debug.Log("RUBINE_CADAVER_CARD "+DisplayedName+" reward="+LastCoinReward+
            " balance="+(Wallet!=null?Wallet.Coins:0)+" image="+(pending.CardImage?pending.CardImage.name:"missing"));
    }
    public void CloseCard()
    {
        if(!CardDisplayed)return;
        CardDisplayed=false;card.style.display=DisplayStyle.None;
        motor.AnalogInput=Vector2.zero;motor.DrivenExternally=false;pending=null;
    }
    private void OnDestroy()
    {
        if(Actions!=null)Actions.DayWorkCompleted-=OnWorkCompleted;
    }
    private void UpdateWalletLabel()
    {
        if(walletLabel!=null)walletLabel.text="Pièces de bronze : "+(Wallet!=null?Wallet.Coins:0);
    }
}
