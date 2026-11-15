using UnityEngine;

public sealed class RubinePickupCollector : MonoBehaviour
{
    public event System.Action<RubinePickupFruit> FruitCollected;
    public RubineLocomotionMotor Motor;
    public RubinePickupFruit[] Fruits;
    public NewBoostGameplay DayNight;
    public bool DrivenExternally;
    public int Count { get; private set; }
    public int Started { get; private set; }
    public bool IsCollecting => active!=null;
    public bool CanCollect => FindNearbyFruit()!=null;
    private RubinePickupFruit active;
    private Vector3 origin;
    private Transform hand;
    private float nextFruitSearch;
    private float ContactTime=>Mathf.Min(3.2f,Motor.PickupDuration*.48f);

    private void Start()
    {
        hand=Motor.Skin.GetBoneTransform(HumanBodyBones.RightHand);
        if(!DayNight)DayNight=FindFirstObjectByType<NewBoostGameplay>();
    }
    private void LateUpdate(){if(!DrivenExternally)Tick();}
    private void Update()
    {if(!DrivenExternally && Input.GetKeyDown(KeyCode.G))TryCollectNearest();}
    public void Tick()
    {
        if(Motor==null || hand==null)return;
        if(active!=null)
        {
            float t=Mathf.Clamp01(Motor.PickupElapsed/ContactTime);
            Vector3 destination=hand.position+Motor.transform.forward*.025f;
            active.transform.position=Vector3.Lerp(origin,destination,Mathf.SmoothStep(0,1,t))+Vector3.up*(Mathf.Sin(t*Mathf.PI)*.13f);
            active.transform.Rotate(Vector3.up,6,Space.World);
            if(t>=1)
            {
                var collected=active;
                collected.Complete();active=null;Count++;
                FruitCollected?.Invoke(collected);
            }
            return;
        }
    }
    public bool TryCollectNearest()
    {
        var nearest=FindNearbyFruit();
        if(!nearest || !nearest.Claim())return false;
        if(!Motor.BeginPickup()){nearest.Cancel();return false;}
        active=nearest;origin=active.transform.position;Started++;
        return true;
    }
    RubinePickupFruit FindNearbyFruit()
    {
        if(!Motor || active || Motor.IsPicking || Motor.IsDead || Motor.MenuOpen ||
            Motor.PelerineActionLocked || (DayNight && DayNight.PelerineShown) ||
            (DayNight && DayNight.Session!=null && DayNight.Session.NightActive))return null;
        if((Fruits==null || Fruits.Length==0) && Time.time>=nextFruitSearch)
        {Fruits=FindObjectsByType<RubinePickupFruit>(FindObjectsSortMode.None);nextFruitSearch=Time.time+1f;}
        if(Fruits==null)return null;
        RubinePickupFruit nearest=null;float best=float.MaxValue;
        foreach(var fruit in Fruits)
        {
            if(fruit==null || fruit.Claimed || fruit.Collected || !fruit.gameObject.activeInHierarchy)continue;
            Vector3 delta=fruit.transform.position-Motor.transform.position;delta.y=0;
            float distance=delta.magnitude;
            if(distance>1f || distance>=best || Mathf.Abs(fruit.transform.position.y-Motor.transform.position.y)>1.1f)continue;
            nearest=fruit;best=distance;
        }
        return nearest;
    }
    private void OnDisable()
    {
        if(active!=null)active.Cancel();
        active=null;
    }
}
