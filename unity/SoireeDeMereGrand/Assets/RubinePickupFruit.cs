using UnityEngine;

// Attached to the original fruit prefabs imported from the player's Asset Store packages.
public sealed class RubinePickupFruit : MonoBehaviour
{
    public string FruitName="Fruit";
    [Range(1,2)] public int HealHalfHearts=2;
    public Sprite Icon;
    public bool Claimed { get; private set; }
    public bool Collected { get; private set; }
    private Vector3 original;
    private void Awake()=>original=transform.position;
    public bool Claim()
    {if(Claimed || Collected)return false;Claimed=true;return true;}
    public void Complete()
    {Collected=true;gameObject.SetActive(false);}
    public void Cancel()
    {if(Collected)return;Claimed=false;transform.position=original;}
}
