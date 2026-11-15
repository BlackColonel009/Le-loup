using UnityEngine;

public sealed partial class DomainePrototype
{
    private RubineMoodController rubineMoods;
    private int moodLastHearts=-1;
    // Optional visual component: the old map and its character resources remain usable.
    private void UpdateRubineMoods()
    {
        if(rubineVisual==null)return;
        if(rubineMoods==null)rubineMoods=rubineVisual.GetComponentInChildren<RubineMoodController>(true);
        if(rubineMoods==null)return;
        if(moodLastHearts>=0 && hearts<moodLastHearts)rubineMoods.NotifyDamage();
        if(hearts>moodLastHearts && moodLastHearts==0)rubineMoods.ResetState();
        moodLastHearts=hearts;
        rubineMoods.SetAlive(hearts>0);
        rubineMoods.SetStamina(stamina);
        // Only the existing revealed wolf can cause fear; never disclose a hidden wolf.
        bool revealed=wolf!=null && wolfVisual!=null && wolfVisual.activeInHierarchy && Time.time<wolfRevealedUntil;
        rubineMoods.SetVisibleThreat(revealed && !IsPelerine && !hidden &&
            (wolf.transform.position-rubine.transform.position).sqrMagnitude<DetectionRange*DetectionRange);
        if(pelerineWon)rubineMoods.NotifyHappy(.2f);
    }
}
