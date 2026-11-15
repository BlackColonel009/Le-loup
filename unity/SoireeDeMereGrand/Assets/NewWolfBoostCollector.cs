using UnityEngine;

// Attach to each playable wolf when its new character model enters the rebuilt map.
public sealed class NewWolfBoostCollector : MonoBehaviour
{
    public NewBoostGameplay Boosts;
    public string PlayerId;
    public bool Alpha => Boosts!=null && Boosts.Session!=null && Boosts.Session.IsAlpha(PlayerId,Time.time);
    public float SpeedMultiplier => Boosts!=null && Boosts.Session!=null
        ? Boosts.Session.SpeedMultiplier(PlayerId,Time.time):1f;

    private void Start()
    {
        if(Boosts!=null && Boosts.Session!=null)Boosts.Session.Register(PlayerId,NewBoostRole.Wolf);
    }
    private void Update()
    {
        if(Boosts==null || Boosts.Session==null || Boosts.Pickups==null)return;
        foreach(var pickup in Boosts.Pickups)
        {
            if(pickup==null || pickup.Collected ||
               (pickup.transform.position-transform.position).sqrMagnitude>pickup.Radius*pickup.Radius)continue;
            if(Boosts.CollectWolf(PlayerId,pickup.Kind))pickup.Take();
        }
    }
    public bool ActivateStone()
        => Boosts!=null && Boosts.Session!=null && Boosts.Session.ActivateAlphaStone(PlayerId,Time.time);
    public bool ActivateHeart()
        => Boosts!=null && Boosts.Session!=null && Boosts.Session.ActivateAlphaHeart(PlayerId,Time.time);
    public bool ActivateCurse()
        => Boosts!=null && Boosts.Session!=null && Boosts.Session.ActivateCursedArm(PlayerId,Time.time);
}
