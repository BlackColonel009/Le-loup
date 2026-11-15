using UnityEngine;

public sealed class RubineHealth : MonoBehaviour
{
    public const int BaseHalfHearts=6;
    public const int BonusHalfHearts=6;
    [SerializeField,Range(0,12)] int currentHalfHearts=BaseHalfHearts;
    public int CurrentHalfHearts=>currentHalfHearts;
    public float Hearts=>currentHalfHearts*.5f;
    public bool CanEat=>currentHalfHearts<BaseHalfHearts+BonusHalfHearts && currentHalfHearts>0;
    public bool Eat(int halfHearts)
    {
        if(!CanEat || halfHearts<1 || halfHearts>2)return false;
        currentHalfHearts=Mathf.Min(BaseHalfHearts+BonusHalfHearts,currentHalfHearts+halfHearts);
        return true;
    }
    public void Damage(int halfHearts)
    {
        var boost=GetComponent<NewBoostGameplay>();
        if(boost && boost.PelerineShown)return;
        currentHalfHearts=Mathf.Max(0,currentHalfHearts-Mathf.Max(0,halfHearts));
        var motor=GetComponent<RubineLocomotionMotor>();
        if(motor && currentHalfHearts==0)motor.SetDead(true);
    }
    public void RestoreBase()
    {
        currentHalfHearts=BaseHalfHearts;
        var motor=GetComponent<RubineLocomotionMotor>();
        if(motor)motor.SetDead(false);
    }
}
